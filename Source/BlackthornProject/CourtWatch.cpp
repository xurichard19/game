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
    constexpr double Rad=UE_DOUBLE_PI/180.;
    FQuat YawQ(double Angle) { return FQuat(FVector::UpVector,Angle*Rad); }
    double Ease(double T) { return FMath::SmoothStep(0.,1.,T); }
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
    if(!Data || !Data->Body || Data->IdleFrames<2 ||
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
    Watch->Spine=Mesh->GetBoneIndex(TEXT("Spine"));
    Watch->Chest=Mesh->GetBoneIndex(TEXT("Chest"));
    Watch->Head=Mesh->GetBoneIndex(TEXT("Head"));
    Watch->Neck=Mesh->GetBoneIndex(TEXT("Neck"));
    Watch->Apron=Mesh->GetBoneIndex(TEXT("Apron"));
    for(int I=0;I<2;++I)
    {
        auto Bone=[&](const TCHAR* Stem){return Mesh->GetBoneIndex(FName(*(FString(Stem)+(I?TEXT("L"):TEXT("R")))));};
        Watch->Eyes[I]=Bone(TEXT("Eye"));
        Watch->Legs[I]={Bone(TEXT("Hip")),Bone(TEXT("Knee")),Bone(TEXT("Ankle")),4.};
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

// A short pivot, one boot at a time. The foot on the outside opens first.
// Keep a continuous angle through the point directly behind his back.
void UCourtWatch::Turn(double Bearing,double Dt)
{
    const double Gap=FMath::UnwindDegrees(Bearing-Facing);
    if(Step>=1. && FMath::Abs(Gap)>39.)
    {
        From=Facing;
        To=From+FMath::Clamp(Gap,-58.,58.);
        Lead=Gap>0.?1:0;
        Step=0.;
        ++Turns;
    }
    if(Step<1.)
    {
        Step=FMath::Min(1.,Step+Dt/.49);
        Facing=FMath::Lerp(From,To,Ease(Step));
        Legs[Lead].Yaw=FMath::Lerp(From,To,Ease(Step*2.));
        Legs[1-Lead].Yaw=FMath::Lerp(From,To,Ease(Step*2.-1.));
    }
}

// Two-link solve to a fixed ankle. Bend the knee along the turning toe,
// then cancel the chain rotation so a planted sole remains flush.
void UCourtWatch::Plant(const FLeg& L,double Lift)
{
    auto& Pose=Body->BoneSpaceTransforms;
    const FTransform Parent=Joint(Idle->Body->GetRefSkeleton().GetParentIndex(L.Hip));
    const FVector A=Parent.TransformPosition(Pose[L.Hip].GetLocation());
    const FVector AB=Pose[L.Knee].GetLocation();
    const FVector BC=Pose[L.Ankle].GetLocation();
    const FQuat Foot=YawQ(L.Yaw);
    const auto& Ref=Idle->Body->GetRefSkeleton();
    const FVector C=Foot.RotateVector(Pose[L.Hip].GetLocation()+AB+BC+
        Ref.GetRefBonePose()[Ref.GetParentIndex(L.Hip)].GetLocation())+FVector(0.,0.,Lift);
    const FVector D=C-A;
    const double Dist=FMath::Max(.01,D.Size());
    const FVector Axis=D/Dist;
    const double X=(AB.SizeSquared()-BC.SizeSquared()+Dist*Dist)/(2.*Dist);
    const double Height=FMath::Sqrt(FMath::Max(0.,AB.SizeSquared()-X*X));
    const FVector Forward=YawQ((Facing+L.Yaw)*.5).RotateVector({0.,-1.,0.});
    const FVector B=A+Axis*X+FVector::VectorPlaneProject(Forward,Axis).GetSafeNormal()*Height;
    const FQuat Thigh=FQuat::FindBetweenNormals(AB.GetSafeNormal(),(B-A).GetSafeNormal());
    const FQuat Shin=FQuat::FindBetweenNormals(BC.GetSafeNormal(),(C-B).GetSafeNormal());
    Pose[L.Hip].SetRotation(Parent.GetRotation().Inverse()*Thigh);
    Pose[L.Knee].SetRotation(Thigh.Inverse()*Shin);
    Pose[L.Ankle].SetRotation(Shin.Inverse()*Foot);
    Pose[L.Ankle].SetTranslation(Shin.UnrotateVector(C-B));
}

void UCourtWatch::TickComponent(float DeltaTime,ELevelTick Type,FActorComponentTickFunction* Tick)
{
    Super::TickComponent(DeltaTime,Type,Tick);
    if(GetOwner()->IsHidden()) return;
    auto* Player=GetWorld()->GetFirstPlayerController();
    if(!Player) return;
    FVector Eye;
    FRotator View;
    Player->GetPlayerViewPoint(Eye,View);
    const FVector Target=Body->GetComponentTransform().InverseTransformPosition(Eye);
    const double Dt=FMath::Min(.075,double(DeltaTime));
    const bool Sees=Target.Y> -785. || (Target.Y> -1640. && FMath::Abs(Target.X-62.)<165.);
    const double Bearing=Sees?FMath::Atan2(Target.X,-Target.Y)/Rad:4.;
    Turn(Bearing,Dt);
    Time+=Dt;
    auto& Pose=Body->BoneSpaceTransforms;
    const double Frame=FMath::Fmod(Time*30.,double(Idle->IdleFrames));
    const int I=int(Frame),J=(I+1)%Idle->IdleFrames;
    for(int K=0;K<Pose.Num();++K)
        Pose[K].Blend(Idle->Samples[I*Pose.Num()+K],Idle->Samples[J*Pose.Num()+K],Frame-I);
    Pose[0].SetRotation(YawQ(Facing));
    // Close the turn with the shoulders before the feet catch up. Limit
    // neck travel and let the eyes finish the last few degrees of aim.
    const double Gap=FMath::UnwindDegrees(Bearing-Facing);
    Torso=Approach(Torso,FMath::Clamp(.42*Gap,-24.,24.),6.8,Dt);
    Look=Approach(Look,FMath::Clamp(.85*(Gap-Torso),-46.,46.),10.,Dt);
    auto Add=[&](int Index,FQuat Change)
    {
        Pose[Index].SetRotation((Pose[Index].GetRotation()*Change).GetNormalized());
    };
    Add(Spine,YawQ(.44*Torso));
    Add(Chest,YawQ(.56*Torso));
    double Lift[2];
    for(int L=0;L<2;++L)
    {
        const double Rise=FMath::Clamp(Step*2.-(L==Lead?0.:1.),0.,1.);
        Lift[L]=FMath::Square(FMath::Sin(Rise*UE_DOUBLE_PI));
        Plant(Legs[L],3.6*Lift[L]);
    }
    // Let the hanging leather swing clear of a rising knee. Contact shadows
    // follow the planted soles, fading as each boot leaves the boards.
    const double Flare=6.7+7.*FMath::Sin(Step*UE_DOUBLE_PI)+6.4*(Lift[0]+Lift[1]);
    Add(Apron,YawQ(-.06*Torso)*FQuat(FVector::ForwardVector,-Flare*Rad));
    Floor->SetVectorParameterValue(TEXT("Soles"),FLinearColor(Legs[0].Yaw*Rad,Legs[1].Yaw*Rad,Lift[0],Lift[1]));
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
        const double Horizontal=FMath::Clamp(FMath::Atan2(Ray.X,-Ray.Y)/Rad,-23.,23.);
        const double Vertical=FMath::Clamp(-Ray.Rotation().Pitch,-16.,18.);
        // Account for the small inward cant of each iris in the portrait.
        const double Bias=L==0?1.12:-1.12;
        const FQuat Gaze=Sees?YawQ(Horizontal-Bias)*FQuat(FVector::ForwardVector,(Vertical+.38)*Rad):FQuat::Identity;
        EyeTurn[L]=FQuat::Slerp(EyeTurn[L],Gaze,1.-FMath::Exp(-35.*Dt)).GetNormalized();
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
        UE_LOG(LogTemp,Display,TEXT("KEEP_GAZE time=%.2f feet=%.1f turns=%d neck=%.2f nod=%.2f eye=%.2f error=%.2f"),
            Time,Facing,Turns,Look,Nod,EyeTurn[0].Rotator().Yaw,Worst);
}
