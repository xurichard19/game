#include "Explorer.h"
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
    struct FStop { const TCHAR* Name; double X,Y,Pitch,Yaw; };
    static const FStop Stops[]={
        {TEXT("Porch"),123.,136.68,14.,90.},
        {TEXT("Nave"),2.55,0.,10.,0.},
        {TEXT("Procession"),15.8,-2.27,9.,4.},
        {TEXT("Arcade"),18.3,10.15,13.,-34.},
        {TEXT("Vault"),26.8,.11,54.,0.},
        {TEXT("Crossing"),38.,1.6,14.,-5.},
        {TEXT("Choir"),46.,-3.35,10.,20.},
        {TEXT("Rose"),49.8,0.,49.,0.},
        {TEXT("WestDoor"),23.,0.,12.,180.},
        {TEXT("Threshold"),44.,9.31,5.,90.},
        {TEXT("CryptDoor"),44.,12.1,5.,90.},
        {TEXT("Descent"),-34.2,0.,-27.,0.},
        {TEXT("Steps"),-17.,-.78,-24.,3.},
        {TEXT("Arrival"),-3.5,0.,5.,0.},
        {TEXT("Tomb"),2.,0.,9.,0.},
        {TEXT("Monument"),12.5,-3.6,13.,15.},
        {TEXT("Vigil"),25.,-3.5,-3.,74.},
        {TEXT("Recess"),17.8,9.2,7.,-46.},
        {TEXT("Return"),11.,0.,8.,180.},
        {TEXT("Climb"),-2.8,0.,24.,180.},
        {TEXT("Landing"),-34.,0.,6.,180.},
        {TEXT("Aisle"),44.,12.3,9.,-90.},
        {TEXT("Exit"),2.52,0.,16.,180.},
        {TEXT("Outside"),123.,136.6,-6.,-90.}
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
    }
    if(Frame<15) return;
    if(Index==0 && Walk && GetPawn()->GetActorLocation().Y<13650.)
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
    const bool Pan=Walk && (Index==2 || Index==14);
    const bool Flight=Walk && (Index==11 || Index==19);
    auto Local=[this](){return GetPawn()->GetActorLocation()/Survey::WorldScale-Orra::Origin(Room());};
    if(T==0)
    {
        if(Index==1 || Index==11 || Index==21 || Index==23)
        {
            // Exercise the same input, fade and teleport as manual play.
            static int DoorTime=0;
            if(DoorTime==0)
            {
                if(!DoorPrompt()) { Fail(TEXT("prompt")); return; }
                Press(EKeys::E,true);
            }
            if(DoorTime==2) Press(EKeys::E,false);
            if(++DoorTime<55) return;
            DoorTime=0;
            const EOrraRoom Expected=Index==23?EOrraRoom::Outside:
                                     Index==11?EOrraRoom::Tomb:EOrraRoom::Nave;
            if(Room()!=Expected) { Fail(TEXT("door")); return; }
            SetControlRotation(View);
        }
        else if(Index==0 && Walk) SetControlRotation(View);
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
        UE_LOG(LogTemp,Display,TEXT("ORRA_POSE %s %s"),Stop.Name,*P.ToString());
        if(FVector::Dist2D(P,{Stop.X,Stop.Y,0.})>.52 ||
           !GetCharacter()->GetCharacterMovement()->IsMovingOnGround())
        { Fail(TEXT("floor")); return; }
        FScreenshotRequest::RequestScreenshot(FString(Stop.Name)+TEXT(".png"),false,false);
    }
    if(T>=40 && Walk && Index==1)
    {
        // Walk the full aisle and turn right at the compass. Door checks
        // alone would miss an obstruction between the pews and the crypt.
        const FVector P=Local();
        if(T>850 || FMath::Abs(P.Z-.90)>.12) { Fail(TEXT("aisle")); return; }
        if(P.X<43.95)
        {
            GetCharacter()->AddMovementInput(FVector::ForwardVector);
            ++T;
            return;
        }
        if(P.Y<12.15)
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
        const double Dir=Index==11?1.:-1.;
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
    if(T>=40 && Pan)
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
