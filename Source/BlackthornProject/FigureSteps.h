#pragma once
#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "FigureSteps.generated.h"

// Samples are parent-local, in reference skeleton order. Keeping the
// two loops and the carved poses together allows exact mid-stride holds.
UCLASS()
class UFigureSteps : public UDataAsset
{
    GENERATED_BODY()
public:
    UPROPERTY() TObjectPtr<class USkeletalMesh> Body;
    UPROPERTY() int32 IdleFrames=0;
    UPROPERTY() int32 WalkFrames=0;
    UPROPERTY() int32 Carvings=0;
    UPROPERTY() float Stride=0.f;
    UPROPERTY() TArray<FTransform> Samples;
};
