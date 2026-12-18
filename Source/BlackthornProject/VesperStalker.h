#pragma once

#include "CoreMinimal.h"
#include "Components/PoseableMeshComponent.h"
#include "VesperStalker.generated.h"

class ARoamController;

// A corner has a sightline along the wall and a path back into cover.
UCLASS()
class UVesperStreet : public UActorComponent
{
    GENERATED_BODY()
public:
    UVesperStreet();
    virtual void TickComponent(float DeltaTime,ELevelTick Type,FActorComponentTickFunction* Tick) override;
    bool Peeking() const { return Phase==EPhase::Peek && Settled; }
    bool AtHome() const { return Phase==EPhase::Home; }
    FVector WatchPoint() const;
private:
    friend class UVesperStalker;
    friend class ARoamController;
    FVector Sill;
    bool Returning=false,Settled=false;
    UPROPERTY() TObjectPtr<class UPoseableMeshComponent> Mesh;
    UPROPERTY() TObjectPtr<class UFigureSteps> Clip;
    UPROPERTY() TObjectPtr<class UStaticMeshComponent> Neutral;
    UPROPERTY() TObjectPtr<class UStaticMeshComponent> Eyes[2];
    UPROPERTY() TObjectPtr<class UPointLightComponent> Catchlight;
    FRotator Sight=FRotator::ZeroRotator;
    TSharedPtr<struct FStreamableHandle> Loading;
    FRandomStream Chance{74639};
    enum class EPhase { Away, Waiting, Peek, Retreat, Home };
    EPhase Phase=EPhase::Away;

    struct FRoute
    {
        TArray<FVector> Points;
        FVector Edge;
        bool Behind=false;
        double Length=0.;
        int32 Corner=INDEX_NONE;
        bool Advance(ARoamController& PC,FVector& P,FVector Direction);
        FVector At(double Metres) const;
        double LipFrom(FVector Eye,double Hand) const;
    };
    FRoute Path;
    FVector Eye,Look,LastEye,Feet,Face,Observer;
    double Distance=0.,Delay=0.,Unseen=0.;
    double TurnTime=0.;
    int32 ForwardPeeks=0;
    bool PreferRear=false;
    double Motion=0.,Gait=0.,Lean=0.,Time=0.,Yaw=0.;
    bool Ready();
    bool ChooseCorner(ARoamController& PC);
    bool Covered(ARoamController& PC,FVector P) const;
    void Hide(double Seconds);
    void Update(ARoamController& PC,double Dt);
    void Animate(double Dt);
    void WatchingSteps();
};

// The resident and his blocker move together in room-local metres.
UCLASS()
class UVesperStalker : public UPoseableMeshComponent
{
    GENERATED_BODY()
public:
    UVesperStalker(const FObjectInitializer& Init);
    static UVesperStreet* Watch(AActor* Estate);
    static UVesperStalker* Station(AActor* Interior,FVector Feet,double Yaw);
    void FitWindow(UMaterialInterface* Finish,class UPointLightComponent* Fill,FVector Hatch);
    void LightWindow(float Lumens);
    bool BlindsClosed() const;
    int UpstairsSteps() const { return Footfalls; }
    void SetNight(bool Night);
    bool HasExpression(bool Smiling) const;
    bool AtHatch() const { return Arrived; }
    FRotator Gaze() const { return Sight; }
    virtual void TickComponent(float Dt,ELevelTick Type,FActorComponentTickFunction* Tick) override;
private:
    UPROPERTY() TObjectPtr<class UStaticMeshComponent> Grin;
    UPROPERTY() TObjectPtr<class UStaticMeshComponent> Eyes[2];
    UPROPERTY() TObjectPtr<class UPointLightComponent> Catchlight;
    int32 Head=INDEX_NONE,Spine=INDEX_NONE,Pelvis=INDEX_NONE;
    struct FLeg { int32 Thigh,Shin,Foot,Hem; };
    FLeg Legs[2];
    UPROPERTY() TObjectPtr<class UStaticMeshComponent> Shutters[2];
    UPROPERTY() TObjectPtr<class URectLightComponent> Window;
    UPROPERTY() TObjectPtr<class UPointLightComponent> FillLight;
    FVector Landing=FVector::ZeroVector,Departure=FVector::ZeroVector;
    double RunTime=-1.,Waiting=0.,Shoulders=0.,LookYaw=0.,LookPitch=0.;
    double WindowOpen=1.;
    float Daylight=0.f;
    struct FBootContact
    {
        double Time;
        float Pitch,Gain;
        int32 Take;
    };
    FBootContact Contacts[8]{};
    int Footfalls=0;
    int32 Arms[2]{},Elbows[2]{};
    bool Dark=false,Arrived=false;
    FRotator Sight=FRotator::ZeroRotator;
    double Unseen=0.,StartYaw=0.,TurnBy=0.,Progress=0.;
    void Follow(FVector Camera,double Dt);
    void Pivot(double T);
    void PlanFootfalls();
    void RunToWindow(double Delta,bool EarlyReturn);
    void WatchStairs(FVector Camera,double Dt,bool Track);
    void Step(bool Right,bool Running=false);
    void ShutterSound(bool Right);
    void DoorThud();
};
