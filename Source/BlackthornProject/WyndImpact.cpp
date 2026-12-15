#include "WyndImpact.h"
#include "Components/BoxComponent.h"
#include "Components/DecalComponent.h"
#include "Engine/World.h"
#include "Explorer.h"
#include "GroundsMode.h"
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

        bool TraceMark(const AWalker* Walker, FVector Eye, FVector& Forward, double Reach, FHitResult& Hit)
        {
            UWorld* World=Walker ? Walker->GetWorld() : nullptr;
            if(!World || !Forward.Normalize()) return false;
            FCollisionQueryParams Query(SCENE_QUERY_STAT(WyndImpact),false,Walker);
            const FVector End=Eye+Forward*(Reach*Survey::WorldScale);
            return World->LineTraceSingleByChannel(Hit,Eye,End,ECC_Visibility,Query) && !Hit.bStartPenetrating;
        }

        EHitSurface SurfaceAt(const AWalker* Walker,const FHitResult& Hit)
        {
            if(const auto* Part=Hit.GetComponent())
            {
                if(Part->ComponentHasTag(MetalTag)) return EHitSurface::Metal;
                if(Part->ComponentHasTag(WoodTag)) return EHitSurface::Wood;
            }
            // A door leaf shares its wall's blocker. Resolve just the opening
            // against the same surveyed jamb on either side of the threshold.
            const auto* Mode=Walker->GetWorld()->GetAuthGameMode<AGroundsMode>();
            const FVector At=Hit.ImpactPoint/Survey::WorldScale;
            if(Mode)
            {
                const auto* Inside=Mode->OccupiedHome();
                for(const auto& Door:Mode->WyndHomes())
                {
                    if(Inside && &Door!=Inside) continue;
                    const FVector D=At-(Inside?Door.Inside(0.,Door.Jamb(),0.):Door.Sill);
                    if(D.Z>=0. && D.Z<2.36 && FMath::Abs(D|Door.Out)<.36 &&
                       FMath::Abs(D|(FVector::UpVector^Door.Out))<.67)
                        return EHitSurface::Wood;
                }
            }
            return EHitSurface::Stone;
        }

        double SlashDepth(const FHitResult& Hit, FVector Forward, double Incidence)
        {
            // Allow for the recessed display and fittings, but stop at the
            // end of the original trace even when looking along the wall.
            double Depth=FMath::Min(.42*Survey::WorldScale/Incidence,SlashReach*Survey::WorldScale-Hit.Distance);
            if(const auto* Box=Cast<UBoxComponent>(Hit.GetComponent()))
            {
                // A thin prop may have another wall just behind it. Clip to
                // the first exit from its own box, in the prop's local axes.
                const FTransform& Frame=Box->GetComponentTransform();
                const FVector At=Frame.InverseTransformPosition(Hit.ImpactPoint);
                const FVector Ray=Frame.InverseTransformVector(Forward);
                const FVector Extent=Box->GetUnscaledBoxExtent();
                for(int Axis=0;Axis<3;++Axis)
                {
                    if(FMath::IsNearlyZero(Ray[Axis])) continue;
                    const double Exit=Ray[Axis]>0. ? Extent[Axis] : -Extent[Axis];
                    Depth=FMath::Min(Depth,(Exit-At[Axis])/Ray[Axis]);
                }
            }
            return FMath::Max(0.,Depth);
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

    static bool PlaceMark(AWalker* Walker, FVector Eye, FVector Forward, EMark Kind, FVector* OutPoint,
                          EHitSurface* Surface=nullptr)
    {
        FHitResult Hit;
        const bool Slash=Kind!=EMark::Chip;
        if(!TraceMark(Walker,Eye,Forward,Slash?SlashReach:Survey::Edge,Hit)) return false;
        if(OutPoint) *OutPoint=Hit.ImpactPoint;
        if(Surface) *Surface=SurfaceAt(Walker,Hit);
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
        const double After=Slash?SlashDepth(Hit,Forward,Incidence):.68*Survey::WorldScale/Incidence;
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
        return true;
    }

    EHitSurface PlaceImpact(AWalker* Walker, FVector Eye, FVector Forward, FVector& OutPoint)
    {
        EHitSurface Surface=EHitSurface::Miss;
        PlaceMark(Walker,Eye,Forward,EMark::Chip,&OutPoint,&Surface);
        return Surface;
    }

    bool CanPlaceSlash(const AWalker* Walker, FVector Eye, FVector Forward, FVector* OutPoint)
    {
        FHitResult Hit;
        if(!TraceMark(Walker,Eye,Forward,SlashReach,Hit)) return false;
        if(OutPoint) *OutPoint=Hit.ImpactPoint;
        return true;
    }

    bool PlaceSlash(AWalker* Walker, FVector Eye, FVector Forward, bool Reverse, FVector* OutPoint)
    {
        return PlaceMark(Walker,Eye,Forward,Reverse?EMark::SwipeRight:EMark::SwipeLeft,OutPoint);
    }
}
