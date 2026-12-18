#pragma once

#include "CoreMinimal.h"

class UFigurePaving;
class UFigureSteps;
namespace Masonry {struct Batch;}

// Positions are world metres until the pose is submitted to the skeleton.
// These are the same module placements as the visible street.
struct FWyndSurface
{
    bool Read(const TMap<FName,TArray<FTransform>>& Models,FVector Home,
              const UFigurePaving* Approach=nullptr,const Masonry::Batch* PavingMesh=nullptr);
    UFigurePaving* Paving() const {return Bed;}
    double Height(FVector Point) const;
    FTransform Sole(FVector Point,FVector Forward) const;
    FTransform Stair;
    double Run=0.,Rise=0.;
private:
    struct FPatch
    {
        FTransform Placement;
        int32 Pattern;
        FVector Normal=Placement.GetRotation().GetUpVector();
    };
    struct FJunction { FVector A,U,V; double Area; };
    struct FCell { TArray<FPatch> Panels; TArray<FJunction> Corners; };
    TMap<FIntPoint,FCell> Cells;
    const UFigurePaving* RoadBed=nullptr;
    TArray<FPatch> Patches;
    UFigurePaving* Bed=nullptr;
};

// A footprint describes the middle of single support. Consecutive
// footprints alternate feet. Only the interval between supports is warped.
struct FWyndWalk
{
    bool Plan(const UFigureSteps& Clip,const FWyndSurface& Ground,FVector Origin,int32 Lane);
    bool PlanFord(const UFigureSteps& Clip);
    void Evaluate(const UFigureSteps& Clip,double Seconds,TArrayView<FTransform> Pose) const;
    bool Inspect(const UFigureSteps& Clip,const FWyndSurface& Ground) const;
    double Enter=0.,Leave=0.,Duration=0.;
private:
    struct FLeg
    {
        int32 Hip,Knee,Ankle,Toe,Hem;
        double Thigh,Calf;
    };
    struct FPlant
    {
        FTransform Sole;
        FVector Centre;
        FQuat Heading;
        double At;
        int32 Tread;
    };
    struct FApproach { FTransform Floor[2]; };
    TArray<FApproach> Approach;
    TArray<FPlant> Steps;
    TArray<double> Heights;
    TArray<double> TrainLift;
    FLeg Legs[2];
    int32 Pelvis,Chest,Spine,Head,Train;
    int32 Join,First,Other,Last;
    bool Mage=false,Knight=false,Ford=false;
    bool Bind(const UFigureSteps& Clip,int32 Lane);
    void SmoothPath(const UFigureSteps& Clip,TFunctionRef<double(FVector)> Height);
    double StepLength=0.;
    FVector Home;
    FQuat Down;
    double Pace=0.;
    static int32 Support(int32 I) {return I&1;}
    void ReadPose(const UFigureSteps& Clip,double Frame,TArrayView<FTransform> Out) const;
    FTransform Foot(TArrayView<FTransform> Out,int32 Side) const;
    FTransform Swing(int32 I,double Phase,double& Flex) const;
    void Solve(TArrayView<FTransform> Out,const FTransform* Feet,double Weight,double Ceiling) const;
};
