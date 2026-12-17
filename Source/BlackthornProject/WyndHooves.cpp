#include "WyndHorse.h"
#include "FigureSteps.h"
#include "Survey.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/SkeletalMesh.h"

namespace
{
    // Hinds strike a quarter cycle before the fore on the same side.
    // GreywaterStride holds the toe for twenty of thirty-two samples.
    constexpr double LiftOff=20./32.;

    FTransform BayJoint(const FTransform* Pose,const FReferenceSkeleton& Ref,int32 Bone)
    {
        FTransform Result=Pose[Bone];
        for(int32 I=Ref.GetParentIndex(Bone);I!=INDEX_NONE;I=Ref.GetParentIndex(I))
            Result*=Pose[I];
        Result.ScaleTranslation(1./Survey::WorldScale);
        return Result;
    }
}

bool AWyndHorse::BindHooves()
{
    const FName Toes[]={TEXT("Hoof_F_L"),TEXT("Hoof_F_R"),TEXT("Hoof_H_L"),TEXT("Hoof_H_R")};
    const double Impacts[]={.25,.75,0.,.5};
    const auto& Ref=Steps->Body->GetRefSkeleton();
    BoneLeg.Init(-1,Ref.GetNum());
    Cycle=0.;
    Still=0.;
    for(int32 K=0;K<4;++K)
    {
        auto& Foot=Feet[K];
        Foot.Placed=Foot.Planned=Foot.Swing=Foot.Loaded=false;
        Foot.StanceLength=0.;
        Foot.ReleaseOffset=FVector::ZeroVector;
        Foot.Impact=Impacts[K];
        Foot.Toe=Mesh->GetBoneIndex(Toes[K]);
        int32 Index=Foot.Toe;
        for(int32 J=3;J>=0;--J)
        {
            if(Index<=0) return false;
            Foot.Joint[J]=Index=Ref.GetParentIndex(Index);
        }
        if(Index<=0) return false;
        BoneLeg[Foot.Toe]=K;
        for(int32 J:Foot.Joint) BoneLeg[J]=K;

        // Keep the roll and lift of the original rig. Only the footprint
        // and its heading come from the street.
        const auto* Samples=Steps->Samples.GetData();
        Foot.Rest=BayJoint(Samples,Ref,Foot.Toe).GetLocation();
        Foot.Roll.Reset(Steps->WalkFrames);
        const int32 Middle=FMath::RoundToInt((Foot.Impact+LiftOff*.5)*Steps->WalkFrames)%Steps->WalkFrames;
        for(int32 I=0;I<Steps->WalkFrames;++I)
        {
            const auto Shoe=BayJoint(Samples+(Steps->IdleFrames+I)*Ref.GetNum(),Ref,Foot.Toe);
            if(I==Middle) Foot.Mid=Shoe.GetLocation();
            Foot.Roll.Emplace(FMath::Max(0.,Shoe.GetLocation().Z),Shoe.Rotator().Pitch);
        }
    }
    return true;
}

FTransform AWyndHorse::PlaceHoof(const FTransform& Frame,FVector Offset) const
{
    FVector Toe=Frame.TransformPosition(Offset);
    const FVector Forward=Frame.GetRotation().GetForwardVector().GetSafeNormal2D();
    const FVector Side=(FVector::UpVector^Forward)*.046;
    // Find a tread that takes the whole 19 cm sole, including the width
    // of the hoof when walking across a riser. Prefer the nearest fit.
    const double Half=.034+.095*FMath::Abs(Forward|UpStreet)+.066*FMath::Abs(Forward|Across);
    double Best=1.e6,Shift=0.;
    for(int32 J=0;J<=16;++J)
    {
        const double D=.02*((J+1)/2)*(J%2?1.:-1.);
        const FVector Mid=Toe+UpStreet*D-Forward*.095;
        const double A=Stone(Mid-UpStreet*Half),B=Stone(Mid+UpStreet*Half),H=Stone(Mid);
        const double Range=FMath::Max3(A,B,H)-FMath::Min3(A,B,H);
        const double Cost=FMath::Abs(D)+4.*FMath::Max(0.,Range-.021);
        if(Cost>=Best) continue;
        Best=Cost;
        Shift=D;
        if(Cost==FMath::Abs(D)) break;
    }
    Toe+=UpStreet*Shift;
    auto High=[&](FVector P){return FMath::Max3(Stone(P),Stone(P+Side),Stone(P-Side));};
    const double Front=High(Toe);
    const double Back=High(Toe-Forward*.18);
    const double Difference=FMath::Clamp(Front-Back,-.009,.009);
    const double Pitch=FMath::Atan2(Difference,.18);
    Toe.Z=FMath::Max3(Front,High(Toe-Forward*.09)+.5*Difference,Back+Difference)+.001;
    return FTransform(FRotator(FMath::RadiansToDegrees(Pitch),Forward.Rotation().Yaw,0.),Toe);
}

FTransform AWyndHorse::StepHoof(FFoot& Foot,const FTransform& Frame)
{
    if(!Foot.Placed)
    {
        Foot.Plant=PlaceHoof(Frame,Foot.Rest);
        Foot.Placed=true;
    }
    const double Phase=FMath::Fmod(Cycle+1.-Foot.Impact,1.);
    if(Foot.Swing && Phase<LiftOff)
    {
        Foot.Plant=Foot.Land;
        Foot.Planned=false;
    }
    // Commit before breakover. If the last step is already short enough,
    // the heel stays down instead of tipping up and snapping back flat.
    if(Phase>=.5 && Phase-PhaseStep<=.5+UE_DOUBLE_SMALL_NUMBER && PhaseStep>0. && Still<1.3)
    {
        // Aim for the middle of the next stance, shortening the last
        // step before a stop. Never chase the body once the foot lands.
        const double Lead=FMath::Lerp(.62,1.,Survey::Fade(0.,.64,Speed));
        double Ahead=Still>0.?0.:(1.-Phase+.5*LiftOff)*Stride*Lead;
        if(!Saddle && Turn==0.)
        {
            const double Left=FMath::Max(0.,Direction*(Goal-Along));
            const double Slope=Along<0.?LowerGrade:Along>Length?UpperGrade:LandingGrade;
            Ahead=FMath::Min(Left,Ahead/FMath::Sqrt(1.+Slope*Slope));
        }
        const double Reach=Survey::Fade(.02,.5,Ahead);
        FTransform Next;
        if(Saddle)
        {
            const double Time=(1.-Phase+.5*LiftOff)*Stride/FMath::Max(Speed,.9);
            const double Angle=FMath::DegreesToRadians(YawRate)*Time;
            const FQuat HalfTurn(FVector::UpVector,Angle*.5);
            Next=FTransform(HalfTurn*HalfTurn*Frame.GetRotation(),Frame.GetLocation()+
                HalfTurn.RotateVector(Frame.GetRotation().GetForwardVector())*(Backing?-Ahead:Ahead));
        }
        else Next=StreetFrame(Ahead);
        Foot.Land=PlaceHoof(Next,FMath::Lerp(Foot.Rest,Foot.Mid,Reach));
        // Gather a trailing foot at rest, then leave all four quiet.
        Foot.Planned=FVector::Dist2D(Foot.Plant.GetLocation(),Foot.Land.GetLocation())>.18 ||
            Foot.Plant.GetRotation().AngularDistance(Foot.Land.GetRotation())>.25;
    }
    Foot.Swing=Foot.Planned && Phase>=LiftOff;
    if(!Foot.Planned) return Foot.Plant.GetRelativeTransform(Frame);

    FTransform Shoe=Foot.Plant;
    const double Sample=Cycle*Steps->WalkFrames;
    const int32 I=FMath::FloorToInt(Sample);
    const FVector2D Roll=FMath::Lerp(Foot.Roll[I],Foot.Roll[(I+1)%Foot.Roll.Num()],Sample-I);
    const FVector A=Foot.Plant.GetLocation(),B=Foot.Land.GetLocation();
    const double Scale=FMath::Clamp(FVector::Dist2D(A,B)/.95,.4,1.);
    if(Foot.Swing)
    {
        const double T=(Phase-LiftOff)/(1.-LiftOff);
        // Lift before an upward riser and delay the descent until the
        // heel has cleared the edge. Turn the hoof only in the air.
        const double Up=Survey::Fade(.03,.13,B.Z-A.Z);
        const double Down=Survey::Fade(.03,.13,A.Z-B.Z);
        const double Ease=Survey::Fade(.13*Up,1.-.13*Down,T);
        const double Rise=Survey::Fade(.39*Down,1.-.39*Up,T);
        const double Arc=FMath::Sin(UE_DOUBLE_PI*T);
        FVector P=FMath::Lerp(A,B,Ease);
        P+=Frame.GetRotation().GetRightVector()*(FMath::Sign(Foot.Mid.Y)*.019*Arc*Arc);
        P.Z=FMath::Lerp(A.Z,B.Z,Rise)+Roll.X*Scale+.058*(Up+Down)*Arc*Arc;
        Shoe.SetLocation(P);
        Shoe.SetRotation(FQuat::Slerp(Foot.Plant.GetRotation(),Foot.Land.GetRotation(),Ease));
    }
    Shoe.SetRotation(Shoe.GetRotation()*FRotator(Roll.Y*Scale,0.,0.).Quaternion());
    return Shoe.GetRelativeTransform(Frame);
}

namespace
{
    // Intersect the two link lengths in the animal's bending plane.
    FVector FoldLeg(FVector A,FVector B,double Upper,double Lower,FVector Pole)
    {
        const double Span=FMath::Max(.001,FVector::Dist(A,B));
        const FVector Axis=(B-A)/Span;
        const FVector Out=(Pole-Axis*(Pole|Axis)).GetSafeNormal();
        const double X=(Upper*Upper-Lower*Lower+Span*Span)/(2.*Span);
        return A+Axis*X+Out*FMath::Sqrt(FMath::Max(0.,Upper*Upper-X*X));
    }
}

void AWyndHorse::FitHooves(const FTransform& Frame,double Dt)
{
    auto& Bones=Mesh->BoneSpaceTransforms;
    const auto& Ref=Steps->Body->GetRefSkeleton();
    struct FLeg
    {
        FTransform Parent,Joint[4],Fetlock;
        double Link[3];
        double Fit=1.;
    } Legs[4];
    double Drop=0.;
    for(int32 K=0;K<4;++K)
    {
        auto& Foot=Feet[K];
        auto& Leg=Legs[K];
        Leg.Parent=BayJoint(Bones.GetData(),Ref,Ref.GetParentIndex(Foot.Joint[0]));
        FTransform Parent=Leg.Parent;
        for(int32 J=0;J<4;++J)
        {
            FTransform Local=Bones[Foot.Joint[J]];
            Local.ScaleTranslation(1./Survey::WorldScale);
            if(J) Leg.Link[J-1]=Local.GetLocation().Size();
            Leg.Joint[J]=Parent=Local*Parent;
        }
        // Preserve the authored flex between hoof and fetlock.
        FTransform Pastern=Bones[Foot.Toe];
        Pastern.ScaleTranslation(1./Survey::WorldScale);
        if(Saddle && (RunWeight>=.5 || Air>0.))
        {
            // Catch the toe at the animated touchdown, after the torso
            // and blade have moved. Trace only once for each new stance.
            const FTransform Shoe=Pastern*Leg.Joint[3];
            const FTransform World=Shoe*Frame;
            if(Air>0.)
            {
                Foot.Loaded=false;
                Foot.ReleaseOffset=FVector::ZeroVector;
                Leg.Fit=0.;
                continue;
            }
            if(Foot.Support>=1.)
            {
                Foot.Loaded=false;
                // Carry the correction through breakover, easing it away
                // as the leg folds. Keep the swinging toe above the grade.
                const double Swing=Foot.Support-1.;
                FVector Offset=Foot.ReleaseOffset*(1.-Survey::Fade(0.,.32,Swing));
                Offset.Z=FMath::Max(Offset.Z,.026*FMath::Sin(UE_DOUBLE_PI*Swing)-Shoe.GetLocation().Z);
                Leg.Fit=Survey::Fade(0.,.01,Offset.Size());
                Leg.Fetlock=Leg.Joint[3];
                Leg.Fetlock.AddToTranslation(Offset);
                continue;
            }
            if(!Foot.Loaded)
            {
                FVector P=World.GetLocation();
                P.Z=RidingFloor(P)+.005;
                Foot.Plant=FTransform(Frame.GetRotation(),P);
                Foot.Loaded=true;
            }
            FTransform Ground=Foot.Plant.GetRelativeTransform(Frame);
            Foot.ReleaseOffset=Ground.GetLocation()-Shoe.GetLocation();
            const double Roll=Survey::Fade(.69,1.,Foot.Support)*Shoe.Rotator().Pitch;
            Ground.SetRotation(Ground.GetRotation()*FRotator(Roll,0.,0.).Quaternion());
            Leg.Fetlock=Pastern.Inverse()*Ground;
        }
        else
        {
            Foot.Loaded=false;
            Foot.StanceLength=0.;
            Leg.Fetlock=Pastern.Inverse()*StepHoof(Foot,Frame);
        }
        const FVector D=Leg.Joint[0].GetLocation()-Leg.Fetlock.GetLocation();
        const double Reach=Leg.Link[0]+Leg.Link[1]+Leg.Link[2]-.004;
        Drop=FMath::Max(Drop,D.Z-FMath::Sqrt(FMath::Max(0.,Reach*Reach-D.SizeSquared2D())));
    }

    // Share the load over the body when reaching down a stair. Recover
    // more slowly than the initial compression as the weight comes off.
    const double Load=FMath::Min(.065,FMath::Max(Drop,Compression*FMath::Exp(-6.*Dt)));
    Compression=Saddle?FMath::FInterpConstantTo(Compression,Load,Dt,.42):Load;
    const FVector Sink(0.,0.,-Compression);
    Bones[0].AddToTranslation(Sink*Survey::WorldScale);
    for(int32 K=0;K<4;++K)
    {
        const auto& Leg=Legs[K];
        if(Leg.Fit<=0.) continue;
        const auto& Link=Leg.Link;
        const FVector D=Leg.Fetlock.GetLocation();
        FVector A=Leg.Joint[0].GetLocation()+Sink;
        // Allow the shoulder blade to advance if a planted hoof is
        // still beyond reach. Never stretch the long bones.
        A=D+(A-D).GetClampedToMaxSize(Link[0]+Link[1]+Link[2]-.002);
        const double Span=FVector::Dist(A,D);
        // Keep the animated elbow-to-fetlock distance where both
        // triangles permit it, so the knee and hock still fold in swing.
        const double Diagonal=FMath::Clamp(
            FVector::Dist(Leg.Joint[1].GetLocation(),Leg.Joint[3].GetLocation()),
            FMath::Max(FMath::Abs(Link[1]-Link[2]),FMath::Abs(Span-Link[0]))+.0005,
            FMath::Min(Link[1]+Link[2],Span+Link[0])-.0005);
        const FVector Pole=K<2?-FVector::ForwardVector:FVector::ForwardVector;
        const FVector B=FoldLeg(A,D,Link[0],Diagonal,Pole);
        const FVector C=FoldLeg(B,D,Link[1],Link[2],-Pole);
        const FVector Solved[]={A,B,C,D};
        FTransform Parent=Leg.Parent;
        Parent.AddToTranslation(Sink);
        for(int32 J=0;J<4;++J)
        {
            FQuat Rot=Leg.Fetlock.GetRotation();
            if(J<3)
            {
                const FVector Old=Leg.Joint[J+1].GetLocation()-Leg.Joint[J].GetLocation();
                Rot=FQuat::FindBetweenVectors(Old,Solved[J+1]-Solved[J])*Leg.Joint[J].GetRotation();
            }
            const FTransform Joint(Rot,Solved[J]);
            auto& Local=Bones[Feet[K].Joint[J]];
            FTransform JointGoal=Joint.GetRelativeTransform(Parent);
            JointGoal.ScaleTranslation(Survey::WorldScale);
            Local.BlendWith(JointGoal,Leg.Fit);
            Parent=Joint;
        }
    }
}
