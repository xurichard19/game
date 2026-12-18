#include "Explorer.h"
#include "GroundsMode.h"
#include "VesperStalker.h"
#include "VesperHatch.h"
#include "WyndHorse.h"
#include "WyndReelAudio.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/CapsuleComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "UnrealClient.h"
#include "UObject/UObjectIterator.h"

// Same input path as play. The only cut takes the camera from the town
// crossing to the street outside the house. Both stair runs are walked.
void ARoamController::InspectCellar(int T)
{
    auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
    const auto* Door=Mode->WyndHomes().FindByPredicate([](const FWyndDoor& D){return D.Home==EWyndHome::Ripper;});
    static TWeakObjectPtr<UVesperStreet> Street;
    static TWeakObjectPtr<UVesperStalker> Host;
    static TWeakObjectPtr<UVesperHatch> Hatch;
    static bool OK,Seen,Moving;
    static double Facing,Gaze;
    static int Peek;
    static const bool Audio=FParse::Param(FCommandLine::Get(),TEXT("DeterministicAudio"));
    static const bool Film=FParse::Param(FCommandLine::Get(),TEXT("CellarFilm"));
    static const bool Rush=FParse::Param(FCommandLine::Get(),TEXT("CellarRush"));
    constexpr int StartFilm=480,EndFilm=1980;
    if(!T)
    {
        OK=true;
        Seen=false;
        Peek=-1;
        for(TObjectIterator<UVesperStreet> It;It;++It)
            if(It->GetWorld()==GetWorld()) Street=*It;
        bMinimap=false;
        SetLighting(FParse::Param(FCommandLine::Get(),TEXT("AuditNight")));
        SetControlRotation(FRotator(-3.,51.,0.));
    }
    if(!Door || !Street.IsValid())
    {
        UE_LOG(LogTemp,Error,TEXT("CELLAR_REVIEW missing door or watcher"));
        FPlatformMisc::RequestExit(false);
        return;
    }
    static const bool CheckStreet=FParse::Param(FCommandLine::Get(),TEXT("VesperStreetCheck"));
    if(CheckStreet)
    {
        // Follow a real sighting from the crossing. Back up along the sightline
        // for a run-up, then approach with the regular movement or riding input.
        using Phase=UVesperStreet::EPhase;
        constexpr double Scale=Survey::WorldScale;
        static const bool Mounted=FParse::Param(FCommandLine::Get(),TEXT("VesperRideCheck"));
        static const bool Walk=FParse::Param(FCommandLine::Get(),TEXT("VesperWalkCheck"));
        static const bool Rear=FParse::Param(FCommandLine::Get(),TEXT("VesperRearCheck"));
        static const bool Reel=FParse::Param(FCommandLine::Get(),TEXT("VesperTurnFilm"));
        enum class EPass { Seek, Turn, Back, Step, Hold, Charge, Again };
        static EPass Pass;
        static int Start,Corner,Recording;
        static FVector Mark;
        static double Far,Alert,CornerRange,Peak;
        static bool CheckedFace;
        if(!T)
        {
            Pass=EPass::Seek;
            Start=0;
            Recording=-1;
            Alert=Peak=0.;
            CheckedFace=false;
            if(Rear)
            {
                // Simulate two previous forward sightings. The real search
                // must still choose a viable corner, approach and settle.
                Street->ForwardPeeks=2;
                Street->PreferRear=true;
                SetControlRotation(FRotator(-3.,-129.,0.));
            }
        }
        auto Test=[&](bool Success,const TCHAR* Action)
        {
            OK&=Success;
            UE_LOG(LogTemp,Display,TEXT("VESPER_STREET_TEST %s %s %d"),Success?TEXT("PASS"):TEXT("FAIL"),Action,T);
        };
        auto Finish=[&]()
        {
            UE_LOG(LogTemp,Display,TEXT("VESPER_STREET %s mounted=%d"),OK?TEXT("PASS"):TEXT("FAIL"),int(Mounted));
            FPlatformMisc::RequestExit(false);
        };
        const double Age=(T-Start)*GetWorld()->GetDeltaSeconds();
        auto Sight=[&](const TCHAR* Name)
        {
            if(!Reel) FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Street%s.png"),Name),false,false);
            const FVector View=(Street->Eye-Street->Path.Edge).GetSafeNormal2D();
            const FVector Out=(FVector::UpVector^View)*Street->Lean;
            const bool Clear=!GetWorld()->LineTraceTestByChannel(Street->Eye*Scale,Street->WatchPoint(),
                ECC_Visibility,FCollisionQueryParams(SCENE_QUERY_STAT(VesperPeeking),false,GetPawn()));
            const double Foot=(Street->Feet-Street->Path.Edge)|Out;
            const double Face=(Street->Face-Street->Path.Edge)|Out;
            UE_LOG(LogTemp,Display,TEXT("VESPER_STREET %s range=%.2f face=%.2f foot=%.2f edge=%s sight=%d"),
                Name,FVector::Dist2D(Street->Eye,Street->Feet),Face,Foot,*Street->Path.Edge.ToString(),int(Clear));
            Test(Foot<-.24 && Face<.21,TEXT("stays tucked behind corner"));
            return Clear;
        };
        auto Next=[&](EPass To){Pass=To; Start=T;};
        if(Rear && Recording<0 && Street->Phase==Phase::Peek)
        {
            Recording=T;
            if(Audio) Wynd::ReelAudio::Start(GetWorld(),5.f);
        }
        if(Rear && Recording>=0)
        {
            const int Frame=T-Recording;
            if(Reel && Frame<240 && Frame%2==0)
                FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Turn%03d.png"),Frame/2),false,false);
            if(Frame==240 && Audio) Wynd::ReelAudio::Stop(GetWorld(),TEXT("Turn"));
        }
        if(Age>9.)
        {
            UE_LOG(LogTemp,Display,TEXT("VESPER_STREET timeout pass=%d eye=%s mark=%s"),int(Pass),
                *Street->Eye.ToString(),*Mark.ToString());
            Test(false,TEXT("progress"));
            return Finish();
        }
        if(Pass==EPass::Seek)
        {
            if(!Street->Peeking()) return;
            Corner=Street->Path.Corner;
            Mark=Street->Feet;
            if(Rear)
            {
                Test(Street->Path.Behind && ((Mark-Street->Eye)|Street->Look)<-4.,TEXT("watching from behind"));
                Next(EPass::Turn);
                return;
            }
            Test(Sight(TEXT("First")),TEXT("initial sighting"));
            SetControlRotation((Street->WatchPoint()-PlayerCameraManager->GetCameraLocation()).Rotation());
            Press(EKeys::S,true);
            Next(EPass::Back);
            return;
        }
        if(Pass==EPass::Turn)
        {
            const int N=T-Start;
            const FRotator Aim=(Street->WatchPoint()-PlayerCameraManager->GetCameraLocation()).Rotation();
            const FRotator From(-3.,-129.,0.);
            SetControlRotation(From+(Aim-From).GetNormalized()*FMath::SmoothStep(44.,75.,double(N)));
            const double Zoom=FMath::SmoothStep(92.,118.,double(N))-FMath::SmoothStep(175.,203.,double(N));
            PlayerCameraManager->SetFOV(float(77.-73.*Zoom));
            if(N==84)
                Test(Street->Peeking() && Street->Path.Corner==Corner && Sight(TEXT("Turn")),TEXT("held through turn"));
            if(N==128)
            {
                Gaze=Street->Sight.Yaw;
                Sight(TEXT("Eyes"));
                Press(EKeys::D,true);
            }
            if(N==148) Press(EKeys::D,false);
            if(N==170)
            {
                Test(Street->Peeking() && Street->Path.Corner==Corner &&
                     FMath::Abs(Street->Sight.Yaw-Gaze)>.8 && Sight(TEXT("Track")),TEXT("eyes follow sidestep"));
                for(auto& Iris:Street->Eyes)
                {
                    const FVector ToEye=(Street->Eye*Scale-Iris->GetComponentLocation()).GetSafeNormal();
                    Test(Iris->IsVisible() && (ToEye|Iris->GetForwardVector())>.998,TEXT("pupil on camera"));
                }
            }
            if(N>=213 && T-Recording>=241)
            {
                PlayerCameraManager->SetFOV(0.f);
                Press(EKeys::S,true);
                Next(EPass::Back);
            }
            return;
        }
        const double Range=FVector::Dist2D(Street->Eye,Mark);
        if(Pass==EPass::Again)
        {
            if(Street->Peeking())
            {
                Test(Sight(TEXT("Again")) && Age>=2.2 && Age<8.,TEXT("another sighting after cooldown"));
                return Finish();
            }
            if(Age>1.) SetControlRotation(FRotator(-4.,51.+90.*FMath::FloorToInt(Age),0.));
            return;
        }
        if(Pass==EPass::Back)
        {
            if(Range<21.5 && Age<3.6) return;
            Press(EKeys::S,false);
            Far=Range;
            UE_LOG(LogTemp,Display,TEXT("VESPER_STREET lane=%d from=%s to=%s reach=%.2f"),Corner,
                *Street->Eye.ToString(),*Mark.ToString(),Range);
            Press(EKeys::W,true);
            Next(EPass::Step);
            return;
        }
        if(Pass==EPass::Step)
        {
            if(Far-Range<.72 && Age<1.) return;
            Press(EKeys::W,false);
            Next(EPass::Hold);
            return;
        }
        if(Pass==EPass::Hold)
        {
            if(Mounted && Riding() && Rear && Age<1.38)
            {
                const FRotator Aim=(Street->WatchPoint()-PlayerCameraManager->GetCameraLocation()).Rotation();
                const double Turn=FMath::SmoothStep(.52,.77,Age)-FMath::SmoothStep(.95,1.24,Age);
                SetControlRotation(Aim+FRotator(0.,180.*Turn,0.));
                return;
            }
            if(Age<.55) return;
            if(Mounted && !Riding())
            {
                auto* Bay=StreetHorse.Get();
                if(!Bay) { Test(false,TEXT("missing bay")); return Finish(); }
                auto* Walker=CastChecked<AWalker>(GetPawn());
                const FVector Feet=(Walker->GetActorLocation()-FVector::UpVector*
                    Walker->GetCapsuleComponent()->GetScaledCapsuleHalfHeight())/Scale;
                Bay->SetActorEnableCollision(false);
                Bay->SetHome(Feet,(Mark-Feet).Rotation().Yaw);
                if(!Bay->Ready()) return;
                MountHorse(*Walker);
                Test(Riding(),TEXT("mounted at the crossing"));
                if(!Riding()) return Finish();
                Start=T;
                return;
            }
            Test(Far-Range>.4 && Range>10. && Street->Peeking() && Street->Path.Corner==Corner,
                 TEXT("holds through a distant step"));
            SetControlRotation((Street->WatchPoint()-PlayerCameraManager->GetCameraLocation()).Rotation());
            Test(Sight(TEXT("Hold")),TEXT("head still visible"));
            if(!Walk) Press(EKeys::LeftShift,true);
            Press(EKeys::W,true);
            Next(EPass::Charge);
            return;
        }
        Peak=FMath::Max(Peak,GetPawn()->GetVelocity().Size2D()/Scale);
        if(!CheckedFace && Range<=12.)
        {
            CheckedFace=true;
            Test(Sight(TEXT("Near")) && Street->Peeking(),TEXT("watching during approach"));
        }
        if(Street->Phase==Phase::Peek) return;
        if(Alert==0.)
        {
            Alert=Range;
            CornerRange=FVector::Dist2D(Street->Eye,Street->Path.Edge);
            FScreenshotRequest::RequestScreenshot(TEXT("StreetDuck.png"),false,false);
        }
        if(Street->Phase==Phase::Retreat) return;
        Press(EKeys::W,false);
        Press(EKeys::LeftShift,false);
        UE_LOG(LogTemp,Display,TEXT("VESPER_APPROACH mounted=%d peak=%.2f trigger=%.2f edge=%.2f hidden=%.2f"),
            int(Mounted),Peak,Alert,CornerRange,Range);
        const bool Expected=Walk?(Peak>4. && Peak<=5.1 && CornerRange<6.6):Peak>(Mounted?9.:8.);
        Test(Expected && CheckedFace && Alert<11. && Alert>5.,TEXT("close approach at speed"));
        Test(Range>1.6 && !Street->Mesh->IsVisible() && !Street->Eyes[0]->IsVisible() &&
             !Street->Eyes[1]->IsVisible() && Street->Covered(*this,Street->Feet),
             TEXT("fully behind the wall before rounding it"));
        FScreenshotRequest::RequestScreenshot(TEXT("StreetHidden.png"),false,false);
        Next(EPass::Again);
        return;
    }
    const FVector P=Door->Local(GetPawn()->GetActorLocation()/Survey::WorldScale);
    auto Check=[&](bool Valid,const TCHAR* What)
    {
        OK&=Valid;
        UE_LOG(LogTemp,Display,TEXT("CELLAR_TEST %s %s %d %s"),Valid?TEXT("PASS"):TEXT("FAIL"),What,T,*P.ToString());
    };
    auto Shot=[](const TCHAR* Name)
    {
        if(!Film) FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Cellar%s.png"),Name),false,false);
    };
    auto Aim=[&](double Pitch,double Yaw){SetControlRotation(Door->View(Pitch,Yaw));};
    auto Pan=[&](int A,int B,double Pitch,double Yaw,double EndPitch,double EndYaw)
    {
        if(T<A || T>B) return;
        const double S=FMath::SmoothStep(double(A),double(B),double(T));
        Aim(FMath::Lerp(Pitch,EndPitch,S),FMath::Lerp(Yaw,EndYaw,S));
    };
    if(Audio && !Rush && T==StartFilm) Wynd::ReelAudio::Start(GetWorld(),(EndFilm-StartFilm)/60.f+1.f);
    if(Audio && T==EndFilm) Wynd::ReelAudio::Stop(GetWorld(),TEXT("Cellar"));
    if(Film && T>=StartFilm && T<EndFilm && T%2==0)
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Cellar%04d.png"),(T-StartFilm)/2),false,false);
    auto Go=[&](int Start,int End,FKey Key,bool Reached)
    {
        if(T<Start || T>End) return;
        if(T==Start) { Moving=true; Press(Key,true); }
        if(Moving && (Reached || T==End))
        {
            Press(Key,false);
            Moving=false;
        }
    };
    Go(8,164,EKeys::W,FVector::Dist2D(GetPawn()->GetActorLocation(),Survey::TownPin())>695.);
    if(T<455 && !Seen && Street->Peeking())
    {
        Seen=true;
        Peek=T;
        SetControlRotation((Street->WatchPoint()-PlayerCameraManager->GetCameraLocation()).Rotation());
    }
    if(Seen && T==Peek+9) Shot(TEXT("Watcher"));
    if(T==458) Check(Seen,TEXT("peeking"));
    if(T==462)
    {
        FHitResult Ground;
        const FVector A=Door->Sill+Door->Out*1.76;
        Check(GetWorld()->LineTraceSingleByChannel(Ground,(A+FVector::UpVector*1.41)*Survey::WorldScale,
            (A-FVector::UpVector*2.2)*Survey::WorldScale,ECC_Visibility,FCollisionQueryParams(NAME_None,false,GetPawn())) &&
            FinishTravel(Ground.ImpactPoint+FVector(0,0,95),Door->View(-6.,0.)),TEXT("approach"));
    }
    if(T==486)
    {
        Check(Street->AtHome() && FacingHome()==Door,TEXT("returned"));
        Press(EKeys::E,true);
    }
    if(T==488) Press(EKeys::E,false);
    Go(527,614,EKeys::W,P.X>=1.01);
    if(T==618)
    {
        auto* House=Mode->WyndInterior();
        Host=House?House->FindComponentByClass<UVesperStalker>():nullptr;
        Hatch=House?House->FindComponentByClass<UVesperHatch>():nullptr;
        Check(Host.IsValid() && Hatch.IsValid() && Room()==EOrraRoom::Wynd,TEXT("entered"));
        if(!Host.IsValid() || !Hatch.IsValid()) { FPlatformMisc::RequestExit(false); return; }
        Check(!Host->BlindsClosed() && !Host->AtHatch() && Host->UpstairsSteps()==0,TEXT("open window on entry"));
        Facing=Host->GetRelativeRotation().Yaw;
        Gaze=Host->Gaze().Yaw;
        Aim(-6.,0.);
    }
    if(T==633) Shot(TEXT("Entry"));
    Go(639,708,EKeys::D,P.Y>=1.28);
    Pan(695,719,-6.,0.,-3.,-34.);
    if(T==733)
    {
        Check(Host.IsValid() && FMath::Abs(FMath::FindDeltaAngleDegrees(Facing,Host->GetRelativeRotation().Yaw))<1. &&
              FMath::Abs(Gaze-Host->Gaze().Yaw)>7.,TEXT("eyes track while still"));
        Shot(TEXT("Gaze"));
    }
    Pan(735,744,-3.,-34.,-11.,58.);
    Pan(750,761,-11.,58.,-3.,-34.);
    if(T==762)
    {
        Shot(TEXT("Caught"));
        Check(Host.IsValid() && FMath::Abs(FMath::FindDeltaAngleDegrees(Facing,Host->GetRelativeRotation().Yaw))>1.,
              TEXT("caught turning"));
    }
    Pan(785,816,-3.,-34.,-46.,0.);
    if(T==824) Shot(TEXT("Hatch"));
    if(T==825)
    {
        Check(DoorPrompt()!=nullptr && Hatch.IsValid() && !Hatch->IsOpen(),TEXT("latch"));
        Press(EKeys::E,true);
    }
    if(T==827) Press(EKeys::E,false);
    if(T==860) Shot(TEXT("Swing"));
    if(T==901)
    {
        Check(Hatch.IsValid() && Hatch->IsOpen() && !DoorPrompt(),TEXT("opening"));
        Shot(TEXT("Stair"));
    }
    Go(905,1080,EKeys::W,P.X>=6.89);
    if(T==961) Shot(TEXT("Down"));
    Pan(961,1023,-46.,0.,-7.,0.);
    Pan(1033,1094,-7.,0.,-9.,-114.);
    if(T==1083)
    {
        Check(Room()==EOrraRoom::Wynd && P.X>6.38 && P.Z< -2.3 &&
              GetCharacter()->GetCharacterMovement()->IsMovingOnGround(),TEXT("descent"));
    }
    auto StreetDoorAt=[&](double Angle)
    {
        return Mode->WyndLeaf() && Mode->WyndLeaf()->GetRelativeRotation().Equals(Door->View(0.,Angle),.2);
    };
    if(T==1116)
    {
        Shot(TEXT("Workshop"));
        Check(P.Y>Vesper::Left && Host.IsValid() && Host->UpstairsSteps()==0 && !Host->AtHatch() &&
            !Host->BlindsClosed() && StreetDoorAt(-96.),TEXT("waits on descent and landing"));
    }
    Pan(1116,1129,-9.,-114.,-10.,-90.);
    Go(1123,Rush?1174:1185,EKeys::W,P.Y<=(Rush?-.55:-1.10));
    if(Rush)
    {
        if(T==1176)
        {
            Check(P.Y<-.45 && Host.IsValid() && !Host->AtHatch(),TEXT("entered workshop then turned back"));
            Press(EKeys::LeftShift,true);
        }
        Go(1177,1223,EKeys::S,P.Y>=1.25);
        Pan(1209,1231,-10.,-90.,25.,-180.);
        if(T==1226)
        {
            Check(P.Y>1. && Host.IsValid() && Host->AtHatch() && Host->BlindsClosed() &&
                  Mode->RipperDoorShut() && StreetDoorAt(0.),TEXT("ready before sprint up stairs"));
        }
        Go(1232,1380,EKeys::W,P.X<=1.65);
        if(T==1249) Shot(TEXT("Rush"));
        if(T==1382)
        {
            Press(EKeys::LeftShift,false);
            Check(P.X<2.15 && P.Z>.8 && Host.IsValid() && Host->HasExpression(true) &&
                  Host->AtHatch() && Mode->RipperDoorShut(),TEXT("fast ascent"));
            UE_LOG(LogTemp,Display,TEXT("CELLAR_RUSH %s"),OK?TEXT("PASS"):TEXT("FAIL"));
            FPlatformMisc::RequestExit(false);
        }
        return;
    }
    Pan(1172,1210,-10.,-90.,-4.,-171.);
    if(T==1221)
    {
        Shot(TEXT("Table"));
        Check(P.Y<-.88 && Host.IsValid() && Host->UpstairsSteps()>0 && !Host->BlindsClosed(),
              TEXT("ran after entering main room"));
        FCollisionQueryParams Test(SCENE_QUERY_STAT(CellarAisle),false,GetPawn());
        auto Clear=[&](double Y)
        {
            const double Z=.93-Vesper::Depth;
            return !GetWorld()->SweepTestByChannel(Door->Inside(6.85,Y,Z)*Survey::WorldScale,
                Door->Inside(2.1,Y,Z)*Survey::WorldScale,FQuat::Identity,ECC_Pawn,
                FCollisionShape::MakeCapsule(35.,90.),Test);
        };
        Check(Clear(-3.63) && Clear(-.38),TEXT("aisles either side of workbench"));
    }
    if(T==1290)
    {
        Check(Host.IsValid() && !Host->AtHatch() && Host->UpstairsSteps()==6 &&
            FVector::Dist2D(Host->GetRelativeLocation()/Survey::WorldScale,FVector(1.21,1.52,0.))<.10,
            TEXT("ran to window"));
        Check(Mode->RipperDoorShut() && StreetDoorAt(0.) && !Host->BlindsClosed(),
              TEXT("street door closed before shutters"));
    }
    if(T==1350)
    {
        Check(Host.IsValid() && Host->BlindsClosed(),TEXT("shutters closed"));
        if(!Film) SetLighting(true);
    }
    if(T==1408)
    {
        Shot(TEXT("Night"));
        Check(Host.IsValid() && Host->AtHatch() && Host->HasExpression(true) &&
            Host->UpstairsSteps()==8 && Host->BlindsClosed(),TEXT("returned with blinds shut"));
    }
    if(!Film && T==1410) SetLighting(false);
    if(Film) Pan(1389,1412,-4.,-171.,-7.,-90.);
    else if(T==1410) Aim(-7.,-90.);
    Go(1413,1477,EKeys::S,P.Y>=1.288);
    Pan(1459,1489,-7.,-90.,26.,-180.);
    Go(1490,1670,EKeys::W,P.X<=1.58);
    if(T==1556) Shot(TEXT("Up"));
    Pan(1556,1600,26.,180.,6.,180.);
    Pan(1615,1655,6.,180.,6.,194.);
    if(T==1672)
    {
        Check(Room()==EOrraRoom::Wynd && P.X<2.19 && P.Z>.82 &&
              GetCharacter()->GetCharacterMovement()->IsMovingOnGround(),TEXT("ascent"));
        if(Host.IsValid()) SetControlRotation((Host->GetSocketLocation(TEXT("Head"))-PlayerCameraManager->GetCameraLocation()).Rotation());
    }
    if(T==1701)
    {
        Check(Host.IsValid() && Host->AtHatch() && Host->HasExpression(true),TEXT("grinning at hatch"));
        Shot(TEXT("Grin"));
        if(Host.IsValid()) Facing=Host->GetRelativeRotation().Yaw;
    }
    // Cross his sightline while watching his face. The same movement before
    // descending must leave him planted. Now he should turn, still at the hatch.
    Go(1702,1728,EKeys::D,P.Y<.48);
    Go(1729,1783,EKeys::S,P.Y<=-.99);
    if(T>=1702 && T<1830 && Host.IsValid())
    {
        SetControlRotation((Host->GetSocketLocation(TEXT("Head"))-PlayerCameraManager->GetCameraLocation()).Rotation());
        if(T==1730) Shot(TEXT("Passing"));
    }
    if(T==1824)
    {
        Check(Host.IsValid() && Host->HasExpression(true) && Host->AtHatch() && P.Y<-.77 &&
              FMath::Abs(FMath::FindDeltaAngleDegrees(Facing,Host->GetRelativeRotation().Yaw))>39. &&
              FVector::Dist2D(Host->GetRelativeLocation()/Survey::WorldScale,FVector(.76,1.16,0.))<.02,
              TEXT("tracks in plain sight without leaving hatch"));
        Shot(TEXT("Watching"));
    }
    if(T==1830) Facing=FRotator::NormalizeAxis(GetControlRotation().Yaw-Door->View(0.,0.).Yaw);
    Pan(1830,1856,0.,Facing,-5.,Facing>0.?180.:-180.);
    Go(1857,1874,EKeys::D,P.Y<=Door->Jamb()+.06);
    Go(1875,1904,EKeys::W,P.X<1.52);
    if(T==1906)
    {
        Shot(TEXT("FrontDoor"));
        Check(Mode->RipperDoorShut() && StreetDoorAt(0.) && DoorPrompt()!=nullptr,TEXT("front door latched"));
        Press(EKeys::E,true);
    }
    if(T==1908) Press(EKeys::E,false);
    if(T==1943)
        Check(!Mode->RipperDoorShut() && StreetDoorAt(96.),TEXT("front door reopens from inside"));
    Go(1944,2024,EKeys::W,P.X<=-1.96);
    if(T==2026)
    {
        Check(P.X< -1.60 && Room()==EOrraRoom::Outside,TEXT("walk past him and out"));
        Check(JumpToLandmark(ELandmark::Town),TEXT("map return"));
    }
    if(T==2044)
    {
        Check(!Host.IsValid() && !Hatch.IsValid() && !Mode->OccupiedHome() && !Street->AtHome() &&
              !Mode->RipperDoorShut(),TEXT("released"));
        UE_LOG(LogTemp,Display,TEXT("CELLAR_REVIEW %s"),OK?TEXT("PASS"):TEXT("FAIL"));
        FPlatformMisc::RequestExit(false);
    }
}
