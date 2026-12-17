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

// Use the ordinary bay, streaming, sight traces, map arrival and tick path.
// Only the walker's route is scripted. Play.cmd horsecheck 900p wynd [night|film|feet]
void ARoamController::InspectWyndHorse()
{
    auto Fail=[](const TCHAR* Reason)
    {
        UE_LOG(LogTemp,Error,TEXT("HORSE_REVIEW FAIL Wynd %s"),Reason);
        FPlatformMisc::RequestExit(false);
    };
    TActorIterator<AWyndHorse> It(GetWorld());
    if(!It) return Fail(TEXT("missing horse"));
    auto& Bay=**It;
    if(InspectionFrame==0)
    {
        bMinimap=false;
        if(!JumpToLandmark(ELandmark::Wynd)) return Fail(TEXT("landing"));
        SetLighting(FParse::Param(FCommandLine::Get(),TEXT("AuditNight")));
        ++InspectionFrame;
    }
    // Check every tick at the chosen fixed rate, including 60/120 Hz
    // runs. The shot numbers are always on the 30 Hz review timeline.
    const double Dt=FMath::Max(.001,double(GetWorld()->GetDeltaSeconds()));
    const int32 Substeps=FMath::Max(1,FMath::RoundToInt(1./(30.*Dt)));
    if(InspectionFrame>1470*Substeps+1)
    {
        if(Bay.Steps || Bay.Mane || Bay.GetActorEnableCollision()) return Fail(TEXT("distance culling"));
        UE_LOG(LogTemp,Display,TEXT("HORSE_REVIEW PASS Wynd wander, follow, wait, pass, climb, return and release"));
        FPlatformMisc::RequestExit(false);
        return;
    }
    // Hold off the approach until streaming is finished, including on a cold cache.
    if(!Bay.Steps)
    {
        if(GetWorld()->GetTimeSeconds()>25.) return Fail(TEXT("streaming"));
        return;
    }
    const int32 TickIndex=InspectionFrame++-1;
    const int32 I=TickIndex/Substeps;
    static FStanceCheck Contacts;
    if(!TickIndex) Contacts=FStanceCheck();
    int32 Support=0;
    for(int32 K=0;K<4;++K)
    {
        const auto& Foot=Bay.Feet[K];
        const FTransform Shoe=Bay.Mesh->GetBoneTransform(Foot.Toe);
        if(Shoe.ContainsNaN()) return Fail(TEXT("invalid hoof"));
        Contacts.Read(K,Shoe,!Foot.Swing,Bay.Turn>0.);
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
        Contacts.Reach=FMath::Max(Contacts.Reach,FVector::Dist2D(Local,Foot.Mid));
    }
    if(Support<2) return Fail(TEXT("walk lost support"));
    const double Time=double(TickIndex)/(30.*Substeps);
    auto Ramp=[Time](double A,double B){return FMath::Clamp((Time-A)/(B-A),0.,1.);};
    const double Pass=Ramp(11.,16.),Climb=Ramp(26.,34.);
    double S=-11.+6.8*Ramp(2.,4.)+13.*Pass+10.4*Climb;
    double Side=FMath::Lerp(.05,1.72,Survey::Fade(10.,11.,Time))-
        2.07*Survey::Fade(14.4,16.,Time);
    if(I>=1200) { S=-4.2; Side=-.18; }
    FVector P=Bay.Street(S,Side)+FVector(0.,0.,.96);
    GetPawn()->SetActorLocation(P*Survey::WorldScale,false,nullptr,ETeleportType::TeleportPhysics);
    const FVector Target=Bay.GetActorLocation()/Survey::WorldScale+FVector(0.,0.,1.39);
    SetControlRotation((Target-P-FVector(0.,0.,.77)).Rotation());
    if(TickIndex%Substeps) return;
    if(I==0 || I==1200) PlayerCameraManager->SetGameCameraCutThisFrame();
    if(!Bay.Mane || !Bay.GetActorEnableCollision() || !Bay.Mesh->GetSkinnedAsset() ||
       Bay.Mesh->GetNumMaterials()!=2 || Bay.GetActorTransform().ContainsNaN())
        return Fail(TEXT("body or mane"));
    if(I%90==0 || I==295 || I==758 || I==1170 || I==1470)
        UE_LOG(LogTemp,Display,TEXT("WYND_HORSE t=%.2f player=%.2f bay=%.2f speed=%.2f dir=%.0f follow=%d wait=%d gap=%.2f mane=%.3f"),
            Time,S,Bay.Along,Bay.Speed,Bay.Direction,Bay.Following,Bay.Waiting,
            FVector::Dist2D(P,Target),Bay.Mane->ManeReach());
    if(I==58 && (Bay.Following || Bay.Along>5.9 || Bay.Speed<.65))
        return Fail(TEXT("wandering"));
    if(I==165 && (!Bay.Following || Bay.Speed<.6)) return Fail(TEXT("approach"));
    if(I==295 && (!Bay.Waiting || Bay.Speed>.06 || FMath::Abs(Bay.Along-S-2.95)>.22))
        return Fail(TEXT("personal space"));
    if(I==600 && (!Bay.Following || Bay.Direction<0. || Bay.Along<.2 || Bay.Speed<.5))
        return Fail(TEXT("turn and follow"));
    if(I==758 && (!Bay.Following || Bay.Speed>.08 || FMath::Abs(S-Bay.Along-2.95)>.25))
        return Fail(TEXT("settle"));
    if(I==1170 && (!Bay.Following || Bay.Along<15.7 || Bay.Speed>.08))
        return Fail(TEXT("upper flight"));
    if(I==1470)
    {
        UE_LOG(LogTemp,Display,TEXT("WYND_FEET plants=%d contact_frames=%d turning=%d max_slip=%.3fmm turn_slip=%.3fmm twist=%.4fdeg"),
            Contacts.Plants,Contacts.Frames,Contacts.Turning,Contacts.Slip,Contacts.OnTurn,Contacts.Twist);
        UE_LOG(LogTemp,Display,TEXT("WYND_FEET depth=%.2fmm flat_gap=%.2fmm reach=%.3fm"),
            Contacts.Depth*1000.,Contacts.Gap*1000.,Contacts.Reach);
        if(Contacts.Plants<50 || Contacts.Turning<150 || Contacts.Slip>1. || Contacts.Twist>.1)
            return Fail(TEXT("hoof contact"));
        if(Contacts.Depth>.01 || Contacts.Gap>.01 || Contacts.Reach>.8)
            return Fail(TEXT("sole clearance or overreach"));
        if(Bay.Following || Bay.Direction>0. || Bay.Speed<.45 || Bay.Along>=16.4)
            return Fail(TEXT("return to wandering"));
        if(!JumpToLandmark(ELandmark::Grounds)) return Fail(TEXT("leave"));
    }
    const bool Film=FParse::Param(FCommandLine::Get(),TEXT("HorseFilm"));
    if(FParse::Param(FCommandLine::Get(),TEXT("HorseFeet")))
    {
        // Keep the player's approach and the bay's choice of steps intact.
        // A low side view makes a pivot or a floating heel easy to spot.
        auto* Camera=Cast<ACameraActor>(GetViewTarget());
        if(!Camera)
        {
            Camera=GetWorld()->SpawnActor<ACameraActor>();
            if(!Camera) return Fail(TEXT("side camera"));
            Camera->GetCameraComponent()->SetFieldOfView(87.f);
            SetViewTarget(Camera);
        }
        const bool Bend=I>=330 && I<570;
        const bool Down=I<330;
        const double Focus=Bend?-1.85:Bay.Along;
        const FVector Eye=Bay.Street(Focus+(Bend?-2.85:Down?-.55:.55),Bend?2.25:Down?2.05:-2.05)+FVector(0.,0.,.98);
        const FVector Aim=Bay.Street(Focus,Bend?0.:Down?-.93:.93)+FVector(0.,0.,1.16);
        Camera->SetActorLocationAndRotation(Eye*Survey::WorldScale,(Aim-Eye).Rotation());
        if(I==330 || I==570) PlayerCameraManager->SetGameCameraCutThisFrame();
        if((Film && ((I>=105 && I<=285) || (I>=398 && I<=765) || (I>=935 && I<=1125))) ||
           I==128 || I==172 || I==226 || I==292 || I==440 || I==482 || I==540 ||
           I==598 || I==675 || I==748 || I==946 || I==995 || I==1060 || I==1132)
            FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Hooves%04d.png"),I),false,false);
        return;
    }
    if((Film && I<=780) || I==60 || I==195 || I==295 || I==408 || I==510 ||
        I==605 || I==756 || I==955 || I==1140)
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("WyndBay%04d.png"),I),false,false);
}
