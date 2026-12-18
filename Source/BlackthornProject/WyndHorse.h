#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WyndHorse.generated.h"

class ARoamController;

// One persistent bay. Its position and local wandering stay live when
// distance culling releases the rendered horse and its animation bank.
UCLASS()
class AWyndHorse : public AActor
{
    GENERATED_BODY()
public:
    static constexpr double SprintSpeed=11.; // metres per second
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

    FVector Base=FVector::ZeroVector,UpStreet=FVector::ForwardVector,Across=FVector::RightVector;
    double Length=0.,LandingGrade=0.,LowerGrade=0.,UpperGrade=0.;
    TArray<float> Paving;
    double Grade(double S) const;
    double Stone(FVector Point) const;
    FVector Street(double S,double Side) const;
    void ReadStreet(const TMap<FName,TArray<FTransform>>& Models);

    FRandomStream Choice{61729};
    FVector Home,Goal;
    double Rest=0.,Speed=0.,Amble=.67,Sense=0.,Idle=0.,Bend=0.;
    double Cycle=0.,PhaseStep=0.,Stride=0.,Still=0.;
    double Weight=0.,Drive=0.,Lean=0.,Compression=0.;
    bool Following=false,Backing=false;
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
    void SetHome(FVector Point,double Yaw);
    double Wander(const ARoamController& PC,FVector Player,double Dt);
    void Pose(double Dt);
    bool BindHooves();
    FTransform PlaceHoof(const FTransform& Frame,FVector Offset) const;
    FTransform StepHoof(FFoot& Foot,const FTransform& Frame,double Dt);
    void FitHooves(const FTransform& Frame,double Dt);

    FTransform BodyFrame=FTransform::Identity;
    double RideYaw=0.,YawRate=0.,RunWeight=0.,CanterWeight=0.,Extension=0.;
    double Air=0.,JumpPhase=0.,ArcPitch=0.,LandingAge=1.;
    bool RightLead=false,InFlight=false;
    TArray<FTransform> Trot,CanterL,CanterR;
    bool ReadGaits();
    void RidePose(const ARoamController& PC,double Dt,double WalkSpeed);
    void BlendRide();
    void CarryRider();
    double RidingFloor(FVector Point) const;
};
