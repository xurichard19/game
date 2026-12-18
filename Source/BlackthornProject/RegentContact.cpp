#include "RegentVigil.h"
#include "Explorer.h"
#include "Components/CapsuleComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"

namespace
{
    // Walking input clamps or zeros velocity every frame. Keep the brief
    // recoil separate, but move the real player capsule with normal sweeps.
    constexpr double Brake=22.; // metres per second squared
    void ApplyRecoil(AWalker& Walker,FVector& Velocity,double Dt)
    {
        if(Velocity.IsZero() || Dt<=0.) return;
        const double Speed=Velocity.Size();
        const double T=FMath::Min(Dt,Speed/Brake);
        FVector Delta=Velocity*(T*(1.-.5*Brake*T/Speed)*Survey::WorldScale);
        Velocity*=FMath::Max(0.,1.-Brake*Dt/Speed);

        auto* Move=Walker.GetCharacterMovement();
        const int Steps=FMath::Max(1,FMath::CeilToInt(Delta.Size()/7.5));
        Delta/=Steps;
        for(int I=0;I<Steps;++I)
        {
            // Follow the supporting triangle. Stop at a drop, even if the
            // player's own movement would carry them over the edge.
            if(Move->IsMovingOnGround())
            {
                // Each substep starts from a horizontal displacement. A
                // previous step's slope would cancel the next one's rise.
                Delta.Z=0.;
                FFindFloorResult Below;
                Move->FindFloor(Walker.GetActorLocation()+Delta,Below,false);
                if(!Below.IsWalkableFloor() || Below.GetDistanceToFloor()>Move->MaxStepHeight)
                {
                    Velocity=FVector::ZeroVector;
                    return;
                }
                const FVector Floor=Below.HitResult.ImpactNormal;
                if(Floor.Z>.5) Delta.Z=-(Floor.X*Delta.X+Floor.Y*Delta.Y)/Floor.Z;
            }
            FHitResult Hit;
            Move->SafeMoveUpdatedComponent(Delta,Walker.GetActorQuat(),true,Hit);
            if(Hit.IsValidBlockingHit() && Move->IsMovingOnGround() && Move->IsWalkable(Hit))
            {
                // A seam can present a steeper face than the initial
                // probe. Finish along that face with a second sweep.
                const FVector N=Hit.ImpactNormal;
                FVector Rest=Delta*(1.-Hit.Time);
                Rest.Z=-(N.X*Rest.X+N.Y*Rest.Y)/N.Z;
                Move->SafeMoveUpdatedComponent(Rest,Walker.GetActorQuat(),true,Hit);
            }
            if(Hit.bBlockingHit) { Velocity=FVector::ZeroVector; return; }
        }
    }
}

void URegentVigil::CheckContact(AWalker* Walker,double Dt,bool Thrown)
{
    if(!Walker || Dt<=0.) return;
    const auto* Capsule=Walker->GetCapsuleComponent();
    const FVector Target=Capsule->GetComponentLocation()/Survey::WorldScale;
    const FVector Grip=Blade->GetComponentLocation()/Survey::WorldScale;
    const FVector Tip=Grip-Blade->GetUpVector()*(1.65*Scale);
    const bool Travelled=FVector::DistSquared(Target,PrevTarget)>FMath::Square(.65+Dt*22.);
    if(Travelled) RecoilVelocity=FVector::ZeroVector;

    const bool Slam=AttackKind==EAttack::Slam, Thrust=AttackKind==EAttack::Thrust;
    const bool Hip=AttackKind==EAttack::Hip;
    // Only the outgoing stroke can connect. Never hit on the backswing,
    // while running with the trailing sword, or while changing guard.
    double Remaining=Dt;
    const bool Punch=Act==EAct::Cut && AttackKind==EAttack::Hook;
    const bool Kick=Act==EAct::Cut && AttackKind==EAttack::Teep;
    const double Start=Kick?.355:Punch?(Uppercut?.385:.26):Slam?.50:Thrust?.34:Hip?.25:.29;
    const double End=Kick?.57:Punch?(Uppercut?.565:.68):Slam?.73:Thrust?.75:Hip?.68:.62;
    // Clip the swept edge to the active part of the *posed* stroke,
    // including frames that straddle the end of a fast follow-through.
    const bool Attacking=Act==EAct::Cut && !Connected;
    const double Before=Attacking?StrikePhase(Age-Dt):0.;
    const double After=Attacking?StrikePhase(Age):0.;
    const bool Active=After>=Start && Before<End;
    const double Span=FMath::Max(1.e-8,After-Before);
    const double Begin=FMath::Clamp((Start-Before)/Span,0.,1.);
    const double Finish=FMath::Clamp((End-Before)/Span,Begin,1.);
    // Trace the heel of the articulated right boot through the outward
    // drive only. The chamber and the returning shin are harmless.
    const FVector Heel=Kick?Armour->GetBoneTransform(Limb[0].Foot).TransformPosition(
        FVector(1.6,1.5,-16.2))/Survey::WorldScale:FVector::ZeroVector;
    FVector Fists[2]{};
    if(!Armed || Punch)
    {
        for(int I=0;I<2;++I)
            Fists[I]=Armour->GetBoneTransform(Limb[I].Hand).TransformPosition(
                FVector(1.2,I?-1.8:1.8,-17.))/Survey::WorldScale;
    }
    if(!Travelled && ((Thrown && !ThrowHit) || ((Kick || Punch) && Active)))
    {
        const int Index=Side>0.?0:1;
        const double RadiusM=Capsule->GetScaledCapsuleRadius()/Survey::WorldScale;
        const FVector Axis=FVector::UpVector*(Capsule->GetScaledCapsuleHalfHeight()/Survey::WorldScale-RadiusM);
        // Work relative to the moving player so that a fast tip cannot
        // skip a whole capsule on one frame. A gauntlet sweeps the same way.
        FVector From=(Thrown?PrevTip:Kick?PreviousHeel:PreviousFist[Index])-PrevTarget;
        FVector To=(Thrown?Tip:Kick?Heel:Fists[Index])-Target;
        double Open=0.,Close=1.;
        if(Kick || Punch)
        {
            Open=Begin;
            Close=Finish;
            const FVector StartPoint=From;
            From=FMath::Lerp(StartPoint,To,Open);
            To=FMath::Lerp(StartPoint,To,Close);
        }
        FVector StrikePoint,Body;
        FMath::SegmentDistToSegmentSafe(From,To,-Axis,Axis,StrikePoint,Body);
        if(FVector::DistSquared(StrikePoint,Body)<=FMath::Square(RadiusM+(Thrown?.058:Kick?.165:.13)))
        {
            FCollisionQueryParams Q(SCENE_QUERY_STAT(RegentStrike),false,Walker);
            Q.AddIgnoredComponent(Blocker.Get());
            const FVector Source=Thrown?PrevTip:Feet+FVector::UpVector*1.68;
            if(!GetWorld()->LineTraceTestByChannel(Source*Survey::WorldScale,(Target+Body)*Survey::WorldScale,ECC_Pawn,Q))
            {
                const double T=FMath::Clamp(((StrikePoint-From)|(To-From))/FMath::Max(1.e-8,(To-From).SizeSquared()),0.,1.);
                const FVector Direction=Thrown?(Tip-PrevTip).GetSafeNormal2D():Kick?FRotator(0.,Facing,0.).Vector():
                    ((Target-Feet).GetSafeNormal2D()+.38*(To-From).GetSafeNormal2D()).GetSafeNormal2D();
                const double Momentum=Kick?Survey::Fade(7.2,11.,KickSpeed):0.;
                const double Displacement=Thrown?3.8:Kick?4.6+2.0*Momentum:.85;
                RecoilVelocity=Direction*FMath::Sqrt(2.*Brake*Displacement);
                Remaining=Dt*(1.-FMath::Lerp(Open,Close,T));
                if(Thrown) ThrowHit=true;
                else
                {
                    Connected=true;
                    if(Kick) Walker->LaunchCharacter(FVector(0.,0.,434.+92.*Momentum),false,true);
                    else if(Uppercut) Walker->TakeUppercut();
                }
                ++Recoils;
                Play(Thrown?ECue::Steel:ECue::Step,Kick?1.38f:1.1f,Thrown?.8f:Kick?.51f:.68f);
                Play(ECue::Mail,.52f,.65f);
                if(Review) UE_LOG(LogTemp,Display,TEXT("REGENT_CONTACT %s hit=%d phase=%.3f impulse=%.2fm/s"),
                    Thrown?TEXT("throw"):Kick?TEXT("teep"):Uppercut?TEXT("uppercut"):TEXT("hook"),Recoils,Thrown?FlightAge:Age/CutTime,RecoilVelocity.Size());
            }
        }
    }
    else if(Armed && !Travelled && Active)
    {
        const double RadiusM=Capsule->GetScaledCapsuleRadius()/Survey::WorldScale;
        const FVector SpineAxis=FVector::UpVector*(Capsule->GetScaledCapsuleHalfHeight()/Survey::WorldScale-RadiusM);
        // Sweep both moving bodies, preserving the blade length around the
        // arc. Sample at most 10 cm apart so a fast hip cut cannot skip
        // across the capsule between low frame rate poses.
        const FVector BladeStart=PrevTip-PrevGrip;
        const FQuat Arc=FQuat::FindBetweenVectors(BladeStart,Tip-Grip);
        const double Travel=((Grip-PrevGrip)-(Target-PrevTarget)).Size()+Arc.GetAngle()*BladeStart.Size();
        const int Steps=FMath::Max(1,FMath::CeilToInt(Travel*(Finish-Begin)/.1));
        for(int I=0;I<=Steps;++I)
        {
            const double T=FMath::Lerp(Begin,Finish,double(I)/Steps);
            const FVector Centre=FMath::Lerp(PrevTarget,Target,T);
            const FVector HiltAt=FMath::Lerp(PrevGrip,Grip,T);
            const FVector Steel=FQuat::Slerp(FQuat::Identity,Arc,T).RotateVector(BladeStart);
            FVector Edge,Body;
            FMath::SegmentDistToSegmentSafe(HiltAt+Steel*(.13/1.65),HiltAt+Steel,
                Centre-SpineAxis,Centre+SpineAxis,Edge,Body);
            const double Depth=FVector::Distance(Edge,HiltAt)/Steel.Size();
            const double Width=Scale*(.075-.07*Depth*Depth);
            if(FVector::DistSquared(Body,Edge)>FMath::Square(RadiusM+Width)) continue;

            FCollisionQueryParams Q(SCENE_QUERY_STAT(RegentContact),false,Walker);
            Q.AddIgnoredComponent(Blocker.Get());
            // The hands can already be on the far side of a thin gate.
            // Check the reach to the hilt as well as the blade itself.
            const FVector ChestAt=Feet+FVector::UpVector*1.7;
            if(GetWorld()->LineTraceTestByChannel(ChestAt*Survey::WorldScale,HiltAt*Survey::WorldScale,ECC_Pawn,Q) ||
               GetWorld()->LineTraceTestByChannel(HiltAt*Survey::WorldScale,Body*Survey::WorldScale,ECC_Pawn,Q))
                continue;
            const FVector Out=(Centre-Feet).GetSafeNormal2D();
            const FVector Across=(Tip-PrevTip).GetSafeNormal2D();
            const FVector Direction=(Out+Across*(Hip?.32:Slam || Thrust?0.:.20)).GetSafeNormal2D();
            const double Distance=Hip?.55:Slam?.50:Thrust?.43:.33;
            RecoilVelocity=Direction*FMath::Sqrt(2.*Brake*Distance);
            Connected=true;
            ++Recoils;
            Remaining=Dt*(1.-T);
            if(Review)
                UE_LOG(LogTemp,Display,TEXT("REGENT_CONTACT %s hit=%d phase=%.3f impulse=%.2fm/s"),
                    Hip?TEXT("hip"):Slam?TEXT("slam"):Thrust?TEXT("thrust"):TEXT("sweep"),
                    Recoils,(Age-Remaining)/CutTime,RecoilVelocity.Size());
            break;
        }
    }
    ApplyRecoil(*Walker,RecoilVelocity,Remaining);
    if(Kick) PreviousHeel=Heel;
    if(!Armed || Punch) for(int I=0;I<2;++I) PreviousFist[I]=Fists[I];
    PrevTarget=Walker->GetActorLocation()/Survey::WorldScale;
    PrevGrip=Grip;
    PrevTip=Tip;
}
