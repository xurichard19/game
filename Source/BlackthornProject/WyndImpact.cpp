#include "WyndImpact.h"
#include "Components/DecalComponent.h"
#include "Engine/World.h"
#include "Explorer.h"
#include "Materials/MaterialInterface.h"
#include "Survey.h"

namespace Wynd
{
    namespace
    {
        constexpr int32 MaxMarks=32;
        const FName ImpactTag(TEXT("WyndImpact"));
        using FMarks=TInlineComponentArray<UDecalComponent*,MaxMarks>;

        FMarks ActiveMarks(const AWalker* Walker)
        {
            FMarks Marks(Walker);
            Marks.RemoveAllSwap([](const UDecalComponent* Mark)
            {
                return !Mark->ComponentHasTag(ImpactTag);
            });
            return Marks;
        }
    }

    int32 CountImpacts(const AWalker* Walker)
    {
        return ActiveMarks(Walker).Num();
    }

    void ClearImpacts(AWalker* Walker)
    {
        for(auto* Mark:ActiveMarks(Walker)) Mark->DestroyComponent();
    }

    bool PlaceImpact(AWalker* Walker, FVector Eye, FVector Forward, FVector* OutPoint)
    {
        UWorld* World=Walker ? Walker->GetWorld() : nullptr;
        if(!World || !Forward.Normalize()) return false;

        FHitResult Hit;
        FCollisionQueryParams Query(SCENE_QUERY_STAT(WyndImpact),false,Walker);
        const FVector End=Eye+Forward*(Survey::Edge*Survey::WorldScale);
        if(!World->LineTraceSingleByChannel(Hit,Eye,End,ECC_Visibility,Query) || Hit.bStartPenetrating)
            return false;
        auto* Material=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_WyndImpact.M_WyndImpact"));
        if(!Material) return false;

        // New chips must cover older ones at the same location. Keep the list
        // on the walker so it cannot leak across worlds or survive a respawn.
        const FMarks Marks=ActiveMarks(Walker);
        UDecalComponent* Oldest=nullptr;
        int32 Order=0;
        for(auto* Mark:Marks)
        {
            if(!Oldest || Mark->SortOrder<Oldest->SortOrder) Oldest=Mark;
            Order=FMath::Max(Order,Mark->SortOrder+1);
        }
        if(Marks.Num()>=MaxMarks) Oldest->DestroyComponent();

        // Collision is often a box ahead of the visible boards, shelves or
        // masonry. Project along the original sightline so the mark lands at
        // the reticle on the rendered surface, including instanced fittings.
        const double Incidence=FMath::Max(.35,-FVector::DotProduct(Forward,Hit.ImpactNormal));
        const double Before=FMath::Min(Hit.Distance*.95,.43*Survey::WorldScale/Incidence);
        const double After=.68*Survey::WorldScale/Incidence;
        const FVector Center=Hit.ImpactPoint+Forward*((After-Before)*.5);
        FRandomStream Variation(HashCombine(GetTypeHash(FVector(Hit.ImpactPoint)),Order));
        FRotator Orientation=(-Forward).Rotation();
        Orientation.Roll=Variation.FRandRange(-180.f,180.f);
        const double Radius=Variation.FRandRange(.069f,.087f)*Survey::WorldScale;

        auto* Mark=NewObject<UDecalComponent>(Walker,NAME_None,RF_Transient);
        Mark->ComponentTags.Add(ImpactTag);
        Mark->SetAbsolute(true,true,true);
        Mark->SetWorldLocationAndRotation(Center,Orientation);
        Mark->DecalSize=FVector((After+Before)*.5,Radius,Radius);
        Mark->SetDecalMaterial(Material);
        Mark->SetFadeScreenSize(.0004f);
        Mark->SetSortOrder(Order);
        // The material uses the full lifetime for its opening dust and final
        // 1.5 s fade. Only the component should expire, never its owner.
        Mark->SetFadeOut(0.f,9.f,false);
        Mark->RegisterComponent();
        if(OutPoint) *OutPoint=Hit.ImpactPoint;
        return true;
    }
}
