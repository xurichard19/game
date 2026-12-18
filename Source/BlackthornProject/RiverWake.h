#pragma once

#include "CoreMinimal.h"

class ACharacter;
class UMaterialInstanceDynamic;
class UProceduralMeshComponent;

// Survey positions are metres. Wake0..5 hold world XY, game time and impact energy.
// The river mesh and walking character own the material and transient spray mesh.
struct FRiverWake
{
    float Tick(ACharacter& Walker, float Dt, int32 Rain);
    void PoolFootfall(FVector Point,FVector Velocity,double Time);
    bool IsWading() const { return bWet; }
    void Reset();

private:
    struct FDrop
    {
        FVector Start, Velocity;
        double Born, Radius;
    };
    TWeakObjectPtr<UMaterialInstanceDynamic> Surface;
    TWeakObjectPtr<UMaterialInstanceDynamic> Pools;
    TWeakObjectPtr<UProceduralMeshComponent> Spray;
    TArray<FDrop> Drops;
    TArray<FVector> Vertices;
    TArray<FColor> Colors;
    FRandomStream Random{6051};
    FVector PreviousFoot = FVector::ZeroVector;
    double NextBind = 0., StepDistance = 0., LastImpact = -1., PreviousVz = 0.;
    int32 NextWave = 0, LastRain = -1;
    bool bWet = false, bTracking = false, bLeft = false;

    void Bind(ACharacter& Walker);
    void Strike(FVector Point, FVector Velocity, double Time, float Strength);
    void Draw(ACharacter& Walker, double Time);
};
