#include "BayManeComponent.h"
#include "Survey.h"
#include "Components/SkinnedMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace
{
    struct FHairSite
    {
        FName Bone,Current,Previous;
        double Frequency,Drag,Inertia;
    };
    const FHairSite Sites[]={
        {TEXT("Forelock"),TEXT("Brow"),TEXT("PrevBrow"),3.15,.013,.15},
        {TEXT("ManeHigh"),TEXT("Crest"),TEXT("PrevCrest"),2.47,.020,.21},
        {TEXT("ManeMid"),TEXT("Ridge"),TEXT("PrevRidge"),2.12,.024,.22},
        {TEXT("ManeLow"),TEXT("Withers"),TEXT("PrevWithers"),2.74,.017,.19},
        {TEXT("TailTip"),TEXT("Switch"),TEXT("PrevSwitch"),1.38,.044,.25}
    };

    // Use the pressure front and prevailing direction of FirWind.hlsl.
    // Shorter eddies and the wake of a passer disturb loose ends locally.
    FVector BridgeAir(FVector P,double Time)
    {
        const double Phase=-.34*P.X+.18*P.Y+Time*1.16;
        const double Swell=.62+.38*FMath::Sin(.41*Phase+.09*P.Z);
        const double Push=Swell*(.37+FMath::Sin(Phase+.12*P.Z));
        const double Eddy=FMath::Sin(.79*P.X-.94*P.Y+.58*P.Z+Time*3.13);
        return FVector(.88,-.47,0.)*(1.3+3.35*Push+.72*Eddy)
              +FVector(.47,.88,0.)*(1.58*FMath::Sin(Phase*1.74+.65*Eddy)+.54*Eddy);
    }
}

UBayManeComponent::UBayManeComponent()
{
    PrimaryComponentTick.bCanEverTick=true;
    PrimaryComponentTick.TickGroup=TG_PostPhysics;
}

UBayManeComponent* UBayManeComponent::Attach(USkinnedMeshComponent* Horse,bool bVisit)
{
    if(!Horse || !Horse->GetMaterial(1)) return nullptr;
    for(const auto& Site:Sites)
        if(Horse->GetBoneIndex(Site.Bone)==INDEX_NONE) return nullptr;

    auto* Flow=NewObject<UBayManeComponent>(Horse->GetOwner());
    Flow->Mesh=Horse;
    Flow->Hair=Horse->CreateDynamicMaterialInstance(1);
    if(!Flow->Hair) return nullptr;
    Flow->bWalkUp=bVisit;
    Flow->Hair->SetScalarParameterValue(TEXT("LiveFlow"),1.f);
    Flow->AddTickPrerequisiteComponent(Horse);
    Flow->RegisterComponent();
    return Flow;
}

void UBayManeComponent::Stream(double Speed,double Cycle,double Bank,double Dt)
{
    // Drive the travelling ripple with actual forward speed, including
    // coasting and the jump. Let it decay after the last gallop stride.
    const double Power=Survey::Fade(2.4,10.3,Speed);
    StreamLoad=FMath::Lerp(StreamLoad,Power,1.-FMath::Exp(-(Power>StreamLoad?7.:4.8)*Dt));
    StreamPhase+=Dt*(5.8+1.12*Speed);
    const double Pulse=.89+.11*FMath::Cos(UE_TWO_PI*Cycle-.84);
    const FLinearColor Value(StreamLoad*Pulse,StreamPhase,-Bank);
    Hair->SetVectorParameterValue(TEXT("PrevSlipstream"),bWarm?StreamPose:Value);
    Hair->SetVectorParameterValue(TEXT("Slipstream"),Value);
    StreamPose=Value;
}

void UBayManeComponent::TickComponent(float Dt,ELevelTick Type,FActorComponentTickFunction* Tick)
{
    Super::TickComponent(Dt,Type,Tick);
    if(!IsValid(Mesh) || !Mesh->IsRegistered() || Dt<=0.f)
    {
        bWarm=false;
        return;
    }
    static_assert(UE_ARRAY_COUNT(Sites)==UE_ARRAY_COUNT(Locks));
    const FQuat Orientation=Mesh->GetComponentQuat();
    auto* Player=GetWorld()->GetFirstPlayerController();
    APawn* Walker=Player?Player->GetPawn():nullptr;
    if(bWalkUp && Player && Player->WasInputKeyJustPressed(EKeys::G)) Gust();
    const double Step=FMath::Min(double(Dt),.1);
    const int32 N=FMath::CeilToInt(Step*120.);
    const double H=Step/N;
    const double Pulse=FMath::SmoothStep(0.,.18,Burst)*(1.-FMath::SmoothStep(.42,1.14,Burst));
    Time+=Step;
    Burst+=Step;

    for(int32 I=0;I<UE_ARRAY_COUNT(Sites);++I)
    {
        auto& Lock=Locks[I];
        const auto& Site=Sites[I];
        const FVector P=Mesh->GetBoneLocation(Site.Bone)/Survey::WorldScale;
        const FVector Change=P-Lock.Last;
        const bool Reset=!bWarm || Dt>.1f || Change.Size()>FMath::Max(.35,16.*Dt);
        if(Reset) Lock=FLock();
        Lock.Last=P;

        // Measure motion at the actual skinned tip. Acceleration, including
        // a head turn or sudden stop, gives the free end an opposite impulse.
        const FVector Velocity=Reset?FVector::ZeroVector:Change/Dt;
        const FVector Delta=(Velocity-Lock.Speed)*(1.-FMath::Exp(-Step*30.));
        Lock.Speed+=Delta;
        Lock.Rate-=Delta.GetClampedToMaxSize(4.)*Site.Inertia;

        FVector Air=bSheltered?FVector::ZeroVector:BridgeAir(P,Time);
        if(Walker && Walker!=GetOwner() && Walker!=GetOwner()->GetInstigator())
        {
            const FVector Away=P-Walker->GetActorLocation()/Survey::WorldScale;
            const double Near=1.-FMath::SmoothStep(.46,1.52,Away.Size2D());
            const FVector Passing=Walker->GetVelocity()/Survey::WorldScale;
            Air+=Near*(.72*Passing+Away.GetSafeNormal2D()*Passing.Size2D()*.66);
        }
        Air+=Orientation.RotateVector(FVector(-5.9,-5.4,0.))*Pulse;
        const FVector Flow=Orientation.UnrotateVector(Air-Lock.Speed);
        FVector Goal=Flow*Site.Drag;
        const double Force=Goal.Size2D();
        if(I==0)
        {
            // Forelock slides across the brow and lifts away from the face.
            Goal=FVector(.27*Force,Goal.Y-.37*Goal.X,.17*Force);
        }
        else if(I==4)
        {
            // The rump stops forward travel. The long switch lifts as it arcs.
            Goal=FVector(FMath::Min(.025,Goal.X),Goal.Y,.32*Force);
        }
        else
        {
            Goal.X-=.27*FMath::Abs(Goal.Y);
            Goal.Z=.29*Force+.10*Goal.Z;
            // Compress strong wind gradually, leaving spring travel for
            // head motion and individual impacts even at a gallop.
            const double Crosswind=FMath::Abs(Goal.Y)/FMath::Max(Force,.001);
            const double Length=FMath::Lerp(.143,.081,FMath::SmoothStep(.13,.54,Crosswind));
            Goal/=FMath::Sqrt(1.+Goal.SizeSquared()/FMath::Square(Length));
        }
        const FVector Rest=Orientation.RotateVector(Goal);
        const double W=UE_TWO_PI*Site.Frequency;
        // Integrate in short steps, even on slow frames. A loaded scene,
        // teleport or camera cut must never throw a lock across the horse.
        for(int32 J=0;J<N;++J)
        {
            const double Damping=I>0 && I<4?1.62:1.24;
            Lock.Rate+=((Rest-Lock.Offset)*(W*W)-Lock.Rate*(Damping*W))*H;
            Lock.Offset+=Lock.Rate*H;
        }
        const double Limit=I==4?.245:I==0?.072:.16;
        Lock.Offset=Lock.Offset.GetClampedToMaxSize(Limit);
        const FVector Local=Orientation.UnrotateVector(Lock.Offset);
        const FLinearColor Value(Local.X,Local.Y,Local.Z,1.f);
        Hair->SetVectorParameterValue(Site.Previous,Reset?Value:Lock.Sent);
        Hair->SetVectorParameterValue(Site.Current,Value);
        Lock.Sent=Value;
    }
    bWarm=true;
}

double UBayManeComponent::ManeReach() const
{
    return Locks[2].Offset.Size();
}

double UBayManeComponent::TailReach() const
{
    return Locks[4].Offset.Size();
}
