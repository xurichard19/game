#include "Explorer.h"
#include "WyndImpact.h"
#include "WyndSidearm.h"
#include "Engine/StaticMesh.h"
#include "GroundsMode.h"
#include "Components/StaticMeshComponent.h"
#include "AudioMixerBlueprintLibrary.h"
#include "Components/AudioComponent.h"
#include "Camera/CameraComponent.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CommandLine.h"
#include "Misc/App.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "UnrealClient.h"

// Match the offline mixer's 30 Hz clock. Record one frame per tick and
// cut to the stair after the hearth.
void ARoamController::FilmWynd(const FWyndDoor& Door,int Tick)
{
    constexpr int Start=33,Length=345;
    const int Frame=Tick-Start;
    static bool Passed;
    if(!Tick)
    {
        bMinimap=false;
        SetLighting(false);
        Passed=FinishTravel((Door.Sill+Door.Out*1.92+FVector::UpVector*.99)*Survey::WorldScale,
                            Door.View(-7.,0.));
    }
    if(Frame==0) UAudioMixerBlueprintLibrary::StartRecordingOutput(this,12.f);
    if(Frame==16) Press(EKeys::E,true);
    if(Frame==18) Press(EKeys::E,false);
    if(Frame==75)
    {
        auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
        auto* Leaf=Mode->WyndLeaf();
        auto* Fire=Leaf?Leaf->GetOwner()->FindComponentByClass<UAudioComponent>():nullptr;
        Passed &= Mode->OccupiedHome()==&Door && Fire && Fire->IsPlaying();
        UE_LOG(LogTemp,Display,TEXT("WYND_AUDIO %s"),Fire && Fire->IsPlaying()?TEXT("PASS"):TEXT("FAIL"));
        Press(EKeys::W,true);
    }
    if(Frame==112) Press(EKeys::W,false);
    if(Frame>=75 && Frame<174)
    {
        const float T=FMath::SmoothStep(77.f,150.f,float(Frame));
        SetControlRotation(Door.View(-9.-18.*T,Door.Jamb()*(-11.+6.*T)));
    }
    if(Frame==174)
        Passed &= FinishTravel(Door.Inside(.66,2.475,.935)*Survey::WorldScale,Door.View(22.,0.));
    if(Frame==184) Press(EKeys::W,true);
    if(Frame==244) Press(EKeys::W,false);
    if(Frame>=222)
    {
        const float Pan=FMath::SmoothStep(242.f,316.f,float(Frame));
        SetControlRotation(Door.View(22.-36.*FMath::SmoothStep(222.f,285.f,float(Frame)),-131.*Pan));
    }
    if(Frame>=0 && Frame<Length)
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Threshold%03d.png"),Frame),false,false);
    if(Frame==Length)
        UAudioMixerBlueprintLibrary::StopRecordingOutput(this,EAudioRecordingExportType::WavFile,
                                                         TEXT("Threshold"),TEXT(""));
    if(Frame>=Length+65)
    {
        Passed &= GetPawn()->GetActorLocation().Z>733.99*Survey::WorldScale;
        UE_LOG(LogTemp,Display,TEXT("WYND_FILM %s"),Passed?TEXT("PASS"):TEXT("FAIL"));
        FPlatformMisc::RequestExit(false);
    }
}

// Use the same controller events as a player. Only the camera path and
// the initial landing are staged for the close-up.
void ARoamController::InspectSidearm(const FWyndDoor& Door,int Tick)
{
    constexpr int Intro=210,Start=100+Intro,Length=330;
    static const bool Film=FParse::Param(FCommandLine::Get(),TEXT("ValeReel"));
    // Also allow the 60 Hz take to run without the PNG and audio exports.
    const int Rate=Film || (FApp::UseFixedTimeStep() &&
        FMath::IsNearlyEqual(FApp::GetFixedDeltaTime(),1./60.,.0001))?2:1;
    const int Frame=Tick/Rate-Start;
    const int Sample=Tick-(Start-Intro)*Rate;
    // UE 5.9's offline mixer retains the 1/30 s step from device startup.
    // Render one audio block per pair of video frames during this take.
    if(Film && Sample>=0 && Sample<=(Intro+Length)*Rate)
    {
        static auto* Mixer=IConsoleManager::Get().FindConsoleVariable(TEXT("au.nrt.RenderEveryTick"));
        if(Mixer) Mixer->Set(Tick%Rate==0?1:0,ECVF_SetByCode);
    }
    const double T=double(Sample)/Rate-Intro;
    if(Frame>=-Intro && Frame<43)
    {
        const double Down=FMath::SmoothStep(-182.,-145.,T);
        const double Turn=FMath::SmoothStep(-186.,-169.,T);
        const double Across=FMath::SmoothStep(-113.,-73.,T);
        const double Back=FMath::SmoothStep(-45.,1.,T);
        SetControlRotation(Door.View(15.2-18.*Down-6.*Across-4.2*Back,12.9*(1.-Turn)-.1*Across+12.1*Back));
    }
    if(Frame>=43 && Frame<Length)
    {
        const double Pan=FMath::SmoothStep(43.,86.,T);
        const double Drift=FMath::SmoothStep(92.,119.,T);
        const double Sweep=FMath::SmoothStep(178.,274.,T);
        const double Look=FMath::SmoothStep(213.,225.,T)-FMath::SmoothStep(239.,263.,T);
        SetControlRotation(Door.View(-13.+8.*Pan-3.*Drift+2.*FMath::Sin(Sweep*12.)+Look,
                                     12.-115.*Pan-6.*Drift-20.*Sweep-4.3*Look));
    }
    if(Film && Sample>=0 && Frame<Length)
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Knight%03d.png"),Sample),false,false);
    if(Tick%Rate) return;
    static bool Passed;
    const auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
    auto* Walker=CastChecked<AWalker>(GetPawn());
    const auto* Item=Walker->HeldItem();
    auto Check=[&](bool Good,const TCHAR* What)
    {
        UE_LOG(LogTemp,Display,TEXT("WYND_ITEM %s %s at %d count=%d marks=%d"),Good?TEXT("PASS"):TEXT("FAIL"),
            What,Frame,Item?Item->Remaining():-1,Wynd::CountImpacts(Walker));
        Passed &= Good;
    };
    auto Tap=[Frame,this](int When,const FKey& Key)
    {
        if(Frame==When) Press(Key,true);
        if(Frame==When+2) Press(Key,false);
    };
    // A wall prop changes apparent scale during pickup. Neither glove nor
    // cuff should shrink with it, even at the first reach or mid-swing.
    if(Frame==-191 || Frame==-97 || Frame==29 || Frame==144 || Frame==168)
    {
        const UStaticMeshComponent *Glove=nullptr,*Cuff=nullptr;
        TInlineComponentArray<UStaticMeshComponent*> Parts(Walker);
        for(const auto* Part:Parts)
        {
            if(!Part->IsVisible() || !Part->GetStaticMesh()) continue;
            const FName Name=Part->GetStaticMesh()->GetFName();
            if(Name==(Frame<0?TEXT("ValeHandKnife"):TEXT("ValeHandRight"))) Glove=Part;
            if(Name==TEXT("ValeVambraceRight")) Cuff=Part;
        }
        const FVector Joint=FVector(-.032,-.239,-.053)*Survey::WorldScale;
        Check(Glove && Cuff && Glove->GetRelativeScale3D().Equals(FVector::OneVector) &&
              Cuff->GetRelativeScale3D().Equals(FVector::OneVector) &&
              Glove->GetRelativeTransform().TransformPosition(Joint).Equals(Cuff->GetRelativeLocation(),.01),
              TEXT("full-size wrist seated in cuff"));
    }
    // Check the actual attached glove in camera space, including wrist
    // rotation and animation blend. +X on the leather pad faces the palm.
    if(Frame==-135 || Frame==-97 || Frame==-89)
    {
        double Facing=0.;
        TInlineComponentArray<UStaticMeshComponent*> Parts(Walker);
        for(const auto* Part:Parts)
        {
            if(!Part->IsVisible() || !Part->GetStaticMesh() ||
                Part->GetStaticMesh()->GetFName()!=TEXT("ValeHandKnife")) continue;
            const auto& Glove=Part->GetRelativeTransform();
            const FVector Pad=Glove.TransformPosition(FVector(-.02,-.18,-.024)*Survey::WorldScale);
            const FVector Palm=Glove.GetRotation().RotateVector(FRotator(0.,-8.,7.).Quaternion().GetAxisX());
            Facing=FVector::DotProduct(Palm,-Pad.GetSafeNormal());
        }
        UE_LOG(LogTemp,Display,TEXT("WYND_PALM frame=%d facing=%.3f"),Frame,Facing);
        Check(Frame==-97?Facing>.32:Facing<-.32,Frame==-97?TEXT("palm toward view"):TEXT("plates toward view"));
    }
    auto PaceIs=[&](float Scale)
    {
        const auto* Move=Walker->GetCharacterMovement();
        const float Base=Preferences.Pace(false);
        const float Walk=Room()==EOrraRoom::Wynd?FMath::Min(Base,265.f):Base;
        return FMath::IsNearlyEqual(Move->MaxWalkSpeed,Walk*Scale,.01f) &&
               FMath::IsNearlyEqual(Move->MaxWalkSpeedCrouched,FMath::Min(220.f,.5f*Base)*Scale,.01f);
    };
    if(Tick==0)
    {
        bMinimap=false;
        SetLighting(false);
        Passed=FinishTravel((Door.Sill+Door.Out*1.92+FVector::UpVector*.99)*Survey::WorldScale,Door.View(-7.,0.));

        // Replay the same input in fresh states without advancing the player's stream.
        using EPace=FWyndAccuracy::EPace;
        struct FProfile { Wynd::EItem Type; float Relative; };
        constexpr FProfile Profiles[]={{Wynd::EItem::Rifle,1.f},{Wynd::EItem::Pistol,1.08f},{Wynd::EItem::Compact,1.15f}};
        double Baseline=0.;
        for(const auto& Profile:Profiles)
        {
            const auto& Style=Wynd::Styles[int32(Profile.Type)];
            FWyndAccuracy State;
            const float Scale=Style.SpreadScale;
            bool Good=State.Radius(Scale)==0.f && State.Sample(Profile.Type).IsZero();
            float Previous=0.f;
            double Total=0.;
            FVector2D Sequence[8];
            for(int i=0;i<UE_ARRAY_COUNT(Sequence);++i)
            {
                State.Advance(.16f,0.f,EPace::Walk);
                const float Radius=State.Radius(Scale); // Sample updates the next radius.
                Sequence[i]=State.Sample(Profile.Type);
                const double Error=Sequence[i].Size();
                Good &= Error>0. && Error<=Radius && (i>=2 || Radius>Previous);
                Total+=Error;
                Previous=Radius;
            }
            State.Advance(.1f,2.f,EPace::Crouch); // Full burst while crouch-walking.
            const float Low=State.Radius(Scale);
            const FVector2D Moving=State.Sample(Profile.Type);
            Good &= Moving.Size()<=Low;
            State.Advance(.6f,0.f,EPace::Walk);
            Good &= State.Radius(Scale)==0.f && State.Sample(Profile.Type).IsZero();
            for(const auto& Expected:Sequence)
            {
                State.Advance(.16f,0.f,EPace::Walk);
                Good &= State.Sample(Profile.Type).Equals(Expected,1.e-6);
            }
            State.Advance(.6f,0.f,EPace::Walk);
            State.Advance(.3f,4.f,EPace::Walk);
            const float Walk=State.Radius(Scale);
            if(Profile.Type==Wynd::EItem::Rifle) Baseline=Total;
            UE_LOG(LogTemp,Display,TEXT("WYND_SCATTER %s burst=%.4f crouch=%.4f walk=%.4f"),Style.Label,Previous,Low,Walk);
            Check(Good && FMath::IsNearlyEqual(Low,.042f*Profile.Relative,.0005f) &&
                  FMath::IsNearlyEqual(Walk,.091f*Profile.Relative,.0005f) &&
                  FMath::IsNearlyEqual(Total,Baseline*Profile.Relative,.0001),Style.Label);
        }
    }
    Tap(-Intro-79,EKeys::E);
    if(Frame==-Intro-23)
    {
        Check(Mode->OccupiedHome()==&Door,TEXT("entered"));
        Passed &= FinishTravel(Door.Inside(3.61,.96,.935)*Survey::WorldScale,Door.View(15.2,12.9));
    }
    if(Frame==-Intro)
    {
        Check(PickupSlot()==5,TEXT("knife bracket"));
        if(Film) UAudioMixerBlueprintLibrary::StartRecordingOutput(this,(Intro+Length)/30.f+1.f);
    }
    Tap(-197,EKeys::E);
    if(Frame==-174)
    {
        Check(Item && Item->IsKnife() && Item->Ready() && !Item->Owns(Wynd::EItem::Pistol) && PaceIs(1.f),TEXT("knife pickup and pace"));
        // Probe either side of the same cabinet face without leaving marks.
        const FVector Direction=Door.View(0.,0.).Vector();
        FVector Point;
        const bool Found=Wynd::CanPlaceSlash(Walker,Walker->Eyes()->GetComponentLocation(),Direction,&Point);
        auto InRange=[&](double Distance)
        {
            return Found && Wynd::CanPlaceSlash(Walker,Point-Direction*(Distance*Survey::WorldScale),Direction);
        };
        Check(InRange(1.65) && !InRange(1.68) && !Wynd::CountImpacts(Walker),TEXT("reach 1.65 m hit / 1.68 m miss"));
    }
    if(Frame==-168) Press(EKeys::S,true);
    // Measure on the clear walk away from the display. The later switch
    // takes place close to a cabinet and can constrain actual velocity.
    if(Frame==-158)
    {
        const double Speed=Walker->GetVelocity().Size2D();
        UE_LOG(LogTemp,Display,TEXT("WYND_PACE %d Hz knife walk=%.2f"),Rate*30,Speed);
        Check(Item && Item->IsKnife() && FMath::IsNearlyEqual(Speed,265.,.1),TEXT("knife walk speed"));
    }
    if(Frame==-144) Press(EKeys::S,false);
    Tap(-145,EKeys::LeftMouseButton);
    if(Frame==-138) Check(Item && Item->Swinging() && !Wynd::CountImpacts(Walker),TEXT("out of reach"));
    if(Frame==-130) Press(EKeys::W,true);
    Tap(-120,EKeys::LeftMouseButton);
    if(Frame==-115)
    {
        FVector Point;
        const FVector Eye=Walker->Eyes()->GetComponentLocation();
        const bool Found=Wynd::CanPlaceSlash(Walker,Eye,GetControlRotation().Vector(),&Point);
        const double Distance=Found?FVector::Distance(Eye,Point)/Survey::WorldScale:0.;
        UE_LOG(LogTemp,Display,TEXT("WYND_REACH moving contact check %.2f m"),Distance);
        Check(Distance>1.25 && Wynd::CountImpacts(Walker)==1,TEXT("moving swipe beyond former reach"));
    }
    if(Frame==-106) Press(EKeys::W,false);
    if(Frame==-100) Press(EKeys::LeftMouseButton,true);
    if(Frame==-95) Check(Item && Item->Swinging() && Wynd::CountImpacts(Walker)==2,TEXT("fast swipe"));
    if(Frame==-87) Check(Item && Item->Swinging() && Wynd::CountImpacts(Walker)==3,TEXT("return swipe"));
    if(Frame==-72) Press(EKeys::LeftMouseButton,false);
    if(Frame==-60) Check(Item && Item->Ready() && Wynd::CountImpacts(Walker)==5,TEXT("four linked swipes and settle"));
    if(!Film && Frame<0 && Frame>=-Intro && (!(Frame%3) || (Frame>=-145 && Frame<=-131) || (Frame>=-101 && Frame<=-65)))
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Knife%03d.png"),Frame+Intro),false,false);
    if(Frame==0)
    {
        Check(PickupSlot()==2,TEXT("bracket"));
    }
    Tap(18,EKeys::E);
    if(Frame==41) Check(Item && Item->Owns(Wynd::EItem::Knife) && Item->Selected()==Wynd::EItem::Pistol && Item->Drawn() && PickupSlot()==INDEX_NONE,TEXT("pickup"));
    if(Frame==60) Check(PaceIs(.96f),TEXT("drawn pistol pace"));
    if(Frame==77) Press(EKeys::W,true);
    if(Frame==91) Press(EKeys::W,false);
    for(int When:{61,68,74,87,116,147}) Tap(When,EKeys::LeftMouseButton);
    if(Frame==64) Check(Item && Item->Remaining()==11 && Item->LastError()==0.f,TEXT("centred first"));
    if(Frame==71) Check(Item && Item->Remaining()==10 && Item->LastError()>0.f && Item->Spread()<.0361f,TEXT("burst"));
    // A synthetic input is consumed on the following player tick. Wait for
    // that tick at both capture rates, while W is still held.
    if(Frame==90)
    {
        if(Item) UE_LOG(LogTemp,Display,TEXT("WYND_SCATTER moving speed=%.2f m/s radius=%.4f error=%.4f"),
            Walker->GetVelocity().Size2D()/Survey::WorldScale,Item->Spread(),Item->LastError());
        Check(Item && Item->Remaining()==8 && Item->Spread()>.07f && Item->LastError()>0.f,TEXT("moving"));
        Check(FMath::IsNearlyEqual(Walker->GetVelocity().Size2D(),254.4,.1),TEXT("pistol walk speed"));
    }
    if(Frame==115) Check(Item && Item->Spread()==0.f,TEXT("settled"));
    if(Frame==122) Check(Item && Item->Remaining()==7 && Item->LastError()==0.f && Wynd::CountImpacts(Walker)==10,TEXT("five hits"));
    Tap(125,EKeys::R);
    if(Frame==152) Check(Item && Item->Reloading() && Item->Remaining()==7 && PaceIs(.96f),TEXT("reload blocks click and holds pace"));
    if(Frame==171) Check(Item && Item->Reloading() && Item->Remaining()==7,TEXT("reload active at 1.50s"));
    if(Frame==173) Check(Item && !Item->Reloading() && Item->Remaining()==12,TEXT("manual refill by 1.59s"));
    for(int When:{181,189,195,201,209,220,226,232,240,246,252,258})
        Tap(When,EKeys::LeftMouseButton);
    if(Frame==277) Check(Item && Item->Reloading() && !Item->Remaining(),TEXT("empty"));
    if(Frame==323) Check(Item && !Item->Reloading() && Item->Remaining()==12,TEXT("automatic refill"));
    if(Film && Frame==Length)
        UAudioMixerBlueprintLibrary::StopRecordingOutput(this,EAudioRecordingExportType::WavFile,TEXT("Knight"),TEXT(""));
    if(!Film && (Frame==10 || Frame==41 || Frame==60 || Frame==71 || Frame==88 || Frame==95 || Frame==120 || Frame==323 ||
        (Frame>=20 && Frame<=36 && Frame%4==0) || (Frame>=126 && Frame<=172)))
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Sidearm%03d.png"),Frame),false,false);

    Tap(332,EKeys::Q);
    Tap(344,EKeys::LeftMouseButton);
    if(Frame==349) Check(Item && !Item->Drawn() && Item->Remaining()==12 && PaceIs(1.f),TEXT("stowed pace"));
    Tap(352,EKeys::Q);
    Tap(372,EKeys::M);
    Tap(380,EKeys::LeftMouseButton);
    if(Frame==384) Check(IsMapOpen() && Item && Item->Remaining()==12,TEXT("chart"));
    Tap(389,EKeys::M);
    if(Frame==403) Check(Wynd::CountImpacts(Walker)>0 && Wynd::CountImpacts(Walker)<15,TEXT("decay"));
    Tap(408,EKeys::Three);
    if(Frame==431)
    {
        Check(Item && Item->Ready() && Item->IsKnife() && PaceIs(1.f),TEXT("select knife"));
        SetControlRotation(Door.View(0.,180.));
    }
    if(Frame==435) FScreenshotRequest::RequestScreenshot(TEXT("KnifeDay.png"),false,false);
    Tap(436,EKeys::LeftMouseButton);
    if(Frame==442) Check(PaceIs(1.f),TEXT("full pace after switching to knife"));
    if(Frame==446) Check(Item && Item->Swinging() && Item->Remaining(Wynd::EItem::Pistol)==12 && Wynd::CountImpacts(Walker)==12,
                         TEXT("distant swipe leaves no mark"));
    if(Frame==456) SetLighting(true);
    Tap(457,EKeys::Two);
    if(Frame==483) Check(Item && Item->Ready() && !Item->IsKnife() && PaceIs(.96f),TEXT("select pistol"));
    // Scroll again during each switch and again once the hands have settled.
    for(int When:{485,489,505}) Tap(When,EKeys::MouseScrollDown);
    if(Frame==504 || Frame==508)
        Check(Item && Item->Ready() && Item->IsKnife(),TEXT("wheel stops at knife"));
    if(Frame==508) FScreenshotRequest::RequestScreenshot(TEXT("KnifeNight.png"),false,false);
    for(int When:{510,514,530}) Tap(When,EKeys::MouseScrollUp);
    if(Frame==529 || Frame==534)
        Check(Item && Item->Ready() && !Item->IsKnife(),TEXT("wheel stops at pistol"));
    if(Frame==541)
    {
        Check(Wynd::CountImpacts(Walker)==0,TEXT("expired"));
        Passed &= FinishTravel(Door.Inside(1.33,Door.Jamb(),.935)*Survey::WorldScale,Door.View(-8.,180.));
    }
    Tap(559,EKeys::E);
    if(Frame==618)
    {
        const auto* Move=Walker->GetCharacterMovement();
        UE_LOG(LogTemp,Display,TEXT("WYND_PACE door walk=%.2f base=%.2f scale=%.4f crouch=%.2f"),
            Move->MaxWalkSpeed,Preferences.Pace(false),Item?Item->PaceScale():1.f,Move->MaxWalkSpeedCrouched);
        Check(Item && Room()==EOrraRoom::Outside && PaceIs(.96f),TEXT("return outdoors"));
        SetControlRotation(Door.View(-9.,0.));
    }
    if(Frame==645)
    {
        Check(Item && Item->Ready() && PaceIs(.96f),TEXT("outdoor pistol pace"));
        FScreenshotRequest::RequestScreenshot(TEXT("SidearmNight.png"),false,false);
    }
    if(Frame==647) SetLighting(false);
    if(Frame==650) Press(EKeys::LeftShift,true);
    if(Frame==655)
    {
        Check(FMath::IsNearlyEqual(Walker->GetCharacterMovement()->MaxWalkSpeed,
              Preferences.Pace(true)*.96f,.01f),TEXT("outdoor sprint pace"));
        Press(EKeys::LeftShift,false);
    }
    if(Frame==683) FScreenshotRequest::RequestScreenshot(TEXT("SidearmDay.png"),false,false);
    Tap(684,EKeys::LeftMouseButton);
    if(Frame==684 || Frame==685)
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("PistolFlashDay%d.png"),Frame-684),false,false);
    if(Frame==692) Check(Item && Item->Remaining()==11 && Wynd::CountImpacts(Walker)==1 &&
                         Item->LastShot().Surface==Wynd::EHitSurface::Wood,TEXT("street door wood impact"));
    Tap(696,EKeys::E);
    if(Frame==751)
    {
        int32 Remaining=0,Knives=0;
        if(auto* Leaf=Mode->WyndLeaf())
        {
            TInlineComponentArray<UStaticMeshComponent*> Parts(Leaf->GetOwner());
            for(auto* Part:Parts)
                if(UStaticMesh* Mesh=Part->GetStaticMesh())
                {
                    Remaining+=Mesh->GetFName()==TEXT("ValeSidearm");
                    Knives+=Mesh->GetFName()==TEXT("ValeKnife");
                }
        }
        Check(Remaining==3 && Knives==5 && Item && Item->Owns(Wynd::EItem::Knife) && Item->Remaining()==11 &&
              Wynd::CountImpacts(Walker)==0,TEXT("revisit"));
        Passed &= FinishTravel(Survey::MarketSpawn(),FRotator(-7.,-90.,0.));
    }
    if(Frame==760) { Press(EKeys::W,true); Press(EKeys::LeftShift,true); }
    if(Frame>=776 && Frame<=796 && !(Frame%4))
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("PistolRun%d.png"),Frame),false,false);
    if(Frame==796)
    {
        Check(Item && Item->Ready() && Walker->GetVelocity().Size2D()>800. &&
              FMath::IsNearlyEqual(Item->Spread(),.126f*1.08f,.001f),TEXT("pistol sprint"));
        Press(EKeys::LeftShift,false);
        Press(EKeys::W,false);
    }
    if(Frame>=812)
    {
        Check(Item && Item->Spread()==0.f,TEXT("pistol stop"));
        UE_LOG(LogTemp,Display,TEXT("WYND_SIDEARM %s"),Passed?TEXT("PASS"):TEXT("FAIL"));
        FPlatformMisc::RequestExit(false);
    }
}

// Exercise E in both directions, the hinge motion, a short walk and the
// two ends of every stair in driving rain.
void ARoamController::InspectWynd()
{
    const auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
    const auto& Row=Mode->WyndHomes();
    constexpr int Duration=435,Stairs=378;
    // Time a continuous turn in the first room after the camera has settled.
    // Keep screenshots and shader warm-up out of the sampled intervals.
    constexpr int PanStart=227,PanEnd=PanStart+401;
    const int Tick=InspectionFrame++;
    static const bool Film=FParse::Param(FCommandLine::Get(),TEXT("ValeThreshold"));
    static const bool Armory=FParse::Param(FCommandLine::Get(),TEXT("ValeArmory"));
    if(Film && !Row.IsEmpty()) { FilmWynd(Row[0],Tick); return; }
    static const bool Sidearm=FParse::Param(FCommandLine::Get(),TEXT("ValeSidearm"));
    static const bool Primary=FParse::Param(FCommandLine::Get(),TEXT("ValePrimary"));
    const int First=Armory || Sidearm || Primary?Row.IndexOfByPredicate([](const FWyndDoor& D)
        {return D.Home==EWyndHome::Armory;}):0;
    if(First==INDEX_NONE) { FPlatformMisc::RequestExit(false); return; }
    if(Sidearm) { InspectSidearm(Row[First],Tick); return; }
    if(Primary) { InspectPrimary(Row[First],Tick); return; }
    if(Tick>=PanStart && Tick<PanEnd && !Row.IsEmpty())
    {
        static TArray<double> Times;
        static double Previous;
        const int Angle=Tick-PanStart-40;
        const double Now=FPlatformTime::Seconds();
        if(!Angle) Times.Reset();
        if(Angle>0) Times.Add((Now-Previous)*1000.);
        Previous=Now;
        SetControlRotation(Row[First].View(-12.,Angle));
        if(Angle==360)
        {
            Times.Sort();
            double Mean=0.;
            for(double Time:Times) Mean+=Time/Times.Num();
            UE_LOG(LogTemp,Display,TEXT("WYND_PAN mean=%.2fms p95=%.2fms"),Mean,Times[341]);
        }
        return;
    }
    int Frame=Tick>=PanEnd?Tick-(PanEnd-PanStart):Tick;
    int Index=First;
    static bool Passed;
    if(Armory && Frame>=Duration)
    {
        const auto& D=Row[First];
        const int Step=Frame-Duration;
        if(!Step)
        {
            SetControlRotation(D.View(0.,0.));
            Passed &= TakeDoor();
            SetLighting(false);
        }
        struct FShot {double X,Y,Pitch,Yaw; const TCHAR* Name;};
        constexpr FShot Views[]={
            {1.13,-.03,-3.,0.,TEXT("Bays")},
            {3.79,-1.25,-5.,-14.,TEXT("LongCase")},
            {3.90,-.18,-6.,14.,TEXT("Compact")},
            {3.92,1.28,23.,15.,TEXT("Knives")},
            {3.91,1.01,-16.,16.,TEXT("Sidearm")},
            {1.64,.02,-13.,58.,TEXT("Console")},
            {2.17,.86,-10.,-77.,TEXT("Lockers")},
            {3.88,.07,-8.,180.,TEXT("Return")}
        };
        const int Pose=Step/48;
        if(Pose<UE_ARRAY_COUNT(Views))
        {
            const auto& View=Views[Pose];
            if(Step%48==3) Passed &= FinishTravel(D.Inside(View.X,View.Y,.935)*Survey::WorldScale,
                                                  D.View(View.Pitch,View.Yaw));
            if(Step%48==43) FScreenshotRequest::RequestScreenshot(
                FString::Printf(TEXT("Armory%s"),View.Name),false,false);
        }
        else
        {
            Passed &= Mode->OccupiedHome()==&D && CrossThreshold(D) && !Mode->OccupiedHome();
            UE_LOG(LogTemp,Display,TEXT("WYND_ARMORY %s"),Passed?TEXT("PASS"):TEXT("FAIL"));
            FPlatformMisc::RequestExit(false);
        }
        return;
    }
    while(Index<Row.Num())
    {
        const int Visit=Duration+(Row[Index].HasGarret()?Stairs:0);
        if(Frame<Visit) break;
        Frame-=Visit;
        ++Index;
    }
    int T=Frame;
    static FVector From;
    if(!Tick)
    {
        Passed=Row.Num()==10;
        bMinimap=false;
        Preferences.Rain=2;
    }
    if(Index>=Row.Num())
    {
        if(T==0 && Passed)
        {
            SetControlRotation(Row.Last().View(0.,0.));
            Passed=TakeDoor();
        }
        // Click the keep's roof, then the High Wynd label. Only the second
        // click may close the chart and release the occupied room.
        if(T==8) Press(EKeys::M,true);
        if(T==10) Press(EKeys::M,false);
        if(T==16) FScreenshotRequest::RequestScreenshot(TEXT("HomeChart.png"),false,false);
        if(T==20 || T==28)
        {
            const auto* Map=Cast<ASurveyHUD>(GetHUD());
            Passed &= IsMapOpen() && Map && Map->ChartSize>1 && Mode->OccupiedHome();
            if(Passed)
            {
                InspectionPointer=T==20 ? Map->ChartOrigin+Survey::ToUV(245.,-167.)*Map->ChartSize
                                         : Map->WyndLabel.GetCenter();
                Press(EKeys::LeftMouseButton,true);
            }
        }
        if(T==22 || T==30)
        {
            Press(EKeys::LeftMouseButton,false);
            InspectionPointer.Reset();
        }
        if(T==35)
        {
            Passed &= !IsMapOpen() && !Mode->OccupiedHome() && Room()==EOrraRoom::Outside &&
                      FVector::Dist2D(GetPawn()->GetActorLocation(),Survey::WyndSpawn())<15.;
            UE_LOG(LogTemp,Display,TEXT("WYND_CHART %s"),Passed?TEXT("PASS"):TEXT("FAIL"));
            UE_LOG(LogTemp,Display,TEXT("WYND_HOMES %s %d doors"),Passed?TEXT("PASS"):TEXT("FAIL"),Row.Num());
            FPlatformMisc::RequestExit(false);
        }
        return;
    }
    const auto& Door=Row[Index];
    auto Point=[this](){return GetPawn()->GetActorLocation()/Survey::WorldScale;};
    auto Check=[&](bool OK,const TCHAR* Name)
    {
        UE_LOG(LogTemp,Display,TEXT("WYND_CHECK %s %s %d %s"),OK?TEXT("PASS"):TEXT("FAIL"),Name,
               int(Door.Home),*Point().ToString());
        Passed&=OK;
    };
    auto Shot=[&](const TCHAR* Name)
    {
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Home%02d%s"),int(Door.Home),Name),false,false);
    };
    if(Door.HasGarret() && T>=Duration)
    {
        // Re-enter, stand at the first tread, and use walking input for the
        // complete climb and descent, including both changes of grade.
        const int Step=T-Duration;
        if(!Step)
        {
            SetControlRotation(Door.View(0.,0.));
            Check(TakeDoor() && FinishTravel(Door.Inside(.66,2.475,.935)*Survey::WorldScale,
                  Door.View(22.,0.)),TEXT("foot"));
            SetLighting(false);
        }
        if(Step==12) { Shot(TEXT("Stair")); Press(EKeys::W,true); }
        if(Step==132 || Step==340) Press(EKeys::W,false);
        if(Step==144)
        {
            Check(GetCharacter()->GetCharacterMovement()->IsMovingOnGround() &&
                  Point().Z>733.99 && Point().Z<734.16 &&
                  FVector::Dist2D(Point(),Door.Inside(5.92,2.475,0.))<.57,TEXT("up"));
            SetControlRotation(Door.View(-15.,-125.));
        }
        if(Step==173) { Shot(TEXT("Garret")); SetLighting(true); }
        if(Step==203) Shot(TEXT("GarretNight"));
        if(Step==205) SetControlRotation(Door.View(-32.,180.));
        if(Step==219) { Shot(TEXT("Landing")); Press(EKeys::W,true); }
        if(Step==358)
        {
            Check(GetCharacter()->GetCharacterMovement()->IsMovingOnGround() &&
                  Point().Z<731. && FVector::Dist2D(Point(),Door.Inside(.69,2.475,0.))<.5,TEXT("down"));
            Check(CrossThreshold(Door) && !Mode->OccupiedHome(),TEXT("stair return"));
        }
        return;
    }
    if(T>=320 && T<384)
    {
        if(!Index && T==359) Shot(TEXT("Depart"));
        return;
    }
    if(T>=384) T-=64;
    if(T>=33 && T<97)
    {
        if(T==81)
            Check(HouseStep && Mode->WyndLeaf() && Mode->WyndLeaf()->GetRelativeRotation().Yaw< -32.,
                  TEXT("swing"));
        if(Index==First && (T==52 || T==60 || T==71 || T==78 || T==85 || T==96))
            Shot(*FString::Printf(TEXT("Open%d"),T));
        return;
    }
    if(T>=97) T-=64;
    if(T==0)
    {
        const FVector Front=Door.Sill+Door.Out*1.76;
        FHitResult Floor;
        const bool Hit=GetWorld()->LineTraceSingleByChannel(Floor,(Front+FVector::UpVector*1.41)*Survey::WorldScale,
            (Front-FVector::UpVector*2.2)*Survey::WorldScale,ECC_Visibility,
            FCollisionQueryParams(SCENE_QUERY_STAT(WyndApproach),false,GetPawn()));
        Check(Hit && FinishTravel(Floor.ImpactPoint+FVector(0,0,95),Door.View(-6.,0.)),TEXT("porch"));
        SetLighting(false);
    }
    if(T==7)
    {
        SetControlRotation(Door.View(0.,90.));
        Check(!DoorPrompt(),TEXT("sideways"));
        SetControlRotation(Door.View(-6.,0.));
    }
    if(T==25) Shot(TEXT("Door"));
    if(T==29)
    {
        From=Point();
        Check(FacingHome()==&Door,TEXT("prompt"));
        Press(EKeys::E,true);
    }
    if(T==31 || T==255) Press(EKeys::E,false);
    if(T==86)
    {
        Check(Mode->OccupiedHome()==&Door && GetCharacter()->GetCharacterMovement()->IsMovingOnGround()
              && !DoorPrompt(),TEXT("inside"));
        Shot(TEXT("Day"));
    }
    if(T==89) SetLighting(true);
    if(T==122) Shot(TEXT("Night"));
    if(T==123)
    {
        SetLighting(Roam::ESky::Overcast);
        SetControlRotation(Door.View(-21.,Door.Jamb()<0.?79.:-79.));
    }
    if(T==160) Shot(TEXT("Window"));
    if(T==163)
    {
        SetControlRotation(Door.View(-9.,-Door.Jamb()*11.));
        SetLighting(true);
    }
    if(T==165) Press(EKeys::W,true);
    if(T==190) Press(EKeys::W,false);
    if(T==197)
    {
        Check(FVector::Dist2D(Point(),Door.Inside(.83,Door.Jamb(),0.))>.55,TEXT("walk"));
        Shot(TEXT("Walk"));
        Press(EKeys::S,true);
    }
    if(T==207) Press(EKeys::S,false);
    if(T==220) SetControlRotation(Door.View(-19.,180.));
    if(T==250) Shot(TEXT("Latch"));
    if(T==253)
    {
        Check(FacingHome()==&Door,TEXT("exit"));
        Press(EKeys::E,true);
    }
    if(T==304)
    {
        Check(Room()==EOrraRoom::Outside && FVector::Dist(From,Point())<.15 &&
              GetCharacter()->GetCharacterMovement()->IsMovingOnGround() && !DoorPrompt(),TEXT("street"));
        if(Index==0) Shot(TEXT("Street"));
    }
}
