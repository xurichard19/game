#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "WyndPhysician.generated.h"

UCLASS()
class UWyndPhysician : public UActorComponent
{
    GENERATED_BODY()
public:
    UWyndPhysician();
    static void Station(AActor* Owner,const TMap<FName,TArray<FTransform>>& Models);
    virtual void TickComponent(float Delta,ELevelTick Type,FActorComponentTickFunction* Tick) override;
private:
    UPROPERTY() TObjectPtr<class UFigureSteps> Idle;
    UPROPERTY() TObjectPtr<class UPoseableMeshComponent> Body;
    int32 Head=INDEX_NONE;
    double Time=0.,Yaw=0.,Pitch=0.;
};
