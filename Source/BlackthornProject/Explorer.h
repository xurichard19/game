#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/HUD.h"
#include "Controls.h"
#include "HoofSounds.h"
#include "Orra.h"
#include "Explorer.generated.h"

class USoundWaveProcedural;
class UCameraComponent;
class UWyndSidearm;
class AWyndHorse;

UCLASS()
class AWalker : public ACharacter
{
    GENERATED_BODY()
public:
    AWalker();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    virtual void Landed(const FHitResult& Hit) override;
    virtual void CalcCamera(float Dt, FMinimalViewInfo& ViewInfo) override;
    void TakeUppercut();
    bool InWater() const;
    void StirPool(FVector Point,FVector Velocity);
    void ClearWater();
    void TryStartSlide();
    bool ContinueSlide(float Dt,bool CancelPressed);
    void EndSlide();
    bool IsSliding() const { return SlideSpeedScale>0.; }
    float FootstepGain() const;
    void Hoofbeat(FVector Point,float Strength,bool Front);
    void StartGateSound();
    UCameraComponent* Eyes() const { return View; }
    UWyndSidearm* HeldItem() const { return Sidearm; }
    bool CollectSidearm(int32 Slot);
    int32 WetFootfalls = 0;
private:
    UPROPERTY() TObjectPtr<UCameraComponent> View;
    UPROPERTY() TObjectPtr<UWyndSidearm> Sidearm;
    UPROPERTY() TObjectPtr<USoundWaveProcedural> Wind;
    UPROPERTY() TObjectPtr<class UProceduralMeshComponent> RainMesh;
    TArray<FVector> RainSeeds, RainVertices;
    FVector LastRoofProbe = FVector::ZeroVector;
    float LandingAge = 1.f, LandingDrop = 0.f;
    float UppercutAge=1.f;
    float Gait = 0.f, EyeDrop = 0.f;
    double SlideTime = 0., SlideSpeedScale = 0.;
    float WalkBraking = 0.f, WalkFrictionFactor = 0.f;
    bool bStoneStep = false;
    FHoofSounds Hooves;
    int32 LastRain = 0;
    float RainVolume = 0.f, Shelter = 0.f;
    bool bUnderCover = false;
    void UpdateRain(int32 Rain);
    FRandomStream Breeze{941};
    TArray<int16> GateAudio;
    int32 GateSample=0;
    double AudioTime = 0, StepFraction = 0;
    TSharedPtr<struct FRiverWake> Wave;
    void UpdateRiver(float Dt,int32 Rain);
    float Spray = 0.f, Current = 0.f, Bubble = 0.f, Rush = 0.f;
    float Low = 0, High = 0, Impact = 0;
    TArray<float> CaveTail;
    int32 CaveWrite=0;
};

UCLASS()
class ARoamController : public APlayerController
{
    GENERATED_BODY()
public:
    virtual void PlayerTick(float DeltaTime) override;
    virtual void BeginPlay() override;
    float BoundaryMist() const { return Veil; }
    bool IsMapOpen() const { return Overlay == Roam::EOverlay::Map; }
    bool IsSettingsOpen() const { return Overlay == Roam::EOverlay::Settings; }
    bool IsMinimapVisible() const { return bMinimap; }
    EOrraRoom Room() const;
    const TCHAR* DoorPrompt() const;
    const TCHAR* InteractionPrompt() const;
    bool Riding() const { return Ride.IsValid(); }
    bool HorsePosition(FVector& Position) const;
    void ReinMotion(FVector& Offset,FRotator& Tilt) const;
    bool RiderCamera(FMinimalViewInfo& View) const;
    int32 PickupSlot() const;
    const Roam::FControls& Controls() const { return Preferences; }
    Roam::EItem Selection() const { return Focused; }
    double RejectedUntil = -1;
    bool Travel(FVector2D UV);
private:
    friend class AWyndHorse;
    TWeakObjectPtr<AWyndHorse> StreetHorse;
    TSharedPtr<struct FRideState> Ride;
    FVector SeatFrom=FVector::ZeroVector;
    FRotator LookFrom=FRotator::ZeroRotator;
    double SeatChange=-10.;
    void ReadLook();
    bool CanMount() const;
    void MountHorse(AWalker& Walker);
    void RideInput(AWalker& Walker,float Dt);
    void LeaveHorse(AWalker& Walker,bool Travelled=false);
    bool TravelWithHorse(AWalker& Walker,const FVector& Goal,const FRotator& Facing);
    void InspectRide();
    void InspectRideRoads(AWyndHorse& Bay);
    Roam::EOverlay Overlay = Roam::EOverlay::None;
    Roam::FControls Preferences;
    Roam::EItem Focused = Roam::EItem::Sensitivity;
    bool bMinimap = true;
    bool bDragging = false, bSkipLook = false;
    bool bCrouchCancel = false;
    FVector2D LastPointer = FVector2D::ZeroVector;
    float Veil = 0.f, ReturnTime = 0.f;
    void UpdateBoundary(float Dt);
    void FindReturnPath();
    void SetOverlay(Roam::EOverlay Next);
    bool FinishTravel(const FVector& Goal, const FRotator& Facing, bool KeepView=false);
    bool TakeDoor();
    const struct FWyndDoor* FacingHome() const;
    bool CrossThreshold(const struct FWyndDoor& Door);
    void InspectWynd();
    void InspectCellar(int Tick);
    void FilmWynd(const struct FWyndDoor& Door,int Tick);
    void InspectSidearm(const struct FWyndDoor& Door,int Tick);
    void InspectPrimary(const struct FWyndDoor& Door,int Tick);
    void InspectEcho(const struct FWyndDoor& Door,int Tick);
    bool bWyndReview=false;
    bool FacingWestDoor() const;
    bool FacingGate() const;
    bool bGateClosing=false;
    float GateReturn=0.f;
    bool bKeepReview=false;
    void InspectKeep();
    void InspectHollows();
    void InspectRegent();
    void InspectChurch();
    void InspectFigures();
    UPROPERTY() TObjectPtr<class AVillageWalk> VillagePreview;
    void VisitHorse();
    void InspectHorse();
    void InspectWyndHorse();
    bool bChurchReview=false;
    enum class ELandmark : uint8 { Overlook, Grounds, Crown, Forest, Town, Wynd, Arch, Ford, Hollows };
    bool JumpToLandmark(ELandmark Destination);
    void TickSettings(float Dt);
    FString ControlsIni;
    void LoadControls();
    void SetLighting(Roam::ESky Sky);
    void SetLighting(bool Night) { SetLighting(Night ? Roam::ESky::Night : Roam::ESky::Sunrise); }
    void CycleSky();
    void SaveControls() const;
    TOptional<FVector2D> InspectionPointer;
    bool bSettingsCheck = false, bDragCheck = false, bReloadCheck = false;
    bool bLightingCheck = false, bWeatherCheck = false;
    bool bInspect = false;
    bool bSmoke = false;
    bool bFordCheck = false, bJumpCheck = false, bVisitsCheck = false;
    double JumpOriginZ = 0., JumpApex = 0.;
    int32 InspectionFrame = 0;
    void Press(const FKey& Key,bool bDown);
    TSharedPtr<struct FValeWalk> WalkCheck;
    bool CheckWalk(int32 Frame);
    void Inspect();
    void CheckRoaming(int32 Frame);
};

UCLASS()
class ASurveyHUD : public AHUD
{
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
    FVector2D ChartOrigin;
    float ChartSize = 0;
    FBox2D OverlookLabel{ForceInit};
    FBox2D GroundsLabel{ForceInit};
    FBox2D CrownLabel{ForceInit};
    FBox2D ForestLabel{ForceInit};
    FBox2D TownLabel{ForceInit};
    FBox2D ArchLabel{ForceInit};
    FBox2D FordLabel{ForceInit};
    FBox2D HollowLabel{ForceInit};
    FBox2D OrraLabel{ForceInit};
    FBox2D KeepLabel{ForceInit};
    FBox2D WyndLabel{ForceInit};
private:
    UPROPERTY() TObjectPtr<UTexture2D> Relief;
    UPROPERTY() TObjectPtr<UTexture2D> Cloud;
    UPROPERTY() TObjectPtr<UTexture2D> ShotGlow;
    void DrawMist(float Weight, Roam::ESky Sky);
    void CreateRelief();
    void DrawSettings(const ARoamController& PC);
    void DrawShot(const UWyndSidearm& Item,float FocalLength);
    void DrawSidearm(const UWyndSidearm& Item);
};
