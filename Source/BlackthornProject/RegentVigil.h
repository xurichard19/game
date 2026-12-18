#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "RegentPath.h"
#include "Survey.h"
#include "RegentVigil.generated.h"

class ARoamController;
class AWalker;

// World positions and animation targets are in metres. The pose and the sword
// share a single grip transform, including on the frame the blade leaves rock.
UCLASS()
class URegentVigil : public UActorComponent
{
    GENERATED_BODY()
public:
    URegentVigil();
    static void Station(AActor* Estate);
    virtual void TickComponent(float Delta,ELevelTick Kind,FActorComponentTickFunction* Tick) override;
    static constexpr double WatchTime=5.,RiseTime=1.80,DrawTime=1.15;

private:
    enum class EAct : uint8 { Weep, Rise, Draw, Run, Cut, Intercept, Guard, Return, Plant, Sit, Circle, Rush,
        Hurl, Retrieve, Recover };
    enum class EAttack : uint8 { Sweep, Slam, Thrust, Hip, Hook, Teep };
    enum class ECue : uint8 { Mail, Catch, Stone, Steel, Right, Left, Step };
    static constexpr double Scale=1.20;
    static constexpr double Sprint=6.4, Reach=2.9, Challenge=5.3, WatchRadius=12., DepartTime=20.;
    static constexpr double HurlTime=1.05,RecoverTime=1.06,HookReach=1.53;
    static FVector Hilt() { return {.43,.78,1.38}; }
    FRegentPath Route;
    EAct Act=EAct::Weep;
    double Age=0., Gaze=0., Clock=0., Facing=0., Pace=0., Stride=0., Side=1., AimPitch=0.;
    double Speed=0., Turn=0., YawSpeed=0., Away=0.;
    double CutTime=.76,LastBlow=-1.;
    EAttack AttackKind=EAttack::Sweep;
    int Sweeps=0;
    bool PointNext=false;
    double ArcHeight=0., NextGap=0.;
    FVector Launch, Landing, Approach;
    FRandomStream Tactics;
    double AimYaw=0.,TrackAt=0.,Tracked=0.,Boxing=0.,IdleAmount=0.;
    FVector FirstAim=FVector::ZeroVector;
    bool Armed=true,FlyingSword=false,ReturningSword=false,ThrowHit=false,RunningIn=false;
    bool FetchOnExit=false,FetchDue=false;
    bool Uppercut=false,Skimmed=false;
    FVector BladeGrip=FVector::ZeroVector,BladeTip=FVector::ZeroVector,SwordVelocity=FVector::ZeroVector;
    FVector EmbedNormal=FVector::ZeroVector;
    FQuat EmbeddedSteel=FQuat::Identity;
    FVector Pickup=FVector::ZeroVector;
    TArray<FVector> FetchPath;
    int FetchLeg=0;
    double PlanAgain=0.;
    double FlightAge=0.;
    TArray<TWeakObjectPtr<class UGroundsMesh>> Scars;
    FVector PreviousFist[2]{};
    FVector PreviousHeel=FVector::ZeroVector;
    double NextTeep=0.,KickSpeed=0.;
    int Hooks=0;
    int Chain=0, Openings=0;
    double CircleTime=.6,CircleSide=-1.,GuardBias=0.,RushBlend=0.;
    FVector RushEnd=FVector::ZeroVector;
    bool Connected=false;
    int Recoils=0;
    FVector PrevGrip=FVector::ZeroVector,PrevTip=FVector::ZeroVector;
    FVector PrevTarget=FVector::ZeroVector,RecoilVelocity=FVector::ZeroVector;
    FVector Base=FVector::ZeroVector, Feet=FVector::ZeroVector;
    FVector Post=FVector::ZeroVector, LastInside=FVector::ZeroVector;
    bool Outside=false, OnShelf=false;
    bool Visible=false, Review=false;
    UPROPERTY() TObjectPtr<class UPoseableMeshComponent> Armour;
    UPROPERTY() TObjectPtr<class UStaticMeshComponent> Blade;
    UPROPERTY() TObjectPtr<class UCapsuleComponent> Blocker;
    UPROPERTY() TArray<TObjectPtr<class USoundBase>> Sounds;
    UPROPERTY() TObjectPtr<class USoundAttenuation> Falloff;

    struct FLimb
    {
        int Arm,Elbow,Hand,Fingers,Thigh,Shin,Foot,Couter,Poleyn,Tasset;
    };
    FLimb Limb[2];
    FVector PlantAt[2]{};
    FVector SoleTrace[2]{};
    FQuat PlantTilt[2]{FQuat::Identity,FQuat::Identity};
    double SupportLift=0.;
    double SoleHeading[2]{},SolePitch[2]{};
    bool Planted[2]{};
    double PlantYaw[2]{}, LiftTime[2]{}, FootClock=0.;
    double GroundDrop=0.;
    int Replant=-1;
    int Pelvis=0,Spine=0,Chest=0,Head=0,Cape=0,Train=0;
    bool Load();
    bool Watching(ARoamController* Player,const FVector& Walker) const;
    void Change(EAct Next);
    void Play(ECue Cue,float Gain,float Pitch);
    bool CanReach(FVector Target) const;
    bool Leaping() const { return Act==EAct::Cut && ArcHeight>0.; }
    bool InAir() const { return Leaping() && FlightPhase()>0. && FlightPhase()<1.; }
    double FlightPhase() const;
    double StrikePhase(double Elapsed) const;
    void BeginAttack(EAttack Kind,double Height=0.);
    void CloseAttack(FVector Target);
    bool TryGap(FVector Target);
    void TrackGap(FVector Target,double Dt);
    void ThrowSword(FVector Target);
    void FlySword(AWalker* Walker,double Dt);
    bool PickupSpot(FVector& Stand,int Skip=0) const;
    bool PlanPickup();
    bool GoForSword(bool Returning);
    void RetrieveSword(FVector Target,double Dt);
    void BoxingPose(const FVector& ReadyGrip,const FQuat& ReadySteel,double Resting,double LeanSide,
        double PassTime,double NextSide);
    bool TryCircle(FVector Target);
    void Orbit(FVector Target,double Dt);
    void Charge(FVector Target,double Dt);
    void CheckContact(AWalker* Walker,double Dt,bool Thrown);
    void StudyBoxing(double Dt);
    void StudyBasin();
    void StudyDynamics();
    void StudyPosture(double Dt);
    void Strike(FVector Target,double Dt);
    void ResumePursuit(FVector Target,double Dt);
    void Face(double Angle,double Rate,double Dt);
    double StrideLength() const;
    void Footfalls(FVector Start,double Dt);
    void Follow(FVector Target,double Dt);
    void Animate();
    void Study(double Dt,bool Looking);
};
