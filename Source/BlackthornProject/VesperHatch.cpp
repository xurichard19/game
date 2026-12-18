#include "VesperHatch.h"
#include "WyndImpact.h"
#include "WyndFire.h"
#include "Survey.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Actor.h"

UVesperHatch::UVesperHatch()
{
    PrimaryComponentTick.bCanEverTick=true;
    PrimaryComponentTick.bStartWithTickEnabled=false;
}

void UVesperHatch::Fit(AActor* Interior,UMaterialInterface* Finish)
{
    using namespace Vesper;
    auto* Model=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Workshop/ValeHatchLeaf.ValeHatchLeaf"));
    auto* Hatch=NewObject<UVesperHatch>(Interior);
    auto* Root=Interior->GetRootComponent();
    auto Panel=[&](bool Second)
    {
        auto* Leaf=NewObject<UStaticMeshComponent>(Interior);
        Leaf->SetupAttachment(Root);
        Leaf->SetMobility(EComponentMobility::Movable);
        Leaf->SetRelativeLocationAndRotation(FVector(Mid,Second?Right:Left,0.)*Survey::WorldScale,
                                              FRotator(0.,Second?180.:0.,0.));
        Leaf->SetCanEverAffectNavigation(false);
        Leaf->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Leaf->SetStaticMesh(Model);
        Leaf->SetMaterial(0,Finish);
        Leaf->RegisterComponent();

        auto* Oak=NewObject<UBoxComponent>(Interior);
        Oak->SetupAttachment(Leaf);
        Oak->SetMobility(EComponentMobility::Movable);
        Oak->InitBoxExtent(FVector(1.72,.43,.055)*Survey::WorldScale);
        Oak->SetRelativeLocation(FVector(0.,.44,-.057)*Survey::WorldScale);
        Oak->SetCollisionProfileName(TEXT("BlockAllDynamic"));
        Oak->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        Oak->SetGenerateOverlapEvents(false);
        Oak->SetCanEverAffectNavigation(false);
        Oak->CanCharacterStepUpOn=ECB_No;
        Oak->ComponentTags.Add(Wynd::WoodTag);
        Oak->RegisterComponent();
        return Leaf;
    };
    Hatch->NearLeaf=Panel(false);
    Hatch->FarLeaf=Panel(true);
    // Bridge the seam for feet until both leaves are out of the way.
    auto* Cover=NewObject<UBoxComponent>(Interior);
    Cover->SetupAttachment(Root);
    Cover->SetMobility(EComponentMobility::Movable);
    Cover->InitBoxExtent(FVector((End-Head)*.5,(Right-Left)*.5,.06)*Survey::WorldScale);
    Cover->SetRelativeLocation(FVector(Mid,Centre,-.056)*Survey::WorldScale);
    Cover->SetGenerateOverlapEvents(false);
    Cover->SetCanEverAffectNavigation(false);
    Cover->SetCollisionProfileName(TEXT("BlockAllDynamic"));
    Cover->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    Cover->ComponentTags.Add(Wynd::WoodTag);
    Cover->RegisterComponent();
    Hatch->Lid=Cover;
    Hatch->RegisterComponent();
}

bool UVesperHatch::CanOpen(FVector Feet,FVector Look) const
{
    using namespace Vesper;
    if(Time>=0. || Feet.Z<.48 || Look.Z>-.17) return false;
    // The two panels swing up along their outer edges. Do not raise
    // either one through the player or offer the action from the cellar.
    const FVector Target(FMath::Clamp(Feet.X,Head,End),FMath::Clamp(Feet.Y,Left,Right),0.);
    const double Gap=FVector::Dist2D(Feet,Target);
    if(Gap<.39 || Gap>1.85) return false;
    const FVector Eye(Feet.X,Feet.Y,Feet.Z+.63);
    const FVector P=Eye-Look*(Eye.Z/Look.Z);
    return P.X>Head-.38 && P.X<End+.38 && P.Y>Left-.33 && P.Y<Right+.33;
}

bool UVesperHatch::Open(AActor* Walker)
{
    if(Time>=0.) return false;
    Time=0.f;
    Wynd::LatchSound(Walker);
    SetComponentTickEnabled(true);
    return true;
}

void UVesperHatch::TickComponent(float Dt,ELevelTick Type,FActorComponentTickFunction* Tick)
{
    Super::TickComponent(Dt,Type,Tick);
    Time=FMath::Min(Time+Dt,Duration);
    auto Swing=[](float T)
    {
        return -101.f*FMath::SmoothStep(.07f,.76f,T)+4.f*FMath::SmoothStep(.76f,.91f,T);
    };
    NearLeaf->SetRelativeRotation(FRotator(0.,0.,Swing(Time)));
    FarLeaf->SetRelativeRotation(FRotator(0.,180.,Swing(Time-.16f)));
    if(IsOpen())
    {
        Lid->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        SetComponentTickEnabled(false);
    }
}
