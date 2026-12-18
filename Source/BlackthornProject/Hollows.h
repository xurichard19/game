#pragma once
#include "CoreMinimal.h"
#include "Survey.h"

namespace Masonry { struct FWorkshop; }
namespace Hollows
{
    bool InBlackMere(FVector P);
    float SkyCover(FVector P);
    inline bool UnderHill(FVector P)
    {
        return P.Y< -280. && P.Y> -460. && P.X>160. && P.X<350.
            && P.Z+2.5<Survey::Elevation(P.X,P.Y);
    }
    void Build(AActor* Estate,Masonry::FWorkshop& Kit);
    // The pool discs sit inside the shell. The stone floor determines the
    // actual shoreline and continuous wading depth.
    struct FPool { double N,E,Level,Radius; };
    inline constexpr FPool Pools[]={{285.,-415.,90.78,9.4},{225.,-372.,78.17,13.8}};
    inline double PoolLevel(FVector P)
    {
        if(P.Y< -350. && P.X>210.)
            for(const auto& W:Pools)
                if(FMath::Square(P.X-W.N)+FMath::Square(P.Y-W.E)<FMath::Square(W.Radius))
                    return W.Level;
        return -1.;
    }
}
