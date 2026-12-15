#include "Explorer.h"
#include "Survey.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Misc/CommandLine.h"
#include "UnrealClient.h"

void ARoamController::InspectKeep()
{
    // A short lighting pass uses the same thresholds as the complete walk.
    // The full check reaches both wings on foot before taking detail views.
    static const bool Quick=FParse::Param(FCommandLine::Get(),TEXT("KeepStudy"));
    static const bool Night=FParse::Param(FCommandLine::Get(),TEXT("AuditNight"));
    struct FStop { const TCHAR* Name; double X,Y,Floor,Pitch,Yaw; bool Time=false; };
    static const FStop Views[]={
        {TEXT("LowerHall"),2.4,0.,0.,6.,0.,true},
        {TEXT("Feast"),12.5,1.68,0.,8.,-4.},
        {TEXT("Supper"),12.36,2.08,0.,-13.,121.},
        {TEXT("Embers"),37.4,-.89,0.,9.,6.},
        {TEXT("Wheel"),16.69,.4,0.,39.,-4.},
        {TEXT("Entry"),14.9,-1.82,0.,6.,173.},
        {TEXT("Processional"),3.,3.12,0.,15.,90.},
        {TEXT("Rise"),3.4,15.18,0.,24.,0.},
        {TEXT("UpperTurn"),27.,15.,9.,6.,-90.},
        {TEXT("Court"),12.,0.,9.,13.,0.,true},
        {TEXT("Canopy"),26.8,-1.43,9.,16.,5.},
        {TEXT("Seat"),33.54,-.16,9.,18.,0.},
        {TEXT("Crown"),38.96,-2.16,9.85,11.,34.},
        {TEXT("Standard"),24.82,1.33,9.,26.,35.},
        {TEXT("Timbers"),14.,.54,9.,55.,0.},
        {TEXT("Minstrel"),39.41,.59,9.85,13.,180.},
        {TEXT("Descent"),5.59,-14.92,0.,-23.,0.},
        {TEXT("Below"),17.34,-15.6,-5.67,-19.,6.},
        {TEXT("Ward"),27.,-9.85,-9.,7.,90.},
        {TEXT("Gaol"),9.,1.12,-9.,4.,-2.,true},
        {TEXT("Bars"),15.,-.3,-9.,5.,90.},
        {TEXT("Prisoner"),15.58,9.43,-9.,-1.,-97.},
        {TEXT("Pallet"),15.6,10.37,-9.,-24.,-145.},
        {TEXT("Watch"),7.,.4,-9.,-3.,192.},
        {TEXT("Sluice"),37.,-1.4,-9.,10.,7.},
        {TEXT("Bell"),27.,-1.65,-9.,12.,-90.},
        {TEXT("Exit"),2.55,0.,0.,16.,180.}
    };
    static const FVector Steps[]={
        {3.,0.,0.},{3.,15.,0.},{27.,15.,9.},{27.,0.,9.},
        {39.8,0.,9.85},{27.,0.,9.},{27.,15.,9.},{3.,15.,0.},
        {3.,-15.,0.},{27.,-15.,-9.},{27.,0.,-9.},{15.,0.,-9.},
        {15.,9.,-9.},{15.,0.,-9.},{27.,0.,-9.},{27.,-15.,-9.},{3.,-15.,0.},{3.,0.,0.}
    };
    static int Stage=0,T=0,Leg=0,Index=0;
    static TArray<double> Times;
    static double Last=0.;
    if(Stage<0) return;
    const FVector P=GetPawn()->GetActorLocation()/Survey::WorldScale-Orra::Origin(Room());
    const auto Fail=[&](const TCHAR* Test)
    {
        UE_LOG(LogTemp,Error,TEXT("KEEP_CHECK FAIL %s stage=%d frame=%d leg=%d view=%d %s"),Test,Stage,T,Leg,Index,*P.ToString());
        Stage=-1;
        FPlatformMisc::RequestExit(false);
    };
    const auto Shot=[](const TCHAR* Name){ FScreenshotRequest::RequestScreenshot(FString(Name)+TEXT(".png"),false,false); };
    auto* Move=GetCharacter()->GetCharacterMovement();
    if(Stage==0)
    {
        if(T==0)
        {
            bMinimap=false;
            SetLighting(Night);
            if(!FinishTravel(BlackKeep::Pin()*Survey::WorldScale,{12.,0.,0.})) { Fail(TEXT("pin")); return; }
        }
        if(T==39) { if(DoorPrompt()) { Fail(TEXT("pin prompt")); return; } Shot(TEXT("Approach")); }
        if(T>=46 && P.X<222.73)
        {
            if(T>200) { Fail(TEXT("approach")); return; }
            if(T==46) Press(EKeys::W,true);
        }
        else if(T>=46)
        {
            Press(EKeys::W,false);
            Move->StopMovementImmediately();
            SetControlRotation({0.,180.,0.});
            if(DoorPrompt()) { Fail(TEXT("behind")); return; }
            SetControlRotation({7.,0.,0.});
            ++Stage; T=0; return;
        }
    }
    else if(Stage==1 || Stage==4)
    {
        if(T==22)
        {
            if(!DoorPrompt()) { Fail(TEXT("prompt")); return; }
            if(Stage==1) Shot(TEXT("Gate"));
        }
        if(T==26) Press(EKeys::E,true);
        if(T==28) Press(EKeys::E,false);
        if(Stage==1 && (T==120 || T==204))
        {
            if(!bGateOpening || WestOpening<=0.f) { Fail(TEXT("hinges")); return; }
            Shot(T==120?TEXT("Opening"):TEXT("Open"));
        }
        if(Stage==1 && T>=294)
        {
            if(Room()!=EOrraRoom::Keep || !Move->IsMovingOnGround()) { Fail(TEXT("arrival")); return; }
            Stage=Quick?3:2; T=0; return;
        }
        if(Stage==4 && T==96)
        {
            if(Room()!=EOrraRoom::Outside || !Move->IsMovingOnGround() || FVector::Dist2D(P,BlackKeep::Landing())>.38)
            { Fail(TEXT("exit")); return; }
            Shot(TEXT("Outside"));
        }
        if(Stage==4 && T==102)
        {
            UE_LOG(LogTemp,Display,TEXT("KEEP_CHECK PASS views=%d legs=%d"),Index,Leg);
            Stage=-1;
            FPlatformMisc::RequestExit(false);
        }
    }
    else if(Stage==2)
    {
        const FVector Goal=Steps[Leg];
        const FVector Delta=Goal-P;
        if(T>500) { Fail(TEXT("blocked")); return; }
        if(Delta.Size2D()>.111)
        {
            const auto Dir=Delta.GetSafeNormal2D();
            const bool Stair=Leg==2 || Leg==7 || Leg==9 || Leg==16;
            if(Stair && FMath::Abs(P.Z-.9-BlackKeep::Rise(P.X)*FMath::Sign(P.Y))>.28)
            { Fail(TEXT("slope")); return; }
            if(T==0) Press(EKeys::W,true);
            SetControlRotation(FRotator(Stair?(Goal.Z>P.Z?22.:-22.):0.,Dir.Rotation().Yaw,0.));
        }
        else
        {
            Press(EKeys::W,false);
            Move->StopMovementImmediately();
            if(FMath::Abs(P.Z-.9-Goal.Z)>.22) { Fail(TEXT("landing")); return; }
            if(Leg==2 || Leg==7 || Leg==9 || Leg==16)
                UE_LOG(LogTemp,Display,TEXT("KEEP_STAIR PASS leg=%d %s"),Leg,*P.ToString());
            if(++Leg==UE_ARRAY_COUNT(Steps)) Stage=3;
            T=0;
            return;
        }
    }
    else if(Stage==3)
    {
        const auto& Stop=Views[Index];
        const FRotator View(Stop.Pitch,Stop.Yaw,0.);
        if(T==0 && !FinishTravel((BlackKeep::Hall()+FVector(Stop.X,Stop.Y,Stop.Floor+1.))*Survey::WorldScale,View))
        { Fail(TEXT("pose")); return; }
        if(T==32)
        {
            if(!Move->IsMovingOnGround() || FMath::Abs(P.Z-Stop.Floor-.9)>.24 ||
               FVector::Dist2D(P,FVector(Stop.X,Stop.Y,0.))>.32) { Fail(TEXT("floor")); return; }
            Shot(Stop.Name);
            UE_LOG(LogTemp,Display,TEXT("KEEP_VIEW %s %s"),Stop.Name,*P.ToString());
        }
        if(T>=40 && Stop.Time && !Quick)
        {
            const double Now=FPlatformTime::Seconds();
            if(T==40) Times.Reset();
            else Times.Add((Now-Last)*1000.);
            Last=Now;
            SetControlRotation({7.,double(T-40),0.});
            if(T<400) { ++T; return; }
            Times.Sort();
            double Sum=0.;
            for(double A:Times) Sum+=A;
            UE_LOG(LogTemp,Display,TEXT("KEEP_PAN %s mean=%.2fms p95=%.2fms"),Stop.Name,Sum/Times.Num(),Times[341]);
        }
        if(T>=40)
        {
            if(++Index==UE_ARRAY_COUNT(Views)) ++Stage;
            T=0;
            return;
        }
    }
    ++T;
}
