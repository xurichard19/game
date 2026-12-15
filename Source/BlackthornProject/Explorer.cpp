#include "Explorer.h"
#include "GroundsMode.h"
#include "Survey.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/AudioComponent.h"
#include "Engine/World.h"
#include "Engine/Engine.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerInput.h"
#include "HAL/FileManager.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/Paths.h"
#include "Sound/SoundWaveProcedural.h"
#include "UnrealClient.h"
#include "InputKeyEventArgs.h"

namespace
{
    constexpr const TCHAR* ControlSection = TEXT("CastleGrounds.Controls");
}

AWalker::AWalker()
{
    PrimaryActorTick.bCanEverTick = true;
    GetCapsuleComponent()->InitCapsuleSize(35,88);
    bUseControllerRotationYaw = true;
    View = CreateDefaultSubobject<UCameraComponent>(TEXT("Eyes"));
    View->SetupAttachment(GetCapsuleComponent());
    View->SetRelativeLocation(FVector(0,0,77));
    View->bUsePawnControlRotation = true;
    View->FieldOfView = 70;
    // Hold focus on the approaching steps, letting distant lanterns bloom softly.
    auto& Lens=View->PostProcessSettings;
    Lens.bOverride_DepthOfFieldFocalDistance=true;
    Lens.DepthOfFieldFocalDistance=620.f;
    Lens.bOverride_DepthOfFieldFstop=true;
    Lens.DepthOfFieldFstop=1.72f;
    Lens.bOverride_DepthOfFieldSensorWidth=true;
    Lens.DepthOfFieldSensorWidth=36.f;
    GetCharacterMovement()->MaxWalkSpeed = Roam::FControls{}.Pace(false);
    GetCharacterMovement()->MaxAcceleration = 3200;
    GetCharacterMovement()->BrakingDecelerationWalking = 3400;
    // One press launches the character about 57 cm under normal gravity.
    JumpMaxCount = 1;
    JumpMaxHoldTime = 0.f;
    GetCharacterMovement()->JumpZVelocity = 335.f;
    GetCharacterMovement()->AirControl = .23f;
}

void AWalker::BeginPlay()
{
    Super::BeginPlay();
    if (FParse::Param(FCommandLine::Get(),TEXT("BlackthornPortrait")))
    {
        View->bOverrideAspectRatioAxisConstraint=true;
        View->AspectRatioAxisConstraint=EAspectRatioAxisConstraint::AspectRatio_MaintainXFOV;
        View->FieldOfView=41.f;
        View->PostProcessSettings.DepthOfFieldSensorWidth=19.f;
    }
    if (!GetWorld()->AllowAudioPlayback()) return;
    Wind = NewObject<USoundWaveProcedural>(this);
    Wind->SetSampleRate(24000);
    Wind->NumChannels = 1;
    Wind->Duration = INDEFINITELY_LOOPING_DURATION;
    Wind->bLooping = false;
    UGameplayStatics::SpawnSound2D(this,Wind);
}

void AWalker::Tick(float Dt)
{
    Super::Tick(Dt);
    const double Altitude=GetActorLocation().Z*.01;
    View->PostProcessBlendWeight=Survey::Fade(72.,121.,Altitude);
    // Focus on nearby stonework on the stair, then open the view across
    // the roofs when the player is high on the Crown.
    const float Vista=static_cast<float>(Survey::Fade(Survey::StairHeight+5.,Survey::CrownHeight-2.,Altitude));
    View->PostProcessSettings.DepthOfFieldFocalDistance=FMath::Lerp(620.f,5500.f,Vista);
    View->PostProcessSettings.DepthOfFieldFstop=FMath::Lerp(1.72f,4.f,Vista);
    const auto* PC=Cast<ARoamController>(GetController());
    const int32 Rain=PC ? PC->Controls().Rain : 0;
    if (Rain || RainMesh) UpdateRain(Rain);
    const float RainNoise=(Rain==2?.092f:Rain?.038f:0.f)*(1.f-.68f*Shelter);
    RainVolume=FMath::FInterpTo(RainVolume,RainNoise,Dt,4.f);
    if (!Wind) return;
    // Filtered wind and short gravel/stone transients. No music or external sound packs.
    const auto P = GetActorLocation()*.01;
    const bool bStone = Survey::Court(P.X,P.Y) || Survey::InCitadel(P.X,P.Y) || Survey::InWynd(P);
    // Lengthen the stride with pace, so faster movement doesn't sound like a flurry of taps.
    if (GetCharacterMovement()->IsMovingOnGround())
    {
        const double Speed = GetVelocity().Size2D();
        StepFraction += Speed * Dt / (76. + .218 * Speed);
        if (StepFraction >= 1.) { StepFraction = FMath::Frac(StepFraction); Impact = 1; }
    }
    if (Wind->GetAvailableAudioByteCount()>4800) return;
    int16 Samples[2400];
    for (int16& Sample : Samples)
    {
        const float Noise=Breeze.FRandRange(-1.f,1.f);
        High+=.26f*(Noise-High);
        Low+=.023f*(High-Low);
        float Gust = .68f+.16f*FMath::Sin(AudioTime*.86)+.13f*FMath::Sin(AudioTime*1.59);
        float Air = (Low*.68f+High*.031f)*Gust;
        Air+=RainVolume*(High-Low+.18f*Noise)*(.88f+.12f*Gust);
        float Foot = Impact*((bStone?.11f:.22f)*High+.14f*FMath::Sin(AudioTime*(bStone?679.:420.))*Impact);
        Sample = (int16)FMath::Clamp(25000.f*(Air+Foot),-32000.f,32000.f);
        Impact*=bStone?.99892f:.99927f;
        AudioTime+=1./24000.;
    }
    Wind->QueueAudio(reinterpret_cast<const uint8*>(Samples),sizeof(Samples));
}

void ARoamController::BeginPlay()
{
    Super::BeginPlay();
    bInspect = FParse::Param(FCommandLine::Get(),TEXT("DunInspect"));
    bSmoke = FParse::Param(FCommandLine::Get(),TEXT("DunSmoke"));
    if (bInspect && !bSmoke && GConfig)
    {
        // Inspect uses a disposable file for both reads and writes. Smoke stays in memory.
        ControlsIni = FConfigCacheIni::NormalizeConfigIniPath(
            FPaths::CreateTempFilename(*FPaths::ProjectSavedDir(), TEXT("InspectControls-"), TEXT(".ini")));
        GConfig->AddNewBranch(ControlsIni);
    }
    else if (!bInspect && !bSmoke) ControlsIni = GGameUserSettingsIni;
    LoadControls();
    SetOverlay(Roam::EOverlay::None);
}

void ARoamController::LoadControls()
{
    Preferences = Roam::FControls{};
    if (GConfig && !ControlsIni.IsEmpty())
    {
        int32 Value;
        if (GConfig->GetInt(ControlSection, TEXT("SensitivityPercent"), Value, ControlsIni))
            Preferences.Sensitivity.Set(Value);
        if (GConfig->GetInt(ControlSection, TEXT("WalkSpeedCm"), Value, ControlsIni))
            Preferences.Speed.Set(Value);
        GConfig->GetBool(ControlSection, TEXT("Night"), Preferences.bNight, ControlsIni);
        if (GConfig->GetInt(ControlSection, TEXT("Rain"), Value, ControlsIni))
            Preferences.Rain=FMath::Clamp(Value,0,2);
    }
    SetLighting(Preferences.bNight);
}

void ARoamController::SetLighting(bool bNight)
{
    Preferences.bNight = bNight;
    if (auto* Mode = GetWorld()->GetAuthGameMode<AGroundsMode>()) Mode->SetNight(bNight);
}

void ARoamController::SaveControls() const
{
    if (!GConfig || ControlsIni.IsEmpty()) return;
    GConfig->SetInt(ControlSection, TEXT("SensitivityPercent"), Preferences.Sensitivity.Value, ControlsIni);
    GConfig->SetInt(ControlSection, TEXT("WalkSpeedCm"), Preferences.Speed.Value, ControlsIni);
    GConfig->SetBool(ControlSection, TEXT("Night"), Preferences.bNight, ControlsIni);
    GConfig->SetInt(ControlSection, TEXT("Rain"), Preferences.Rain, ControlsIni);
    GConfig->Flush(false, ControlsIni);
}

void ARoamController::SetOverlay(Roam::EOverlay Next)
{
    if (IsSettingsOpen()) SaveControls();
    Overlay = Next;
    bDragging = false;
    SetShowMouseCursor(Overlay != Roam::EOverlay::None);
    if (Overlay != Roam::EOverlay::None)
    {
        Focused = Roam::EItem::Sensitivity;
        FInputModeGameAndUI Mode;
        Mode.SetHideCursorDuringCapture(false);
        Mode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
        SetInputMode(Mode);
        GetMousePosition(LastPointer.X, LastPointer.Y);
        if (auto* Walker = GetCharacter())
        {
            Walker->StopJumping();
            Walker->GetCharacterMovement()->StopMovementImmediately();
        }
    }
    else
    {
        FInputModeGameOnly Mode;
        SetInputMode(Mode.SetConsumeCaptureMouseDown(false));
        bSkipLook = true; // The first delta after recapturing the cursor can be a warp.
    }
}

void ARoamController::TickSettings(float Dt)
{
    using Roam::EItem;
    using Roam::FPanel;
    int32 W, H;
    GetViewportSize(W, H);
    FVector2D Pointer = InspectionPointer.Get(FVector2D::ZeroVector);
    const bool bHasPointer = bInspect || bSmoke ? InspectionPointer.IsSet() : GetMousePosition(Pointer.X, Pointer.Y);
    bool bActivate = WasInputKeyJustPressed(EKeys::Enter) || WasInputKeyJustPressed(EKeys::SpaceBar);
    if (!IsInputKeyDown(EKeys::LeftMouseButton)) bDragging = false;
    if (W > 0 && H > 0 && bHasPointer)
    {
        const FPanel Panel(W, H);
        const float X = (Pointer.X - Panel.Left) / Panel.Scale;
        const float Y = (Pointer.Y - Panel.Top) / Panel.Scale;
        const EItem Hit = Panel.Hit(X, Y);
        const bool bPressed = WasInputKeyJustPressed(EKeys::LeftMouseButton);
        const bool bMoved = !LastPointer.Equals(Pointer, .25);
        LastPointer = Pointer;
        if (!bDragging && Hit != EItem::None && (bMoved || bPressed))
        {
            Focused = Hit;
            if (bPressed)
            {
                if (Focused == EItem::Sensitivity || Focused == EItem::Speed)
                    bDragging = FMath::Abs(Y - Panel.TrackY(Hit)) <= 18.f;
                else if (Focused == EItem::Lighting)
                {
                    SetLighting(X >= Panel.SwitchLeft + Panel.Segment);
                    return;
                }
                else if (Focused == EItem::Weather)
                {
                    Preferences.Rain=FMath::Clamp(int32((X-Panel.WeatherLeft)/Panel.WeatherSegment),0,2);
                    return;
                }
                else
                    bActivate = true;
            }
        }
        if (bDragging)
        {
            auto& Slider = Focused == EItem::Sensitivity ? Preferences.Sensitivity : Preferences.Speed;
            Slider.Drag((X - Panel.Inset) / Panel.Rail);
            return;
        }
    }

    const bool bBack = WasInputKeyJustPressed(EKeys::Up) ||
        (WasInputKeyJustPressed(EKeys::Tab) && (IsInputKeyDown(EKeys::LeftShift) || IsInputKeyDown(EKeys::RightShift)));
    const int32 Direction = bBack ? -1 : ((WasInputKeyJustPressed(EKeys::Down) || WasInputKeyJustPressed(EKeys::Tab)) ? 1 : 0);
    const int32 Count = int32(EItem::Count);
    Focused = EItem((int32(Focused) + Count + Direction) % Count);

    auto Repeated = [this, Dt](const FKey& Key)
    {
        const float T = GetInputKeyTimeDown(Key) - .30f;
        return WasInputKeyJustPressed(Key) || (T >= 0 && FMath::FloorToInt(T * 16) != FMath::FloorToInt((T - Dt) * 16));
    };
    const int32 Delta = int32(Repeated(EKeys::Right) || WasInputKeyJustPressed(EKeys::MouseScrollUp)) -
                        int32(Repeated(EKeys::Left) || WasInputKeyJustPressed(EKeys::MouseScrollDown));
    if (Focused == EItem::Sensitivity || Focused == EItem::Speed)
    {
        auto& Slider = Focused == EItem::Sensitivity ? Preferences.Sensitivity : Preferences.Speed;
        Slider.Set(Slider.Value + Slider.Step * Delta);
    }
    else if (Focused == EItem::Lighting)
    {
        if (bActivate) SetLighting(!Preferences.bNight);
        else if (Delta && Preferences.bNight != (Delta > 0)) SetLighting(Delta > 0);
        return;
    }
    else if (Focused == EItem::Weather)
    {
        Preferences.Rain=bActivate ? (Preferences.Rain+1)%3 : FMath::Clamp(Preferences.Rain+Delta,0,2);
        return;
    }
    else if (Delta)
    {
        const int32 First = int32(EItem::Resume);
        Focused = EItem(First + (int32(Focused) - First + Delta + Count - First) % (Count - First));
    }

    if (!bActivate) return;
    if (Focused == EItem::Reset)
    {
        Preferences = Roam::FControls{};
        SetLighting(Preferences.bNight);
    }
    else if (Focused == EItem::Quit)
    {
        SaveControls();
        UKismetSystemLibrary::QuitGame(this, this, EQuitPreference::Quit, false);
    }
    else SetOverlay(Roam::EOverlay::None);
}

bool ARoamController::Travel(FVector2D UV)
{
    if (!GetPawn() || UV.ContainsNaN() || UV.X<0 || UV.X>1 || UV.Y<0 || UV.Y>1) return false;
    const auto XY = Survey::FromUV(UV);
    if (FMath::Max(FMath::Abs(XY.X),FMath::Abs(XY.Y))>Survey::Edge-2. ||
        Survey::InCastle(XY.X,XY.Y,1.) || Survey::InCitadel(XY.X,XY.Y) || Survey::InCanal(XY.X,XY.Y))
        return false;
    const FVector Column(XY.X*Survey::WorldScale,XY.Y*Survey::WorldScale,0.);
    FHitResult Hit;
    FCollisionQueryParams Query(SCENE_QUERY_STAT(SurveyGround),false,GetPawn());
    // Only the topmost surface is eligible. Never travel through a roof or onto a hedge.
    if (!GetWorld()->LineTraceSingleByChannel(Hit,Column+FVector(0,0,50000),Column-FVector(0,0,12000),ECC_Visibility,Query)
        || Hit.ImpactNormal.Z<.75 || !Hit.GetComponent() || !Hit.GetComponent()->ComponentHasTag(TEXT("OpenGround"))) return false;
    const auto Goal = Hit.ImpactPoint+FVector(0,0,99);
    if (GetWorld()->OverlapBlockingTestByChannel(Goal,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(40,89),Query))
        return false;
    auto Facing = (FVector(5700,0,0)-Goal).Rotation();
    Facing.Pitch = 6.;
    return FinishTravel(Goal,Facing);
}

bool ARoamController::JumpToLandmark(ELandmark Destination)
{
    if (Destination==ELandmark::Overlook) return FinishTravel(Survey::OverlookSpawn(),Survey::OverlookView());
    if (Destination==ELandmark::Wynd) return FinishTravel(Survey::WyndSpawn(),Survey::WyndView());
    if (Destination==ELandmark::Forest || Destination==ELandmark::Town)
    {
        const bool Forest=Destination==ELandmark::Forest;
        const auto P=(Forest ? Survey::ForestPin() : Survey::TownPin())/Survey::WorldScale;
        if (!Travel(Survey::ToUV(P.X,P.Y))) return false;
        SetControlRotation(Forest ? FRotator(6.,-106.,0.) : FRotator(11.,75.,0.));
        return true;
    }
    if (Destination==ELandmark::Crown)
    {
        // The ordinary map trace forbids roofs. Only accept this specific
        // balcony after confirming solid, walkable decking at the surveyed height.
        const FVector Goal=Survey::CrownSpawn();
        FHitResult Floor;
        FCollisionQueryParams Query(SCENE_QUERY_STAT(CrownDeck),false,GetPawn());
        if (!GetWorld()->LineTraceSingleByChannel(Floor,Goal,Goal-FVector(0,0,135),ECC_Visibility,Query)
            || Floor.ImpactNormal.Z<.85 || FMath::Abs(Floor.ImpactPoint.Z-Survey::CrownHeight*Survey::WorldScale)>8.)
            return false;
        return FinishTravel(Goal,Survey::CrownView());
    }
    return FinishTravel(Survey::SpawnAt(Survey::StartNorth,Survey::StartEast),FRotator(7,0,0));
}

bool ARoamController::FinishTravel(const FVector& Goal,const FRotator& Facing)
{
    if (!GetPawn()->TeleportTo(Goal, FRotator(0,Facing.Yaw,0),false,false)) return false;
    if (auto* Walker=GetCharacter()) Walker->StopJumping();
    GetPawn()->GetMovementComponent()->StopMovementImmediately();
    SetControlRotation(Facing);
    RejectedUntil = -1;
    SetOverlay(Roam::EOverlay::None);
    return true;
}

void ARoamController::PlayerTick(float Dt)
{
    Super::PlayerTick(Dt);
    auto* Walker = GetCharacter();
    if(!Walker) return;
    if (bInspect || bSmoke)
    {
        Inspect();
        if (InspectionFrame < (bSmoke?25:125)) return;
    }
    if (WasInputKeyJustPressed(EKeys::Escape))
    {
        SetOverlay(Overlay == Roam::EOverlay::None ? Roam::EOverlay::Settings : Roam::EOverlay::None);
        return;
    }
    if (WasInputKeyJustPressed(EKeys::N))
    {
        SetLighting(!Preferences.bNight);
        if (!IsSettingsOpen()) SaveControls();
    }
    if (IsSettingsOpen())
    {
        TickSettings(Dt);
        return;
    }
    TOptional<ELandmark> Destination;
    if (WasInputKeyJustPressed(EKeys::C)) Destination=ELandmark::Crown;
    else if (WasInputKeyJustPressed(EKeys::V)) Destination=ELandmark::Wynd;
    else if (WasInputKeyJustPressed(EKeys::B)) Destination=ELandmark::Overlook;
    else if (WasInputKeyJustPressed(EKeys::F)) Destination=ELandmark::Forest;
    else if (WasInputKeyJustPressed(EKeys::T)) Destination=ELandmark::Town;
    else if (WasInputKeyJustPressed(EKeys::G)) Destination=ELandmark::Grounds;
    if (Destination.IsSet())
    {
        if (!JumpToLandmark(*Destination)) RejectedUntil=GetWorld()->TimeSeconds+1.65;
        return;
    }
    if (WasInputKeyJustPressed(EKeys::M) || (IsMapOpen() && WasInputKeyJustPressed(EKeys::RightMouseButton)))
    {
        SetOverlay(IsMapOpen() ? Roam::EOverlay::None : Roam::EOverlay::Map);
        return;
    }
    if (IsMapOpen())
    {
        auto* Map=Cast<ASurveyHUD>(GetHUD());
        if (Map && Map->ChartSize>1 && WasInputKeyJustPressed(EKeys::LeftMouseButton))
        {
            FVector2D Click=InspectionPointer.Get(FVector2D::ZeroVector);
            if (!InspectionPointer.IsSet() && !GetMousePosition(Click.X,Click.Y)) return;
            const bool bLanded = Map->OverlookLabel.IsInside(Click) ? JumpToLandmark(ELandmark::Overlook)
                : Map->GroundsLabel.IsInside(Click) ? JumpToLandmark(ELandmark::Grounds)
                : Map->CrownLabel.IsInside(Click) ? JumpToLandmark(ELandmark::Crown)
                : Map->TownLabel.IsInside(Click) ? JumpToLandmark(ELandmark::Town)
                : Map->WyndLabel.IsInside(Click) ? JumpToLandmark(ELandmark::Wynd)
                : Map->ForestLabel.IsInside(Click) ? JumpToLandmark(ELandmark::Forest)
                : Travel((Click-Map->ChartOrigin)/Map->ChartSize);
            if (!bLanded) RejectedUntil=GetWorld()->TimeSeconds+1.65;
        }
        return;
    }
    if (WasInputKeyJustReleased(EKeys::SpaceBar)) Walker->StopJumping();
    if (WasInputKeyJustPressed(EKeys::SpaceBar) && Walker->GetCharacterMovement()->IsMovingOnGround() && Walker->CanJump())
        Walker->Jump();
    if (WasInputKeyJustPressed(EKeys::H)) bMinimap=!bMinimap;
    // GetInputMouseDelta already applies UE's 0.07 axis scale. Read counts instead
    // so sensitivity is applied exactly once, independent of frame duration.
    const float DX = PlayerInput && !bSkipLook ? PlayerInput->GetRawKeyValue(EKeys::MouseX) : 0.f;
    const float DY = PlayerInput && !bSkipLook ? PlayerInput->GetRawKeyValue(EKeys::MouseY) : 0.f;
    bSkipLook = false;
    auto Look=GetControlRotation();
    Look.Yaw += DX * Preferences.DegreesPerCount();
    Look.Pitch = FMath::Clamp(FRotator::NormalizeAxis(Look.Pitch) + DY * Preferences.DegreesPerCount(), -82., 84.);
    SetControlRotation(Look);
    const auto Forward=FRotator(0,Look.Yaw,0).Vector();
    Walker->GetCharacterMovement()->MaxWalkSpeed = Preferences.Pace(IsInputKeyDown(EKeys::LeftShift));
    Walker->AddMovementInput(Forward,int(IsInputKeyDown(EKeys::W))-int(IsInputKeyDown(EKeys::S)));
    Walker->AddMovementInput(FVector(-Forward.Y,Forward.X,0),int(IsInputKeyDown(EKeys::D))-int(IsInputKeyDown(EKeys::A)));
}

void ARoamController::Press(const FKey& Key,bool bDown)
{
    InputKey(FInputKeyEventArgs(nullptr,FInputDeviceId::CreateFromInternalId(0),Key,
        bDown?IE_Pressed:IE_Released,bDown?1.f:0.f,false,FPlatformTime::Cycles64()));
}

void ARoamController::InspectLandmarks(int32 T)
{
    const auto* Move=GetCharacter()->GetCharacterMovement();
    const FVector P=GetPawn()->GetActorLocation();
    auto OnCrown=[&]
    {
        const FVector Feet=P-FVector(0.,0.,GetCharacter()->GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
        return Move->IsMovingOnGround() && !IsMapOpen() &&
            FVector::Dist2D(P,Survey::CrownSpawn())<10. &&
            FMath::Abs(Feet.Z-Survey::CrownHeight*Survey::WorldScale)<10. &&
            GetControlRotation().Equals(Survey::CrownView(),.25);
    };
    if (T==0) Press(EKeys::C,true);
    if (T==3) Press(EKeys::C,false);
    if (T==35)
    {
        bCrownCheck=OnCrown() && !Preferences.bNight && !bMinimap;
        UE_LOG(LogTemp,Display,TEXT("BLACKTHORN_DECK shortcut=%d %s"),int(bCrownCheck),*P.ToString());
        // Sweep the walker's capsule around the entire gallery and sample the
        // floor under it. A reachable landing alone would miss a blocked corner.
        const FVector Centre=FVector(179.,19.,Survey::CrownHeight+.98)*Survey::WorldScale;
        FCollisionQueryParams Query(SCENE_QUERY_STAT(GalleryWalk),false,GetPawn());
        const auto Capsule=FCollisionShape::MakeCapsule(35,88);
        bool bLoop=true;
        for (int I=0; I<4; ++I)
        {
            const FVector Out=FRotator(0.,I*90.,0.).Vector(), Side=FVector::UpVector^Out;
            const FVector A=Centre+Out*1590.-Side*1190., B=A+Side*2380., C=B+(Side-Out)*400.;
            for (int Leg=0; Leg<2; ++Leg)
            {
                const FVector Start=Leg?B:A, End=Leg?C:B;
                bLoop &= !GetWorld()->SweepTestByChannel(Start,End,FQuat::Identity,ECC_Pawn,Capsule,Query);
                for (int J=0; J<32; ++J)
                {
                    const FVector Sample=FMath::Lerp(Start,End,J/32.);
                    FHitResult Hit;
                    bLoop &= GetWorld()->LineTraceSingleByChannel(Hit,Sample,Sample-FVector(0,0,108),ECC_Visibility,Query)
                        && Hit.ImpactNormal.Z>.85 && FMath::Abs(Hit.Distance-98.)<8.;
                }
            }
            bLoop &= GetWorld()->SweepTestByChannel(Centre+Out*1590.+FVector(0,0,57),
                Centre+Out*1850.+FVector(0,0,57),FQuat::Identity,ECC_Pawn,Capsule,Query);
        }
        bCrownCheck &= bLoop;
        UE_LOG(LogTemp,Display,TEXT("BLACKTHORN_GALLERY %s"),bLoop?TEXT("PASS"):TEXT("FAIL"));
        if (!bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("Crown.png"),false,false);
    }

    // A second press on the way up must not extend the arc. Check the
    // measured peak, descent and final position after gravity settles.
    if (T==39)
    {
        JumpOriginZ=P.Z;
        JumpApex=0.;
        bJumpCheck=Move->IsMovingOnGround();
        Press(EKeys::SpaceBar,true);
    }
    if (T==43) Press(EKeys::SpaceBar,false);
    if (T>=40 && T<=92) JumpApex=FMath::Max(JumpApex,P.Z-JumpOriginZ);
    if (T==51)
    {
        bJumpCheck &= Move->IsFalling() && Move->Velocity.Z>0.;
        Press(EKeys::SpaceBar,true);
    }
    if (T==54) Press(EKeys::SpaceBar,false);
    if (T==69) bJumpCheck &= Move->IsFalling() && Move->Velocity.Z<0.;
    if (T==92)
    {
        bJumpCheck &= JumpApex>48. && JumpApex<65. && Move->IsMovingOnGround() && FMath::Abs(P.Z-JumpOriginZ)<5.;
        bCrownCheck &= OnCrown();
        UE_LOG(LogTemp,Display,TEXT("BLACKTHORN_JUMP %s apex=%.1f cm landed=%d"),
            bJumpCheck?TEXT("PASS"):TEXT("FAIL"),JumpApex,int(Move->IsMovingOnGround()));
    }

    // Return to the stairs, open the map and verify Space is ignored there.
    // Exercise the real Crown button bounds when a HUD is rendered.
    if (T==95) Press(EKeys::B,true);
    if (T==98) Press(EKeys::B,false);
    if (T==115)
    {
        bCrownCheck &= P.Equals(InspectionStart,18.) && GetControlRotation().Equals(Survey::OverlookView(),.2);
        Press(EKeys::M,true);
    }
    if (T==118) { Press(EKeys::M,false); Press(EKeys::SpaceBar,true); }
    if (T==120) Press(EKeys::SpaceBar,false);
    if (T==124)
    {
        bCrownCheck &= IsMapOpen() && Move->IsMovingOnGround();
        if (bSmoke) Press(EKeys::C,true);
        else if (const auto* Map=Cast<ASurveyHUD>(GetHUD()))
        {
            InspectionPointer=Map->CrownLabel.GetCenter();
            Press(EKeys::LeftMouseButton,true);
        }
    }
    if (T==127)
    {
        Press(bSmoke?EKeys::C:EKeys::LeftMouseButton,false);
        InspectionPointer.Reset();
    }
    if (T==143) Press(EKeys::N,true);
    if (T==146) Press(EKeys::N,false);
    if (T==185)
    {
        bCrownCheck &= OnCrown() && Preferences.bNight;
        UE_LOG(LogTemp,Display,TEXT("BLACKTHORN_CROWN %s %s"),bCrownCheck?TEXT("PASS"):TEXT("FAIL"),*P.ToString());
        if (!bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("CrownNight.png"),false,false);
    }
    if (T==188) Press(EKeys::T,true);
    if (T==191) Press(EKeys::T,false);
    if (T==226)
    {
        bVisitsCheck = Move->IsMovingOnGround() && Preferences.bNight && FVector::Dist2D(P,Survey::TownPin())<10.;
        UE_LOG(LogTemp,Display,TEXT("BLACKTHORN_TOWN landed=%d"),int(bVisitsCheck));
        if (!bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("OldTown.png"),false,false);
    }
    if (T==229) Press(EKeys::N,true);
    if (T==232)
    {
        Press(EKeys::N,false);
        Press(EKeys::F,true);
    }
    if (T==235) Press(EKeys::F,false);
    if (T==277)
    {
        const bool bForest=Move->IsMovingOnGround() && !Preferences.bNight && FVector::Dist2D(P,Survey::ForestPin())<10.;
        bVisitsCheck &= bForest;
        UE_LOG(LogTemp,Display,TEXT("BLACKTHORN_FOREST landed=%d"),int(bForest));
        UE_LOG(LogTemp,Display,TEXT("BLACKTHORN_VISITS %s"),bVisitsCheck?TEXT("PASS"):TEXT("FAIL"));
        if (!bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("Forest.png"),false,false);
    }
    if (T==281) Press(EKeys::N,true);
    if (T==285) Press(EKeys::N,false);
    if (T==319 && !bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("ForestNight.png"),false,false);
    if (T==322) Press(EKeys::N,true);
    if (T==326)
    {
        Press(EKeys::N,false);
        if (!bSmoke)
        {
            bool AtGate=Travel(Survey::ToUV(25.,0.));
            UE_LOG(LogTemp,Display,TEXT("BLACKTHORN_GATE landed=%d"),int(AtGate));
            SetControlRotation(FRotator(14.,0.,0.));
        }
    }
    if (T==364 && !bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("Portal.png"),false,false);
    if (T==367) Press(EKeys::C,true);
    if (T==370)
    {
        Press(EKeys::C,false);
        SetControlRotation(FRotator(-6.,78.,0.));
    }
    if (T==410 && !bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("Gallery.png"),false,false);
    if (T==413) Press(EKeys::T,true);
    if (T==416) Press(EKeys::T,false);
    if (T==451 && !bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("Vesper.png"),false,false);
    if (T==454)
    {
        SetControlRotation(FRotator(5.,Survey::Uphill.Rotation().Yaw,0.));
        Press(EKeys::LeftShift,true);
        Press(EKeys::W,true);
    }
    if (T==686)
    {
        Press(EKeys::W,false);
        Press(EKeys::LeftShift,false);
        SetControlRotation(FRotator(24.,81.,0.));
    }
    if (T==710)
    {
        const double D=(P/Survey::WorldScale-Survey::CloseOrigin)|Survey::Uphill;
        const bool Crossed=Move->IsMovingOnGround() && D>27. && D<37.;
        UE_LOG(LogTemp,Display,TEXT("BLACKTHORN_PASSAGE %s %.1f m"),Crossed?TEXT("PASS"):TEXT("FAIL"),D);
        if(!bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("ChapterHouse.png"),false,false);
    }
    if (T==714) Press(EKeys::V,true);
    if (T==717) Press(EKeys::V,false);
    if (T==772 && !bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("HighWynd.png"),false,false);
    if (T==775) Press(EKeys::N,true);
    if (T==778) Press(EKeys::N,false);
    if (T==827 && !bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("HighWyndNight.png"),false,false);
    if (T==830) SetControlRotation(FRotator(-3.,Survey::WyndYaw-27.,0.));
    if (T==856 && !bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("MoonInn.png"),false,false);
    if (T==860)
    {
        SetControlRotation(FRotator(1.,Survey::WyndYaw-5.,0.));
        Press(EKeys::N,true);
        Press(EKeys::LeftShift,true);
        Press(EKeys::W,true);
    }
    if (T==863) Press(EKeys::N,false);
    if (T==1012)
    {
        Press(EKeys::W,false);
        Press(EKeys::LeftShift,false);
    }
    if (T==1030)
    {
        const double D=(P/Survey::WorldScale-Survey::WyndBase)|Survey::WyndForward;
        const bool Passed=D>22. && D<30. && Move->IsMovingOnGround();
        UE_LOG(LogTemp,Display,TEXT("BLACKTHORN_WYND %s %.1f m"),Passed?TEXT("PASS"):TEXT("FAIL"),D);
        if (!bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("BeyondArch.png"),false,false);
    }
    if (T==1032) Press(EKeys::M,true);
    if (T==1034) Press(EKeys::M,false);
    if (T==1042)
    {
        if (bSmoke) Press(EKeys::V,true);
        else if (const auto* Map=Cast<ASurveyHUD>(GetHUD()))
        {
            InspectionPointer=Map->WyndLabel.GetCenter();
            Press(EKeys::LeftMouseButton,true);
        }
    }
    if (T==1045)
    {
        Press(bSmoke?EKeys::V:EKeys::LeftMouseButton,false);
        InspectionPointer.Reset();
    }
    if (T==1070)
    {
        bStairsCheck &= !IsMapOpen() && P.Equals(Survey::WyndSpawn(),34.) &&
            GetControlRotation().Equals(Survey::WyndView(),.2);
    }
    // Preview both rainfall settings at the same location and restore dry skies.
    if (T==1085) Press(EKeys::Escape,true);
    if (T==1087) Press(EKeys::Escape,false);
    if (T==1088 || T==1092 || T==1096) Press(EKeys::Down,true);
    if (T==1090 || T==1094 || T==1098) Press(EKeys::Down,false);
    if (T==1100) Press(EKeys::Right,true);
    if (T==1102)
    {
        Press(EKeys::Right,false);
        bWeatherCheck=IsSettingsOpen() && Focused==Roam::EItem::Weather && Preferences.Rain==1;
        Press(EKeys::Escape,true);
    }
    if (T==1104) Press(EKeys::Escape,false);
    if (T==1132 && !bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("Drizzle.png"),false,false);
    if (T==1135) Preferences.Rain=2;
    if (T==1176 && !bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("Rain.png"),false,false);
    if (T==1179) Preferences.Rain=0;

    // Walk from the base of the return stair to the middle of the arch.
    if (T==1182)
    {
        const FVector Start=Survey::WyndSpawn()+Survey::WorldScale*(Survey::WyndForward*35.41+Survey::WyndRight*2.47);
        FinishTravel(Start,FRotator(4.,Survey::WyndYaw+180.,0.));
    }
    if (T==1196) Press(EKeys::W,true);
    if (T==1375) SetControlRotation(FRotator(0.,Survey::WyndYaw-90.,0.));
    if (T==1428) Press(EKeys::W,false);
    if (T==1444)
    {
        const FVector Offset=P/Survey::WorldScale-Survey::WyndBase;
        const double Along=Offset|Survey::WyndForward, Across=Offset|Survey::WyndRight;
        const bool Passed=FMath::Abs(Along-21.)<1. && Across<-.4 && Offset.Z>5.3 && Move->IsMovingOnGround();
        UE_LOG(LogTemp,Display,TEXT("BLACKTHORN_BRIDGE %s %.2f %.2f %.2f"),Passed?TEXT("PASS"):TEXT("FAIL"),Along,Across,Offset.Z);
        SetControlRotation(FRotator(3.,Survey::WyndYaw+24.,0.));
    }
    if (T==1465 && !bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("Bridge.png"),false,false);
}

void ARoamController::Inspect()
{
    const int32 Frame=++InspectionFrame;
    // Measure wall time rather than the inspection's simulation clock.
    static const bool TownBench=FParse::Param(FCommandLine::Get(),TEXT("TownBench"));
    static const bool WyndBench=FParse::Param(FCommandLine::Get(),TEXT("WyndBench"));
    static const bool Study=FParse::Param(FCommandLine::Get(),TEXT("WyndStudy"));
    static const bool Supper=FParse::Param(FCommandLine::Get(),TEXT("SupperStudy"));
    static const bool SupperBench=FParse::Param(FCommandLine::Get(),TEXT("SupperBench"));
    static const bool InnStudy=FParse::Param(FCommandLine::Get(),TEXT("InnStudy"));
    static const bool InnBench=FParse::Param(FCommandLine::Get(),TEXT("InnBench"));
    if (InnStudy || InnBench)
    {
        // Measurements along the lane, across to the terrace and above the
        // walking surface. The first view doubles as the benchmark starting point.
        struct FView { const TCHAR* File; double Along,Across,Pitch,Yaw,Field,Height; };
        static constexpr FView Shots[]={
            {TEXT("InnFront"),4.72,1.74,5.,-72.,85.,77.},
            {TEXT("InnDoor"),3.48,-.65,-7.,-76.,65.,77.},
            {TEXT("InnKnocker"),4.16,-1.72,-20.,-97.,47.,77.},
            {TEXT("InnWood"),1.75,-.471,-28.5,-72.,63.,77.},
            {TEXT("InnWindow"),7.35,-.72,-7.,-62.,70.,77.},
            {TEXT("InnStores"),10.21,-.765,-29.,-79.,67.,77.},
            {TEXT("InnReturn"),12.5,.26,3.5,-153.,69.,77.},
            {TEXT("InnBench"),6.49,-1.24,-31.,-90.,69.,77.},
            {TEXT("InnBay"),7.92,1.57,41.,-102.,86.,77.},
            {TEXT("InnRoof"),8.42,6.,28.,-99.,81.,673.},
            {TEXT("InnEntrance"),1.85,1.63,4.,-61.,82.,77.},
            {TEXT("InnSteps"),1.44,.15,2.,-51.,70.,77.},
            {TEXT("InnClose"),1.44,1.85,1.5,-57.,82.,77.},
            {TEXT("InnDay"),1.85,1.63,4.,-61.,82.,77.}
        };
        if(Frame==1) { bMinimap=false; SetLighting(true); }
        const int32 Index=(Frame-16)/44;
        if(Frame>=16 && (Frame-16)%44==0 && (InnStudy || Index==0))
        {
            if(Index>=UE_ARRAY_COUNT(Shots)) { FPlatformMisc::RequestExit(false); return; }
            const auto& S=Shots[Index];
            const auto P=Survey::WyndBase+Survey::WyndForward*S.Along+Survey::WyndRight*S.Across;
            if(!FinishTravel((P+FVector(0,0,S.Across>3.?1.95:1.16))*Survey::WorldScale,
                             FRotator(S.Pitch,Survey::WyndYaw+S.Yaw,0.)))
                FPlatformMisc::RequestExitWithStatus(false,1);
            auto* Lens=GetPawn()->FindComponentByClass<UCameraComponent>();
            Lens->SetRelativeLocation(FVector(0.,0.,S.Height));
            Lens->SetFieldOfView(S.Field);
            if(Index+1==UE_ARRAY_COUNT(Shots)) SetLighting(false);
        }
        if(InnStudy)
        {
            if(Frame>=16 && (Frame-16)%44==40 && Index<UE_ARRAY_COUNT(Shots))
                FScreenshotRequest::RequestScreenshot(FString(Shots[Index].File)+TEXT(".png"),false,false);
            return;
        }
    }
    const FRotator TableView(-38.,Survey::WyndYaw-90.,0.);
    if ((Supper || SupperBench) && Frame==16)
    {
        const auto Here=Survey::WyndBase+Survey::WyndForward*6.28-Survey::WyndRight*1.102;
        if (!FinishTravel((Here+FVector(0,0,1.16))*Survey::WorldScale,TableView))
            FPlatformMisc::RequestExitWithStatus(false,1);
    }
    if (Supper)
    {
        // Repeatable inspection from the lane, then two detail views. Only
        // change the test camera. Gameplay and the exposure stay untouched.
        if (Frame==1) bMinimap=false;
        if (Frame==96) FScreenshotRequest::RequestScreenshot(TEXT("TableDay.png"),false,false);
        if (Frame==99) SetLighting(true);
        if (Frame==155) FScreenshotRequest::RequestScreenshot(TEXT("TablePlay.png"),false,false);
        if (Frame==159 || Frame==216)
        {
            auto* Lens=GetPawn()->FindComponentByClass<UCameraComponent>();
            const bool Front=Frame==159;
            Lens->SetRelativeLocation(FVector(0.,Front?0.:38.,Front?42.:49.));
            Lens->SetFieldOfView(Front?49.f:34.f);
            SetControlRotation(FRotator(Front?-26.8:-35.,Survey::WyndYaw-(Front?90.:116.),0.));
        }
        if (Frame==210) FScreenshotRequest::RequestScreenshot(TEXT("Table.png"),false,false);
        if (Frame==261) FScreenshotRequest::RequestScreenshot(TEXT("Orchard.png"),false,false);
        if (Frame==265)
        {
            auto* Lens=GetPawn()->FindComponentByClass<UCameraComponent>();
            Lens->SetRelativeLocation(FVector(-9.,-26.,43.));
            Lens->SetFieldOfView(58.f);
            SetControlRotation(FRotator(-17.3,Survey::WyndYaw-76.,0.));
        }
        if (Frame==311) FScreenshotRequest::RequestScreenshot(TEXT("Supper.png"),false,false);
        if (Frame==317) FPlatformMisc::RequestExit(false);
        return;
    }
    if (Study)
    {
        if (Frame==1) bMinimap=false;
        if (Frame==96) FScreenshotRequest::RequestScreenshot(TEXT("Day.png"),false,false);
        if (Frame==101) SetLighting(true);
        if (Frame==157) FScreenshotRequest::RequestScreenshot(TEXT("Night.png"),false,false);
        if (Frame==160) SetControlRotation(FRotator(-4.,Survey::WyndYaw-27.,0.));
        if (Frame==188) FScreenshotRequest::RequestScreenshot(TEXT("Close.png"),false,false);
        if (Frame==191) SetControlRotation(FRotator(-17.,Survey::WyndYaw+5.,0.));
        if (Frame==218) FScreenshotRequest::RequestScreenshot(TEXT("Paving.png"),false,false);
        if (Frame==226) FPlatformMisc::RequestExit(false);
        return;
    }
    if (TownBench || WyndBench || SupperBench || InnBench)
    {
        static double Start, Previous, Samples[360];
        if (Frame==1) { SetLighting(true); bMinimap=false; }
        if (Frame==20 && (TownBench || WyndBench) && !JumpToLandmark(WyndBench?ELandmark::Wynd:ELandmark::Town)) FPlatformMisc::RequestExitWithStatus(false,1);
        if (Frame>=120)
        {
            const double Now=FPlatformTime::Seconds();
            if (Frame==120) Start=Now;
            else Samples[Frame-121]=1000.*(Now-Previous);
            Previous=Now;
            FRotator View=SupperBench?TableView:(WyndBench?Survey::WyndView():FRotator(9.,77.,0.));
            if(InnBench) View=FRotator(5.,Survey::WyndYaw-72.,0.);
            View.Yaw+=22.*FMath::Sin((Frame-120)*UE_DOUBLE_PI/180.);
            SetControlRotation(View);
            if (Frame==480)
            {
                Algo::Sort(Samples);
                UE_LOG(LogTemp,Display,TEXT("%s_BENCH %.2f ms/frame p95=%.2f p99=%.2f"),
                    InnBench?TEXT("INN"):SupperBench?TEXT("SUPPER"):(WyndBench?TEXT("WYND"):TEXT("TOWN")),
                    (Now-Start)*1000./360.,Samples[341],Samples[356]);
                FPlatformMisc::RequestExit(false);
            }
        }
        return;
    }
    if (Frame==(bSmoke?13:64))
    {
        const bool Ready=GetPawn()->GetActorLocation().Equals(Survey::WyndSpawn(),34.) &&
            GetControlRotation().Equals(Survey::WyndView(),.2) && GetCharacter()->GetCharacterMovement()->IsMovingOnGround();
        UE_LOG(LogTemp,Display,TEXT("BLACKTHORN_START %s"),Ready?TEXT("PASS"):TEXT("FAIL"));
        JumpToLandmark(ELandmark::Overlook);
    }
    const int32 StairFrame=Frame-(bSmoke?25:125);
    auto LightingIs=[this](bool bNight)
    {
        const auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
        return Mode && Mode->IsNight()==bNight && Preferences.bNight==bNight;
    };
    // Begin at the Overlook. Hide the HUD via H and walk down the
    // stair using W. No scripted camera translation is involved.
    if (StairFrame==0)
    {
        bLightingCheck=LightingIs(false);
        InspectionStart=GetPawn()->GetActorLocation();
        UE_LOG(LogTemp,Display,TEXT("DUN_SPAWN %s"),*InspectionStart.ToString());
        bStairsCheck=InspectionStart.Equals(Survey::OverlookSpawn(),36.) &&
            GetControlRotation().Equals(Survey::OverlookView(),.2);
        Press(EKeys::H,true);
    }
    if (StairFrame==2) Press(EKeys::H,false);
    if (StairFrame==5 && !bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("Overlook.png"),false,false);
    if (StairFrame==9)
    {
        SetControlRotation(FRotator(-32.,-90.,0.));
        Press(EKeys::W,true);
    }
    if (StairFrame==81) Press(EKeys::W,false);
    if (StairFrame==97)
    {
        const FVector Delta=InspectionStart-GetPawn()->GetActorLocation();
        bStairsCheck &= !bMinimap && FMath::Abs(Delta.X)<55 && Delta.Y>460 && Delta.Y<720 &&
            Delta.Z>220 && Delta.Z<450 && GetCharacter()->GetCharacterMovement()->IsMovingOnGround();
        UE_LOG(LogTemp,Display,TEXT("DUN_DESCENT %.1f cm forward, %.1f cm down"),Delta.Y,Delta.Z);
        SetControlRotation(FRotator(-35.,-104.,0.));
    }
    if (StairFrame==122 && !bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("Steps.png"),false,false);
    if (StairFrame==126) Press(EKeys::B,true);
    if (StairFrame==129) Press(EKeys::B,false);
    if (StairFrame==141)
    {
        bStairsCheck &= GetPawn()->GetActorLocation().Equals(InspectionStart,18.) &&
            GetControlRotation().Equals(Survey::OverlookView(),.2);
        bLightingCheck &= LightingIs(false);
        SetControlRotation(FRotator(-2.,-109.,0.));
    }
    if (StairFrame==168 && !bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("Sunrise.png"),false,false);
    if (StairFrame==170)
    {
        SetControlRotation(Survey::OverlookView());
        Press(EKeys::N,true);
    }
    if (StairFrame==172) Press(EKeys::N,false);
    if (StairFrame==215)
    {
        bLightingCheck &= LightingIs(true) && GetPawn()->GetActorLocation().Equals(InspectionStart,18.) &&
            GetControlRotation().Equals(Survey::OverlookView(),.2);
        if (!bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("OverlookNight.png"),false,false);
    }
    if (StairFrame==218) SetControlRotation(FRotator(-2.,-109.,0.));
    if (StairFrame==245 && !bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("Moonrise.png"),false,false);
    if (StairFrame==248) Press(EKeys::N,true);
    if (StairFrame==250)
    {
        Press(EKeys::N,false);
        bLightingCheck &= LightingIs(false);
        if (!bSmoke)
        {
            const bool bAtFoot=Travel(Survey::ToUV(-32.,-120.));
            UE_LOG(LogTemp,Display,TEXT("DUN_CITADEL viewpoint=%d"),int(bAtFoot));
            SetControlRotation(FRotator(21.,34.,0.));
        }
    }
    if (StairFrame==292 && !bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("Citadel.png"),false,false);
    constexpr int32 LandmarkDuration=1470;
    if (StairFrame>=296 && StairFrame<296+LandmarkDuration) InspectLandmarks(StairFrame-296);
    if (StairFrame==296+LandmarkDuration) Press(EKeys::G,true);
    if (StairFrame==299+LandmarkDuration) Press(EKeys::G,false);

    // Resume the original walk at the south gates in daylight.
    const int32 Base=(bSmoke?25:125)+351+LandmarkDuration;
    if (Frame==Base)
    {
        bStairsCheck &= GetPawn()->GetActorLocation().Equals(Survey::SpawnAt(Survey::StartNorth,Survey::StartEast),36.)
            && GetControlRotation().Equals(FRotator(7.,0.,0.),.2);
        UE_LOG(LogTemp,Display,TEXT("DUN_STAIRS %s"),bStairsCheck?TEXT("PASS"):TEXT("FAIL"));
        if (!bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("Arrival.png"),false,false);
    }
    if (Frame==Base+10) SetOverlay(Roam::EOverlay::Map);
    if (Frame==Base+24 && !bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("Chart.png"),false,false);
    if (Frame==Base+38)
    {
        bool Ok=IsMapOpen() && !Travel(Survey::ToUV(62,0)) && !Travel(Survey::ToUV(181,17)) &&
            !Travel(Survey::ToUV(Survey::CanalCentre(177.),-177)) && !Travel(FVector2D(-.2,.3)) &&
            !Travel(Survey::ToUV(-78,12)) && !Travel(Survey::ToUV(-101,5.4));
        for(auto XY:{FVector2D(330,260),FVector2D(-330,-222),FVector2D(-380,321),FVector2D(318,-224),FVector2D(-156,126),FVector2D(7,-9)})
        {
            auto UV=Survey::ToUV(XY.X,XY.Y);
            bool Landed=Travel(UV);
            const FVector P=GetPawn()->GetActorLocation();
            UE_LOG(LogTemp,Display,TEXT("DUN_TRAVEL %.0f %.0f -> %s %d"),XY.X,XY.Y,*P.ToString(),int(Landed));
            Ok &= Landed && !IsMapOpen() && FVector2D(P.X*.01-XY.X,P.Y*.01-XY.Y).Size()<1
                && FMath::Abs(P.Z-99.-Survey::Elevation(XY.X,XY.Y)*100.)<20.;
        }
        UE_LOG(LogTemp,Display,TEXT("DUN_TEST %s"),Ok?TEXT("PASS"):TEXT("FAIL"));
        SetControlRotation(FRotator(17,10,0));
    }
    if (Frame==Base+76 && !bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("Court.png"),false,false);
    if (Frame==Base+89 && !bSmoke) { Travel(Survey::ToUV(-156,126)); SetControlRotation(FRotator(0,-33,0)); }
    if (Frame==Base+127 && !bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("Ridge.png"),false,false);
    // Exercise the actual key handler, including entering and leaving the map.
    if (Frame>=Base+137)
    {
        const int Test=Frame-Base-137;
        if (Test==0) { Travel(Survey::ToUV(-70,0)); Press(EKeys::W,true); }
        if (Test==23) { Press(EKeys::W,false); Press(EKeys::M,true); }
        if (Test==26) { Press(EKeys::M,false); UE_LOG(LogTemp,Display,TEXT("DUN_INPUT map open=%d, walk=%.1f cm"),int(IsMapOpen()),GetPawn()->GetActorLocation().X+7000.); }
        if (Test==30) Press(EKeys::M,true);
        if (Test==33) Press(EKeys::M,false);
        if(Test==35)
        {
            bLightingCheck &= LightingIs(false);
            UE_LOG(LogTemp,Display,TEXT("DUN_INPUT map closed=%d"),int(!IsMapOpen()));
            Travel(Survey::ToUV(Survey::StartNorth,Survey::StartEast));
            SetControlRotation(FRotator(7,0,0));
            Press(EKeys::N,true);
        }
        if (Test==38) Press(EKeys::N,false);
        if (Test==82 && !bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("Moon.png"),false,false);
        if (Test==86) Press(EKeys::M,true);
        if (Test==88) Press(EKeys::M,false);
        if (Test==90) Press(EKeys::Escape,true);
        if (Test==92)
        {
            Press(EKeys::Escape,false);
            bSettingsCheck = Overlay == Roam::EOverlay::None;
        }
        if (Test==94) Press(EKeys::Escape,true);
        if (Test==96)
        {
            Press(EKeys::Escape,false);
            bSettingsCheck &= IsSettingsOpen();
            Press(EKeys::Right,true);
        }
        if (Test==98) Press(EKeys::Right,false);
        if (Test==100) Press(EKeys::Down,true);
        if (Test==102) { Press(EKeys::Down,false); Press(EKeys::Right,true); }
        if (Test==104) { Press(EKeys::Right,false); Press(EKeys::Tab,true); }
        if (Test==106)
        {
            Press(EKeys::Tab,false);
            bLightingCheck &= LightingIs(true) && Focused==Roam::EItem::Lighting;
        }
        if (Test==108 && !bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("Settings.png"),false,false);
        if (Test==109)
            bSettingsCheck &= IsSettingsOpen() && Preferences.Sensitivity.Value==105 && Preferences.Speed.Value==510;
        if (!bSmoke && Test>=109 && Test<=114)
        {
            // Inject only the viewport coordinates. The click and hold go through the regular input handler.
            int32 W, H;
            GetViewportSize(W, H);
            const Roam::FPanel Panel(W, H);
            const float Fraction = Test<111 ? 0.f : Test<114 ? .5f : 1.f;
            InspectionPointer = FVector2D(Panel.Left + Panel.Scale * (Panel.Inset + Panel.Rail * Fraction),
                                          Panel.Top + Panel.Scale * Panel.TrackY(Roam::EItem::Sensitivity));
            if (Test==109) Press(EKeys::LeftMouseButton,true);
            if (Test==111) bDragCheck = bDragging && Preferences.Sensitivity.Value==10;
            if (Test==112)
            {
                bDragCheck &= bDragging && Preferences.Sensitivity.Value==155;
                Press(EKeys::LeftMouseButton,false);
            }
        }
        // Exercise both segments, the keyboard controls and the global shortcut while in settings.
        if (Test==115)
        {
            InspectionPointer.Reset();
            bDragCheck &= !bDragging && Preferences.Sensitivity.Value==155;
        }
        if (!bSmoke && (Test==116 || Test==132))
        {
            int32 W,H;
            GetViewportSize(W,H);
            const Roam::FPanel Panel(W,H);
            InspectionPointer = FVector2D(Panel.Left + Panel.Scale*(Panel.SwitchLeft+Panel.Segment*(Test==116?.5:1.5)),
                                          Panel.Top + Panel.Scale*(Panel.SwitchTop+Panel.SwitchHeight*.5));
            Press(EKeys::LeftMouseButton,true);
        }
        if (!bSmoke && (Test==118 || Test==134))
        {
            Press(EKeys::LeftMouseButton,false);
            InspectionPointer.Reset();
            bLightingCheck &= LightingIs(Test==134) && Focused==Roam::EItem::Lighting;
        }
        if (bSmoke && Test==116) Press(EKeys::Left,true);
        if (bSmoke && Test==118) Press(EKeys::Left,false);
        if (Test==119) { bLightingCheck &= LightingIs(false); Press(EKeys::Right,true); }
        if (Test==121) { bLightingCheck &= LightingIs(true); Press(EKeys::Right,false); Press(EKeys::Enter,true); }
        if (Test==123) { bLightingCheck &= LightingIs(false); Press(EKeys::Enter,false); Press(EKeys::SpaceBar,true); }
        if (Test==125)
        {
            bLightingCheck &= LightingIs(true) && IsSettingsOpen() && GetCharacter()->GetCharacterMovement()->IsMovingOnGround();
            Press(EKeys::SpaceBar,false);
            Press(EKeys::Left,true);
        }
        if (Test==127) { bLightingCheck &= LightingIs(false); Press(EKeys::Left,false); Press(EKeys::N,true); }
        if (Test==129) { bLightingCheck &= LightingIs(true); Press(EKeys::N,false); }
        if (Test==130 && !bSmoke) Press(EKeys::Left,true);
        if (Test==132 && !bSmoke) { bLightingCheck &= LightingIs(false); Press(EKeys::Left,false); }
        if (Test==135 && !bSmoke)
        {
            int32 W,H;
            GetViewportSize(W,H);
            const Roam::FPanel Panel(W,H);
            InspectionPointer=FVector2D(Panel.Left+Panel.Scale*(Panel.WeatherLeft+Panel.WeatherSegment*2.5),
                                         Panel.Top+Panel.Scale*(Panel.WeatherTop+Panel.SwitchHeight*.5));
            Press(EKeys::LeftMouseButton,true);
        }
        if (Test==137)
        {
            if (!bSmoke)
            {
                Press(EKeys::LeftMouseButton,false);
                InspectionPointer.Reset();
                bWeatherCheck &= Focused==Roam::EItem::Weather && Preferences.Rain==2;
            }
            bLightingCheck &= IsSettingsOpen() && LightingIs(true);
            Press(EKeys::Escape,true);
        }
        if (Test==139)
        {
            Press(EKeys::Escape,false);
            bSettingsCheck &= Overlay == Roam::EOverlay::None;
            if (bInspect && !bSmoke && GConfig && !ControlsIni.IsEmpty())
            {
                // Drop the cache before loading, so a memory-only change cannot pass.
                GConfig->UnloadFile(ControlsIni);
                if (!GConfig->FindConfigFile(ControlsIni) && IFileManager::Get().FileExists(*ControlsIni))
                {
                    GConfig->LoadFile(ControlsIni);
                    SetLighting(false);
                    LoadControls();
                    bWeatherCheck &= Preferences.Rain==2;
                    bLightingCheck &= LightingIs(true);
                    bReloadCheck = Preferences.Sensitivity.Value==155 && Preferences.Speed.Value==510;
                    GConfig->UnloadFile(ControlsIni);
                }
                IFileManager::Get().Delete(*ControlsIni);
                ControlsIni.Reset();
            }
        }
        if (Test==140)
        {
            SetControlRotation(FRotator(0,0,0));
            InputKey(FInputKeyEventArgs(nullptr,FInputDeviceId::CreateFromInternalId(0),EKeys::MouseX,
                100.f,1.f/60.f,1,FPlatformTime::Cycles64()));
        }
        if (Test==144)
        {
            UE_LOG(LogTemp,Display,TEXT("BLACKTHORN_WEATHER %s"),bWeatherCheck?TEXT("PASS"):TEXT("FAIL"));
            bSettingsCheck &= bWeatherCheck;
            bLightingCheck &= (bSmoke || bReloadCheck) && LightingIs(true);
            UE_LOG(LogTemp,Display,TEXT("DUN_LIGHTING %s"),bLightingCheck?TEXT("PASS"):TEXT("FAIL"));
            bSettingsCheck &= (bSmoke || (bDragCheck && bReloadCheck)) &&
                FMath::IsNearlyEqual(GetControlRotation().Yaw,bSmoke ? 9.45 : 13.95,.01) &&
                GetCharacter()->GetCharacterMovement()->MaxWalkSpeed==510.f;
            UE_LOG(LogTemp,Display,TEXT("DUN_SETTINGS %s yaw=%.2f walk=%.0f drag=%s reload=%s"),
                bSettingsCheck?TEXT("PASS"):TEXT("FAIL"),GetControlRotation().Yaw,GetCharacter()->GetCharacterMovement()->MaxWalkSpeed,
                bSmoke ? TEXT("skip") : bDragCheck ? TEXT("ok") : TEXT("fail"),
                bSmoke ? TEXT("skip") : bReloadCheck ? TEXT("ok") : TEXT("fail"));
            if (!bSmoke) FPlatformMisc::RequestExit(false);
            else Press(EKeys::B,true);
        }
        // Use the fast, headless run to test the entire stair and the transition
        // to terrain. The rendered inspection already covers the first few metres.
        if (bSmoke && Test==148)
        {
            Press(EKeys::B,false);
            SetControlRotation(FRotator(-28.,-90.,0.));
            Press(EKeys::LeftShift,true);
            Press(EKeys::W,true);
        }
        if (bSmoke && Test==1542)
        {
            Press(EKeys::W,false);
            Press(EKeys::LeftShift,false);
        }
        if (bSmoke && Test==1570)
        {
            FVector P=GetPawn()->GetActorLocation()*.01;
            bool AtFoot=FMath::Abs(P.X-150.)<1. && P.Y< -126. && FMath::Abs(P.Z)<3. &&
                GetCharacter()->GetCharacterMovement()->IsMovingOnGround();
            UE_LOG(LogTemp,Display,TEXT("BLACKTHORN_FLIGHT %s %s"),AtFoot?TEXT("PASS"):TEXT("FAIL"),*P.ToString());
            FPlatformMisc::RequestExit(false);
        }
    }
}
