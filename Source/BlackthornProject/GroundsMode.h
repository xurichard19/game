#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "Survey.h"
#include "Controls.h"
#include "Orra.h"
#include "WyndRooms.h"
#include "WyndInventory.h"
#include "KeepDraft.h"
#include "GroundsMode.generated.h"

class UMaterialInstanceDynamic;

UCLASS()
class AGroundsMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    AGroundsMode();
    virtual void StartPlay() override;
    void SetSky(Roam::ESky Sky);
    void SetRain(int32 Rain);
    void SetHollowLight(float Depth);
    void Footfall(FVector Foot,bool Right);
    void SetBoundaryMist(float Amount);
    void SetRoom(EOrraRoom Room);
    void SwingGate(float Seconds);
    void OpenChurch(bool Crypt);
    void UpdateChurch(FVector Point,double Dt);
    bool ChurchOpen(bool Crypt=false) const { return Crypt?Tomb!=nullptr:Nave!=nullptr; }
    void UpdateKeep(FVector Position);
    void PrepareInteriors(FVector Position);
    EOrraRoom GetRoom() const { return Room; }
    const TArray<FWyndDoor>& WyndHomes() const { return WyndDoors; }
    const FWyndDoor* OccupiedHome() const { return HouseDoor; }
    bool OpenHouse(const FWyndDoor& Door);
    void UpdateHouse(FVector WorldPoint,double Dt);
    void ReleaseHouse();
    void ShutRipperDoor(double Travel);
    bool RipperDoorShut() const { return HouseLatch==EHouseLatch::Shut; }
    void OpenRipperExit();
    AActor* WyndInterior() const { return HouseDoor?Interior.Get():nullptr; }
    class UStaticMeshComponent* WyndLeaf() const;
    int32 RackItemAt(FVector Eye,FVector Look) const;
    class UStaticMeshComponent* ClaimRackItem(int32 Slot,TWeakObjectPtr<UStaticMeshComponent>& Returned);
    Roam::ESky GetSky() const { return CurrentSky; }
    UMaterialInstanceDynamic* RainMaterial() const { return RainStreaks; }
    const TArray<Survey::FTownPlot>& TownPlots() const { return Plots; }
    UPROPERTY() TObjectPtr<class AVillageWalk> Villagers;
private:
    EOrraRoom Room=EOrraRoom::Outside;
    UPROPERTY() TObjectPtr<AActor> Interior;
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> ChurchMaterial;
    UPROPERTY() TObjectPtr<AActor> Nave;
    UPROPERTY() TObjectPtr<AActor> Tomb;
    UPROPERTY() TObjectPtr<AActor> ChurchShell;
    UPROPERTY() TArray<TObjectPtr<class UStaticMeshComponent>> WestLeaves;
    UPROPERTY() TArray<TObjectPtr<class UStaticMeshComponent>> CryptLeaves;
    float WestSwing=0.f,CryptSwing=0.f;
    bool bClosingWest=false;
    float ChurchDepth=0.f;
    bool bBelowChurch=false;
    void BuildCryptDoor();
    void SwingChurch(bool Crypt,float Seconds);
    void ReleaseChurch();
    void LightChurch();
    void BuildPortal(AActor* Estate,bool Keep);
    static void PanelCollision(UStaticMeshComponent* Oak,FVector Centre,FVector Extent);
    void BuildWestCliff();
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> YardFinish;
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> GuardSkin;
    UPROPERTY() TObjectPtr<AActor> CliffWatch;
    UPROPERTY() TObjectPtr<AActor> PosternView;
    TSharedPtr<struct FStreamableHandle> WatchAssets;
    TSharedPtr<struct FStreamableHandle> FordAssets;
    UPROPERTY() TObjectPtr<AActor> FordMage;
    void PostExecutioner();
    void BuildKeep(bool Preparing=false);
    void ReleaseKeep();
    static TSharedPtr<struct FStreamableHandle> StreamRoom(TArray<FSoftObjectPath>&& Paths);
    void LightKeep();
    UPROPERTY() TArray<TObjectPtr<AActor>> KeepBays;
    void PrepareWynd(FVector Where);
    TSharedPtr<struct FStreamableHandle> KeepAssets, ChurchAssets, CryptAssets;
    UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> KeepMaterials;
    UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> KeepStandards;
    FKeepDraft CourtDraft;
    UPROPERTY() TArray<TObjectPtr<class UStaticMeshComponent>> GateLeaves;
    UPROPERTY() TObjectPtr<class UPointLightComponent> GateLight;
    TArray<FWyndDoor> WyndDoors;
    TSharedPtr<struct FStreamableHandle> WyndAssets,CloseAssets;
    const FWyndDoor* HouseDoor=nullptr;
    void BuildHouseDoors(AActor* Estate);
    UPROPERTY() TArray<TObjectPtr<class UStaticMeshComponent>> HouseLeaves;
    float HouseSwing=0.f;
    bool bHouseClosing=false;
    enum class EHouseLatch : uint8 { Free, Shut, Outward };
    EHouseLatch HouseLatch=EHouseLatch::Free;
    TArray<TWeakObjectPtr<class UStaticMeshComponent>> DisplayItems;
    TMap<Wynd::EItem,int32> EmptyBrackets;
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> HouseMaterial;
    void LightWynd();
    TArray<Survey::FTownPlot> Plots;
    AActor* SpawnStaticGroup(FVector Origin,FRotator Rotation=FRotator::ZeroRotator,FVector Scale=FVector::OneVector);
    void BuildWorld();
    Roam::ESky CurrentSky = Roam::ESky::Sunrise;
    UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> StoneMaterial;
    float Mist = 0.f;
    float HollowDepth = 0.f;
    UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> SkyMaterial;
    UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> RainStreaks;
    UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> MistMaterial;
    UPROPERTY() TArray<TObjectPtr<class UPointLightComponent>> Lanterns;
    UPROPERTY() TObjectPtr<class UPointLightComponent> GalleryLamp;
    UPROPERTY() TArray<TObjectPtr<class URectLightComponent>> SkylightGaps;
    UPROPERTY() TArray<TObjectPtr<class URectLightComponent>> CourtyardLight;
    UPROPERTY() TArray<TObjectPtr<class USpotLightComponent>> Sunbreaks;
    UPROPERTY() TObjectPtr<class UDirectionalLightComponent> Sun;
    UPROPERTY() TObjectPtr<class UExponentialHeightFogComponent> Haze;
    UPROPERTY() TObjectPtr<class USkyLightComponent> SkyLight;
};
