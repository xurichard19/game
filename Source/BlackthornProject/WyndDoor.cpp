#include "Explorer.h"
#include "GroundsMode.h"
#include "WyndFire.h"
#include "Camera/CameraTypes.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"

// The street and room have independent collision. Move the camera to the
// oak panel, change landings while the panel fills the lens, then swing
// it away on its pintle and walk through the opening in the destination.
struct FWyndStep
{
    const FWyndDoor* Door;
    bool Leaving;
    float Time=0.f;
    TWeakObjectPtr<UStaticMeshComponent> Leaf;
    TWeakObjectPtr<UPointLightComponent> Fill;
    static constexpr float Unlatch=.42f;
    static constexpr float Finish=1.55f;
};

UStaticMeshComponent* AGroundsMode::WyndLeaf() const { return HouseLeaf.Get(); }

void AWalker::CalcCamera(float Dt,FMinimalViewInfo& ViewInfo)
{
    Super::CalcCamera(Dt,ViewInfo);
    if(Sidearm) ViewInfo.PerspectiveNearClipPlane=2.f;
    if(const auto* PC=Cast<ARoamController>(GetController())) PC->ThresholdCamera(ViewInfo);
}

void ARoamController::StartWyndDoor(const FWyndDoor& Door)
{
    HouseStep=MakeShared<FWyndStep>();
    HouseStep->Door=&Door;
    HouseStep->Leaving=Room()==EOrraRoom::Wynd;
    Wynd::LatchSound(GetPawn());
}

void ARoamController::MoveWyndDoor(float Dt)
{
    auto& Step=*HouseStep;
    const auto& D=*Step.Door;
    const float End=FWyndStep::Finish, Cut=FWyndStep::Unlatch;
    const float Previous=Step.Time;
    Step.Time+=FMath::Min(.08f,Dt);
    if(Previous<Cut && Step.Time>=Cut)
    {
        auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
        UStaticMesh* Mesh=Step.Leaving && Mode->WyndLeaf()?Mode->WyndLeaf()->GetStaticMesh():nullptr;
        if(!CrossThreshold(D)) { HouseStep.Reset(); return; }
        if(Step.Leaving && Mesh)
        {
            auto* Oak=NewObject<UStaticMeshComponent>(GetPawn());
            Oak->SetMobility(EComponentMobility::Movable);
            Oak->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Oak->SetCanEverAffectNavigation(false);
            Oak->SetStaticMesh(Mesh);
            const FVector Pin=D.Sill+D.Out*.95+(FVector::UpVector^D.Out)*.661;
            Oak->SetWorldLocationAndRotation(Pin*Survey::WorldScale,D.View(0,0));
            Oak->RegisterComponent();
            Step.Leaf=Oak;
        }
        else if(!Step.Leaving)
        {
            Step.Leaf=Mode->WyndLeaf();
            auto* Glow=NewObject<UPointLightComponent>(GetPawn());
            Glow->SetMobility(EComponentMobility::Movable);
            Glow->SetWorldLocation(D.Inside(-1.22,D.Jamb()+.46,1.94)*Survey::WorldScale);
            Glow->SetIntensityUnits(ELightUnits::Lumens);
            Glow->SetLightColor(FLinearColor(1.f,.68f,.44f),false);
            Glow->SetAttenuationRadius(345.f);
            Glow->SetSourceRadius(28.f);
            Glow->SetCastShadows(false);
            Glow->RegisterComponent();
            Step.Fill=Glow;
        }
    }
    if(auto* Leaf=Step.Leaf.Get())
    {
        const float Swing=FMath::SmoothStep(Cut,1.04f,Step.Time);
        const float Weight=88.f*Swing+2.1f*FMath::Exp(-FMath::Square((Step.Time-1.05f)*15.f));
        Leaf->SetWorldRotation(D.View(0,Step.Leaving?Weight:-Weight));
    }
    if(auto* Glow=Step.Fill.Get())
        Glow->SetIntensity(23.f*(1.f-FMath::SmoothStep(.68f,1.30f,Step.Time)));
    if(Step.Time<End) return;
    if(auto* Leaf=Step.Leaf.Get())
    {
        if(Step.Leaving) Leaf->DestroyComponent();
        else Leaf->SetRelativeRotation(FRotator::ZeroRotator);
    }
    if(auto* Glow=Step.Fill.Get()) Glow->DestroyComponent();
    HouseStep.Reset();
}

void ARoamController::ThresholdCamera(FMinimalViewInfo& View) const
{
    if(!HouseStep) return;
    const auto& Step=*HouseStep;
    const auto& D=*Step.Door;
    const double T=Step.Time;
    const bool Out=Step.Leaving;
    const bool Approach=T<FWyndStep::Unlatch;
    const double Progress=Approach?FMath::SmoothStep(0.,double(FWyndStep::Unlatch),T):
        1.-FMath::SmoothStep(.69,double(FWyndStep::Finish),T);
    const FVector Close=(Out==Approach)
        ? D.Inside(Out?.51:-.655,D.Jamb()+(Out?0.:.18),1.38)
        : D.Sill+D.Out*(Out?.49:.64)+FVector::UpVector*1.38;
    const FRotator Face=D.View(-10.,Out?180.:0.);
    View.Location=FMath::Lerp(View.Location,Close*Survey::WorldScale,Progress);
    View.Rotation=FQuat::Slerp(View.Rotation.Quaternion(),Face.Quaternion(),Progress).Rotator();
    // A single footfall over the raised sill. Do not disturb the capsule.
    View.Location.Z-=2.7*FMath::Sin(Progress*UE_DOUBLE_PI)*FMath::Sin(Progress*UE_DOUBLE_PI);
}
