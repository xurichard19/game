#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WyndHorse.generated.h"

class ARoamController;

// One unmounted bay. Travel is measured along the surveyed inn frontage,
// with the same origin and scale for the adjoining flights.
UCLASS()
class AWyndHorse : public AActor
{
    GENERATED_BODY()
public:
    AWyndHorse();
    static void Place(UWorld* World,const TMap<FName,TArray<FTransform>>& Models);
    virtual void Tick(float DeltaSeconds) override;

private:
    friend class ARoamController;
    UPROPERTY() TObjectPtr<class UPoseableMeshComponent> Mesh;
    UPROPERTY() TObjectPtr<class UBayManeComponent> Mane;
    UPROPERTY() TObjectPtr<class UFigureSteps> Steps;
    TSharedPtr<struct FStreamableHandle> Loading;
    bool Ready();
    void Release();

    FVector Base,UpStreet,Across;
    double Length=0.,LandingGrade=0.,LowerGrade=0.,UpperGrade=0.;
    TArray<float> Paving;
    double Grade(double S) const;
    double Stone(double S) const;
    FVector Street(double S,double Side) const;
    void ReadStreet(const TMap<FName,TArray<FTransform>>& Models);

    FRandomStream Choice{61729};
    double Along=6.8,Direction=-1.,Turn=0.,Goal=2.1,Rest=0.,Speed=0.,Amble=.86;
    double Sense=0.,Lost=0.,Idle=0.,Cycle=0.,Bend=0.;
    double Approach=0.;
    bool Following=false,Waiting=false,Backing=false;
    int32 Neck=INDEX_NONE;
    struct FFoot { int32 Toe; double Lift=0.; };
    FFoot Feet[4];
    void Move(const ARoamController& PC,FVector Player,double Dt);
    void Pose(FVector Player,double Dt);
    void FitHooves(double Dt);
};
