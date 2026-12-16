#include "GroundsMode.h"
#include "Explorer.h"
#include "Survey.h"
#include "Engine/World.h"
#include "Engine/AssetManager.h"
#include "Engine/StreamableManager.h"
#include "ValeLoadingScreen.h"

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
            Pawn->SetActorLocation((Orra::Origin(Room)+FVector(-1.52,0.,1.02))*Survey::WorldScale,
                false,nullptr,ETeleportType::TeleportPhysics);
            PC->SetControlRotation(FRotator(1.,0.,0.));
        }
    }
    Super::StartPlay();
}

AActor* AGroundsMode::SpawnStaticGroup(FVector Origin,FRotator Rotation)
{
    auto* Group=GetWorld()->SpawnActor<AActor>();
    if(!Group) return nullptr;
    auto* Root=NewObject<USceneComponent>(Group);
    Root->SetMobility(EComponentMobility::Static);
    Group->SetRootComponent(Root);
    Root->SetWorldLocationAndRotation(Origin*Survey::WorldScale,Rotation);
    Root->RegisterComponent();
    return Group;
}

void AGroundsMode::PrepareInteriors(FVector Position)
{
    PrepareWynd(Position);
    // Stream on approach, retaining the kit across room changes and short
    // retreats. Only entering a door creates lights, actors and collision.
    auto Warm=[this,Position](TSharedPtr<FStreamableHandle>& Assets,FVector Gate,
                         const TCHAR* Material,std::initializer_list<const TCHAR*> Models)
    {
        const double Range=FVector::DistSquared(Position,Gate*Survey::WorldScale);
        if(Range>FMath::Square(38.*Survey::WorldScale)) { Assets.Reset(); return; }
        if(Assets || Range>FMath::Square(19.*Survey::WorldScale)) return;
        TArray<FSoftObjectPath> Paths;
        Paths.Reserve(Models.size()+1);
        Paths.Emplace(Material);
        if(&Assets==&KeepAssets) Paths.Emplace(TEXT("/Game/Figures/ValeHeadsman_Steps.ValeHeadsman_Steps"));
        for(const TCHAR* Key:Models)
            Paths.Emplace(FString::Printf(TEXT("/Game/Workshop/Vale%s.Vale%s"),Key,Key));
        Assets=UAssetManager::GetStreamableManager().RequestAsyncLoad(MoveTemp(Paths));
    };
    Warm(KeepAssets,BlackKeep::Gate(),TEXT("/Game/Materials/M_WyndFlame.M_WyndFlame"),{
        TEXT("StairSconce"),TEXT("StairVault"),TEXT("FeastBay"),TEXT("FeastBoard"),
        TEXT("FeastBorder"),TEXT("FeastEnds"),TEXT("FeastFlags"),TEXT("FeastPass"),
        TEXT("FeastPier"),TEXT("FeastSupper"),TEXT("FeastWall"),TEXT("FeastWheel"),
        TEXT("CourtArcade"),TEXT("CourtCrown"),TEXT("CourtDoor"),TEXT("CourtPier"),
        TEXT("CourtRoof"),TEXT("CourtScreen"),TEXT("CourtTruss"),TEXT("CourtWall"),
        TEXT("SeatBrazier"),TEXT("SeatCrest"),TEXT("SeatDais"),TEXT("SeatRunner"),
        TEXT("SeatStandard"),TEXT("SeatThrone"),TEXT("GaolVault"),TEXT("GaolPier"),
        TEXT("GaolLamp"),TEXT("GaolCell"),TEXT("GaolOpen"),TEXT("GaolEntry"),
        TEXT("GaolWatch"),TEXT("GaolSluice"),TEXT("YardFlags"),TEXT("YardGate"),
        TEXT("YardEdge"),TEXT("YardStage"),TEXT("YardScars"),TEXT("YardRidge"),
        TEXT("YardSky"),TEXT("YardRelics"),TEXT("YardOssuary")
    });
    Warm(ChurchAssets,Orra::West(),TEXT("/Game/Materials/M_Orra.M_Orra"),{
        TEXT("OrraMarble"),TEXT("OrraIntarsia"),TEXT("OrraDome"),TEXT("OrraVault"),
        TEXT("OrraOpus"),TEXT("OrraCompass"),TEXT("OrraEast"),TEXT("OrraNarthex"),
        TEXT("OrraCryptDoor"),TEXT("OrraPier"),TEXT("OrraArcade"),TEXT("OrraAisle"),
        TEXT("OrraPew"),TEXT("OrraMissal"),TEXT("OrraVotive"),TEXT("OrraPricket"),
        TEXT("OrraBaldachin"),TEXT("OrraAltar"),TEXT("OrraReredos"),TEXT("OrraFlags"),
        TEXT("OrraCrypt"),TEXT("OrraCryptStair"),TEXT("OrraShrine"),TEXT("OrraVotives"),
        TEXT("OrraSpalls")
    });
}
