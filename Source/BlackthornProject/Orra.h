#pragma once
#include "CoreMinimal.h"
#include "Survey.h"

// The keep occupies its surveyed footprint in the valley. Church and
// tenement interiors still have independent origins above the chart.
enum class EOrraRoom : uint8 { Outside, Nave, Tomb, Wynd, Keep };

namespace BlackKeep
{
    inline FVector Gate() { return Survey::KeepGate(); }
    inline FVector Pin() { return Gate()+FVector(-10.,0.,1.15); }
    inline FVector Hall() { return Survey::KeepHall(); }
    // The stage was carved in the old postern's coordinates. Turn its
    // whole frame around the new sill, including lights and hand contact.
    inline FVector StageOrigin(){return Survey::Postern()+FVector(27.,12.,0.);}
    inline FVector FromStage(FVector P)
    {
        const FVector D=StageOrigin()-Hall();
        return {D.X-P.X,D.Y-P.Y,P.Z};
    }
    inline bool OpenAir(FVector P)
    {
        return (P.Z< -4. && P.Y< -38.6) || (P.X< -Survey::GateDepth && FMath::Abs(P.Z)<2.);
    }
    inline double Rise(double X) { return FMath::Clamp(.5*(X-6.),0.,9.); }
}

namespace Orra
{
    inline constexpr float OpenSeconds=3.18f;
    inline constexpr int SampleRate=24000;
    TArray<int16> GateSound();
    inline FVector West() { return FVector(123.,139.,82.); }
    inline FVector Origin(EOrraRoom Room)
    {
        if(Room==EOrraRoom::Outside) return FVector::ZeroVector;
        if(Room==EOrraRoom::Keep) return BlackKeep::Hall();
        return FVector(123.,139.,Room==EOrraRoom::Nave?560.:640.);
    }
    inline double Stair(double X) { return FMath::Clamp((-X-2.)*.5,0.,15.); }
    inline FVector Porch() { return FVector(123.,136.86,84.31); }
    inline FVector Pin() { return FVector(123.,130.,83.08); }
}
