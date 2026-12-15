#include "Explorer.h"
#include "FigureMovement.h"
#include "GroundsMode.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "UnrealClient.h"

// Record actual camera frames. The player looks aside long enough for
// the two street angels to move, then surveys the crypt from the aisle.
void ARoamController::InspectFigures()
{
    constexpr int32 Lead=30, StreetFrames=330, Settle=34, CryptFrames=330;
    const int32 Frame=++InspectionFrame;
    auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
    if(Frame==1)
    {
        bMinimap=false;
        SetLighting(FParse::Param(FCommandLine::Get(),TEXT("AuditNight")));
        GetCharacter()->GetCharacterMovement()->SetMovementMode(MOVE_Flying);
    }
    const int32 Shot=Frame-Lead;
    auto Check=[this](bool Crypt)
    {
        for(TActorIterator<AActor> It(GetWorld());It;++It)
        {
            auto* Group=It->FindComponentByClass<UFigureMovement>();
            if(Group && Group->IsCrypt()==Crypt) return Group->CheckReview();
        }
        return false;
    };
    auto Fade=[](double V)
    {
        const double F=FMath::Clamp(V,0.,1.);
        return F*F*(3.-2.*F);
    };
    const bool Below=Shot>=StreetFrames;
    if(Shot==StreetFrames)
    {
        if(!Check(false)) UE_LOG(LogTemp,Error,TEXT("FIGURE_REEL FAIL ward"));
        Mode->SetRoom(EOrraRoom::Tomb);
        PlayerCameraManager->SetGameCameraCutThisFrame();
    }
    const int32 N=Below?Shot-StreetFrames-Settle:Shot;
    if(N>=CryptFrames && Below)
    {
        const bool Good=Check(true) && Check(false);
        UE_LOG(LogTemp,Display,TEXT("FIGURE_REEL %s"),Good?TEXT("PASS"):TEXT("FAIL crypt"));
        FPlatformMisc::RequestExit(false);
        return;
    }
    FVector Position;
    FRotator Aim;
    if(!Below)
    {
        const double Away=Fade((N-152.)/45.)-Fade((N-224.)/48.);
        const double Pull=Fade((N-34.)/115.);
        const double Look=Fade((N-236.)/78.);
        Position=FVector(-59.08-1.34*Pull+1.15*Look,-191.01+.64*Pull-1.29*Look,
                         40.97-.032*Pull);
        Aim=FRotator(-5.75-2.5*Pull+5.*Look,4.4+96.*Away-12.*Look,0.);
    }
    else
    {
        const double Look=Fade((N-90.)/68.)-Fade((N-163.)/94.);
        const double Return=Fade((N-166.)/93.)-Fade((N-259.)/69.);
        const double Walk=Fade(N/320.);
        Position=Orra::Origin(EOrraRoom::Tomb)+FVector(-1.52+13.9*Walk,.34*Walk,.925);
        Aim=FRotator(1.4-4.6*(Look+Return),63.*Look-62.*Return,0.);
    }
    GetPawn()->SetActorLocation(Position*Survey::WorldScale,false,nullptr,ETeleportType::TeleportPhysics);
    SetControlRotation(Aim);
    if(N<0) return;
    const int32 I=Below?StreetFrames+N:N;
    if(!FParse::Param(FCommandLine::Get(),TEXT("FigureStills")) || I%30==0)
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("WyndFigures%03d.png"),I),false,false);
}

