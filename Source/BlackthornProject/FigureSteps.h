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

// Local surface heights in millimetres for the two sett patterns and
// the seven-tread module. The player's continuous collision stays separate.
UCLASS()
class UFigurePaving : public UDataAsset
{
    GENERATED_BODY()
public:
    static constexpr int32 Columns=201, Rows=326;
    static constexpr double Spacing=.02;
    UPROPERTY() TArray<int16> Heights;
#if WITH_EDITOR
    UFUNCTION(BlueprintCallable,Category="Blackthorn")
    static bool BakePaving();
#endif
};
