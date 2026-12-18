#pragma once
#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "FigureSteps.generated.h"

// A loop uses the same pair of frames and blend weight for every bone.
struct FFigureSample
{
    TConstArrayView<FTransform> A,B;
    double Alpha;

    FTransform operator[](int32 Bone) const
    {
        FTransform Result;
        Result.Blend(A[Bone],B[Bone],Alpha);
        return Result;
    }
    void Write(TArrayView<FTransform> Pose) const
    {
        for(int32 I=0;I<Pose.Num();++I) Pose[I].Blend(A[I],B[I],Alpha);
    }
};

// Samples are parent-local, in reference skeleton order. Keeping the
// two loops and the carved poses together allows exact mid-stride holds.
UCLASS()
class UFigureSteps : public UDataAsset
{
    GENERATED_BODY()
public:
    UPROPERTY() TObjectPtr<class USkeletalMesh> Body;
    UPROPERTY() int32 IdleFrames=0;
    UPROPERTY() int32 WalkFrames=0;
    UPROPERTY() int32 Carvings=0;
    UPROPERTY() float Stride=0.f;
    UPROPERTY() TArray<FTransform> Samples;

    FFigureSample Loop(int32 First,int32 Frames,double Frame,int32 Bones) const
    {
        const int32 Key=FMath::FloorToInt(Frame);
        const TConstArrayView<FTransform> Data=Samples;
        return {Data.Slice((First+Key%Frames)*Bones,Bones),
                Data.Slice((First+(Key+1)%Frames)*Bones,Bones),Frame-Key};
    }
};

// Local surface heights in millimetres. The player's continuous
// collision stays separate from the surface under the boots.
UCLASS()
class UFigurePaving : public UDataAsset
{
    GENERATED_BODY()
public:
    static constexpr int32 Columns=201, Rows=326;
    static constexpr double Spacing=.02;
    static constexpr double BridgeStart=-37.;
    static constexpr int32 BridgeStrips=6, TreadWidth=21, TreadRows=199;
    static constexpr int32 BridgeSamples=BridgeStrips*Columns*Rows;
    static constexpr int32 RoadSamples=BridgeSamples+2*TreadWidth*TreadRows;
    double BridgeHeight(const FVector& Point) const;
    UPROPERTY() TArray<int16> Heights;
#if WITH_EDITOR
    UFUNCTION(BlueprintCallable,Category="Blackthorn")
    static bool BakePaving();
    UFUNCTION(BlueprintCallable,Category="Blackthorn")
    static bool BakeBridge();
private:
    bool AddSurface(const FString& Name,const FVector& Origin,int32 W=Columns,int32 H=Rows);
#endif
};
