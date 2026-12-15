#include "WyndSidearm.h"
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

    // Preserve the length of the lower arm. Solve the elbow on the circle
    // shared by the shoulder and wrist spheres, with an outward bend.
    void Forearm(UStaticMeshComponent* Part,FVector Wrist,FQuat Hand,double Side,double Lift,double Gait,
                 double Reaching=0.,double Width=1.)
    {
        constexpr double Upper=.325,Lower=.285;
        const FVector Shoulder(-.068+.04*Lift,Side*.194,-.213+.035*Lift);
        const FVector Axis=(Wrist-Shoulder).GetSafeNormal();
        const double Reach=FMath::Clamp(FVector::Distance(Wrist,Shoulder),.075,Upper+Lower-.001);
        const double Along=(Reach*Reach+Upper*Upper-Lower*Lower)/(2.*Reach);
        const FVector Pole(-.08,Side*(.59+.23*Lift+.055*Gait),-1.);
        const FVector Bend=FVector::VectorPlaneProject(Pole,Axis).GetSafeNormal();
        const FVector Solved=Shoulder+Along*Axis+Bend*FMath::Sqrt(FMath::Max(0.,Upper*Upper-Along*Along));
        const FVector Elbow=FMath::Lerp(Solved,FVector(.13,.239,-.253),Reaching);
        // Share the turn of the palm with the forearm, leaving the remaining
        // rotation at the joint beneath the cuff.
        const FVector Across=FMath::Lerp(FVector(0,-1,0),Hand.GetAxisX(),.58);
        const FQuat Rotation=FRotationMatrix::MakeFromYX(Wrist-Elbow,Across).ToQuat();
        Part->SetRelativeTransform(FTransform(Rotation,Wrist*Survey::WorldScale,FVector(Width,1.,Width)));
    }

    // Both prop meshes share the same right glove. The second artwork stands
    // upright on its bracket, offset from the origin of the original pose.
    const FVector RightJoint(-.032,-.239,-.053);
    const FVector LeftJoint(.083,-.221,-.078);

    struct FKnifePose
    {
        FMotionKeyframe Right;
        FMotionKeyframe Left;
        double Accent;
    };

    FKnifePose KnifePose(double T,bool Reverse,double Raised)
    {
        // Animate about the wrists. Keep the broad crossing near .20 on
        // either beat, then allow more time for the gauntlet to settle.
        static const FMotionKeyframe Rest{0.,{.302,.217,-.113},{-27.,-28.,0.}};
        static const FMotionKeyframe Sweep[]={
            Rest,
            {.072,{.260,.253,-.117},{-22.,-19.,13.}},
            {.124,{.290,.268,-.010},{-20.,-15.,16.}},
            {.159,{.370,.236,.027},{-33.,-15.,2.}},
            {.200,{.447,.143,-.023},{-48.,-21.,-20.}},
            {.243,{.422,.024,-.067},{-50.,-32.,-38.}},
            {.291,{.341,-.049,-.119},{-45.,-37.,-46.}},
            {.342,{.280,.004,-.163},{-32.,-36.,-28.}},
            {.411,{.260,.166,-.138},{-18.,-29.,-7.}},
            {.465,{.290,.219,-.110},{-24.,-24.,-1.}},
            {.520,Rest.Position,Rest.Angles}
        };
        static const FMotionKeyframe Return[]={
            Rest,
            {.055,{.269,.132,-.149},{-23.,-29.,-2.}},
            {.109,{.290,.047,-.197},{-35.,-36.,-9.}},
            {.139,{.339,.029,-.151},{-40.,-39.,-15.}},
            {.169,{.382,.069,-.090},{-45.,-31.,-17.}},
            {.200,{.443,.135,-.021},{-46.,-21.,-9.}},
            {.244,{.408,.244,.027},{-34.,-17.,14.}},
            {.293,{.355,.274,.038},{-23.,-14.,26.}},
            {.400,{.270,.247,-.056},{-25.,-16.,9.}},
            {.467,{.293,.210,-.127},{-28.,-27.,1.}},
            {.520,Rest.Position,Rest.Angles}
        };
        static const FMotionKeyframe Balance[]={
            {0.,{.294,-.199,-.188},{8.,-4.,-16.}},
            {.090,{.276,-.195,-.167},{10.,4.,-20.}},
            {.220,{.230,-.209,-.245},{-7.,-9.,-11.}},
            {.308,{.237,-.224,-.250},{-15.,-17.,2.}},
            {.420,{.281,-.213,-.183},{7.,-9.,-6.}},
            {.520,{.294,-.199,-.188},{8.,-4.,-16.}}
        };
        auto Right=Reverse?Sample(Return,T):Sample(Sweep,T);
        auto Left=Sample(Balance,T);
        const double Accent=FMath::SmoothStep(.015,.179,T)-FMath::SmoothStep(.275,.52,T);
        if(Reverse)
        {
            // Clear the left side of the frame earlier on the second beat.
            const double Pull=FMath::SmoothStep(0.,.104,T)-FMath::SmoothStep(.14,.297,T);
            Left.Position+=FVector(-.043,-.067,-.095)*Pull;
            Left.Angles+=FRotator(-25.,-8.,0.)*Pull;
        }
        // Stowing mid-swing must take every part below the frame.
        Right.Position=FMath::Lerp(Rest.Position,Right.Position,Raised);
        Right.Angles=Rest.Angles+(Right.Angles-Rest.Angles)*Raised;
        return {Right,Left,Accent*Raised};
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
            Pivot=FMath::Lerp(Pivot,Anchor,Reaching)+FVector(-.04,.038,-.059)*Arc;
            Held=FRotator(3.*Arc,0.,-14.*Arc).Quaternion()*Held;
        }
        const FVector Position=Pivot+Held.RotateVector(Size*(Offset-RightJoint));
        Model->SetRelativeTransform(FTransform(Held*Tilt,Position*Survey::WorldScale,FVector(Size)));
        const double ReachIn=1.-FMath::SmoothStep(.0,.188,double(Age));
        const FVector Wrist=Pivot+FVector(-.074,.283,-.458)*ReachIn;
        const FQuat Grasp=FRotator(-22.*ReachIn,34.*ReachIn,-51.*ReachIn).Quaternion()*Held;
        Right->SetRelativeTransform(FTransform(Grasp,
            (Wrist-Grasp.RotateVector(Size*RightJoint))*Survey::WorldScale,FVector(Size)));
        Forearm(RightArm,Wrist,Grasp,1.,Load,Sway,Reaching,Size);
    };
    auto BalanceHand=[&](FVector Wrist,FQuat Rotation,double Open,double Carry,double Load)
    {
        const FLinearColor Curl(Open,Carry,0,0);
        Palm->SetVectorParameterValue(TEXT("PreviousCurl"),LastCurl);
        Palm->SetVectorParameterValue(TEXT("Curl"),Curl);
        LastCurl=Curl;
        const FVector Joint=FMath::Lerp(LeftJoint,FVector(.072,-.241,-.166),Carry);
        const FVector Centre=Wrist-Rotation.RotateVector(Joint);
        Left->SetRelativeLocationAndRotation(Centre*Survey::WorldScale,Rotation);
        Forearm(LeftArm,Wrist,Rotation,-1.,Load,-Sway);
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
        const auto Stroke=KnifePose(Swing,bReverse,Raised);
        const double Focus=1.-.69*Stroke.Accent;
        const FRotator Attitude=Stroke.Right.Angles+Lift.Angles+
            FRotator(.58*Breath-.96*Weight-.79*Lag.X,.44*Drift+1.2*Step-.91*Lag.Y,
                     1.6*Sway+.36*Breath-1.15*Lag.Y)*Focus;
        const FVector Wrist=Stroke.Right.Position+Lift.Position+
            FVector(-.009*Gait+.004*Breath,.004*Drift+.013*Step-.003*Lag.Y,
                    .005*Breath-.006*Weight-.003*Lag.X+.002*Dip)*Focus;
        Present(Wrist,Attitude.Quaternion()*Axis,Stroke.Accent,
                FVector(0,-.140,.071),FRotator(0.,-8.,7.).Quaternion());

        // The free wrist follows the first by a fraction of a step. The
        // fingers never have to snap between two rigid meshes.
        const double Trail=1.-FMath::SmoothStep(.31,.96,double(Raise));
        const FVector FreeWrist=Stroke.Left.Position+FVector(-.073,-.137,-.193)*Trail+
            FVector(.004*Drift-.008*Gait,.007*Sway-.002*Lag.Y,
                    .004*Drift-.006*Weight-.003*Lag.X+.002*Dip-.096*Reaching);
        const FRotator FreeAngles=Stroke.Left.Angles+FRotator(-19.,-10.,14.)*Trail+
            FRotator(1.1*Drift-.57*Lag.X,1.2*Sway-.61*Lag.Y,-1.5*Step+.76*Breath);
        const double Open=.46+.045*Drift-.21*Stroke.Accent+.14*Trail;
        BalanceHand(FreeWrist,FreeAngles.Quaternion()*Axis,Open,0.,Stroke.Accent);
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
        {.076,{-.006,.005,-.009},{-1.9,1.1,-2.3}},
        {.214,{-.033,.000,.025},{1.3,-9.,6.5}},
        {.306,{-.052,-.024,.077},{4.9,-22.,17.}},
        {.438,{-.068,-.047,.118},{2.,-32.,27.}},
        {.58,{-.073,-.055,.114},{-1.8,-34.,28.5}},
        {.749,{-.071,-.053,.104},{-3.7,-32.5,25.}},
        {.815,{-.065,-.046,.107},{-3.1,-31.5,23.}},
        {.862,{-.056,-.042,.124},{.6,-30.,22.8}},
        {.958,{-.059,-.041,.121},{-.9,-29.,22.}},
        {1.09,{-.072,-.045,.096},{-2.6,-25.,17.5}},
        {1.221,{-.076,-.023,.048},{2.5,-15.,8.}},
        {1.299,{-.046,-.005,.016},{3.8,-6.,2.}},
        {1.409,{.007,.004,-.006},{-1.1,1.,-1.4}},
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
        {.643,{-.057,-.108,-.194},{-12.,18.,-14.}},
        {.737,{-.028,-.061,-.084},{-3.,8.,-8.}},
        {.802,{-.008,-.020,-.024},{-.4,2.,-1.5}},
        {.839,{0,0,0},{0,0,0}},
        {.895,{.004,.009,.031},{1.2,-1.5,-1.}},
        {.948,{.005,.008,.026},{.5,-1.3,-1.}},
        {1.046,{-.014,-.054,-.032},{-11.,14.,-6.}},
        {1.133,{-.037,-.117,-.069},{-14.,22.,-12.}},
        {1.219,{-.016,-.076,-.034},{-6.,15.,-8.}},
        {1.302,{.001,-.012,-.006},{1.2,2.,-1.}},
        {1.366,{0,0,0},{0,0,0}}
    };

    const double T=Change;
    const auto During=[T](double A,double B){return FMath::SmoothStep(A,B,T);};
    const double Load=(During(.06,.39)-During(1.07,1.51))*Raised;
    const double Free=During(.087,.217)-During(1.19,1.366);
    const double Second=ReloadIndex%2==0?1.:0.;
    const double Carry=During(.318,.54)-During(.955,1.109);
    const double Joining=1.-FMath::SmoothStep(.49,1.,double(Raise));
    const double Open=(1.-(1.-Free)*(1.-Joining))*(1.-Carry);

    const auto Lift=Sample(Draw,Raise);
    const auto Arc=Sample(Turn,T);
    const double Back=Impulse.X;
    // Let the shoulders take up the motion a beat after the wrist. End
    // this small return before the earliest allowed second impulse.
    const double Pressure=FMath::SmoothStep(.008,.079,double(SinceShot))-
                          FMath::SmoothStep(.079,.16,double(SinceShot));
    const FRotator Attitude=FRotator(2.,-5.5,1.2)+Lift.Angles+Arc.Angles*Raised+
        FRotator(Back+.23*Breath-.73*Weight-.71*Lag.X-.59*Pressure,
                 Impulse.Y+.27*Drift+.57*Sway-.72*Lag.Y-Second*2.3*Load,
                 Impulse.Z+1.31*Step+.24*Breath-.86*Lag.Y+Second*3.1*Load+.48*Pressure);
    const FQuat Pose=Attitude.Quaternion();
    const FQuat Grip=Pose*Axis;
    // Rotate around the same joint as the gauntlet. Both hands remain
    // locked to the artwork through the initial impulse and spring return.
    const FVector Lever=-Axis.RotateVector(RightJoint);
    const FVector Rock=Pose.RotateVector(Lever)-FRotator(Attitude.Pitch-Back,Attitude.Yaw,Attitude.Roll)
        .Quaternion().RotateVector(Lever);
    const FVector Centre=FVector(.55,.096,-.104)+Lift.Position+Arc.Position*Raised+Rock+
        FVector(-.0038*Back-.006*Gait+.0018*Breath-.006*Pressure,
                .0028*Drift+.009*Step-.003*Lag.Y-.012*Second*Load,
                .0036*Breath-.005*Weight-.0027*Lag.X+.0021*Dip+.008*Second*Load-.002*Pressure);
    Present(Centre+Grip.RotateVector(RightJoint),Grip,Load,FVector::ZeroVector,FQuat::Identity);

    const auto Move=Sample(Reach,T);
    const FVector Joint=FMath::Lerp(LeftJoint,FVector(.072,-.241,-.166),Carry);
    const FQuat WristTurn=(Move.Angles+FRotator(-17,19,-18)*Joining).Quaternion()*Grip;
    const FVector Wrist=Centre+Grip.RotateVector(Joint)+Move.Position+
        FVector(-.06,-.112,-.136)*Joining+FVector(.004,-.024,-.007)*Free*Second*(1.-Carry)
        -FVector(0.,0.,.16)*Reaching;
    const FVector PalmCentre=BalanceHand(Wrist,WristTurn,Open,Carry,Load);

    // The departing piece follows its own arc. The incoming one follows the
    // cupped hand, then eases out of sight while the fingers open again.
    if(T<.228 || T>=.926)
    {
        Insert->SetVisibility(false);
        return;
    }
    FQuat TurnPiece;
    FVector Origin;
    if(T<.49)
    {
        const double Fall=T-.228;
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
