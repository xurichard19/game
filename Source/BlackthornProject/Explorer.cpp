#include "Explorer.h"
#include "VillageWalk.h"
#include "Hollows.h"
#include "DynamicRHI.h"
#include "RenderTimer.h"
#include "WyndSidearm.h"
#include "WyndImpact.h"
#include "RiverWake.h"
#include "GroundsMode.h"
#include "Survey.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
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
#include "Misc/FileHelper.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/Paths.h"
#include "Sound/SoundWaveProcedural.h"
#include "UnrealClient.h"
#include "InputKeyEventArgs.h"

using Roam::ESky;

namespace
{
    constexpr const TCHAR* ControlSection = TEXT("CastleGrounds.Controls");
    constexpr double SlideSeconds=.7;

    // Integrate a short push followed by a longer glide back to running speed.
    // Keep the same 19.5% extra travel as the duration changes.
    double SlideBoostDistance(double Seconds)
    {
        constexpr double Peak=.2, ExtraSeconds=.195*SlideSeconds;
        const double T=Seconds/SlideSeconds;
        return ExtraSeconds*(T<Peak ? T*T/Peak : 1.-FMath::Square(1.-T)/(1.-Peak));
    }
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
    View->FieldOfView = 77;
    // Resolve the distant tracery and near paving in the same view.
    View->PostProcessSettings.bOverride_DepthOfFieldFocalDistance=true;
    View->PostProcessSettings.DepthOfFieldFocalDistance=0.f;
    GetCharacterMovement()->MaxWalkSpeed = Roam::FControls{}.Pace(false);
    GetCharacterMovement()->MaxAcceleration = 3200;
    GetCharacterMovement()->GetNavAgentPropertiesRef().bCanCrouch = true;
    GetCharacterMovement()->SetCrouchedHalfHeight(56.f);
    GetCharacterMovement()->MaxWalkSpeedCrouched = 220.f;
    GetCharacterMovement()->BrakingDecelerationWalking = 3400;
    // A 1.31 m arc clears the bridge coping. One impulse, no hold-to-hover.
    JumpMaxCount = 1;
    JumpMaxHoldTime = 0.f;
    GetCharacterMovement()->JumpZVelocity = 620.f;
    GetCharacterMovement()->GravityScale = 1.5f;
    GetCharacterMovement()->AirControl = .43f;
}

void AWalker::TryStartSlide()
{
    auto* Move=GetCharacterMovement();
    if(IsSliding() || !Move->IsMovingOnGround() || Move->IsCrouching() || InWater()) return;
    if(Move->Velocity.Size2D()<600.f) return;

    Crouch();
    SlideTime=0.;
    SlideSpeedScale=1.;
    WalkBraking=Move->BrakingDecelerationWalking;
    WalkFrictionFactor=Move->BrakingFrictionFactor;
    Move->BrakingFrictionFactor=0.f;
    Move->BrakingDecelerationWalking=0.f;
}

bool AWalker::ContinueSlide(float Dt,bool CancelPressed)
{
    if(!IsSliding()) return false;
    auto* Move=GetCharacterMovement();
    if(CancelPressed || !Move->IsMovingOnGround() || InWater() || Move->Velocity.Size2D()<300. ||
       SlideTime>=SlideSeconds-UE_KINDA_SMALL_NUMBER)
    {
        EndSlide();
        return false;
    }
    if(Dt<=0.f) return true;
    // Average the boost over this frame. Scale the actual velocity so a wall
    // or glancing impact can take momentum away without us adding it back.
    const double Next=FMath::Min(SlideTime+Dt,SlideSeconds);
    const double Scale=1.+(SlideBoostDistance(Next)-SlideBoostDistance(SlideTime))/Dt;
    Move->Velocity.X*=Scale/SlideSpeedScale;
    Move->Velocity.Y*=Scale/SlideSpeedScale;
    SlideSpeedScale=Scale;
    SlideTime=Next;
    return true;
}

void AWalker::EndSlide()
{
    if(!IsSliding()) return;
    auto* Move=GetCharacterMovement();
    Move->BrakingDecelerationWalking=WalkBraking;
    Move->BrakingFrictionFactor=WalkFrictionFactor;
    SlideSpeedScale=0.;
}

void AWalker::BeginPlay()
{
    Super::BeginPlay();
    if (FParse::Param(FCommandLine::Get(),TEXT("BlackthornPortrait")))
    {
        View->bOverrideAspectRatioAxisConstraint=true;
        View->AspectRatioAxisConstraint=EAspectRatioAxisConstraint::AspectRatio_MaintainXFOV;
        View->FieldOfView=41.f;
    }
    Wave=MakeShared<FRiverWake>();
    if (!GetWorld()->AllowAudioPlayback()) return;
    if(!Hooves.Load())
        UE_LOG(LogTemp,Warning,TEXT("Missing or invalid BayHooves.wav"));
    Wind = NewObject<USoundWaveProcedural>(this);
    Wind->SetSampleRate(24000);
    Wind->NumChannels = 1;
    Wind->Duration = INDEFINITELY_LOOPING_DURATION;
    Wind->bLooping = false;
    UGameplayStatics::SpawnSound2D(this,Wind);
}

void AWalker::Landed(const FHitResult& Hit)
{
    // The spring only moves the viewpoint, never the collision capsule.
    LandingDrop=FMath::Clamp((-GetVelocity().Z-350.f)*.013f,0.f,7.5f);
    LandingAge=0.f;
    if(const auto* PC=Cast<ARoamController>(GetController()); PC && PC->Riding())
    {
        LandingDrop=0.f;
        Hoofbeat(Hit.ImpactPoint/Survey::WorldScale,1.18f,true);
    }
    Super::Landed(Hit);
}

float AWalker::FootstepGain() const
{
    if(bIsCrouched || IsSliding()) return 0.f;
    const auto* PC=Cast<APlayerController>(GetController());
    if(const auto* ControllerPC=Cast<ARoamController>(PC); ControllerPC && ControllerPC->Riding()) return .95f;
    return PC && PC->IsInputKeyDown(EKeys::LeftShift) ? 1.15f : .60f;
}

void AWalker::Hoofbeat(FVector Point,float Strength,bool Front)
{
    const auto* Floor=GetCharacterMovement()->CurrentFloor.HitResult.GetComponent();
    const bool Wood=Floor && Floor->ComponentHasTag(Wynd::WoodTag);
    Hooves.Strike(FHoofSounds::Surface(Point,InWater(),Wood),Strength,Front);
}

void AWalker::TakeUppercut()
{
    // The ordinary capsule and gravity handle the jump and any low roof.
    // Horizontal impulse is shared with the regular gauntlet contact.
    LaunchCharacter(FVector(0.,0.,FMath::Max(291.,GetVelocity().Z)),false,true);
    UppercutAge=0.f;
}

void AWalker::Tick(float Dt)
{
    Super::Tick(Dt);
    UppercutAge=FMath::Min(1.f,UppercutAge+Dt);
    auto* Movement=GetCharacterMovement();
    const auto* PC=Cast<ARoamController>(GetController());
    const bool Mounted=PC && PC->Riding();
    // Keep the original takeoff and apex. Only accelerate the downward leg.
    Movement->GravityScale=!Mounted && Movement->IsFalling() && GetVelocity().Z<0. ? 3.8f : 1.5f;
    float Dip=0.f;
    const bool Landing=LandingAge<.38f;
    if(Landing)
    {
        LandingAge=FMath::Min(.38f,LandingAge+Dt);
        const float T=LandingAge/.38f;
        Dip=LandingDrop*FMath::Sin(UE_PI*T)*FMath::Square(1.f-T)*2.55f;
    }
    const EOrraRoom Here=PC?PC->Room():EOrraRoom::Outside;
    const bool Inside=Here!=EOrraRoom::Outside;
    const bool Home=Here==EOrraRoom::Wynd;
    if(!Inside && FApp::CanEverRender())
        if(auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>())
        {
            Mode->PrepareInteriors(GetActorLocation());
        }
    const bool Exposed=Here==EOrraRoom::Keep && BlackKeep::OpenAir(GetActorLocation()/Survey::WorldScale-BlackKeep::Hall());
    // Shafts are part of the surface world. Shelter the whole rain volume
    // once under the ridge while keeping weather on the outside stone.
    const FVector GroundPoint=GetActorLocation()/Survey::WorldScale;
    const bool InRock=!Inside && Hollows::UnderHill(GroundPoint);
    if(FApp::CanEverRender())
        if(auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>())
            Mode->SetHollowLight(InRock?Hollows::SkyCover(GroundPoint):0.f);
    const int32 Rain=PC && (!Inside || Exposed) ? PC->Controls().Rain : 0;
    if(Rain!=LastRain)
    {
        if(auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>()) Mode->SetRain(Rain);
        LastRain=Rain;
    }
    if(!Inside) UpdateRiver(Dt,Rain);
    else Current=0.f;
    if (Rain || RainMesh) UpdateRain(InRock?0:Rain);
    const float RainNoise=InRock?0.f:Home?.009f*PC->Controls().Rain:(Rain==2?.092f:Rain?.038f:0.f)*(1.f-.68f*Shelter);
    RainVolume=FMath::FInterpTo(RainVolume,RainNoise,Dt,4.f);
    // Couple the camera and footfall to distance travelled, including
    // when sound is disabled. Do not rotate the aim or move the capsule.
    const bool Wet=InWater();
    const double Speed=!Mounted && !Wet && !IsSliding() && Movement->IsMovingOnGround() ? GetVelocity().Size2D() : 0.;
    if(Wet) { StepFraction=0.; Impact=0.f; }
    const double Next=StepFraction+Speed*Dt/(76.+.218*Speed);
    if(int32(Next)!=int32(StepFraction))
    {
        Impact=1.f;
        const bool Right=int32(Next)%2!=0;
        const FVector Foot=(GetActorLocation()+GetActorRightVector()*(Right?11.:-11.)-
            FVector::UpVector*GetCapsuleComponent()->GetScaledCapsuleHalfHeight())/Survey::WorldScale;
        bStoneStep=Inside || InRock || Survey::Court(Foot.X,Foot.Y) || Survey::OnBridge(Foot.X,Foot.Y);
        if(!bStoneStep && Survey::RoadDistance(Foot.X,Foot.Y)<.45)
        {
            // The cart roads and woodland paths are earth. Resolve a stone
            // sound once on contact, not every time the audio queue runs low.
            for(const auto& S:Survey::Streets())
            {
                if(!Survey::HasPaving(S)) continue;
                if(FMath::PointDistToSegmentSquared(Foot,S.A,S.B)<FMath::Square(S.Half+.35))
                {
                    bStoneStep=true;
                    break;
                }
            }
        }
        if(!Inside && bStoneStep && FApp::CanEverRender())
            if(auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>()) Mode->Footfall(Foot,Right);
    }
    StepFraction=FMath::Fmod(Next,2.);
    const float Target=FMath::Min(1.45f,float(Speed*.002));
    // Compensate for the capsule centre moving instantly when its base stays put.
    const float Offset=88.f-GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    float Drop=Movement->IsCrouching() ? 64.f : 0.f;
    if(IsSliding() && Movement->IsCrouching())
    {
        // Compress on contact, settle low, then rise into the crouch before standing.
        const double T=SlideTime/SlideSeconds;
        Drop+=11.f+5.f*(1.-FMath::SmoothStep(.16,.36,T))-11.f*FMath::SmoothStep(.75,1.,T);
    }
    EyeDrop=FMath::FInterpTo(EyeDrop,Drop,Dt,17.f);
    if(EyeDrop<.01f) EyeDrop=0.f;
    Gait=FMath::FInterpTo(Gait,Target,Dt,13.f);
    if(Gait<.001f) Gait=0.f;
    const float Phase=UE_PI*StepFraction;
    if(!Mounted)
        View->SetRelativeLocation(FVector(0,.63f*Gait*FMath::Sin(Phase),
                                          77.f+Offset-EyeDrop-Dip-.82f*Gait*FMath::Cos(2*Phase)));
    if(Sidearm) Sidearm->Animate(Dt,Gait,Phase,Dip);
    if (!Wind) return;
    // Keep the gait, ripples and ambient river independent of player noise.
    // Clear both tails so standing up cannot replay a muted step.
    const float Gain=FootstepGain();
    if(Gain==0.f) Impact=Spray=0.f;
    // Filtered wind and short gravel/stone transients.
    if (Wind->GetAvailableAudioByteCount()>1920) return;
    const bool bStone = bStoneStep;
    // A low, diffuse return from the walls. Keep the taps on the same
    // 24 kHz clock as the stone steps and splashes which excite them.
    if(InRock && CaveTail.IsEmpty()) CaveTail.AddZeroed(4096);
    if(!InRock && !CaveTail.IsEmpty()) CaveTail.Reset();
    // Linear interpolation is sufficient for the two sub-hertz wind envelopes.
    int16 Samples[960];
    auto GustAt=[](double T){return .68f+.16f*FMath::Sin(T*.86)+.13f*FMath::Sin(T*1.59);};
    float Gust=GustAt(AudioTime);
    const float Ramp=(GustAt(AudioTime+UE_ARRAY_COUNT(Samples)/24000.)-Gust)/UE_ARRAY_COUNT(Samples);
    for (int16& Sample : Samples)
    {
        const float Noise=Breeze.FRandRange(-1.f,1.f);
        High+=.26f*(Noise-High);
        Low+=.023f*(High-Low);
        Gust+=Ramp;
        float Air = (Low*.68f+High*.031f)*Gust;
        Air+=RainVolume*(High-Low+.18f*Noise)*(.88f+.12f*Gust);
        const float Foot = Impact>.0001f ? Impact*((bStone?.11f:.22f)*High+.14f*FMath::Sin(AudioTime*(bStone?679.:420.))*Impact) : 0.f;
        const float Hoof=Hooves.Next();
        // Turbulent air in the water gives a short bright splash followed
        // by a slower low gurgle. The river itself fades with bank distance.
        Rush+=.106f*(Noise-Rush);
        Bubble+=.049f*(Low-Bubble);
        Air+=Current*(.63f*(Rush-Bubble)+.17f*(High-Rush))*(.88f+.12f*Gust);
        const float Splash=Spray*(.63f*(High-Bubble)+.48f*(Rush-Low)+.21f*Spray*Noise);
        Spray*=.99953f;
        if(InRock)
        {
            const float Return=.47f*CaveTail[(CaveWrite-977)&4095]+.31f*CaveTail[(CaveWrite-2073)&4095]
                +.22f*CaveTail[(CaveWrite-3861)&4095];
            CaveTail[CaveWrite]=Gain*(Foot+Hoof+Splash)+.64f*Return;
            CaveWrite=(CaveWrite+1)&4095;
            Air=.083f*Air+.46f*Return+.0019f*(FMath::Sin(AudioTime*240.)+FMath::Sin(AudioTime*241.2));
        }
        else if(Home)
        {
            // Keep only rain and wind in the head-locked ambience. The fire
            // is a separate spatial sound attached to the occupied room.
            Air=Air*.16f+RainVolume*(High-Low)*.8f;
        }
        else if(Inside)
        {
            // Muffle exterior wind and leave a low, nearly inaudible
            // beating pair of tones under the stone footfalls.
            Air=Air*.083f+.0028f*(FMath::Sin(AudioTime*274.)+FMath::Sin(AudioTime*275.1));
        }
        const float Hinge=GateSample<GateAudio.Num() ? GateAudio[GateSample++] : 0.f;
        Sample = (int16)FMath::Clamp(25000.f*(Air+Gain*(Foot+Hoof+Splash))+Hinge,-32000.f,32000.f);
        Impact*=bStone?.99892f:.99927f;
        AudioTime+=1./24000.;
    }
    Wind->QueueAudio(reinterpret_cast<const uint8*>(Samples),sizeof(Samples));
}

void ARoamController::BeginPlay()
{
    Super::BeginPlay();
    bInspect = FParse::Param(FCommandLine::Get(),TEXT("DunInspect"));
    bChurchReview=bInspect && FParse::Param(FCommandLine::Get(),TEXT("OrraReview"));
    bKeepReview=bInspect && FParse::Param(FCommandLine::Get(),TEXT("ValeKeep"));
    bWyndReview=bInspect && FParse::Param(FCommandLine::Get(),TEXT("ValeHomes"));
    bSmoke = FParse::Param(FCommandLine::Get(),TEXT("DunSmoke")) || FParse::Param(FCommandLine::Get(),TEXT("ValeWalk"));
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
    if(FParse::Param(FCommandLine::Get(),TEXT("ValeHorse"))) VisitHorse();
    if(FParse::Param(FCommandLine::Get(),TEXT("WyndVillage")))
    {
        JumpToLandmark(ELandmark::Wynd);
        if(bInspect)
        {
            bMinimap=false;
            SetLighting(FParse::Param(FCommandLine::Get(),TEXT("AuditNight")));
            GetCharacter()->GetCharacterMovement()->SetMovementMode(MOVE_Flying);
        }
    }
    if(FParse::Param(FCommandLine::Get(),TEXT("ValeVillagers")))
    {
        if(bInspect)
        {
            // The original three-rig comparison is an offline capture only.
            VillagePreview=GetWorld()->SpawnActor<AVillageWalk>();
            if(VillagePreview) VillagePreview->Prepare();
            GetPawn()->SetActorLocation(Survey::MarketSpawn()-FVector(0.,9.,0.)*Survey::WorldScale);
            SetControlRotation(FRotator(-8.,-90.,0.));
            bMinimap=false;
            SetLighting(FParse::Param(FCommandLine::Get(),TEXT("AuditNight")));
            GetCharacter()->GetCharacterMovement()->SetMovementMode(MOVE_Flying);
        }
        else
        {
            const auto& Block=Survey::Streets()[1];
            FinishTravel((Block.A+FVector::UpVector*1.01)*Survey::WorldScale,FRotator(-4.,(Block.B-Block.A).Rotation().Yaw,0.));
        }
    }
    if(FParse::Param(FCommandLine::Get(),TEXT("RegentVisit")))
        FinishTravel(FVector(229.94,-365.42,79.16)*Survey::WorldScale,FRotator(2.,81.,0.));
    if(FParse::Param(FCommandLine::Get(),TEXT("ValeVesper")))
    {
        JumpToLandmark(ELandmark::Town);
        if(bInspect)
        {
            bMinimap=false;
            SetLighting(FParse::Param(FCommandLine::Get(),TEXT("AuditNight")));
        }
    }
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
        if(GConfig->GetInt(ControlSection,TEXT("Sky"),Value,ControlsIni))
            Preferences.Sky=ESky(FMath::Clamp(Value,0,2));
        else
        {
            bool Night=false; // Profiles written before the overcast preset.
            GConfig->GetBool(ControlSection,TEXT("Night"),Night,ControlsIni);
            if(Night) Preferences.Sky=ESky::Night;
        }
        if (GConfig->GetInt(ControlSection, TEXT("Rain"), Value, ControlsIni))
            Preferences.Rain=FMath::Clamp(Value,0,2);
    }
    SetLighting(Preferences.Sky);
}

void ARoamController::SetLighting(ESky Sky)
{
    Preferences.Sky=Sky;
    if (auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>(); Mode && Mode->GetSky()!=Sky)
        Mode->SetSky(Sky);
}

void ARoamController::CycleSky()
{
    SetLighting(ESky((int32(Preferences.Sky)+1)%3));
}

void ARoamController::SaveControls() const
{
    if (!GConfig || ControlsIni.IsEmpty()) return;
    GConfig->SetInt(ControlSection, TEXT("SensitivityPercent"), Preferences.Sensitivity.Value, ControlsIni);
    GConfig->SetInt(ControlSection, TEXT("WalkSpeedCm"), Preferences.Speed.Value, ControlsIni);
    GConfig->SetInt(ControlSection, TEXT("Sky"), int32(Preferences.Sky), ControlsIni);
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
            if(auto* OnFoot=Cast<AWalker>(Walker)) OnFoot->EndSlide();
            Walker->StopJumping();
            if(Walker->GetCharacterMovement()->IsMovingOnGround())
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
                    SetLighting(ESky(FMath::Clamp(int32((X-Panel.SwitchLeft)/Panel.Segment),0,2)));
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
        if (bActivate) CycleSky();
        else if (Delta) SetLighting(ESky(FMath::Clamp(int32(Preferences.Sky)+Delta,0,2)));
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
        SetLighting(Preferences.Sky);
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
        Survey::InCastle(XY.X,XY.Y,1.) || (Survey::RiverDistance(XY.X,XY.Y)<.75 && !Survey::OnBridge(XY.X,XY.Y)))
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
    auto Facing = (FVector(25500,-16700,13000)-Goal).Rotation();
    Facing.Pitch = 6.;
    return FinishTravel(Goal,Facing);
}

bool ARoamController::JumpToLandmark(ELandmark Destination)
{
    if (Destination==ELandmark::Hollows) return FinishTravel(Survey::HollowSpawn(),Survey::HollowView());
    if (Destination==ELandmark::Overlook) return FinishTravel(Survey::OverlookSpawn(),Survey::OverlookView());
    if (Destination==ELandmark::Wynd) return FinishTravel(Survey::WyndSpawn(),Survey::WyndView());
    if (Destination==ELandmark::Forest || Destination==ELandmark::Town)
    {
        const bool Forest=Destination==ELandmark::Forest;
        const auto P=(Forest ? Survey::ForestPin() : Survey::TownPin())/Survey::WorldScale;
        if (!Travel(Survey::ToUV(P.X,P.Y))) return false;
        SetControlRotation(Forest ? FRotator(2.,-139.,0.) : FRotator(3.,51.,0.));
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
    if (Destination==ELandmark::Ford)
    {
        const FVector P=Survey::FordPin()*.01;
        if(!Travel(Survey::ToUV(P.X,P.Y))) return false;
        SetControlRotation(FRotator(-12.,77.,0.));
        return true;
    }
    if (Destination==ELandmark::Arch) return FinishTravel(Survey::ArchSpawn(),FRotator(16.,89.,0.));
    return FinishTravel(Survey::MarketSpawn(),Survey::MarketView());
}

bool ARoamController::FinishTravel(const FVector& Goal,const FRotator& Facing,bool KeepView)
{
    const FRotator Yaw(0,Facing.Yaw,0);
    if(Riding())
    {
        if(!TravelWithHorse(*CastChecked<AWalker>(GetPawn()),Goal,Yaw)) return false;
    }
    else if (!GetPawn()->TeleportTo(Goal,Yaw,false,false)) return false;
    // A door used immediately after dismounting must not blend the
    // outdoor seat position into the first view inside the room.
    if(!Riding()) SeatChange=-10.;
    // A successful chart jump also closes the room. Rejected landings
    // leave the current floor and lights intact.
    if(!KeepView)
        GetWorld()->GetAuthGameMode<AGroundsMode>()->SetRoom(EOrraRoom::Outside);
    if (auto* Walker=Cast<AWalker>(GetPawn()))
    {
        if(Walker->HeldItem()) Wynd::ClearImpacts(Walker);
        Walker->EndSlide(); Walker->UnCrouch(); Walker->StopJumping(); Walker->ClearWater();
    }
    ReturnTime=0.f;
    GetPawn()->GetMovementComponent()->StopMovementImmediately();
    SetControlRotation(Facing);
    if(PlayerCameraManager) PlayerCameraManager->SetGameCameraCutThisFrame();
    RejectedUntil = -1;
    if(Overlay!=Roam::EOverlay::None) SetOverlay(Roam::EOverlay::None);
    return true;
}

void ARoamController::PlayerTick(float Dt)
{
    Super::PlayerTick(Dt);
    auto* Walker = GetCharacter();
    if(!Walker) return;
    if (bSmoke && CheckWalk(++InspectionFrame)) return;
    if(VillagePreview)
    {
        VillagePreview->Advance(*this,Dt,bInspect);
        if(bInspect) return;
    }
    static const bool FigureReel=FParse::Param(FCommandLine::Get(),TEXT("ValeCastReel"));
    if(bInspect && FigureReel) { InspectFigures(); return; }
    static const bool HorseReview=FParse::Param(FCommandLine::Get(),TEXT("ValeHorseCheck"));
    static const bool RideReview=FParse::Param(FCommandLine::Get(),TEXT("HorseRide"));
    if(bInspect && HorseReview && !RideReview) { InspectHorse(); return; }
    if(auto* Grounds=GetWorld()->GetAuthGameMode<AGroundsMode>())
    {
        if(Grounds->Villagers && Grounds->Villagers->Patrol(*this,Dt,bInspect)) return;
        if(Grounds->ChurchOpen()) Grounds->UpdateChurch(Walker->GetActorLocation()/Survey::WorldScale,Dt);
        if(Grounds->OccupiedHome()) Grounds->UpdateHouse(Walker->GetActorLocation()/Survey::WorldScale,Dt);
    }
    if(Room()==EOrraRoom::Keep)
    {
        auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
        const FVector P=Walker->GetActorLocation()/Survey::WorldScale-BlackKeep::Gate();
        // Shut the leaves only after the player clears their sweep. Keep
        // the hall behind them until the last sliver of light disappears.
        // Give the return a separate reopen distance. A final fraction of
        // a step at the five-metre line must not reverse a closing gate.
        bGateClosing=P.X<(bGateClosing?-3.8:-5.) || (P.X<0. && FMath::Abs(P.Y)>(bGateClosing?2.6:3.3));
        if(bGateClosing || GateReturn>0.f)
        {
            GateReturn=FMath::Clamp(GateReturn+(bGateClosing?Dt:-Dt),0.f,Orra::OpenSeconds);
            Mode->SwingGate(Orra::OpenSeconds-GateReturn);
        }
        if(GateReturn>=Orra::OpenSeconds)
            Mode->SetRoom(EOrraRoom::Outside);
        else Mode->UpdateKeep(P-FVector(Survey::GateDepth,0.,0.));
    }
    static const bool CaveReview=FParse::Param(FCommandLine::Get(),TEXT("HollowsCheck"));
    static const bool RegentReview=FParse::Param(FCommandLine::Get(),TEXT("RegentCheck"));
    if(bInspect && RegentReview) { InspectRegent(); return; }
    if(bInspect && RideReview) InspectRide();
    else if(bInspect && CaveReview) InspectHollows();
    else if(bKeepReview) InspectKeep();
    else if(bChurchReview) InspectChurch();
    else if(bWyndReview) InspectWynd();
    else if (bInspect)
    {
        static const bool Roaming=FParse::Param(FCommandLine::Get(),TEXT("ValeRoam"));
        if(Roaming) CheckRoaming(++InspectionFrame);
        else
        {
            Inspect();
            if(InspectionFrame < (bSmoke?25:125)) return;
        }
    }
    if(!IsSettingsOpen() && Room()==EOrraRoom::Outside) UpdateBoundary(Dt);
    if (WasInputKeyJustPressed(EKeys::Escape))
    {
        SetOverlay(Overlay == Roam::EOverlay::None ? Roam::EOverlay::Settings : Roam::EOverlay::None);
        return;
    }
    if (WasInputKeyJustPressed(EKeys::N))
    {
        CycleSky();
        if (!IsSettingsOpen()) SaveControls();
    }
    if (IsSettingsOpen())
    {
        TickSettings(Dt);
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
                : Map->OrraLabel.IsInside(Click) ? FinishTravel(Orra::Pin()*Survey::WorldScale,FRotator(14.,90.,0.))
                : Map->KeepLabel.IsInside(Click) ? FinishTravel(BlackKeep::Pin()*Survey::WorldScale,FRotator(12.,0.,0.))
                : Map->ArchLabel.IsInside(Click) ? JumpToLandmark(ELandmark::Arch)
                : Map->GroundsLabel.IsInside(Click) ? JumpToLandmark(ELandmark::Grounds)
                : Map->CrownLabel.IsInside(Click) ? JumpToLandmark(ELandmark::Crown)
                : Map->TownLabel.IsInside(Click) ? JumpToLandmark(ELandmark::Town)
                : Map->FordLabel.IsInside(Click) ? JumpToLandmark(ELandmark::Ford)
                : Map->HollowLabel.IsInside(Click) ? JumpToLandmark(ELandmark::Hollows)
                : Map->WyndLabel.IsInside(Click) ? JumpToLandmark(ELandmark::Wynd)
                : Map->ForestLabel.IsInside(Click) ? JumpToLandmark(ELandmark::Forest)
                : Travel((Click-Map->ChartOrigin)/Map->ChartSize);
            if (!bLanded) RejectedUntil=GetWorld()->TimeSeconds+1.65;
        }
        return;
    }
    if(ReturnTime>1.12f)
    {
        Walker->AddMovementInput(FRotator(0.,GetControlRotation().Yaw,0.).Vector());
        return;
    }
    auto* OnFoot=Cast<AWalker>(Walker);
    if(Riding() && OnFoot)
    {
        RideInput(*OnFoot,Dt);
        return;
    }
    if(OnFoot && WasInputKeyJustPressed(EKeys::E))
    {
        const int32 Slot=PickupSlot();
        if(Slot!=INDEX_NONE && OnFoot->CollectSidearm(Slot)) return;
        // Only one interaction per press. Keep reading look and motion on
        // this frame, including while the gate is swinging out of the way.
        if(!TakeDoor() && CanMount())
        {
            MountHorse(*OnFoot);
            return;
        }
    }
    const bool SprintHeld=IsInputKeyDown(EKeys::LeftShift);
    const bool CrouchPressed=WasInputKeyJustPressed(EKeys::C);
    const bool JumpPressed=WasInputKeyJustPressed(EKeys::SpaceBar);
    // Only a fresh press during an existing slide can cancel it.
    const bool CancelSlide=OnFoot && OnFoot->IsSliding() && (CrouchPressed || JumpPressed);
    if(CrouchPressed) bCrouchCancel=CancelSlide;
    // A second tap should not spend a few frames at crouch speed. Holding still crouches.
    const bool CrouchHeld=IsInputKeyDown(EKeys::C) && (!bCrouchCancel || GetInputKeyTimeDown(EKeys::C)>=.15f);
    if(OnFoot && SprintHeld && CrouchPressed && !CancelSlide)
        OnFoot->TryStartSlide();
    if (WasInputKeyJustReleased(EKeys::SpaceBar)) Walker->StopJumping();
    if (JumpPressed && !(OnFoot && OnFoot->IsSliding()) && Walker->GetCharacterMovement()->IsMovingOnGround() && Walker->CanJump())
        Walker->Jump();
    if (WasInputKeyJustPressed(EKeys::H)) bMinimap=!bMinimap;
    ReadLook();
    auto* Item=OnFoot?OnFoot->HeldItem():nullptr;
    if(Item) Item->Input(this);
    const auto Forward=FRotator(0,GetControlRotation().Yaw,0).Vector();
    const float Pace=Preferences.Pace(SprintHeld);
    auto* Move=Walker->GetCharacterMovement();
    // Apply the carried weight after the indoor and crouch caps.
    const float Carry=Item?Item->PaceScale():1.f;
    const float Terrain=OnFoot && OnFoot->InWater()?.59f:1.f;
    Move->MaxWalkSpeed=Carry*(Room()==EOrraRoom::Wynd?FMath::Min(Pace,265.f):Pace*Terrain);
    Move->MaxWalkSpeedCrouched=Carry*FMath::Min(220.f,Preferences.Pace(false)*.5f)*Terrain;
    const int Ahead=int(IsInputKeyDown(EKeys::W))-int(IsInputKeyDown(EKeys::S));
    const int Right=int(IsInputKeyDown(EKeys::D))-int(IsInputKeyDown(EKeys::A));
    if(OnFoot && OnFoot->ContinueSlide(Dt,CancelSlide)) return;
    if(!CrouchHeld && Move->bWantsToCrouch) Walker->UnCrouch();
    if(CrouchHeld && !Move->bWantsToCrouch && Move->IsMovingOnGround()) Walker->Crouch();
    const FVector Side(-Forward.Y,Forward.X,0);
    if(Move->IsMovingOnGround())
    {
        if(!Ahead && !Right) Move->StopMovementImmediately();
        else
        {
            const float MaxSpeed=Move->bWantsToCrouch ? Move->MaxWalkSpeedCrouched : Move->MaxWalkSpeed;
            Move->Velocity=Move->Velocity.GetClampedToMaxSize2D(MaxSpeed);
            if(CancelSlide)
                Move->Velocity=(Forward*Ahead+Side*Right).GetSafeNormal()*Move->Velocity.Size2D();
        }
    }
    Walker->AddMovementInput(Forward,Ahead);
    Walker->AddMovementInput(Side,Right);
}

void ARoamController::ReadLook()
{
    // Read counts so sensitivity is applied exactly once, independent of frame duration.
    const float DX = PlayerInput && !bSkipLook ? PlayerInput->GetRawKeyValue(EKeys::MouseX) : 0.f;
    const float DY = PlayerInput && !bSkipLook ? PlayerInput->GetRawKeyValue(EKeys::MouseY) : 0.f;
    bSkipLook = false;
    auto Look=GetControlRotation();
    Look.Yaw += DX * Preferences.DegreesPerCount();
    Look.Pitch = FMath::Clamp(FRotator::NormalizeAxis(Look.Pitch) + DY * Preferences.DegreesPerCount(), -82., 84.);
    SetControlRotation(Look);
}

void ARoamController::Press(const FKey& Key,bool bDown)
{
    InputKey(FInputKeyEventArgs(nullptr,FInputDeviceId::CreateFromInternalId(0),Key,
        bDown?IE_Pressed:IE_Released,bDown?1.f:0.f,false,FPlatformTime::Cycles64()));
}

void ARoamController::Inspect()
{
    const int32 Frame=++InspectionFrame;
    static const bool Turns=FParse::Param(FCommandLine::Get(),TEXT("ValeTurns"));
    if(Turns)
    {
        // Inject mouse counts after input processing. The next tick consumes
        // them and the following tick observes the resulting control rotation.
        constexpr int Count=360, Settle=36;
        const int Index=Frame-150;
        if(Index<0) return;
        const int Phase=Index/(Count+Settle), Sample=Index%(Count+Settle);
        static const float Steps[]={0.f,1.f,10.f,1.f,10.f};
        if(Phase>=UE_ARRAY_COUNT(Steps)) return;
        const float Step=Steps[Phase];
        static double LastTime, LastYaw;
        static FString Rows;
        const double Now=FPlatformTime::Seconds(), Yaw=GetControlRotation().Yaw;
        if(!Index) Rows=TEXT("phase,deg,delta,yaw,frame_ms,game_ms,render_ms,rhi_ms,gpu_ms\n");
        if(Sample>=Settle)
        {
            const double Ms=FPlatformTime::GetSecondsPerCycle()*1000.;
            Rows+=FString::Printf(TEXT("%d,%.1f,%.4f,%.2f,%.3f,%.3f,%.3f,%.3f,%.3f\n"),Phase,Step,
                FRotator::NormalizeAxis(Yaw-LastYaw),Yaw,(Now-LastTime)*1000.,
                Ms*GGameThreadTime,Ms*GRenderThreadTime,Ms*GRHIThreadTime,Ms*RHIGetGPUFrameCycles());
        }
        LastTime=Now;
        LastYaw=Yaw;
        if(Step>0.f)
            InputKey(FInputKeyEventArgs(nullptr,FInputDeviceId::CreateFromInternalId(0),EKeys::MouseX,
                Step/Preferences.DegreesPerCount(),1.f/60.f,1,FPlatformTime::Cycles64()));
        if(Index+1==UE_ARRAY_COUNT(Steps)*(Count+Settle))
        {
            const FString Path=FPaths::ProjectSavedDir()/TEXT("Turns.csv");
            const bool Saved=FFileHelper::SaveStringToFile(Rows,*Path,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
            UE_LOG(LogTemp,Display,TEXT("VALE_TURNS %s %s"),Saved?TEXT("PASS"):TEXT("FAIL"),*Path);
            FPlatformMisc::RequestExit(false);
        }
        return;
    }
    const auto SkyIs=[this](ESky Sky)
    {
        auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
        return Mode && Mode->GetSky()==Sky && Preferences.Sky==Sky;
    };
    const auto LightingIs=[&](bool Night){ return SkyIs(Night?ESky::Night:ESky::Sunrise); };
    static const bool Audit=FParse::Param(FCommandLine::Get(),TEXT("ValeAudit"));
    if(Audit)
    {
        // The review list is name, north, east, yaw, pitch, then walking frames.
        // Stand where collision allows, even under eaves outside map-safe zones.
        static TArray<FString> Stops;
        static int32 Samples=1;
        if(Frame==1)
        {
            bMinimap=false;
            if(FParse::Param(FCommandLine::Get(),TEXT("AuditDownpour"))) Preferences.Rain=2;
            if(FParse::Param(FCommandLine::Get(),TEXT("AuditOvercast"))) SetLighting(ESky::Overcast);
            else SetLighting(FParse::Param(FCommandLine::Get(),TEXT("AuditNight")));
            FString Route;
            if(!FParse::Value(FCommandLine::Get(),TEXT("AuditRoute="),Route)) Route=TEXT("Tools/ReviewRoute.txt");
            FFileHelper::LoadFileToStringArray(Stops,*(FPaths::ProjectDir()/Route));
            FParse::Value(FCommandLine::Get(),TEXT("AuditFrames="),Samples);
            Samples=FMath::Clamp(Samples,1,300);
        }
        static int32 Next=0, Start=15;
        if(Frame<Start) return;
        if(Next>=Stops.Num())
        {
            UE_LOG(LogTemp,Display,TEXT("VALE_AUDIT %s stops=%d"),Stops.Num() ? TEXT("DONE") : TEXT("FAIL"),Stops.Num());
            FPlatformMisc::RequestExit(false); return;
        }
        TArray<FString> Words;
        Stops[Next].ParseIntoArrayWS(Words);
        const bool Air=Words.Num()==8 && Words[7]==TEXT("air");
        if(Words.Num()!=6 && Words.Num()!=7 && !Air)
        {
            UE_LOG(LogTemp,Warning,TEXT("VALE_AUDIT FAIL row %d"),Next+1);
            ++Next; return;
        }
        int32 Walk=FCString::Atoi(*Words[5]), T=Frame-Start;
        if(T==0)
        {
            const double X=FCString::Atod(*Words[1]),Y=FCString::Atod(*Words[2]);
            const FRotator Face(FCString::Atod(*Words[4]),FCString::Atod(*Words[3]),0.);
            FHitResult Hit;
            // Some stair flights stand well above the hillside.
            const double Z=Words.Num()>=7 ? FCString::Atod(*Words[6]) : Survey::Elevation(X,Y);
            const FVector P(X*100.,Y*100.,Z*100.);
            FCollisionQueryParams Q(SCENE_QUERY_STAT(ReviewFloor),false,GetPawn());
            // An explicit aerial audit pose can reproduce a debug-camera view
            // over a ravine. Normal route checks still land on real collision.
            if(Air)
            {
                GetCharacter()->GetCharacterMovement()->SetMovementMode(MOVE_Flying);
                GetCharacter()->GetCharacterMovement()->StopMovementImmediately();
            }
            else if(GetCharacter()->GetCharacterMovement()->IsFlying())
                GetCharacter()->GetCharacterMovement()->SetMovementMode(MOVE_Falling);
            const bool CryptAudit=FParse::Param(FCommandLine::Get(),TEXT("ValeCrypt"));
            if(Air ? !FinishTravel(P,Face,CryptAudit) :
                (!GetWorld()->LineTraceSingleByChannel(Hit,P+FVector(0,0,165),P-FVector(0,0,800),ECC_Pawn,Q)
                || !FinishTravel(Hit.ImpactPoint+FVector(0,0,102),Face,CryptAudit)))
            {
                UE_LOG(LogTemp,Warning,TEXT("VALE_AUDIT blocked %s"),*Words[0]);
                ++Next; Start=Frame+1; return;
            }
        }
        if(T>=14 && T<14+Walk) GetCharacter()->AddMovementInput(FRotator(0.,GetControlRotation().Yaw,0.).Vector());
        // Hold the same view for consecutive frames to catch temporal artifacts.
        const int32 Shot=T-26-Walk;
        if(Shot>=0 && Shot<Samples)
        {
            if(Shot==0)
                UE_LOG(LogTemp,Display,TEXT("VALE_AUDIT %s %s"),*Words[0],*GetPawn()->GetActorLocation().ToString());
            const FString Suffix=Samples>1 ? FString::Printf(TEXT("_%03d.png"),Shot) : TEXT(".png");
            FScreenshotRequest::RequestScreenshot(Words[0]+Suffix,false,false);
            if(Shot+1==Samples){ ++Next; Start=Frame+3; }
        }
        return;
    }
    // Reproducible eye-level walkthrough for reviewing the four concept views.
    // Capture follows the ordinary movement component, with the HUD hidden.
    static const bool Film=FParse::Param(FCommandLine::Get(),TEXT("ValeFilm"));
    if(Film)
    {
        constexpr int Hold=36,Duration=210;
        const int I=(Frame-1)/(Hold+Duration),T=(Frame-1)%(Hold+Duration);
        static constexpr ELandmark Places[]={ELandmark::Grounds,ELandmark::Wynd,
            ELandmark::Crown,ELandmark::Overlook};
        static FRotator Start;
        if(I>=UE_ARRAY_COUNT(Places)){FPlatformMisc::RequestExit(false);return;}
        if(T==0)
        {
            bMinimap=false;
            SetLighting(I==2);
            if(!JumpToLandmark(Places[I]))
            {
                UE_LOG(LogTemp,Error,TEXT("VALE_LANDING film blocked"));
                FPlatformMisc::RequestExit(false);return;
            }
            Start=GetControlRotation();
        }
        if(T<Hold) return;
        const double U=Survey::Fade(Hold,Hold+Duration-1,T);
        constexpr double Heading[]={90.,4.4,180.,95.4};
        constexpr double Turn[]={9.,2.,-5.,13.};
        SetControlRotation(Start+FRotator((I==1?4.:1.)*(U-.5),Turn[I]*(U-.5),0.));
        GetPawn()->AddMovementInput(FRotator(0,Heading[I],0).Vector(),I==0?.10f:.32f);
        if(T%2==0)
            FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Pass%03d.png"),
                (I*Duration+T-Hold)/2),false,false);
        return;
    }
    static const bool Study=FParse::Param(FCommandLine::Get(),TEXT("ValeStudy"));
    static const bool Bench=FParse::Param(FCommandLine::Get(),TEXT("ValeBench"));
    if(Bench)
    {
        struct FPan { ELandmark Point; const TCHAR* Name; double Pitch; };
        static const FPan Pans[]={
            {ELandmark::Wynd,TEXT("HighWynd"),6.},
            {ELandmark::Grounds,TEXT("MarketBridge"),11.},
            {ELandmark::Crown,TEXT("Crown"),-17.},
            {ELandmark::Overlook,TEXT("Ledge"),3.5},
            {ELandmark::Forest,TEXT("FirWood"),2.}
        };
        const int Shot=(Frame-1)/480,Local=1+(Frame-1)%480;
        if(Shot>=UE_ARRAY_COUNT(Pans)) return;
        const auto& Target=Pans[Shot];
        static TArray<double> Times;
        static double Prev;
        if(Local==10)
        {
            Times.Reset();
            if(!JumpToLandmark(Target.Point))
            {
                UE_LOG(LogTemp,Warning,TEXT("VALE_LANDING %s blocked"),Target.Name);
                FPlatformMisc::RequestExit(false);
                return;
            }
            SetLighting(Shot==0 || Shot==2);
        }
        if(Local>=120)
        {
            const double Now=FPlatformTime::Seconds();
            if(Local>120) Times.Add((Now-Prev)*1000.);
            Prev=Now;
            SetControlRotation(FRotator(Target.Pitch,Local-120.,0.));
            if(Local==480)
            {
                double Mean=0.;
                for(double V:Times) Mean+=V/Times.Num();
                Times.Sort();
                UE_LOG(LogTemp,Display,TEXT("VALE_BENCH mean=%.2fms p95=%.2fms p99=%.2fms view=%s"),Mean,Times[341],Times[356],Target.Name);
                if(Shot+1==UE_ARRAY_COUNT(Pans))
                {
                    UE_LOG(LogTemp,Display,TEXT("VALE_BENCH PASS"));
                    FPlatformMisc::RequestExit(false);
                }
            }
        }
        return;
    }
    struct FShot
    {
        ELandmark Where;
        ESky Sky;
        const TCHAR* Name;
        FVector2D Station=FVector2D::ZeroVector;
        FRotator Look=FRotator::ZeroRotator;
    };
    static const FShot Views[]={
        {ELandmark::Grounds,ESky::Sunrise,TEXT("Market")},
        {ELandmark::Wynd,ESky::Sunrise,TEXT("Wynd")},
        {ELandmark::Crown,ESky::Sunrise,TEXT("Stair")},
        {ELandmark::Overlook,ESky::Sunrise,TEXT("Ledge")},
        {ELandmark::Grounds,ESky::Night,TEXT("Moon")},
        {ELandmark::Arch,ESky::Sunrise,TEXT("Arch")},
        {ELandmark::Wynd,ESky::Night,TEXT("Tenement")},
        {ELandmark::Crown,ESky::Night,TEXT("Crown")},
        {ELandmark::Wynd,ESky::Overcast,TEXT("WyndHaar")},
        {ELandmark::Grounds,ESky::Overcast,TEXT("MarketHaar")},
        {ELandmark::Crown,ESky::Overcast,TEXT("CrownHaar")},
        {ELandmark::Overlook,ESky::Overcast,TEXT("LedgeHaar")},
        {ELandmark::Town,ESky::Sunrise,TEXT("Close"),{-82.,154.},{14.,-11.,0.}},
        {ELandmark::Forest,ESky::Sunrise,TEXT("Forest")},
        {ELandmark::Wynd,ESky::Sunrise,TEXT("Door"),{-56.,-189.6},{1.,-80.,0.}},
        {ELandmark::Arch,ESky::Night,TEXT("ArchNight")},
        {ELandmark::Overlook,ESky::Sunrise,TEXT("Spire"),{221.,77.09},{8.,156.,0.}},
        {ELandmark::Arch,ESky::Sunrise,TEXT("Saint"),{123.,114.},{24.,90.,0.}},
        {ELandmark::Arch,ESky::Night,TEXT("Kirkyard"),{130.5,243.},{0.,44.,0.}},
        {ELandmark::Crown,ESky::Sunrise,TEXT("Gate"),{207.,-166.},{28.,-2.,0.}},
        {ELandmark::Grounds,ESky::Sunrise,TEXT("Glen"),{-334.,-185.},{11.,30.,0.}},
        {ELandmark::Grounds,ESky::Night,TEXT("Quay"),{-156.,34.73},{5.,-10.,0.}},
        {ELandmark::Wynd,ESky::Sunrise,TEXT("WyndTop"),{-26.,-188.3},{-11.,185.,0.}},
        {ELandmark::Arch,ESky::Sunrise,TEXT("Crossing"),{118.,10.},{-6.,183.,0.}},
        {ELandmark::Arch,ESky::Sunrise,TEXT("ArchRoad"),{131.,69.},{23.,83.,0.}},
        {ELandmark::Overlook,ESky::Night,TEXT("Gorge")},
        {ELandmark::Forest,ESky::Night,TEXT("Pines")},
        {ELandmark::Crown,ESky::Night,TEXT("Descent"),{289.,-114.55},{-22.,166.,0.}},
        {ELandmark::Wynd,ESky::Sunrise,TEXT("Gallery"),{-66.,-191.6},{17.,5.,0.}},
        {ELandmark::Crown,ESky::Night,TEXT("WestRidge"),{206.,-250.},{-4.,-147.,0.}},
        {ELandmark::Crown,ESky::Sunrise,TEXT("WestHills"),{206.,-250.},{-4.,-147.,0.}},
        {ELandmark::Crown,ESky::Night,TEXT("NorthPass"),{223.,-323.},{-3.,-116.,0.}},
        {ELandmark::Town,ESky::Sunrise,TEXT("CartRoad"),{-269.,-173.},{4.,-29.,0.}},
        {ELandmark::Ford,ESky::Sunrise,TEXT("Shore")},
        {ELandmark::Forest,ESky::Sunrise,TEXT("WestWood"),{249.,-370.},{-5.,134.,0.}},
        {ELandmark::Town,ESky::Sunrise,TEXT("SouthCroft"),{-291.,-261.},{-6.,113.,0.}},
        {ELandmark::Town,ESky::Sunrise,TEXT("EastFields"),{-353.,251.},{-5.,-110.,0.}},
        {ELandmark::Town,ESky::Sunrise,TEXT("WestMarket"),{-178.,-24.},{0.,-149.,0.}},
        {ELandmark::Town,ESky::Sunrise,TEXT("Well"),{-82.,154.},{3.,85.,0.}},
        {ELandmark::Town,ESky::Sunrise,TEXT("Stores"),{217.,-146.},{2.,66.,0.}},
        {ELandmark::Town,ESky::Sunrise,TEXT("Cloister"),{156.,158.},{6.,98.,0.}},
        {ELandmark::Forest,ESky::Sunrise,TEXT("WestTrack"),{-164.,-165.},{-5.,-28.,0.}},
        {ELandmark::Arch,ESky::Sunrise,TEXT("KeepBank"),{182.,-192.},{24.,23.,0.}}
    };
    if(Frame==2){ bMinimap=false; SetLighting(false); }
    const int32 Delay=Study?29:42;
    static const bool Concepts=FParse::Param(FCommandLine::Get(),TEXT("ValeConcepts"));
    const int32 Base=61+(Concepts?12:UE_ARRAY_COUNT(Views))*Delay;
    if(Frame==54)
    {
        bVisitsCheck=GetPawn()->GetActorLocation().Equals(Survey::MarketSpawn(),34.) &&
            GetControlRotation().Equals(Survey::MarketView(),.3) && GetCharacter()->GetCharacterMovement()->IsMovingOnGround();
        UE_LOG(LogTemp,Display,TEXT("BLACKTHORN_START %s"),bVisitsCheck?TEXT("PASS"):TEXT("FAIL"));
    }
    if(Frame>=61 && Frame<Base)
    {
        int32 I=(Frame-61)/Delay;
        const auto& S=Views[I];
        if((Frame-61)%Delay==0)
        {
            if(Preferences.Sky!=S.Sky) SetLighting(S.Sky);
            const bool Pin=S.Station.IsZero();
            const bool Moved=Pin ? JumpToLandmark(S.Where) : Travel(Survey::ToUV(S.Station.X,S.Station.Y));
            if(!Pin && Moved) SetControlRotation(S.Look);
            bVisitsCheck&=Moved;
            if(!Moved) UE_LOG(LogTemp,Warning,TEXT("VALE_LANDING %s blocked"),S.Name);
        }
        if((Frame-61)%Delay==Delay-3)
        {
            const bool InPlace=S.Station.IsZero() ||
                (FVector2D(GetPawn()->GetActorLocation())/Survey::WorldScale-S.Station).Size()<.65;
            const bool OK=InPlace && GetCharacter()->GetCharacterMovement()->IsMovingOnGround() && SkyIs(S.Sky);
            bVisitsCheck&=OK;
            UE_LOG(LogTemp,Display,TEXT("VALE_VIEW %s %s %s"),S.Name,OK?TEXT("PASS"):TEXT("FAIL"),*GetPawn()->GetActorLocation().ToString());
            FScreenshotRequest::RequestScreenshot(FString(S.Name)+TEXT(".png"),false,false);
        }
        return;
    }
    if(Frame==Base)
    {
        if(Concepts){FPlatformMisc::RequestExit(false);return;}
        SetLighting(false);
        bMinimap=true;
        JumpToLandmark(ELandmark::Grounds);
        UE_LOG(LogTemp,Display,TEXT("BLACKTHORN_VISITS %s"),bVisitsCheck?TEXT("PASS"):TEXT("FAIL"));
    }
    if(Frame==Base+5) SetOverlay(Roam::EOverlay::Map);
    if(Frame==Base+12) FScreenshotRequest::RequestScreenshot(TEXT("Chart.png"),false,false);
    // Click every destination through the same hit boxes used by the player.
    struct FMapVisit { FBox2D ASurveyHUD::*Label; FVector Expected; };
    static const FMapVisit Visits[]={
        {&ASurveyHUD::WyndLabel,Survey::WyndSpawn()},
        {&ASurveyHUD::HollowLabel,Survey::HollowSpawn()},
        {&ASurveyHUD::ForestLabel,Survey::ForestPin()},
        {&ASurveyHUD::GroundsLabel,Survey::MarketSpawn()},
        {&ASurveyHUD::CrownLabel,Survey::CrownSpawn()},
        {&ASurveyHUD::OverlookLabel,Survey::OverlookSpawn()},
        {&ASurveyHUD::TownLabel,Survey::TownPin()},
        {&ASurveyHUD::ArchLabel,Survey::ArchSpawn()},
        {&ASurveyHUD::OrraLabel,Orra::Pin()*Survey::WorldScale},
        {&ASurveyHUD::KeepLabel,BlackKeep::Pin()*Survey::WorldScale},
        {&ASurveyHUD::FordLabel,Survey::FordPin()}
    };
    const int32 MapFrame=Frame-Base-16;
    constexpr int32 MapDuration=UE_ARRAY_COUNT(Visits)*6;
    if(MapFrame>=0 && MapFrame<MapDuration)
    {
        if(Study){ FPlatformMisc::RequestExit(false); return; }
        const FMapVisit& Visit=Visits[MapFrame/6];
        if(MapFrame%6==0)
        {
            if(auto* HUD=Cast<ASurveyHUD>(GetHUD()))
            {
                InspectionPointer=(HUD->*Visit.Label).GetCenter();
                Press(EKeys::LeftMouseButton,true);
            }
        }
        if(MapFrame%6==2){ Press(EKeys::LeftMouseButton,false); InspectionPointer.Reset(); }
        if(MapFrame%6==4)
        {
            const bool Arrived=!IsMapOpen() && FVector::Dist2D(GetPawn()->GetActorLocation(),Visit.Expected)<15.;
            bVisitsCheck &= Arrived;
            UE_LOG(LogTemp,Display,TEXT("VALE_MAP %d %s"),MapFrame/6+1,Arrived?TEXT("PASS"):TEXT("FAIL"));
            if(MapFrame+2<MapDuration) SetOverlay(Roam::EOverlay::Map);
        }
    }
    const int32 MovementFrame=MapFrame-MapDuration;
    if(MovementFrame==0)
    {
        bool Ok=bVisitsCheck && !Travel(Survey::ToUV(245,-167)) && !Travel(Survey::ToUV(120,167)) &&
            !Travel(Survey::ToUV(35,Survey::Channel(35))) && !Travel({-.2,.1});
        for(auto XY:{FVector2D(-178,13),FVector2D(120,10),FVector2D(-82,154),FVector2D(289,160)})
            Ok &= Travel(Survey::ToUV(XY.X,XY.Y));
        UE_LOG(LogTemp,Display,TEXT("DUN_TEST %s"),Ok?TEXT("PASS"):TEXT("FAIL"));
        JumpToLandmark(ELandmark::Grounds);
    }
    if(MovementFrame==12){JumpOriginZ=GetPawn()->GetActorLocation().Z;Press(EKeys::SpaceBar,true);}
    if(MovementFrame==15)Press(EKeys::SpaceBar,false);
    if(MovementFrame>=13 && MovementFrame<=72)JumpApex=FMath::Max(JumpApex,GetPawn()->GetActorLocation().Z-JumpOriginZ);
    if(MovementFrame==74)
    {
        bJumpCheck=JumpApex>128. && JumpApex<134. && GetCharacter()->GetCharacterMovement()->IsMovingOnGround();
        UE_LOG(LogTemp,Display,TEXT("BLACKTHORN_JUMP %s %.1f cm"),bJumpCheck?TEXT("PASS"):TEXT("FAIL"),JumpApex);
        bLightingCheck=LightingIs(false);
        bWeatherCheck=Preferences.Rain==0;
    }
    // Exercise the actual key handler, including entering and leaving the map.
    if (MovementFrame>=88)
    {
        const int Test=MovementFrame-88;
        if (Test==0) { JumpToLandmark(ELandmark::Grounds); Press(EKeys::W,true); }
        if (Test==23) { Press(EKeys::W,false); Press(EKeys::M,true); }
        if (Test==26) { Press(EKeys::M,false); UE_LOG(LogTemp,Display,TEXT("DUN_INPUT map open=%d, walk=%.1f cm"),int(IsMapOpen()),GetPawn()->GetActorLocation().X+17800.); }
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
        if (Test==82 && !bSmoke) FScreenshotRequest::RequestScreenshot(TEXT("LightingCheck.png"),false,false);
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
        if (Test==123) { bLightingCheck &= SkyIs(ESky::Overcast); Press(EKeys::Enter,false); Press(EKeys::SpaceBar,true); }
        if (Test==125)
        {
            bLightingCheck &= LightingIs(false) && IsSettingsOpen() && GetCharacter()->GetCharacterMovement()->IsMovingOnGround();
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
            if(bSmoke) { FPlatformMisc::RequestExit(false); return; }
        }
        // Check walking, water re-entry and a dry bridge after map travel.
        auto* OnFoot=Cast<AWalker>(GetPawn());
        if(!OnFoot) return;
        if(Test==149)
        {
            Preferences.Rain=0;
            bMinimap=false;
            SetLighting(false);
            OnFoot->WetFootfalls=0;
            bFordCheck=JumpToLandmark(ELandmark::Ford);
        }
        // Capture alternate frames for the optional 30 fps gameplay clip.
        static const bool Record=FParse::Param(FCommandLine::Get(),TEXT("ValeWaterFilm"));
        if(Test>=152 && Test<452)
        {
            const double Down=Survey::Fade(166.,283.,Test);
            const double Feet=Survey::Fade(308.,359.,Test);
            const double LookUp=Survey::Fade(419.,451.,Test);
            SetControlRotation(FRotator(-14.-36.*Down-18.*Feet+54.*LookUp,90.-15.*Feet-35.*LookUp,0.));
            if(Record && Test%2==0)
                FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Burn%03d.png"),(Test-152)/2),false,false);
        }
        if(Test==164) Press(EKeys::W,true);
        if(Test==311) FScreenshotRequest::RequestScreenshot(TEXT("Ripples.png"),false,false);
        if(Test==343) Press(EKeys::W,false);
        if(Test==356)
        {
            UE_LOG(LogTemp,Display,TEXT("VALE_FORD strides=%d depth=%d position=%s"),
                OnFoot->WetFootfalls,int(OnFoot->InWater()),*OnFoot->GetActorLocation().ToString());
            bFordCheck &= OnFoot->WetFootfalls>=2 && OnFoot->InWater();
            OnFoot->WetFootfalls=0;
            Press(EKeys::SpaceBar,true);
        }
        if(Test==359) Press(EKeys::SpaceBar,false);
        if(Test==382) bFordCheck &= !OnFoot->InWater() && GetCharacter()->GetCharacterMovement()->IsFalling();
        if(Test==400) FScreenshotRequest::RequestScreenshot(TEXT("Splash.png"),false,false);
        if(Test==452)
        {
            UE_LOG(LogTemp,Display,TEXT("VALE_FORD return=%d"),OnFoot->WetFootfalls);
            bFordCheck &= OnFoot->WetFootfalls==1 && OnFoot->InWater() && GetCharacter()->GetCharacterMovement()->IsMovingOnGround();
            OnFoot->WetFootfalls=0;
            bFordCheck &= JumpToLandmark(ELandmark::Grounds);
        }
        if(Test==473)
        {
            bFordCheck &= OnFoot->WetFootfalls==0 && !OnFoot->InWater();
            UE_LOG(LogTemp,Display,TEXT("VALE_WATER %s"),bFordCheck?TEXT("PASS"):TEXT("FAIL"));
            FPlatformMisc::RequestExit(false);
        }
    }
}
