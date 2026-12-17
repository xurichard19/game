#pragma once
#include "CoreMinimal.h"

// Each side of a hanging is a chain of four equal masses about the
// gravity-settled shape. Tension in a link supports all rows below it.
// Small transverse movement lets us integrate just the normal component.
struct FKeepDraft
{
    FLinearColor Left{0,0,0,0},Right{0,0,0,0};
    FVector2f Speed[4]{};
    float Clock=0.f, Remainder=0.f;

    void Advance(float DeltaSeconds, float Exposure)
    {
        constexpr float Dt=1.f/90.f, Gravity=9.81f/1.2675f;
        Remainder+=FMath::Clamp(DeltaSeconds,0.f,.1f);
        while(Remainder>=Dt)
        {
            Clock+=Dt;
            Remainder-=Dt;
            // Pressure varies across the width of the window bay. The
            // output is in centimetres for the vertex displacement.
            const float Gust=11.f*FMath::PerlinNoise1D(.48f*Clock+2.32f);
            const float Flutter=6.f*FMath::PerlinNoise1D(1.63f*Clock+.84f);
            FVector2f Row[6]{};
            for(int I=1;I<=4;++I)
                Row[I]={Left.Component(I-1),Right.Component(I-1)};
            for(int I=1;I<=4;++I)
            {
                auto& V=Speed[I-1];
                const auto Pull=(Row[I-1]-Row[I])*float(5-I)+(Row[I+1]-Row[I])*float(4-I);
                const float Shear=(Row[I].Y-Row[I].X)*3.25f;
                const auto Force=FVector2f(Gust+Flutter,Gust*.86f-Flutter)*Exposure*(.55f+.16f*I);
                V+=(Pull*Gravity+Force+FVector2f(Shear,-Shear)-V*1.42f)*Dt;
                const auto X=Row[I]+V*Dt;
                Left.Component(I-1)=FMath::Clamp(X.X,-9.f,9.f);
                Right.Component(I-1)=FMath::Clamp(X.Y,-9.f,9.f);
            }
        }
    }
};
