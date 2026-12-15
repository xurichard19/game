#pragma once

#include "CoreMinimal.h"

class AWalker;

namespace Wynd
{
    inline constexpr double SlashReach=5./3.; // Survey metres along the centre ray.
    enum class EHitSurface : uint8 { Stone,Wood,Metal,Miss };
    inline const FName WoodTag(TEXT("WyndWood")),MetalTag(TEXT("WyndMetal"));
    inline constexpr const TCHAR* ImpactCues[]={
        TEXT("ImpactStoneA"),TEXT("ImpactStoneB"),TEXT("ImpactStoneC"),
        TEXT("ImpactWoodA"),TEXT("ImpactWoodB"),TEXT("ImpactWoodC"),
        TEXT("ImpactMetalA"),TEXT("ImpactMetalB"),TEXT("ImpactMetalC")
    };
    inline constexpr int32 Variations=3;
    static_assert(UE_ARRAY_COUNT(ImpactCues)==int32(EHitSurface::Miss)*Variations);

    // Eye and OutPoint are world centimetres. Forward is the unit view direction.
    EHitSurface PlaceImpact(AWalker* Walker, FVector Eye, FVector Forward, FVector& OutPoint);
    // Same first-contact query as PlaceSlash, without creating a mark.
    bool CanPlaceSlash(const AWalker* Walker, FVector Eye, FVector Forward, FVector* OutPoint=nullptr);
    bool PlaceSlash(AWalker* Walker, FVector Eye, FVector Forward, bool Reverse, FVector* OutPoint=nullptr);
    int32 CountImpacts(const AWalker* Walker);
    void ClearImpacts(AWalker* Walker);
}
