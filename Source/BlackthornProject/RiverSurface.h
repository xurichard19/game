#pragma once

#include "Survey.h"

namespace Greywater
{
    constexpr int Rows=1600;
    constexpr double South=-600., Step=1200./Rows, Apron=3.;

    struct FSection
    {
        double Centre, Width, Transit;
        uint8 Heading;
    };

    // Integrate travel time once. A phase moving toward lower U accelerates
    // in the narrows without stretching the texture as game time increases.
    inline const TArray<FSection>& Course()
    {
        static const TArray<FSection> Sections=[] {
            TArray<FSection> Result;
            Result.Reserve(Rows+1);
            double Transit=0.;
            for(int I=0;I<=Rows;++I)
            {
                const double N=South+Step*I, Width=Survey::Radius(N)+Apron;
                const double Bend=(Survey::Channel(N+2.)-Survey::Channel(N-2.))*.25;
                const double Grade=(Survey::Water(N+1.)-Survey::Water(N-1.))*.5;
                const double Speed=.85+.52*Survey::Fade(24.,12.,Width)+13.*(Grade-.011);
                if(I) Transit+=Step*FMath::Sqrt(1.+Bend*Bend)/Speed;
                const uint8 Heading=uint8(FMath::Clamp(FMath::RoundToInt(127.+63.*Bend),0,254));
                Result.Add(FSection{Survey::Channel(N),Width,Transit,Heading});
            }
            const double Origin=Result[Rows/2].Transit;
            for(auto& S:Result) S.Transit-=Origin;
            return Result;
        }();
        return Sections;
    }

    inline double OpenWater(double U) {return 1.-Survey::Fade(.45,.99,FMath::Abs(U));}

    inline double RestHeight(double N,double E)
    {
        return Survey::Water(N)+.021*Survey::Noise(N,E,3.)+.044*Survey::Noise(N,E,8.);
    }

    // Sample the same two long waves as RiverSwell.hlsl. Only the walker
    // and active drops need this height. Fine ripples affect lighting only.
    inline double SurfaceHeight(double N,double E,double Time)
    {
        const double Row=FMath::Clamp((N-South)/Step,0.,double(Rows));
        const int I=FMath::Min(int(Row),Rows-1);
        const auto& A=Course()[I];
        const auto& B=Course()[I+1];
        const double T=Row-I, U=FMath::Lerp(A.Transit,B.Transit,T);
        const double Offset=E-FMath::Lerp(A.Centre,B.Centre,T);
        const double Strength=.14+.86*OpenWater(Offset/FMath::Lerp(A.Width,B.Width,T));
        return RestHeight(N,E)+Strength*(.024*FMath::Sin(1.13*U+.56*Offset+2.52*Time)
                                       +.015*FMath::Sin(1.72*U-.83*Offset+3.09*Time));
    }
}
