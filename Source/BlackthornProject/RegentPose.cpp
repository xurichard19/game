#include "RegentVigil.h"
#include "Components/CapsuleComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Survey.h"

namespace
{
    using V=FVector;
    const V Right=V::RightVector, Up=V::UpVector;
    constexpr double Deg=UE_DOUBLE_PI/180.;
    constexpr double Cycle=UE_DOUBLE_TWO_PI;
    double Ease(double A,double B,double X) {return Survey::Fade(A,B,X);}
    FQuat Bow(double Angle) {return FQuat(Right,Angle*Deg);}
    FQuat Twist(double Angle) {return FQuat(Up,Angle*Deg);}
    FQuat Roll(double Angle) {return FQuat(V::ForwardVector,Angle*Deg);}

    // Fit the actual sabaton, including the turned-out toe of each shoe.
    // Measure only as a foot comes down. Once planted the entire sole frame
    // stays attached to the same ground, including on uneven stone.
    FQuat FitBoot(const FRegentPath& Route,UWorld* World,V& Contact,double Bearing,
                  double Scale,double Sign,double Weight)
    {
        const FQuat Heading=Twist(Bearing);
        auto Height=[&](double X,double Y){
            const V Test=Contact+Heading.RotateVector(V(X,Y,0.)*Scale);
            return FMath::Clamp((Route.Floor(World,Test)-Contact.Z)/Scale,-.42,.42);
        };
        const double Heel=Height(-.096,0.);
        const double Toe=Height(.341,.074*Sign);
        const double Outer=Height(.171,.137*Sign);
        const double Inner=Height(.171,-.034*Sign);
        const double RollSlope=FMath::Clamp((Outer-Inner)*Sign/.171,-.38,.38);
        const double Rise=FMath::Clamp((Toe-Heel-.074*Sign*RollSlope)/.437,-.57,.57);
        const V Plane(-Rise*Weight,-RollSlope*Weight,1.);
        const FQuat Tilt=FQuat::FindBetweenNormals(Up,Plane.GetSafeNormal());
        // Pitching a half-metre shoe changes the patch of ground under
        // its ends. Use the final rotated footprint at touchdown, including
        // the slight upturn of the toe. Keep swing samples inexpensive.
        auto Support=[&](V Offset,double Sample){
            const V Rim=Tilt.RotateVector(Offset);
            return (Weight>.999?Height(Rim.X,Rim.Y):Sample)-Rim.Z;
        };
        const double Floor=FMath::Max(
            FMath::Max(Support(V(-.096,0.,0.),Heel),Support(V(.341,.074*Sign,.007),Toe)),
            FMath::Max(Support(V(.171,.137*Sign,0.),Outer),Support(V(.171,-.034*Sign,0.),Inner)));
        Contact.Z+=Scale*(FMath::Max(Floor,Height(0.,0.))+.003);
        return Tilt;
    }

    // The reference axes coincide with the component axes. Solve in metres
    // in the moving frame of the feet, then write parent-local joint angles.
    struct FPlatePose
    {
        TArray<FTransform>& Pose;
        const FReferenceSkeleton& Ref;
        FTransform At(int Bone) const
        {
            FTransform T=Pose[Bone];
            while((Bone=Ref.GetParentIndex(Bone))!=INDEX_NONE) T*=Pose[Bone];
            return T;
        }
        V Point(int Bone) const {return At(Bone).GetTranslation()*.01;}
        void Rotate(int Bone,FQuat Q)
        {
            Pose[Bone].SetRotation((At(Ref.GetParentIndex(Bone)).GetRotation().Inverse()*Q).GetNormalized());
        }
        void Reach(int A,int B,int End,V Target,V Pole,FQuat Rotation,int Shell)
        {
            const V U=Pose[B].GetTranslation()*.01,W=Pose[End].GetTranslation()*.01;
            const V Start=Point(A), Axis=(Target-Start).GetSafeNormal();
            const double L=U.Length(),R=W.Length();
            const double D=FMath::Clamp(V::Distance(Start,Target),FMath::Abs(L-R)+.001,L+R-.0004);
            const double Along=(L*L+D*D-R*R)/(2.*D);
            const V Bend=V::VectorPlaneProject(Pole,Axis).GetSafeNormal();
            const V Joint=Along*Axis+Bend*FMath::Sqrt(FMath::Max(0.,L*L-Along*Along));
            Rotate(A,FQuat::FindBetweenNormals(U/L,Joint.GetSafeNormal()));
            Rotate(B,FQuat::FindBetweenNormals(W/R,(Axis*D-Joint).GetSafeNormal()));
            Rotate(End,Rotation);
            // The domed plate straddles the joint and bisects its hinge angle.
            Pose[Shell].SetRotation(FQuat::Slerp(FQuat::Identity,Pose[B].GetRotation(),.5));
        }
    };
}

void URegentVigil::Animate()
{
    const auto& Ref=Armour->GetSkinnedAsset()->GetRefSkeleton();
    auto& Bones=Armour->BoneSpaceTransforms;
    Bones=Ref.GetRefBonePose();
    FPlatePose P{Bones,Ref};
    const auto Frame=Twist(Facing);
    Armour->SetWorldLocationAndRotation(Feet*Survey::WorldScale,Frame);
    const double Breath=FMath::Sin(Clock*1.39)+.22*FMath::Sin(Clock*2.78-.7);
    const double Rise=Act==EAct::Weep?0.:Act==EAct::Rise?Age/RiseTime:Act==EAct::Sit?1.-Age/RiseTime:1.;
    const double Draw=Act==EAct::Weep || Act==EAct::Rise || Act==EAct::Sit ? 0. :
        Act==EAct::Draw?Age/DrawTime:Act==EAct::Plant?1.-Age/DrawTime:1.;
    // Signed seconds from the transition. The visor turns first and the
    // right arm is already reaching before the legs finish lifting him.
    // Plant and Sit run the same motion in reverse.
    const double DrawBeat=(Rise-1.)*RiseTime+Draw*DrawTime;
    const double Lift=.67*Ease(.435,.737,Rise)+.33*Ease(-.74,.074,DrawBeat), Seated=1.-Lift;
    const double Unfold=.77*Ease(.513,.828,Rise)+.23*Ease(-.613,.128,DrawBeat);
    const double Rock=Ease(.008,.264,Rise)-Ease(.264,.477,Rise);
    const double Brace=Ease(.316,.476,Rise)-Ease(.476,.695,Rise);
    const double Balance=Ease(.34,.575,Rise)-Ease(.575,.79,Rise);
    const double Catch=Ease(.613,.799,Rise)-Ease(-.362,.115,DrawBeat);
    const double Glance=Ease(-.667,.064,DrawBeat)-Ease(.202,.674,Draw);
    const double Grasp=Ease(-.493,.316*DrawTime,DrawBeat);
    const double ReachWeight=Ease(-.541,.349*DrawTime,DrawBeat)-Ease(.416,.88,Draw);
    const double BraceHilt=Ease(.117,.414,Draw)-Ease(.414,.622,Draw);
    const double Heave=Ease(.406,.623,Draw)-Ease(.623,.984,Draw);
    const double OffGuard=Ease(-.302,.51*DrawTime,DrawBeat)-Ease(.591,.92,Draw);
    const double Pull=Ease(.409,.602,Draw), Free=Ease(.58,.98,Draw);
    const double Low=Free*Route.Crouch(Feet);

    // A passing step precedes the blow. Load the rear leg, turn the hips
    // first, drive the shoulders through and let the tip overtake the hands.
    // Recover into the opposite guard, ready to cut from the other side.
    const double Cut=Act==EAct::Cut?StrikePhase(Age):0.;
    auto Phase=[&](double A,double B){return Ease(A,B,Cut);};
    // Measure the pass through guard in seconds, across the action boundary.
    // The hips change direction first. The gauntlets and the point are
    // still coming round when the next step or opposite cut begins.
    const bool Outgoing=Act==EAct::Cut && Age>.5*CutTime;
    const double PassTime=Outgoing?Age-CutTime:Clock-LastBlow;
    const double NextSide=Outgoing?-Side:Side;
    const double Transfer=Ease(-.177,-.045,PassTime)-Ease(-.045,.116,PassTime);
    const double Passing=Ease(-.157,.038,PassTime)-Ease(.038,.164,PassTime);
    const bool Slam=Act==EAct::Cut && AttackKind==EAttack::Slam;
    const bool Thrust=Act==EAct::Cut && AttackKind==EAttack::Thrust;
    const bool Reap=Act==EAct::Cut && AttackKind==EAttack::Hip;
    const bool Hook=Act==EAct::Cut && AttackKind==EAttack::Hook;
    const bool Teep=Act==EAct::Cut && AttackKind==EAttack::Teep;
    // Catch the run on the left leg. The hips start driving the heel
    // forward before the knee opens, and fall back over the planted leg
    // as the heel recoils. The right leg takes the following stride.
    const double BraceKick=Teep?Phase(.005,.222)-Phase(.229,.43):0.;
    const double OnLeft=Teep?Phase(.055,.32)-Phase(.665,.878):0.;
    const double PressKick=Teep?Phase(.29,.489)-Phase(.578,.757):0.;
    const double LandKick=Teep?Phase(.718,.852)-Phase(.86,.996):0.;
    const double KickLeg=Teep?Phase(.064,.273)-Phase(.705,.843):0.;
    const double CastTime=Act==EAct::Hurl?Age/HurlTime:0.;
    const double PickTime=Act==EAct::Recover?Age/RecoverTime:0.;
    const double WindArm=Ease(.0,.235,CastTime)-Ease(.248,.428,CastTime);
    const double CastArm=Ease(.247,.456,CastTime)-Ease(.587,.968,CastTime);
    const double CarryArm=Ease(.436,.586,CastTime)-Ease(.60,.87,CastTime);
    const double LiftArm=Ease(.0,.507,PickTime)-Ease(.507,.969,PickTime);
    // Load the striking side while advancing. Drive through the hips
    // first, then catch the turn over the opposite knee on contact.
    const double SetHook=Hook?Phase(.0,.123)-Phase(.132,.336):0.;
    const double SendHook=Hook?Phase(.131,.384)-Phase(.482,.926):0.;
    const double FollowHook=Hook?Phase(.342,.53)-Phase(.61,.975):0.;
    const bool Circle=Act==EAct::Circle;
    const double Orbit=Circle?FMath::Clamp(Age/CircleTime,0.,1.):0.;
    const double Sidestep=FMath::Square(FMath::Sin(Orbit*UE_DOUBLE_PI));
    const double CrossStep=CircleSide*(Ease(.01,.42,Orbit)-Ease(.42,.84,Orbit));
    const double Rush=Reap?1.-Phase(.0,.298):RushBlend;
    const double Gallop=Ease(6.3,11.,Speed);
    const double Watch=GuardBias*Free*(1.-Rush)*(1.-Phase(.0,.21));
    const double ChangeLine=Ease(.0,.99,FMath::Abs(Watch));
    const bool Linear=Slam || Thrust;
    const bool Jump=Linear && Leaping(), Flying=Jump && InAir();
    const double AirTime=Jump?FlightPhase():0.;
    const double Tuck=FMath::Sin(UE_DOUBLE_PI*AirTime);
    const double Land=Slam?.70:.685;
    const double Gather=Phase(0.,.164)-Phase(.167,.292);
    const double Stretch=Phase(.165,.314)-Phase(.458,.648);
    const double Stab=Phase(.382,.6)-Phase(.704,.987);
    const double Crush=Phase(.501,.708)-Phase(.78,.992);
    const double DriveIn=Slam?Crush:Stab;
    const double Hit=Phase(Land-.066,Land+.048)-Phase(Land+.048,.88);
    const double Forward=Linear?DriveIn:0.;
    const double Wind=Phase(.0,.266), Recover=Phase(.632,1.);
    const double Attack=Linear?0.:Wind-Recover;
    const double LoadBack=Teep?0.:Linear?Gather:Phase(0.,.19)-Phase(.19,.42);
    const double Drive=Linear || Teep?0.:Phase(.196,.482)-Phase(.545,.973);
    const double Pivot=Phase(.204,.506), Sweep=Phase(.247,.594);
    const double Strike=Phase(.319,.622), Settle=Phase(.594,1.);
    const double HighCut=Side>0.?1.:0.;
    // The back leg pushes through contact, then the lead knee yields
    // before the torso and the blade have finished travelling across.
    const bool Lateral=Act==EAct::Cut && (Reap || AttackKind==EAttack::Sweep);
    const double CatchWeight=Lateral?Phase(.437,.603)-Phase(.634,.88):0.;
    const double CarryEdge=Lateral?Phase(.536,.664)-Phase(.677,.872):0.;

    // A full cycle has two impacts. Compress on mid-stance in a charge
    // and instead rise over the supporting leg at walking speed.
    const double Step=Cycle*Stride;
    const double Support=Planted[0]==Planted[1]?0.:Planted[0]?1.:-1.;
    const double FrameTime=FMath::Clamp(Clock-FootClock,0.,.125);
    // Let him settle on one leg after he actually stops. Short pauses
    // during a chase must not lead to a full change of stance.
    const bool Wait=(Act==EAct::Guard || (Act==EAct::Run && Age>.52)) &&
        Speed<.28 && Pace<.09 && FMath::Abs(YawSpeed)<26.;
    IdleAmount=FMath::FInterpConstantTo(IdleAmount,Wait?1.:0.,FrameTime,Wait?1.62:5.4);
    const double Resting=Ease(0.,1.,IdleAmount);
    const double LeanSide=.89*FMath::Tanh(1.84*FMath::Cos(.416*Clock+.43)+.39)+.058*Breath;
    SupportLift=FMath::Lerp(SupportLift,Support,1.-FMath::Exp(-12.*FrameTime));
    const double Gait=Hook?1.-Phase(.13,.43)+Phase(.69,1.):1.-Phase(.0,.22)+Phase(.805,1.);
    const double Move=Circle?0.:Ease(.015,.322,Pace)*Gait*Free;
    const double Running=Ease(.38,.94,Pace);
    const double Shuffle=Free*(1.-Move)*Ease(.03,.52,FMath::Abs(Turn))*(1.-Wind);
    // A walking body crests over the straight support leg. In a run it
    // sinks after contact and crests in flight. Shorten ground contact
    // at full pace without speeding up the weight transfer a second time.
    const double Press=FMath::Cos(2.*Step-1.59+.32*Gallop);
    const double WalkDrop=.049+.047*FMath::Cos(2.*Step-.29)+.008*FMath::Cos(4.*Step-.7);
    const double RunDrop=.112+.067*Press+.012*FMath::Cos(4.*Step-2.48)+.024*Gallop;
    const double Compression=Move*FMath::Lerp(WalkDrop,RunDrop,Running);
    // Transfer weight over the loaded boot, with the breastplate
    // counterbalancing slightly behind the pelvis and the mantle trailing.
    const double Weight=Move*FMath::Sin(Step+.03+.594*Running);
    const double Sway=Weight*(.071-.033*Running)+.049*Shuffle*FMath::Sin(Step)
        +.078*CrossStep-.035*Watch+.077*Balance+.044*SupportLift*(1.-.48*Running)
        +.062*Turn*Move*(.32+.68*Running);
    const double Counter=FMath::Cos(Step-.15+.41*Running)*Move;
    const double ShoulderLag=FMath::Cos(Step-.76+.28*Running)*Move;
    const double Rest=Free*(1.-Phase(0.,.235)+Phase(.82,1.));
    const double Breathe=Breath*Rest;
    const double Trail=Move*FMath::Sin(Step-.51);
    const double Adjust=Rest*FMath::Sin(Clock*2.17+.61);
    const double Shift=Ease(.335,.64,Rise);
    // Share the duck between the hips and spine. Leave room above the
    // crown even at the highest part of a step under the timber beams.
    const double Bend=Free*(.07-.018*Move)+Compression+.253*Low+.076*Sidestep+.032*FMath::Abs(Watch);
    // Separate the drive off the ground from the compression as he hits
    // it again. In the thrust the lead knee takes the body considerably
    // farther forward, while the chop folds through the hips and spine.
    const double BackLoad=Linear?.145*Gather:0.;
    const double Squat=Linear?.137*Gather+(Slam?.225:.147)*Forward+.096*Hit-.027*Stretch:0.;
    const double Push=Forward*(Slam?.226:.343);
    V Hip(-.568*(1.-Shift)+.08*Brace+.047*ReachWeight+.275*Drive-.087*LoadBack-.048*Low
            +Push-.32*BackLoad-.021*Rest+.054*Balance-.033*Rock+.027*Move*FMath::Sin(2.*Step-.65),
        Sway+.095*ReachWeight+Side*(.112*Drive-.073*LoadBack+.081*Forward)-.021*Rest*NextSide,
        .846+.529*Lift-.062*ReachWeight-Bend-.082*LoadBack-.142*Drive-.016*Shuffle-Squat-.024*Rest
        -.031*Brace+.018*Catch);
    // Sink onto the sword-side leg before levering the blade clear. The
    // weight comes back over the lead boot as the off hand meets the grip.
    Hip+=V(.032*BraceHilt-.061*Heave,.042*BraceHilt-.061*Heave,-.052*BraceHilt+.021*Heave);
    Hip.X+=-.081*WindArm+.161*CastArm+.046*CarryArm+.14*LiftArm+.04*Catch;
    Hip.Y+=.068*WindArm-.082*CastArm-.026*CarryArm;
    Hip.Z-=.09*WindArm+.068*CastArm+.185*LiftArm+Boxing*(.04+.12*(Hook?Phase(.0,.27)-Phase(.55,.93):0.));
    Hip+=V(.043,-.041*Side,-.067)*CatchWeight;
    Hip+=V(.043+.027*Passing,.047*NextSide,-.053)*Transfer;
    if(Teep)
    {
        Hip+=V(-.064*BraceKick+.172*PressKick+.077*LandKick,
            -.122*OnLeft+.014*PressKick+.077*LandKick,
            -.102*BraceKick-.034*OnLeft+.091*PressKick-.109*LandKick);
    }
    if(Hook)
    {
        Hip.X+=.207*SendHook-.275*Drive+.087*LoadBack-.07*SetHook+.035*FollowHook;
        Hip.Y+=Side*(-.112*SendHook-.112*Drive+.073*LoadBack+.089*SetHook-.034*FollowHook);
        Hip.Z+=.142*Drive+.082*LoadBack-.095*SetHook+.046*SendHook-.026*FollowHook;
        if(Uppercut)
        {
            // Compress over the loaded leg, then drive the pelvis up
            // before the fist reaches the chin. Keep the heel involved.
            const double Dip=Phase(.035,.247)-Phase(.318,.497);
            const double LiftOff=Phase(.344,.55)-Phase(.63,.92);
            Hip+=V(-.044*Dip+.022*LiftOff,.039*Side*Dip,-.15*Dip+.065*LiftOff);
        }
    }
    Hip+=V(-.026,.111*LeanSide,.065+.008*Breath)*Resting;
    Bones[Pelvis].SetTranslation(Hip*Survey::WorldScale);
    const double HipTwist=Linear?6.+19.*Phase(.01,.203)-42.*Phase(.263,.601)+11.*Phase(.704,.996):
        6.*Free+19.*Wind-54.*Pivot+23.*Settle;
    const double HipYaw=Teep?6.-11.*Counter+9.*BraceKick-12.*OnLeft-17.*PressKick-12.*Phase(.66,.956):
        Hook?Side*(6.+16.*SetHook-39.*SendHook-4.*FollowHook-12.*Phase(.69,.991))-(9.+3.*Running)*Counter:
        -(9.+3.*Running)*Counter+Side*HipTwist-5.*Balance-7.*Side*ChangeLine+6.*Side*Rush+21.*WindArm-32.*CastArm-6.*CarryArm+Resting*6.*Side;
    const double HipRoll=4.3*Weight-1.9*Counter+2.*Side*Forward+3.*CrossStep+
        4.1*Resting*LeanSide+Side*(3.7*SetHook-5.1*SendHook)+6.8*OnLeft-3.1*LandKick;
    Bones[Pelvis].SetRotation(Twist(HipYaw-5.*ReachWeight+7.*Heave-4.5*Side*CatchWeight+
        4.*NextSide*Transfer)*Roll(HipRoll-2.*BraceHilt));
    const double Pitch=4.+48.6*(1.-Unfold)-14.*Rock+9.*Brace-2.*Catch+12.*ReachWeight+4.*BraceHilt-5.*Heave+
        6.*Free+10.*Move*Running+17.*Drive-5.*LoadBack+32.*Low+.53*Breath+
        5.*Sidestep+6.5*Rush+Move*(1.7*Press+.6*Counter)+2.3*FMath::Abs(Watch)+
        (Linear?(Slam?33.:21.)*Forward+(Slam?-17.:3.)*Stretch+9.*Gather+3.*Hit:0.);
    const double Coil=Linear?16.+(Slam?33.:21.)*Phase(.0,.243)
        -(Slam?59.:66.)*Phase(.229,.596)+(Slam?-6.:13.)*Phase(.725,1.):
        16.*Free+34.*Wind-111.*Sweep+45.*Recover;
    const double Yaw=(8.+6.*Running)*ShoulderLag-9.*ReachWeight+9.*Heave+Side*Coil+1.67*Adjust
        +6.*Balance-24.*Side*ChangeLine+15.*Side*Rush-6.*CrossStep+NextSide*(9.*Transfer+4.*Passing);
    const double Bank=-4.4*Weight+1.55*ShoulderLag-9.*ReachWeight+5.*Heave-8.*Turn*Move-4.*Balance-5.*CrossStep+
        Side*((3.+5.*HighCut)*Attack-13.*Drive-5.*Forward+2.*Stretch*(Linear?1.:0.));
    const auto Torso=Twist(Yaw-6.*Side*Resting-6.*Side*CarryEdge)*Roll(Bank-4.3*LeanSide*Resting)
        *Bow(Pitch-5.4*Resting+5.*CatchWeight+2.5*CarryEdge+4.*Transfer);
    P.Rotate(Spine,FQuat::Slerp(FQuat::Identity,Torso,.57+.09*(1.-Unfold)));
    P.Rotate(Chest,Torso);
    const double Attend=Ease(.133,.39,Rise)*(1.-.83*Glance);
    const double HelmYaw=FMath::Lerp(.117*Yaw+32.*Glance+7.*Rock,AimYaw+.042*Yaw,Attend);
    P.Rotate(Head,Twist(HelmYaw)*Bow(8.+48.8*(1.-Ease(.022,.654,Rise))+
        25.*Glance+AimPitch*Attend+4.*Drive+8.*Low+.44*Breath+2.2*Rest+(Slam?16.:3.)*Forward
        -11.*Rock+6.*Balance+1.8*Move*FMath::Sin(2.*Step-1.32)));
    const double Drag=Side*(Linear?13.-26.*Phase(.44,.863):
        13.*Free+19.*Phase(.165,.385)-77.*Phase(.36,.695)+32.*Phase(.73,1.));
    P.Rotate(Cape,Twist(.32*Drag)*Bow(10.+19.*Seated+24.*Move+12.*Drive+19.*Tuck+6.*Forward)*Roll(-4.*Counter));
    P.Rotate(Train,Twist(Drag-14.*Turn*Free-12.*CrossStep+6.*Trail)*Bow(5.+26.*Seated+Move*(13.+Running*(21.+7.*Press))
        +15.*Low+14.*Drive+34.*Tuck+17.*Forward+14.*Rush)*Roll(-5.*ShoulderLag));

    // A plant is the world-space sole and bearing at touchdown. The root
    // can advance and turn over a planted leg without rotating its boot.
    const double Dt=FrameTime;
    const bool First=FootClock==0.;
    FootClock=Clock;
    const bool Walking=!Circle && (Act!=EAct::Cut || Cut>.87 || (Hook && (Cut<.28 || Cut>.68))) &&
        Free>.99 && Pace>.12 && Speed>.68;
    const bool Still=!Walking && !Circle && Act!=EAct::Cut && Act!=EAct::Hurl;
    const double Duty=FMath::Lerp(.525,.274-.052*Gallop,Running);
    const double Period=StrideLength()/Scale;
    // At a threshold the last stride already has a known destination.
    // Put the boots there once, independently of the slower transition
    // from the fighting guard into relaxed upper body posture.
    const bool AtPost=Act==EAct::Guard;
    const double QuietFeet=AtPost?1.:Resting;
    const double StepTime=AtPost?.186:.224-.095*FMath::Abs(Turn);
    V RestSole[2];
    double RestYaw[2];
    for(int I=0;I<2;++I)
    {
        const double S=I?-1.:1.;
        RestSole[I]=V(.04*Seated-.197*S*Side*Free-.142*S*Side*(1.-Free)*Ease(.25,.435,Rise),
            S*(.272+.069*Seated+.002*Free),0.);
        RestSole[I].X-=.064*(1.+S)*Balance;
        RestSole[I].Y+=S*.028*Boxing;
        RestYaw[I]=S*(12.+5.*Seated+Free*(S==Side?14.:-7.));
        RestSole[I]=FMath::Lerp(RestSole[I],V(-.108*S*Side,S*(S==Side?.198:.223),0.),QuietFeet);
        RestYaw[I]=FMath::Lerp(RestYaw[I],S*(S==Side?17.:4.),QuietFeet);
    }
    if(!Still || First) Replant=-1;
    else if(Replant<0 && Planted[0] && Planted[1])
    {
        // Turn in place by lifting one boot, setting it down, then taking
        // weight off the other. This clock keeps running if the body stops
        // turning in the middle of a step.
        double Worst=1.;
        for(int I=0;I<2;++I)
        {
            const V Goal=Feet+Frame.RotateVector(RestSole[I]*Scale);
            const double Dist=V::Dist2D(Goal,PlantAt[I]);
            const double Angle=FMath::Abs(FMath::UnwindDegrees(Facing+RestYaw[I]-PlantYaw[I]));
            const double Error=FMath::Max(Dist/(Seated>.8?.025:QuietFeet>.92?.113:.154),Angle/16.);
            if(Error>Worst) { Worst=Error; Replant=I; }
        }
        if(Replant>=0) LiftTime[Replant]=0.;
    }

    V Ankles[2];
    FQuat Soles[2];
    double Sink=0.;
    for(int I=0;I<2;++I)
    {
        const auto& L=Limb[I];
        const double S=I?-1.:1.;
        V Sole=RestSole[I];
        double FootYaw=RestYaw[I], Tip=0., Clearance=0., Travel=1., YawTravel=1.;
        bool Air=false,ToeSupport=false;
        if(Walking)
        {
            const double T=FMath::Frac(Stride+.5*I);
            const double Flight=FMath::Clamp((T-Duty)/(1.-Duty),0.,1.);
            const double Fold=FMath::Square(FMath::Sin(UE_DOUBLE_PI*Flight));
            // Shorten the first support after a stop if the foot began
            // under the body rather than at full forward extension.
            const double BackX=Frame.UnrotateVector(PlantAt[I]-Feet).X/Scale;
            Air=T>Duty || (T>.56*Duty && BackX<-.64);
            const double SwingTime=LiftTime[I]+Dt;
            const double Unload=Ease(0.,.11-.055*Running,SwingTime);
            const double ReachX=(.453-.012*Running)*Period*Duty;
            // The heel folds up early. Drive the knee forward before
            // extending the shin, then sweep back under the moving hips.
            const double PickUp=Ease(.0,.38,Flight)-Ease(.38,.83,Flight);
            // At phase wrap a newly planted heel belongs at the front of
            // the stance. Flight is zero on the *entire* support interval,
            // so don't replay its first sample (rear extension and toe-off).
            const double SoleX=T<=Duty?ReachX-Period*T:
                ReachX-Period*(Duty*(1.-Ease(0.,1.,Flight))+
                (1.-Duty)*Flight*(1.-Flight)*(1.-2.*Flight))-(.026+.182*Running)*PickUp;
            Sole=V(SoleX,S*(.184-.048*Running+.041*PickUp),0.);
            FootYaw=S*(12.-9.*Move)+Turn*9.;
            Clearance=(Fold*.084+PickUp*(.024+.273*Running+.092*Gallop))*(1.-.49*Low);
            if(Air)
            {
                // If an interrupted stance releases early, the normal
                // swing curve is still at zero. Unweight that foot too.
                if(T<=Duty) Clearance=.056*Unload;
                Tip=(31.+34.*Running)*Ease(0.,.144-.05*Running,SwingTime)*(1.-Ease(.198,.705,Flight))
                    -(15.-10.*Running)*(Ease(.611,.86,Flight)-Ease(.86,1.,Flight));
            }
            Travel=Unload;
            YawTravel=Unload*Ease(.0,.67,Flight);
        }
        else if(Circle)
        {
            // Open the stance into the orbit and draw the rear foot up.
            // Place the first boot ahead of the moving body so it takes
            // the knight's weight without skating through the second step.
            const bool Lead=S==CircleSide;
            const double U=Lead?Ease(.0,.404,Orbit):Ease(.393,.944,Orbit);
            Air=U>0. && U<1.;
            Travel=U;
            YawTravel=Ease(.075,.97,U);
            Sole.Y+=CircleSide*(Lead?.273:.08);
            Sole.X+=Lead?.069:-.041;
            FootYaw+=CircleSide*(Lead?-8.:6.);
            Clearance=(Lead?.117:.094)*FMath::Sin(UE_DOUBLE_PI*U);
            Tip=12.*FMath::Sin(Cycle*U);
        }
        else if(Linear)
        {
            // The rear leg extends at takeoff. The opposite knee leads
            // through the air, with both feet following the airborne root.
            const bool Lead=S==Side;
            const double Pass=Lead?Phase(.32,.602):Phase(.015,.166);
            const double Recoil=Lead?Phase(.782,.989):Phase(.729,.887);
            const double LandingX=Lead?(Slam?.419:.585):(Slam?-.288:-.347);
            const double LandingYaw=S*(Lead?4.:29.);
            if(Flying)
            {
                const double StretchLeg=Ease(.03,.903,AirTime);
                Air=true;
                Sole.X=FMath::Lerp(Sole.X,LandingX,StretchLeg)+(Lead?.195:-.36)*Tuck;
                Sole.Y+=S*.054*Tuck;
                FootYaw=FMath::Lerp(FootYaw,LandingYaw,StretchLeg);
                Clearance=(Lead?.469:.274)*Tuck;
                Tip=(Lead?12.:52.)*Tuck;
            }
            else if((!Jump && Pass>0.) || (Jump && Cut>=Land))
            {
                const bool Recovering=Recoil>0.;
                const double Progress=Recovering?Recoil:Jump?1.:Pass;
                Air=Progress>0. && Progress<1.;
                Travel=Progress;
                YawTravel=Ease(.06,.93,Progress);
                Sole.X=Recovering?(Lead?.197:-.197):LandingX;
                FootYaw=Recovering?S*(Lead?5.:26.):LandingYaw;
                Clearance=.114*FMath::Sin(UE_DOUBLE_PI*Progress);
            }
        }
        else if(Teep)
        {
            // A last bounding step catches the advancing root. Once the
            // left sole bears weight, keep the entire frame on the rock
            // until the returning right heel can take the next step.
            if(I==1)
            {
                const bool ReturnStep=Cut>.862;
                Travel=YawTravel=ReturnStep?Phase(.862,.999):Phase(.0,.219);
                Air=Travel>0. && Travel<1.;
                Sole=ReturnStep?V(-.197,-.302,0.):V(.162,-.259,0.);
                FootYaw=ReturnStep?-26.:-17.;
                Clearance=(ReturnStep?.073:.119)*FMath::Sin(UE_DOUBLE_PI*Travel);
                Tip=(ReturnStep?14.:25.)*FMath::Sin(Cycle*Travel);
            }
            else
            {
                // Leave and regain the local floor with the regular sole
                // fit. The free portion is articulated below, once the
                // support knee has established the real hip height.
                Travel=YawTravel=Phase(.028,.236);
                Air=Travel>0. && Cut<.844;
                const double StepThrough=Phase(.352,.733);
                Sole=V(-.147+.362*StepThrough,.234+.048*StepThrough,0.);
                FootYaw=11.-7.*StepThrough;
                Clearance=.145*(Phase(.048,.192)-Phase(.718,.844));
                Tip=32.*(Phase(.029,.17)-Phase(.193,.366))-9.*(Phase(.644,.757)-Phase(.757,.844));
            }
        }
        else if(Hook || Act==EAct::Hurl)
        {
            // Set the lead shoe before the fist reaches its mark. Let the
            // rear heel follow the hip, keeping the toe on its original spot.
            const bool Lead=Hook?S==Side:S<0.;
            const double U=Hook?Cut:CastTime;
            const double Place=Lead?Ease(.115,Hook?.319:.379,U):Ease(.0,.13,U);
            const double ReturnFoot=Lead?Ease(.742,.982,U):Ease(.573,.731,U);
            const bool ReturnStep=ReturnFoot>0.;
            const double Offset=ReturnStep?ReturnFoot:Place;
            Air=Offset>0. && Offset<1.;
            Travel=YawTravel=Offset;
            if(Offset>0.)
            {
                Sole.X=ReturnStep?(Lead?.21:-.21):(Lead?(Hook?.358:.461):-.244);
                FootYaw=S*(Lead?4.:(ReturnStep?23.:13.));
            }
            Clearance=(Lead?.092:.043)*FMath::Sin(UE_DOUBLE_PI*Offset);
            Tip=(Lead?8.:17.)*FMath::Sin(UE_DOUBLE_PI*Offset);
            if(!Lead && Place>=1.)
            {
                const double RollHeel=Hook?26.*(Ease(.202,.397,U)-Ease(.496,.672,U)):
                    14.*(Ease(.312,.493,U)-Ease(.582,.717,U));
                Tip=FMath::Max(Tip,RollHeel);
                if(RollHeel>0. && !ReturnStep && PlantAt[I].Equals(SoleTrace[I],.001))
                {
                    ToeSupport=Air=true;
                    Travel=YawTravel=Clearance=0.;
                }
            }
        }
        else if(Act==EAct::Cut)
        {
            // Pass into the cut and withdraw. The trailing leg braces
            // through contact. Neither sole tracks the turning pelvis.
            const bool Lead=S==Side;
            const double Pass=Phase(.17,.428), BackStep=Phase(.714,.992);
            const double BraceStep=Phase(.0,.164);
            const double Progress=Lead?(Cut<.714?Pass:BackStep):BraceStep;
            Air=Progress>0. && Progress<1.;
            Travel=Progress;
            YawTravel=Ease(.035,.965,Progress);
            if(Lead && Cut>=.17 && Cut<.714)
            {
                Sole.X=.485;
                FootYaw=3.*S;
            }
            else
            {
                Sole.X=Lead && Cut>=.714?.197:-.197;
                FootYaw=S*(Lead?5.:26.);
            }
            Clearance=(Lead && Cut<.714?.145:.092)*FMath::Sin(UE_DOUBLE_PI*Progress);
        }
        else if(I==Replant)
        {
            const double U=FMath::Min(1.,(LiftTime[I]+Dt)/StepTime);
            Air=U<1.;
            Travel=Ease(.04,.97,U);
            YawTravel=Ease(.09,.94,U);
            // Small corrections pivot low over the rock. Only a real
            // passing step needs the clearance of a walking stride.
            const V Goal=Feet+Frame.RotateVector(Sole*Scale);
            const double Span=V::Dist2D(Goal,PlantAt[I])/Scale;
            const double Arc=.34*Deg*FMath::Abs(FMath::UnwindDegrees(Facing+FootYaw-PlantYaw[I]));
            Clearance=(.017+.077*Ease(.06,.61,FMath::Max(Arc,Span)))*
                FMath::Square(FMath::Sin(UE_DOUBLE_PI*U));
        }

        V Contact=Feet+Frame.RotateVector(Sole*Scale);
        double Bearing=Facing+FootYaw;
        if(Air)
        {
            Contact=FMath::Lerp(PlantAt[I],Contact,Travel);
            Bearing=PlantYaw[I]+FMath::UnwindDegrees(Bearing-PlantYaw[I])*YawTravel;
        }
        else if(!First && Planted[I])
        {
            Contact=PlantAt[I];
            Bearing=PlantYaw[I];
            Tip=Clearance=0.;
        }
        // A moving or turning root can overtake a support before the gait
        // changes phase. A knee cannot reach through its partner. Unweight
        // and recover that shoe instead of stretching the leg to its old
        // anchor or dragging a planted foot round with the body.
        if(!Flying && !First)
        {
            V Local=Frame.UnrotateVector(Contact-Feet)/Scale;
            const double TwistError=FMath::UnwindDegrees(Bearing-Facing);
            const double InsideToe=(Local.Y+.34*FMath::Sin(TwistError*Deg))*S;
            const bool Lost=Local.Y*S<.085 || Local.Y*S>.74 || (!Air && FMath::Abs(Local.X)>.875) ||
                (!Air && InsideToe<0.) || FMath::Abs(TwistError)>66.;
            if(Lost)
            {
                ToeSupport=false;
                Air=true;
                const V Goal=RestSole[I];
                Local+=(Goal-Local).GetClampedToMaxSize((3.8+.52*Speed)*Dt);
                Local.Y=S*FMath::Clamp(S*Local.Y,.105,.74);
                Local.X=FMath::Clamp(Local.X,-.875,.875);
                Clearance=FMath::Max(Clearance,.084);
                Contact=Feet+Frame.RotateVector(Local*Scale);
                Bearing=Facing+FMath::Clamp(TwistError,-59.,59.);
            }
        }
        // A gait change can catch either foot mid-swing. Limit the
        // remaining travel to a real step before declaring a new plant.
        // Airborne leaps already have their own ballistic trajectory.
        const bool Swinging=!First && !Planted[I] && !Jump;
        if(Swinging)
        {
            // The target still has the root's height here. Limit travel
            // along the floor, then resolve the descent against the actual
            // ground under the new position. A sudden stop or reversal
            // must not flatten a returning boot onto the rock mid-stride.
            const V TravelStep=Contact-SoleTrace[I];
            const double Limit=(8.4+1.47*Speed)*Dt;
            if(TravelStep.SizeSquared2D()>Limit*Limit)
            {
                Contact=SoleTrace[I]+TravelStep.GetClampedToMaxSize2D(Limit);
                Clearance=FMath::Max(Clearance,FMath::Min(.112,(TravelStep.Size2D()-Limit)*.37/Scale));
                Air=true;
            }
            Bearing=SoleHeading[I]+FMath::Clamp(FMath::UnwindDegrees(Bearing-SoleHeading[I]),-810.*Dt,810.*Dt);
            Tip=SolePitch[I]+FMath::Clamp(Tip-SolePitch[I],-810.*Dt,810.*Dt);
            if(FMath::Abs(Tip)>.01) Air=true;
        }
        // Sample the ground beneath the final footfall, *after* interpolating
        // the step. Preserve the old contact plane whenever it is still loaded.
        FQuat TiltBoot=PlantTilt[I];
        if(First || (!ToeSupport && (Air || !Planted[I])))
        {
            const double Learn=Flying?Ease(.795,1.,AirTime):1.;
            const double Set=Learn*Ease(.166,.01,Clearance);
            V Ground=Contact;
            Ground.Z=Feet.Z;
            TiltBoot=FQuat::Identity;
            if(Set>0.)
                TiltBoot=FitBoot(Route,GetWorld(),Ground,Bearing,Scale,S,Set);
            else if(Learn>0.) Ground.Z=Route.Floor(GetWorld(),Ground)+.004;
            Contact.Z=Feet.Z+FMath::Clamp(Ground.Z-Feet.Z,-.52,.59)*Learn;
            if(Swinging)
            {
                const double MinimumZ=SoleTrace[I].Z-(3.8+.58*Speed)*Dt;
                Clearance=FMath::Max(Clearance,(MinimumZ-Contact.Z)/Scale);
                if(Clearance>.001) Air=true;
                else if(!Air) Clearance=0.;
            }
        }
        if(!Air)
        {
            // The clock can end before the descent and travel limits
            // allow contact. Finish that step from the current shoe pose
            // instead of replaying its lift from the previous footprint.
            if(I==Replant) Replant=-1;
            PlantAt[I]=Contact;
            PlantYaw[I]=Bearing;
            PlantTilt[I]=TiltBoot;
        }
        SoleTrace[I]=Contact+Up*(Clearance*Scale);
        SoleHeading[I]=Bearing;
        SolePitch[I]=Tip;
        LiftTime[I]=Air?LiftTime[I]+Dt:0.;
        Planted[I]=!Air;
        const FQuat Heading=Twist(FMath::UnwindDegrees(Bearing-Facing))*TiltBoot;
        const V PivotPoint(Tip>0.?(I?.334:.364):-.122,0.,-.162);
        const V RollOver=Heading.RotateVector(PivotPoint-Bow(Tip).RotateVector(PivotPoint));
        Ankles[I]=Frame.UnrotateVector(Contact-Feet)/Scale+RollOver+Heading.RotateVector(Up*.162)+Up*Clearance;
        Soles[I]=Heading*Bow(Tip);

        // Lower the pelvis before solving either leg. Clamping an
        // overextended knee instead would pull the boot off its mark.
        if(!Air || ToeSupport || (Walking && Tip<=0. && Clearance<.11))
        {
            const double Leg=(Bones[L.Shin].GetTranslation().Size()+Bones[L.Foot].GetTranslation().Size())*.01-.015;
            const V Delta=P.Point(L.Thigh)-Ankles[I];
            const double Height=FMath::Sqrt(FMath::Max(0.,Leg*Leg-Delta.SizeSquared2D()));
            // Start absorbing the stride before heel strike so the knee
            // doesn't briefly snap straight as the shin swings through.
            Sink=FMath::Max(Sink,(Delta.Z-Height)*(Air && !ToeSupport?Ease(.11,0.,Clearance):1.));
        }
    }
    GroundDrop=FMath::Max(Sink,GroundDrop-1.6*Dt);
    Bones[Pelvis].SetTranslation((Hip-Up*GroundDrop)*Survey::WorldScale);
    for(int I=0;I<2;++I)
    {
        const auto& L=Limb[I];
        const double S=I?-1.:1.;
        // The knee follows the bearing of the boot, with a small outward
        // bias to keep the inner edges of the two poleyns clear of one another.
        const double FootTurn=FMath::UnwindDegrees(SoleHeading[I]-Facing);
        const double Inward=6.+20.*Ease(.095,.39,Ankles[I].Y*S);
        const double KneeTurn=S*FMath::Clamp(S*(.58*FootTurn+.12*HipYaw),-Inward,32.);
        V LeadKnee=Twist(KneeTurn).RotateVector({1.,S*(.105+.205*Seated),.04});
        if(I==0 && KickLeg>0.)
        {
            // Angles measured forward from vertical. Fold the heel under
            // the advancing thigh, then open the knee late and fast. Keep
            // a little flex even at full reach. The boot toes pull back
            // toward the greave to present the heel, not the pointed toe.
            const double LiftKnee=Phase(.099,.347)-Phase(.682,.822);
            const double OpenKnee=Phase(.357,.507)-Phase(.558,.713);
            const double ThighAngle=31.+71.*LiftKnee-16.3*OpenKnee;
            const double ShinAngle=-45.+29.*LiftKnee+88.*OpenKnee+30.*Phase(.713,.821);
            const double Upper=Bones[L.Shin].GetTranslation().Size()*.01;
            const double Lower=Bones[L.Foot].GetTranslation().Size()*.01;
            const FQuat Line=Twist(4.-5.*OnLeft);
            const V Leg=Line.RotateVector(Bow(-ThighAngle).RotateVector(-Upper*Up)
                +Bow(-ShinAngle).RotateVector(-Lower*Up));
            const V Joint=P.Point(L.Thigh);
            Ankles[I]=FMath::Lerp(Ankles[I],Joint+Leg,KickLeg);
            Soles[I]=FQuat::Slerp(Soles[I],Line*Bow(-ShinAngle-8.*OnLeft),KickLeg);
            // The toe sweeps beyond the fitted footprint as the knee
            // folds. Check the actual ends of the shoe on the way up and
            // down, without letting a rock redirect the airborne strike.
            if(Cut<.285 || Cut>.70)
            {
                for(const V& Sample:{V(-.096,0.,-.162),V(.341,.074,-.155),V(.171,.137,-.162)})
                {
                    const V Rim=Ankles[I]+Soles[I].RotateVector(Sample);
                    const V Test=Feet+Frame.RotateVector(V(Rim.X,Rim.Y,0.)*Scale);
                    const double Ground=(Route.Floor(GetWorld(),Test)-Feet.Z)/Scale;
                    Ankles[I].Z+=FMath::Max(0.,FMath::Min(Ground,.42)+.003-Rim.Z);
                }
            }
            // The usual forward pole is singular when the shin drives
            // straight out. Follow the sagittal plane up with the knee.
            const V KickPole=(Line.RotateVector(Right)^(Joint-Ankles[I])).GetSafeNormal();
            LeadKnee=FMath::Lerp(LeadKnee,KickPole,KickLeg);
        }
        P.Reach(L.Thigh,L.Shin,L.Foot,Ankles[I],LeadKnee,Soles[I],L.Poleyn);
        const double Flex=FMath::Clamp(-(P.Point(L.Shin)-P.Point(L.Thigh)).GetSafeNormal().X,-1.,1.);
        const FQuat Thigh=P.At(L.Thigh).GetRotation();
        P.Rotate(L.Tasset,FQuat::Slerp(FQuat::Identity,Thigh,.22+.64*Ease(.0,-.24,Flex)));
    }

    // Carry the sword upright beside the visor. The off hand steers the
    // pommel around the body as he tests the opposite line. In a low
    // tunnel lower the point before the knight passes under the beam.
    const double Back=Wind-Strike, Through=Strike-Settle;
    const double ArmSide=Side*(1.-2.*Sweep);
    const double Down=Phase(.243,.547);
    const double Send=Phase(.238,.46)-Phase(.477,.69);
    const double Upstroke=Wind-Phase(.25,.527);
    const double FollowThrough=Phase(.285,.604)-Phase(.662,.98);
    const double Shoulder=Phase(.003,.228)-Phase(.247,.438);
    const double Raise=Phase(.043,.404)-Phase(.501,.709);
    const double Point=Phase(.0,.201)-Phase(.336,.593);
    const double High=Slam?Raise:0.;
    const double ReachOut=Linear?Forward:Send;
    const double Carry=Linear?Side*(1.-2.*Phase(.242,.73)):ArmSide;
    const double LowGrip=.218*Low+GroundDrop;
    const double ReadyZ=1.636-LowGrip-.053*Move-.51*Compression+.022*Breathe+.021*Trail-.226*Resting;
    const double ReadyX=.537+.039*ShoulderLag-.032*Trail+.011*Adjust-.111*Resting;
    const double ReadyY=.087*Carry+.049*ShoulderLag+.71*Sway+.014*Adjust;
    const double GuardArc=-5.*Carry-3.65*Trail+.91*Adjust;
    const double GuardElevation=11.-10.*Move+4.*Counter+1.6*Breathe+.88*Adjust;
    V GuardGrip(ReadyX,ReadyY,ReadyZ);
    double Arc=GuardArc, Elevation=GuardElevation;
    if(Slam)
    {
        // Chamber over the shoulder, then lift the hands above the brow.
        // The edge turns into the vertical plane before the hands drop.
        const double Hammer=Phase(.518,.712)-Phase(.778,.983);
        const double Retract=Phase(.741,.811)-Phase(.811,.895);
        const double Over=Phase(.212,.481)-Phase(.481,.644);
        GuardGrip+=V(-.312*Shoulder-.132*Over+.476*Crush+.277*(Phase(.445,.599)-Phase(.599,.721)),
            Side*(.349*Shoulder-.07*Over)+.084*Side*Crush,
            .584*Shoulder+1.205*Over-.552*Crush+.04*Retract);
        // Continue rotating the edge over the crown as the elbows reverse.
        Arc-=Side*(6.*Shoulder+4.1*Crush+13.*(Phase(.318,.556)-Phase(.556,.705)));
        double Stone=0.;
        if(Hammer>0.)
        {
            const V Mark=Feet+Frame.RotateVector(V(2.26*Scale,0.,0.));
            Stone=FMath::Clamp((Route.Floor(GetWorld(),Mark)-Feet.Z)/Scale,-.32,.32);
        }
        const double End=FMath::Asin(FMath::Clamp((Stone+.012-GuardGrip.Z)/1.65,-.97,.12))/Deg;
        Elevation=FMath::Lerp(GuardElevation,144.-31.*Low,Phase(.01,.233)-Phase(.464,.708));
        Elevation+=-28.*Over+(End-GuardElevation)*Hammer+2.1*Retract;
    }
    else if(Thrust)
    {
        // Pull the pommel to the hip and sight the target over the guard.
        // Straighten the rear arm a beat after the leading one in posta longa.
        const double SightLine=Phase(.213,.397)-Phase(.397,.565);
        GuardGrip+=V(-.142*Point+.804*Stab,.207*Side*Point+.053*Side*Stab,-.291*Point-.181*Stab+.094*SightLine);
        Arc+=Side*(-5.*Point+1.2*Stab-8.5*SightLine);
        Elevation-=11.*Point+21.5*Stab;
    }
    else if(Reap)
    {
        // The edge describes one broad waist-high arc. Drive it around
        // the leading hip and brake on the far side before lifting it.
        const double Around=Phase(.205,.648);
        const double Across=1.-2.*Around;
        const double Extend=Phase(.157,.435)-Phase(.47,.716);
        GuardGrip=V(.365+.79*Extend,Side*(.475*Across+.056*Extend),1.336-LowGrip+.093*Extend);
        Arc=Side*(130.-249.*Around);
        Elevation=-10.+7.*Extend+17.*Around;
    }
    else
    {
        GuardGrip+=V(-.183*Attack+.706*Send+.112*Drive,
            ArmSide*(.155*Wind+.217*Attack-.155*Settle),
            (.371+.156*HighCut)*Upstroke-(.163+.19*HighCut)*FollowThrough);
        Arc+=Side*(107.*Back-92.*Through+10.*Move);
        Elevation+=(24.+14.*HighCut)*(Wind-Down)-(23.+19.*HighCut)*(Down-Phase(.624,.982));
    }
    Arc-=7.*Side*CarryEdge;
    GuardGrip+=V(-.038,-.045*Side,-.056)*CarryEdge;
    const double BackToGuard=Phase(Reap?.67:Slam?.776:Thrust?.67:.704,1.);
    const double Ready=(Reap?0.:1.-Phase(.0,Slam?.201:Thrust?.222:.242))+BackToGuard;
    const double Bias=Carry*(1.-1.87*ChangeLine);
    const double LiftThrough=Passing-Transfer;
    GuardGrip=FMath::Lerp(GuardGrip,V(ReadyX+.074+.078*ChangeLine-.078*Passing,
        ReadyY-.087*Carry+.249*Bias+.097*NextSide*Transfer,
        ReadyZ+.114*Watch*Side-.035*Move+.112*LiftThrough),Ready);
    Arc=FMath::Lerp(Arc,GuardArc+10.*Watch+NextSide*(23.*Transfer+17.*Passing),Ready);
    Elevation=FMath::Lerp(Elevation,FMath::Lerp(83.+1.8*Breathe-3.*Trail-7.*FMath::Abs(Watch)
        -22.*Transfer+4.*Passing,GuardElevation,Low),Ready);
    // The mesh is long along -Z with its two honed edges and quillons
    // on Y. Roll them into the vertical plane for guard and overhead,
    // turning the actual cutting edge into the line of a lateral blow.
    // Use the nearer of the two symmetrical edges on a reverse cut.
    // Both hands and the quillons settle into the same orientation at
    // either end of a combination, without a half-turn of the sword.
    const double CutSlope=Reap?4.:(12.+14.*HighCut)*Attack;
    const double CuttingEdge=Linear?90.:90.-Side*(90.-CutSlope);
    double Edge=FMath::Lerp(CuttingEdge,85.+4.*Bias,Ready)*Free;
    if(Rush>0.)
    {
        GuardGrip=FMath::Lerp(GuardGrip,V(.317+.033*ShoulderLag,.481*Side+.35*Sway,
            1.294-LowGrip-.35*Compression+.036*Trail),Rush);
        Arc=FMath::Lerp(Arc,Side*143.+4.*Trail,Rush);
        Elevation=FMath::Lerp(Elevation,-19.+3.4*ShoulderLag+2.*Trail,Rush);
        Edge=FMath::Lerp(Edge,90.-Side*78.,Rush);
    }
    const double Tilt=FMath::Lerp(-90.,Slam?Elevation:FMath::Lerp(Elevation,.44*Elevation-13.,Low),Free);
    const auto ArcFrame=Twist(Arc*Free)*Bow(-Tilt);
    const V Direction=ArcFrame.RotateVector(V::ForwardVector);
    const auto Steel=ArcFrame*Roll(Edge)*Bow(-90.);
    const V Socket=Hilt()+Up*(.586*Pull);
    V Grip=FMath::Lerp(Socket,GuardGrip,Free);
    const double Hold[]={Grasp,Ease(.618,.941,Draw)};
    const double Chamber=Phase(.03,.29)-Phase(.326,.549);
    const double Brake=Phase(.427,.624)-Phase(.677,.998);
    const double Chop=Phase(.225,.344)-Phase(.374,.508);
    FQuat Fist[2];
    V WristFromGrip[2];
    for(int I=0;I<2;++I)
    {
        const double S=I?-1.:1.;
        // Let each wrist roll about the hilt as the corresponding forearm
        // folds in. The two grip points remain fixed on the leather wrap.
        const bool Fore=S==Side;
        // The shoulder blades move on the ribcage, taking the pauldrons
        // with them. Let the rear hand follow the front through extension.
        const double Lag=I?.042:0.;
        const auto& L=Limb[I];
        const double StretchArm=ReachOut*(I?.75:1.);
        const double Shrug=High+(Linear?0.:.45*Upstroke);
        const double ArmSwing=Move*FMath::Sin(Step-.58+S*.48);
        const double ShiftArm=Free*(.047*StretchArm-.017*Carry*S+.024*ArmSwing);
        const V DrawShoulder=I?V(.034,.018,.028)*OffGuard:
            V(.037*ReachWeight,-.017*Heave,.047*Heave-.022*BraceHilt);
        const V Scapula=DrawShoulder+V(ShiftArm,.011*ArmSwing,.064*Shrug+.018*ArmSwing+.009*Breathe);
        Bones[L.Arm].AddToTranslation(Scapula*Survey::WorldScale);
        double Clocking=77.+6.*Trail+3.*Adjust+4.*S*Breathe;
        double Curl=-34.+5.*S*Counter-4.*ArmSwing+3.*Breathe;
        double Spin=0.;
        if(Slam)
        {
            // Carry both wrists beneath the raised hilt so that each
            // gauntlet follows the shaft of its own forearm above the helm.
            Clocking+=-62.*High-22.*Shoulder+31.*Crush;
            Curl+=-8.*High+31.*Shoulder-11.*Crush;
            Spin=Side*(13.*Shoulder-6.*High);
        }
        else if(Thrust)
        {
            Clocking+=19.*Point+6.*Stab;
            Curl+=17.*Point-(I?19.:22.)*(Phase(.313+Lag,.588+Lag)-Phase(.713+Lag,.94+Lag));
            Spin=Side*(6.*Point+10.*Stab);
        }
        else if(Reap)
        {
            const double Across=Phase(.264,.454);
            const double Check=Phase(.477,.649);
            Clocking=FMath::Lerp(Fore?58.:-83.,61.,Across);
            Clocking=FMath::Lerp(Clocking,Fore?-67.:69.,Check);
            Curl=FMath::Lerp(Fore?29.:-29.,-58.,Across);
            Curl=FMath::Lerp(Curl,Fore?-34.:31.,Check);
        }
        else
        {
            Clocking+=(Fore?63.:92.)*Chamber+(Fore?31.:-35.)*Brake;
            Curl+=(Fore?36.:-5.)*Chamber+(Fore?-10.:36.)*Brake+(Fore?8.:-7.)*Chop;
            Spin=Side*CutSlope;
        }
        const double Vertical=Ready*(1.-Low);
        Clocking=FMath::Lerp(Clocking,28.-20.*S*Bias+5.*Trail,Vertical);
        Curl=FMath::Lerp(Curl,(I?12.:-4.)+3.5*ShoulderLag+2.*Breathe+9.*LiftThrough,Vertical);
        Spin*=1.-Vertical;
        Clocking=FMath::Lerp(Clocking,Fore?23.:-76.,Rush);
        Curl=FMath::Lerp(Curl,Fore?(I?35.:25.):(I?-24.:-36.),Rush);
        Spin*=1.-Rush;
        Fist[I]=ArcFrame*Roll(Spin-S*FMath::Lerp(132.28,Clocking,Free))*Bow(Curl*Free);
        WristFromGrip[I]=-Direction*(I?.17:0.)-Fist[I].RotateVector({.012,-S*.060,-.145});
    }
    // Project the shared handle back into the reach of both articulated
    // arms during follow-through. Never pull the socket out of its stone.
    for(int Pass=0;Pass<6 && Pull>.99;++Pass)
    for(int I=0;I<2;++I)
    {
        if(Hold[I]<=0.) continue;
        const auto& L=Limb[I];
        const double Length=(Bones[L.Elbow].GetTranslation().Size()+Bones[L.Hand].GetTranslation().Size())*.01-.014+.008*ReachOut;
        const V Offset=Grip+WristFromGrip[I]-P.Point(L.Arm);
        Grip+=(Offset.GetClampedToMaxSize(Length)-Offset)*Hold[I];
    }
    if(Armed && Act!=EAct::Hurl && Act!=EAct::Recover)
        Blade->SetWorldLocationAndRotation((Feet+Frame.RotateVector(Grip*Scale))*Survey::WorldScale,Frame*Steel);

    const FTransform Helm=P.At(Head);
    for(int I=0;I<2;++I)
    {
        const auto& L=Limb[I];
        const double S=I?-1.:1.;
        const V SocketArm=P.Point(L.Arm);
        const V Palm=Helm.GetLocation()*.01+Helm.GetRotation().RotateVector({.307,S*.104,I?.138:.153});
        const FQuat Cover=Helm.GetRotation()*Roll(S*6.)*Twist(S*90.)*Roll(180.);
        const double Delay=I?.072:0.;
        const double Release=Ease(.061+Delay,.329+Delay,Rise);
        const double PressOff=Ease(.467+Delay,.813+Delay,Rise);
        const V Knee=P.Point(L.Shin)+V(-.026,-S*.017,.217);
        // Leave the left hand on the knee a beat longer, then carry it
        // up in front of the ribs to meet the pommel as the blade turns.
        const V CounterArm=I?V(.208,.071,.241)*OffGuard:V::ZeroVector;
        const V Loose=FMath::Lerp(Knee,SocketArm+CounterArm+V(.167-.195*Balance+.091*Catch,
            S*(.132+.073*Balance),-.792+.112*Balance),PressOff);
        V Wrist=FMath::Lerp(Palm,Loose,Release)+V(.093,S*.128,.038)*FMath::Sin(Release*UE_DOUBLE_PI);
        const auto PalmDown=Roll(S*68.*(1.-PressOff))*Bow(-22.-51.*(1.-PressOff)+5.*Balance);
        FQuat Hand=FQuat::Slerp(Cover,PalmDown,Release);
        // Keep the palm on the same side of the approaching pommel so the
        // wrist never flips to the opposite rotation during the catch.
        if(I) Hand=FQuat::Slerp(Hand,Roll(17.)*Bow(-55.),OffGuard);
        // Clear the quillon on approach. Both arcs vanish exactly at
        // contact, keeping the leather grip fixed in the gauntlet.
        Wrist=FMath::Lerp(Wrist,Grip+WristFromGrip[I],Hold[I])+
            (I?V(.143,-.038,.102):V(.07,-.022,.174))*FMath::Sin(Hold[I]*UE_DOUBLE_PI);
        Hand=FQuat::Slerp(Hand,Fist[I],Hold[I]);
        // Bring the inside of the couter onto the cop of the poleyn.
        // Solve back from the visor so the gauntlets follow each breath.
        const V BracePole=P.Point(L.Shin)+V(-.035,0.,.211)-SocketArm;
        // Keep the elbows below the wrists during the overhead lift.
        // A backward pole here would cross the line of the rising arm.
        const double Open=.335+.41*Attack+.19*High+.122*ReachOut+.08*S*Trail+.034*Adjust+.22*Rush;
        const V Guide(-.62+.17*Attack+.68*High+.163*ReachOut,
            S*Open,-.89+.38*Attack+.15*High+.15*ReachOut+.074*S*Counter);
        const V Pole=FMath::Lerp(BracePole,Guide,Release);
        P.Reach(L.Arm,L.Elbow,L.Hand,Wrist,Pole,Hand,L.Couter);
        const double CloseHand=I?Hold[I]+.31*OffGuard*(1.-Hold[I]):Ease(.49,1.,Grasp);
        Bones[L.Fingers].SetRotation(Roll(-S*(53.+3.5*ReachOut+1.56*S*Breathe)*CloseHand));
    }
    if(Boxing>0. || Act==EAct::Hurl || Act==EAct::Recover || !Armed)
        BoxingPose(Grip,Steel,Resting,LeanSide,PassTime,NextSide);
    Armour->MarkRefreshTransformDirty();
    Armour->RefreshBoneTransforms();
    const double Height=(.825+.488*Lift-.212*Low)*Scale;
    Blocker->SetCapsuleHalfHeight(float(Height*Survey::WorldScale),false);
    Blocker->SetWorldLocation((Feet+Frame.RotateVector(V(-.174*(1.-Shift)*Scale,0.,Height+.032)))*Survey::WorldScale);
}

#include "RegentBoxing.inl"
