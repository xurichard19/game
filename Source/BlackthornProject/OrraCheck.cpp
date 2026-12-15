#include "Explorer.h"
#include "Audio.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "GroundsMode.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Misc/CommandLine.h"
#include "UnrealClient.h"

// Same doors, floor collision and movement component as a real visit.
// -OrraReview captures the room sequence. -OrraWalk also uses both stairs
// end to end and times a full pan in each occupied room.
void ARoamController::InspectChurch()
{
    static const bool Walk=FParse::Param(FCommandLine::Get(),TEXT("OrraWalk"));
    static const bool Night=FParse::Param(FCommandLine::Get(),TEXT("AuditNight"));
    enum Visit { Still, Porch, Enter, Pan, Down, Up, Return, Leave };
    struct FStop { const TCHAR* Name; double X,Y,Pitch,Yaw; Visit Action=Still; };
    static const FStop Stops[]={
        {TEXT("Porch"),123.,135.25,9.,90.,Porch},
        {TEXT("Nave"),2.55,0.,10.,0.,Enter},
        {TEXT("Procession"),18.35,-2.47,12.,4.,Pan},
        {TEXT("Arcade"),23.7,13.25,15.,-33.},
        {TEXT("Vault"),19.8,.11,57.,0.},
        {TEXT("Crossing"),40.,1.6,16.,-4.},
        {TEXT("Dome"),47.,-.6,82.,0.},
        {TEXT("Choir"),56.,-3.5,13.,15.},
        {TEXT("Rose"),70.,-1.34,62.,8.},
        {TEXT("Altar"),64.9,-1.07,5.,14.},
        {TEXT("WestDoor"),32.,0.,12.,180.},
        {TEXT("Threshold"),55.,12.9,5.,90.},
        {TEXT("CryptDoor"),55.,16.1,5.,90.},
        {TEXT("Descent"),-34.2,0.,-27.,0.,Down},
        {TEXT("Steps"),-17.,-.78,-24.,3.},
        {TEXT("Damp"),-17.9,-.3,-4.,-41.},
        {TEXT("Arrival"),-3.5,0.,5.,0.},
        {TEXT("Tomb"),2.,0.,9.,0.,Pan},
        {TEXT("Monument"),12.5,-3.6,13.,15.},
        {TEXT("Vigil"),25.,-3.5,-3.,74.},
        {TEXT("Recess"),17.8,9.2,7.,-46.},
        {TEXT("Wall"),17.45,9.46,5.,62.},
        {TEXT("Burials"),8.51,-9.84,2.,-19.},
        {TEXT("Return"),11.,0.,8.,180.},
        {TEXT("Climb"),-2.8,0.,24.,180.,Up},
        {TEXT("Landing"),-34.,0.,6.,180.},
        {TEXT("Aisle"),55.,16.7,9.,-90.,Return},
        {TEXT("Exit"),2.52,0.,16.,180.},
        {TEXT("Outside"),123.,136.6,-6.,-90.,Leave}
    };
    static int Index=0,T=0;
    static bool Failed=false;
    static double Last=0.;
    static TArray<double> Times;
    auto Fail=[&](const TCHAR* What)
    {
        UE_LOG(LogTemp,Error,TEXT("ORRA_CHECK FAIL %s stop=%d"),What,Index);
        Failed=true;
        FPlatformMisc::RequestExit(false);
    };
    if(Failed) return;
    const int Frame=++InspectionFrame;
    if(Frame==1)
    {
        bMinimap=false;
        SetLighting(Night);
        Preferences.Rain=2;
        if(!FinishTravel(Orra::Pin()*Survey::WorldScale,{3.,90.,0.})) Fail(TEXT("map"));
        const auto Samples=Orra::GateSound();
        TArray<uint8> Wave;
        SerializeWaveFile(Wave,reinterpret_cast<const uint8*>(Samples.GetData()),Samples.Num()*sizeof(int16),1,Orra::SampleRate);
        if(!FFileHelper::SaveArrayToFile(Wave,*(FPaths::ProjectSavedDir()/TEXT("WestDoor.wav"))))
            Fail(TEXT("hinge sound"));
    }
    if(Frame<15) return;
    if(Frame==15 && FacingWestDoor()) { Fail(TEXT("pin admits entry")); return; }
    if(Index==0 && Walk && GetPawn()->GetActorLocation().Y<13521.)
    {
        if(Frame>240) { Fail(TEXT("approach")); return; }
        GetCharacter()->AddMovementInput(FVector::RightVector);
        return;
    }
    if(Index==UE_ARRAY_COUNT(Stops))
    {
        if(Room()!=EOrraRoom::Outside) Fail(TEXT("exit"));
        else
        {
            UE_LOG(LogTemp,Display,TEXT("ORRA_CHECK PASS visits=%d walk=%d"),Index,int(Walk));
            FPlatformMisc::RequestExit(false);
        }
        return;
    }
    const auto& Stop=Stops[Index];
    const FRotator View(Stop.Pitch,Stop.Yaw,0.);
    const bool Turning=Walk && Stop.Action==Pan;
    const bool Flight=Walk && (Stop.Action==Down || Stop.Action==Up);
    auto Local=[this](){return GetPawn()->GetActorLocation()/Survey::WorldScale-Orra::Origin(Room());};
    if(T==0)
    {
        if(Stop.Action==Enter || Stop.Action==Down || Stop.Action==Return || Stop.Action==Leave)
        {
            // Exercise the same input, fade and teleport as manual play.
            static int DoorTime=0;
            if(DoorTime==0)
            {
                if(!DoorPrompt()) { Fail(TEXT("prompt")); return; }
                Press(EKeys::E,true);
            }
            if(DoorTime==2) Press(EKeys::E,false);
            if(Stop.Action==Enter)
            {
                if(DoorTime==47 || DoorTime==98 || DoorTime==177)
                {
                    if(Room()!=EOrraRoom::Outside || WestOpening<=0.f) { Fail(TEXT("hinges")); return; }
                    const TCHAR* FrameName=DoorTime==47?TEXT("Latch.png"):DoorTime==98?TEXT("Opening.png"):TEXT("Open.png");
                    FScreenshotRequest::RequestScreenshot(FrameName,false,false);
                }
                if(FParse::Param(FCommandLine::Get(),TEXT("OrraFilm")) && DoorTime%2==0)
                    FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Swing%03d.png"),DoorTime/2),false,false);
            }
            if(++DoorTime<(Stop.Action==Enter?276:55)) return;
            DoorTime=0;
            const EOrraRoom Expected=Stop.Action==Leave?EOrraRoom::Outside:
                                     Stop.Action==Down?EOrraRoom::Tomb:EOrraRoom::Nave;
            if(Room()!=Expected) { Fail(TEXT("door")); return; }
            SetControlRotation(View);
        }
        else if(Stop.Action==Porch && Walk) SetControlRotation(View);
        else
        {
            double Z=Room()==EOrraRoom::Outside?Orra::Porch().Z:
                     Room()==EOrraRoom::Tomb?Orra::Stair(Stop.X)+1.:1.;
            if(!FinishTravel((Orra::Origin(Room())+FVector(Stop.X,Stop.Y,Z))*Survey::WorldScale,View))
            { Fail(TEXT("pose")); return; }
        }
    }
    if(T==34)
    {
        const FVector P=Local();
        if(Stop.Action==Porch)
        {
            SetControlRotation(FRotator(0.,-90.,0.));
            const bool Away=DoorPrompt()!=nullptr;
            SetControlRotation(View);
            if(Away || !FacingWestDoor()) { Fail(TEXT("west door approach")); return; }
        }
        UE_LOG(LogTemp,Display,TEXT("ORRA_POSE %s %s"),Stop.Name,*P.ToString());
        if(FVector::Dist2D(P,{Stop.X,Stop.Y,0.})>.52 ||
           !GetCharacter()->GetCharacterMovement()->IsMovingOnGround())
        { Fail(TEXT("floor")); return; }
        FScreenshotRequest::RequestScreenshot(FString(Stop.Name)+TEXT(".png"),false,false);
    }
    if(T>=40 && Walk && Stop.Action==Enter)
    {
        // Walk the full aisle and turn right at the compass. Door checks
        // alone would miss an obstruction between the pews and the crypt.
        const FVector P=Local();
        if(T>1040 || FMath::Abs(P.Z-.90)>.12) { Fail(TEXT("aisle")); return; }
        if(P.X<54.95)
        {
            GetCharacter()->AddMovementInput(FVector::ForwardVector);
            ++T;
            return;
        }
        if(P.Y<16.2)
        {
            if(GetControlRotation().Vector().Y<.9)
            {
                GetCharacter()->GetCharacterMovement()->StopMovementImmediately();
                SetControlRotation(FRotator(0.,90.,0.));
            }
            GetCharacter()->AddMovementInput(FVector::RightVector);
            ++T;
            return;
        }
        if(!DoorPrompt()) { Fail(TEXT("aisle door")); return; }
        UE_LOG(LogTemp,Display,TEXT("ORRA_AISLE PASS %s"),*P.ToString());
    }
    if(T>=40 && Flight)
    {
        const double Dir=Stop.Action==Down?1.:-1.;
        const auto P=Local();
        if(T>660 || FMath::Abs(P.Z-Orra::Stair(P.X)-.9)>.26)
        { Fail(TEXT("stairs")); return; }
        if(Dir>0.?P.X<1.3:P.X> -33.55)
        {
            GetCharacter()->AddMovementInput(FVector(Dir,0.,0.));
            ++T;
            return;
        }
        UE_LOG(LogTemp,Display,TEXT("ORRA_STAIR PASS dir=%.0f frames=%d"),Dir,T-40);
    }
    if(T>=40 && Turning)
    {
        const double Now=FPlatformTime::Seconds();
        if(T==40) Times.Reset();
        if(T>40) Times.Add((Now-Last)*1000.);
        Last=Now;
        SetControlRotation(FRotator(8.,T-40.,0.));
        if(T<400){ ++T; return; }
        Times.Sort();
        double Mean=0.;
        for(double Time:Times) Mean+=Time/Times.Num();
        UE_LOG(LogTemp,Display,TEXT("ORRA_PAN %s mean=%.2fms p95=%.2fms"),Stop.Name,Mean,Times[341]);
    }
    if(++T>40) { ++Index; T=0; }
}
