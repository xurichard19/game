#include "GroundsMode.h"
#include "FigureMovement.h"
#include "Explorer.h"
#include "Survey.h"
#include "Engine/World.h"
#include "Engine/AssetManager.h"
#include "Engine/StreamableManager.h"
#include "ValeLoadingScreen.h"
#if WITH_EDITOR
#include "Materials/MaterialInterface.h"
#include "MaterialShared.h"
#include "ShaderCore.h"
#endif

AGroundsMode::AGroundsMode()
{
    DefaultPawnClass=nullptr;
    HUDClass=ASurveyHUD::StaticClass();
    PlayerControllerClass=ARoamController::StaticClass();
}

void AGroundsMode::StartPlay()
{
    UWorld* World=GetWorld();
    FValeLoadingScreen LoadingScreen(*World);
    BuildWorld();
    auto* PC=World->GetFirstPlayerController();
    if (PC)
    {
        FActorSpawnParameters Params;
        Params.SpawnCollisionHandlingOverride=ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        const bool Cast=FParse::Param(FCommandLine::Get(),TEXT("ValeCast"));
        const bool Steps=Cast && FParse::Param(FCommandLine::Get(),TEXT("WyndSteps"));
        const FVector Start=Steps?FVector(-53.64,-190.18,41.11)*Survey::WorldScale:
            Cast?FVector(-58.855,-190.99,41.05)*Survey::WorldScale:Survey::MarketSpawn();
        auto* Pawn=World->SpawnActor<AWalker>(Start,FRotator::ZeroRotator,Params);
        PC->Possess(Pawn);
        PC->SetControlRotation(Steps?FRotator(-6.,3.6,0.):Cast?FRotator(-5.3,4.4,0.):Survey::MarketView());
        if(FParse::Param(FCommandLine::Get(),TEXT("ValeCrypt")))
        {
            SetRoom(EOrraRoom::Tomb);
            Pawn->SetActorLocation(Orra::ToWorld(Room,FVector(-1.52,0.,1.02))*Survey::WorldScale,
                false,nullptr,ETeleportType::TeleportPhysics);
            PC->SetControlRotation(FRotator(1.,Orra::Yaw(Room),0.));
        }
    }
    Super::StartPlay();
}

AActor* AGroundsMode::SpawnStaticGroup(FVector Origin,FRotator Rotation,FVector Scale)
{
    auto* Group=GetWorld()->SpawnActor<AActor>();
    if(!Group) return nullptr;
    auto* Root=NewObject<USceneComponent>(Group);
    Root->SetMobility(EComponentMobility::Static);
    Group->SetRootComponent(Root);
    Root->SetWorldLocationAndRotation(Origin*Survey::WorldScale,Rotation);
    Root->SetWorldScale3D(Scale);
    Root->RegisterComponent();
    return Group;
}

TSharedPtr<FStreamableHandle> AGroundsMode::StreamRoom(TArray<FSoftObjectPath>&& Paths)
{
    auto& Loader=UAssetManager::GetStreamableManager();
#if WITH_EDITOR
    // Queue editor shader work as soon as the materials arrive. Waiting
    // for all furniture and audio first costs most of a short approach.
    TArray<FSoftObjectPath> Materials;
    Paths.RemoveAll([&Materials](const FSoftObjectPath& Path)
    {
        if(!Path.GetLongPackageName().StartsWith(TEXT("/Game/Materials/"))) return false;
        Materials.Add(Path);
        return true;
    });
    auto Surfaces=Loader.RequestAsyncLoad(MoveTemp(Materials),[](TSharedPtr<FStreamableHandle> Loaded)
    {
        Loaded->ForEachLoadedAsset([](UObject* Asset)
        {
            if(auto* Material=Cast<UMaterialInterface>(Asset))
                if(auto* Resource=Material->GetMaterialResource(GMaxRHIShaderPlatform);
                   Resource && !Resource->IsGameThreadShaderMapComplete())
                    Resource->SubmitCompileJobs_GameThread(EShaderCompileJobPriority::High);
        });
    },FStreamableManager::AsyncLoadHighPriority);
    auto Fittings=Loader.RequestAsyncLoad(MoveTemp(Paths));
    return Loader.CreateCombinedHandle({Surfaces,Fittings});
#else
    return Loader.RequestAsyncLoad(MoveTemp(Paths));
#endif
}

void AGroundsMode::PrepareInteriors(FVector Position)
{
    PrepareWynd(Position);
    // Stream on approach, retaining the kit across room changes and short
    // retreats. The exposed cliff and its watch are part of the landscape.
    auto Warm=[this,Position](TSharedPtr<FStreamableHandle>& Assets,FVector Gate,
                         const TCHAR* Asset,std::initializer_list<const TCHAR*> Models,double Near=19.)
    {
        const double Range=FVector::DistSquared(Position,Gate*Survey::WorldScale);
        if(Range>FMath::Square((Near+19.)*Survey::WorldScale)) { Assets.Reset(); return; }
        if(Assets || Range>FMath::Square(Near*Survey::WorldScale)) return;
        TArray<FSoftObjectPath> Paths;
        Paths.Reserve(Models.size()+(&Assets==&KeepAssets?3:1));
        Paths.Emplace(Asset);
        if(&Assets==&KeepAssets)
        {
            Paths.Emplace(TEXT("/Game/Materials/M_KeepStandard.M_KeepStandard"));
            Paths.Emplace(TEXT("/Game/Audio/WyndFire.WyndFire"));
        }
        for(const TCHAR* Key:Models)
            Paths.Emplace(FString::Printf(TEXT("/Game/Workshop/Vale%s.Vale%s"),Key,Key));
        Assets=(&Assets==&KeepAssets || &Assets==&ChurchAssets)?StreamRoom(MoveTemp(Paths)):
            UAssetManager::GetStreamableManager().RequestAsyncLoad(MoveTemp(Paths));
    };
    Warm(FordAssets,Survey::FordPin()/Survey::WorldScale,TEXT("/Game/Figures/ValeSorcerer_Steps.ValeSorcerer_Steps"),{},82.);
    if(!FordMage && FordAssets && FordAssets->HasLoadCompleted())
    {
        FordMage=SpawnStaticGroup(FVector::ZeroVector);
        UFigureMovement::AtFord(FordMage);
    }
    if(!FordAssets && FordMage)
    {
        FordMage->Destroy();
        FordMage=nullptr;
    }
    // The outer road sees the west ledge independently of the gate.
    Warm(WatchAssets,Survey::Postern(),TEXT("/Game/Figures/ValeHeadsman_Steps.ValeHeadsman_Steps"),
        {TEXT("YardRelics"),TEXT("YardOssuary")},77.);
    if(!CliffWatch && WatchAssets && WatchAssets->HasLoadCompleted()) PostExecutioner();
    if(!WatchAssets && CliffWatch)
    {
        CliffWatch->Destroy();
        CliffWatch=nullptr;
    }
    Warm(KeepAssets,BlackKeep::Gate(),TEXT("/Game/Materials/M_WyndFlame.M_WyndFlame"),{
        TEXT("StairSconce"),TEXT("StairVault"),TEXT("FeastBoard"),
        TEXT("GrandFlanks"),TEXT("GrandVault"),TEXT("GrandCornice"),TEXT("GrandRail"),
        TEXT("GrandEnds"),TEXT("GrandInlay"),TEXT("GrandCorona"),
        TEXT("RoyalScreen"),TEXT("PorterScreen"),
        TEXT("FeastBorder"),TEXT("FeastFlags"),TEXT("FeastPass"),
        TEXT("FeastPier"),TEXT("FeastSupper"),TEXT("FeastWall"),TEXT("FeastWheel"),
        TEXT("CourtArcade"),TEXT("CourtCrown"),TEXT("CourtDoor"),TEXT("CourtPier"),
        TEXT("CourtRoof"),TEXT("CourtScreen"),TEXT("CourtTruss"),TEXT("CourtWall"),
        TEXT("SeatBrazier"),TEXT("SeatCrest"),TEXT("SeatDais"),TEXT("SeatRunner"),
        TEXT("SeatStandard"),TEXT("SeatThrone"),TEXT("GaolVault"),TEXT("GaolPier"),
        TEXT("GaolLamp"),TEXT("GaolCell"),TEXT("GaolOpen"),TEXT("GaolEntry"),
        TEXT("GaolWatch"),TEXT("GaolSluice"),TEXT("KeepLink"),
        TEXT("GaolWard"),TEXT("CellarCross"),TEXT("CellarDoor"),
        TEXT("ViseEast"),TEXT("ViseWest"),TEXT("Turnpike"),
        TEXT("TowerBelfry"),TEXT("TowerCentre"),TEXT("TowerCrown"),TEXT("TowerLeft"),
        TEXT("TowerLoom"),TEXT("TowerMews"),TEXT("TowerOrrery"),TEXT("TowerPhysic"),
        TEXT("TowerPorter"),TEXT("TowerRight"),TEXT("TowerShell"),TEXT("TowerVigil"),
        TEXT("PrivyAltar"),TEXT("PrivyBath"),TEXT("PrivyBeam"),TEXT("PrivyBed"),
        TEXT("PrivyBlue"),TEXT("PrivyCabinet"),TEXT("PrivyChair"),TEXT("PrivyChess"),
        TEXT("PrivyCoffer"),TEXT("PrivyFire"),TEXT("PrivyFont"),TEXT("PrivyGate"),
        TEXT("PrivyHart"),TEXT("PrivyLamp"),TEXT("PrivyPew"),TEXT("PrivyRecord"),
        TEXT("PrivyRug"),TEXT("PrivySeal"),TEXT("PrivyShelf"),TEXT("PrivySupper"),
        TEXT("PrivyTile"),TEXT("PrivyWall"),TEXT("PrivyWindow"),TEXT("CellarArch"),
        TEXT("CellarBay"),TEXT("CellarBridge"),TEXT("CellarCasks"),TEXT("CellarDocket"),
        TEXT("CellarLight"),TEXT("CellarScreen"),TEXT("CellarSeizure"),TEXT("CellarStores"),
        TEXT("CellarTithe"),TEXT("CellarVintner"),TEXT("CellarWall"),TEXT("HouseholdWest"),
        TEXT("HouseholdEast"),TEXT("BakeHouse"),TEXT("Kitchen"),TEXT("Buttery"),
        TEXT("Constable"),TEXT("Council"),TEXT("Accounts"),TEXT("PegRail"),TEXT("RoomRug")
    },40.);
    // Build one hidden section per frame on the approach. Leave the
    // outdoor floor and lighting untouched until the latch is pressed.
    const double Distance=FVector::DistSquared(Position,BlackKeep::Gate()*Survey::WorldScale);
    if(Distance>FMath::Square(24.*Survey::WorldScale))
    {
        if(!KeepBays.IsEmpty()) ReleaseKeep();
    }
    else if(KeepAssets && KeepAssets->HasLoadCompleted() && Distance<FMath::Square(16.*Survey::WorldScale)
            && (!KeepBays.IsEmpty() || Distance>FMath::Square(6.*Survey::WorldScale)))
        BuildKeep(true);
    Warm(ChurchAssets,Orra::West(),TEXT("/Game/Materials/M_Orra.M_Orra"),{
        TEXT("OrraMarble"),TEXT("OrraIntarsia"),TEXT("OrraDome"),TEXT("OrraVault"),
        TEXT("OrraOpus"),TEXT("OrraCompass"),TEXT("OrraEast"),TEXT("OrraNarthex"),
        TEXT("OrraCryptDoor"),TEXT("OrraCryptL"),TEXT("OrraCryptR"),TEXT("OrraAisleDoor"),
        TEXT("OrraPier"),TEXT("OrraArcade"),TEXT("OrraAisle"),
        TEXT("OrraPew"),TEXT("OrraMissal"),TEXT("OrraVotive"),TEXT("OrraPricket"),
        TEXT("OrraBaldachin"),TEXT("OrraAltar"),TEXT("OrraReredos"),TEXT("OrraFlags"),
        TEXT("OrraCrypt"),TEXT("OrraCryptStair"),TEXT("OrraShrine"),TEXT("OrraVotives"),
        TEXT("OrraSpalls")
    },32.);
}
