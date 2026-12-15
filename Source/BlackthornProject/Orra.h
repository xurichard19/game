#pragma once
#include "CoreMinimal.h"

// Room meshes use local survey metres. Keep their collision above the
// 500 m map trace and outside every outdoor walk, rather than carving a
// hole through the terrain or relying on the exterior facade for shelter.
enum class EOrraRoom : uint8 { Outside, Nave, Tomb, Wynd };

namespace Orra
{
    inline constexpr float OpenSeconds=3.18f;
    inline constexpr int SampleRate=24000;
    TArray<int16> GateSound();
    inline FVector West() { return FVector(123.,139.,82.); }
    inline FVector Origin(EOrraRoom Room)
    {
        if(Room==EOrraRoom::Outside) return FVector::ZeroVector;
        return FVector(123.,139.,Room==EOrraRoom::Nave?560.:640.);
    }
    inline double Stair(double X) { return FMath::Clamp((-X-2.)*.5,0.,15.); }
    inline FVector Porch() { return FVector(123.,136.86,84.31); }
    inline FVector Pin() { return FVector(123.,130.,83.08); }
}
