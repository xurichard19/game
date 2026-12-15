#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "VesperStalker.generated.h"

class ARoamController;

// A corner has one fixed peek position and a path back into cover.
UCLASS()
class UVesperStalker : public UActorComponent
{
    GENERATED_BODY()
public:
    UVesperStalker();
    virtual void TickComponent(float DeltaTime,ELevelTick Type,FActorComponentTickFunction* Tick) override;
private:
    UPROPERTY() TObjectPtr<class UPoseableMeshComponent> Mesh;
    UPROPERTY() TObjectPtr<class UFigureSteps> Clip;
    UPROPERTY() TObjectPtr<class UStaticMeshComponent> Neutral;
    UPROPERTY() TObjectPtr<class UPointLightComponent> Catchlight;
    TSharedPtr<struct FStreamableHandle> Loading;
    FRandomStream Chance{74639};
    enum class EPhase { Away, Waiting, Peek, Retreat };
    EPhase Phase=EPhase::Away;

    struct FRoute
    {
        TArray<FVector> Points;
        double Length=0.;
        int32 Corner=INDEX_NONE;
        bool Advance(ARoamController& PC,FVector& P,FVector Direction);
        FVector At(double Metres) const;
    };
    FRoute Path;
    FVector Eye,Look,LastEye,Feet,Face,Observer;
    double Distance=0.,Age=0.,Delay=0.,Closing=0.;
    double Motion=0.,Gait=0.,Lean=0.,Time=0.,Yaw=0.;
    bool Ready();
    bool ChooseCorner(ARoamController& PC);
    bool Covered(ARoamController& PC,FVector P) const;
    void Hide(double Seconds);
    void Update(ARoamController& PC,double Dt);
    void Animate(double Dt);

    bool Review=false;
    int32 Frame=0,Reveal=0;
    FVector WatchPoint;
    bool Held=true,LookedAway=false,LookedBack=false,Expression=true;
    bool Peered=false,Chased=false,Escaped=false,StayedHidden=true;
    void Inspect(ARoamController& PC);
};
