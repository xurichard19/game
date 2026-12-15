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
        enum class EMark { Chip, SwipeLeft, SwipeRight };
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

    static bool PlaceMark(AWalker* Walker, FVector Eye, FVector Forward, EMark Kind, FVector* OutPoint)
    {
        UWorld* World=Walker ? Walker->GetWorld() : nullptr;
        if(!World || !Forward.Normalize()) return false;

        FHitResult Hit;
        FCollisionQueryParams Query(SCENE_QUERY_STAT(WyndImpact),false,Walker);
        const bool Slash=Kind!=EMark::Chip;
        const double Reach=Slash?1.25:Survey::Edge;
        const FVector End=Eye+Forward*(Reach*Survey::WorldScale);
        if(!World->LineTraceSingleByChannel(Hit,Eye,End,ECC_Visibility,Query) || Hit.bStartPenetrating)
            return false;
        auto* Material=LoadObject<UMaterialInterface>(nullptr,Slash?
            TEXT("/Game/Materials/M_WyndSlash.M_WyndSlash"):TEXT("/Game/Materials/M_WyndImpact.M_WyndImpact"));
        if(!Material) return false;

        // New marks cover older ones at the same location. Keep the list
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
        const double Before=FMath::Min(Hit.Distance*.95,(Slash?.22:.43)*Survey::WorldScale/Incidence);
        const double After=(Slash?.42:.68)*Survey::WorldScale/Incidence;
        const FVector Center=Hit.ImpactPoint+Forward*((After-Before)*.5);
        FRandomStream Variation(HashCombine(GetTypeHash(FVector(Hit.ImpactPoint)),Order));
        FRotator Orientation=(-Forward).Rotation();
        double HalfLength,HalfWidth;
        if(Slash)
        {
            // The decal faces the camera. Reverse the tapered stroke on
            // the same diagonal when the knight's hand comes back up.
            const double Tilt=Variation.FRandRange(24.f,34.f);
            Orientation.Roll=Kind==EMark::SwipeLeft?Tilt:180.+Tilt;
            HalfLength=Variation.FRandRange(.155f,.185f)*FMath::Sqrt(Incidence);
            HalfWidth=.026;
        }
        else
        {
            Orientation.Roll=Variation.FRandRange(-180.f,180.f);
            HalfLength=HalfWidth=Variation.FRandRange(.069f,.087f);
        }

        auto* Mark=NewObject<UDecalComponent>(Walker,NAME_None,RF_Transient);
        Mark->ComponentTags.Add(ImpactTag);
        Mark->SetAbsolute(true,true,true);
        Mark->SetWorldLocationAndRotation(Center,Orientation);
        Mark->DecalSize=FVector((After+Before)*.5,HalfLength*Survey::WorldScale,HalfWidth*Survey::WorldScale);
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

    bool PlaceImpact(AWalker* Walker, FVector Eye, FVector Forward, FVector* OutPoint)
    {
        return PlaceMark(Walker,Eye,Forward,EMark::Chip,OutPoint);
    }

    bool PlaceSlash(AWalker* Walker, FVector Eye, FVector Forward, bool Reverse, FVector* OutPoint)
    {
        return PlaceMark(Walker,Eye,Forward,Reverse?EMark::SwipeRight:EMark::SwipeLeft,OutPoint);
    }
}
