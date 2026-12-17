#include "FigureMovement.h"
#include "FigureFooting.h"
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

    constexpr int32 CryptPoses=12;
}

UFigureMovement::UFigureMovement()
{
    PrimaryComponentTick.bCanEverTick=true;
    PrimaryComponentTick.TickGroup=TG_PostUpdateWork;
}

void UFigureMovement::OnWynd(AActor* Owner,const TMap<FName,FTransform>& Origins,
                              const TMap<FName,TArray<FTransform>>& Models)
{
    auto* Cast=NewObject<UFigureMovement>(Owner);
    Cast->Still=FParse::Param(FCommandLine::Get(),TEXT("ValeCastcheck"));
    for(FName Name:{FName("ValeBenediction"),FName("ValeLament"),FName("ValeKnight"),
                    FName("ValeSorcerer"),FName("ValeWatchman"),FName("ValeWatcher")})
        Cast->Add(Name,Origins.FindChecked(Name),0);
    if(!Cast->Still)
    {
        FWyndSurface Ground;
        const bool Review=FParse::Param(FCommandLine::Get(),TEXT("ValeCastReel"));
        const bool StairStart=FParse::Param(FCommandLine::Get(),TEXT("WyndSteps"));
        const bool Ready=Ground.Read(Models,Origins.FindChecked(TEXT("ValeKnight")).GetLocation());
        int32 Lane=0;
        for(int32 I=0;I<Cast->Paths.Num();++I)
        {
            FFigurePath& Path=Cast->Paths[I];
            if(Path.Stone) continue;
            auto Walk=MakeShared<FWyndWalk>();
            const UFigureSteps& Clip=*Cast->Steps[I];
            if(!Ready || !Walk->Plan(Clip,Ground,Path.Home.GetLocation(),Lane++))
            {
                UE_LOG(LogTemp,Error,TEXT("WYND_IK missing street or incompatible skeleton %s"),*Clip.GetName());
                Cast->Grounded=false;
                continue;
            }
            if(Review) Cast->Grounded&=Walk->Inspect(Clip,Ground);
            Path.Walk=Walk;
            if(StairStart) Path.Time=Walk->Enter-2.5;
            Cast->PoseAt(I,0.);
        }
    }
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
    for(int32 I=0;I<6;++I)
    for(int32 Side=0;Side<2;++Side)
    {
        const double S=Side?1.:-1.;
        const int32 K=I*2+Side;
        const FVector Point=Orra::ToWorld(EOrraRoom::Tomb,
            FVector(Stations[I]+S*.156,S*Offset[I],.012));
        const FRotator Aim(0.,Orra::Yaw(EOrraRoom::Tomb)-S*(90.+Turn[I]+S*4.),0.);
        // Carving zero belongs to High Wynd. Each bay owns a unique
        // closed-eyed devotional pose and its own off-camera variation.
        Cast->Add(TEXT("ValeBenediction"),FTransform(Aim,Point),1+K);
    }
    Cast->RegisterComponent();
    UE_LOG(LogTemp,Display,TEXT("CRYPT_CAST statues=%d"),Cast->Meshes.Num());
}

void UFigureMovement::AtFord(AActor* Owner)
{
    auto* Mage=NewObject<UFigureMovement>(Owner);
    Mage->Ford=true;
    Mage->Add(TEXT("ValeSorcerer"),FTransform(Survey::FordPin()/Survey::WorldScale),0);
    if(Mage->Paths.IsEmpty()) return;
    auto& Path=Mage->Paths[0];
    Path.Walk=MakeShared<FWyndWalk>();
    if(!Path.Walk->PlanFord(*Mage->Steps[0]))
    {
        UE_LOG(LogTemp,Error,TEXT("FORD_MAGE incompatible walk"));
        Mage->Meshes[0]->DestroyComponent();
        return;
    }
    Path.Time=Owner->GetWorld()->GetTimeSeconds();
    Mage->PoseAt(0,0.);
    Mage->RegisterComponent();
}

void UFigureMovement::Add(FName Model,const FTransform& Origin,int32 Pose)
{
    const FString Key=Model.ToString()+TEXT("_Steps");
    auto* Data=LoadObject<UFigureSteps>(nullptr,*(TEXT("/Game/Figures/")+Key+TEXT(".")+Key));
    if(!Data || !Data->Body || Data->Carvings<=Pose+(Crypt?CryptPoses:0))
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
    if(Path.Walk)
    {
        Path.Walk->Evaluate(Data,Path.Time,Out);
        Mesh.SetWorldLocationAndRotation(Out[0].GetLocation(),Out[0].GetRotation());
        Out[0]=FTransform::Identity;
        Mesh.MarkRefreshTransformDirty();
        Mesh.RefreshBoneTransforms();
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
    const int32 FirstPose=Data.IdleFrames+Data.WalkFrames;
    for(int32 I=0;I<Count;++I)
    {
        const FTransform& Stand=Data.Samples[(FirstPose+Path.Pose)*Count+I];
        if(!Path.Stone && !Still)
            Out[I]=Sample(Data.IdleFrames,Data.WalkFrames,
                          FMath::Fmod(Path.Time*30.,double(Data.WalkFrames)),I);
        else if(Crypt)
            Out[I].Blend(Stand,Data.Samples[(FirstPose+Path.Pose+CryptPoses)*Count+I],WalkWeight);
        else if(WalkWeight>0.)
            Out[I].Blend(Stand,Sample(Data.IdleFrames,Data.WalkFrames,Path.Phase*Data.WalkFrames,I),WalkWeight);
        else Out[I]=Stand;
    }
    if(!Path.Stone && !Still)
    {
        // The root and every joint come from the same pair of samples.
        // Apply the travel only once, to the component, so that the bounds
        // travel too. This includes all the individual steps of a turn.
        const FQuat Axis=DownWynd.Rotation().Quaternion();
        const FVector Step=Out[0].GetTranslation();
        FVector Where=Path.Home.GetLocation()*100.+Axis.RotateVector(Step);
        Where.Z-=Step.X*.25/FMath::Sqrt(170.);
        Mesh.SetWorldLocationAndRotation(Where,Axis*Out[0].GetRotation());
        Out[0]=FTransform::Identity;
    }
    Mesh.MarkRefreshTransformDirty();
    Mesh.RefreshBoneTransforms();
}

void UFigureMovement::TickComponent(float Dt,ELevelTick Type,FActorComponentTickFunction* Tick)
{
    Super::TickComponent(Dt,Type,Tick);
    if(Still || Dt<=0.f) return;
    if(Ford)
    {
        // World time keeps the same course even if the bank streams out.
        // Neither the camera nor the player's heading steers the mage.
        Paths[0].Time=GetWorld()->GetTimeSeconds();
        PoseAt(0,0.);
        return;
    }
    auto* PC=Cast<ARoamController>(GetWorld()->GetFirstPlayerController());
    if(!PC || PC->Room()!=(Crypt?EOrraRoom::Tomb:EOrraRoom::Outside) ||
           PC->IsMapOpen() || PC->IsSettingsOpen()) return;
    FConvexVolume Volume;
    if(!ViewVolume(PC,Volume)) return;
    const double Delta=FMath::Min(double(Dt),.067);
    for(int32 I=0;I<Paths.Num();++I)
    {
        FFigurePath& P=Paths[I];
        const UFigureSteps& Clip=*Steps[I];
        UPoseableMeshComponent& Mesh=*Meshes[I];
        double Weight=0.;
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
            if(Crypt && P.Holds==0) continue;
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
            if(Crypt)
            {
                Weight=Pos/Leg;
            }
            else
            {
                P.Pose=(FMath::FloorToInt((P.Time+.25)/(Leg+2.))+P.StartPose)%FMath::Min(Clip.Carvings,8);
                Weight=.68*FMath::Sin(PI*Pos/Leg);
            }
            FVector Where=P.Home.GetLocation()+P.Travel*P.Distance;
            if(!Crypt) Where.Z-=P.Distance*.25/FMath::Sqrt(170.);
            Mesh.SetWorldLocation(Where*100.);
        }
        else
        {
            const FVector Previous=Mesh.GetComponentLocation();
            P.Time+=Delta;
            PoseAt(I,0.);
            if(FVector::DistSquared(Previous,Mesh.GetComponentLocation())>.01) ++P.Advances;
            continue;
        }
        PoseAt(I,Weight);
    }
}

bool UFigureMovement::CheckStairs() const
{
    int32 Returned=0;
    for(const auto& P:Paths)
        if(P.Walk && P.Advances>320 && P.Time>P.Walk->Leave) ++Returned;
    UE_LOG(LogTemp,Display,TEXT("WYND_STAIRS walkers=%d"),Returned);
    return Grounded && Returned==4;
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
                 (Grounded && Paths.Num()==6 && Held==2 && Stepped==2 && Walkers==4);
}

