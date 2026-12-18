#include "Explorer.h"
#include "WyndHorse.h"
#include "BayManeComponent.h"
#include "WyndSidearm.h"
#include "Survey.h"
#include "FigureSteps.h"
#include "Animation/AnimSequence.h"
#include "Components/PoseableMeshComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"

namespace
{
    constexpr double HorseRadius=.49,HorseHalf=1.37;
    constexpr double RideWalk=1.65,RideSprint=AWyndHorse::SprintSpeed;
    constexpr double TakeOff=5.85;
    constexpr double SeatHeight=2.53;

    FCollisionQueryParams RideQuery(const ACharacter& Walker,const AWyndHorse& Bay)
    {
        FCollisionQueryParams Query(SCENE_QUERY_STAT(RideClearance),false,&Walker);
        Query.AddIgnoredActor(&Bay);
        return Query;
    }

    // The same sweep and slope rules apply on the Wynd, under a bridge,
    // and out on the valley paths. All candidate positions are in metres.
    bool Landing(const ACharacter& Walker,FVector At,double Radius,double Half,
        const FCollisionQueryParams& Query,FVector& Centre,double OnFootZ=0.)
    {
        using Survey::WorldScale;
        FHitResult Hit;
        auto* World=Walker.GetWorld();
        if(!World->LineTraceSingleByChannel(Hit,(At+FVector::UpVector*.68)*WorldScale,
            (At-FVector::UpVector*.82)*WorldScale,ECC_Pawn,Query) ||
            Hit.ImpactNormal.Z<OnFootZ || !Walker.GetCharacterMovement()->IsWalkable(Hit)) return false;
        Centre=Hit.ImpactPoint/WorldScale+FVector::UpVector*(Half+.075);
        return !World->OverlapBlockingTestByChannel(Centre*WorldScale,FQuat::Identity,ECC_Pawn,
            FCollisionShape::MakeCapsule(Radius*WorldScale,Half*WorldScale),Query);
    }
}

// The player stays possessed. Keep the exact on-foot settings so a map
// jump or a dismount restores the same movement the player had before.
struct FRideState
{
    float Radius,Half,Acceleration,Brake,Friction,Jump,AirControl,StepHeight,WalkableAngle;
    double Pace=0.,EyeHeight=SeatHeight,BlockedUntil=0.;
    FVector Follow=FVector::ZeroVector;

    explicit FRideState(AWalker& Walker)
    {
        Walker.GetCapsuleComponent()->GetUnscaledCapsuleSize(Radius,Half);
        auto* Move=Walker.GetCharacterMovement();
        Acceleration=Move->MaxAcceleration;
        Brake=Move->BrakingDecelerationWalking;
        Friction=Move->GroundFriction;
        Jump=Move->JumpZVelocity;
        AirControl=Move->AirControl;
        StepHeight=Move->MaxStepHeight;
        WalkableAngle=Move->GetWalkableFloorAngle();
    }
};

bool ARoamController::CanMount() const
{
    const auto* Bay=StreetHorse.Get();
    const auto* Walker=Cast<AWalker>(GetPawn());
    if(!Walker || !Bay || !Bay->Steps || Riding() || Room()!=EOrraRoom::Outside ||
       Walker->IsSliding() || Walker->bIsCrouched || !Walker->GetCharacterMovement()->IsMovingOnGround()) return false;
    const FVector P=Walker->GetActorLocation()/Survey::WorldScale;
    const FVector To=Bay->GetActorLocation()/Survey::WorldScale+FVector(0.,0.,1.08)-P;
    if(To.SizeSquared2D()>FMath::Square(2.8) || FMath::Abs(To.Z)>1.1 ||
        (To.GetSafeNormal2D()|GetControlRotation().Vector())<.22) return false;
    const auto Query=RideQuery(*Walker,*Bay);
    return !GetWorld()->SweepTestByChannel((P+FVector::UpVector*.36)*Survey::WorldScale,
        (P+To)*Survey::WorldScale,FQuat::Identity,ECC_Visibility,FCollisionShape::MakeSphere(20.f),Query);
}

const TCHAR* ARoamController::InteractionPrompt() const
{
    if(Riding())
    {
        if(GetWorld()->GetTimeSeconds()<Ride->BlockedUntil) return TEXT("Move to clear ground to dismount");
        if(GetCharacter()->GetCharacterMovement()->IsFalling()) return nullptr;
        if(GetWorld()->GetTimeSeconds()-SeatChange<5.)
            return TEXT("Dismount     W  Walk     Shift + W  Sprint     A / D or arrows  Steer     S  Back     Space  Jump");
        return GetPawn()->GetVelocity().Size2D()<10.?TEXT("Dismount"):nullptr;
    }
    if(const auto* Door=DoorPrompt()) return Door;
    return CanMount()?TEXT("Mount horse"):nullptr;
}

void ARoamController::MountHorse(AWalker& Walker)
{
    using Survey::WorldScale;
    auto& Bay=*StreetHorse.Get();
    const FTransform Frame(Bay.GetActorQuat(),Bay.GetActorLocation()/WorldScale);
    FVector Centre;
    if(!Landing(Walker,Frame.GetLocation(),HorseRadius,HorseHalf,RideQuery(Walker,Bay),Centre)) return;
    Ride=MakeShared<FRideState>(Walker);
    SeatChange=GetWorld()->GetTimeSeconds();
    SeatFrom=PlayerCameraManager->GetCameraLocation();
    LookFrom=GetControlRotation();
    Bay.BodyFrame=Frame;
    Bay.Bend=0.;
    Bay.RideYaw=Frame.Rotator().Yaw;
    Bay.YawRate=0.;
    Bay.Following=Bay.Backing=false;
    Bay.SetActorEnableCollision(false);
    Bay.SetInstigator(&Walker);
    auto* Move=Walker.GetCharacterMovement();
    Bay.AddTickPrerequisiteComponent(Move);
    Walker.EndSlide();
    Walker.StopJumping();
    Walker.UnCrouch();
    Move->StopMovementImmediately();
    Walker.SetActorLocation(Centre*WorldScale,false,nullptr,ETeleportType::TeleportPhysics);
    Walker.GetCapsuleComponent()->SetCapsuleSize(HorseRadius*WorldScale,HorseHalf*WorldScale);
    Move->bForceNextFloorCheck=true;
    Move->MaxAcceleration=610.f;
    Move->BrakingDecelerationWalking=770.f;
    Move->GroundFriction=4.f;
    Move->JumpZVelocity=TakeOff*WorldScale;
    Move->AirControl=.08f;
    // The long-legged bay can step up a broken tread and cross a short
    // steep seam on an otherwise walkable road. Keep the capsule swept.
    Move->MaxStepHeight=float(.68*WorldScale);
    Move->SetWalkableFloorAngle(54.f);
    Ride->EyeHeight=Centre.Z-HorseHalf+SeatHeight;
    SetControlRotation(FRotator(-7.,Bay.RideYaw,0.));
    bSkipLook=true;
}

bool ARoamController::TravelWithHorse(AWalker& Walker,const FVector& Goal,const FRotator& Facing)
{
    // A successful fast-travel leaves the horse at the departure point.
    // Rejecting a destination must leave the rider and capsule untouched.
    auto* Capsule=Walker.GetCapsuleComponent();
    Capsule->SetCapsuleSize(Ride->Radius,Ride->Half);
    if(!Walker.TeleportTo(Goal,Facing,false,false))
    {
        Capsule->SetCapsuleSize(HorseRadius*Survey::WorldScale,HorseHalf*Survey::WorldScale);
        return false;
    }
    LeaveHorse(Walker,true);
    return true;
}

void ARoamController::LeaveHorse(AWalker& Walker,bool Travelled)
{
    using Survey::WorldScale;
    auto* Move=Walker.GetCharacterMovement();
    auto* Bay=StreetHorse.Get();
    if(!Travelled && Bay)
    {
        if(!Move->IsMovingOnGround()) return;
        const auto Query=RideQuery(Walker,*Bay);
        const FVector Origin=Bay->GetActorLocation()/WorldScale;
        const FVector Side=FRotator(0.,Bay->RideYaw,0.).Quaternion().GetRightVector();
        const double First=(Side|GetControlRotation().Vector())>0.?1.:-1.;
        FVector Exit;
        bool Clear=false;
        for(double Offset:{1.14,-1.14,1.58,-1.58})
        {
            if(!Landing(Walker,Origin+Side*(First*Offset),Ride->Radius/WorldScale,Ride->Half/WorldScale,
                        Query,Exit,FMath::Cos(FMath::DegreesToRadians(Ride->WalkableAngle))))
                continue;
            const FVector From=Origin+FVector::UpVector*1.1;
            // Do not dismount through railings and thin walls.
            if(GetWorld()->SweepTestByChannel(From*WorldScale,Exit*WorldScale,FQuat::Identity,ECC_Pawn,
                FCollisionShape::MakeCapsule(Ride->Radius,Ride->Half*.83),Query)) continue;
            Clear=true;
            break;
        }
        if(!Clear)
        {
            Ride->BlockedUntil=GetWorld()->GetTimeSeconds()+1.5;
            return;
        }
        SeatFrom=PlayerCameraManager->GetCameraLocation();
        LookFrom=GetControlRotation();
        Walker.GetCapsuleComponent()->SetCapsuleSize(Ride->Radius,Ride->Half);
        Walker.SetActorLocation(Exit*WorldScale,false,nullptr,ETeleportType::TeleportPhysics);
    }
    SeatChange=Travelled?-10.:GetWorld()->GetTimeSeconds();
    if(Bay)
    {
        Bay->RemoveTickPrerequisiteComponent(Move);
        Bay->SetInstigator(nullptr);
        Bay->SetActorEnableCollision(true);
        Bay->SetHome(Bay->GetActorLocation()/WorldScale,Bay->RideYaw);
    }
    Walker.GetCapsuleComponent()->SetCapsuleSize(Ride->Radius,Ride->Half);
    Walker.StopJumping();
    Move->StopMovementImmediately();
    Move->MaxAcceleration=Ride->Acceleration;
    Move->BrakingDecelerationWalking=Ride->Brake;
    Move->GroundFriction=Ride->Friction;
    Move->JumpZVelocity=Ride->Jump;
    Move->AirControl=Ride->AirControl;
    Move->MaxStepHeight=Ride->StepHeight;
    Move->SetWalkableFloorAngle(Ride->WalkableAngle);
    Move->MaxWalkSpeed=Preferences.Pace(false);
    Move->bForceNextFloorCheck=true;
    Ride.Reset();
}

void ARoamController::RideInput(AWalker& Walker,float Dt)
{
    using Survey::WorldScale;
    auto* Bay=StreetHorse.Get();
    if(!Bay || WasInputKeyJustPressed(EKeys::E)) return LeaveHorse(Walker);
    if(WasInputKeyJustPressed(EKeys::H)) bMinimap=!bMinimap;
    ReadLook();
    auto* Move=Walker.GetCharacterMovement();
    const bool Ground=Move->IsMovingOnGround();
    const int Forward=int(IsInputKeyDown(EKeys::W))-int(IsInputKeyDown(EKeys::S));
    const int Steer=int(IsInputKeyDown(EKeys::D) || IsInputKeyDown(EKeys::Right))-
        int(IsInputKeyDown(EKeys::A) || IsInputKeyDown(EKeys::Left));
    const bool Sprint=IsInputKeyDown(EKeys::LeftShift) || IsInputKeyDown(EKeys::RightShift);
    const double Speed=Walker.GetVelocity().Size2D()/WorldScale;
    const double Target=Forward>0?(Sprint?RideSprint:RideWalk):Forward<0?-1.1:0.;
    const double Step=FMath::Min(.1,double(Dt));
    const double Fast=Survey::Fade(1.5,RideSprint,Speed);
    const double Rate=Steer*FMath::Lerp(88.,49.,Fast);
    const double Response=9.+Fast*(Steer?3.:6.);
    Bay->YawRate=Ground?FMath::Lerp(Bay->YawRate,Rate,1.-FMath::Exp(-Response*Step)):0.;
    const double Turn=Bay->YawRate*Step;
    const FVector Facing=FRotator(0.,Bay->RideYaw+Turn,0.).Vector();
    const FVector P=Walker.GetActorLocation();
    const auto Query=RideQuery(Walker,*Bay);
    const FVector Normal=Move->CurrentFloor.HitResult.ImpactNormal;
    auto Blocked=[&](FVector Offset)
    {
        // Follow uphill paving with the nose probe. A horizontal sweep
        // into the next riser used to stop the horse on clear inclines.
        if(Ground && Normal.Z>.5)
            Offset.Z=FMath::Clamp(-(Offset|Normal)/Normal.Z,0.,.88);
        return GetWorld()->SweepTestByChannel(P,P+Offset*WorldScale,FQuat::Identity,ECC_Pawn,
            FCollisionShape::MakeSphere(29.f),Query);
    };
    // The capsule protects the rider and barrel. Leave space for the
    // projecting head when steering around a wall at speed.
    const FVector OldHeading=FRotator(0.,Bay->RideYaw,0.).Vector();
    // Never trap the reins against a wall. If already blocked, pivot
    // until the way is clear. The movement sweep still stops translation.
    if(Turn!=0. && (!Blocked(Facing*1.34) || Blocked(OldHeading*1.34)))
    {
        Bay->RideYaw=FRotator::NormalizeAxis(Bay->RideYaw+Turn);
        auto View=GetControlRotation();
        View.Yaw+=Turn;
        SetControlRotation(View);
    }
    const FVector Heading=FRotator(0.,Bay->RideYaw,0.).Vector();
    const bool Obstacle=Forward && Blocked(Heading*(Forward>0.?1.34+Speed*Step:-.83-Speed*Step));
    if(Ground)
    {
        const double Pace=Obstacle?0.:Target;
        Ride->Pace=FMath::FInterpConstantTo(Ride->Pace,Pace,Step,Pace>Ride->Pace?5.5:7.6);
        if(Obstacle) { Ride->Pace=0.; Move->StopMovementImmediately(); }
        Move->MaxWalkSpeed=FMath::Abs(Ride->Pace)*WorldScale;
        if(FMath::Abs(Ride->Pace)>.001) Walker.AddMovementInput(Heading,FMath::Sign(Ride->Pace));
        else Move->StopMovementImmediately();
        if(WasInputKeyJustPressed(EKeys::SpaceBar) && Walker.CanJump()) Walker.Jump();
    }
    if(WasInputKeyJustReleased(EKeys::SpaceBar)) Walker.StopJumping();
    // The reins own movement. Weapons keep the walker's selection,
    // trigger and reload path, after both mouse look and steering.
    if(auto* Item=Walker.HeldItem()) Item->Input(this);
}

bool ARoamController::HorsePosition(FVector& Position) const
{
    const auto* Bay=StreetHorse.Get();
    if(!Bay) return false;
    Position=Bay->GetActorLocation()/Survey::WorldScale;
    return true;
}

void ARoamController::ReinMotion(FVector& Offset,FRotator& Tilt) const
{
    const auto* Bay=StreetHorse.Get();
    if(!Bay || !Riding()) return;
    // Follow the barrel with a short delay at the wrist. Trot has two
    // diagonal impacts, canter and gallop have one longer suspension.
    const double Beat=UE_TWO_PI*Bay->Cycle;
    const double Load=Bay->Weight*(1.-Bay->Air)*Survey::Fade(.08,.56,GetWorld()->GetTimeSeconds()-SeatChange);
    const double Trot=Bay->RunWeight*(1.-Bay->CanterWeight);
    const double Amount=Load*(.12+.32*Bay->RunWeight+.56*Bay->Extension);
    const double Rise=FMath::Lerp(FMath::Cos(Beat-1.04)+.18*FMath::Cos(2.*Beat-.51),
        FMath::Cos(2.*Beat-.60),Trot);
    const double Roll=FMath::Sin(Beat-.47);
    const double Lag=FMath::Sin(Beat-1.18);
    Offset=FVector(.008*Lag,.014*Roll-.006*Bay->Lean,-.017*Rise)*Amount;
    Tilt=FRotator(-1.24*Rise,.84*Lag,1.87*Roll+.64*Bay->Lean)*Amount;
}

bool ARoamController::RiderCamera(FMinimalViewInfo& View) const
{
    const auto* Bay=StreetHorse.Get();
    if(Riding() && Bay)
    {
        // Stay behind the withers. Never inherit the neck, terrain roll
        // or jump pitch. The eye spring runs once per movement tick.
        const FVector Offset=Ride->Follow-FVector(.22,0.,0.);
        View.Location=GetPawn()->GetActorLocation()+
            FRotator(0.,Bay->RideYaw,0.).RotateVector(Offset)*Survey::WorldScale;
        View.Location.Z=(Ride->EyeHeight+Offset.Z)*Survey::WorldScale;
    }
    const double Blend=Survey::Fade(0.,Riding()?.56:.38,GetWorld()->GetTimeSeconds()-SeatChange);
    if(Blend<1.)
    {
        View.Location=FMath::Lerp(SeatFrom,View.Location,Blend);
        View.Location.Z+=24.*FMath::Sin(UE_DOUBLE_PI*Blend);
        View.Rotation=FQuat::Slerp(LookFrom.Quaternion(),View.Rotation.Quaternion(),Blend).Rotator();
    }
    if(bInspect && Riding() && Bay && FParse::Param(FCommandLine::Get(),TEXT("HorseProfile")))
    {
        const FRotator Heading(0.,Bay->RideYaw,0.);
        View.Location=Bay->GetActorLocation()+Heading.RotateVector(FVector(0.,-302.,129.));
        View.Rotation=FRotator(-2.,Bay->RideYaw+90.,0.);
        View.FOV=82.f;
    }
    return Riding() || Blend<1.;
}

bool AWyndHorse::ReadGaits()
{
    // Decode the in-place takes once on approach. No animation
    // decompression, loading or allocation in the mounted tick.
    auto Read=[this](const TCHAR* Path,TArray<FTransform>& Track)
    {
        auto* Clip=LoadObject<UAnimSequence>(nullptr,Path);
        if(!Clip || Clip->GetSkeleton()!=Steps->Body->GetSkeleton()) return false;
        const int32 Count=Clip->GetNumberOfSampledKeys()-1; // last key repeats the first
        const int32 Bones=Mesh->GetNumBones();
        if(Count<2 || !Bones) return false;
        Track.SetNum(Count*Bones);
        for(int32 I=0;I<Count;++I)
        {
            const FAnimExtractContext Time(double(I)*Clip->GetPlayLength()/Count);
            for(int32 J=0;J<Bones;++J)
                Clip->GetBoneTransform(Track[I*Bones+J],FSkeletonPoseBoneIndex(J),Time,false);
        }
        return true;
    };
    return Read(TEXT("/Game/Figures/ValeHorse_Trot.ValeHorse_Trot"),Trot) &&
        Read(TEXT("/Game/Figures/ValeHorse_CanterL.ValeHorse_CanterL"),CanterL) &&
        Read(TEXT("/Game/Figures/ValeHorse_CanterR.ValeHorse_CanterR"),CanterR);
}

double AWyndHorse::RidingFloor(FVector Point) const
{
    FCollisionQueryParams Query(SCENE_QUERY_STAT(MountedHoof),false,this);
    if(const auto* PC=GetWorld()->GetFirstPlayerController()) Query.AddIgnoredActor(PC->GetPawn());
    FHitResult Hit;
    return GetWorld()->LineTraceSingleByChannel(Hit,(Point+FVector::UpVector*.5)*Survey::WorldScale,
        (Point-FVector::UpVector*.65)*Survey::WorldScale,ECC_Pawn,Query) && Hit.ImpactNormal.Z>.6 ?
        Hit.ImpactPoint.Z/Survey::WorldScale:Point.Z;
}

void AWyndHorse::RidePose(const ARoamController& PC,double Dt,double WalkSpeed)
{
    using Survey::WorldScale;
    const double Previous=Speed;
    const bool Mounted=PC.Riding();
    auto* Walker=PC.GetCharacter();
    if(Mounted && (PC.IsMapOpen() || PC.IsSettingsOpen()))
    {
        YawRate=0.;
        PC.Ride->Pace=0.;
    }
    const auto* Move=Walker->GetCharacterMovement();
    const bool Aloft=Mounted && Move->IsFalling();
    const FVector Facing=FRotator(0.,RideYaw,0.).Vector();
    const FVector Velocity=Mounted?Walker->GetVelocity()/WorldScale:Facing*WalkSpeed;
    Speed=Velocity.Size2D();
    Backing=(Velocity|Facing)<-.01;
    const bool WasWalking=RunWeight<.5 && Air<=0.;
    const double Blend=1.-FMath::Exp(-8.*Dt);
    const double Rate=FMath::Abs(FMath::DegreesToRadians(YawRate));
    const double Travel=FMath::Max(Speed,Rate*.6);
    if(Travel>.01 && Still>=2.1) Cycle=0.;
    Still=Travel>.01?0.:Still+Dt;

    // One stride clock for the walk, diagonal trot and either lead.
    // Change lead as we gather into canter, never in the middle of a stance.
    if(CanterWeight==0. && !Aloft) RightLead=YawRate>4.;
    RunWeight=FMath::FInterpConstantTo(RunWeight,Survey::Fade(1.7,3.1,Speed),Dt,4.6);
    CanterWeight=FMath::FInterpConstantTo(CanterWeight,Survey::Fade(3.25,5.35,Speed),Dt,3.3);
    Extension+=(Survey::Fade(4.1,RideSprint,Speed)-Extension)*Blend;
    const double OldCycle=Cycle;
    const double Walk=FMath::Lerp(FMath::Min(1.6,.93+.42*Speed),.82,Survey::Fade(.25,1.25,Rate));
    const double Canter=2.64+.37*FMath::Max(0.,Speed-4.);
    Stride=FMath::Lerp(Walk,FMath::Lerp(2.08,Canter,CanterWeight),RunWeight);
    const double Cadence=Mounted?.85:.85+.19*Survey::Fade(.1,.58,Rate);
    PhaseStep=Still<2.1?Dt*FMath::Clamp(Travel/Stride,Cadence,2.18):0.;
    Cycle=FMath::Fmod(Cycle+PhaseStep,1.);
    Idle=FMath::Fmod(Idle+Dt*30.,double(Steps->IdleFrames));
    Weight+=(Survey::Fade(.01,.92,Travel)-Weight)*Blend;
    Drive+=(FMath::Clamp((Speed-Previous)/Dt,-7.6,5.5)/5.5-Drive)*Blend;
    const double Bank=FMath::Clamp(FMath::DegreesToRadians(YawRate)*Speed/7.,-1.,1.);
    Lean+=(Bank-Lean)*(1.-FMath::Exp(-5.5*Dt));
    Bend+=(FMath::Clamp(YawRate*.118,-8.,8.)-Bend)*Blend;

    // The actual flight can be longer downhill. Keep the legs reaching
    // until the movement capsule touches down, then absorb the impact.
    if(InFlight && !Aloft) LandingAge=0.;
    else LandingAge=FMath::Min(1.,LandingAge+Dt);
    InFlight=Aloft;
    JumpPhase=Aloft?FMath::Clamp(.5-.5*Velocity.Z/TakeOff,0.,1.):1.;
    Air=FMath::FInterpConstantTo(Air,Aloft?1.:0.,Dt,Aloft?5.:5.8);
    ArcPitch+=(FMath::Clamp(Velocity.Z*1.65,-8.,9.)-ArcPitch)*(1.-FMath::Exp(-15.*Dt));
    if(!WasWalking && RunWeight<.5 && Air<=0.)
        for(auto& Foot:Feet) Foot.Placed=Foot.Planned=Foot.Swing=false;

    if(Mounted)
    {
        auto& Seat=*PC.Ride;
        FVector Centre=Walker->GetActorLocation()/WorldScale;
        const double Gap=Move->IsMovingOnGround()?FMath::Clamp(Move->CurrentFloor.FloorDist/WorldScale,0.,.06):0.;
        Centre.Z-=HorseHalf+Gap;
        const FVector Normal=Move->CurrentFloor.HitResult.ImpactNormal;
        const double Slope=Aloft?0.:FMath::RadiansToDegrees(FMath::Atan2(-(Facing|Normal),Normal.Z));
        const double Pitch=FMath::Lerp(BodyFrame.Rotator().Pitch,FMath::Clamp(Slope,-23.,23.),
            1.-FMath::Exp(-(Aloft?3.5:8.)*Dt));
        BodyFrame=FTransform(FRotator(Pitch,RideYaw,0.),Centre);

        const double Eye=Centre.Z+SeatHeight;
        Seat.EyeHeight=Eye+FMath::Clamp(Seat.EyeHeight-Eye,-.19,.19)*FMath::Exp(-18.*Dt);
    }
    bool Supporting[4];
    for(int32 K=0;K<4;++K) Supporting[K]=Feet[K].Loaded;
    if(Mane) Mane->Stream(Speed,Cycle,Lean,Dt);
    Pose(Dt);
    if(!Mounted) return;

    // Sample the seat on the posed barrel after the legs have taken
    // the load. Low-pass the displacement without rotating the horizon.
    const auto& Bones=Mesh->BoneSpaceTransforms;
    const FTransform Back=Bones[Barrel]*Bones[0];
    const FVector SeatPoint=Back.TransformPosition(FVector(38.,0.,30.))/WorldScale;
    const double Ground=1.-Air;
    FVector Target;
    Target.X=.024*Extension+.052*Air+.010*Drive+Ground*.47*(SeatPoint.X+.187);
    Target.Y=Ground*.51*SeatPoint.Y+.023*Lean;
    Target.Z=Ground*FMath::Clamp((SeatPoint.Z-1.575)*.49,-.032,.032)-.018*Air;
    auto& Follow=PC.Ride->Follow;
    Follow+=(Target-Follow)*(1.-FMath::Exp(-17.*Dt));

    if(Aloft || Speed<=.25) return;
    for(int32 K=0;K<4;++K)
    {
        const auto& Foot=Feet[K];
        const bool Fast=RunWeight>=.5;
        const bool Step=OldCycle>Cycle?Foot.Impact>OldCycle || Foot.Impact<=Cycle:
            Foot.Impact>OldCycle && Foot.Impact<=Cycle;
        if(Fast?(!Supporting[K] && Foot.Loaded):(Step && Foot.Placed))
            CastChecked<AWalker>(Walker)->Hoofbeat(Foot.Plant.GetLocation(),Fast?(K<2?.88f:.76f):.61f,K<2);
    }
}

namespace
{
    double WrapPhase(double T) { return T-FMath::FloorToDouble(T); }
}

void AWyndHorse::BlendRide()
{
    if(RunWeight<=0. && Air<=0.) return;
    auto& Bones=Mesh->BoneSpaceTransforms;
    auto Read=[&](const TArray<FTransform>& Track,double Phase,int32 Bone)
    {
        const int32 Count=Track.Num()/Bones.Num();
        const double At=WrapPhase(Phase)*Count;
        const int32 I=FMath::FloorToInt(At);
        FTransform Out;
        Out.Blend(Track[I*Bones.Num()+Bone],Track[((I+1)%Count)*Bones.Num()+Bone],At-I);
        return Out;
    };
    // Meet the walk's two adjacent strikes halfway as the trot pairs up.
    // The same diagonal lands together in the three-beat canter.
    const double Diagonal=Cycle+.125;
    const double Lead=Diagonal+(RightLead?.75:.25);
    const auto& Canter=RightLead?CanterR:CanterL;
    const double InAir=Survey::Fade(0.,1.,Air);
    struct FLimbSample
    {
        double TrotAt,CanterAt,JumpAt,Swing,Tuck;
    } Legs[4];
    for(int32 K=0;K<4;++K)
    {
        auto& Foot=Feet[K];
        const bool Front=K<2;
        const bool Inside=(K%2==1)==RightLead;
        const double Pair=(K==0 || K==3)?.5:0.;
        const double Strike=Front?(Inside?.5:.25):(Inside?.25:0.);
        // Split the diagonal at full extension. Advance at ground
        // speed through stance and spend the extra stride in suspension.
        const double Split=(Strike==.25?(Front?.082:-.082):0.)*Extension;
        const double Contact=Front && Inside?.40:.45;
        const double PairOffset=Front?(Inside?.25:0.):(Inside?0.:-.25);
        const double Phase=WrapPhase(Diagonal-Pair+CanterWeight*(PairOffset-Split));
        constexpr double TrotContact=9./22.;
        const double Span=FMath::Lerp(2.08*TrotContact,2.64*Contact,CanterWeight);
        const double Hold=FMath::Min(.56,Span/Stride);
        if(Air>0. || RunWeight<.5 || Foot.StanceLength<=0. || Foot.LastPhase-Phase>.5)
        {
            // A support value from zero to one is stance. One to two is
            // the return swing. Both clips sample the same part of the step.
            Foot.StanceLength=Air>0. || RunWeight<.5?0.:Span;
            Foot.Support=Phase<Hold?Phase/Hold:1.+(Phase-Hold)/(1.-Hold);
        }
        else if(Foot.Loaded)
        {
            // Commit the contact distance at touchdown. Changing gaits
            // mid-step must never drag a leg farther behind the barrel.
            Foot.Support+=PhaseStep*Stride/Foot.StanceLength;
        }
        else
        {
            const double Left=1.-Phase;
            Foot.Support+=(2.-Foot.Support)*PhaseStep/(Left+PhaseStep);
        }
        Foot.LastPhase=Phase;
        auto& Leg=Legs[K];
        Leg.Swing=FMath::Max(0.,Foot.Support-1.);
        auto At=[&](double Stance)
        {
            return Stance*FMath::Min(1.,Foot.Support)+(1.-Stance)*Leg.Swing;
        };
        Leg.CanterAt=Strike+At(Contact);
        Leg.TrotAt=Pair+At(TrotContact);

        // The leading fore reaches last. The hind legs trail the body
        // before drawing forward as the front pair unfold.
        const double T=JumpPhase+(Inside?-.033:.033);
        Leg.JumpAt=Pair+(Front?.61+.38*Survey::Fade(.36,.91,T):
            .43+.42*Survey::Fade(.06,1.,T));
        Leg.Tuck=InAir*Survey::Fade(.01,.29,T)*(1.-Survey::Fade(.48,.84,T));
    }
    for(int32 I=0;I<Bones.Num();++I)
    {
        const int32 K=BoneLeg[I];
        if(RunWeight>0.)
        {
            FTransform Pace=Read(Trot,K<0?Diagonal:Legs[K].TrotAt,I);
            if(CanterWeight>0.) Pace.BlendWith(Read(Canter,K<0?Lead:Legs[K].CanterAt,I),CanterWeight);
            Bones[I].BlendWith(Pace,RunWeight);
        }
        if(InAir>0.)
        {
            // Carry the back and hair through a continuous arc even
            // when the jump started from a standstill.
            const FTransform Jump=K<0?Read(Canter,.015+.42*JumpPhase,I):Read(Trot,Legs[K].JumpAt,I);
            Bones[I].BlendWith(Jump,InAir);
        }
    }
    for(int32 K=0;K<4;++K)
    {
        auto Flex=[&](int32 Joint,double Degrees)
        {
            auto& Bone=Bones[Feet[K].Joint[Joint]];
            Bone.SetRotation(FRotator(Degrees,0.,0.).Quaternion()*Bone.GetRotation());
        };
        const double Tuck=Legs[K].Tuck;
        if(K<2)
        {
            // Raise the forearm, fold the cannon underneath it, then
            // straighten the pastern before contact. Retain bone lengths.
            const double S=Legs[K].Swing;
            const double Lift=Survey::Fade(.02,.32,S)*(1.-Survey::Fade(.4,.78,S))*
                Extension*CanterWeight*(1.-InAir);
            Flex(1,21.*Tuck+7.*Lift);
            Flex(2,-59.*Tuck-26.*Lift);
            Flex(3,18.*Tuck+11.*Lift);
        }
        else
        {
            const double Trail=InAir*(1.-Survey::Fade(.26,.60,JumpPhase));
            Flex(0,-12.*Trail);
            Flex(1,9.*Trail-7.*Tuck);
            Flex(2,12.*Tuck);
        }
    }
}

void AWyndHorse::CarryRider()
{
    auto& Bones=Mesh->BoneSpaceTransforms;
    const double Beat=2.*UE_DOUBLE_PI*Cycle;
    const double Walk=Weight*(1.-RunWeight)*(1.-Air);
    const double Sway=-FMath::Cos(Beat-.75*UE_DOUBLE_PI)*Walk;
    const double Settle=Survey::Fade(0.,.105,LandingAge)*(1.-Survey::Fade(.105,.38,LandingAge));
    const double Gather=Air*ArcPitch;
    const double Rock=Drive*1.14+Gather-2.3*Settle;
    const FQuat Tilt=FRotator(Rock,0.,6.*Lean+.52*Sway).Quaternion();
    const FVector Pivot(0.,0.,1.25);
    const FVector Shift(-.016*Drive+.022*Settle,.014*Sway+.042*Lean,
        -.009*Walk*(.5+.5*FMath::Cos(4.*Beat-1.15))-.052*Settle);
    Bones[0].AddToTranslation((Shift+Pivot-Tilt.RotateVector(Pivot))*Survey::WorldScale);
    Bones[0].SetRotation(Tilt*Bones[0].GetRotation());

    // Extend over the bit on acceleration and gather on the slowdown.
    // The neck balances the grade and jump independently of the barrel.
    const double Slope=BodyFrame.Rotator().Pitch;
    const double Nod=1.25*Walk*FMath::Sin(2.*Beat-.25);
    const double Reach=-3.45*Drive-3.8*Extension;
    const double Counter=-.96*Slope-1.22*Gather;
    // The neck loads with the leading fore and releases into suspension.
    // Delay the poll slightly so the ears don't pitch in lockstep.
    const double Bound=CanterWeight*(1.-Air);
    const double Rocking=Bound*(1.42*FMath::Sin(Beat-1.24)+.34*FMath::Sin(2.*Beat-.35));
    const double Dip=Nod+Counter+Reach-4.1*Air-2.4*Settle+Rocking;
    const FQuat NeckTurn=FRotator(Dip,Bend,.84*Lean).Quaternion();
    const FQuat Poll=FRotator(-.64*Dip-.26*Slope-1.8*Settle+.77*Bound*FMath::Sin(Beat-1.94),
        .42*Bend+.52*Bound*FMath::Sin(Beat+.33),-3.8*Lean).Quaternion();
    Bones[Neck].SetRotation(NeckTurn*Bones[Neck].GetRotation());
    Bones[Head].SetRotation(Poll*Bones[Head].GetRotation());
}
