#include "GroundsMode.h"
#include "Explorer.h"
#include "Survey.h"
#include "Engine/World.h"

AGroundsMode::AGroundsMode()
{
    DefaultPawnClass=nullptr;
    HUDClass=ASurveyHUD::StaticClass();
    PlayerControllerClass=ARoamController::StaticClass();
}

void AGroundsMode::StartPlay()
{
    UWorld* World=GetWorld();
    BuildWorld();
    auto* PC=World->GetFirstPlayerController();
    if (PC)
    {
        FActorSpawnParameters Params;
        Params.SpawnCollisionHandlingOverride=ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        auto* Pawn=World->SpawnActor<AWalker>(Survey::OverlookSpawn(),FRotator::ZeroRotator,Params);
        PC->Possess(Pawn);
        PC->SetControlRotation(Survey::OverlookView());
    }
    Super::StartPlay();
}
