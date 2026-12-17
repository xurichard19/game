#pragma once
#include "CoreMinimal.h"
#include "Survey.h"

struct FVaultedRoom;

namespace BlackKeep::Turnpike
{
    // Same dimensions as ValeVise.py. Two flat 60 degree landings
    // straddle the common entrance. Between them lie 55 stone treads.
    inline constexpr int Treads=55;
    inline constexpr double Start=UE_DOUBLE_PI*7./6.;
    inline constexpr double Turn=UE_DOUBLE_PI/15.;
    inline constexpr double Rise=Survey::KeepRise/Treads;
    inline constexpr double Drum=2.56;
    inline FVector Centre(double Side) { return {44.6,15.6*Side,0.}; }
    inline FVector At(double Side,double I,double Radius=1.62)
    {
        const double A=Start+Turn*I;
        return Centre(Side)+FVector(Radius*FMath::Cos(A),Radius*FMath::Sin(A),
                                   FMath::Clamp(I,0.,double(Treads))*Rise);
    }
    void Build(FVaultedRoom& R);
}
