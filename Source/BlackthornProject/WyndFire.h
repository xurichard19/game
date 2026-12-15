#pragma once

#include "CoreMinimal.h"
#include "ProceduralMeshComponent.h"
#include "WyndFire.generated.h"

class UPointLightComponent;

namespace Wynd
{
    // Use the same wall origin, in metres, and yaw as ValeHearthDress.
    void LightFire(AActor* House, FVector Hearth, double Yaw, UPointLightComponent* Lamp);
    void LatchSound(AActor* Walker);
}

UCLASS()
class UWyndFire : public UProceduralMeshComponent
{
    GENERATED_BODY()
public:
    UWyndFire(const FObjectInitializer& Init);
    void Ignite(UPointLightComponent* Lamp);
    virtual void TickComponent(float DeltaTime, ELevelTick TickType,
                               FActorComponentTickFunction* ThisTickFunction) override;

private:
    TWeakObjectPtr<UPointLightComponent> Firelight;
    float Lumens = 0.f;
    TArray<FVector> Positions;
    TArray<FColor> Radiance;
    void DrawFire();
};
