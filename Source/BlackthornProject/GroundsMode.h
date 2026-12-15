#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "Survey.h"
#include "Controls.h"
#include "Orra.h"
#include "WyndRooms.h"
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
    void Footfall(FVector Foot,bool Right);
    void SetBoundaryMist(float Amount);
    void SetRoom(EOrraRoom Room);
    EOrraRoom GetRoom() const { return Room; }
    const TArray<FWyndDoor>& WyndHomes() const { return WyndDoors; }
    const FWyndDoor* OccupiedHome() const { return HouseDoor; }
    bool OpenHouse(const FWyndDoor& Door);
    Roam::ESky GetSky() const { return CurrentSky; }
    UMaterialInstanceDynamic* RainMaterial() const { return RainStreaks; }
    const TArray<Survey::FTownPlot>& TownPlots() const { return Plots; }
private:
    EOrraRoom Room=EOrraRoom::Outside;
    UPROPERTY() TObjectPtr<AActor> Interior;
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> ChurchMaterial;
    void LightChurch();
    TArray<FWyndDoor> WyndDoors;
    const FWyndDoor* HouseDoor=nullptr;
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> HouseMaterial;
    void LightWynd();
    TArray<Survey::FTownPlot> Plots;
    void BuildWorld();
    Roam::ESky CurrentSky = Roam::ESky::Sunrise;
    UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> StoneMaterial;
    float Mist = 0.f;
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
