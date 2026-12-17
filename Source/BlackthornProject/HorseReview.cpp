#include "Explorer.h"
#include "BayManeComponent.h"
#include "Survey.h"
#include "Animation/AnimSequence.h"
#include "Animation/SkeletalMeshActor.h"
#include "Components/BoxComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "DynamicRHI.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "InputKeyEventArgs.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"
#include "UnrealClient.h"
#if WITH_EDITOR
#include "ShaderCompiler.h"
#endif

namespace
{
    void PrepareCoat(UWorld* World)
    {
#if WITH_EDITOR
        // The horse loads after the level's shader warm-up. On a cold cache
        // finish the new material before showing it or recording timings.
        if(!GIsEditor && FApp::CanEverRender() && GShaderCompilingManager)
        {
            UMaterialInterface::SubmitRemainingJobsForWorld(World);
            GShaderCompilingManager->FinishAllCompilation();
        }
#endif
    }
}

// Opt-in walk-up preview. Keep the market landing and centre lane clear.
void ARoamController::VisitHorse()
{
    auto* Body=LoadObject<USkeletalMesh>(nullptr,TEXT("/Game/Figures/ValeHorse_Body.ValeHorse_Body"));
    auto* Idle=LoadObject<UAnimSequence>(nullptr,TEXT("/Game/Figures/ValeHorse_Idle.ValeHorse_Idle"));
    if(!Body || !Idle || !GetPawn()) return;
    const FVector Origin(-179.49,12.1,10.018);
    FActorSpawnParameters Params;
    Params.Name=TEXT("BayVisit");
    auto* Actor=GetWorld()->SpawnActor<ASkeletalMeshActor>(Origin*Survey::WorldScale,FRotator(0.,90.,0.),Params);
    if(!Actor) return;
    auto* Mesh=Actor->GetSkeletalMeshComponent();
    Mesh->SetMobility(EComponentMobility::Movable);
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Mesh->SetSkeletalMesh(Body);
    Mesh->SetCastContactShadow(true);
    Mesh->PlayAnimation(Idle,true);
    if(!UBayManeComponent::Attach(Mesh,true))
        UE_LOG(LogTemp,Warning,TEXT("BayVisit could not bind the mane"));
    auto Block=[Actor,Mesh](FVector Location,FVector Extent)
    {
        auto* Box=NewObject<UBoxComponent>(Actor);
        Box->SetupAttachment(Mesh);
        Box->SetRelativeLocation(Location*Survey::WorldScale);
        Box->InitBoxExtent(Extent*Survey::WorldScale);
        Box->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        Box->SetCollisionResponseToAllChannels(ECR_Ignore);
        Box->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
        Box->SetCanEverAffectNavigation(false);
        Box->SetGenerateOverlapEvents(false);
        Box->CanCharacterStepUpOn=ECB_No;
        Box->RegisterComponent();
    };
    Block(FVector(0.,0.,.94),FVector(.84,.32,.67));
    Block(FVector(1.06,0.,1.57),FVector(.32,.16,.35));
    PrepareCoat(GetWorld());
    GetPawn()->SetActorLocation((Origin+FVector(3.48,1.95,1.))*Survey::WorldScale,false,nullptr,ETeleportType::TeleportPhysics);
    SetControlRotation(FRotator(-7.,-152.,0.));
    if(bInspect) bMinimap=false;
}

// Keep the controlled bridge shots separate from the free-roaming horse.
void ARoamController::InspectHorse()
{
    if(FParse::Param(FCommandLine::Get(),TEXT("HorseWynd"))) return InspectWyndHorse();
    struct FTake { const TCHAR* Name; int32 Frames,Strides; double Metres,Angle,Range; };
    static constexpr FTake Takes[]={
        {TEXT("Idle"),120,1,0.,52.,3.83},
        {TEXT("Walk"),32,3,1.60,26.,3.70},
        {TEXT("Trot"),22,4,2.08,7.,3.61},
        {TEXT("CanterL"),20,4,2.64,13.,3.77},
        {TEXT("CanterR"),20,4,2.64,50.,3.95}
    };
    const auto Fail=[](const TCHAR* What)
    {
        UE_LOG(LogTemp,Error,TEXT("HORSE_REVIEW FAIL %s"),What);
        FPlatformMisc::RequestExit(false);
    };
    constexpr int32 Settle=22;
    static double StartTime;
    int32 Local=InspectionFrame++;
    if(FParse::Param(FCommandLine::Get(),TEXT("ValeHorse")))
    {
        auto* Actor=FindObject<ASkeletalMeshActor>(GetWorld()->PersistentLevel,TEXT("BayVisit"));
        auto* Hair=Actor?Actor->FindComponentByClass<UBayManeComponent>():nullptr;
        if(!Hair) return Fail(TEXT("walk-up mane"));
        if(Local==10) Hair->SetSheltered(true);
        if(Local==24 || Local==25)
        {
            // Exercise the walk-up input path without a real OS keypress.
            InputKey(FInputKeyEventArgs(nullptr,FInputDeviceId::CreateFromInternalId(0),EKeys::G,
                Local==24?IE_Pressed:IE_Released,FPlatformTime::Cycles64()));
        }
        if(Local==39)
        {
            UE_LOG(LogTemp,Display,TEXT("HORSE_WIND G key mane=%.3f m tail=%.3f m"),Hair->ManeReach(),Hair->TailReach());
            if(Hair->ManeReach()<.07 || Hair->TailReach()<.16) return Fail(TEXT("gust input"));
            Hair->SetSheltered(false);
        }
        if(Local==96)
        {
            if(!Actor->GetSkeletalMeshComponent()->IsPlaying() ||
               !GetCharacter()->GetCharacterMovement()->IsMovingOnGround()) return Fail(TEXT("walk-up"));
            FScreenshotRequest::RequestScreenshot(TEXT("BayVisit.png"),false,false);
        }
        if(Local==108)
        {
            UE_LOG(LogTemp,Display,TEXT("HORSE_REVIEW PASS walk-up"));
            FPlatformMisc::RequestExit(false);
        }
        return;
    }
    auto* Horse=FindObject<USkeletalMeshComponent>(GetPawn(),TEXT("BayReview"));
    if(!Horse)
    {
        bMinimap=false;
        SetLighting(FParse::Param(FCommandLine::Get(),TEXT("AuditNight")));
        GetCharacter()->GetCharacterMovement()->SetMovementMode(MOVE_Flying);
        auto* Body=LoadObject<USkeletalMesh>(nullptr,TEXT("/Game/Figures/ValeHorse_Body.ValeHorse_Body"));
        if(!Body || Body->GetLODNum()<3) return Fail(TEXT("skin or LODs"));
        Horse=NewObject<USkeletalMeshComponent>(GetPawn(),TEXT("BayReview"));
        Horse->SetCanEverAffectNavigation(false);
        Horse->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Horse->SetGenerateOverlapEvents(false);
        Horse->SetSkeletalMesh(Body);
        Horse->SetCastContactShadow(true);
        Horse->SetBoundsScale(1.16f);
        Horse->RegisterComponent();
        if(!UBayManeComponent::Attach(Horse)) return Fail(TEXT("hair response"));
        PrepareCoat(GetWorld());
        if(Horse->GetNumMaterials()!=2 || !Horse->GetMaterial(0) || !Horse->GetMaterial(1))
            return Fail(TEXT("coat and hair materials"));
        UE_LOG(LogTemp,Display,TEXT("HORSE_REVIEW body joints=%d lods=%d materials=%d"),
               Horse->GetNumBones(),Body->GetLODNum(),Horse->GetNumMaterials());
    }
    // Hold every bone still to isolate wind at the head, in profile and
    // up close. Let the springs settle between each burst.
    if(FParse::Param(FCommandLine::Get(),TEXT("HorseWind")))
    {
        constexpr int32 Warm=38, Frames=174, Views=3;
        const int32 Cut=Local/(Warm+Frames), I=Local%(Warm+Frames)-Warm;
        auto* Hair=GetPawn()->FindComponentByClass<UBayManeComponent>();
        if(!Hair) return Fail(TEXT("missing wind component"));
        if(Cut==Views)
        {
            // In still air, translate the frozen skin and turn it on the
            // spot. Each manoeuvre must cause drag and then settle.
            if(I==-Warm) Hair->SetSheltered(true);
            if(I>=0 && I<12) Horse->AddWorldOffset(FVector(0.,.085,0.)*Survey::WorldScale);
            if(I>=54 && I<66) Horse->AddWorldRotation(FRotator(0.,4.,0.));
            if(I==12 || I==66 || I==53 || I==112)
            {
                const double Extent=FMath::Max(Hair->ManeReach(),Hair->TailReach());
                UE_LOG(LogTemp,Display,TEXT("HORSE_WIND motion frame=%d response=%.3f m"),I,Extent);
                if(I==12 || I==66)
                {
                    if(Extent<.035) return Fail(TEXT("movement response"));
                }
                else if(Extent>.003) return Fail(TEXT("movement settling"));
            }
            if(I<112) return;
            UE_LOG(LogTemp,Display,TEXT("HORSE_REVIEW PASS gust frames=%d"),Views*Frames);
            FPlatformMisc::RequestExit(false);
            return;
        }
        if(I==-Warm)
        {
            auto* Idle=LoadObject<UAnimSequence>(nullptr,TEXT("/Game/Figures/ValeHorse_Idle.ValeHorse_Idle"));
            if(!Idle) return Fail(TEXT("wind test idle"));
            Horse->PlayAnimation(Idle,true);
            Horse->SetPlayRate(0.f);
            Horse->SetPosition(1.f,false);
            const FVector Origin(-177.25,25.56,10.018);
            Horse->SetWorldLocationAndRotation(Origin*Survey::WorldScale,FRotator(0.,90.,0.));
            Hair->SetSheltered(true);
            const FVector Targets[Views]={{.09,.91,1.80},{0.,.07,1.17},{.13,.70,1.82}};
            const FVector Offsets[Views]={{1.20,.64,.09},{3.27,.97,.29},{.39,.045,.046}};
            const FVector Aim=Origin+Targets[Cut];
            const FVector Eye=Aim+Offsets[Cut];
            GetPawn()->SetActorLocation((Eye-FVector::UpVector*.77)*Survey::WorldScale,false,nullptr,ETeleportType::TeleportPhysics);
            SetControlRotation((Aim-Eye).Rotation());
            PlayerCameraManager->SetGameCameraCutThisFrame();
        }
        if(I<0) return;
        if(I==17) Hair->Gust();
        if(I==104) Hair->SetSheltered(false);
        if(I==0 || I==31 || I==98 || I==158)
        {
            const double Mane=Hair->ManeReach(),Tail=Hair->TailReach();
            UE_LOG(LogTemp,Display,TEXT("HORSE_WIND camera=%d frame=%d mane=%.3f m tail=%.3f m pose=%.3f s"),
                Cut,I,Mane,Tail,Horse->GetPosition());
            if(FMath::Abs(Horse->GetPosition()-1.f)>.001f) return Fail(TEXT("wind pose"));
            if(I==31 && (Mane<.07 || Tail<.16)) return Fail(TEXT("gust response"));
            if((I==0 || I==98) && FMath::Max(Mane,Tail)>.003) return Fail(TEXT("wind settling"));
        }
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Wind%03d.png"),Cut*Frames+I),false,false);
        return;
    }
    // Compare the walking horse to an empty bridge or a reference material.
    // Skip the camera cut, streaming warm-up and screenshot in each timed pass.
    if(FParse::Param(FCommandLine::Get(),TEXT("HorseBench")))
    {
        static FString Reference,Rows;
        static double Previous;
        constexpr int32 Warm=64, Frames=128, Block=Warm+Frames;
        if(Local==0)
        {
            FParse::Value(FCommandLine::Get(),TEXT("HorseReference="),Reference);
            GetPawn()->AddInstanceComponent(Horse);
            Rows=TEXT("shot,material,pass,frame,wall_ms,gpu_ms\n");
        }
        const bool Compare=!Reference.IsEmpty();
        const int32 Passes=Compare?8:4;
        const int32 Group=Local/Block, I=Local%Block;
        const int32 Pass=Group%Passes;
        const bool Close=Group>=Passes;
        const TCHAR* View=Close?TEXT("Close"):TEXT("Full");
        const bool Baseline=Compare && (Pass==0 || Pass==3 || Pass==5 || Pass==6);
        const bool Empty=Baseline && Reference.Equals(TEXT("empty"),ESearchCase::IgnoreCase);
        const TCHAR* Label=Empty?TEXT("Empty"):Baseline?TEXT("Reference"):TEXT("Coat");
        if(Group>=2*Passes)
        {
            const FString Path=FPaths::ProjectSavedDir()/TEXT("BayTiming.csv");
            if(!FFileHelper::SaveStringToFile(Rows,*Path,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
                return Fail(TEXT("timing output"));
            UE_LOG(LogTemp,Display,TEXT("HORSE_REVIEW PASS samples=%d path=%s"),Group*Frames,*Path);
            FPlatformMisc::RequestExit(false);
            return;
        }
        if(I==0)
        {
            if(Empty)
            {
                // Remove both the scene proxy and animation tick for this pass.
                if(Horse->IsRegistered()) Horse->UnregisterComponent();
                GetPawn()->FindComponentByClass<UBayManeComponent>()->SetComponentTickEnabled(false);
            }
            else
            {
                if(!Horse->IsRegistered()) Horse->RegisterComponent();
                GetPawn()->FindComponentByClass<UBayManeComponent>()->SetComponentTickEnabled(true);
                UMaterialInterface* Alternate=Baseline?LoadObject<UMaterialInterface>(nullptr,*Reference):nullptr;
                if(Baseline && !Alternate) return Fail(TEXT("comparison material"));
                Horse->SetMaterial(0,Alternate);
                auto* Walk=LoadObject<UAnimSequence>(nullptr,TEXT("/Game/Figures/ValeHorse_Walk.ValeHorse_Walk"));
                if(!Walk) return Fail(TEXT("walk"));
                Horse->PlayAnimation(Walk,true);
                Horse->SetPlayRate(0.f);
            }
            PlayerCameraManager->SetGameCameraCutThisFrame();
            UE_LOG(LogTemp,Display,TEXT("HORSE_PASS %s %d %s"),View,Pass,Empty?Label:*GetNameSafe(Horse->GetMaterial(0)));
        }
        const int32 Phase=I-Warm;
        const FVector Origin(-178.7,15.+1.60*(Phase/32.-2.),10.018);
        if(!Empty)
        {
            Horse->SetPosition((I%32)/30.f,false);
            Horse->SetWorldLocationAndRotation(Origin*Survey::WorldScale,FRotator(0.,90.,0.));
        }
        const FVector Eye=Origin+(Close?FVector(1.34,.91,1.53):FVector(3.33,1.62,1.43));
        const FVector Aim=Origin+(Close?FVector(0.,.61,1.43):FVector(0.,.12,1.16));
        GetPawn()->SetActorLocation((Eye-FVector::UpVector*.77)*Survey::WorldScale,false,nullptr,ETeleportType::TeleportPhysics);
        SetControlRotation((Aim-Eye).Rotation());
        if(I==40 && Pass<(Compare?2:1))
            FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Bay%s%s.png"),View,Label),false,false);
        const double Now=FPlatformTime::Seconds();
        if(Phase>=0)
            Rows+=FString::Printf(TEXT("%s,%s,%d,%d,%.5f,%.5f\n"),View,Label,Pass,Phase,
                (Now-Previous)*1000.,RHIGetGPUFrameCycles()*FPlatformTime::GetSecondsPerCycle()*1000.);
        Previous=Now;
        return;
    }
    int32 Shot=0;
    for(const FTake& Take:Takes)
    {
        const int32 Count=Take.Frames*Take.Strides;
        if(Local>=Settle+Count) { Local-=Settle+Count; Shot+=Count; continue; }
        if(Shot==0 && Local==Settle) StartTime=FPlatformTime::Seconds();
        if(Local==0)
        {
            const FString Key=FString::Printf(TEXT("ValeHorse_%s"),Take.Name);
            auto* Clip=LoadObject<UAnimSequence>(nullptr,*(TEXT("/Game/Figures/")+Key+TEXT(".")+Key));
            if(!Clip || Clip->HasRootMotion() ||
               Clip->GetNumberOfSampledKeys()!=Take.Frames*(Take.Metres>0.?4:1)+1 ||
               !FMath::IsNearlyEqual(Clip->GetPlayLength()*30.,double(Take.Frames),.01))
                return Fail(Take.Name);
            if(Take.Metres>0.)
            {
                const FString Moving=Key+TEXT("Travel");
                auto* Travel=LoadObject<UAnimSequence>(nullptr,*(TEXT("/Game/Figures/")+Moving+TEXT(".")+Moving));
                if(!Travel || !Travel->HasRootMotion() || Travel->GetSkeleton()!=Clip->GetSkeleton() ||
                   Travel->GetNumberOfSampledKeys()!=Clip->GetNumberOfSampledKeys() ||
                   !FMath::IsNearlyEqual(Travel->GetPlayLength(),Clip->GetPlayLength())) return Fail(*Moving);
                const FVector Step=Travel->ExtractRootMotionFromRange(0.,Travel->GetPlayLength(),FAnimExtractContext()).GetTranslation();
                if(!Step.Equals(FVector(Take.Metres*Survey::WorldScale,0,0),.1)) return Fail(*Moving);
                UE_LOG(LogTemp,Display,TEXT("HORSE_REVIEW %s stride=%.2f cm keys=%d"),*Moving,Step.X,Travel->GetNumberOfSampledKeys());
            }
            Horse->PlayAnimation(Clip,true);
            Horse->SetPlayRate(0.f);
            PlayerCameraManager->SetGameCameraCutThisFrame();
        }
        // Sample native clips at a repeatable phase for day and night.
        const int32 I=FMath::Max(0,Local-Settle);
        Horse->SetPosition((I%Take.Frames)/30.f,false);
        // Stand beside an existing bridge lantern, then move through the open span.
        const FVector Origin=Shot==0 ? FVector(-177.25,25.56,10.018)
            : FVector(-178.7,15.+Take.Metres*(double(I)/Take.Frames-Take.Strides*.5),10.018);
        Horse->SetWorldLocationAndRotation(Origin*Survey::WorldScale,FRotator(0.,90.,0.));
        const double Angle=FMath::DegreesToRadians(Take.Angle);
        const FVector Eye=Origin+FVector(Take.Range*FMath::Cos(Angle),Take.Range*FMath::Sin(Angle),1.43);
        const FVector Aim=Origin+FVector(0.,.12,1.16);
        GetPawn()->SetActorLocation((Eye-FVector::UpVector*.77)*Survey::WorldScale,false,nullptr,ETeleportType::TeleportPhysics);
        SetControlRotation((Aim-Eye).Rotation());
        if(Local<Settle) return;
        const bool Still=I==Take.Frames/4 || I==Take.Frames*3/4;
        if(Still)
        {
            const int32 Hoof=Horse->GetBoneIndex(TEXT("Hoof_F_L"));
            if(Hoof==INDEX_NONE || !Horse->IsPlaying()) return Fail(TEXT("animation"));
            UE_LOG(LogTemp,Display,TEXT("HORSE_REVIEW %s frame=%d lod=%d leftToeZ=%.2f cm"),
                Take.Name,I,Horse->GetPredictedLODLevel(),Horse->GetBoneLocation(TEXT("Hoof_F_L")).Z-Origin.Z*Survey::WorldScale);
        }
        if(Still || FParse::Param(FCommandLine::Get(),TEXT("HorseFilm")))
            FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Bay%03d.png"),Shot+I),false,false);
        return;
    }
    // Check reduced skins in the same pose and light, after the last movie frame.
    constexpr int32 Hold=16;
    if(Local<2*Hold)
    {
        const int32 Level=1+Local/Hold;
        if(Local%Hold==0)
        {
            Horse->SetForcedLOD(Level+1);
            if(!Local)
                UE_LOG(LogTemp,Display,TEXT("HORSE_REVIEW mean wall %.2f ms/frame including cuts and readbacks"),
                    (FPlatformTime::Seconds()-StartTime)*1000./(Shot+Settle*(UE_ARRAY_COUNT(Takes)-1)));
        }
        if(Local%Hold==Hold-1)
        {
            if(Horse->GetPredictedLODLevel()!=Level) return Fail(TEXT("reduced skin"));
            FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("BayLOD%d.png"),Level),false,false);
        }
        return;
    }
    // Keep both portraits outside the moving sequence. The near view puts
    // individual fibres and the short coat in the same shot in both lights.
    Local-=2*Hold;
    constexpr int32 PortraitFrames=40;
    if(Local<2*PortraitFrames)
    {
        const bool bMane=Local>=PortraitFrames;
        const int32 Frame=Local%PortraitFrames;
        if(Frame==0)
        {
            auto* Idle=LoadObject<UAnimSequence>(nullptr,TEXT("/Game/Figures/ValeHorse_Idle.ValeHorse_Idle"));
            if(!Idle) return Fail(TEXT("portrait idle"));
            Horse->SetForcedLOD(1);
            Horse->PlayAnimation(Idle,true);
            Horse->SetPlayRate(0.f);
            Horse->SetPosition(1.f,false);
            const FVector Origin(-177.25,25.56,10.018);
            Horse->SetWorldLocationAndRotation(Origin*Survey::WorldScale,FRotator(0.,90.,0.));
            const FVector Aim=Origin+(bMane?FVector(.13,.70,1.82):FVector(.09,1.02,1.84));
            const FVector Eye=Aim+(bMane?FVector(.39,.045,.046):FVector(1.05,.56,.05));
            GetPawn()->SetActorLocation((Eye-FVector::UpVector*.77)*Survey::WorldScale,false,nullptr,ETeleportType::TeleportPhysics);
            SetControlRotation((Aim-Eye).Rotation());
            PlayerCameraManager->SetGameCameraCutThisFrame();
        }
        if(Frame==PortraitFrames-1)
        {
            if(Horse->GetPredictedLODLevel()!=0) return Fail(TEXT("portrait LOD"));
            FScreenshotRequest::RequestScreenshot(bMane?TEXT("BayMane.png"):TEXT("BayHead.png"),false,false);
        }
        return;
    }
    UE_LOG(LogTemp,Display,TEXT("HORSE_REVIEW PASS frames=%d"),Shot);
    FPlatformMisc::RequestExit(false);
}
