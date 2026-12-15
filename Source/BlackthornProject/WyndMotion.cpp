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
}

void UWyndSidearm::PoseHands(float Gait,float Phase,float Dip)
{
    using namespace Wynd::Motion;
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
    const double Load=During(.06,.39)-During(1.07,1.51);
    const double Free=During(.087,.217)-During(1.19,1.366);
    const double Second=ReloadIndex%2==0?1.:0.;
    const double Carry=During(.318,.54)-During(.955,1.109);
    const double Joining=1.-FMath::SmoothStep(.52,1.,double(Raise));
    const double Open=FMath::Max(Free,Joining)*(1.-Carry);
    const FLinearColor Curl(Open,Carry,0,0);
    Palm->SetVectorParameterValue(TEXT("PreviousCurl"),LastCurl);
    Palm->SetVectorParameterValue(TEXT("Curl"),Curl);
    LastCurl=Curl;

    const auto Lift=Sample(Draw,Raise);
    const auto Arc=Sample(Turn,T);
    const double Step=Gait*FMath::Sin(Phase);
    const double Sway=Gait*FMath::Sin(Phase+.69);
    const double Weight=Gait*FMath::Cos(2.*Phase-.47);
    const double Breath=FMath::Sin(2.12*Age+.27*FMath::Sin(.88*Age))+.22*FMath::Sin(4.24*Age+.2);
    const double Drift=FMath::Sin(1.49*Age-.39)+.3*FMath::Sin(3.71*Age);
    const double Back=Impulse.X;
    const FRotator Attitude=FRotator(2.,-5.5,1.2)+Lift.Angles+Arc.Angles+
        FRotator(Back+.23*Breath-.73*Weight-.71*Lag.X,
                 Impulse.Y+.27*Drift+.57*Sway-.72*Lag.Y-Second*2.3*Load,
                 Impulse.Z+1.31*Step+.24*Breath-.86*Lag.Y+Second*3.1*Load);
    const FQuat Pose=Attitude.Quaternion();
    const FQuat Axis=FRotator(0,-90,0).Quaternion();
    const FQuat Grip=Pose*Axis;
    // Rotate the kick around the right wrist. The support side inherits
    // the contact, with a little delayed compression in the elbow.
    const FVector Lever(.184,0.,.042);
    const FVector Rock=Pose.RotateVector(Lever)-FRotator(Attitude.Pitch-Back,Attitude.Yaw,Attitude.Roll)
        .Quaternion().RotateVector(Lever);
    const FVector Centre=FVector(.55,.096,-.104)+Lift.Position+Arc.Position+Rock+
        FVector(-.0041*Back-.006*Gait+.0018*Breath,
                .0028*Drift+.009*Step-.003*Lag.Y-.012*Second*Load,
                .0036*Breath-.005*Weight-.0027*Lag.X+.0021*Dip+.008*Second*Load);
    // Keep the selected prop on its bracket until the hand reaches it.
    // Project its silhouette into the same near field as the arms. Scaling
    // position and size together preserves the view even at the far bracket.
    const FVector RightJoint(-.032,-.239,-.053);
    const double Reaching=1.-FMath::SmoothStep(.188,.535,double(Age));
    double Size=1.;
    FQuat Held=Grip;
    FVector Pivot=Centre+Grip.RotateVector(RightJoint);
    if(Reaching>0.)
    {
        const auto Rack=Bracket.GetRelativeTransform(Model->GetAttachParent()->GetComponentTransform());
        const FVector Position=Rack.GetLocation()/Survey::WorldScale;
        const double Scale=FMath::Min(1.,.415/FMath::Max(.1,Position.X));
        const FVector Contact=Scale*(Position+Rack.GetRotation().RotateVector(RightJoint));
        Size=FMath::Lerp(1.,Scale,Reaching);
        Held=FQuat::Slerp(Grip,Rack.GetRotation(),Reaching);
        Pivot=FMath::Lerp(Pivot,Contact,Reaching);
        const double ArcWeight=4.*Reaching*(1.-Reaching);
        Pivot+=FVector(-.04,.038,-.059)*ArcWeight;
        Held=FRotator(3.*ArcWeight,0.,-14.*ArcWeight).Quaternion()*Held;
    }
    const FVector Position=Pivot-Held.RotateVector(Size*RightJoint);
    Model->SetRelativeTransform(FTransform(Held,Position*Survey::WorldScale,FVector(Size)));
    const double ReachIn=1.-FMath::SmoothStep(.0,.201,double(Age));
    const FVector ContactWrist=Pivot+FVector(-.074,.283,-.458)*ReachIn;
    const FQuat Grasp=FRotator(-22.*ReachIn,34.*ReachIn,-51.*ReachIn).Quaternion()*Held;
    Right->SetRelativeTransform(FTransform(Grasp,
        (ContactWrist-Grasp.RotateVector(Size*RightJoint))*Survey::WorldScale,FVector(Size)));
    Forearm(RightArm,ContactWrist,Grasp,1.,Load,Sway,Reaching,Size);

    const auto Move=Sample(Reach,T);
    const FVector Joint=FMath::Lerp(FVector(.083,-.221,-.078),FVector(.072,-.241,-.166),Carry);
    const FQuat WristTurn=(Move.Angles+FRotator(-17,19,-18)*Joining).Quaternion()*Grip;
    const FVector Wrist=Centre+Grip.RotateVector(Joint)+Move.Position+
        FVector(-.06,-.112,-.136)*Joining+FVector(.004,-.024,-.007)*Free*Second*(1.-Carry)
        -FVector(0.,0.,.16)*Reaching;
    const FVector PalmCentre=Wrist-WristTurn.RotateVector(Joint);
    Left->SetRelativeLocationAndRotation(PalmCentre*Survey::WorldScale,WristTurn);
    Forearm(LeftArm,Wrist,WristTurn,-1.,Load,-Sway);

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
