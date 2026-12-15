#include "GroundsMode.h"
#include "Explorer.h"
#include "Survey.h"
#include "Engine/World.h"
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
        const FVector Start=Cast?FVector(-58.855,-190.99,41.05)*Survey::WorldScale:Survey::MarketSpawn();
        auto* Pawn=World->SpawnActor<AWalker>(Start,FRotator::ZeroRotator,Params);
        PC->Possess(Pawn);
        PC->SetControlRotation(Cast?FRotator(-5.3,4.4,0.):Survey::MarketView());
    }
    Super::StartPlay();
}
