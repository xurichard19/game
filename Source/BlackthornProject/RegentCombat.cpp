#include "RegentVigil.h"
#include "Explorer.h"
#include "Hollows.h"
#include "WyndHorse.h"
#include "Engine/World.h"

namespace
{
    // Fractions of each animation, measured from the start of the windup.
    struct FBlow
    {
        double Lift, Land, Swish, Contact;
    };
    constexpr FBlow Overhand{.24, .70, .554, .715};
    constexpr FBlow ThrustBeat{.25, .685, .432, .66};
    constexpr double PlantTime=.14;
    // Grow the distance his boots cover, keeping the original sword reach.
    constexpr double SlamReach=2.32,ThrustReach=2.76;
    constexpr double SlamLimit=SlamReach+1.30*5.53,ThrustLimit=ThrustReach+1.30*7.34;

    // Time and authored pose are fractions of a blow. Match velocity at
    // each knot so the change of direction never freezes the whole rig.
    struct FStrikeKey { double Time, Pose, Rate; };
    double SampleStrike(double Time,TConstArrayView<FStrikeKey> Keys)
    {
        if(Time<=0.) return 0.;
        for(int I=1;I<Keys.Num();++I)
        {
            const auto& A=Keys[I-1];
            const auto& B=Keys[I];
            if(Time>B.Time) continue;
            const double Span=B.Time-A.Time;
            return FMath::CubicInterp(A.Pose,A.Rate*Span,B.Pose,B.Rate*Span,(Time-A.Time)/Span);
        }
        return 1.;
    }
}

double URegentVigil::StrikePhase(double Elapsed) const
{
    // Load through the rear hip, slow into the chamber, accelerate through
    // contact, then spend the remaining time catching the weight. The
    // clock for an airborne root stays ballistic, even during a fast cut.
    static constexpr FStrikeKey Cut[]={
        {0,0,.96},{.207,.196,.83},{.301,.260,.36},{.483,.461,1.23},
        {.625,.627,.62},{.727,.719,.94},{.86,.842,.94},{1,1,.71}};
    static constexpr FStrikeKey Hip[]={
        {0,0,.9},{.205,.167,.63},{.292,.203,.22},{.456,.418,1.49},
        {.64,.642,.65},{.76,.745,.84},{.874,.839,.84},{1,1,.66}};
    static constexpr FStrikeKey Slam[]={
        {0,0,1},{.24,.24,1},{.394,.392,.78},{.512,.455,.24},
        {.61,.578,1.53},{.7,.7,.83},{.804,.816,.85},{.918,.907,.96},{1,1,.74}};
    static constexpr FStrikeKey Thrust[]={
        {0,0,.96},{.243,.211,.95},{.385,.302,.28},{.535,.485,1.61},
        {.685,.685,.72},{.781,.796,1.02},{.91,.913,.93},{1,1,.66}};
    static constexpr FStrikeKey Hook[]={
        {0,0,.93},{.167,.152,.72},{.26,.216,.34},{.426,.407,1.36},
        {.565,.583,.61},{.682,.689,.80},{.792,.776,.82},{1,1,.76}};
    static constexpr FStrikeKey Upper[]={
        {0,0,1},{.19,.184,.82},{.295,.243,.26},{.436,.425,1.59},
        {.562,.58,.66},{.698,.693,.8},{.806,.784,.91},{1,1,.73}};
    const double Time=Elapsed/CutTime;
    switch(AttackKind)
    {
    case EAttack::Sweep: return SampleStrike(Time,Cut);
    case EAttack::Hip: return SampleStrike(Time,Hip);
    case EAttack::Slam: return SampleStrike(Time,Slam);
    case EAttack::Thrust: return SampleStrike(Time,Thrust);
    case EAttack::Hook: return Uppercut?SampleStrike(Time,Upper):SampleStrike(Time,Hook);
    default: return FMath::Clamp(Time,0.,1.);
    }
}

double URegentVigil::FlightPhase() const
{
    const auto& Beat=AttackKind==EAttack::Slam?Overhand:ThrustBeat;
    return FMath::Clamp((Age/CutTime-Beat.Lift)/(Beat.Land-Beat.Lift),0.,1.);
}

void URegentVigil::BeginAttack(EAttack Kind,double Height)
{
    AttackKind=Kind;
    Uppercut=Kind==EAttack::Hook && Hooks%3==2;
    Connected=false;
    ++Chain;
    Approach=Launch=Feet;
    ArcHeight=Height;
    if(!Height && Kind!=EAttack::Teep) Landing=Feet;
    if(Armed && Act!=EAct::Run) Speed=0.;
    const bool Chop=Kind==EAttack::Slam;
    CutTime=Chop?1.34:Kind==EAttack::Thrust?.98:Kind==EAttack::Hip?.85:Side>0.?.76:.66;
    if(Kind==EAttack::Teep) CutTime=.755;
    if(Kind==EAttack::Hook)
    {
        // A quick lead, a heavier return and a short reset. Let the hook
        // follow the shoulder already moving forward from the last blow.
        CutTime=Uppercut?.588:Side>0.?.502:.465;
        ++Hooks;
    }
    if(Height>0.)
    {
        const double Extra=FMath::Max(0.,FVector::Dist2D(Feet,Landing)-(Chop?5.53:7.34));
        CutTime+=.047*Extra;
    }
    if(Kind==EAttack::Sweep) ++Sweeps;
    else
    {
        Sweeps=0;
        PointNext=Chop;
    }
    // Do not leap repeatedly when a player backpedals out of reach.
    if(Height>0. || Kind==EAttack::Hip) NextGap=Clock+CutTime+1.05;
    Change(EAct::Cut);
    Play(ECue::Mail,Chop?.46f:.32f,Chop?.64f:Side>0.?.78f:.91f);
    if(Review)
        UE_LOG(LogTemp,Display,TEXT("REGENT_ATTACK %s range=%.2f lift=%.2f duration=%.2f"),
            Chop?TEXT("slam"):Kind==EAttack::Thrust?TEXT("thrust"):Kind==EAttack::Hip?TEXT("hip"):
            Kind==EAttack::Teep?TEXT("teep"):Uppercut?TEXT("uppercut"):Kind==EAttack::Hook?TEXT("hook"):TEXT("sweep"),
            FVector::Dist2D(Launch,Landing),Height,CutTime);
}

void URegentVigil::CloseAttack(FVector Target)
{
    if(!Armed) return BeginAttack(EAttack::Hook);
    // A pair of quick cuts sets up a change of line. At sword length
    // favour the point. A low roof rules out the raised blade entirely.
    if(Sweeps>=2)
    {
        const bool RoomForPoint=FVector::DistSquared2D(Feet,Target)>1.75*1.75;
        FVector Ground;
        if((!PointNext || !RoomForPoint) && !Outside && Route.Crouch(Feet)<.1 &&
            Route.Leap(GetWorld(),Feet,Feet,0.,true,Ground))
            return BeginAttack(EAttack::Slam);
        if(RoomForPoint) return BeginAttack(EAttack::Thrust);
    }
    BeginAttack(EAttack::Sweep);
}

bool URegentVigil::TryGap(FVector Target)
{
    if(!Armed || Clock<NextGap || Age<.16 || Route.Crouch(Feet)>.1) return false;
    const FVector To=Target-Feet;
    const double Span=To.Size2D();
    if(Span<4.3 || Span>18.5 || FMath::Abs(To.Z)>3. ||
        FMath::Abs(FMath::UnwindDegrees(To.Rotation().Yaw-Facing))>11.) return false;

    NextGap=Clock+.145;
    if(!Route.Clear(GetWorld(),Feet,Target)) return false;
    // Roll once among the attacks in range. Keep the throw in the
    // chamber so he cannot immediately chase his own sword down a tunnel.
    const bool Far=RunningIn || Span>ThrustLimit || FMath::Abs(To.Z)>1.65;
    const int SlamWeight=Span<=SlamLimit?26:0;
    const int ThrustEnd=SlamWeight+26, RushEndWeight=ThrustEnd+26;
    const int ThrowWeight=!Far && Span>=6. && Hollows::InBlackMere(Target)?22:0;
    const double Roll=Far?ThrustEnd:Tactics.FRand()*(RushEndWeight+ThrowWeight);
    const FVector Line=To.GetSafeNormal2D();
    Tracked=TrackAt=0.;
    Chain=0;
    if(ThrowWeight && Roll>=RushEndWeight)
    {
        // Carry the approach into the planting step. Cap the last stride
        // at half a metre so the blade still has room to clear the player.
        Speed=FMath::Min(Speed,5.);
        Launch=Feet;
        ThrowHit=false;
        FetchOnExit=true;
        FirstAim=Target;
        Hooks=0;
        Change(EAct::Hurl);
        Play(ECue::Mail,.65f,.67f);
        return true;
    }
    if(Roll<ThrustEnd)
    {
        const bool Chop=Roll<SlamWeight;
        const double Rise=Chop?1.1:.45;
        const FVector End=Target-Line*(Chop?SlamReach:ThrustReach);
        if(Route.Leap(GetWorld(),Feet,End,Rise,Chop,Landing) && Route.Clear(GetWorld(),Landing,Target))
        {
            FirstAim=Landing;
            BeginAttack(Chop?EAttack::Slam:EAttack::Thrust,Rise);
            return true;
        }
    }
    if(!Route.Lane(GetWorld(),Feet,Target-Line*2.18,RushEnd) ||
        !Route.Clear(GetWorld(),RushEnd,Target)) return false;
    Launch=Feet;
    FirstAim=RushEnd;
    Change(EAct::Rush);
    Play(ECue::Mail,.69f,.65f);
    return true;
}

void URegentVigil::TrackGap(FVector Target,double Dt)
{
    // Compensate for part of the player's movement while the rear foot
    // still has purchase. Never move the destination of an airborne jump.
    const bool Dash=Act==EAct::Rush;
    const bool Chop=AttackKind==EAttack::Slam;
    const double Windup=(Chop?Overhand:ThrustBeat).Lift*CutTime;
    const double Room=FVector::Dist2D(Feet,RushEnd);
    if((Dash?Room<2.15:Age>=Windup) || Clock<TrackAt) return;
    const double Tick=TrackAt>0.?FMath::Clamp(Clock-TrackAt+.05,0.,.12):Dt;
    TrackAt=Clock+.05;
    const FVector Start=Dash?Feet:Launch;
    const FVector Aim=(Target-Start).GetSafeNormal2D();
    const FVector Goal=Target-Aim*(Dash?2.18:Chop?SlamReach:ThrustReach);
    const FVector ChangeTo=Goal-FirstAim;
    const FVector Wanted=FirstAim+ChangeTo.GetClampedToMaxSize2D(Dash?1.86:1.24)*.80;
    const FVector Current=Dash?RushEnd:Landing;
    if(FVector::DistSquared2D(Current,Wanted)<.025*.025) return;
    const FVector Correction=(Wanted-Current).GetClampedToMaxSize2D(Tick*(Dash?3.1:4.1));
    FVector End=Current+Correction;
    const FVector Along=(End-Start).GetSafeNormal2D();
    if((Along|(Current-Start).GetSafeNormal2D())<.97 || !Route.Clear(GetWorld(),Feet,Target)) return;
    FVector Ground;
    if(Dash)
    {
        if(!Route.Lane(GetWorld(),Feet,End,Ground)) return;
        RushEnd=Ground;
    }
    else
    {
        End=Launch+(End-Launch).GetClampedToMaxSize2D(Chop?SlamLimit-SlamReach:ThrustLimit-ThrustReach);
        if(!Route.Leap(GetWorld(),Launch,End,ArcHeight,Chop,Ground)) return;
        Landing=Ground;
    }
    Tracked=FMath::Max(Tracked,FVector::Dist2D(Ground,FirstAim));
}

void URegentVigil::Charge(FVector Target,double Dt)
{
    TrackGap(Target,Dt);
    const FVector Axis=(RushEnd-Feet).GetSafeNormal2D();
    Face(Axis.Rotation().Yaw,205.,Dt);
    RushBlend=Survey::Fade(0.,.32,Age);
    const double Left=FVector::Dist2D(Feet,RushEnd);
    const FVector To=Target-Feet;
    // Dig in with the lead boot before the swing. Someone running into his
    // lane can force an early strike. A sidestep leaves him cutting empty air.
    const double Along=To|Axis;
    const bool Closing=Along>0. && FMath::Abs((To^Axis).Z)<1.35 && Route.Clear(GetWorld(),Feet,Target);
    const double Stop=Closing?FMath::Min(Left,FMath::Max(0.,Along-2.18)):Left;
    const double Want=FMath::Min(AWyndHorse::SprintSpeed,FMath::Sqrt(2.*34.*Stop));
    Speed=FMath::FInterpConstantTo(Speed,Want,Dt,Speed>Want?34.:23.);
    const double Step=FMath::Min(Speed*Dt,Stop);
    const FVector Start=Feet;
    FVector ToFoot=Feet;
    if(Step>0. && !Route.Lane(GetWorld(),Feet,Feet+Axis*Step,ToFoot))
    {
        // A last-second correction can put a short steep triangle under
        // the lead boot between two samples of the long lane. Stay on
        // the last safe footing and finish the committed cut from there.
        if(Review) UE_LOG(LogTemp,Display,TEXT("REGENT_BRAKE lane=%.3f correction=%.3f"),Left,Tracked);
        if(Left<3.25 && RushBlend>.95 && Route.Clear(GetWorld(),Feet,Feet+Axis*2.))
        {
            Play(ECue::Step,1.f,.49f);
            BeginAttack(EAttack::Hip);
            return;
        }
        Speed=0.;
        NextGap=Clock+.75;
        Change(EAct::Run);
        return;
    }
    if(Step>0.) Feet=ToFoot;
    Footfalls(Start,Dt);
    if(Stop-Step<.045)
    {
        RushBlend=1.;
        Play(ECue::Step,1.f,.49f);
        BeginAttack(EAttack::Hip);
    }
}

bool URegentVigil::TryCircle(FVector Target)
{
    const FVector To=Target-Feet;
    if(!Armed || Outside || Chain<(Openings%3==1?3:2) || To.SizeSquared2D()>3.72*3.72 ||
        To.SizeSquared2D()<1.12*1.12 || FMath::Abs(To.Z)>1.1 ||
        FMath::Abs(FMath::UnwindDegrees(To.Rotation().Yaw-Facing))>35. ||
        !Route.Clear(GetWorld(),Feet,Target)) return false;
    // Look for room on the other flank first, then try the same one if
    // an outcrop or the edge of the shelf would block the step.
    const FVector Across=FVector::UpVector^To.GetSafeNormal2D();
    for(double Sign:{-CircleSide,CircleSide})
    {
        FVector End;
        if(!Route.Lane(GetWorld(),Feet,Feet+Across*(Sign*1.16),End) ||
            !Route.Clear(GetWorld(),End,Target)) continue;
        CircleTime=.58+.055*(Openings%3);
        CircleSide=Sign;
        ++Openings;
        Chain=0;
        Change(EAct::Circle);
        return true;
    }
    return false;
}

void URegentVigil::Orbit(FVector Target,double Dt)
{
    const FVector To=Target-Feet;
    const double Dist=To.Size2D();
    if(Outside || Dist>3.96 || Dist<1.08 || !Route.Clear(GetWorld(),Feet,Target) ||
        FMath::Abs(FMath::UnwindDegrees(To.Rotation().Yaw-Facing))>50.)
    {
        Speed=0.;
        Change(EAct::Run);
        return;
    }
    // Move round the player, keeping the point between the two bodies.
    // Integrate the easing curve over the tick, including the final step.
    const double U=Survey::Fade(0.,CircleTime,Age)-Survey::Fade(0.,CircleTime,Age-Dt);
    const FVector In=To.GetSafeNormal2D();
    const FVector Move=(FVector::UpVector^In)*(1.16*CircleSide*U)
        +In*FMath::Clamp((Dist-2.24)*(1.-FMath::Exp(-3.4*U)),-1.02*U,1.02*U);
    FVector Next;
    if(!Route.Lane(GetWorld(),Feet,Feet+Move,Next))
    {
        Speed=0.;
        Change(EAct::Run);
        return;
    }
    Feet=Next;
    Speed=Move.Size2D()/Dt;
    Pace=Speed/Sprint;
    Face((Target-Feet).Rotation().Yaw,265.,Dt);
    if(Age>=.43*CircleTime && Age-Dt<.43*CircleTime)
    {
        Play(ECue::Step,.52f,.74f);
        if(auto* Walker=Cast<AWalker>(GetWorld()->GetFirstPlayerController()->GetPawn()))
            Walker->StirPool(Feet,Move/Dt);
    }
    if(Age>=CircleTime)
    {
        Speed=0.;
        if(CanReach(Target) && FMath::Abs(FMath::UnwindDegrees(To.Rotation().Yaw-Facing))<19.)
            CloseAttack(Target);
        else Change(EAct::Run);
    }
}

// Once the weapon is clear, turn the planted stance into the first
// pursuit step. Only take the short step on a clear, walkable line.
// Longer routes, decisions to attack and door limits stay in Follow.
void URegentVigil::ResumePursuit(FVector Target,double Dt)
{
    if(Outside || FetchDue || Dt<1.e-5) return;
    const FVector To=Target-Feet;
    const double Angle=To.Rotation().Yaw;
    Face(Angle,146.,Dt);
    const double Left=To.Size2D()-(Armed?Reach:HookReach);
    if(Left<=0. || FMath::Abs(FMath::UnwindDegrees(Angle-Facing))>32. ||
        !Route.Clear(GetWorld(),Feet,Target)) return;
    const double Rate=Armed?15.:24.;
    const double NextSpeed=FMath::Min(4.,Speed+Rate*Dt);
    const double Distance=FMath::Min(Left,.5*(Speed+NextSpeed)*Dt);
    const FVector Start=Feet;
    FVector End;
    if(!Route.Lane(GetWorld(),Feet,Feet+To.GetSafeNormal2D()*Distance,End)) return;
    Feet=End;
    Speed=Distance<Left?NextSpeed:0.;
    Footfalls(Start,Dt);
}

void URegentVigil::Strike(FVector Target,double Dt)
{
    const bool Chop=AttackKind==EAttack::Slam;
    const bool Sweeping=AttackKind==EAttack::Sweep;
    const bool Hip=AttackKind==EAttack::Hip;
    const bool Hook=AttackKind==EAttack::Hook;
    const bool Teep=AttackKind==EAttack::Teep;
    const auto& Beat=Chop?Overhand:ThrustBeat;
    const double BeatNow=StrikePhase(Age),BeatBefore=StrikePhase(Age-Dt);
    auto Cross=[&](double Fraction){return BeatNow>=Fraction && BeatBefore<Fraction;};
    // Brake over the last part of the running stride. Validate the
    // actual takeoff spot before committing to a shorter airborne arc.
    if(Armed && !Hip && Age-Dt<PlantTime)
    {
        if(Age<=Dt && !Outside && Speed>0.)
        {
            const FVector To=(Leaping()?Landing:Target)-Feet;
            const double Room=Leaping()?.21*To.Size2D():To.Size2D()-2.28;
            const double Distance=FMath::Min(Room,.5*PlantTime*FMath::Min(6.,Speed));
            FVector End,Ground;
            if(Distance>.001 && Route.Lane(GetWorld(),Feet,Feet+To.GetSafeNormal2D()*Distance,End)
                && (!Leaping() || Route.Leap(GetWorld(),End,Landing,ArcHeight,Chop,Ground))
                && (Leaping() || !Chop || Route.Leap(GetWorld(),End,End,0.,true,Ground)))
            {
                Launch=End;
                if(!Leaping()) Landing=End;
            }
        }
        const double Remaining=FMath::Max(0.,1.-Age/PlantTime);
        const FVector Start=Feet;
        Feet=FMath::Lerp(Approach,Launch,1.-Remaining*Remaining);
        Speed=2.*FVector::Dist2D(Approach,Launch)*Remaining/PlantTime;
        if(!Launch.Equals(Approach,.001)) Footfalls(Start,Dt);
    }
    if(Leaping())
    {
        TrackGap(Target,Dt);
        const double T=FlightPhase();
        if(Age<Beat.Lift*CutTime) Face((Landing-Launch).Rotation().Yaw,142.,Dt);
        else if(T<.58)
        {
            const double Line=(Landing-Launch).Rotation().Yaw;
            const double TurnIn=FMath::UnwindDegrees((Target-Landing).Rotation().Yaw-Line);
            Face(Line+FMath::Clamp(TurnIn*.53,-14.,14.),75.,Dt);
        }
        if(Age>=Beat.Lift*CutTime && Age-Dt<Beat.Land*CutTime)
            Feet=FMath::Lerp(Launch,Landing,T)+FVector::UpVector*(4.*ArcHeight*T*(1.-T));
        if(Cross(Beat.Lift)) Play(ECue::Step,.66f,.78f);
        if(Cross(Beat.Land))
        {
            Play(ECue::Step,.94f,.48f);
            Play(ECue::Mail,.43f,.63f);
            if(auto* Walker=Cast<AWalker>(GetWorld()->GetFirstPlayerController()->GetPawn()))
                Walker->StirPool(Landing,(Landing-Launch)/((Beat.Land-Beat.Lift)*CutTime));
        }
    }
    else if(Teep)
    {
        // Brake into the left foot, hold through extension, then come
        // forward a final short step as the right foot takes his weight.
        const double U=Age/CutTime;
        const double Span=FVector::Dist2D(Launch,Landing);
        const double Drive=FMath::Max(.01,Span-.18);
        const double Time=FMath::Min(Age,2.*Drive/KickSpeed);
        const double Distance=KickSpeed*Time*(1.-.25*KickSpeed*Time/Drive)+.18*Survey::Fade(.53,.82,U);
        const FVector Start=Feet;
        const FVector Desired=Launch+(Landing-Launch).GetSafeNormal2D()*Distance;
        FVector End;
        if(Route.Lane(GetWorld(),Feet,Desired,End)) Feet=End;
        Speed=FVector::Dist2D(Feet,Start)/Dt;
        Footfalls(Start,Dt);
        if(Cross(.37)) Play(ECue::Right,.89f,.88f);
        if(Cross(.835)) Play(ECue::Step,.81f,.58f);
    }
    else if(BeatNow<(Hip?.19:Hook?.33:Sweeping?.27:.21))
        Face((Target-Feet).Rotation().Yaw,Hip?58.:Hook?185.:142.,Dt);

    if(Hook)
    {
        // Carry the last stride into contact. Plant through impact, then
        // step after the recoiling player while the arm is still clearing.
        const FVector Start=Feet,Line=FRotator(0.,Facing,0.).Vector();
        const FVector To=Target-Feet;
        const double Room=(To|Line)-1.29;
        const bool Drive=Age<=.36*CutTime || (Connected && Age>.64*CutTime);
        if(Drive && !Outside && Room>0. && FMath::Abs((Line^To).Z)<.97)
        {
            const double Want=FMath::Sqrt(54.*Room);
            Speed=FMath::FInterpConstantTo(Speed,Want,Dt,Speed<Want?24.:35.);
            FVector End;
            if(Route.Lane(GetWorld(),Feet,Feet+Line*FMath::Min(Room,Speed*Dt),End)) Feet=End;
            else Speed=0.;
        }
        else Speed=0.;
        Footfalls(Start,Dt);
        if(Cross(Uppercut?.35:.32)) Play(Side>0.?ECue::Left:ECue::Right,.58f,1.38f);
    }
    if(!Hook && !Teep && Cross(Hip?.327:Sweeping?.37:Beat.Swish))
        Play(Side>0.?ECue::Right:ECue::Left,Chop || Hip?1.22f:1.f,Chop?.56f:Hip?.72f:Sweeping?(Side>0.?.82f:.93f):1.08f);
    if(Chop && Cross(Beat.Contact))
    {
        Play(ECue::Stone,.94f,.57f);
        Play(ECue::Steel,.46f,.76f);
        const FVector Axis=FRotator(0.,Facing,0.).Vector();
        FVector Mark=Feet+Axis*(2.26*Scale);
        Mark.Z=Route.Floor(GetWorld(),Mark);
        if(auto* Walker=Cast<AWalker>(GetWorld()->GetFirstPlayerController()->GetPawn()))
            Walker->StirPool(Mark,Axis*7.);
    }
    // Steer only once the entire swept contact interval is over. Leave
    // both feet on the landing through the compression of the knees.
    if(!Hook && Age-Dt>=(Teep?.84:Leaping()?.82:.78)*CutTime)
        ResumePursuit(Target,Dt);
    if(Age<CutTime) return;
    const double Carry=Age-CutTime;
    LastBlow=Clock-Carry;
    if(Hip) RushBlend=0.;
    Side=-Side;
    if((Hook || Teep) && FetchDue)
    {
        Change(EAct::Run);
        return;
    }
    if(TryCircle(Target)) return;
    if(FMath::Abs(FMath::UnwindDegrees((Target-Feet).Rotation().Yaw-Facing))<19. && CanReach(Target))
    {
        CloseAttack(Target);
        Age=Carry;
    }
    else Change(EAct::Run);
}
