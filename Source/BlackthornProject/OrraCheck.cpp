#include "Explorer.h"
#include "Audio.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/World.h"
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
    static const bool Film=FParse::Param(FCommandLine::Get(),TEXT("OrraFilm"));
    enum Visit { Still, Porch, Enter, Pan, Down, Up, Landing, Return, Leave };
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
        {TEXT("Descent"),-2.,6.5,-27.,180.,Down},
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
        {TEXT("Climb"),1.3,0.,24.,180.,Up},
        {TEXT("Landing"),-2.,6.5,6.,0.,Landing},
        {TEXT("Aisle"),55.,16.7,9.,-90.,Return},
        {TEXT("Exit"),2.52,0.,16.,180.},
        {TEXT("Outside"),123.,136.6,-6.,-90.,Leave}
    };
    static int Index=0,T=0;
    static bool Failed=false;
    static double Last=0.;
    static TArray<double> Times;
    const FVector World=GetPawn()->GetActorLocation()/Survey::WorldScale;
    auto* Move=GetCharacter()->GetCharacterMovement();
    auto Fail=[&](const TCHAR* What)
    {
        UE_LOG(LogTemp,Error,TEXT("ORRA_CHECK FAIL %s stop=%d frame=%d room=%d %s"),
               What,Index,InspectionFrame,int(Room()),*World.ToString());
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
    if(Index==0 && Walk && World.Y<135.21)
    {
        if(Frame>240) { Fail(TEXT("approach")); return; }
        if(Frame==15) Press(EKeys::W,true);
        return;
    }
    if(Index==0 && Walk && T==0) Press(EKeys::W,false);
    auto Shot=[](const TCHAR* Name){ FScreenshotRequest::RequestScreenshot(FString(Name)+TEXT(".png"),false,false); };
    // Check a strip the width of the capsule down the centre of each doorway.
    const FVector CryptSill=Orra::ToWorld(EOrraRoom::Nave,{55.,19.,0.});
    auto Blocked=[&](bool West)
    {
        const FVector Centre=West?Orra::West()+FVector(0.,0.,2.55):CryptSill+FVector(0.,0.,1.2);
        const FVector Span=West?FVector(0.,3.,0.):FVector(1.6,0.,0.);
        return GetWorld()->SweepTestByChannel((Centre-Span)*Survey::WorldScale,(Centre+Span)*Survey::WorldScale,
            FQuat::Identity,ECC_Pawn,FCollisionShape::MakeSphere(35.f),
            FCollisionQueryParams(SCENE_QUERY_STAT(ChurchDoor),false,GetPawn()));
    };
    if(Index==UE_ARRAY_COUNT(Stops))
    {
        if(Room()!=EOrraRoom::Outside) { Fail(TEXT("exit")); return; }
        if(Walk)
        {
            if(T==0) Press(EKeys::W,true);
            if(T==65)
            {
                Press(EKeys::W,false);
                SetControlRotation({9.,90.,0.});
            }
            if(++T<130) return;
            if(World.Y>=133. || !Blocked(true)) { Fail(TEXT("west door return")); return; }
            UE_LOG(LogTemp,Display,TEXT("ORRA_DOOR PASS closed after retreat"));
        }
        UE_LOG(LogTemp,Display,TEXT("ORRA_CHECK PASS visits=%d walk=%d"),Index,int(Walk));
        FPlatformMisc::RequestExit(false);
        return;
    }
    const auto& Stop=Stops[Index];
    const bool Opening=Stop.Action==Enter || Stop.Action==Down;
    const bool Door=Opening || Stop.Action==Return || Stop.Action==Leave;
    const auto Dest=Stop.Action==Leave?EOrraRoom::Outside:Stop.Action==Down?EOrraRoom::Tomb:
                    Door?EOrraRoom::Nave:Room();
    const FRotator View(Stop.Pitch,Stop.Yaw+Orra::Yaw(Dest),0.);
    const bool Turning=Walk && Stop.Action==Pan;
    const bool Flight=Walk && (Stop.Action==Down || Stop.Action==Up);
    const FVector P=Orra::ToLocal(Room(),World);
    if(T==0)
    {
        if(Door)
        {
            // E opens the leaves. Hold still for the swing, then walk in,
            // stop inside the sill and back out before continuing. Both
            // return trips must work without another E or a camera cut.
            static int DoorTime=0,Pause=0;
            static FVector Start,Previous;
            static FRotator Facing;
            const bool West=Stop.Action==Enter || Stop.Action==Leave;
            const bool Record=Film && Stop.Action==Enter;
            const int Tick=DoorTime++,Tap=Tick-(Record?24:0);
            const int Go=Opening?48:0;
            const auto Source=Stop.Action==Enter?EOrraRoom::Outside:Stop.Action==Return?EOrraRoom::Tomb:EOrraRoom::Nave;
            if(Tick==0)
            {
                Previous=Start=World;
                Facing=GetControlRotation();
                if(Room()!=Source || Blocked(West)!=Opening) { Fail(TEXT("initial collision")); return; }
            }
            if(Tick>450 || FVector::Dist(World,Previous)>.21 || !GetControlRotation().Equals(Facing,.05) ||
               !PlayerCameraManager || PlayerCameraManager->bEnableFading || IsLookInputIgnored() ||
               IsMoveInputIgnored() || FVector::Dist(PlayerCameraManager->GetCameraLocation(),GetPawn()->GetActorLocation())>103.)
            { Fail(TEXT("continuous passage")); return; }
            if(Opening && Tap<=Go)
            {
                if(Room()!=Source || FVector::Dist(World,Start)>.01) { Fail(TEXT("E moved player")); return; }
                if(Tap==0)
                {
                    if(!DoorPrompt()) { Fail(TEXT("prompt")); return; }
                    Press(EKeys::E,true);
                }
                if(Tap==2) Press(EKeys::E,false);
                if(!Record && Tap==0) Shot(West?TEXT("Latch"):TEXT("CryptLatch"));
                if(!Record && Tap==22) Shot(West?TEXT("Opening"):TEXT("CryptOpening"));
                if(!Record && Tap==Go) Shot(West?TEXT("Open"):TEXT("CryptOpen"));
            }
            if(Record && Tick<276 && Tick%2==0)
                FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Swing%03d.png"),Tick/2),false,false);
            if(Tap<Go) return;
            if(Tap==Go)
            {
                if(Blocked(West)) { Fail(TEXT("opening blocked")); return; }
                Press(EKeys::W,true);
            }
            const FVector Direction=(West?FVector::RightVector:-FVector::ForwardVector)*(Opening?1.:-1.);
            const FVector Sill=West?Orra::West():CryptSill;
            const double Along=(World-Sill).Dot(Direction),Before=(Previous-Sill).Dot(Direction);
            Previous=World;
            if(!Record)
            {
                if(Before<0. && Along>=0.)
                    Shot(West?(Opening?TEXT("WestIn"):TEXT("WestOut")):(Opening?TEXT("CryptIn"):TEXT("CryptOut")));
                if(West && Before<(Opening?3.:-8.) && Along>=(Opening?3.:-8.))
                    Shot(Opening?TEXT("ScreenIn"):TEXT("ScreenOut"));
                if(West && Before<(Opening?8.:-3.) && Along>=(Opening?8.:-3.))
                    Shot(Opening?TEXT("NarthexIn"):TEXT("PorchOut"));
            }
            if(Walk && Opening && !Record && Pause>=0)
            {
                if(!Pause && Along<.18) return;
                if(++Pause==1) Press(EKeys::W,false);
                if(Pause==38)
                {
                    if(!Move->IsMovingOnGround() || !Move->Velocity.IsNearlyZero() || Along>.8 || Blocked(West))
                    { Fail(TEXT("hold in doorway")); return; }
                    Press(EKeys::S,true);
                }
                if(Pause<=38 || Along> -1.) return;
                if(Room()!=Source) { Fail(TEXT("backing out")); return; }
                Press(EKeys::S,false);
                Press(EKeys::W,true);
                Pause=-1;
                UE_LOG(LogTemp,Display,TEXT("ORRA_DOOR PASS %s stop and reverse"),Stop.Name);
            }
            const FVector End=Orra::ToWorld(Dest,{Stop.X,Stop.Y,0.});
            if((World-End).Dot(Direction)<0. || (Record && Tick<275)) return;
            Press(EKeys::W,false);
            Move->StopMovementImmediately();
            if(Room()!=Dest || !Move->IsMovingOnGround()) { Fail(TEXT("door")); return; }
            UE_LOG(LogTemp,Display,TEXT("ORRA_DOOR PASS %s continuous walk"),Stop.Name);
            DoorTime=Pause=0;
            SetControlRotation(View);
        }
        else if(Walk && (Stop.Action==Porch || Stop.Action==Landing)) SetControlRotation(View);
        else
        {
            // The capsule remains full height when the nave is scaled.
            const double Z=Room()==EOrraRoom::Outside?Orra::Porch().Z-1.:
                           Room()==EOrraRoom::Tomb && Stop.X<0.?Orra::Stair(Stop.X,Stop.Y):0.;
            const FVector Goal=Orra::ToWorld(Room(),{Stop.X,Stop.Y,Z})+FVector::UpVector;
            if(!FinishTravel(Goal*Survey::WorldScale,View,true))
            { Fail(TEXT("pose")); return; }
        }
    }
    if(T==34)
    {
        if(Stop.Action==Porch)
        {
            SetControlRotation(FRotator(0.,-90.,0.));
            const bool Away=DoorPrompt()!=nullptr;
            SetControlRotation(View);
            if(Away || !FacingWestDoor()) { Fail(TEXT("west door approach")); return; }
        }
        UE_LOG(LogTemp,Display,TEXT("ORRA_POSE %s %s"),Stop.Name,*P.ToString());
        if(FVector::Dist2D(P,{Stop.X,Stop.Y,0.})>.52 || !Move->IsMovingOnGround())
        { Fail(TEXT("floor")); return; }
        Shot(Stop.Name);
    }
    if(T>=40 && Walk && Stop.Action==Enter)
    {
        // Walk the full aisle and turn right at the compass. Door checks
        // alone would miss an obstruction between the pews and the crypt.
        if(T>1040 || FMath::Abs(World.Z-Orra::Origin(EOrraRoom::Nave).Z-.90)>.12) { Fail(TEXT("aisle")); return; }
        if(P.X<54.95)
        {
            if(T==40) Press(EKeys::W,true);
            ++T;
            return;
        }
        if(P.Y<16.2)
        {
            if(GetControlRotation().Vector().X>-.9)
            {
                Move->StopMovementImmediately();
                SetControlRotation(FRotator(0.,Orra::Yaw(Room())+90.,0.));
            }
            ++T;
            return;
        }
        Press(EKeys::W,false);
        if(!DoorPrompt()) { Fail(TEXT("aisle door")); return; }
        UE_LOG(LogTemp,Display,TEXT("ORRA_AISLE PASS %s"),*P.ToString());
    }
    if(T>=40 && Flight)
    {
        // Both routes run toward -X, cross the full half-landing, and
        // return along +X. Only the direction across the landing changes.
        static int Leg=0;
        const bool Descending=Stop.Action==Down;
        if(T>900 || Room()!=EOrraRoom::Tomb || !Move->IsMovingOnGround() ||
           FMath::Abs(P.Z-Orra::Stair(P.X,P.Y)-.9)>.26)
        { Fail(TEXT("stairs")); return; }
        if(T==40) Press(EKeys::W,true);
        if(Leg==0 && P.X<=-24.)
        {
            Move->StopMovementImmediately();
            SetControlRotation({0.,Descending?-90.:90.,0.});
            Shot(Descending?TEXT("TurnDown"):TEXT("TurnUp"));
            ++Leg;
        }
        else if(Leg==1 && (Descending?P.Y<=0.:P.Y>=6.5))
        {
            Move->StopMovementImmediately();
            SetControlRotation({Descending?-24.:24.,0.,0.});
            Shot(Descending?TEXT("LowerFlight"):TEXT("UpperFlight"));
            ++Leg;
        }
        if(Leg<2 || P.X<(Descending?1.3:-2.))
        {
            ++T;
            return;
        }
        Press(EKeys::W,false);
        Move->StopMovementImmediately();
        Leg=0;
        UE_LOG(LogTemp,Display,TEXT("ORRA_STAIR PASS dir=%d flights=2 frames=%d"),Descending?1:-1,T-40);
    }
    if(T>=40 && Turning)
    {
        const double Now=FPlatformTime::Seconds();
        if(T==40) Times.Reset();
        if(T>40) Times.Add((Now-Last)*1000.);
        Last=Now;
        SetControlRotation(FRotator(8.,Orra::Yaw(Room())+T-40.,0.));
        if(T<400){ ++T; return; }
        Times.Sort();
        double Mean=0.;
        for(double Time:Times) Mean+=Time/Times.Num();
        UE_LOG(LogTemp,Display,TEXT("ORRA_PAN %s mean=%.2fms p95=%.2fms"),Stop.Name,Mean,Times[341]);
    }
    if(++T>40) { ++Index; T=0; }
}
