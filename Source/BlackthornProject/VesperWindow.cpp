#include "VesperStalker.h"
#include "GroundsMode.h"
#include "Survey.h"
#include "Components/PointLightComponent.h"
#include "Components/RectLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"

namespace
{
    constexpr double DoorPush=.95,DoorHit=1.565;
    constexpr double LeftSwing=1.89,RightSwing=2.25,SwingTime=.51,AtStair=3.58;
}

void UVesperStalker::FitWindow(UMaterialInterface* Finish,UPointLightComponent* Fill,FVector Hatch)
{
    auto* Interior=GetOwner();
    Window=Interior->FindComponentByClass<URectLightComponent>();
    FillLight=Fill;
    Landing=Hatch*Survey::WorldScale;
    for(int I=0;I<2;++I)
    {
        auto* Model=LoadObject<UStaticMesh>(nullptr,I?TEXT("/Game/Workshop/ValeShutterR.ValeShutterR"):
                                                     TEXT("/Game/Workshop/ValeShutterL.ValeShutterL"));
        if(!Model)
        {
            UE_LOG(LogTemp,Error,TEXT("BLACKTHORN_MISSING Vesper shutter %d"),I);
            continue;
        }
        auto* Leaf=NewObject<UStaticMeshComponent>(Interior);
        Leaf->SetupAttachment(Interior->GetRootComponent());
        Leaf->SetMobility(EComponentMobility::Movable);
        Leaf->SetCanEverAffectNavigation(false);
        Leaf->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Leaf->SetStaticMesh(Model);
        Leaf->SetMaterial(0,Finish);
        Leaf->SetRelativeLocationAndRotation(FVector(.164,I?2.056:.724,1.025)*Survey::WorldScale,
            FRotator(0.,I?171.:-169.,0.));
        Leaf->RegisterComponent();
        Shutters[I]=Leaf;
    }
}

void UVesperStalker::LightWindow(float Lumens)
{
    Daylight=Lumens;
    if(Window) Window->SetIntensity(Daylight*WindowOpen);
    if(FillLight) FillLight->SetIntensity(18.+76.*WindowOpen);
}

bool UVesperStalker::BlindsClosed() const
{
    return WindowOpen<.001 && Window && Window->Intensity<.1f && Shutters[0] && Shutters[1] &&
        Shutters[0]->GetRelativeRotation().IsNearlyZero() && Shutters[1]->GetRelativeRotation().IsNearlyZero();
}

void UVesperStalker::PlanFootfalls()
{
    // Draw once per visit, independent of the render rate and the street AI.
    // The push off and the last stride into the casement carry extra weight.
    int32 Seed=int32(FPlatformTime::Cycles());
    FParse::Value(FCommandLine::Get(),TEXT("VesperStepSeed="),Seed);
    FRandomStream Noise(Seed);
    constexpr double Times[]={.105,.467,.762,1.071,1.408,1.795,3.025,3.438};
    constexpr float Weight[]={1.f,.79f,.91f,.85f,.94f,1.06f,.72f,.87f};
    static_assert(UE_ARRAY_COUNT(Contacts)==UE_ARRAY_COUNT(Times) && UE_ARRAY_COUNT(Times)==UE_ARRAY_COUNT(Weight));
    for(int I=0;I<UE_ARRAY_COUNT(Contacts);++I)
    {
        // Avoid replaying the last sample from the same boot.
        const int32 Take=I<2?Noise.RandRange(0,2):(Contacts[I-2].Take+Noise.RandRange(1,2))%3;
        const double Offset=Noise.FRandRange(-.024,.024);
        const float Pitch=float(Noise.FRandRange(.935,1.045));
        const float Gain=Weight[I]*float(Noise.FRandRange(.90,1.09));
        Contacts[I]={Times[I]+Offset,Pitch,Gain,Take};
    }
}

// One uninterrupted path round the near corner of the open well. Foot
// contacts and hinge sounds are emitted from their actual positions above.
void UVesperStalker::RunToWindow(double Delta,bool EarlyReturn)
{
    const double Previous=RunTime;
    const double T=RunTime=EarlyReturn?AtStair:FMath::Min(AtStair,Previous+Delta);
    auto Phase=[T](double A,double B){return FMath::SmoothStep(A,B,T);};
    // Pass within arm's reach of the free edge of the open street door.
    const FVector Corner=FVector(1.62,-1.49,0.)*Survey::WorldScale;
    const FVector Casement=FVector(1.21,1.52,0.)*Survey::WorldScale;
    const FVector Velocity=FVector(-1.45,2.72,0.)*Survey::WorldScale;
    constexpr double Bend=.98,Brake=1.88;
    FVector At;
    if(T<Bend)
        At=FMath::CubicInterp(Departure,(Corner-Departure)*.73,Corner,Velocity*Bend,T/Bend);
    else if(T<Brake)
        At=FMath::CubicInterp(Corner,Velocity*(Brake-Bend),Casement,FVector::ZeroVector,(T-Bend)/(Brake-Bend));
    else
        At=FMath::Lerp(Casement,Landing,Phase(2.73,AtStair));

    const double Heading=StartYaw+FMath::FindDeltaAngleDegrees(StartYaw,187.)*Phase(0.,.47)
        -93.*Phase(.86,1.30)+86.*Phase(1.34,1.97)+190.*Phase(2.59,AtStair);
    SetRelativeLocationAndRotation(At,FRotator(0.,Heading,0.));
    auto& Pose=BoneSpaceTransforms;
    Pose=GetSkinnedAsset()->GetRefSkeleton().GetRefBonePose();
    const double Run=Phase(0.,.26)-Phase(1.52,1.91);
    const double Return=Phase(2.70,3.01)-Phase(3.34,AtStair);
    const double Lean=Phase(1.56,2.01)-Phase(2.52,2.92);
    // Phase and sound cross the same contact times, even on a long frame.
    // Keep both boots down between the outward run and the return pair.
    int Next=FMath::Clamp(Footfalls,1,5);
    if(T>2.59) Next=7;
    const double Beat=Next-1+(T-Contacts[Next-1].Time)/(Contacts[Next].Time-Contacts[Next-1].Time);
    const double Swing=FMath::Cos(Beat*UE_DOUBLE_PI);
    const double Weight=Run+.57*Return;
    Pose[Pelvis].AddToTranslation(FVector(0.,1.98*Weight*Swing,-Weight*(1.9+3.1*Swing*Swing)));
    Pose[Spine].SetRotation(FRotator(-10.*Run-7.*Lean,-7.*Swing*Weight,2.*Run*Swing).Quaternion());
    Pose[Head].SetRotation(FRotator(5.*Run+2.*Lean,14.*(Phase(2.39,2.81)-Phase(2.84,AtStair)),0.).Quaternion());
    if(Grin->IsVisible()) Pose[Head].SetScale3D(FVector::ZeroVector);
    for(int I=0;I<2;++I)
    {
        const auto& L=Legs[I];
        const double Side=I?1.:-1.;
        const double Reach=Side*Swing*Weight;
        const double BendKnee=Weight*FMath::Max(0.,-Side*FMath::Sin(Beat*UE_DOUBLE_PI));
        const FQuat Hip=FRotator(30.*Reach+17.*BendKnee+8.*Weight,0.,0.).Quaternion();
        Pose[L.Thigh].SetRotation(Hip);
        Pose[L.Shin].SetRotation(FRotator(-14.*Weight-34.*BendKnee,0.,0.).Quaternion());
        Pose[L.Foot].SetRotation(FRotator(6.*Weight-24.*Reach+12.*BendKnee,0.,0.).Quaternion());
        Pose[L.Hem].SetRotation(FQuat::Slerp(FQuat::Identity,Hip,.66));
        // Face the window (-X). His right hand pulls the lower-Y leaf first.
        const double Start=I?LeftSwing:RightSwing;
        const double Pull=Phase(Start-.28,Start+.06)-Phase(Start+.42,Start+.76);
        const double Across=Side*(Phase(Start,Start+.5)-.5)*Pull;
        const double Push=I?(Phase(.65,DoorPush)-Phase(1.06,1.34)):0.;
        Pose[Arms[I]].SetRotation(FRotator(32.*Weight-19.*Reach+111.*Pull+59.*Push,
            -73.*Across+(48.-91.*Phase(.86,1.18))*Push,Side*9.*Weight).Quaternion());
        Pose[Elbows[I]].SetRotation(FRotator(34.*Weight+9.*Pull-21.*Push,Side*18.*Pull,0.).Quaternion());
    }
    MarkRefreshTransformDirty();
    RefreshBoneTransforms();
    if(!EarlyReturn && Footfalls<UE_ARRAY_COUNT(Contacts) && T>=Contacts[Footfalls].Time)
    {
        Step(Footfalls%2==0,true);
        ++Footfalls;
    }

    // Let the panel gather speed into the jamb. A quick return skips
    // missed footfalls and hinge cues instead of sounding them all at once.
    if(T>=DoorPush && Previous<DoorHit)
    {
        const double U=FMath::Min(1.,(T-DoorPush)/(DoorHit-DoorPush));
        auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
        Mode->ShutRipperDoor(U*U*(2.-U));
        if(T>=DoorHit) DoorThud();
    }
    if(T>=LeftSwing && Previous<RightSwing+SwingTime)
    {
        double Transmission=0.;
        for(int I=0;I<2;++I)
        {
            const double Start=I?RightSwing:LeftSwing;
            if(!EarlyReturn && Previous<Start && T>=Start) ShutterSound(I==1);
            const double Angle=(I?171.:-169.)*(1.-Phase(Start,Start+SwingTime));
            if(Shutters[I]) Shutters[I]->SetRelativeRotation(FRotator(0.,Angle,0.));
            // Each half only begins to cover the glass after passing 90 degrees.
            Transmission+=.5*FMath::SmoothStep(0.,94.,FMath::Abs(Angle));
        }
        WindowOpen=Transmission;
        LightWindow(Daylight);
    }
    if(T>=AtStair)
    {
        Arrived=true;
        SetNight(Dark);
    }
}
