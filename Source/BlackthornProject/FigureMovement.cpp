#include "FigureMovement.h"
#include "FigureSteps.h"
#include "GroundsMode.h"
#include "Explorer.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/LocalPlayer.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "SceneView.h"
#include "ConvexVolume.h"

namespace
{
    const FVector DownWynd=FVector(-13.,-1.,0.).GetSafeNormal();

    // Query the current camera's actual rectangle after camera movement.
    // Use the complete silhouette, even a fingertip along the screen edge.
    // Missing camera data and menu transitions always leave the marble held.
    bool ViewVolume(ARoamController* PC,FConvexVolume& Volume)
    {
        auto* LP=PC->GetLocalPlayer();
        FSceneViewProjectionData Data;
        if(!LP || !LP->ViewportClient || !LP->ViewportClient->Viewport ||
           !LP->GetProjectionData(LP->ViewportClient->Viewport,Data)) return false;
        GetViewFrustumBounds(Volume,Data.ComputeViewProjectionMatrix(),true);
        return true;
    }

    double Ease(double U)
    {
        U=FMath::Clamp(U,0.,1.);
        return U*U*(3.-2.*U);
    }

    // Integrate a trapezoidal velocity curve so the stance foot travels
    // the same distance as the body even while starting and stopping.
    double DistanceAt(double T,double Duration,double Ramp)
    {
        T=FMath::Clamp(T,0.,Duration);
        if(T<Ramp) return .5*T*T/Ramp;
        if(T>Duration-Ramp) return Duration-Ramp-.5*FMath::Square(Duration-T)/Ramp;
        return T-.5*Ramp;
    }
}

UFigureMovement::UFigureMovement()
{
    PrimaryComponentTick.bCanEverTick=true;
    PrimaryComponentTick.TickGroup=TG_PostUpdateWork;
}

void UFigureMovement::OnWynd(AActor* Owner,const TMap<FName,FTransform>& Origins)
{
    auto* Cast=NewObject<UFigureMovement>(Owner);
    Cast->Still=FParse::Param(FCommandLine::Get(),TEXT("ValeCastcheck"));
    for(FName Name:{FName("ValeBenediction"),FName("ValeLament"),FName("ValeKnight"),
                    FName("ValeSorcerer"),FName("ValeWatchman"),FName("ValeWatcher")})
        Cast->Add(Name,Origins.FindChecked(Name),0);
    Cast->RegisterComponent();
}

void UFigureMovement::InCrypt(AActor* Owner)
{
    auto* Cast=NewObject<UFigureMovement>(Owner);
    Cast->Crypt=true;
    // Paired sentinels stand inside the column line at +/-7. Keep the
    // landing, the middle walk and the circuit of the shrine clear.
    constexpr double Stations[]={5.35,10.12,15.05,19.74,25.9,32.66};
    constexpr double Offset[]={4.03,4.68,4.55,4.36,5.25,4.8};
    constexpr double Turn[]={39.,21.,44.,29.,-8.,36.};
    constexpr int32 Poses[]={2,5,1,6,4,3,7,2,3,1,0,6};
    for(int32 I=0;I<6;++I)
    for(int32 Side=0;Side<2;++Side)
    {
        const double S=Side?1.:-1.;
        const int32 K=I*2+Side;
        const bool Reaching=(I+Side)%2!=0;
        const FVector Point=Orra::Origin(EOrraRoom::Tomb)+
            FVector(Stations[I]+S*.156,S*Offset[I],.012);
        const FRotator Aim(0.,-S*(90.+Turn[I]+S*4.),0.);
        Cast->Add(Reaching?TEXT("ValeLament"):TEXT("ValeBenediction"),FTransform(Aim,Point),Poses[K]);
    }
    Cast->RegisterComponent();
    UE_LOG(LogTemp,Display,TEXT("CRYPT_CAST statues=%d"),Cast->Meshes.Num());
}

void UFigureMovement::Add(FName Model,const FTransform& Origin,int32 Pose)
{
    const FString Key=Model.ToString()+TEXT("_Steps");
    auto* Data=LoadObject<UFigureSteps>(nullptr,*(TEXT("/Game/Figures/")+Key+TEXT(".")+Key));
    if(!Data || !Data->Body || Data->Carvings<=Pose)
    {
        UE_LOG(LogTemp,Error,TEXT("BLACKTHORN_MISSING figure %s"),*Key);
        return;
    }
    auto* Mesh=NewObject<UPoseableMeshComponent>(GetOwner());
    Mesh->SetCanEverAffectNavigation(false);
    Mesh->SetGenerateOverlapEvents(false);
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Mesh->SetMobility(EComponentMobility::Movable);
    Mesh->SetSkinnedAssetAndUpdate(Data->Body);
    Mesh->SetBoundsScale(1.23f);
    Mesh->SetCastContactShadow(true);
    Mesh->SetWorldLocationAndRotation(Origin.GetLocation()*100.,Origin.GetRotation());
    Mesh->RegisterComponent();
    Mesh->SetComponentTickEnabled(false);
    const int32 Index=Meshes.Add(Mesh);
    Steps.Add(Data);
    FFigurePath& Path=Paths.AddDefaulted_GetRef();
    Path.Home=Origin;
    Path.Stone=Data->Carvings>1;
    Path.Travel=Crypt?Origin.GetRotation().GetForwardVector():DownWynd;
    Path.Pose=Path.StartPose=Pose;
    PoseAt(Index,0.);
    UE_LOG(LogTemp,Display,TEXT("FIGURE_READY %s joints=%d pose=%d"),*Key,Mesh->GetBoneSpaceTransforms().Num(),Pose);
}

void UFigureMovement::PoseAt(int32 Index,double WalkWeight)
{
    const UFigureSteps& Data=*Steps[Index];
    UPoseableMeshComponent& Mesh=*Meshes[Index];
    const FFigurePath& Path=Paths[Index];
    auto& Out=Mesh.BoneSpaceTransforms;
    const int32 Count=Out.Num();
    if(!Count || Data.Samples.Num()!=Count*(Data.IdleFrames+Data.WalkFrames+Data.Carvings))
    {
        UE_LOG(LogTemp,Error,TEXT("FIGURE_JOINT_MISMATCH %s %d"),*Data.GetName(),Count);
        return;
    }
    auto Sample=[&](int32 First,int32 Frames,double At,int32 Bone)
    {
        const int32 A=FMath::FloorToInt(At);
        const auto& X=Data.Samples[(First+A%Frames)*Count+Bone];
        const auto& Y=Data.Samples[(First+(A+1)%Frames)*Count+Bone];
        FTransform Result;
        Result.Blend(X,Y,At-A);
        return Result;
    };
    for(int32 I=0;I<Count;++I)
    {
        const FTransform Stand=Path.Stone || Still?
            Data.Samples[(Data.IdleFrames+Data.WalkFrames+Path.Pose)*Count+I]:
            Sample(0,Data.IdleFrames,Path.Time*30.+Index*21.,I);
        if(WalkWeight>0.)
            Out[I].Blend(Stand,Sample(Data.IdleFrames,Data.WalkFrames,Path.Phase*Data.WalkFrames,I),WalkWeight);
        else Out[I]=Stand;
    }
    Mesh.MarkRefreshTransformDirty();
    Mesh.RefreshBoneTransforms();
}

void UFigureMovement::TickComponent(float Dt,ELevelTick Type,FActorComponentTickFunction* Tick)
{
    Super::TickComponent(Dt,Type,Tick);
    if(Still || Dt<=0.f) return;
    auto* PC=Cast<ARoamController>(GetWorld()->GetFirstPlayerController());
    if(!PC || PC->Room()!=(Crypt?EOrraRoom::Tomb:EOrraRoom::Outside) ||
       PC->IsMapOpen() || PC->IsSettingsOpen() || PC->UsingDoor()) return;
    FConvexVolume Volume;
    if(!ViewVolume(PC,Volume)) return;
    const double Delta=FMath::Min(double(Dt),.067);
    for(int32 I=0;I<Paths.Num();++I)
    {
        FFigurePath& P=Paths[I];
        const UFigureSteps& Clip=*Steps[I];
        UPoseableMeshComponent& Mesh=*Meshes[I];
        double Heading=P.Home.Rotator().Yaw, Weight=0.;
        if(P.Stone)
        {
            // Freeze the root, every joint, the gait clock and pose selection.
            // A short grace period filters single-frame edge flicker.
            const FBoxSphereBounds& B=Mesh.Bounds;
            if(Volume.IntersectBox(B.Origin,B.BoxExtent+FVector(16.)))
            {
                static const bool Review=FParse::Param(FCommandLine::Get(),TEXT("ValeCastReel"));
                if(Review)
                {
                    const auto& Now=Mesh.GetBoneSpaceTransforms();
                    if(!P.LastBones.IsEmpty())
                    {
                        bool Frozen=Mesh.GetComponentTransform().Equals(P.LastRoot,1.e-8);
                        for(int32 J=0;J<Now.Num();++J)
                            Frozen&=Now[J].Equals(P.LastBones[J],1.e-8);
                        if(!Frozen) UE_LOG(LogTemp,Error,TEXT("FIGURE_CHANGED %d"),I);
                    }
                    P.LastRoot=Mesh.GetComponentTransform();
                    P.LastBones=Now;
                }
                P.Hidden=0.;
                ++P.Holds;
                continue;
            }
            P.LastBones.Reset();
            P.Hidden+=Delta;
            if(P.Hidden<.14) continue;
            ++P.Advances;
            P.Time+=Delta;
            const double Limit=Crypt?.42:(I==0?.30:1.08);
            // The crypt carvings only step within the edges of their bays.
            // Stop on an authored pose instead of sliding through the aisle.
            const double Leg=Limit/.54;
            const double T=FMath::Fmod(P.Time,2.*(Leg+2.));
            const double Pos=T<Leg+2.?FMath::Min(T,Leg):FMath::Max(0.,2.*Leg+2.-T);
            P.Distance=.54*Pos;
            P.Phase=P.Distance/Clip.Stride;
            P.Pose=(FMath::FloorToInt((P.Time+.25)/(Leg+2.))+P.StartPose)%Clip.Carvings;
            Weight=.68*FMath::Sin(PI*Pos/Leg);
        }
        else
        {
            P.Time+=Delta;
            const double Wait=1.55+(I-2)*.39;
            if(P.Time>Wait)
            {
                const double Speed=30.*Clip.Stride/Clip.WalkFrames;
                const double Run=I==2?2.87:I==3?2.14:I==4?2.49:1.97;
                const double Ramp=.33, Turn=1.39, Pause=1.36;
                const double Duration=Run/Speed+Ramp;
                const double Half=Duration+Turn+Pause;
                const int32 Leg=FMath::FloorToInt((P.Time-Wait)/Half);
                const double T=FMath::Fmod(P.Time-Wait,Half);
                const double D=Speed*DistanceAt(T,Duration,Ramp);
                const double Pivot=Ease((T-Duration-.23)/Turn);
                const double Pace=Ease(T/Ramp)*Ease((Duration-T)/Ramp);
                Weight=Pace+.62*FMath::Sin(PI*Pivot);
                P.Distance=(Leg%2)?Run-D:D;
                Heading=DownWynd.Rotation().Yaw+(Leg%2?180.:0.)+180.*Pivot+
                    FRotator::NormalizeAxis(P.Home.Rotator().Yaw-DownWynd.Rotation().Yaw)*(1.-Ease((P.Time-Wait)/.48));
                P.Phase+=Delta*Speed/Clip.Stride*(Pace+.76*FMath::Sin(PI*Pivot));
                if(Pace>.5) ++P.Advances;
            }
        }
        FVector Where=P.Home.GetLocation()+P.Travel*P.Distance;
        if(!Crypt) Where.Z-=P.Distance*.25/FMath::Sqrt(170.);
        Mesh.SetWorldLocationAndRotation(Where*100.,FRotator(0.,Heading,0.));
        PoseAt(I,Weight);
    }
}

bool UFigureMovement::CheckReview() const
{
    int32 Held=0,Stepped=0,Walkers=0;
    for(const auto& P:Paths)
    {
        if(P.Stone)
        {
            Held+=P.Holds>5;
            Stepped+=P.Advances>4;
        }
        else Walkers+=P.Advances>5;
    }
    UE_LOG(LogTemp,Display,TEXT("FIGURE_REVIEW crypt=%d total=%d held=%d advanced=%d walkers=%d"),
        int(Crypt),Paths.Num(),Held,Stepped,Walkers);
    return Crypt?(Paths.Num()==12 && Held>=10 && Stepped>=2):
                 (Paths.Num()==6 && Held==2 && Stepped==2 && Walkers==4);
}

