#pragma once

#include "CoreMinimal.h"

class AWalker;

namespace Wynd
{
    // Eye and OutPoint are world centimetres. Forward is the unit view direction.
    bool PlaceImpact(AWalker* Walker, FVector Eye, FVector Forward, FVector* OutPoint=nullptr);
    int32 CountImpacts(const AWalker* Walker);
    void ClearImpacts(AWalker* Walker);
}
