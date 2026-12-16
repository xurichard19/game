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
    static void Station(AActor* Wing,FVector Feet,class UMaterialInterface* Finish,
                        class UMaterialInstanceDynamic* Deck);
    virtual void TickComponent(float Dt,ELevelTick Type,FActorComponentTickFunction* Tick) override;
private:
    UPROPERTY() TObjectPtr<class UFigureSteps> Idle;
    UPROPERTY() TObjectPtr<class UPoseableMeshComponent> Body;
    UPROPERTY() TObjectPtr<class UPointLightComponent> Catchlight;
    UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> Floor;
    struct FLeg
    {
        int32 Hip=0,Knee=0,Ankle=0;
        double Yaw=4.;
    };
    FLeg Legs[2];
    int32 Eyes[2]={},Spine=0,Chest=0,Head=0,Neck=0,Apron=0;
    double Time=0.,Facing=4.,Torso=0.,Nod=0.,Look=0.,From=4.,To=4.,Step=1.;
    FQuat EyeTurn[2]={FQuat::Identity,FQuat::Identity};
    int32 Lead=0,Turns=0;
    bool Review=false;
    void Turn(double Bearing,double Dt);
    void Plant(const FLeg& Leg,double Lift);
    FTransform Joint(int32 Index) const;
};
