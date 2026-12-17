#pragma once

#include "CoreMinimal.h"
#include "Components/PoseableMeshComponent.h"
#include "VesperStalker.generated.h"

// A single, planted figure owned by the occupied room. The door and screen
// use the same local metres and yaw, with +X looking toward the entrance.
UCLASS()
class UVesperStalker : public UPoseableMeshComponent
{
    GENERATED_BODY()
public:
    static UVesperStalker* Station(AActor* Interior,FVector Feet,double Yaw);
    void SetNight(bool Night);
    bool HasExpression(bool Night) const;
private:
    UPROPERTY() TObjectPtr<class UStaticMeshComponent> Grin;
    UPROPERTY() TObjectPtr<class UPointLightComponent> Catchlight;
    int32 Head=INDEX_NONE;
};
