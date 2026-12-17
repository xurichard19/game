#include "WyndPhysician.h"
#include "FigureFooting.h"
#include "FigureSteps.h"
#include "Survey.h"
#include "Components/CapsuleComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"

UWyndPhysician::UWyndPhysician()
{
    PrimaryComponentTick.bCanEverTick=true;
    PrimaryComponentTick.TickGroup=TG_PostUpdateWork;
}

void UWyndPhysician::Station(AActor* Owner,const TMap<FName,TArray<FTransform>>& Models)
{
    auto* Clip=LoadObject<UFigureSteps>(nullptr,TEXT("/Game/Figures/ValePhysician_Steps.ValePhysician_Steps"));
    if(!Clip || !Clip->Body || Clip->IdleFrames<2 ||
       Clip->Samples.Num()!=Clip->IdleFrames*Clip->Body->GetRefSkeleton().GetNum() ||
       Clip->Body->GetRefSkeleton().FindBoneIndex(TEXT("Head"))==INDEX_NONE)
    {
        UE_LOG(LogTemp,Error,TEXT("BLACKTHORN_MISSING ValePhysician rig"));
        return;
    }
    // Moon Inn frontage, clear of the middle of the landing and its doors.
    const FVector Base(-61.,-191.,40.), Uphill=FVector(13.,1.,0.).GetSafeNormal();
    FVector Feet=Base+Uphill*8.6-(FVector::UpVector^Uphill)*2.05;
    Feet.Z+=.25*8.6/FMath::Sqrt(170.);
    FWyndSurface Street;
    if(Street.Read(Models,Base)) Feet.Z=Street.Height(Feet);
    Feet.Z-=.006;
    auto* Doctor=NewObject<UWyndPhysician>(Owner);
    Doctor->Idle=Clip;
    auto* Mesh=NewObject<UPoseableMeshComponent>(Owner);
    Doctor->Body=Mesh;
    Mesh->SetupAttachment(Owner->GetRootComponent());
    Mesh->SetMobility(EComponentMobility::Movable);
    Mesh->SetRelativeLocationAndRotation(Feet*Survey::WorldScale,FRotator(0.,-132.,0.));
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Mesh->SetCanEverAffectNavigation(false);
    Mesh->SetSkinnedAssetAndUpdate(Clip->Body);
    Mesh->SetCastContactShadow(true);
    Mesh->SetBoundsScale(1.25f);
    Mesh->SetCullDistance(6000.f);
    Mesh->RegisterComponent();
    Mesh->SetComponentTickEnabled(false);
    Doctor->Head=Mesh->GetBoneIndex(TEXT("Head"));
    auto* Solid=NewObject<UCapsuleComponent>(Owner);
    Solid->SetupAttachment(Owner->GetRootComponent());
    // Centre the blocker between the chair back and the crossed boots.
    Solid->InitCapsuleSize(41.f,83.f);
    Solid->SetRelativeLocation(Feet*Survey::WorldScale+
        Mesh->GetRelativeRotation().RotateVector(FVector(-3,-23,83)));
    Solid->SetCollisionResponseToAllChannels(ECR_Ignore);
    Solid->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
    Solid->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    Solid->SetGenerateOverlapEvents(false);
    Solid->RegisterComponent();
    Doctor->RegisterComponent();
    UE_LOG(LogTemp,Display,TEXT("WYND_PHYSICIAN %s idle=%d"),*Feet.ToString(),Clip->IdleFrames);
}

void UWyndPhysician::TickComponent(float Delta,ELevelTick Type,FActorComponentTickFunction* Tick)
{
    Super::TickComponent(Delta,Type,Tick);
    auto* Player=GetWorld()->GetFirstPlayerController();
    if(!Player || GetOwner()->IsHidden()) return;
    FVector Eye;
    FRotator View;
    Player->GetPlayerViewPoint(Eye,View);
    const FTransform& World=Body->GetComponentTransform();
    // The sculpt faces local -Y. Release the gaze before crossing the rear seam.
    const FVector Eyes(1.,-9.,146.);
    const FVector To=World.InverseTransformPosition(Eye)-Eyes;
    const double Distance=To.Size();
    if(Distance>3500.) return;
    const double Bearing=FMath::RadiansToDegrees(FMath::Atan2(To.X,-To.Y));
    const double Dt=FMath::Min(.075,double(Delta));
    Time+=Dt;
    double Attention=(1.-FMath::SmoothStep(750.,1100.,Distance))*
                     (1.-FMath::SmoothStep(90.,125.,FMath::Abs(Bearing)));
    if(Attention>0. && GetWorld()->LineTraceTestByChannel(World.TransformPosition(Eyes),Eye,ECC_Visibility,
        FCollisionQueryParams(SCENE_QUERY_STAT(PhysicianSight),false,Player->GetPawn())))
        Attention=0.;
    auto Follow=[Dt](double Current,double Goal,double Speed)
    {
        return Current+FMath::Clamp((Goal-Current)*(1.-FMath::Exp(-2.4*Dt)),-Speed*Dt,Speed*Dt);
    };
    Yaw=Follow(Yaw,FMath::Lerp(6.*FMath::Sin(.54*Time),FMath::Clamp(Bearing,-61.,61.),Attention),34.);
    const double Elevation=FMath::RadiansToDegrees(FMath::Atan2(To.Z,To.Size2D()));
    Pitch=Follow(Pitch,FMath::Lerp(-6.,FMath::Clamp(Elevation,-25.,16.),Attention),20.);

    auto& Pose=Body->BoneSpaceTransforms;
    const double Frame=FMath::Fmod(Time*30.,double(Idle->IdleFrames));
    const int32 A=int32(Frame), B=(A+1)%Idle->IdleFrames;
    for(int32 I=0;I<Pose.Num();++I)
        Pose[I].Blend(Idle->Samples[A*Pose.Num()+I],Idle->Samples[B*Pose.Num()+I],Frame-A);
    Pose[Head].SetRotation(FQuat(FVector::UpVector,FMath::DegreesToRadians(Yaw))*
        FQuat(FVector::ForwardVector,FMath::DegreesToRadians(-Pitch))*Pose[Head].GetRotation());
    Body->MarkRefreshTransformDirty();
    Body->RefreshBoneTransforms();
}
