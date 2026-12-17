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
    const bool Steps=FParse::Param(FCommandLine::Get(),TEXT("WyndSteps"));
    auto Check=[this,Steps](bool Crypt)
    {
        for(TActorIterator<AActor> It(GetWorld());It;++It)
        {
            auto* Group=It->FindComponentByClass<UFigureMovement>();
            if(Group && Group->IsCrypt()==Crypt) return Steps?Group->CheckStairs():Group->CheckReview();
        }
        return false;
    };
    auto Fade=[](double V)
    {
        const double F=FMath::Clamp(V,0.,1.);
        return F*F*(3.-2.*F);
    };
    if(Steps)
    {
        constexpr int32 Count=510;
        if(Shot>=Count)
        {
            const bool Good=Check(false);
            UE_LOG(LogTemp,Display,TEXT("WYND_STAIR_REEL %s"),Good?TEXT("PASS"):TEXT("FAIL"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        const double Track=Fade((Shot-12.)/167.)-Fade((Shot-225.)/136.);
        const double Return=Fade((Shot-294.)/215.);
        const FVector UpHill=FVector(24.,2.,0.).GetSafeNormal();
        const FVector Side=FVector::UpVector^UpHill;
        const FVector Base(-48.,-190.,40.25);
        const FVector Eye=Base+UpHill*(-5.32+3.71*Track-3.34*Return)+Side*(.33-2.08*Track+.97*Return)+
                          FVector::UpVector*(1.37+.22*Track-.23*Return);
        const FVector Target=Base+UpHill*(-.82+4.2*Track-3.06*Return)+Side*(Return*.76)+
                             FVector::UpVector*(.86+.96*Track-.22*Return);
        // The first-person camera sits 77 cm above the capsule origin.
        GetPawn()->SetActorLocation((Eye-FVector::UpVector*.77)*Survey::WorldScale,false,nullptr,ETeleportType::TeleportPhysics);
        SetControlRotation((Target-Eye).Rotation());
        if(Shot>=0 && (!FParse::Param(FCommandLine::Get(),TEXT("FigureStills")) || Shot%30==0))
            FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("WyndSteps%03d.png"),Shot),false,false);
        return;
    }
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
        const double Away=Fade((N-189.)/38.)-Fade((N-246.)/42.);
        const double Pull=Fade((N-16.)/112.);
        const double Look=Fade((N-242.)/84.);
        Position=FVector(-59.08-1.58*Pull+1.21*Look,-191.01-1.54*Pull+1.08*Look,
                         41.05-.09*Pull);
        Aim=FRotator(-5.75-1.6*Pull+4.*Look,4.4+26.*Pull+71.*Away-29.*Look,0.);
    }
    else
    {
        const double Look=Fade((N-90.)/68.)-Fade((N-163.)/94.);
        const double Return=Fade((N-166.)/93.)-Fade((N-259.)/69.);
        const double Walk=Fade(N/320.);
        Position=Orra::ToWorld(EOrraRoom::Tomb,FVector(-1.52+13.9*Walk,.34*Walk,.925));
        Aim=FRotator(1.4-4.6*(Look+Return),Orra::Yaw(EOrraRoom::Tomb)+63.*Look-62.*Return,0.);
    }
    GetPawn()->SetActorLocation(Position*Survey::WorldScale,false,nullptr,ETeleportType::TeleportPhysics);
    SetControlRotation(Aim);
    if(N<0) return;
    const int32 I=Below?StreetFrames+N:N;
    if(!FParse::Param(FCommandLine::Get(),TEXT("FigureStills")) || I%30==0)
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("WyndFigures%03d.png"),I),false,false);
}

