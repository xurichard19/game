#include "WyndSidearm.h"
#include "Explorer.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Math/RotationMatrix.h"
#include "Survey.h"

// Author the two wrists independently in camera space, in metres. The
// static figure's local +Y points along the hand and +X to the player's left.
namespace Wynd::Motion
{
    struct FMotionKeyframe
    {
        double Time;
        FVector Position;
        FRotator Angles;
    };

    // Concentrate motion around the middle of a gesture. Value, speed and
    // acceleration match the unmodified clock at both ends. The midpoint
    // stays on its original frame, even when the movement there is faster.
    double Accelerate(double T,double Start,double End,double Gain)
    {
        if(T<=Start || T>=End) return T;
        const double U=(T-Start)/(End-Start);
        const double Bell=4.*U*(1.-U);
        return T+Gain*(T-.5*(Start+End))*Bell*Bell*Bell;
    }

    double ReloadTime(double T)
    {
        T=Accelerate(T,.034,.265,.64);
        T=Accelerate(T,.265,.51,.49);
        T=Accelerate(T,.548,.839,.72);
        T=Accelerate(T,.938,1.128,.52);
        return Accelerate(T,1.128,1.37,.69);
    }

    // Continuous velocity on both sides of a compression or a rebound.
    double FlexPulse(double Time,double Start,double Crest,double End)
    {
        return FMath::SmoothStep(Start,Crest,Time)-FMath::SmoothStep(Crest,End,Time);
    }

    // Spend more of the return slowing down into contact. The extra term
    // vanishes with zero slope at both ends.
    double SetDown(double Time,double Start,double End)
    {
        const double T=FMath::Clamp((Time-Start)/(End-Start),0.,1.);
        return T*T*(3.-2.*T)+1.25*FMath::Square(T*(1.-T));
    }

    // Non-uniform cubic Hermite tangents keep velocity continuous through a
    // change of direction. Limit each axis to the neighbouring secants to
    // avoid overshooting a contact pose on either side of a short interval.
    double Tangent(double A,double B,double C,double T0,double T1,double T2)
    {
        if(T0==T1 || T1==T2) return 0.;
        const double P=(B-A)/(T1-T0),Q=(C-B)/(T2-T1);
        return P*Q>0.?2.*P*Q/(P+Q):0.;
    }

    template<int N> FMotionKeyframe Sample(const FMotionKeyframe (&Keys)[N],double Time)
    {
        if(Time<=Keys[0].Time) return Keys[0];
        if(Time>=Keys[N-1].Time) return Keys[N-1];
        int I=0;
        while(Time>Keys[I+1].Time) ++I;
        const auto& A=Keys[FMath::Max(0,I-1)];
        const auto& B=Keys[I];
        const auto& C=Keys[I+1];
        const auto& D=Keys[FMath::Min(I+2,N-1)];
        const double Span=C.Time-B.Time,T=(Time-B.Time)/Span;
        auto Blend=[&](double a,double b,double c,double d)
        {
            const double U=Tangent(a,b,c,A.Time,B.Time,C.Time)*Span;
            const double V=Tangent(b,c,d,B.Time,C.Time,D.Time)*Span;
            return FMath::CubicInterp(b,U,c,V,T);
        };
        FVector P;
        for(int J=0;J<3;++J) P[J]=Blend(A.Position[J],B.Position[J],C.Position[J],D.Position[J]);
        return {Time,P,{Blend(A.Angles.Pitch,B.Angles.Pitch,C.Angles.Pitch,D.Angles.Pitch),
                        Blend(A.Angles.Yaw,B.Angles.Yaw,C.Angles.Yaw,D.Angles.Yaw),
                        Blend(A.Angles.Roll,B.Angles.Roll,C.Angles.Roll,D.Angles.Roll)}};
    }

    // Centres of the wrist bands in ValeHands.py. The support glove
    // carries the heel farther back than the free and pistol poses.
    const FVector RightJoint(-.032,-.239,-.053);
    const FVector LeftJoint(.083,-.221,-.078);
    const FVector SupportJoint(.090,-.195,-.107);
    const FVector SupportAxis=FVector(.50,-.61,-.62).GetSafeNormal();

    // Preserve the length of the lower arm. Solve the elbow on the circle
    // shared by the shoulder and wrist spheres, with an outward bend.
    void Forearm(UStaticMeshComponent* Part,FVector Wrist,FQuat Hand,double Side,double Lift,double Gait,
                 double Reaching=0.,double Sweep=0.,double FollowCuff=0.,FVector ShoulderShift=FVector::ZeroVector,
                 double Brace=0.,double CuffWidth=1.,double Swivel=0.)
    {
        constexpr double Upper=.325,Lower=.285;
        const FVector Shoulder=FVector(-.068+.04*Lift,Side*.194,-.213+.035*Lift)+ShoulderShift;
        const FVector Axis=(Wrist-Shoulder).GetSafeNormal();
        const double Reach=FMath::Clamp(FVector::Distance(Wrist,Shoulder),.075,Upper+Lower-.001);
        const double Along=(Reach*Reach+Upper*Upper-Lower*Lower)/(2.*Reach);
        // Follow the wrist across the screen with the elbow. A fixed
        // downward bend would force the gauntlet back through its cuff.
        FVector Pole=FMath::Lerp(FVector(-.08,Side*(.59+.23*Lift+.055*Gait),-1.),
                                 FVector(-.14,Side*(1.65+.6*Lift+.055*Gait),-.62+.19*Lift),Sweep);
        // The padded wrist in ValeHands.py runs obliquely through the
        // sleeve. As the hands meet, steer the elbow along this axis on
        // its existing solve circle, keeping the wrist anchored.
        if(FollowCuff>0.)
        {
            const FVector IntoSleeve=Hand.RotateVector(FMath::Lerp(FVector(-Side*.46,-.71,-.53),SupportAxis,Brace));
            Pole=FMath::Lerp(Pole,IntoSleeve+FVector(0.,Side*.10,-.60),FollowCuff);
        }
        // Keep the supporting elbow outside the palm. At full extension
        // the sleeve otherwise points straight through the base of the thumb.
        Pole+=FVector(0.,Side*.28,.07)*Brace;
        // Swivel on the shoulder-to-wrist circle. This moves the elbow
        // independently of the glove without stretching either arm segment.
        FVector Bend=FVector::VectorPlaneProject(Pole,Axis).GetSafeNormal();
        if(Swivel!=0.)
            Bend=FQuat(Axis,FMath::DegreesToRadians(Swivel)).RotateVector(Bend);
        const FVector Solved=Shoulder+Along*Axis+Bend*FMath::Sqrt(FMath::Max(0.,Upper*Upper-Along*Along));
        const FVector Elbow=FMath::Lerp(Solved,FVector(.13,.239,-.253),Reaching);
        // Share the turn of the palm with the forearm, leaving the remaining
        // rotation at the joint beneath the cuff.
        // Transport the neutral sleeve frame with the elbow. Blending the
        // hand axis directly with camera left can flip a cuff on a cross-body
        // swing. A bounded twist leaves the palm free to turn at the wrist.
        const FVector AlongArm=(Wrist-Elbow).GetSafeNormal();
        const FVector Across=FQuat::FindBetweenNormals(FVector::ForwardVector,AlongArm).RotateVector(-FVector::RightVector);
        const FVector HandAxis=Hand.GetAxisX();
        const double Twist=FMath::Atan2(HandAxis|(AlongArm^Across),1.18+(HandAxis|Across));
        // The upturned palm is already rolled in the support sculpt.
        // Keep the forearm plate closer to its neutral elbow frame.
        const FQuat Rotation=FQuat(AlongArm,Twist*(1.-.52*Brace))*FRotationMatrix::MakeFromYX(AlongArm,Across).ToQuat();
        // The sleeve runs along local Y. Fit its cross section to the
        // padding once per glove, keeping the length and pivots unchanged.
        Part->SetRelativeTransform(FTransform(Rotation,Wrist*Survey::WorldScale,FVector(CuffWidth,1.,CuffWidth)));
    }

    struct FKnifePose
    {
        FMotionKeyframe Right;
        FMotionKeyframe Left;
        double Accent;
        double Twist;
        double Tension;
    };

    FKnifePose KnifePose(double T,bool Reverse,bool Linked,double Raised,double Contact)
    {
        using namespace Wynd::Swipe;
        static const FMotionKeyframe Rest{0.,{.315,.259,-.142},{-29.,-23.,-38.}};
        static const FMotionKeyframe Free{0.,{.318,-.234,-.171},{31.,6.,81.}};
        if(T<0.) return {Rest,Free,0.,0.,0.};

        // Lead with a short move outside the frame, cross in a shallow
        // arc, then let the forearm hang across the view before reversing.
        // Overlapping the end keys preserves velocity at the loop seam.
        constexpr double Period=double(Outward)+Return;
        static const FMotionKeyframe Arc[]={
            {-.062,{.334,.339,-.057},{-34.,0.,18.}},
            {0.,{.285,.345,-.111},{-21.,-7.,9.}},
            {.043,{.303,.333,-.105},{-14.,-9.,-13.}},
            {.069,{.387,.318,-.062},{-22.,-12.,-13.}},
            {.095,{.476,.174,-.044},{-32.,-22.,-25.}},
            {.122,{.431,-.062,-.043},{-24.,-27.,-66.}},
            {.154,{.345,-.179,-.054},{-9.,-39.,-79.}},
            {.198,{.305,-.198,-.077},{-3.,-46.,-83.}},
            {Outward+.021,{.292,-.191,-.094},{-8.,-43.,-72.}},
            {Outward+.054,{.333,-.155,-.105},{-19.,-37.,-59.}},
            {Outward+.079,{.424,-.052,-.084},{-29.,-29.,-47.}},
            {Outward+.106,{.478,.153,-.040},{-36.,-16.,-26.}},
            {Outward+.139,{.409,.309,-.016},{-40.,-2.,-2.}},
            {Period-.062,{.334,.339,-.057},{-34.,0.,18.}},
            {Period,{.285,.345,-.111},{-21.,-7.,9.}},
            {Period+.043,{.303,.333,-.105},{-14.,-9.,-13.}}
        };
        // Roll the left glove so the overlapping plates stay uppermost.
        // The free hand withdraws before the crossing and opens on return.
        static const FMotionKeyframe Balance[]={
            {-.060,{.310,-.227,-.158},{27.,5.,82.}},
            {0.,{.331,-.212,-.144},{31.,9.,77.}},
            {.039,{.305,-.225,-.153},{29.,7.,82.}},
            {.101,{.244,-.277,-.219},{8.,2.,97.}},
            {.175,{.202,-.303,-.250},{-4.,-5.,107.}},
            {Outward+.054,{.232,-.282,-.239},{4.,1.,99.}},
            {Outward+.145,{.281,-.251,-.185},{20.,4.,90.}},
            {Period-.060,{.310,-.227,-.158},{27.,5.,82.}},
            {Period,{.331,-.212,-.144},{31.,9.,77.}},
            {Period+.039,{.305,-.225,-.153},{29.,7.,82.}}
        };
        // With no next beat, peel off the moving curve. Ease back in a
        // shallow loop below rest and let the fingers relax a little later.
        const double End=Reverse?Return:Outward;
        const double Recovery=FMath::Max(0.,T-End);
        const double Pass=Reverse?Accelerate(T,.039,.171,.30):Accelerate(T,.030,.160,.29);
        const double Clock=(Reverse?Outward:0.)+FMath::Min(Pass,End)+Recovery*.032/(Recovery+.032);
        auto Right=Sample(Arc,Clock);
        // The elbow leads a change in direction. Keep the hand and blade
        // together as the wrist catches up, including across the loop seam.
        const double Drag=.012*(FMath::SmoothStep(.027,.084,Clock)-FMath::SmoothStep(.17,.245,Clock))
                         +.010*(FMath::SmoothStep(.267,.33,Clock)-FMath::SmoothStep(.40,.49,Clock));
        Right.Angles=Sample(Arc,Clock-Drag).Angles;
        // The free wrist follows the shoulder. Its rotation trails its path
        // through the reversal instead of snapping back with the other arm.
        auto Left=Sample(Balance,Clock-.012);
        Left.Angles=Sample(Balance,Clock-.029).Angles;
        constexpr double Rise=.057;
        const double Enter=Linked?1.:FMath::SmoothStep(0.,Rise,T);
        const double RecoverTime=Accelerate(Recovery,0.,Settle,.36);
        const double Exit=FMath::SmoothStep(0.,double(Settle),RecoverTime);
        const double Weight=Raised*Enter*(1.-Exit);
        const double Takeup=Linked?0.:FMath::Square(FMath::Sin(UE_PI*FMath::Min(1.,T/Rise)));
        const double Release=Raised*4.*Exit*(1.-Exit);
        const double Setback=Raised*FMath::Square(FMath::Sin(UE_PI*FMath::SmoothStep(.083,double(Settle),Recovery)));
        Right.Position=FMath::Lerp(Rest.Position,Right.Position,Weight)
            +FVector(-.024,.035,-.013)*(Takeup*Raised)
            +(Reverse?FVector(-.028,.014,-.031):FVector(.057,-.010,.039))*Release
            +FVector(.003,Reverse?-.006:.008,-.006)*Setback;
        Right.Angles=Rest.Angles+(Right.Angles-Rest.Angles)*Weight
            +FRotator(6.,9.,10.)*(Takeup*Raised)+FRotator(8.,5.,Reverse?-6.:11.)*Release
            +FRotator(-1.8,-1.,Reverse?2.4:-3.1)*Setback;
        const double Relax=FMath::SmoothStep(.019,double(Settle),Recovery);
        const double BalanceWeight=Raised*Enter*(1.-Relax);
        Left.Position=FMath::Lerp(Free.Position,Left.Position,BalanceWeight)+FVector(.009,.008,.007)*(Takeup*Raised);
        Left.Angles=Free.Angles+(Left.Angles-Free.Angles)*BalanceWeight;

        // Brief elastic check on contact. Envelope and its derivative are
        // zero at both boundaries, so a miss and a hit share the next pose.
        if(Contact>=0. && Contact<.094)
        {
            const double U=Contact/.094;
            const double Check=Raised*FMath::Square(6.75*U*(1.-U)*(1.-U));
            const double Side=Reverse?-1.:1.;
            Right.Position+=FVector(-.036,.015*Side,.010*Side)*Check;
            Right.Angles+=FRotator(5.,4.*Side,8.*Side)*Check;
        }
        // Turn through the long axis of the leather cuff while the wrist
        // is on the left. A single click also shows the back on recovery.
        const double Turn=FMath::SmoothStep(.133,.251,Clock)-FMath::SmoothStep(.389,.510,Clock);
        const double Unwind=FMath::SmoothStep(.052,double(Settle),RecoverTime);
        const double Load=FMath::SmoothStep(.010,.095,T)-FMath::SmoothStep(.123,End,T);
        const double Closing=FMath::SmoothStep(.035,.158,Clock)-FMath::SmoothStep(.183,.293,Clock);
        const double Follow=FMath::SmoothStep(.305,.402,Clock)-FMath::SmoothStep(.415,.514,Clock);
        return {Right,Left,Load*Raised,Turn*(1.-Unwind)*Raised,(Closing+.74*Follow)*BalanceWeight};
    }
}

void UWyndSidearm::PoseHands(float Gait,float Phase,float Dip)
{
    using namespace Wynd::Motion;
    const double Step=Gait*FMath::Sin(Phase);
    const double Sway=Gait*FMath::Sin(Phase+.69);
    const double Weight=Gait*FMath::Cos(2.*Phase-.47);
    const double Breath=FMath::Sin(2.12*Age+.27*FMath::Sin(.88*Age))+.22*FMath::Sin(4.24*Age+.2);
    const double Drift=FMath::Sin(1.49*Age-.39)+.3*FMath::Sin(3.71*Age);
    const double Raised=FMath::SmoothStep(.12,.80,double(Raise));
    const FQuat Axis=FRotator(0,-90,0).Quaternion();
    const double Reaching=1.-FMath::SmoothStep(.188,.535,double(Age));
    const bool bKnife=IsKnife();
    // Weight shifts to the outside arm while strafing. The wrists continue
    // forward on braking and sink briefly at landing, independent of aim.
    const FVector Coast=(Shoulders-Stride)*Raised;
    const FVector FloatOffset(.042*Coast.X,.036*Coast.Y-.011*Shoulders.Y,
                              .039*Coast.Z+.008*Coast.X);
    const FRotator FloatAngles(3.4*Coast.Z+1.6*Coast.X,2.2*Coast.Y,
                               3.3*Shoulders.Y-3.8*Coast.Y);

    // Translate first, then turn the wrist and let the shoulder catch up.
    // Each stroke finishes independently so a new click never snaps the pose
    // back to neutral. All dimensions here are metres, seconds and degrees.
    const bool bCompact=Current==Wynd::EItem::Compact;
    const bool bRifle=Current==Wynd::EItem::Rifle;
    const double Peak=bCompact?.038:bRifle?.048:.047;
    const double End=bCompact?.119:bRifle?.158:.156;
    const double Settle=bCompact?.19:bRifle?.235:.21;
    double Retreat=0.,Pressure=0.,WristFlex=0.,ArmLoad=0.;
    FRotator Kick=FRotator::ZeroRotator;
    for(const auto& Stroke:Strokes)
    {
        const double T=Stroke.Time;
        if(T>=Settle) continue;
        const auto PulseAt=[T](double Start,double Crest,double Finish)
        {
            const double Travel=FMath::Clamp((T-Start)/(Crest-Start),0.,1.);
            // Start on contact and reach the crest with zero velocity.
            const double Rise=Travel*(1.65-Travel*(.30+.35*Travel));
            return Rise*(1.-FMath::SmoothStep(Crest,Finish,T));
        };
        const double Fast=Stroke.Strength*PulseAt(0.,Peak,End);
        const double Turn=Stroke.Strength*PulseAt(.006,Peak+.011,End+.018);
        const double Follow=Stroke.Strength*PulseAt(.016,Peak+(bRifle?.046:.040),Settle);
        Retreat+=(bCompact?.024:bRifle?.036:.032)*Fast+(bCompact?.007:bRifle?.012:.010)*Follow;
        Pressure+=Follow;
        if(bCompact || bRifle)
        {
            // Let each shot finish its own small rebound, including when
            // the next one arrives before the sleeve has unloaded.
            const double Flex=FlexPulse(T,.005,Peak+.009,End);
            const double Recover=FlexPulse(T,Peak+.035,End,Settle);
            WristFlex+=Stroke.Strength*(Flex-.23*Recover);
            ArmLoad+=Stroke.Strength*FlexPulse(T,.019,Peak+.041,Settle);
        }
        Kick.Pitch+=(bCompact?1.35:bRifle?1.86:2.70)*Turn-(bCompact?.46:.58)*Follow;
        Kick.Yaw+=(.20+1.12*Stroke.Side)*Turn+(.52*Stroke.Side-.12)*Follow;
        Kick.Roll+=(.65-.96*Stroke.Side)*Turn+(.40-.85*Stroke.Side)*Follow;
    }

    // Move the complete grip before solving either wrist or a loose
    // magazine. The camera and shot ray stay independent of this motion.
    auto SeatPose=[&](double Load)
    {
        const auto* PC=Cast<ARoamController>(Walker->GetController());
        if(!PC || !PC->Riding()) return FTransform::Identity;
        FVector Shift=FVector::ZeroVector;
        FRotator Tilt=FRotator::ZeroRotator;
        PC->ReinMotion(Shift,Tilt);
        const double Follow=Raised*(1.-Reaching)*(1.-.63*Load);
        return FTransform(Tilt*Follow,Shift*Follow);
    };

    // During pickup, interpolate the wrist and the orientation around it
    // together. Keep the item's projected silhouette fixed until contact.
    auto Present=[&](FVector Pivot,FQuat Held,double Load,const FVector& Offset,const FQuat& Tilt)
    {
        double Size=1.;
        if(Reaching>0.)
        {
            const auto Rack=Bracket.GetRelativeTransform(Model->GetAttachParent()->GetComponentTransform());
            const FVector Position=Rack.GetLocation()/Survey::WorldScale;
            const double Scale=FMath::Min(1.,.415/FMath::Max(.1,Position.X));
            const FQuat ContactPose=Rack.GetRotation()*Tilt.Inverse();
            const FVector Anchor=Scale*(Position+ContactPose.RotateVector(RightJoint-Offset));
            Size=FMath::Lerp(1.,Scale,Reaching);
            Held=FQuat::Slerp(Held,ContactPose,Reaching);
            const double Arc=4.*Reaching*(1.-Reaching);
            const bool Long=Wynd::Primary(Current);
            Pivot=FMath::Lerp(Pivot,Anchor,Reaching)+
                  (Long?FVector(.016,.012,-.011):FVector(-.04,.038,-.059))*Arc;
            const double Lead=Long?Arc*(1.-2.*Reaching):0.;
            Held=FRotator((Long?10.:3.)*Arc,15.*Lead,-14.*Arc+27.*Lead).Quaternion()*Held;
        }
        const FVector Position=Pivot+Held.RotateVector(Size*(Offset-RightJoint));
        Model->SetRelativeTransform(FTransform(Held*Tilt,Position*Survey::WorldScale,FVector(Size)));
        const double ReachIn=1.-FMath::SmoothStep(.0,.218,double(Age));
        // Only the prop needs the perspective match with its bracket. Anchor
        // the full-size glove by the palm, keeping the wrist and sleeve solid.
        const FVector Heel=RightJoint-FVector(-.018,-.157,-.030);
        const double Bow=4.*ReachIn*(1.-ReachIn);
        const FVector Wrist=Pivot+Held.RotateVector(Heel*(1.-Size))+
            FVector(-.074,.283,-.458)*ReachIn+FVector(.036,.034,.010)*Bow;
        const FQuat Hand=FRotator(-22.*ReachIn,34.*ReachIn,-51.*ReachIn-7.*Bow).Quaternion()*Held;
        Right->SetRelativeTransform(FTransform(Hand,(Wrist-Hand.RotateVector(RightJoint))*Survey::WorldScale));
        Forearm(RightArm,Wrist,Hand,1.,Load,Sway,Reaching,bKnife?Raised*(1.-Reaching):.44*Load);

        // Relax the thumb and outer fingers on approach. The fingers close
        // in sequence, then yield slightly as the wrist takes the weight.
        const double Approach=1.-FMath::SmoothStep(.154,.332,double(Age));
        const double Rest=FMath::Clamp(.025+.013*Breath-.009*Drift+.009*Step,.003,.055);
        const double Tension=FMath::Min(1.,Pressure)*.52;
        const double Release=FMath::Lerp(Rest*(1.-.88*Load)*(1.-Tension),.94,Approach);
        const FLinearColor GripCurl(Release,0.f,1.58f,0.f);
        Grasp->SetVectorParameterValue(TEXT("PreviousCurl"),Age==0.f?GripCurl:LastGrasp);
        Grasp->SetVectorParameterValue(TEXT("Curl"),GripCurl);
        LastGrasp=GripCurl;
        if(!Wynd::Primary(Current))
        {
            // Keep a soft contact shadow on the prop as the palm settles.
            const float WeightOnPalm=FMath::SmoothStep(.143f,.305f,Age);
            const FLinearColor Shade=bKnife?FLinearColor(-1.f,0.f,-9.6f,WeightOnPalm):
                                             FLinearColor(-1.f,-15.6f,-3.4f,WeightOnPalm);
            Finish->SetVectorParameterValue(TEXT("HandShade"),Shade);
        }
    };
    auto BalanceHand=[&](FVector Wrist,FQuat Rotation,double Open,double Carry,double Load,double Stagger,
                         double Braced=0.,double Compression=0.,double Swivel=0.)
    {
        // The shader stores both deltas from the same base. A cupped pose
        // takes precedence when the fingers are still closing.
        const FLinearColor Curl(FMath::Clamp(Open,0.,1.-Carry),Carry,Stagger,0);
        Palm->SetVectorParameterValue(TEXT("PreviousCurl"),Age==0.f?Curl:LastCurl);
        Palm->SetVectorParameterValue(TEXT("Curl"),Curl);
        LastCurl=Curl;
        const bool Supporting=bRifle || bCompact;
        const FVector Joint=FMath::Lerp(Supporting?SupportJoint:LeftJoint,FVector(.072,-.241,-.166),Carry);
        const FVector Centre=Wrist-Rotation.RotateVector(Joint);
        Left->SetRelativeLocationAndRotation(Centre*Survey::WorldScale,Rotation);
        // Let the left shoulder come round with a long reach. Holding it
        // square straightens the elbow and hides the wrist inside the sleeve.
        // The shoulder gives after the heel rolls. The plate rides a
        // little way over the mail while the elbow takes the weight.
        const FVector Shift=FVector(bRifle?.151:.112,.077,.008)*Braced+
                            FVector(-.009,.003,-.006)*Compression;
        const double Follow=bKnife?0.:FMath::Lerp(Load*(.21+.58*Carry),.72,Braced);
        // Overlap the padded mail at the heel. Keep the sleeve width
        // constant as the support hand opens and returns.
        const FVector Cuff=Wrist+Rotation.RotateVector(SupportAxis)*(.002*Braced-.003*Compression);
        Forearm(LeftArm,Cuff,Rotation,-1.,Load,-Sway,0.,bKnife?Raised:0.,Follow,Shift,
                Braced-.24*Compression,Supporting?1.12:1.,Swivel);
        return Centre;
    };

    if(bKnife)
    {
        static const FMotionKeyframe Unsheathe[]={
            {0.,{-.128,.115,-.460},{-32.,28.,40.}},
            {.28,{-.087,.058,-.188},{-24.,25.,33.}},
            {.51,{-.057,.037,-.064},{-12.,16.,20.}},
            {.73,{-.022,-.009,.013},{7.,-6.,-10.}},
            {.89,{.005,-.005,.006},{3.,-2.,-4.}},
            {1.,{0,0,0},{0,0,0}}
        };
        Insert->SetVisibility(false);
        const auto Lift=Sample(Unsheathe,Raise);
        const auto Stroke=KnifePose(Swing,bReverse,bLinked,Raised,ContactAge);
        const double Focus=1.-.69*Stroke.Accent;
        // The breathing and weight shift continue across a string of swings.
        const double Lean=Stroke.Accent*FMath::Sin(4.71*Age+.32*Drift);
        const double TrailStep=Gait*FMath::Sin(Phase-.54);
        const FRotator Attitude=Stroke.Right.Angles+Lift.Angles+FRotator(2.2,-1.4,4.)*Lean+FloatAngles*(.58*Focus)+
            FRotator(.78*Breath-1.4*Weight-.79*Lag.X-2.8*TrailStep,.71*Drift+2.3*Step-.91*Lag.Y,
                     3.4*Sway+.54*Breath-1.15*Lag.Y)*Focus;
        const FVector Wrist=Stroke.Right.Position+Lift.Position+FVector(.006,-.005,.012)*Lean+FloatOffset*(.68*Focus)+
            FVector(-.012*Gait+.004*Breath+.019*Step,.004*Drift+.014*Step-.003*Lag.Y,
                    .005*Breath-.007*Weight-.003*Lag.X+.002*Dip+.009*TrailStep)*Focus;
        // The authored padded joint is oblique to the mesh axes. Turn the
        // hand and prop together around it without wrapping Euler angles.
        static const FVector CuffAxis=FVector(.45,.60,.66).GetSafeNormal();
        const FQuat Roll(CuffAxis,FMath::DegreesToRadians(122.*Stroke.Twist));
        const auto Motion=SeatPose(Stroke.Accent);
        Present(Wrist+Motion.GetTranslation(),Motion.GetRotation()*Attitude.Quaternion()*Axis*Roll,Stroke.Accent,
                FVector(0,-.140,.071),FRotator(0.,-8.,7.).Quaternion());

        // The free wrist follows the first by a fraction of a step. The
        // fingers never have to snap between two rigid meshes.
        const double Trail=1.-FMath::SmoothStep(.31,.96,double(Raise));
        const FVector FreeWrist=Stroke.Left.Position+FVector(-.073,-.137,-.193)*Trail+FloatOffset*(.95*Focus)+
            FVector(.004*Drift-.008*Gait-.023*Step,.009*Sway-.002*Lag.Y,
                    .004*Drift-.006*Weight-.003*Lag.X+.002*Dip-.096*Reaching-.012*TrailStep);
        const FRotator FreeAngles=Stroke.Left.Angles+FRotator(-19.,-10.,14.)*Trail+
            FRotator(1.1*Drift-.57*Lag.X+3.*TrailStep,1.2*Sway-.61*Lag.Y,-2.5*Step+.76*Breath);
        const double Open=.74+.053*Drift+.026*Breath-.33*Stroke.Tension+.08*Trail+.045*TrailStep;
        BalanceHand(FreeWrist+.75*Motion.GetTranslation(),FreeAngles.Quaternion()*Axis,Open,0.,Stroke.Accent,1.14+.32*Drift);
        return;
    }

    if(Wynd::Primary(Current))
    {
        // The camera keeps its aim. Translate the shoulders first, then roll
        // about the padded right wrist, trailing the footfalls by part of a step.
        const bool Heavy=Current==Wynd::EItem::Rifle;
        const double U=double(Change)/Style().ReloadSeconds;
        const auto Ease=[U](double A,double B){return FMath::SmoothStep(A,B,U);};
        const double Load=Ease(0.,.164)-Ease(.795,1.);
        const double Run=FMath::SmoothStep(0.,1.,double(RunBlend))*Raised*(1.-Load);
        const double Rhythm=Phase-(Heavy?.49:.28);
        // A shorter compression than rise. The second harmonic shifts a
        // little with the planted foot so successive strides feel distinct.
        const double Plant=2.*Rhythm-.42;
        const double Bob=FMath::Cos(Plant)+.19*FMath::Cos(2.*Plant+.66);
        const double Rock=FMath::Sin(Rhythm)+.105*FMath::Sin(3.*Rhythm-.31);
        const double Arc=FMath::Sin(Rhythm+.92)+.105*FMath::Sin(2.*Rhythm+.24);
        const double Walk=Gait*(1.-.87*Run)*(1.-.72*Load);
        const double Drag=Heavy?1.23:.86;
        static const FMotionKeyframe Draw[]={
            {0.,{-.121,.142,-.525},{-43.,-37.,-42.}},
            {.26,{-.084,.081,-.196},{-25.,-24.,-32.}},
            {.57,{-.037,.009,-.034},{-8.,-11.,-12.}},
            {.79,{.008,-.009,.014},{2.5,1.1,2.6}},
            {.94,{.003,.002,-.002},{-.37,-.4,-.44}},
            {1.,{0,0,0},{0,0,0}}
        };
        // A tight roll for the short silhouette, a longer climbing arc for
        // the heavier one. Keep both on the recorded beats at .19/.60/.81.
        static const FMotionKeyframe Compact[]={
            {0.,{0,0,0},{0,0,0}},
            {.047,{-.018,.007,-.012},{-2.,2.,-4.}},
            {.142,{-.044,-.013,.085},{10.,-14.,25.}},
            {.190,{-.036,-.012,.097},{12.,-19.,34.}},
            {.224,{-.023,.003,.073},{7.,-16.,28.}},
            {.314,{-.026,.008,.089},{10.,-14.,21.}},
            {.423,{-.021,.017,.079},{12.,-12.,18.}},
            {.553,{-.044,-.016,.087},{8.,-19.,32.}},
            {.591,{-.042,-.018,.083},{7.,-21.,35.}},
            {.614,{-.023,-.029,.108},{10.,-23.,38.}},
            {.657,{-.033,-.013,.084},{7.2,-20.,31.}},
            {.726,{-.033,.006,.070},{6.,-16.,21.}},
            {.794,{-.026,.011,.049},{3.,-11.,11.}},
            {.819,{-.029,.008,.051},{3.4,-10.,9.}},
            {.875,{-.014,-.001,.024},{1.8,-5.5,3.}},
            {.944,{.006,-.004,-.005},{-.62,.9,-1.5}},
            {.977,{.002,-.001,-.001},{-.1,.17,-.23}},
            {1.,{0,0,0},{0,0,0}}
        };
        static const FMotionKeyframe Rifle[]={
            {0.,{0,0,0},{0,0,0}},
            {.055,{-.019,.007,-.017},{-2.6,1.1,-4.}},
            {.145,{-.045,-.001,.078},{10.,-9.,16.}},
            {.190,{-.042,-.004,.103},{15.,-11.,24.}},
            {.234,{-.026,.008,.080},{12.,-8.,19.}},
            {.340,{-.044,.021,.084},{18.,-5.,13.}},
            {.432,{-.049,.020,.071},{16.,-7.,16.}},
            {.545,{-.048,-.002,.095},{11.,-17.,30.}},
            {.592,{-.041,-.007,.084},{9.,-19.,32.}},
            {.612,{-.027,-.016,.108},{11.4,-20.,34.}},
            {.652,{-.037,-.007,.092},{9.,-19.,29.}},
            {.708,{-.034,.006,.088},{9.6,-16.,24.}},
            {.794,{-.024,.014,.055},{5.,-11.,14.}},
            {.822,{-.028,.009,.058},{5.3,-10.,12.}},
            {.886,{-.016,.000,.027},{2.9,-6.,5.}},
            {.953,{.009,-.005,-.006},{-.74,.82,-1.7}},
            {.982,{.002,-.001,-.001},{-.12,.16,-.22}},
            {1.,{0,0,0},{0,0,0}}
        };
        double Clock=Accelerate(U,.021,.172,.33);
        Clock=Accelerate(Clock,.213,.345,.32);
        Clock=Accelerate(Clock,.405,.582,.48);
        const auto DrawPose=Sample(Draw,Raise);
        const auto Lift=[Heavy](double T){return Heavy?Sample(Rifle,T):Sample(Compact,T);};
        const auto LiftPose=Lift(Clock);
        const auto Twist=Lift(Clock-Load*(Heavy?.009:.006));
        const double Bounce=FMath::Sin(Phase-.55);
        // Frame the glove just right of centre. Let the rig cross back
        // towards the middle for the reload, ahead of the returning hand.
        const double Framing=Raised*(1.-Run)*(1.-Ease(.018,.20)+Ease(.65,.965));
        const FRotator Ready=Heavy?FRotator(4.8-.25*Framing,-9.9+8.1*Framing,1.):
                                   FRotator(5.35-.60*Framing,-12.1+9.*Framing,.7);
        const double Inertia=Drag*(1.-.62*Load);
        const FRotator Angles=Ready+DrawPose.Angles+Twist.Angles+FloatAngles*Inertia+
            Kick+FRotator(.26*Breath-.81*Lag.X*Drag,.36*Drift-.91*Lag.Y*Drag,.36*Breath-.91*Lag.Y*Drag)+
            FRotator(-1.26*Bob,.89*Bounce,1.62*Arc)*Walk+
            FRotator((Heavy?-11.:-9.)-3.15*Bob+1.05*Rock,(Heavy?-29.:-33.)+5.7*Rock,
                     (Heavy?21.:25.)+6.1*Arc-1.2*Bob)*Run;
        const FQuat Grip=Angles.Quaternion()*Axis;
        const FVector Home=Heavy?FVector(.451,.129,-.190)+FVector(.014,.022,.016)*Framing:
                                 FVector(.454,.119,-.175)+FVector(.010,.024,.005)*Framing;
        const FVector Pivot=Home+(Ready.Quaternion()*Axis).RotateVector(RightJoint)+
            DrawPose.Position+LiftPose.Position+FloatOffset*Inertia+
            FVector(-Retreat,-.25*Retreat,.19*Retreat-.0018*Pressure)+
            FVector(.003*Breath,.003*Drift-.003*Lag.Y,.003*Breath+.002*Dip-.002*Lag.X)+
            FVector(.006*Rock,.011*Arc,-.008*Bob)*Walk+
            FVector(.021+.016*Arc,.035+.041*Arc,-.024-.022*Bob+.006*Rock)*Run;
        const auto Motion=SeatPose(Load);
        Present(Pivot+Motion.GetTranslation(),Motion.GetRotation()*Grip,Load,FVector::ZeroVector,FQuat::Identity);

        // Both props use the same pivot throughout pickup. Follow the actual
        // projected mesh while it travels from the wall into camera space.
        const FTransform Rig=Model->GetRelativeTransform();
        const FQuat Rotation=Rig.GetRotation();
        const FVector Centre=Rig.GetLocation()/Survey::WorldScale;
        const FVector Seat=Heavy?FVector(0,.029,-.081):FVector(0,.020,-.068);
        static const FMotionKeyframe Travel[]={
            {0.,{0,0,0},{0,0,0}},
            {.19,{0,0,0},{0,0,0}},
            {.227,{.014,-.043,-.068},{-2.,-1.,-4.}},
            {.286,{-.014,-.151,-.210},{-19.,16.,-19.}},
            {.360,{-.102,-.227,-.383},{-39.,29.,-43.}},
            {.404,{-.134,-.208,-.414},{-37.,21.,-37.}},
            {.480,{-.081,-.121,-.235},{-19.,-1.,-28.}},
            {.542,{-.027,-.064,-.126},{-9.,-7.,-11.}},
            {.583,{.003,-.022,-.041},{-1.,-1.,-2.}},
            {.60,{0,0,0},{0,0,0}}
        };
        const auto Carry=Sample(Travel,Clock);
        const FQuat PartTurn=Carry.Angles.Quaternion()*Rotation;
        const FVector CentreOfPart=Centre+Rotation.RotateVector(Seat)+Carry.Position*(Heavy?1.:.91);
        FTransform PiecePose=Rig;
        if(U>.19 && U<.60)
            PiecePose=FTransform(PartTurn,(CentreOfPart-PartTurn.RotateVector(Seat))*Survey::WorldScale);
        Insert->SetRelativeTransform(PiecePose);
        Insert->SetVisibility(true);

        // Reach and cup are separate sculpts. Never blend directly between
        // the two closed fists. Let the fingers spread before changing wrist
        // orientation and close against the new silhouette on arrival.
        const double Leave=Ease(.034,.183);
        const double Return=SetDown(U,.608,Heavy?.877:.867);
        const double Cup=Ease(.105,.185)-Ease(.618,.723);
        const double Reach=1.-FMath::SmoothStep(.35,.89,double(Raise))*
                           FMath::SmoothStep(.304,.524,double(Age));
        const FVector Support=Heavy?FVector(0,.165,.062):FVector(0,.122,.080);
        static const FQuat Cradle=FQuat(FVector::RightVector,UE_HALF_PI)*FQuat(FVector::ForwardVector,-UE_HALF_PI);
        // Roll about the sculpted contact, so the heel can flex without
        // dragging the glove across the prop. Carry the turn just past
        // contact on a reload, with a smaller, later motion in the cuff.
        const double Catch=FlexPulse(U,.774,.855,.953)-.18*FlexPulse(U,.883,.949,1.);
        const double Braced=(1.-Leave+Return)*(1.-Reach);
        const double Compression=Braced*(ArmLoad+.78*FlexPulse(U,.797,.884,.993));
        const double Roll=(Heavy?3.8:3.3)*WristFlex+3.2*Catch;
        const double Bend=1.15*WristFlex-.68*ArmLoad+1.4*Catch;
        const FQuat Flex=FQuat(FVector::RightVector,FMath::DegreesToRadians(Roll))*
                         FQuat(FVector::ForwardVector,FMath::DegreesToRadians(Bend));
        const FQuat RestTurn=Rotation*Flex*Cradle;
        const FVector ForwardWrist=Centre+Rotation.RotateVector(Support)+
            RestTurn.RotateVector(SupportJoint-FVector(0.,-.138,-.042));
        const FVector Under=CentreOfPart+PartTurn.RotateVector(FVector(.072,-.071,-.017));
        // A single bowed return path replaces the sideways excursion and
        // second inward shove. Its derivative vanishes at both contacts.
        // Ease the rotating cuff a fraction later than the elbow.
        const double Out=4.*Leave*(1.-Leave);
        const double Back=4.*Return*(1.-Return);
        const double Turn=Ease(.049,.182)-SetDown(U,.615,Heavy?.896:.884);
        const FQuat Hand=FRotator(-8.*Out+6.*Back-14.*Reach,12.*Out-8.*Back,
                                  -12.*Out+9.*Back+18.*Reach).Quaternion()*
                         FQuat::Slerp(RestTurn,PartTurn,Turn);
        const FVector Wrist=FMath::Lerp(ForwardWrist,Under,Leave-Return)+
            FVector(-.020,-.113,-.075)*Out+
            FVector(-.018,-.091+.027*Return,-.061+.028*Return)*Back+
            FVector(-.117,-.187,-.382)*Reach;

        // Close the fingers through the catch and relax them as the
        // sleeve settles. Keep the cupped pose and refill clock untouched.
        const double Release=Ease(.008,.086);
        const double Close=Ease(.755,Heavy?.933:.922);
        const double GripShift=(.019+.008*Breath+.006*Drift+.013*Walk)*(1.-Load)*
                               (1.-.82*FMath::Min(1.,Compression));
        const double Spread=FMath::Max(Reach,Release-Close);
        const double Open=FMath::Lerp(GripShift,1.,Spread)*(1.-Cup);
        // Open the elbow as the hand leaves, fold it in on the low arc,
        // then lead the reach with the elbow. Let the last turn finish
        // after the fingers make contact, on a slower clock than the wrist.
        const double Swivel=(Heavy?10.:12.)*Framing
            -19.*FlexPulse(U,.010,.142,.331)
            +7.*FlexPulse(U,.25,.399,.573)
            -(Heavy?27.:24.)*FlexPulse(U,.47,.677,.955);
        BalanceHand(Wrist,Hand,Open,Cup,.42+.55*Load,1.84*(1.-Cup),Braced,Compression,Swivel);
        const double Wrap=(1.-Ease(.012,.092)+Ease(.755,.867))*(1.-Reach);
        Finish->SetVectorParameterValue(TEXT("HandShade"),FLinearColor(Support.Y*100.,Support.Z*100.,Wrap,Cup));
        return;
    }

    // A low arc into the frame, a small overrun, then a softer catch at rest.
    static const FMotionKeyframe Draw[]={
        {0.,{-.146,.136,-.439},{-47.,-17.,-31.}},
        {.34,{-.104,.102,-.159},{-26.,-14.,-23.}},
        {.63,{-.044,.033,-.028},{-4.,-9.,-11.}},
        {.84,{.006,-.004,.009},{2.1,-1.,1.8}},
        {1.,{0,0,0},{0,0,0}}
    };
    // The right wrist briefly yields under the weight of the supporting
    // hand. Avoid a stationary hold between the three sound accents.
    static const FMotionKeyframe Turn[]={
        {0.,{0,0,0},{0,0,0}},
        {.081,{-.009,.007,-.013},{-2.8,1.8,-3.2}},
        {.214,{-.036,.002,.036},{1.9,-10.,7.}},
        {.306,{-.061,-.027,.088},{6.2,-25.,19.}},
        {.416,{-.069,-.049,.124},{2.3,-33.,29.}},
        {.58,{-.072,-.054,.112},{-1.8,-34.,28.}},
        {.749,{-.071,-.053,.104},{-3.7,-32.5,25.}},
        {.821,{-.065,-.046,.105},{-3.1,-31.5,23.}},
        {.865,{-.053,-.041,.129},{1.8,-29.,23.7}},
        {.921,{-.059,-.044,.117},{-1.3,-30.,21.3}},
        {.980,{-.061,-.042,.119},{-.8,-28.,21.7}},
        {1.09,{-.072,-.045,.096},{-2.6,-25.,17.5}},
        {1.203,{-.081,-.032,.072},{.9,-20.,12.}},
        {1.299,{-.043,-.005,.015},{4.2,-5.,1.6}},
        {1.392,{.013,.005,-.008},{-1.6,1.5,-2.}},
        {1.475,{-.003,-.001,.002},{.34,-.27,.43}},
        {1.55,{0,0,0},{0,0,0}}
    };
    // Offsets about the left wrist in view coordinates. The open hand
    // follows a wider path on release than on its return to the other hand.
    static const FMotionKeyframe Reach[]={
        {0.,{0,0,0},{0,0,0}},
        {.087,{-.003,-.004,-.005},{1.,1.,-1.}},
        {.168,{-.023,-.057,-.036},{-7.,13.,-11.}},
        {.265,{-.064,-.148,-.135},{-28.,31.,-23.}},
        {.43,{-.107,-.192,-.279},{-40.,47.,-34.}},
        {.527,{-.091,-.157,-.293},{-25.,32.,-19.}},
        {.643,{-.068,-.134,-.187},{-16.,22.,-16.}},
        {.737,{-.036,-.072,-.083},{-6.,10.,-11.}},
        {.802,{-.008,-.014,-.023},{-.6,1.,-2.}},
        {.839,{0,0,0},{0,0,0}},
        {.884,{.005,.009,.030},{1.2,-1.5,-1.}},
        {.948,{.003,.006,.022},{.5,-1.3,-1.}},
        {1.046,{-.014,-.042,-.016},{-6.,10.,-7.}},
        {1.126,{-.018,-.071,-.034},{-8.,16.,-11.}},
        {1.203,{-.002,-.060,-.025},{-3.,12.,-9.}},
        {1.283,{.005,-.017,-.008},{.9,3.2,-3.}},
        {1.346,{0,0,0},{0,0,0}}
    };

    const double T=ReloadTime(Change);
    const auto During=[T](double A,double B){return FMath::SmoothStep(A,B,T);};
    const double Load=(During(.092,.423)-During(1.13,1.47))*Raised;
    const double Free=During(.060,.203)-During(1.204,1.419);
    const double Second=ReloadIndex%2==0?1.:0.;
    const double Carry=During(.318,.54)-During(.918,1.109);
    const double Joining=1.-FMath::SmoothStep(.49,1.,double(Raise));
    const double Flex=1.-.24*(During(.192,.302)-During(.514,.66))-.16*(During(1.05,1.137)-During(1.2,1.305));
    const double EaseGrip=.018+.009*Breath-.006*Drift;
    const double Squeeze=During(1.305,1.408)-During(1.408,1.55);
    const double Open=(1.-(1.-EaseGrip*(1.-Squeeze))*(1.-Free*Flex)*(1.-Joining))*(1.-Carry);

    const auto Lift=Sample(Draw,Raise);
    const auto Arc=Sample(Turn,T);
    // The forearm translates first. Its roll catches up after the weight
    // shifts, then settles back into the shared pose before the timer ends.
    const double Drag=.022*(During(.062,.161)-During(.306,.425))+
                      .018*(During(1.12,1.235)-During(1.338,1.49));
    const auto WristArc=Sample(Turn,T-Drag);
    // Both hands follow the same low running arc. Roll peaks after the
    // lateral swing and the weight settles into the wrists on each step.
    const double Run=Raised*FMath::SmoothStep(0.,1.,double(RunBlend))*(1.-Load);
    const double Pendulum=FMath::Sin(Phase-.24);
    const double Plant=FMath::Cos(2.*Phase-.87);
    const double Aligned=Raised*(1.-Load)*(1.-Run);
    const FRotator Neutral=FRotator(2.,-5.5+2.1*Aligned,1.2)+Lift.Angles+
        FRotator(-8.8-2.9*Plant,-13.5+5.4*Pendulum,13.2+5.6*FMath::Sin(Phase-.73))*Run;
    const FRotator Attitude=Neutral+WristArc.Angles*Raised+FloatAngles*(.76-.46*Load)+
        Kick+FRotator(.23*Breath-.73*Weight-.71*Lag.X,
                      .27*Drift+.57*Sway-.72*Lag.Y-Second*2.3*Load,
                      1.31*Step+.24*Breath-.86*Lag.Y+Second*3.1*Load);
    const auto Motion=SeatPose(Load);
    const FQuat Pose=Motion.GetRotation()*Attitude.Quaternion();
    const FQuat Grip=Pose*Axis;
    // Rotate around the same joint as the gauntlet. Both hands remain
    // locked to the artwork through the initial impulse and return.
    const FVector Lever=-Axis.RotateVector(RightJoint);
    const FVector Rock=Pose.RotateVector(Lever)-FRotator(Attitude.Pitch-Kick.Pitch,Attitude.Yaw,Attitude.Roll)
        .Quaternion().RotateVector(Lever);
    const FVector Centre=FVector(.55,.096-.017*Aligned,-.104)+Motion.GetTranslation()+
        Lift.Position+Arc.Position*Raised+Rock+FloatOffset*(.76-.46*Load)+
        FVector(-.035+.014*Pendulum,-.025+.032*FMath::Sin(Phase+.43),-.062-.016*Plant)*Run+
        FVector(-Retreat-.006*Gait+.0018*Breath,
                .0028*Drift+.009*Step-.003*Lag.Y-.012*Second*Load,
                .0036*Breath-.005*Weight-.0027*Lag.X+.0021*Dip+.008*Second*Load-.002*Pressure);
    Present(Centre+Grip.RotateVector(RightJoint),Grip,Load,FVector::ZeroVector,FQuat::Identity);

    // Release the left hand into camera space so it does not mirror the
    // right wrist while separated. Bring its anchor back before contact.
    const double Away=During(.095,.247)-During(.565,.79)+.56*(During(.948,1.112)-During(1.132,1.326));
    const double LeftLoad=Raised*(During(.06,.26)-During(1.18,1.4));
    const FQuat Anchor=FQuat::Slerp(Grip,Neutral.Quaternion()*Axis,.64*Away);
    const FVector Socket=Centre-.65*Away*Arc.Position*Raised;
    const auto Move=Sample(Reach,T);
    const FVector Joint=FMath::Lerp(LeftJoint,FVector(.072,-.241,-.166),Carry);
    const double Catch=During(1.201,1.307)-During(1.307,1.396);
    const auto Fingers=Sample(Reach,T-.021*Away-.018*Catch);
    const FQuat WristTurn=(Fingers.Angles+FRotator(-17,19,-18)*Joining+
                           FRotator(-1.6,1.2,-2.8)*Catch).Quaternion()*Anchor;
    const FVector Wrist=Socket+Anchor.RotateVector(Joint)+Move.Position+
        FVector(-.06,-.112,-.136)*Joining+FVector(.004,-.024,-.007)*Free*Second*(1.-Carry)
        -FVector(0.,0.,.16)*Reaching+FVector(-.007,-.007,-.006)*Catch;
    const FVector PalmCentre=BalanceHand(Wrist,WristTurn,Open,Carry,LeftLoad,(1.68+.36*Catch)*(1.-Carry));

    // The departing piece follows its own arc. The incoming one follows the
    // cupped hand, then eases out of sight while the fingers open again.
    if(Change<.228 || Change>=.926)
    {
        Insert->SetVisibility(false);
        return;
    }
    FQuat TurnPiece;
    FVector Origin;
    if(Change<.49)
    {
        const double Fall=Change-.228;
        const double Drop=Fall*.27+5.7*Fall*Fall;
        const double Spin=Fall*During(.335,.435);
        TurnPiece=FRotator(-47.*Spin,69.*Spin,-134.*Spin).Quaternion()*Grip;
        Origin=Centre+Pose.RotateVector({-.009*Spin,-.08*Spin,.094-Drop});
    }
    else
    {
        TurnPiece=WristTurn;
        Origin=PalmCentre+WristTurn.RotateVector({0,0,.084*During(.805,.926)});
    }
    // Clip the hidden length at the silhouette of the solid display mesh.
    // Anchor the exposed end in the palm even as the wrist rolls inwards.
    constexpr double Foot=-.174,Length=.107,Edge=-.080;
    const FVector Base=Origin+TurnPiece.RotateVector({0.,-.170,Foot});
    const double Height=Grip.UnrotateVector(Base-Centre).Z;
    const double Fraction=FMath::Clamp((Edge-Height)/Length,0.,1.);
    Insert->SetVisibility(Fraction>.012);
    if(Fraction>.012)
    {
        Origin+=TurnPiece.GetAxisZ()*(Foot*(1.-Fraction));
        Insert->SetRelativeTransform(FTransform(TurnPiece,Origin*Survey::WorldScale,FVector(1.,1.,Fraction)));
    }
}
