#pragma once
#include "CoreMinimal.h"
#include "Survey.h"

// Active acoustics and lighting zone. All thresholds share the valley map.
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
    inline constexpr float OpenSeconds=.72f;
    inline constexpr int SampleRate=24000;
    TArray<int16> GateSound();
    inline FVector West() { return FVector(123.,139.,82.); }
    inline constexpr double VestibuleDepth=10.45;
    inline FVector NaveScale() { return {.85,.90,.80}; }
    inline double Yaw(EOrraRoom Room)
    {
        return Room==EOrraRoom::Nave?90.:0.;
    }
    inline FVector Origin(EOrraRoom Room)
    {
        if(Room==EOrraRoom::Keep) return BlackKeep::Hall();
        const FVector Nave=West()+FVector(0.,VestibuleDepth,1.35);
        if(Room==EOrraRoom::Nave) return Nave;
        // The upper landing (0,6.5,18) meets the north aisle at (55,19,0).
        if(Room==EOrraRoom::Tomb) return Nave+FVector(-19.*NaveScale().Y,55.*NaveScale().X-6.5,-18.);
        return FVector::ZeroVector;
    }
    inline FVector ToWorld(EOrraRoom Room,FVector Local)
    {
        if(Room==EOrraRoom::Nave) Local*=NaveScale();
        return Origin(Room)+FRotator(0.,Yaw(Room),0.).RotateVector(Local);
    }
    inline FVector ToLocal(EOrraRoom Room,FVector World)
    {
        FVector Local=FRotator(0.,Yaw(Room),0.).UnrotateVector(World-Origin(Room));
        return Room==EOrraRoom::Nave?Local/NaveScale():Local;
    }
    inline double Stair(double X,double Y=0.)
    {
        if(X>0.) return 0.;
        return Y>3.25?FMath::Clamp(20.+X*.5,9.,18.):FMath::Clamp((-X-2.)*.5,0.,9.);
    }
    inline FVector Porch() { return FVector(123.,136.86,84.31); }
    inline FVector Pin() { return FVector(123.,130.,83.08); }
}
