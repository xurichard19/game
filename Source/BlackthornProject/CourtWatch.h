#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "CourtWatch.generated.h"

// Anchored to the dungeon storey. All joint translations are local cm.
UCLASS()
class UCourtWatch : public UActorComponent
{
    GENERATED_BODY()
public:
    UCourtWatch();
    static constexpr double Stature=1.12;
    static void Station(AActor* Wing,FVector Feet,class UMaterialInterface* Finish,
                        class UMaterialInstanceDynamic* Deck);
    virtual void TickComponent(float Dt,ELevelTick Type,FActorComponentTickFunction* Tick) override;
private:
    UPROPERTY() TObjectPtr<class UFigureSteps> Idle;
    UPROPERTY() TObjectPtr<class UPoseableMeshComponent> Body;
    UPROPERTY() TObjectPtr<class UPointLightComponent> Catchlight;
    UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> Floor;
    UPROPERTY() TObjectPtr<class UTexture2D> Wear;
    UPROPERTY() TObjectPtr<class UAudioComponent> Scrape;
    TSharedPtr<struct FCourtScrape,ESPMode::ThreadSafe> Rasp;
    TArray<uint8> Marks;
    FVector LastPoint=FVector::ZeroVector;
    double Quiet=0.;
    bool HasPoint=false;
    struct FLeg
    {
        int32 Hip=0,Knee=0,Ankle=0;
        double Yaw=4.,Lift=0.;
    };
    FLeg Legs[2];
    struct FArm
    {
        int32 Shoulder=0,Elbow=0,Hand=0;
    };
    FArm Arms[2];
    struct FSway
    {
        double Position=0.,Velocity=0.;
        double Follow(double Target,double Dt,float Frequency,float Damping);
    };
    FSway ShoulderLag,ElbowLag,HandLag,Settle;
    double TrailYaw=0.;
    bool Grounded=false;
    int32 Lids[4]={};
    FRandomStream BlinkTiming{79173};
    double NextBlink=52./30.;
    int32 Eyes[2]={},Pelvis=0,Spine=0,Chest=0,Head=0,Neck=0,Apron=0;
    double Time=0.,Facing=4.,Torso=0.,Nod=0.,Look=0.,From=4.,To=4.,Step=1.;
    double Ready=0.,Shift=0.,Drop=0.;
    FQuat EyeTurn[2]={FQuat::Identity,FQuat::Identity};
    int32 Lead=0,Turns=0;
    bool Review=false;
    void AnimateLids();
    void Turn(double Bearing,double Dt);
    void Plant(const FLeg& Leg,bool Leading);
    void SwayArms(double ChestDelta,double Dt);
    void DragProp(double Dt,const FVector& Listener);
    void ContactEffects(const FVector& Point,const FVector& Listener,double Dt);
    void ScoreDeck(FVector2D A,FVector2D B,float Strength);
    void StopScrape();
    FTransform Joint(int32 Index) const;
};
