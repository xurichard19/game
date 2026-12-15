#pragma once
#include "CoreMinimal.h"
#include "UObject/Object.h"
#include "WyndAccuracy.h"
#include "WyndImpact.h"
#include "WyndInventory.h"
#include "WyndSidearm.generated.h"

class AWalker;
class ARoamController;
class UStaticMeshComponent;
class USoundBase;

// Seconds from the start of each half of the continuous knife animation.
namespace Wynd::Swipe
{
    inline constexpr float Outward=.245f,Return=.275f,Settle=.155f;
    inline constexpr float ContactStart=.09f,ContactEnd=.135f;
}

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
    Wynd::EItem Selected() const { return Current; }
    bool Owns(Wynd::EItem Type) const { return Models.IsValidIndex(int32(Type)) && Models[int32(Type)]; }
    const Wynd::FItemStyle& Style() const { return Wynd::Styles[int32(Current)]; }
    int32 Remaining(Wynd::EItem Type) const { return Counts[int32(Type)]; }
    int32 Remaining() const { return Remaining(Current); }
    bool Drawn() const { return bDrawn; }
    bool IsKnife() const { return Current==Wynd::EItem::Knife; }
    float PaceScale() const { return FMath::Lerp(1.f,Style().Pace,FMath::SmoothStep(0.f,.95f,Raise)); }
    bool CanCollect() const { return !bPickup && Age>=.55f && !Switching() && Swing<0.f && !Reloading(); }
    bool Ready() const { return bDrawn && !Switching() && Raise>=.95f && !Reloading() && Swing<0.f; }
    bool Reloading() const { return Change>=0.f; }
    bool Swinging() const { return Swing>=0.f; }
    float Spread() const { return Accuracy.Radius(Style().SpreadScale); }
    float LastError() const { return LastScatter; }
    float Hint() const { return FMath::SmoothStep(.1f,.45f,HintAge)*(1.f-FMath::SmoothStep(4.f,5.f,HintAge)); }
    float Pulse() const { return 1.f-FMath::SmoothStep(.02f,.2f,SinceShot); }
    struct FShotCue
    {
        FVector End=FVector::ZeroVector;
        FVector2D Trail=FVector2D::ZeroVector;
        float Brightness=1.f;
        Wynd::EHitSurface Surface=Wynd::EHitSurface::Miss;
        double Time=-1.;
        uint32 Index=0;
    };
    const FShotCue& LastShot() const { return Cue; }
    FVector FlashAnchor() const;
private:
    UPROPERTY() TObjectPtr<AWalker> Walker;
    UPROPERTY() TArray<TObjectPtr<class UStaticMesh>> Models;
    UPROPERTY() TArray<TObjectPtr<class UStaticMesh>> Inserts;
    UPROPERTY() TObjectPtr<class UStaticMesh> PistolHand;
    UPROPERTY() TObjectPtr<class UStaticMesh> KnifeHand;
    UPROPERTY() TObjectPtr<class UStaticMesh> LeftHand;
    UPROPERTY() TObjectPtr<class UStaticMesh> SupportHand;
    UPROPERTY() TObjectPtr<class UStaticMesh> RifleHand;
    UStaticMesh* GloveFor(Wynd::EItem Type) const;
    TWeakObjectPtr<UStaticMeshComponent> Reserved,Returned;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Model;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Right;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Left;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> RightArm;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> LeftArm;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Insert;
    UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> Finish;
    UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> Palm;
    UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> Grasp;
    UPROPERTY() TArray<TObjectPtr<USoundBase>> Shots;
    UPROPERTY() TObjectPtr<USoundBase> Pickup;
    UPROPERTY() TArray<TObjectPtr<USoundBase>> Reloads;
    UPROPERTY() TObjectPtr<USoundBase> Harness;
    UPROPERTY() TObjectPtr<USoundBase> Clasp;
    UPROPERTY() TArray<TObjectPtr<USoundBase>> Impacts;
    FRandomStream ContactMix{11939};
    int32 LastTake[int32(Wynd::EHitSurface::Miss)]={};
    UPROPERTY() TObjectPtr<USoundBase> Contact;
    UPROPERTY() TArray<TObjectPtr<USoundBase>> Swishes;
    UPROPERTY() TObjectPtr<class UAudioComponent> ReloadVoice;
    UPROPERTY() TObjectPtr<class USoundAttenuation> ImpactFalloff;
    int32 Counts[Wynd::ItemCount]={};
    int32 NextShot=0;
    float Age=0.f,Raise=0.f,SinceShot=1.f,Change=-1.f;
    float ContactAge=-1.f;
    float Swing=-1.f,HintAge=0.f,LastScatter=0.f,Buffer=0.f;
    FWyndAccuracy Accuracy;
    FShotCue Cue;
    FVector2D ShotOffset=FVector2D::ZeroVector;
    bool bLaunch=false;
    float ViewLighting=0.f;
    FTransform Bracket=FTransform::Identity;
    Wynd::EItem Current=Wynd::EItem::Pistol,Pending=Wynd::EItem::Pistol;
    bool bDrawn=true,bReverse=false,bPickup=false,bRepeat=false;
    float RunBlend=0.f;
    bool bLinked=false;
    bool bInterrupted=false;
    FRotator PreviousLook=FRotator::ZeroRotator;
    FVector Lag=FVector::ZeroVector,LagVelocity=FVector::ZeroVector;
    FVector Impulse=FVector::ZeroVector,ImpulseVelocity=FVector::ZeroVector;
    FVector Stride=FVector::ZeroVector,StrideVelocity=FVector::ZeroVector;
    FVector Shoulders=FVector::ZeroVector,ShoulderVelocity=FVector::ZeroVector;
    FLinearColor LastCurl=FLinearColor::Black;
    FLinearColor LastGrasp=FLinearColor::Black;
    FRandomStream Accent{4621};
    int32 ReloadIndex=0;
    bool Switching() const { return Pending!=Current; }
    float LinkTime() const { return bReverse?Wynd::Swipe::Return:Wynd::Swipe::Outward; }
    void Select(Wynd::EItem Type,bool Draw);
    void Exchange();
    void BeginSwing(bool Linked);
    void Strike();
    void BeginReload();
    void UpdateAccuracy(float Dt,const ARoamController* PC);
    void PlayImpact();
    void PoseHands(float Gait,float Phase,float Dip);
};
