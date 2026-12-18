#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "VesperHatch.generated.h"

// Local metres from the inside of the entrance. Shared with ValeCellar.py.
namespace Vesper
{
    constexpr double Head=1.95,Foot=5.95,End=5.42,Left=.42,Right=2.18,Depth=3.32;
    constexpr double Mid=(Head+End)*.5,Centre=(Left+Right)*.5;
    constexpr double Front=.05,Back=8.08,Work=-4.16,Side=3.16;
    // The main aisle runs beside the walled stair. Leave the whole
    // landing and the turn at its foot outside the encounter volume.
    inline bool InWorkshop(FVector Feet)
    {
        return Feet.Z< -1.8 && Feet.Y<Left-.65 && Feet.Y>=Work && Feet.X>=Front && Feet.X<=Back;
    }
    inline bool Below(FVector P)
    {
        return P.Z<.95 && P.Z>=-Depth && P.X>=Front && P.X<=Back && P.Y>=Work && P.Y<=Side;
    }
}

UCLASS()
class UVesperHatch : public UActorComponent
{
    GENERATED_BODY()
public:
    UVesperHatch();
    static void Fit(AActor* Interior,UMaterialInterface* Finish);
    bool CanOpen(FVector Feet,FVector Look) const;
    bool Open(AActor* Walker);
    bool IsOpen() const { return Time>=Duration; }
private:
    static constexpr float Duration=1.07f;
    float Time=-1.f;
    UPROPERTY() TObjectPtr<class UStaticMeshComponent> NearLeaf;
    UPROPERTY() TObjectPtr<class UStaticMeshComponent> FarLeaf;
    UPROPERTY() TObjectPtr<class UBoxComponent> Lid;
    virtual void TickComponent(float Dt,ELevelTick Type,FActorComponentTickFunction* Tick) override;
};
