#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WyndHorse.generated.h"

class ARoamController;

// The loose horse follows the surveyed inn frontage. When ridden it
// follows the player's movement capsule out into the valley.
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
    double Stone(FVector Point) const;
    FVector Street(double S,double Side) const;
    void ReadStreet(const TMap<FName,TArray<FTransform>>& Models);

    FRandomStream Choice{61729};
    double Along=6.8,Direction=-1.,Turn=0.,Goal=2.1,Rest=0.,Speed=0.,Amble=.86;
    double Sense=0.,Lost=0.,Idle=0.,Bend=0.;
    double Cycle=0.,PhaseStep=0.,Stride=0.,Still=0.;
    double Weight=0.,Drive=0.,Lean=0.,Compression=0.;
    double Approach=0.;
    bool Following=false,Waiting=false,Backing=false;
    int32 Neck=INDEX_NONE,Head=INDEX_NONE,Barrel=INDEX_NONE;
    struct FFoot
    {
        int32 Toe,Joint[4]; // shoulder or hip through fetlock
        double Impact;
        FVector Mid,Rest;
        TArray<FVector2D> Roll; // authored toe height and heel pitch
        FTransform Plant,Land; // world metres, held between footfalls
        bool Placed=false,Planned=false,Swing=false;
        double Support=0.,StanceLength=0.,LastPhase=0.;
        bool Loaded=false;
        FVector ReleaseOffset=FVector::ZeroVector;
    };
    FFoot Feet[4];
    TArray<int8> BoneLeg;
    void Move(const ARoamController& PC,FVector Player,double Dt);
    void Pose(FVector Player,double Dt);
    FTransform StreetFrame(double Ahead) const;
    bool BindHooves();
    FTransform PlaceHoof(const FTransform& Frame,FVector Offset) const;
    FTransform StepHoof(FFoot& Foot,const FTransform& Frame);
    void FitHooves(const FTransform& Frame,double Dt);

    TOptional<FTransform> Saddle;
    double RideYaw=0.,YawRate=0.,RunWeight=0.,CanterWeight=0.,Extension=0.;
    double Air=0.,JumpPhase=0.,ArcPitch=0.,LandingAge=1.;
    bool RightLead=false,InFlight=false;
    TArray<FTransform> Trot,CanterL,CanterR;
    bool ReadGaits();
    void RidePose(const ARoamController& PC,double Dt);
    void BlendRide();
    void CarryRider();
    double RidingFloor(FVector Point) const;
};
