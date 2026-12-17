#include "Explorer.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/World.h"
#include "Survey.h"
#include "Turnpike.h"
#include "WyndReelAudio.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Misc/CommandLine.h"
#include "UnrealClient.h"

void ARoamController::InspectKeep()
{
    // A short lighting pass uses the same thresholds as the complete walk.
    // The full check reaches both wings on foot before taking detail views.
    static const bool Orbit=FParse::Param(FCommandLine::Get(),TEXT("GuardStudy"));
    static const bool Reverse=FParse::Param(FCommandLine::Get(),TEXT("GuardReverse"));
    static const bool Sprint=FParse::Param(FCommandLine::Get(),TEXT("GuardSprint"));
    static const bool Audio=FParse::Param(FCommandLine::Get(),TEXT("DeterministicAudio"));
    static const bool Patrol=FParse::Param(FCommandLine::Get(),TEXT("KeepPatrol"));
    static const bool Approach=FParse::Param(FCommandLine::Get(),TEXT("KeepApproach"));
    static const bool Timing=FParse::Param(FCommandLine::Get(),TEXT("KeepTiming"));
    static const bool Drapery=FParse::Param(FCommandLine::Get(),TEXT("KeepCloth"));
    static const bool Yard=Orbit || FParse::Param(FCommandLine::Get(),TEXT("YardStudy"));
    static const bool Quick=Yard || FParse::Param(FCommandLine::Get(),TEXT("KeepStudy"));
    static const bool Night=FParse::Param(FCommandLine::Get(),TEXT("AuditNight"));
    struct FStop { const TCHAR* Name; double X,Y,Floor,Pitch,Yaw; bool Time=false; float Lens=0.f; };
    auto OnCliff=[](const TCHAR* Name,double X,double Y,double Z,double Pitch,double Yaw,bool Time=false,float Lens=0.f)
    {
        const auto W=BlackKeep::FromStage({X,Y,Z});
        return FStop{Name,W.X,W.Y,W.Z,Pitch,Yaw+180.,Time,Lens};
    };
    auto Winding=[](const TCHAR* Name,double Side,double I,double Pitch,double Pan)
    {
        const FVector P=BlackKeep::Turnpike::At(Side,I,1.74);
        const double A=BlackKeep::Turnpike::Start+I*BlackKeep::Turnpike::Turn;
        return FStop{Name,P.X,P.Y,P.Z,Pitch,FMath::RadiansToDegrees(A)+Pan,false,99.f};
    };
    static const FStop Views[]={
        {TEXT("Gatehouse"),-7.45,0.,.13,7.,0.},
        {TEXT("LowerHall"),2.4,0.,0.,7.,0.,true},
        {TEXT("Feast"),13.55,.01,0.,16.,0.,false,88.f},
        {TEXT("Supper"),5.01,-2.38,9.,-16.,-134.},
        {TEXT("Embers"),32.25,-2.45,0.,13.,16.,false,76.f},
        {TEXT("Wheel"),15.21,.4,0.,54.,-4.},
        {TEXT("Entry"),31.3,-1.82,0.,18.,173.},
        {TEXT("PorterScreen"),4.01,-4.23,0.,6.,-106.},
        {TEXT("Retinue"),22.1,-8.99,0.,11.,32.},
        {TEXT("Kitchen"),19.5,-24.45,0,-4.5,-67},
        {TEXT("Hearth"),20.3,-32.11,0,-4.5,-52},
        {TEXT("Bakehouse"),11.4,-25.9,0,-6.0,-106},
        {TEXT("Brewery"),6.2,-24.3,0,-5.0,57},
        {TEXT("Buttery"),40.4,-24.3,0,-7.0,-136},
        {TEXT("Dresser"),39.2,-24.3,0,-6.0,-45},
        {TEXT("Council"),26.46,24.3,0,-5.0,123},
        {TEXT("Charter"),22.90,26.28,0,-19,90},
        {TEXT("Accounts"),38.18,24.3,0,-7.0,67},
        {TEXT("Steward"),33.95,26.32,0,-12.0,69},
        {TEXT("Constable"),11.68,25.66,0,-5.0,113},
        {TEXT("Porter"),1.31,-32.41,0.,-8.,-113.},
        {TEXT("Belfry"),1.22,32.41,0.,2.,108.},
        {TEXT("Vigil"),43.45,-32.11,0.,-7.,-74.},
        {TEXT("Mews"),44.98,32.52,0.,-5.,99.},
        {TEXT("PrivyEntry"),38.39,15.08,0.,2.,14.},
        {TEXT("EastWinding"),42.36,15.96,0.,-8.,-46.,false,95.f},
        Winding(TEXT("Turnpike"),1.,8.,-9.,144.),
        Winding(TEXT("Newel"),-1.,22.,-2.,151.),
        Winding(TEXT("StairCrown"),1.,49.,18.,129.),
        Winding(TEXT("BackStair"),-1.,51.,-41.,-138.),
        {TEXT("UpperSill"),42.94,-15.44,9.,-4.,182.},
        {TEXT("Processional"),3.,3.12,0.,15.,90.},
        {TEXT("Rise"),3.4,15.18,0.,24.,0.},
        {TEXT("UpperTurn"),27.,15.,9.,6.,-90.},
        {TEXT("Court"),10.97,0.,9.,-5.,0.,true},
        {TEXT("Canopy"),26.8,-1.43,0.,16.,5.},
        {TEXT("Seat"),33.54,-.16,0.,18.,0.},
        {TEXT("Crown"),37.96,-2.16,.85,11.,34.},
        {TEXT("Standard"),27.42,6.59,9.,-18.,-34.,false,78.f},
        {TEXT("Timbers"),10.97,.54,9.,32.,0.},
        {TEXT("Minstrel"),45.87,.59,9.,-15.,180.},
        {TEXT("Banquet"),6.01,6.53,9.,5.,-90.},
        {TEXT("Gallery"),20.24,-10.24,9.,6.,9.},
        {TEXT("Solar"),36.82,21.65,9,2.7,53},
        {TEXT("Ivory"),38.77,24.98,9,-32,70},
        {TEXT("Robing"),35.80,31.22,9,2,70},
        {TEXT("Petitions"),29.21,23.72,9,-2,143},
        {TEXT("Oratory"),27.45,31.08,9,6,89},
        {TEXT("InnerRoom"),17.47,23.03,9,2,129},
        {TEXT("StateBed"),15.75,30.24,9,3,78},
        {TEXT("Tester"),18.25,32.47,9,0,115},
        {TEXT("GuestSupper"),4.01,23.35,9,-3,41},
        {TEXT("Visitor"),7.36,31.17,9,5,88},
        {TEXT("Counting"),36.42,-22.37,9,-3,-52},
        {TEXT("Rolls"),35.87,-31.13,9,0,-88},
        {TEXT("Library"),28.69,-22.86,9,3,-102},
        {TEXT("Archive"),26.63,-31.29,9,-2,-74},
        {TEXT("Register"),27.18,-33.31,9,-31,-77},
        {TEXT("Heir"),16.34,-23.46,9,1,-130},
        {TEXT("Bath"),16.24,-31.26,9,-9,-84},
        {TEXT("BlueRoom"),5.31,-22.47,9,0,-49},
        {TEXT("WritingRoom"),7.60,-31.36,9,-6,-95},
        {TEXT("Loom"),1.33,-32.46,9.,-2.,-112.},
        {TEXT("Orrery"),.93,33.11,9.,-8.,109.},
        {TEXT("Physic"),43.47,-32.25,9.,-4.,-73.},
        {TEXT("CrownJewels"),44.12,33.65,9.,-8.,83.},
        {TEXT("Descent"),5.59,-14.92,0.,-23.,0.},
        {TEXT("Below"),17.34,-15.6,-5.67,-19.,6.},
        {TEXT("Ward"),27.,-9.85,-9.,7.,90.},
        {TEXT("Gaol"),9.,1.12,-9.,4.,-2.,true},
        {TEXT("Bars"),15.,-.3,-9.,5.,90.},
        {TEXT("Prisoner"),15.58,9.43,-9.,-1.,-97.},
        {TEXT("Pallet"),15.6,10.37,-9.,-24.,-145.},
        {TEXT("Watch"),7.,.4,-9.,-3.,192.},
        {TEXT("Sluice"),38.73,-1.1,-9.,10.,7.},
        {TEXT("CrossWard"),29.31,-1.48,-9.,6.,160.},
        {TEXT("Counter"),20.82,-27.39,-9.,-3.,-159.},
        {TEXT("TitheGate"),25.9,26.07,-9.,5.,-37.},
        {TEXT("Bell"),27.,-1.65,-9.,12.,-90.},
        {TEXT("WineVault"),23.1,28.22,-9,6,179},
        {TEXT("Vintner"),16.07,27.74,-9,-11,-116},
        {TEXT("Tuns"),20.36,32.98,-9,-9,73},
        {TEXT("Tribute"),32.61,27.67,-9,-4,83},
        {TEXT("Balance"),33.27,29.49,-9,-10,101},
        {TEXT("Supplies"),37.36,23.66,-9,-6,-53},
        {TEXT("LastWalk"),32.87,-23.82,-9,5,-174},
        {TEXT("Forfeitures"),14.03,-23.19,-9,-9,-70},
        {TEXT("Writ"),15.12,-24.17,-9,-23,-95},
        {TEXT("Registry"),39.56,-22.34,-9,-4,105},
        {TEXT("Procession"),21.46,-24.13,-9,6,-91},
        {TEXT("CliffLink"),20.88,-33.79,-9,1,-89},
        OnCliff(TEXT("Postern"),27.,7.23,-9.,2.,90.),
        OnCliff(TEXT("Scaffold"),26.43,14.12,-9.,-2.,85.,true),
        OnCliff(TEXT("Sentence"),28.92,15.51,-9.,-6.5,116.),
        OnCliff(TEXT("Cliffside"),23.54,17.12,-9.,-4.,45.),
        OnCliff(TEXT("Headsman"),26.13,17.23,-8.52,-11.,79.),
        OnCliff(TEXT("Regalia"),26.13,17.54,-8.52,-31.,100.,false,38.f),
        OnCliff(TEXT("Gaze"),26.28,19.12,-8.52,20.,83.),
        OnCliff(TEXT("Block"),28.36,17.33,-8.52,-43.,121.),
        OnCliff(TEXT("BoneField"),28.49,23.80,-9.,-55.,99.),
        OnCliff(TEXT("Remains"),28.49,23.80,-9.,-55.8,98.,false,36.f),
        OnCliff(TEXT("Shale"),28.49,23.80,-9.,-56.7,100.1,false,15.f),
        OnCliff(TEXT("Pit"),25.39,23.78,-9.,-59.,82.),
        OnCliff(TEXT("Overlook"),31.14,22.62,-9.,-11.,51.),
        OnCliff(TEXT("Ravine"),24.32,22.39,-9.,-7.,-23.),
        OnCliff(TEXT("Homeward"),27.72,21.78,-9.,14.,-93.),
        OnCliff(TEXT("WestWard"),29.,23.48,-9.,40.9,-99.9,false,103.f),
        OnCliff(TEXT("Undercroft"),25.18,23.3,-9.,24.,-81.,false,97.f),
        OnCliff(TEXT("WardRoof"),23.38,23.78,-9.,59.,-69.,false,114.f),
        OnCliff(TEXT("AcrossRift"),28.9,15.4,-9.,32.,103.,false,102.f),
        OnCliff(TEXT("Raven"),23.80,22.42,-9.,-14.5,78.,false,37.f),
        OnCliff(TEXT("Effects"),31.57,16.84,-9.,-22.,3.,false,55.f),
        OnCliff(TEXT("Shrine"),28.80,15.33,-9.,-5.,-64.,false,58.f),
        OnCliff(TEXT("Ledger"),25.,14.52,-9.,-19.,-121.,false,54.f),
        {TEXT("Exit"),2.55,0.,0.,16.,180.}
    };
    // Traverse all four wings and every tower door on foot. Reverse
    // each spur so a one-sided blocker cannot pass a landing-only check.
    static const TArray<FVector> Steps=[]()
    {
        TArray<FVector> Route;
        auto Wing=[&Route](double Side,bool Upper)
        {
            const double Y=Upper?23.:24.3, Z=Upper?9.:0.,X=Upper?27.:3.;
            auto Via=[&](double U,double V){Route.Add({U,V*Side,Z});};
            if(!Upper && Side<0.) { Via(3.,7.5); Via(7.6,7.5); Via(7.6,9.62); }
            else Via(X,9.62);
            Via(39.,9.62); Via(39.,Y);
            Via(44.4,Y); Via(44.4,34.2); Via(44.4,Y);
            if(Upper)
            {
                for(double Door:{36.,27.5,16.5})
                {
                    Via(Door,Y); Via(Door,31.66); Via(Door,Y);
                }
                // Turn past the visitor's table and the foot of the bed.
                Via(4.25,Y); Via(4.25,28.73); Via(7.5,28.73); Via(7.5,31.66);
                Via(7.5,28.73); Via(4.25,28.73); Via(4.25,Y);
            }
            else Via(23.,Y);
            Via(2.8,Y); Via(2.8,32.12); Via(.83,32.12); Via(.83,34.32);
            Via(.83,32.12); Via(2.8,32.12); Via(2.8,Y);
            Via(39.,Y); Via(39.,9.62);
            if(!Upper && Side<0.) { Via(7.6,9.62); Via(7.6,7.5); Via(3.,7.5); }
            else Via(X,9.62);
            if(!Upper) Via(X,0.);
        };
        Route.Add({3.,0.,0.});
        Route.Append({{33.,0.,0.},{37.92,0.,.85},{33.,0.,0.},{3.,0.,0.}});
        Wing(-1.,false); Wing(1.,false);
        // Exercise the actual character on both winding flights, including
        // the two thresholds each way. No fast travel between steps.
        for(double S:{-1.,1.})
        {
            using namespace BlackKeep::Turnpike;
            Route.Append({{15.,0.,0.},{15.,S*9.62,0.},{39.,S*9.62,0.},{39.,S*15.6,0.},At(S,-2.5)});
            for(int I=0;I<=Treads;++I) Route.Add(At(S,I));
            Route.Append({At(S,Treads+2.5),{39.,S*15.6,9.},{39.,S*22.45,9.},
                          {39.,S*15.6,9.},At(S,Treads+2.5)});
            for(int I=Treads;I>=0;--I) Route.Add(At(S,I));
            Route.Append({At(S,-2.5),{39.,S*15.6,0.},{39.,S*9.62,0.},{15.,S*9.62,0.},{15.,0.,0.},{3.,0.,0.}});
        }
        // Complete the ring over both bridges. At the south end walk
        // between the tables and up to the rail before returning.
        Route.Append({{3.,15.,0.},{27.,15.,9.},{27.,9.62,9.}});
        Wing(1.,true);
        Route.Append({{46.43,9.62,9.},{46.43,0.,9.},{46.43,-9.62,9.},{27.,-9.62,9.}});
        Wing(-1.,true);
        Route.Append({{7.48,-9.62,9.},{7.48,-6.44,9.},{6.,-6.44,9.},{6.,0.,9.},
            {6.,6.44,9.},{10.94,6.44,9.},{10.94,0.,9.},{10.94,9.62,9.},{27.,9.62,9.},
            {27.,15.,9.},{3.,15.,0.},{3.,-7.5,0.},{7.6,-7.5,0.},{7.6,-10.51,0.},{3.,-10.51,0.},{3.,-15.,0.},{27.,-15.,-9.},
            {27.,0.,-9.},{15.,0.,-9.},{15.,9.,-9.},{15.,0.,-9.},{27.,0.,-9.},
            {27.,28.4,-9.},{15.,28.4,-9.},{27.,28.4,-9.},{27.,22.9,-9.},
            {33.,22.9,-9.},{33.,28.4,-9.},{33.,22.9,-9.},{27.,22.9,-9.},{27.,0.,-9.},
            {33.,0.,-9.},{33.,-28.4,-9.},{33.,-24.,-9.},{15.,-24.,-9.},{21.,-24.,-9.}});
        const FVector OnRock[]={
            {27.,14.6,-9.},{27.,17.36,-8.52},{28.42,17.36,-8.52},{28.42,19.63,-8.52},
            {28.42,17.36,-8.52},{27.,17.36,-8.52},{27.,15.,-9.},{30.63,15.,-9.},
            {30.63,22.65,-9.},{27.,22.65,-9.},{30.63,22.65,-9.},{30.63,15.,-9.},{27.,15.,-9.}
        };
        for(const FVector& P:OnRock) Route.Add(BlackKeep::FromStage(P));
        Route.Append({{21.,-24.,-9.},{33.,-24.,-9.},{33.,0.,-9.},
                      {27.,0.,-9.},{27.,-15.,-9.},{3.,-15.,0.},{3.,-10.51,0.},
                      {7.6,-10.51,0.},{7.6,-7.5,0.},{3.,-7.5,0.},{3.,0.,0.}});
        return Route;
    }();
    static int Stage=0,T=0,Leg=0,Index=0,ViewsTaken=0;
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
    // Probe the two moving boards at shoulder height using the walker's
    // radius. Start beyond the hinges for the inward-only side probes.
    auto Blocked=[&](double Y,double Start=-.8)
    {
        const FVector A=BlackKeep::Gate()+FVector(Start,Y,1.35);
        const FVector B=BlackKeep::Gate()+FVector(3.3,Y,1.35);
        return GetWorld()->SweepTestByChannel(A*Survey::WorldScale,B*Survey::WorldScale,
            FQuat::Identity,ECC_Pawn,FCollisionShape::MakeSphere(35.f),
            FCollisionQueryParams(SCENE_QUERY_STAT(KeepGate),false,GetPawn()));
    };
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
    else if(Stage==1)
    {
        static bool CheckedSwing=false,CheckedOpen=false;
        if(T==22)
        {
            if(!DoorPrompt() || !Blocked(0.)) { Fail(TEXT("closed gate")); return; }
            Shot(TEXT("Gate"));
        }
        if(T==26)
        {
            Press(EKeys::E,true);
            Press(EKeys::W,true);
        }
        if(T==28) Press(EKeys::E,false);
        if(T==31 && (Room()!=EOrraRoom::Keep || Move->Velocity.X<=0.))
            { Fail(TEXT("gate control")); return; }
        if(Room()==EOrraRoom::Keep && !CheckedSwing && GateReturn<=.30f)
        {
            if(GateReturn<=0.f || FMath::Abs(GetControlRotation().Pitch-7.)>.05 ||
               Blocked(0.) || !Blocked(-1.25,.65) || !Blocked(1.25,.65))
                { Fail(TEXT("inward swing")); return; }
            CheckedSwing=true;
            Shot(TEXT("Opening"));
            SetControlRotation({2.,0.,0.});
        }
        if(CheckedSwing && !CheckedOpen && GateReturn<=0.f)
        {
            if(FMath::Abs(GetControlRotation().Pitch-2.)>.05 || Blocked(-1.25) || Blocked(1.25))
                { Fail(TEXT("open gate")); return; }
            CheckedOpen=true;
            Shot(TEXT("Open"));
            UE_LOG(LogTemp,Display,TEXT("KEEP_GATE PASS control and moving collision"));
        }
        if(CheckedOpen && P.X>=2.4)
        {
            Press(EKeys::W,false);
            Move->StopMovementImmediately();
            if(!Move->IsMovingOnGround() || P.X>2.64 || FMath::Abs(P.Z-.9)>.13)
                { Fail(TEXT("arrival")); return; }
            // Check the playable surface, not just the camera poses. A
            // stale slab under the atrium or missing parapet fails here.
            FCollisionQueryParams Params(SCENE_QUERY_STAT(KeepGallery),false,GetPawn());
            auto Sweep=[&](FVector A,FVector B,double Expected)
            {
                FHitResult Hit;
                const auto From=(BlackKeep::Hall()+A)*Survey::WorldScale;
                const auto To=(BlackKeep::Hall()+B)*Survey::WorldScale;
                return GetWorld()->LineTraceSingleByChannel(Hit,From,To,ECC_Pawn,Params) &&
                       FMath::Abs(Hit.Distance/Survey::WorldScale-Expected)<.04;
            };
            for(double X:{13.,21.,27.,33.,44.})
            {
                if(!Sweep({X,0.,12.},{X,0.,-1.},X<35.?12.:11.15))
                    { Fail(TEXT("hall opening")); return; }
                for(double S:{-1.,1.})
                    if(!Sweep({X,9.65*S,12.},{X,9.65*S,8.},3.) ||
                       !Sweep({X,6.8*S,9.8},{X,5.*S,9.8},.62))
                        { Fail(TEXT("gallery edge")); return; }
            }
            if(!Sweep({6.,0.,12.},{6.,0.,8.},3.) || !Sweep({46.42,0.,12.},{46.42,0.,8.},3.) ||
               !Sweep({11.,0.,9.8},{13.,0.,9.8},.82) || !Sweep({46.,0.,9.8},{44.,0.,9.8},.82))
                { Fail(TEXT("gallery bridge")); return; }
            UE_LOG(LogTemp,Display,TEXT("KEEP_GALLERY PASS opening=5 sides=10 rails=12 bridges=2"));
            UE_LOG(LogTemp,Display,TEXT("KEEP_GATE PASS inward %s"),*P.ToString());
            if(Yard)
                while(Index<UE_ARRAY_COUNT(Views) && FCString::Strcmp(Views[Index].Name,TEXT("Postern"))!=0) ++Index;
            Stage=Orbit?5:Approach?4:Drapery?7:Quick?3:2; T=0; return;
        }
        if(T>540) { Fail(TEXT("gate passage")); return; }
    }
    else if(Stage==7)
    {
        // Locked camera and fixed 60 Hz review clock. The staff and pier
        // should stay still as the silk and both sets of stitches move.
        if(T==0 && !FinishTravel((BlackKeep::Hall()+FVector(20.5,2.7,1.))*Survey::WorldScale,
                                  {43.,21.,0.},true))
        { Fail(TEXT("standard pose")); return; }
        if(T>=60 && T<348 && (T-60)%4==0)
        {
            if(!Move->IsMovingOnGround()) { Fail(TEXT("standard footing")); return; }
            Shot(*FString::Printf(TEXT("Silk%03d"),ViewsTaken++));
        }
        if(T==353)
        {
            UE_LOG(LogTemp,Display,TEXT("KEEP_CHECK PASS views=%d legs=0"),ViewsTaken);
            Stage=-1;
            FPlatformMisc::RequestExit(false);
            return;
        }
    }
    else if(Stage==4)
    {
        // Change direction while the oak is closing. Walk back through the
        // same gate without pressing E again before testing a full departure.
        static bool Reversing=false,Returned=false;
        if(T==0)
        {
            SetControlRotation({0.,180.,0.});
            Press(EKeys::W,true);
        }
        if(Reversing)
        {
            if(Room()!=EOrraRoom::Keep) { Fail(TEXT("premature close")); return; }
            if(P.X>1.5-Survey::GateDepth)
            {
                if(!Move->IsMovingOnGround() || GateReturn>0.f) { Fail(TEXT("reopen")); return; }
                UE_LOG(LogTemp,Display,TEXT("KEEP_GATE PASS reversal %s"),*P.ToString());
                Reversing=false;
                Returned=true;
                Press(EKeys::W,false);
                Move->StopMovementImmediately();
                T=0;
                return;
            }
        }
        else if(GateReturn>0.f)
        {
            Move->StopMovementImmediately();
            SetControlRotation({8.,0.,0.});
            if(!Returned && GateReturn>=.16f)
            {
                Reversing=true;
                Press(EKeys::W,true);
            }
            else Press(EKeys::W,false);
        }
        if(Room()==EOrraRoom::Outside)
        {
            if(!Returned || !Blocked(0.) || !Move->IsMovingOnGround() || FMath::Abs(P.X-(BlackKeep::Gate().X-5.))>.36 ||
               FMath::Abs(P.Y-BlackKeep::Gate().Y)>.3) { Fail(TEXT("exit")); return; }
            UE_LOG(LogTemp,Display,TEXT("KEEP_GATE PASS outward %s"),*P.ToString());
            SetControlRotation({8.,0.,0.});
            Stage=6; T=0; return;
        }
        if(T>420) { Fail(TEXT("gate return")); return; }
    }
    else if(Stage==6)
    {
        if(T==38) Shot(TEXT("Outside"));
        if(T==46)
        {
            if(!FinishTravel(FVector(255.,-246.,129.1)*Survey::WorldScale,{2.,85.,0.}))
                { Fail(TEXT("west road")); return; }
        }
        if(T==88)
        {
            if(!Move->IsMovingOnGround()) { Fail(TEXT("west footing")); return; }
            Shot(TEXT("WestReturn"));
        }
        if(T==94)
        {
            if(Travel(Survey::ToUV(258.7,-227.8))) { Fail(TEXT("shelf landing")); return; }
            if(!FinishTravel(FVector(255.,-242.,129.05)*Survey::WorldScale,{-6.,84.5,0.}))
                { Fail(TEXT("west verge")); return; }
        }
        if(T==136)
        {
            if(!Move->IsMovingOnGround()) { Fail(TEXT("west verge footing")); return; }
            Shot(TEXT("WestLip"));
        }
        if(Approach && T>=147)
        {
            // Survey cameras only. Ground contact on both sides of the
            // ravine has already been checked with the normal capsule.
            struct FLook { const TCHAR* Name; FVector Eye,Target; float Lens; };
            static const FLook Angles[]={
                {TEXT("WestGorge"),{239.,-234.,134.},{258.,-212.,122.},86.f},
                {TEXT("WestCrag"),{267.,-233.,120.},{257.,-211.,123.},95.f},
                {TEXT("WestSkyline"),{194.,-268.,174.},{252.,-186.,135.},76.f},
                {TEXT("WestSpur"),{279.,-232.,144.},{257.,-213.,119.},84.f},
                {TEXT("NorthGallery"),{327.,-167.,155.},{275.82,-167.,157.6},76.f},
                {TEXT("SouthGallery"),{188.,-167.,139.},{233.82,-167.,158.},74.f},
                {TEXT("SpurBeyond"),{258.,-216.,123.},{253.,-285.,111.},86.f},
                {TEXT("DownGlen"),{257.,-217.,123.},{220.,-239.,113.},90.f},
                {TEXT("RiftWall"),{271.,-221.,130.},{255.,-235.,109.},86.f},
                {TEXT("WestFace"),{254.,-237.,116.},{258.,-211.,128.},96.f}
            };
            const int Camera=(T-147)/44;
            if(Camera<UE_ARRAY_COUNT(Angles))
            {
                const auto& ShotView=Angles[Camera];
                if((T-147)%44==0)
                {
                    Move->DisableMovement();
                    GetPawn()->SetActorEnableCollision(false);
                    GetPawn()->SetActorLocation(ShotView.Eye*Survey::WorldScale);
                    PlayerCameraManager->SetFOV(ShotView.Lens);
                    PlayerCameraManager->SetGameCameraCutThisFrame();
                    SetControlRotation((ShotView.Target-ShotView.Eye).Rotation());
                }
                if((T-147)%44==36) Shot(ShotView.Name);
                ++T;
                return;
            }
        }
        if(T>=147)
        {
            UE_LOG(LogTemp,Display,TEXT("KEEP_CHECK PASS views=%d legs=%d"),ViewsTaken,Leg);
            Stage=-1;
            FPlatformMisc::RequestExit(false);
        }
    }
    else if(Stage==5)
    {
        // Orbit through the discontinuity at +/-180 in either direction.
        // Pause in front, circle behind him, then hold the first framing.
        const double Phase=FMath::Clamp((T-94)/625.,0.,1.);
        const double Direction=Reverse?-1.:1.;
        double A=2.*UE_DOUBLE_PI*(Direction*FMath::SmoothStep(0.,1.,Phase)-.043);
        constexpr double Radius=3.12;
        if(Sprint)
        {
            // One walking pass, then run past his back and stop. Repeat in
            // reverse. Keep angular speed tied to the default movement speeds.
            const double Seconds=(T-61)/60.;
            auto Arc=[Seconds](double Start,double Degrees,double Speed)
            {
                constexpr double Ramp=.22;
                const double Rate=Speed/Radius;
                const double CruiseEnd=FMath::DegreesToRadians(Degrees)/Rate;
                const double U=FMath::Clamp(Seconds-Start,0.,CruiseEnd+Ramp);
                if(U<Ramp) return Rate*U*U/(2.*Ramp);
                if(U<CruiseEnd) return Rate*(U-.5*Ramp);
                return Rate*(CruiseEnd-FMath::Square(CruiseEnd+Ramp-U)/(2.*Ramp));
            };
            const Roam::FControls Defaults;
            const double Run=Defaults.Pace(true)/Survey::WorldScale;
            A=FMath::DegreesToRadians(4.)+Direction*(Arc(.35,76.,Defaults.Pace(false)/Survey::WorldScale)
                +Arc(3.10,280.,Run)-Arc(7.25,280.,Run));
        }
        // Begin within eye range, pull back to include the boots, and
        // come in again from the other side without a cut.
        const double Wide=Sprint?1.:FMath::SmoothStep(.07,.32,Phase)*(1.-FMath::SmoothStep(.74,.96,Phase));
        // Hold the eyelids in close-up before pulling back for the pivot.
        PlayerCameraManager->SetFOV(Sprint?77.f:float(FMath::Lerp(33.,77.,FMath::SmoothStep(.0,.24,Phase))));
        const double R=FMath::Lerp(.86,Radius,Wide);
        // Look over the near rope post as we pass it, keeping both feet in shot.
        const double Post=FMath::Cos(A-FMath::Atan2(-1.76,-1.));
        const double Rise=.92*Wide*FMath::SmoothStep(.54,1.,Post);
        const FVector Place=BlackKeep::FromStage({26.38+R*FMath::Sin(A),20.-R*FMath::Cos(A),-8.52+.901-.23*Wide+Rise});
        const double Tilt=FMath::RadiansToDegrees(FMath::Atan2(Rise,R));
        const FRotator Aim(18.-26.*Wide-Tilt,270.+FMath::RadiansToDegrees(A),0.);
        if(T==0)
        {
            if(!FinishTravel((BlackKeep::Hall()+Place)*Survey::WorldScale,Aim,true))
            { Fail(TEXT("orbit entry")); return; }
            // Review camera path only. Collision is tested on foot in Stage 2.
            Move->DisableMovement();
            GetPawn()->SetActorEnableCollision(false);
        }
        GetPawn()->SetActorLocation((BlackKeep::Hall()+Place)*Survey::WorldScale);
        SetControlRotation(Aim);
        if(Audio && T==60) Wynd::ReelAudio::Start(GetWorld(),13.f);
        if(T>=61 && T<780 && (T-61)%2==0)
            Shot(*FString::Printf(TEXT("Watch%03d"),(T-61)/2));
        if(Audio && T==780)
            Wynd::ReelAudio::Stop(GetWorld(),Sprint?TEXT("CourtSprint"):TEXT("CourtWatch"));
        if(T>780)
        {
            // Let the final pose settle and inspect the marks without
            // including this overhead camera cut in the orbit recording.
            const auto Deck=BlackKeep::FromStage({26.38,18.63,-7.14});
            GetPawn()->SetActorLocation((BlackKeep::Hall()+Deck)*Survey::WorldScale);
            PlayerCameraManager->SetFOV(72.f);
            SetControlRotation({-62.,270.,0.});
            if(T==815) Shot(TEXT("Scoring"));
        }
        if(T>=824)
        {
            UE_LOG(LogTemp,Display,TEXT("KEEP_ORBIT DONE"));
            Stage=-1;
            FPlatformMisc::RequestExit(false);
            return;
        }
    }
    else if(Stage==2)
    {
        const FVector Goal=Steps[Leg];
        const FVector Delta=Goal-P;
        const bool Stair=Leg>0 && FMath::Abs(Goal.Z-Steps[Leg-1].Z)>8.;
        if(T>630) { Fail(TEXT("blocked")); return; }
        if(Delta.Size2D()>.111)
        {
            const auto Dir=Delta.GetSafeNormal2D();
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
            if(Stair)
                UE_LOG(LogTemp,Display,TEXT("KEEP_STAIR PASS leg=%d %s"),Leg,*P.ToString());
            if(Leg>0 && Goal.X==39. && Steps[Leg-1].X>42. && FMath::Abs(Goal.Y)==15.6)
                UE_LOG(LogTemp,Display,TEXT("KEEP_VISE PASS leg=%d %s"),Leg,*P.ToString());
            if(++Leg==Steps.Num()) Stage=Patrol?4:3;
            T=0;
            return;
        }
    }
    else if(Stage==3)
    {
        const auto& Stop=Views[Index];
        const FRotator View(Stop.Pitch,Stop.Yaw,0.);
        if(T==0 && !FinishTravel((BlackKeep::Hall()+FVector(Stop.X,Stop.Y,Stop.Floor+1.))*Survey::WorldScale,View,true))
        { Fail(TEXT("pose")); return; }
        if(T==0 && Stop.Lens>0.f) PlayerCameraManager->SetFOV(Stop.Lens);
        if(T==32)
        {
            if(!Move->IsMovingOnGround() || FMath::Abs(P.Z-Stop.Floor-.9)>.24 ||
               FVector::Dist2D(P,FVector(Stop.X,Stop.Y,0.))>.32) { Fail(TEXT("floor")); return; }
            Shot(Stop.Name);
            ++ViewsTaken;
            UE_LOG(LogTemp,Display,TEXT("KEEP_VIEW %s %s"),Stop.Name,*P.ToString());
        }
        if(T>=40 && Stop.Time && (!Quick || Timing))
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
            if(Stop.Lens>0.f) PlayerCameraManager->UnlockFOV();
            if(++Index==UE_ARRAY_COUNT(Views)) ++Stage;
            T=0;
            return;
        }
    }
    ++T;
}
