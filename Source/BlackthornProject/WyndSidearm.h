#pragma once
#include "CoreMinimal.h"
#include "UObject/Object.h"
#include "WyndAccuracy.h"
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
    bool IsKnife() const { return bKnife; }
    bool HasBoth() const { return PistolMesh && KnifeMesh; }
    bool CanCollect() const { return !HasBoth() && Age>=.55f && !Switching() && Swing<0.f && !Reloading(); }
    bool Ready() const { return bDrawn && !Switching() && Raise>=.95f && !Reloading() && Swing<0.f; }
    bool Reloading() const { return Change>=0.f; }
    bool Swinging() const { return Swing>=0.f; }
    float Spread() const { return Accuracy.Radius(); }
    float LastError() const { return LastScatter; }
    float Hint() const { return FMath::SmoothStep(.1f,.45f,HintAge)*(1.f-FMath::SmoothStep(4.f,5.f,HintAge)); }
    float Pulse() const { return 1.f-FMath::SmoothStep(.02f,.2f,SinceShot); }
private:
    UPROPERTY() TObjectPtr<AWalker> Walker;
    UPROPERTY() TObjectPtr<class UStaticMesh> PistolMesh;
    UPROPERTY() TObjectPtr<class UStaticMesh> KnifeMesh;
    TWeakObjectPtr<UStaticMeshComponent> Reserved;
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
    UPROPERTY() TObjectPtr<USoundBase> Contact;
    UPROPERTY() TArray<TObjectPtr<USoundBase>> Swishes;
    UPROPERTY() TObjectPtr<class UAudioComponent> ReloadVoice;
    UPROPERTY() TObjectPtr<class USoundAttenuation> ImpactFalloff;
    int32 Count=Capacity,NextShot=0;
    float Age=0.f,Raise=0.f,SinceShot=1.f,Change=-1.f;
    static constexpr float SwingDuration=.52f;
    float Swing=-1.f,HintAge=0.f,LastScatter=0.f,Buffer=0.f;
    FWyndAccuracy Accuracy;
    float ViewLighting=0.f;
    FTransform Bracket=FTransform::Identity;
    bool bDrawn=true,bKnife=false,bWantKnife=false,bReverse=true,bPickup=false,bRepeat=false;
    bool bInterrupted=false;
    FRotator PreviousLook=FRotator::ZeroRotator;
    FVector Lag=FVector::ZeroVector,LagVelocity=FVector::ZeroVector;
    FVector Impulse=FVector::ZeroVector,ImpulseVelocity=FVector::ZeroVector;
    FLinearColor LastCurl=FLinearColor::Black;
    FRandomStream Accent{4621};
    int32 ReloadIndex=0;
    bool Switching() const { return bWantKnife!=bKnife; }
    void Select(bool Knife,bool Draw);
    void Exchange();
    void Strike();
    void BeginReload();
    void PoseHands(float Gait,float Phase,float Dip);
};
