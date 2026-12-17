#include "Orra.h"
#include "Explorer.h"
#include "GroundsMode.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/PointLightComponent.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"

// Each leaf has an origin on its pintles in the appropriate facade.
// The landing and its existing continuous collision remain in the valley.
void AGroundsMode::BuildPortal(AActor* Estate,bool Keep)
{
    const FRotator Facing(0.,Keep?180.:-90.,0.);
    auto& Lamp=Keep?GateLight:Vestibule;
    for(double S:{1.,-1.})
    {
        const TCHAR* Path=Keep?(S>0.?TEXT("/Game/Workshop/ValeGateL.ValeGateL"):TEXT("/Game/Workshop/ValeGateR.ValeGateR")):
                               (S>0.?TEXT("/Game/Workshop/ValeOrraPortalL.ValeOrraPortalL"):TEXT("/Game/Workshop/ValeOrraPortalR.ValeOrraPortalR"));
        auto* Mesh=LoadObject<UStaticMesh>(nullptr,Path);
        if(!Mesh)
        {
            UE_LOG(LogTemp,Error,TEXT("BLACKTHORN_MISSING %s"),Path);
            continue;
        }
        auto* Oak=NewObject<UStaticMeshComponent>(Estate);
        Oak->SetupAttachment(Estate->GetRootComponent());
        Oak->SetMobility(EComponentMobility::Movable);
        Oak->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Oak->SetCanEverAffectNavigation(false);
        Oak->SetStaticMesh(Mesh);
        Oak->SetMaterial(0,StoneMaterial);
        const FVector Pin=Keep?BlackKeep::Gate()+Facing.RotateVector({-.59,S*2.323,0.}):
                               Orra::West()+Facing.RotateVector({.13,S*2.69,1.35});
        Oak->SetRelativeLocationAndRotation(Pin*Survey::WorldScale,Facing);
        Oak->RegisterComponent();
        (Keep?GateLeaves:WestDoor).Add(Oak);
    }
    Lamp=NewObject<UPointLightComponent>(Estate);
    Lamp->SetupAttachment(Estate->GetRootComponent());
    const FVector P=Keep?BlackKeep::Gate()+FVector(2.5,0.,3.2):Orra::West()+FVector(0.,3.73,4.55);
    Lamp->SetRelativeLocation(P*Survey::WorldScale);
    Lamp->SetMobility(EComponentMobility::Movable);
    Lamp->SetIntensityUnits(ELightUnits::Lumens);
    Lamp->SetIntensity(124.f);
    Lamp->SetAttenuationRadius(530.f);
    Lamp->SetLightColor(FLinearColor(1.f,.41f,.14f));
    Lamp->SetCastShadows(false);
    Lamp->SetVisibility(false);
    Lamp->RegisterComponent();
    if(Keep)
    {
        GateStop=NewObject<UBoxComponent>(Estate);
        GateStop->SetupAttachment(Estate->GetRootComponent());
        GateStop->SetRelativeLocation((BlackKeep::Gate()+FVector(.44,0.,3.))*Survey::WorldScale);
        GateStop->InitBoxExtent(FVector(.16,2.4,3.)*Survey::WorldScale);
        GateStop->SetCanEverAffectNavigation(false);
        GateStop->SetGenerateOverlapEvents(false);
        GateStop->SetCollisionProfileName(TEXT("BlockAll"));
        GateStop->RegisterComponent();
    }
}

void AGroundsMode::SwingPortal(bool Keep,float Seconds)
{
    auto& Leaves=Keep?GateLeaves:WestDoor;
    auto& Lamp=Keep?GateLight:Vestibule;
    for(int I=0;I<Leaves.Num();++I)
    {
        // A little play in the latch lets the first leaf move before the
        // second. Both decelerate near the stops under their own weight.
        const float T=FMath::SmoothStep(.13f+.22f*I,Orra::OpenSeconds-.22f+.11f*I,Seconds);
        Leaves[I]->SetRelativeRotation(FRotator(0.,(Keep?180.:-90.)+(I?84.:-84.)*T,0.));
    }
    if(Lamp) Lamp->SetVisibility(Seconds>.19f);
    if(Keep && GateStop)
        GateStop->SetCollisionEnabled(Seconds>=Orra::OpenSeconds?ECollisionEnabled::NoCollision:ECollisionEnabled::QueryOnly);
}

bool ARoamController::FacingGate() const
{
    if(Room()!=EOrraRoom::Outside || !GetPawn()) return false;
    const FVector P=GetPawn()->GetActorLocation()/Survey::WorldScale-BlackKeep::Gate();
    if(P.X< -4.4 || P.X>.1 || FMath::Abs(P.Y)>2.33 || P.Z<.44 || P.Z>1.62) return false;
    const FVector Look=GetControlRotation().Vector();
    return Look.X>.67 && FMath::Abs(P.Y+(.59-P.X)*Look.Y/Look.X)<2.33;
}

bool ARoamController::FacingWestDoor() const
{
    if(Room()!=EOrraRoom::Outside || !GetPawn()) return false;
    const FVector P=GetPawn()->GetActorLocation()/Survey::WorldScale-Orra::West();
    if(P.Y< -4.15 || P.Y>-.42 || FMath::Abs(P.X)>2.47 || P.Z<1.14 || P.Z>2.59) return false;
    const FVector Look=GetControlRotation().Vector();
    return Look.Y>.65 && FMath::Abs(P.X-(P.Y+.25)*Look.X/Look.Y)<2.61;
}

void ARoamController::MoveWestDoor(float Dt)
{
    auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
    WestOpening+=Dt;
    Mode->SwingPortal(bGateOpening,WestOpening);
    const FVector P=GetPawn()->GetActorLocation()/Survey::WorldScale;
    const FVector Target=bGateOpening?BlackKeep::Gate()+FVector(3.3,0.,2.07):Orra::West()+FVector(0.,4.,3.35);
    const FRotator View=(Target-P-FVector(0.,0.,.77)).Rotation();
    SetControlRotation(FMath::RInterpTo(GetControlRotation(),View,Dt,2.35f));
    if(WestOpening<Orra::OpenSeconds) return;
    if(bGateOpening)
    {
        // The player walks through the gatehouse under their own control.
        bGateOpening=false;
        WestOpening=0.f;
        return;
    }
    if(PlayerCameraManager) PlayerCameraManager->StartCameraFade(0.f,1.f,.35f,FLinearColor::Black,false,true);
    WestOpening=0.f;
    DoorFade=.38f;
}

namespace
{
    // A short impulse excites a damped mode of the wood or iron.
    struct FGateMode
    {
        float A,B,Gain,Last=0.f,Older=0.f;
        FGateMode(float Hz,float Decay,float Level)
        {
            const float W=2.f*UE_PI*Hz/Orra::SampleRate;
            const float R=FMath::Exp(-1.f/(Decay*Orra::SampleRate));
            A=2.f*R*FMath::Cos(W);
            B=R*R;
            Gain=Level*FMath::Sin(W);
        }
        float Ring(float Strike)
        {
            const float Value=A*Last-B*Older+Gain*Strike;
            Older=Last;
            Last=Value;
            return Value;
        }
    };
}

TArray<int16> Orra::GateSound()
{
    // Friction builds and releases as each hinge moves. Excite the same
    // resonances with a hard latch, two irregular scrapes and the end stops.
    FRandomStream Grain(6817);
    FGateMode Oak(94,.062f,.146f),Panel(168,.034f,.146f),Hinge(446,.029f,.126f),
              Strap(812,.014f,.139f),Catch(1640,.032f,.144f);
    TArray<int16> Wave;
    Wave.Reserve(4*SampleRate);
    float Grip[2]={},Slip[2]={},Load[2]={1.f,1.f},Phase[2]={},Strain=0.f;
    for(int I=0;I<4*SampleRate;++I)
    {
        const float T=float(I)/SampleRate;
        const float Noise=Grain.FRandRange(-1.f,1.f);
        float Strike=0.f,Squeak=0.f;
        Strain+=.035f*(Noise-Strain);
        for(int J=0;J<2;++J)
        {
            const float U=(T-.13f-.22f*J)/(OpenSeconds-.35f-.11f*J);
            if(U<=0.f || U>=1.f) continue;
            const float Speed=4.f*U*(1.f-U);
            const float Band=FMath::Sin(17.f*U+J)+.37f*FMath::Sin(53.f*U+2.f*J);
            const float Drag=Speed*(.48f+.29f*Band);
            Grip[J]+=Speed*(J?42.f:29.f)*(1.f+.27f*Band)/SampleRate;
            if(Grip[J]>Load[J])
            {
                Grip[J]-=Load[J];
                Load[J]=Grain.FRandRange(.8f,1.17f);
                Slip[J]=Grain.FRandRange(.28f,.69f);
            }
            Strike+=Drag*(Slip[J]+.084f*Noise);
            Slip[J]*=.57f;
            // A dry, high overtone breaks up under changing load.
            const float Friction=FMath::Sin(8.7f*U+1.9f*J)+.21f*FMath::Sin(37.f*U);
            const float Hz=(J?367.f:587.f)+104.f*Friction-75.f*Speed+61.f*Strain;
            Phase[J]+=2.f*UE_PI*Hz/SampleRate;
            if(Phase[J]>2.f*UE_PI) Phase[J]-=2.f*UE_PI;
            const float Tone=FMath::Sin(Phase[J]+.32f*Strain);
            Squeak+=(.203f+.21f*Strain)*Drag*FMath::SmoothStep(-.31f,.91f,Friction)
                *(.77f*Tone+.23f*FMath::Sin(2.f*Phase[J]));
        }
        const auto Tap=[T](float When,float Width){return T<When?0.f:FMath::Exp((When-T)/Width);};
        const float Clank=Tap(.024f,.012f)+.61f*Tap(.109f,.021f)+.44f*Tap(.334f,.013f);
        const float Stop=Tap(OpenSeconds-.22f,.038f)+.64f*Tap(OpenSeconds-.11f,.026f);
        const float Bump=Noise*(.41f*Clank+.146f*Stop);
        float Sound=Oak.Ring(.18f*Strike+Bump)+Panel.Ring(.43f*Strike+Bump)
                   +Hinge.Ring(Strike+.66f*Bump)+Strap.Ring(Strike+.78f*Bump)
                   +Catch.Ring(.29f*Clank*Noise+.33f*Strike)+Squeak;
        if(I>1703) Sound+=Wave[I-1703]*(.21f/14200.f);
        Wave.Add(int16(14200.f*FMath::Tanh(Sound)));
    }
    return Wave;
}

void AWalker::StartGateSound()
{
    if(!Wind) return;
    if(!GateAudio.Num()) GateAudio=Orra::GateSound();
    GateSample=0;
}
