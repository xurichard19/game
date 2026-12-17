#include "Orra.h"
#include "WyndImpact.h"
#include "Explorer.h"
#include "GroundsMode.h"
#include "Components/PointLightComponent.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace
{
    // Start the latch-side leaf a little earlier. The sound uses the
    // same clock as the timber, including the two separate end stops.
    constexpr float HingeStart(int I) { return .01f+.04f*I; }
    constexpr float HingeStop(int I) { return Orra::OpenSeconds-.065f*(1-I); }

    // A query box on the hinge moves with the boards. A player can follow
    // the widening gap as soon as the capsule clears both leaves.
    void PanelCollision(UStaticMeshComponent* Oak,FVector Centre,FVector Extent)
    {
        auto* Panel=NewObject<UBoxComponent>(Oak->GetOwner());
        Panel->SetMobility(EComponentMobility::Movable);
        Panel->SetupAttachment(Oak);
        Panel->SetRelativeLocation(Centre*Survey::WorldScale);
        Panel->InitBoxExtent(Extent*Survey::WorldScale);
        Panel->SetCanEverAffectNavigation(false);
        Panel->SetGenerateOverlapEvents(false);
        Panel->SetCollisionProfileName(TEXT("BlockAllDynamic"));
        Panel->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        Panel->CanCharacterStepUpOn=ECB_No;
        Panel->ComponentTags.Add(Wynd::WoodTag);
        Panel->RegisterComponent();
    }
}

// Each leaf has an origin on its pintles in the appropriate facade.
// The landing and its existing continuous collision remain in the valley.
void AGroundsMode::BuildPortal(AActor* Estate,bool Keep)
{
    const FRotator Facing(0.,Keep?180.:-90.,0.);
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
        if(Keep)
        {
            GateLeaves.Add(Oak);
            PanelCollision(Oak,{.09,-S*1.162,3.},{.14,1.162,3.});
        }
        else
        {
            WestLeaves.Add(Oak);
            PanelCollision(Oak,{.18,-S*1.335,2.46},{.17,1.345,2.44});
        }
    }
    if(!Keep) return;
    GateLight=NewObject<UPointLightComponent>(Estate);
    GateLight->SetupAttachment(Estate->GetRootComponent());
    GateLight->SetRelativeLocation((BlackKeep::Gate()+FVector(2.5,0.,3.2))*Survey::WorldScale);
    GateLight->SetMobility(EComponentMobility::Movable);
    GateLight->SetIntensityUnits(ELightUnits::Lumens);
    GateLight->SetIntensity(124.f);
    GateLight->SetAttenuationRadius(530.f);
    GateLight->SetLightColor(FLinearColor(1.f,.41f,.14f));
    GateLight->SetCastShadows(false);
    GateLight->SetVisibility(false);
    GateLight->RegisterComponent();
}

void AGroundsMode::BuildCryptDoor()
{
    for(double S:{1.,-1.})
    {
        const TCHAR* Path=S>0.?TEXT("/Game/Workshop/ValeOrraCryptL.ValeOrraCryptL"):
                               TEXT("/Game/Workshop/ValeOrraCryptR.ValeOrraCryptR");
        auto* Mesh=LoadObject<UStaticMesh>(nullptr,Path);
        if(!Mesh)
        {
            UE_LOG(LogTemp,Error,TEXT("BLACKTHORN_MISSING %s"),Path);
            continue;
        }
        auto* Oak=NewObject<UStaticMeshComponent>(Nave);
        Oak->SetupAttachment(Nave->GetRootComponent());
        Oak->SetMobility(EComponentMobility::Movable);
        Oak->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Oak->SetCanEverAffectNavigation(false);
        Oak->SetStaticMesh(Mesh);
        Oak->SetMaterial(0,ChurchMaterial);
        // Retain the surveyed pintle, but let the doors rotate rigidly in
        // world space under the nave's non-uniform architectural scale.
        Oak->SetAbsolute(false,true,true);
        Oak->SetRelativeLocation(FVector(55.+S*1.047,18.91,0.)*Survey::WorldScale);
        const FVector Scale=Orra::NaveScale();
        Oak->SetRelativeScale3D({Scale.Y,Scale.X,Scale.Z});
        Oak->RegisterComponent();
        CryptLeaves.Add(Oak);
        PanelCollision(Oak,{.0645,-S*.5235,1.29},{.055,.5235,1.28});
    }
}

void AGroundsMode::SwingChurch(bool Crypt,float Seconds)
{
    auto& Leaves=Crypt?CryptLeaves:WestLeaves;
    for(int I=0;I<Leaves.Num();++I)
    {
        const float T=FMath::SmoothStep(HingeStart(I),HingeStop(I),Seconds);
        Leaves[I]->SetRelativeRotation(FRotator(0.,(Crypt?0.:-90.)+(I?90.:-90.)*T,0.));
    }
}

void AGroundsMode::SwingGate(float Seconds)
{
    for(int I=0;I<GateLeaves.Num();++I)
    {
        const float T=FMath::SmoothStep(HingeStart(I),HingeStop(I),Seconds);
        GateLeaves[I]->SetRelativeRotation(FRotator(0.,180.+(I?84.:-84.)*T,0.));
    }
    if(GateLight) GateLight->SetVisibility(Seconds>.06f);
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
    constexpr int Samples=int((OpenSeconds+.44f)*SampleRate);
    Wave.Reserve(Samples);
    float Grip[2]={},Slip[2]={},Load[2]={1.f,1.f},Phase[2]={},Strain=0.f;
    for(int I=0;I<Samples;++I)
    {
        const float T=float(I)/SampleRate;
        const float Noise=Grain.FRandRange(-1.f,1.f);
        float Strike=0.f,Squeak=0.f;
        Strain+=.035f*(Noise-Strain);
        for(int J=0;J<2;++J)
        {
            const float U=(T-HingeStart(J))/(HingeStop(J)-HingeStart(J));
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
        const float Clank=Tap(.004f,.012f)+.61f*Tap(HingeStart(0),.021f)+.44f*Tap(HingeStart(1),.013f);
        const float Stop=Tap(HingeStop(0),.038f)+.64f*Tap(HingeStop(1),.026f);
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
