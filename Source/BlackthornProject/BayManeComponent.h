#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BayManeComponent.generated.h"

class UMaterialInstanceDynamic;
class USkeletalMeshComponent;

// Displacements relative to the skinned locks, in metres. Each horse carries
// its own spring history. No position is fed back into the animation pose.
UCLASS()
class UBayManeComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    UBayManeComponent();
    static UBayManeComponent* Attach(USkeletalMeshComponent* Horse, bool bVisit=false);
    virtual void TickComponent(float Dt,ELevelTick Type,FActorComponentTickFunction* Tick) override;
    void Gust() { Burst=0.; }
    void SetSheltered(bool bStill) { bSheltered=bStill; }
    double ManeReach() const;
    double TailReach() const;
private:
    struct FLock
    {
        FVector Last=FVector::ZeroVector;
        FVector Speed=FVector::ZeroVector;
        FVector Offset=FVector::ZeroVector;
        FVector Rate=FVector::ZeroVector;
        FLinearColor Sent=FLinearColor::Black;
    };
    UPROPERTY() TObjectPtr<USkeletalMeshComponent> Mesh;
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Hair;
    FLock Locks[5];
    double Burst=2.,Time=0.;
    bool bWarm=false, bWalkUp=false, bSheltered=false;
};
