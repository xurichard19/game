#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "FigureMovement.generated.h"

class UFigureSteps;
class UPoseableMeshComponent;

struct FFigurePath
{
    TSharedPtr<struct FWyndWalk> Walk;
    FTransform Home;
    FVector Travel;
    double Distance=0., Phase=0., Time=0., Hidden=0.;
    int32 Pose=0, StartPose=0;
    bool Stone=false;
    int32 Holds=0, Advances=0;
    FTransform LastRoot;
    TArray<FTransform> LastBones;
};

// Owned by the same estate as the street or crypt. All twelve carvings
// leave with their room, including on repeated visits through the door.
UCLASS()
class UFigureMovement : public UActorComponent
{
    GENERATED_BODY()
public:
    UFigureMovement();
    static void OnWynd(AActor* Owner,const TMap<FName,FTransform>& Origins,
                       const TMap<FName,TArray<FTransform>>& Models);
    static void InCrypt(AActor* Owner);
    static void AtFord(AActor* Owner);
    virtual void TickComponent(float Dt,ELevelTick Type,FActorComponentTickFunction* Tick) override;
    bool CheckReview() const;
    bool CheckStairs() const;
    bool IsCrypt() const { return Crypt; }
private:
    UPROPERTY() TArray<TObjectPtr<UFigureSteps>> Steps;
    UPROPERTY() TArray<TObjectPtr<UPoseableMeshComponent>> Meshes;
    TArray<FFigurePath> Paths;
    bool Crypt=false, Still=false, Grounded=true, Ford=false;
    void Add(FName Model,const FTransform& Origin,int32 Pose);
    void PoseAt(int32 Index,double WalkWeight);
};
