#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "VillageWalk.generated.h"

class UFigureSteps;
class UFigurePaving;
class UPoseableMeshComponent;
namespace Masonry {struct Batch;}

// The Wynd and the standalone bridge review share the same three rigs.
UCLASS()
class AVillageWalk final : public AActor
{
    GENERATED_BODY()
public:
    void Prepare();
    void Advance(APlayerController& Viewer, float DeltaTime, bool Review);
    void SetStreet(const TMap<FName,TArray<FTransform>>& Models,const Masonry::Batch& PavingMesh);
    bool Patrol(APlayerController& Viewer,float DeltaTime,bool Inspection);

private:
    UPROPERTY() TArray<TObjectPtr<UFigureSteps>> Clips;
    UPROPERTY() TArray<TObjectPtr<UPoseableMeshComponent>> Bodies;
    UPROPERTY() TObjectPtr<UFigurePaving> Paving;
    UPROPERTY() TObjectPtr<UFigurePaving> Approach;
    TSharedPtr<struct FVillageStreet> Street;
    void LoadBodies();
    static FString ClipPath(int32 Index);
    static void Detail(UPoseableMeshComponent& Mesh,double Distance);
    void StreetPose(int32 Index,TArrayView<FTransform> Bones) const;
    bool InspectStreet();
    FVector StreetCamera(APlayerController& Viewer);
    struct FLeg { int32 Hip,Knee,Ankle,Toe; };
    struct FStance { int32 Pelvis; FLeg Legs[2]; };
    FStance Stances[3];
    double WorstGap=0.,WorstDepth=0.;
    double LastPose[3]={-1.,-1.,-1.};
    double Time=0., LastClock=0.;
    int32 Frame=-90;
    bool Bench=false, Stills=false;
    TArray<double> Costs[2];

    void Pose(int32 Index,int32 First,int32 Frames,double Sample);
    void FitBoots(int32 Index,TArrayView<FTransform> Pose);
    double Height(const FVector& Point) const;
    bool Measure();
};
