#pragma once
#include "CoreMinimal.h"
#include "UObject/Object.h"
#include "WyndSidearm.generated.h"

class AWalker;
class ARoamController;
class UStaticMeshComponent;
class USoundBase;

// Per-walker presentation. The character mesh and the temporary interior can
// both change independently of the view and its inventory.
UCLASS()
class UWyndSidearm : public UObject
{
    GENERATED_BODY()
public:
    bool Equip(AWalker* Owner,int32 Slot);
    void Input(ARoamController* PC);
    void Animate(float Dt,float Gait,float Phase,float Dip);
    static constexpr int32 Capacity=12;
    int32 Remaining() const { return Count; }
    bool Drawn() const { return bDrawn; }
    bool Ready() const { return bDrawn && Raise>=.95f && !Reloading(); }
    bool Reloading() const { return Change>=0.f; }
    float Hint() const { return FMath::SmoothStep(0.f,.6f,Age)*(1.f-FMath::SmoothStep(4.f,5.f,Age)); }
    float Pulse() const { return 1.f-FMath::SmoothStep(.02f,.2f,SinceShot); }
private:
    UPROPERTY() TObjectPtr<AWalker> Walker;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Model;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Right;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Left;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> RightArm;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> LeftArm;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Insert;
    UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> Finish;
    UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> Palm;
    UPROPERTY() TArray<TObjectPtr<USoundBase>> Shots;
    UPROPERTY() TObjectPtr<USoundBase> Pickup;
    UPROPERTY() TObjectPtr<USoundBase> Reload;
    UPROPERTY() TObjectPtr<USoundBase> Harness;
    UPROPERTY() TObjectPtr<USoundBase> Clasp;
    UPROPERTY() TObjectPtr<USoundBase> Impact;
    UPROPERTY() TObjectPtr<class USoundAttenuation> ImpactFalloff;
    int32 Count=Capacity,NextShot=0;
    float Age=0.f,Raise=0.f,SinceShot=1.f,Change=-1.f;
    float ViewLighting=0.f;
    FTransform Bracket=FTransform::Identity;
    bool bDrawn=true;
    FRotator PreviousLook=FRotator::ZeroRotator;
    FVector Lag=FVector::ZeroVector,LagVelocity=FVector::ZeroVector;
    FVector Impulse=FVector::ZeroVector,ImpulseVelocity=FVector::ZeroVector;
    FLinearColor LastCurl=FLinearColor::Black;
    FRandomStream Accent{4621};
    int32 ReloadIndex=0;
    void BeginReload();
    void PoseHands(float Gait,float Phase,float Dip);
};
