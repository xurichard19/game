#pragma once

#include "CoreMinimal.h"
#include "FigureFooting.h"

struct FStreamableHandle;

// All positions below are in survey world metres. Each route is a short
// errand with an alternating series of fixed left and right footprints.
struct FVillageStreet
{
    struct FFlag
    {
        FVector Centre;
        FQuat Heading;
        bool Stair=false;
    };
    struct FMark
    {
        FVector Centre;
        FQuat Heading;
        FTransform Floor;
        int32 Station;
        double At;
    };
    struct FErrand
    {
        FRandomStream Random;
        FRandomStream Attention;
        TArray<FFlag> Path;
        TArray<FMark> Track;
        FTransform Root,Arrival;
        int32 Person=0,Direction=1,Turn=0,Next=0;
        int32 Head=0,Spine=0,Front[2]={},Back[2]={},Skirt[2]={};
        int32 Chest=0,Neck=0,EyeBones[2]={};
        double Pace=0.,Clock=0.,Elapsed=0.,End=0.,Rest=0.,Beat=0.,Sway=0.;
        double Movement=0.,Climb=0.,TurnWeight=0.;
        double LookFrom=0.,LookUntil=0.,Rearm=0.,SightAt=0.,Yaw=0.,Pitch=0.,Interest=0.;
        bool Encounter=false,Clear=false;
        void LookAway()
        {
            Encounter=Clear=false;
            SightAt=LookUntil=Yaw=Pitch=Interest=0.;
        }
        int32 LastStep() const {return Track.Num()-3;}
        const FMark& At(int32 I) const {return Track[FMath::Clamp(I+1,0,Track.Num()-1)];}
        bool Begin(const FVillageStreet& Street,const UFigureSteps& Clip,int32 Index);
        int32 Destination(const FVillageStreet& Street,int32 Start,int32 Heading) const;
        FMark Place(const FVillageStreet& Street,int32 I,int32 K,FQuat Heading,bool Together) const;
        void Plan(const FVillageStreet& Street,int32 Start,int32 Destination);
        void Advance(const FVillageStreet& Street,double Dt,const FVector* Player);
        bool StopSoon(const FVillageStreet& Street,double Pause);
        void Observe(const FVillageStreet& Street,double Dt,FVector Eye,bool Passing,
                     TFunctionRef<bool(FVector)> HasSight);
        void Locate();
        FTransform Boot(int32 Side,double Ankle,double& Flex) const;
    };

    FWyndSurface Surface;
    TArray<FFlag> Guide;
    TArray<FVector> Corners;
    FErrand Walks[3];
    TSharedPtr<FStreamableHandle> Loading;
    double Started=0.;
    bool Review=false,Test=false,Ready=false,Failed=false;

    bool Read(const TMap<FName,TArray<FTransform>>& Models,const UFigurePaving* Road,const Masonry::Batch& Mesh);
    double RangeSquared(FVector P) const;
};
