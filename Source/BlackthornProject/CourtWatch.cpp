#include "CourtWatch.h"
#include "FigureSteps.h"
#include "Survey.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/CommandLine.h"

namespace
{
    // Zero-based samples from HeadsmanRig.blink in the 30 Hz standing loop.
    constexpr int BlinkStart=52;
    constexpr int BlinkLength=9;
    constexpr double Rad=UE_DOUBLE_PI/180.;
    FQuat YawQ(double Angle) { return FQuat(FVector::UpVector,Angle*Rad); }
    constexpr double StrideSeconds=1.06;
    constexpr double MaxTurn=52.;
    double Approach(double Old,double Goal,double Rate,double Dt)
    {
        return Old+(Goal-Old)*(1.-FMath::Exp(-Rate*Dt));
    }
}

UCourtWatch::UCourtWatch()
{
    PrimaryComponentTick.bCanEverTick=true;
    PrimaryComponentTick.TickGroup=TG_PostUpdateWork;
}

void UCourtWatch::Station(AActor* Wing,FVector Feet,UMaterialInterface* Finish,UMaterialInstanceDynamic* Deck)
{
    auto* Data=LoadObject<UFigureSteps>(nullptr,TEXT("/Game/Figures/ValeHeadsman_Steps.ValeHeadsman_Steps"));
    if(!Data || !Data->Body || Data->IdleFrames<=BlinkStart+BlinkLength ||
       Data->Samples.Num()!=Data->Body->GetRefSkeleton().GetNum()*Data->IdleFrames)
    {
        UE_LOG(LogTemp,Error,TEXT("BLACKTHORN_MISSING ValeHeadsman rig"));
        return;
    }
    auto* Watch=NewObject<UCourtWatch>(Wing);
    Watch->Idle=Data;
    Watch->Floor=Deck;
    Watch->Review=FParse::Param(FCommandLine::Get(),TEXT("GuardStudy")) ||
                  FParse::Param(FCommandLine::Get(),TEXT("Valekeep"));
    auto* Mesh=NewObject<UPoseableMeshComponent>(Wing);
    Watch->Body=Mesh;
    Mesh->SetupAttachment(Wing->GetRootComponent());
    Mesh->SetRelativeLocation(Feet*Survey::WorldScale);
    Mesh->SetRelativeScale3D(FVector(Stature));
    Mesh->SetMobility(EComponentMobility::Movable);
    Mesh->SetCanEverAffectNavigation(false);
    Mesh->SetGenerateOverlapEvents(false);
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Mesh->SetSkinnedAssetAndUpdate(Data->Body);
    Mesh->SetMaterial(0,Finish);
    Mesh->SetBoundsScale(1.45f);
    Mesh->SetCastContactShadow(true);
    Mesh->SetLightingChannels(true,true,false);
    Mesh->RegisterComponent();
    Mesh->SetComponentTickEnabled(false);
    // Low, reflected sky on the wet eyes. Keep the bounce off the apron,
    // stonework and fog. The light follows the hood, never the camera.
    auto* Light=NewObject<UPointLightComponent>(Wing);
    Watch->Catchlight=Light;
    Light->SetMobility(EComponentMobility::Movable);
    Light->SetLightingChannels(false,true,false);
    Light->SetIntensityUnits(ELightUnits::Lumens);
    Light->SetIntensity(1.26f);
    Light->SetLightColor({.78f,.88f,1.f});
    Light->SetAttenuationRadius(57.f);
    Light->SetVolumetricScatteringIntensity(0.f);
    Light->SetSourceRadius(4.f);
    Light->SetCastShadows(false);
    Light->RegisterComponent();
    Watch->Pelvis=Mesh->GetBoneIndex(TEXT("Pelvis"));
    Watch->Spine=Mesh->GetBoneIndex(TEXT("Spine"));
    Watch->Chest=Mesh->GetBoneIndex(TEXT("Chest"));
    Watch->Head=Mesh->GetBoneIndex(TEXT("Head"));
    Watch->Neck=Mesh->GetBoneIndex(TEXT("Neck"));
    Watch->Apron=Mesh->GetBoneIndex(TEXT("Apron"));
    for(int I=0;I<2;++I)
    {
        auto Bone=[&](const TCHAR* Stem){return Mesh->GetBoneIndex(FName(*(FString(Stem)+(I?TEXT("L"):TEXT("R")))));};
        Watch->Eyes[I]=Bone(TEXT("Eye"));
        Watch->Lids[2*I]=Bone(TEXT("UpperLid"));
        Watch->Lids[2*I+1]=Bone(TEXT("LowerLid"));
        Watch->Legs[I]={Bone(TEXT("Hip")),Bone(TEXT("Knee")),Bone(TEXT("Ankle")),4.};
        Watch->Arms[I]={Bone(TEXT("Shoulder")),Bone(TEXT("Elbow")),Bone(TEXT("Hand"))};
        const auto& Arm=Watch->Arms[I];
        if(Arm.Shoulder==INDEX_NONE || Arm.Elbow==INDEX_NONE || Arm.Hand==INDEX_NONE)
        {
            UE_LOG(LogTemp,Error,TEXT("BLACKTHORN_MISSING ValeHeadsman arm chain"));
            return;
        }
    }
    for(int32 Lid:Watch->Lids)
        if(Lid==INDEX_NONE)
        {
            UE_LOG(LogTemp,Error,TEXT("BLACKTHORN_MISSING ValeHeadsman eyelids"));
            return;
        }
    UE_LOG(LogTemp,Display,TEXT("KEEP_WATCH bones=%d idle=%d"),Mesh->BoneSpaceTransforms.Num(),Data->IdleFrames);
    Watch->RegisterComponent();
}

FTransform UCourtWatch::Joint(int32 Index) const
{
    const auto& Ref=Idle->Body->GetRefSkeleton();
    const auto& Pose=Body->GetBoneSpaceTransforms();
    FTransform T=Pose[Index];
    while((Index=Ref.GetParentIndex(Index))!=INDEX_NONE) T*=Pose[Index];
    return T;
}

// Play the authored lid gesture independently of the breathing loop and
// the eye pivots. Looking around never interrupts a blink or restarts it.
void UCourtWatch::AnimateLids()
{
    const double Frame=(Time-NextBlink)*30.;
    if(Frame>=BlinkLength)
    {
        if(Review) UE_LOG(LogTemp,Display,TEXT("KEEP_BLINK start=%.3f closed=%.3f"),NextBlink,NextBlink+.1);
        NextBlink+=BlinkTiming.FRandRange(3.35f,5.95f);
    }
    const double Gesture=Frame>=0. && Frame<BlinkLength?Frame:0.;
    const int A=BlinkStart+int(Gesture);
    const double Blend=Gesture-int(Gesture);
    auto& Pose=Body->BoneSpaceTransforms;
    for(int32 Lid:Lids)
        Pose[Lid].Blend(Idle->Samples[A*Pose.Num()+Lid],Idle->Samples[(A+1)*Pose.Num()+Lid],Blend);
}

// Commit only to the current pair of steps. With both soles down, sample
// the shortest route again. Someone running past his back can overtake him.
void UCourtWatch::Turn(double Bearing,double Dt)
{
    if(Step>=1.)
    {
        const double Gap=FMath::UnwindDegrees(Bearing-Facing);
        // Let a fast target clear the blind spot before choosing a side.
        Ready=FMath::Abs(Gap)>39.?Ready+Dt:0.;
        if(Ready<(FMath::Abs(Gap)>165.?.18:.08)) return;
        Ready=0.;
        From=Facing;
        To=From+FMath::Clamp(Gap,-MaxTurn,MaxTurn);
        Lead=Gap>0.?1:0;
        Step=0.;
        ++Turns;
        if(Review) UE_LOG(LogTemp,Display,TEXT("KEEP_PIVOT time=%.3f start=%.2f target=%.2f delta=%.2f"),Time,From,Bearing,To-From);
    }
    Step=FMath::Min(1.,Step+Dt/StrideSeconds);
    auto Phase=[this](double Start,double End){ return FMath::SmoothStep(Start,End,Step); };
    auto Swing=[&](FLeg& Leg,double Start,double End)
    {
        const double T=FMath::Clamp((Step-Start)/(End-Start),0.,1.);
        Leg.Lift=FMath::Square(FMath::Sin(T*UE_DOUBLE_PI));
        Leg.Yaw=FMath::Lerp(From,To,Phase(Start,End));
    };
    Swing(Legs[Lead],.14,.46);
    Swing(Legs[1-Lead],.57,.89);
    const double Midpoint=.5*(Legs[0].Yaw+Legs[1].Yaw);
    Facing=FMath::Lerp(Midpoint,FMath::Lerp(From,To,Phase(.10,.93)),.30);

    // Load the supporting leg, transfer through double support, then settle.
    // Compress slightly on each landing and rise as the other foot clears.
    Shift=(Lead?5.4:-5.4)*(2.*Phase(.29,.70)-Phase(0.,.21)-Phase(.74,1.));
    const double Land=Phase(.40,.48)-Phase(.48,.59)+Phase(.82,.90)-Phase(.90,.99);
    Drop=1.4*(Phase(0.,.14)-Phase(.89,1.))+.65*Land-.5*(Legs[0].Lift+Legs[1].Lift);
}

// Two-link solve to a fixed ankle. Bend the knee along the turning toe,
// then cancel the chain rotation so a planted sole remains flush.
void UCourtWatch::Plant(const FLeg& L,bool Leading)
{
    auto& Pose=Body->BoneSpaceTransforms;
    const FTransform Parent=Joint(Idle->Body->GetRefSkeleton().GetParentIndex(L.Hip));
    const FVector A=Parent.TransformPosition(Pose[L.Hip].GetLocation());
    const FVector AB=Pose[L.Knee].GetLocation();
    const FVector BC=Pose[L.Ankle].GetLocation();
    const FQuat Heading=YawQ(L.Yaw);
    // The opening foot steps back toe-low. The following heel lands first.
    const FQuat Foot=Heading*FQuat(FVector::ForwardVector,(Leading?4.:-4.)*L.Lift*Rad);
    const auto& Ref=Idle->Body->GetRefSkeleton();
    const FVector C=Heading.RotateVector(Pose[L.Hip].GetLocation()+AB+BC+
        Ref.GetRefBonePose()[Ref.GetParentIndex(L.Hip)].GetLocation())+FVector(0.,0.,4.2*L.Lift);
    const FVector D=C-A;
    const double Dist=FMath::Max(.01,D.Size());
    const FVector Axis=D/Dist;
    const double X=(AB.SizeSquared()-BC.SizeSquared()+Dist*Dist)/(2.*Dist);
    const double Height=FMath::Sqrt(FMath::Max(0.,AB.SizeSquared()-X*X));
    // The pelvis and each foot have continuous yaw, even across +/-180.
    // Carry their shared heading through the whole leg. A shortest swing
    // from the bind pose alone loses twist and folds the boot in on itself.
    const FQuat LegFrame=YawQ((Facing+L.Yaw)*.5);
    const FVector Pole=FVector::VectorPlaneProject(AB,(AB+BC).GetSafeNormal()).GetSafeNormal();
    const FVector Forward=LegFrame.RotateVector(Pole);
    const FVector B=A+Axis*X+FVector::VectorPlaneProject(Forward,Axis).GetSafeNormal()*Height;
    auto Align=[&LegFrame](const FVector& Rest,const FVector& Solved)
    {
        const FVector Local=LegFrame.UnrotateVector(Solved);
        return LegFrame*FQuat::FindBetweenNormals(Rest.GetSafeNormal(),Local.GetSafeNormal());
    };
    const FQuat Thigh=Align(AB,B-A);
    const FQuat Shin=Align(BC,C-B);
    Pose[L.Hip].SetRotation(Parent.GetRotation().Inverse()*Thigh);
    Pose[L.Knee].SetRotation(Thigh.Inverse()*Shin);
    Pose[L.Ankle].SetRotation(Shin.Inverse()*Foot);
    Pose[L.Ankle].SetTranslation(Shin.UnrotateVector(C-B));
    if(Review)
    {
        // A correctly placed ankle can still be twisted inside the boot.
        const double Hip=Pose[L.Hip].GetRotation().AngularDistance(FQuat::Identity)/Rad;
        const double Ankle=Pose[L.Ankle].GetRotation().AngularDistance(FQuat::Identity)/Rad;
        const double Miss=FVector::Dist(Joint(L.Ankle).GetTranslation(),C);
        if(Hip>50. || Ankle>50. || Miss>.01)
            UE_LOG(LogTemp,Error,TEXT("KEEP_STANCE FAIL facing=%.1f hip=%.2f ankle=%.2f missCm=%.4f"),Facing,Hip,Ankle,Miss);
    }
}

double UCourtWatch::FSway::Follow(double Target,double Dt,float Frequency,float Damping)
{
    FMath::SpringDamper(Position,Velocity,Target,0.,float(Dt),Frequency,Damping);
    return FMath::Clamp(Position,-1.,1.);
}

void UCourtWatch::SwayArms(double ChestDelta,double Dt)
{
    // Follow actual chest motion and alternating footfalls. All angles here
    // are continuous, including when the player moves across the rear seam.
    const double Rate=FMath::Clamp(ChestDelta/FMath::Max(.001,Dt)/78.,-1.,1.);
    const double Stride=Legs[1].Lift-Legs[0].Lift;
    const double Shoulder=ShoulderLag.Follow(.62*Rate+.84*Stride,Dt,3.2f,.76f);
    const double Elbow=ElbowLag.Follow(Shoulder,Dt,2.8f,.71f);
    const double Hand=HandLag.Follow(.64*Elbow+.36*Rate,Dt,1.85f,.54f);
    const double Load=Shift/5.4;
    const double Bounce=Drop*.5-Settle.Follow(Drop*.5,Dt,2.25f,.64f);
    auto& Pose=Body->BoneSpaceTransforms;
    auto Bend=[&Pose](int32 Bone,double X,double Y,double Z)
    {
        const FQuat Change=YawQ(Z)*FQuat(FVector::RightVector,Y*Rad)*FQuat(FVector::ForwardVector,X*Rad);
        Pose[Bone].SetRotation((Pose[Bone].GetRotation()*Change).GetNormalized());
    };
    // The open hand counterbalances the step. Keep the loaded arm close,
    // with a slower return at the wrist. Glove and prop share HandR.
    const FArm& Free=Arms[1];
    Bend(Free.Shoulder,-6.4*Shoulder,-1.25*FMath::Abs(Shoulder)-.85*FMath::Abs(Load),0.);
    Bend(Free.Elbow,-3.7*Elbow,0.,-1.25*Elbow);
    Bend(Free.Hand,3.*Elbow,-Load,-2.*Hand);
    const FArm& Held=Arms[0];
    Bend(Held.Shoulder,(Shoulder>0.?.4:2.6)*Shoulder,.40*Shoulder+.75*FMath::Abs(Load),0.);
    Bend(Held.Elbow,(Elbow>0.?.9:1.6)*Elbow,0.,.8*Elbow);
    Bend(Held.Hand,-3.5*Hand,1.3*Load+.92*Bounce,-5.6*Hand);
    if(Review && int(Time*10.)!=int((Time-Dt)*10.))
        UE_LOG(LogTemp,Display,TEXT("KEEP_ARMS time=%.2f swing=%.3f elbow=%.3f wrist=%.3f settle=%.3f"),
            Time,Shoulder,Elbow,Hand,Bounce);
}

void UCourtWatch::DragProp(double Dt,const FVector& Listener)
{
    // Lowest corner of ValeHeadsmanRegalia in HandR bind space (cm).
    // The board tops and the soles share the component's Z=0 plane.
    const FVector Corner(-87.2396,-14.4532,-72.6599);
    constexpr double Deck=.035;
    const double Reach2=Corner.SizeSquared();
    auto OnDeck=[&](const FVector& Hand,const FVector& Direction)
    {
        const double Height=Hand.Z-Deck;
        const double Radius=FMath::Sqrt(FMath::Max(0.,Reach2-Height*Height));
        return Direction.GetSafeNormal2D()*Radius-FVector::UpVector*Height;
    };

    // Anchor in stage space. Static friction holds through a breath. When
    // the chest turns far enough, the contact slides after it, in either
    // direction, even if the player crosses the rear seam mid-step.
    const FArm& Arm=Arms[0];
    const FTransform Shoulder=Joint(Arm.Shoulder);
    const FTransform Grip=Joint(Arm.Hand);
    const FVector Hand=Grip.GetLocation();
    const FVector Natural=Hand+OnDeck(Hand,Grip.TransformVector(Corner));
    const double Goal=FMath::Atan2(Natural.Y,Natural.X)/Rad;
    const double Gap=Grounded?FMath::UnwindDegrees(Goal-TrailYaw):0.;
    const double Lag=Approach(Gap,FMath::Clamp(Gap,-2.4,2.4),8.5,Dt);
    TrailYaw=Goal-FMath::Clamp(Lag,-12.,12.);
    Grounded=true;
    const FVector Contact=YawQ(TrailYaw).RotateVector({101.6,0.,Deck});

    // A small shoulder rotation lets the wrist rise and fall around the
    // fixed contact. Solve the shoulder/wrist/contact triangle without
    // stretching either arm bone or losing the authored bend at the elbow.
    const FVector A=Hand-Shoulder.GetLocation();
    const FVector B=Contact-Shoulder.GetLocation();
    const double Denom=A.Size()*B.Size();
    const double Angle=FMath::Acos(FVector::DotProduct(A,B)/Denom);
    const double Limit=FMath::Acos((A.SizeSquared()+B.SizeSquared()-Reach2)/(2.*Denom));
    const FVector Axis=FVector::CrossProduct(A,B).GetSafeNormal();
    const FQuat Pull(Axis,FMath::Clamp(Angle-Limit,-.75*Rad,6.85*Rad));
    auto& Pose=Body->BoneSpaceTransforms;
    auto Rotate=[&Pose](int32 Bone,const FQuat& Frame,const FQuat& Change)
    {
        const FQuat Rot=Pose[Bone].GetRotation()*Frame.Inverse()*Change*Frame;
        Pose[Bone].SetRotation(Rot.GetNormalized());
    };
    Rotate(Arm.Shoulder,Shoulder.GetRotation(),Pull);

    // If a long stride exhausts the shoulder's travel, slide radially
    // along the boards. The glove and prop still share a single transform.
    const FVector Wrist=Shoulder.GetLocation()+Pull.RotateVector(A);
    const FQuat Frame=Pull*Grip.GetRotation();
    const FVector Target=OnDeck(Wrist,Contact-Wrist);
    Rotate(Arm.Hand,Frame,FQuat::FindBetweenVectors(Frame.RotateVector(Corner),Target));
    const FVector ContactLocal=Joint(Arm.Hand).TransformPosition(Corner);
    const FVector Along=(Wrist-ContactLocal).GetSafeNormal2D();
    const FVector Point=ContactLocal*Stature;
    Floor->SetVectorParameterValue(TEXT("DragPoint"),
        FLinearColor(Point.X/Survey::WorldScale,Point.Y/Survey::WorldScale,Along.X,Along.Y));
    ContactEffects(Point,Listener*Stature,Dt);
    if(Review)
    {
        if(Point.ContainsNaN() || FMath::Abs(ContactLocal.Z-Deck)>.01)
            UE_LOG(LogTemp,Error,TEXT("KEEP_DRAG FAIL time=%.2f height=%.4f"),Time,Point.Z);
        if(int(Time*10.)!=int((Time-Dt)*10.))
            UE_LOG(LogTemp,Display,TEXT("KEEP_DRAG time=%.2f x=%.2f y=%.2f height=%.4f lag=%.2f"),
                Time,Point.X,Point.Y,Point.Z,FMath::UnwindDegrees(Goal-TrailYaw));
    }
}

void UCourtWatch::TickComponent(float DeltaTime,ELevelTick Type,FActorComponentTickFunction* Tick)
{
    Super::TickComponent(DeltaTime,Type,Tick);
    auto* Player=GetWorld()->GetFirstPlayerController();
    if(GetOwner()->IsHidden() || !Player)
    {
        StopScrape();
        HasPoint=false;
        return;
    }
    FVector Eye;
    FRotator View;
    Player->GetPlayerViewPoint(Eye,View);
    const FVector Target=Body->GetComponentTransform().InverseTransformPosition(Eye);
    const double Dt=FMath::Min(.075,double(DeltaTime));
    // The road across the ravine lies above and beyond the deck.
    const FVector Court=Target*Stature;
    const bool Sees=FMath::Abs(Court.Z)<450. && Court.SizeSquared2D()<FMath::Square(1800.) &&
        (Court.Y> -785. || (Court.Y> -1640. && FMath::Abs(Court.X-62.)<165.));
    const double Bearing=Sees?FMath::Atan2(Target.X,-Target.Y)/Rad:4.;
    const double PreviousChest=Facing+Torso;
    Turn(Bearing,Dt);
    Time+=Dt;
    auto& Pose=Body->BoneSpaceTransforms;
    const double Frame=FMath::Fmod(Time*30.,double(Idle->IdleFrames));
    const int I=int(Frame),J=(I+1)%Idle->IdleFrames;
    for(int K=0;K<Pose.Num();++K)
        Pose[K].Blend(Idle->Samples[I*Pose.Num()+K],Idle->Samples[J*Pose.Num()+K],Frame-I);
    AnimateLids();
    Pose[0].SetRotation(YawQ(Facing));
    Pose[Pelvis].AddToTranslation({Shift,0.,-Drop});
    // Close the turn with the shoulders before the feet catch up. Limit
    // neck travel and let the eyes finish the last few degrees of aim.
    double Gap=FMath::UnwindDegrees(Bearing-Facing);
    // Keep looking over the same shoulder while the player straddles the
    // rear seam. Limit the speed of the return glance when they clear it.
    if(FMath::Abs(Gap)>170. && FMath::Abs(Look)>20.)
        Gap=FMath::Sign(Look)*FMath::Abs(Gap);
    auto Follow=[Dt](double Current,double Goal,double Rate,double Speed)
    {
        return FMath::Clamp(Approach(Current,Goal,Rate,Dt),Current-Speed*Dt,Current+Speed*Dt);
    };
    Torso=Follow(Torso,FMath::Clamp(.42*Gap,-24.,24.),5.2,85.);
    Look=Follow(Look,FMath::Clamp(.85*(Gap-Torso),-46.,46.),7.5,155.);
    auto Add=[&](int Index,FQuat Change)
    {
        Pose[Index].SetRotation((Pose[Index].GetRotation()*Change).GetNormalized());
    };
    // The shoulder follows the load. Keep the head upright during the shift.
    const double Lean=.47*Shift*Rad;
    Add(Spine,YawQ(.44*Torso)*FQuat(FVector::RightVector,Lean));
    Add(Chest,YawQ(.56*Torso));
    SwayArms(Facing+Torso-PreviousChest,Dt);
    DragProp(Dt,Target);
    Add(Neck,FQuat(FVector::RightVector,-.82*Lean));
    for(int L=0;L<2;++L) Plant(Legs[L],L==Lead);
    // A small swing keeps the rear hem clear of the forward boot cuff.
    // The idle pose already carries the resting tilt of the leather.
    const double Flare=2.*FMath::Sin(Step*UE_DOUBLE_PI);
    // Let the hem hang between the boots as the waist shifts above it.
    Add(Apron,FQuat(FVector::ForwardVector,-Flare*Rad)*FQuat(FVector::RightVector,Shift/60.));
    Floor->SetVectorParameterValue(TEXT("Soles"),FLinearColor(Legs[0].Yaw*Rad,Legs[1].Yaw*Rad,Legs[0].Lift,Legs[1].Lift));
    const FVector Aim=Target-Joint(Head).GetTranslation()-FVector(0.,0.,9.7);
    const double Pitch=Sees?FMath::Clamp(-.87*Aim.Rotation().Pitch,-22.,32.):4.;
    Nod=Approach(Nod,Pitch,8.4,Dt);
    for(int K:{Neck,Head})
    {
        const double Fraction=K==Neck?.38:.62;
        Add(K,YawQ(Fraction*Look)*FQuat(FVector::ForwardVector,Fraction*Nod*Rad));
    }
    const FTransform Skull=Joint(Head);
    double Worst=0.;
    for(int L=0;L<2;++L)
    {
        const FVector Ray=Skull.InverseTransformPosition(Target)-Pose[Eyes[L]].GetLocation();
        const double Horizontal=FMath::Abs(Gap)>110.?FMath::Sign(Gap)*21.:
            FMath::Clamp(FMath::Atan2(Ray.X,-Ray.Y)/Rad,-23.,23.);
        const double Vertical=FMath::Clamp(-Ray.Rotation().Pitch,-16.,18.);
        // Account for the small inward cant of each iris in the portrait.
        const double Bias=L==0?1.12:-1.12;
        const FQuat Gaze=Sees?YawQ(Horizontal-Bias)*FQuat(FVector::ForwardVector,(Vertical+.38)*Rad):FQuat::Identity;
        const double Travel=EyeTurn[L].AngularDistance(Gaze);
        const double Blend=FMath::Min(1.-FMath::Exp(-35.*Dt),380.*Rad*Dt/FMath::Max(Travel,.001));
        EyeTurn[L]=FQuat::Slerp(EyeTurn[L],Gaze,Blend).GetNormalized();
        Pose[Eyes[L]].SetRotation(EyeTurn[L]);
        if(Review)
        {
            const FVector Front=EyeTurn[L].RotateVector(FVector(L==0?.0196:-.0196,-1.,.0067).GetSafeNormal());
            Worst=FMath::Max(Worst,FMath::Acos(FVector::DotProduct(Front,Ray.GetSafeNormal()))/Rad);
        }
    }
    Catchlight->SetWorldLocation(Body->GetComponentTransform().TransformPosition(Skull.TransformPosition({-14.,-37.,18.})));
    Body->MarkRefreshTransformDirty();
    Body->RefreshBoneTransforms();
    if(Review && Sees && int(Time*10.)!=int((Time-Dt)*10.))
        UE_LOG(LogTemp,Display,TEXT("KEEP_GAZE time=%.2f feet=%.1f turns=%d neck=%.2f nod=%.2f eye=%.2f error=%.2f shift=%.2f drop=%.2f right=%.3f left=%.3f"),
            Time,Facing,Turns,Look,Nod,EyeTurn[0].Rotator().Yaw,Worst,Shift,Drop,Legs[0].Lift,Legs[1].Lift);
}
