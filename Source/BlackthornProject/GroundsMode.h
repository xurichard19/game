#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "Survey.h"
#include "GroundsMode.generated.h"

class UMaterialInstanceDynamic;

UCLASS()
class AGroundsMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    AGroundsMode();
    virtual void StartPlay() override;
    void SetNight(bool bNight);
    void SetBoundaryMist(float Amount);
    bool IsNight() const { return bMoonlit; }
    UMaterialInstanceDynamic* RainMaterial() const { return GlassMaterial; }
    const TArray<Survey::FTownPlot>& TownPlots() const { return Plots; }
private:
    TArray<Survey::FTownPlot> Plots;
    void BuildWorld();
    bool bMoonlit = false;
    float Mist = 0.f;
    UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> SkyMaterial;
    UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> GlassMaterial;
    UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> MistMaterial;
    UPROPERTY() TArray<TObjectPtr<class UPointLightComponent>> Lanterns;
    UPROPERTY() TArray<TObjectPtr<class URectLightComponent>> SkylightGaps;
    UPROPERTY() TArray<TObjectPtr<class URectLightComponent>> CourtyardLight;
    UPROPERTY() TArray<TObjectPtr<class USpotLightComponent>> Sunbreaks;
    UPROPERTY() TObjectPtr<class UDirectionalLightComponent> Sun;
    UPROPERTY() TObjectPtr<class UExponentialHeightFogComponent> Haze;
    UPROPERTY() TObjectPtr<class USkyLightComponent> SkyLight;
};
