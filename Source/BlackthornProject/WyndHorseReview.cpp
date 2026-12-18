#include "WyndHorse.h"
#include "BayManeComponent.h"
#include "Explorer.h"
#include "Survey.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "UnrealClient.h"

namespace
{
    // Measure the finished skin in world space. Rolling the heel around
    // the planted toe is allowed, sliding or swivelling the toe is not.
    struct FStanceCheck
    {
        struct FAnchor
        {
            FVector Toe;
            double Yaw=0.;
            bool Down=false;
        } Anchors[4];
        double Slip=0.,Twist=0.,OnTurn=0.,Depth=0.,Gap=0.,Reach=0.;
        int32 Frames=0,Turning=0,Plants=0;

        void Read(int32 Leg,const FTransform& Shoe,bool Planted,bool Bend)
        {
            auto& Last=Anchors[Leg];
            const FVector Toe=Shoe.GetLocation();
            const double Yaw=Shoe.Rotator().Yaw;
            if(Planted && Last.Down)
            {
                const double Delta=10.*FVector::Dist(Toe,Last.Toe);
                Slip=FMath::Max(Slip,Delta);
                Twist=FMath::Max(Twist,FMath::Abs(FMath::FindDeltaAngleDegrees(Last.Yaw,Yaw)));
                if(Bend)
                {
                    OnTurn=FMath::Max(OnTurn,Delta);
                    ++Turning;
                }
                ++Frames;
            }
            else if(Planted)
            {
                Last.Toe=Toe;
                Last.Yaw=Yaw;
                ++Plants;
            }
            Last.Down=Planted;
        }
    };
}

// Inspect the actual bridge spawn. Follow the marker through a trip away
// and back while the animation bank is released outside the draw range.
void ARoamController::InspectWyndHorse()
{
    auto Fail=[](const TCHAR* Reason)
    {
        UE_LOG(LogTemp,Error,TEXT("HORSE_REVIEW FAIL bridge %s"),Reason);
        FPlatformMisc::RequestExit(false);
    };
    auto* Horse=StreetHorse.Get();
    if(!Horse) return Fail(TEXT("missing horse"));
    auto& Bay=*Horse;
    if(!InspectionFrame)
    {
        SetLighting(FParse::Param(FCommandLine::Get(),TEXT("AuditNight")));
        bMinimap=true;
    }
    if(InspectionFrame==0 && !Bay.Steps)
    {
        if(GetWorld()->GetTimeSeconds()>75.) return Fail(TEXT("streaming"));
        return;
    }
    const double Dt=GetWorld()->GetDeltaSeconds();
    const int32 Substeps=FMath::Max(1,FMath::RoundToInt(1./(30.*Dt)));
    const int32 TickIndex=InspectionFrame++;
    const int32 I=TickIndex/Substeps;
    static FStanceCheck Contacts;
    static FVector First,Far;
    static double Away,MaxWalk;
    static bool Followed;
    FVector Target;
    if(!HorsePosition(Target) || FVector::Dist2D(Target,Bay.Home)>6.51)
        return Fail(TEXT("marker or range"));
    if(!TickIndex)
    {
        Contacts=FStanceCheck();
        First=Target;
        Away=MaxWalk=0.;
        Followed=false;
        if(FVector::Dist2D(First,Survey::MarketSpawn()/Survey::WorldScale)>2.8)
            return Fail(TEXT("spawn"));
    }
    if(I%120==0 && !(TickIndex%Substeps))
        UE_LOG(LogTemp,Display,TEXT("BAY_WALK t=%d pos=%s speed=%.2f yaw=%.1f follow=%d skin=%d"),
            I,*Target.ToString(),Bay.Speed,Bay.RideYaw,Bay.Following,Bay.Steps!=nullptr);
    // Travel runs on the first simulation tick of the numbered frame.
    // At 60/120 Hz all remaining ticks are already at the new location.
    if(TickIndex>990*Substeps && TickIndex<=1389*Substeps)
    {
        if(TickIndex==1010*Substeps) Far=Target;
        if(I>1010)
        {
            if(Bay.Steps || Bay.Mane || Bay.GetActorEnableCollision()) return Fail(TEXT("distance culling"));
            Away=FMath::Max(Away,FVector::Dist2D(Far,Target));
        }
        if(TickIndex==1020*Substeps) SetOverlay(Roam::EOverlay::Map);
        if(I==1030 && !(TickIndex%Substeps))
            FScreenshotRequest::RequestScreenshot(TEXT("BridgeMapFar.png"),false,false);
        if(I==1389 && !(TickIndex%Substeps))
        {
            if(Away<.5) return Fail(TEXT("distant wander"));
            if(!JumpToLandmark(ELandmark::Grounds)) return Fail(TEXT("return"));
        }
        return;
    }
    if(TickIndex>1389*Substeps)
    {
        if(I<1420) return;
        if(!Bay.Steps || !Bay.Mane || !Bay.GetActorEnableCollision() ||
           FVector::Dist2D(First,Bay.Home)>.001) return Fail(TEXT("reload"));
        UE_LOG(LogTemp,Display,TEXT("HORSE_REVIEW PASS bridge wander=%.2f away=%.2f follow=%d"),MaxWalk,Away,Followed);
        FPlatformMisc::RequestExit(false);
        return;
    }
    if(!Bay.Steps || !Bay.Mane || !Bay.GetActorEnableCollision() || Bay.GetActorTransform().ContainsNaN())
        return Fail(TEXT("body or mane"));
    int32 Support=0;
    for(int32 K=0;K<4;++K)
    {
        const auto& Foot=Bay.Feet[K];
        const FTransform Shoe=Bay.Mesh->GetBoneTransform(Foot.Toe);
        if(Shoe.ContainsNaN()) return Fail(TEXT("invalid hoof"));
        Contacts.Read(K,Shoe,!Foot.Swing,FMath::Abs(Bay.YawRate)>5.);
        if(!Foot.Swing) ++Support;
        // Independently sample the final sole at the toe, middle and
        // heel. Catch a foot locked above a stone or buried in a riser.
        double Clearance=1.;
        for(double Back:{0.,-.09,-.18})
        for(double Across:{-.046,0.,.046})
        {
            const FVector P=Shoe.TransformPosition(FVector(Back,Across,0.)*Survey::WorldScale)/Survey::WorldScale;
            Clearance=FMath::Min(Clearance,P.Z-Bay.Stone(P));
        }
        Contacts.Depth=FMath::Max(Contacts.Depth,-Clearance);
        if(!Foot.Planned) Contacts.Gap=FMath::Max(Contacts.Gap,Clearance);
        const FVector Local=Bay.GetActorTransform().InverseTransformPosition(Shoe.GetLocation())/Survey::WorldScale;
        const double Extension=FVector::Dist2D(Local,Foot.Mid);
        if(Extension>Contacts.Reach && Extension>.76)
            UE_LOG(LogTemp,Display,TEXT("BAY_REACH t=%d leg=%d reach=%.3f yaw=%.1f speed=%.2f swing=%d planned=%d"),
                I,K,Extension,Bay.YawRate,Bay.Speed,Foot.Swing,Foot.Planned);
        Contacts.Reach=FMath::Max(Contacts.Reach,Extension);
    }
    if(Support<2) return Fail(TEXT("walk lost support"));

    MaxWalk=FMath::Max(MaxWalk,FVector::Dist2D(First,Target));
    Followed|=Bay.Following;
    if(TickIndex%Substeps) return;
    if(I==14 && !CanMount()) return Fail(TEXT("mount from spawn"));
    if(I==32) SetOverlay(Roam::EOverlay::Map);
    if(I==66) SetOverlay(Roam::EOverlay::None);
    if(I>=20) SetControlRotation((Target+FVector(0.,0.,1.37)-GetPawn()->GetActorLocation()/Survey::WorldScale-FVector(0.,0.,.77)).Rotation());
    if(I==990)
    {
        UE_LOG(LogTemp,Display,TEXT("WYND_FEET plants=%d contact_frames=%d turning=%d max_slip=%.3fmm turn_slip=%.3fmm twist=%.4fdeg"),
            Contacts.Plants,Contacts.Frames,Contacts.Turning,Contacts.Slip,Contacts.OnTurn,Contacts.Twist);
        UE_LOG(LogTemp,Display,TEXT("WYND_FEET depth=%.2fmm flat_gap=%.2fmm reach=%.3fm"),
            Contacts.Depth*1000.,Contacts.Gap*1000.,Contacts.Reach);
        if(MaxWalk<2.2 || !Followed || Contacts.Plants<28 || Contacts.Turning<110 || Contacts.Slip>1. ||
           Contacts.Twist>.1 || Contacts.Depth>.01 || Contacts.Gap>.01 || Contacts.Reach>.8)
            return Fail(TEXT("wandering or planted feet"));
        if(!JumpToLandmark(ELandmark::Wynd)) return Fail(TEXT("leave"));
    }
    const bool Film=FParse::Param(FCommandLine::Get(),TEXT("HorseFilm"));
    const bool Feet=FParse::Param(FCommandLine::Get(),TEXT("HorseFeet"));
    if(Feet)
    {
        auto* Camera=Cast<ACameraActor>(GetViewTarget());
        if(!Camera)
        {
            Camera=GetWorld()->SpawnActor<ACameraActor>();
            if(!Camera) return Fail(TEXT("side camera"));
            Camera->GetCameraComponent()->SetFieldOfView(87.f);
            SetViewTarget(Camera);
        }
        const FVector Eye=Target+FVector(-2.65,-.55,.68);
        Camera->SetActorLocationAndRotation(Eye*Survey::WorldScale,(Target+FVector(0.,0.,.85)-Eye).Rotation());
    }
    if((Film && I<=780) || I==12 || I==25 || I==45 || I==160 || I==235 || I==365 || I==485 || I==670 || I==875)
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("%s%04d.png"),Feet?TEXT("Hooves"):TEXT("BridgeBay"),I),false,false);
}
