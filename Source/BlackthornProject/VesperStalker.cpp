#include "VesperStalker.h"
#include "Survey.h"
#include "Components/CapsuleComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Actor.h"

UVesperStalker* UVesperStalker::Station(AActor* Interior,FVector Feet,double Yaw)
{
    // The upright sculpt stands with his hands behind his back. Keep the
    // original bind pose and both boots planted throughout the visit.
    auto* Body=LoadObject<USkeletalMesh>(nullptr,TEXT("/Game/Figures/ValeWatchman_Body.ValeWatchman_Body"));
    auto* Portrait=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Workshop/ValeVesperFace.ValeVesperFace"));
    const int32 Joint=Body?Body->GetRefSkeleton().FindBoneIndex(TEXT("Head")):INDEX_NONE;
    if(!Portrait || Joint==INDEX_NONE)
    {
        UE_LOG(LogTemp,Error,TEXT("BLACKTHORN_MISSING Vesper resident or portrait"));
        return nullptr;
    }

    auto* Resident=NewObject<UVesperStalker>(Interior);
    Resident->SetupAttachment(Interior->GetRootComponent());
    Resident->SetMobility(EComponentMobility::Movable);
    Resident->SetRelativeLocationAndRotation(Feet*Survey::WorldScale,FRotator(0.,Yaw,0.));
    Resident->SetCanEverAffectNavigation(false);
    Resident->SetGenerateOverlapEvents(false);
    Resident->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Resident->SetSkinnedAssetAndUpdate(Body);
    Resident->SetCastContactShadow(true);
    Resident->SetLightingChannels(true,true,false);
    Resident->RegisterComponent();
    Resident->SetComponentTickEnabled(false);
    Resident->Head=Joint;
    Resident->BoneSpaceTransforms=Body->GetRefSkeleton().GetRefBonePose();
    Resident->MarkRefreshTransformDirty();
    Resident->RefreshBoneTransforms();

    // The grin is baked about the upright model's head joint.
    // Attach it in component space, independent of the head's hidden scale.
    auto* Face=NewObject<UStaticMeshComponent>(Interior);
    Resident->Grin=Face;
    Face->SetupAttachment(Resident);
    Face->SetMobility(EComponentMobility::Movable);
    Face->SetRelativeTransform(Resident->GetComponentSpaceTransforms()[Joint]);
    Face->SetCanEverAffectNavigation(false);
    Face->SetGenerateOverlapEvents(false);
    Face->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Face->SetStaticMesh(Portrait);
    Face->SetCastContactShadow(true);
    Face->SetLightingChannels(true,true,false);
    Face->SetVisibility(false);
    Face->RegisterComponent();

    // A small reflection from the opening beside the screen. Channel one
    // keeps the fill off the boards, smoke and the rest of the room.
    auto* Bounce=NewObject<UPointLightComponent>(Interior);
    Resident->Catchlight=Bounce;
    Bounce->SetupAttachment(Resident);
    Bounce->SetMobility(EComponentMobility::Movable);
    Bounce->SetRelativeLocation(FVector(.82,.67,2.045)*Survey::WorldScale);
    Bounce->SetLightingChannels(false,true,false);
    Bounce->SetCastShadows(false);
    Bounce->SetVolumetricScatteringIntensity(0.f);
    Bounce->SetIndirectLightingIntensity(0.f);
    Bounce->SetIntensityUnits(ELightUnits::Lumens);
    Bounce->SetSourceRadius(17.f);
    Bounce->SetAttenuationRadius(164.f);
    Bounce->SetIntensity(0.f);
    Bounce->RegisterComponent();

    // Centre on the planted boots. Only movement is blocked, as for the doctor.
    auto* Solid=NewObject<UCapsuleComponent>(Interior);
    Solid->SetupAttachment(Resident);
    Solid->SetMobility(EComponentMobility::Movable);
    Solid->SetRelativeLocation(FVector(0.,0.,.95)*Survey::WorldScale);
    Solid->InitCapsuleSize(34.f,95.f);
    Solid->SetCanEverAffectNavigation(false);
    Solid->SetGenerateOverlapEvents(false);
    Solid->SetCollisionResponseToAllChannels(ECR_Ignore);
    Solid->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
    Solid->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    Solid->RegisterComponent();
    return Resident;
}

void UVesperStalker::SetNight(bool Night)
{
    // LightWynd calls this once on entry and whenever the sky changes.
    BoneSpaceTransforms[Head].SetScale3D(Night?FVector::ZeroVector:FVector::OneVector);
    MarkRefreshTransformDirty();
    RefreshBoneTransforms();
    Grin->SetVisibility(Night);
    Catchlight->SetLightColor(Night?FLinearColor(.59f,.73f,1.f):FLinearColor(1.f,.81f,.65f),false);
    Catchlight->SetIntensity(Night?9.f:7.5f);
}

bool UVesperStalker::HasExpression(bool Night) const
{
    return IsVisible() && Grin && Grin->IsVisible()==Night &&
        BoneSpaceTransforms.IsValidIndex(Head) &&
        BoneSpaceTransforms[Head].GetScale3D().Equals(Night?FVector::ZeroVector:FVector::OneVector);
}
