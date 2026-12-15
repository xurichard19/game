#include "Explorer.h"
#include "GroundsMode.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "UnrealClient.h"

// Exercise the player's actual key path, including the black frame, both
// landings, a short walk and the return trip in driving rain.
void ARoamController::InspectWynd()
{
    const auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
    const auto& Row=Mode->WyndHomes();
    constexpr int Duration=307;
    // Time a continuous turn in the inn after the first camera has settled.
    // Keep screenshots and shader warm-up out of the sampled intervals.
    constexpr int PanStart=163,PanEnd=PanStart+401;
    const int Tick=InspectionFrame++;
    if(Tick>=PanStart && Tick<PanEnd && !Row.IsEmpty())
    {
        static TArray<double> Times;
        static double Previous;
        const int Angle=Tick-PanStart-40;
        const double Now=FPlatformTime::Seconds();
        if(!Angle) Times.Reset();
        if(Angle>0) Times.Add((Now-Previous)*1000.);
        Previous=Now;
        SetControlRotation(Row[0].View(-12.,Angle));
        if(Angle==360)
        {
            Times.Sort();
            double Mean=0.;
            for(double Time:Times) Mean+=Time/Times.Num();
            UE_LOG(LogTemp,Display,TEXT("WYND_PAN mean=%.2fms p95=%.2fms"),Mean,Times[341]);
        }
        return;
    }
    const int Frame=Tick>=PanEnd?Tick-(PanEnd-PanStart):Tick;
    const int Index=Frame/Duration,T=Frame%Duration;
    static bool Passed;
    static FVector From;
    if(!Frame)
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
