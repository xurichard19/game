#include "Explorer.h"
#include "GroundsMode.h"
#include "Components/StaticMeshComponent.h"
#include "AudioMixerBlueprintLibrary.h"
#include "Components/AudioComponent.h"
#include "Misc/CommandLine.h"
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
    const int First=Armory?Row.IndexOfByPredicate([](const FWyndDoor& D)
        {return D.Home==EWyndHome::Armory;}):0;
    if(First==INDEX_NONE) { FPlatformMisc::RequestExit(false); return; }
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
