#include "GroundsMode.h"
#include "Survey.h"
#include "Masonry.h"
#include "Workshop.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/LocalFogVolumeComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/PostProcessComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/World.h"
#if WITH_EDITOR
#include "ShaderCompiler.h"
#endif

namespace
{
    template<class T> T* Place(AActor* Owner,FVector P)
    {
        auto* C=NewObject<T>(Owner);
        C->SetMobility(EComponentMobility::Movable);
        C->SetupAttachment(Owner->GetRootComponent());
        C->SetRelativeLocation(P*100.);
        return C;
    }
}

void AGroundsMode::BuildWorld()
{
    using namespace Masonry;
    auto* Estate=GetWorld()->SpawnActor<AActor>();
    auto* Root=NewObject<USceneComponent>(Estate);
    Root->SetMobility(EComponentMobility::Static);
    Estate->SetRootComponent(Root);
    Root->RegisterComponent();
    auto* Surface=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_Moor.M_Moor"));
    auto* Sky=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_Sky.M_Sky"));
    auto* Lit=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_Glass.M_Glass"));
    auto* Leaves=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_Leaves.M_Leaves"));
    ensure(Surface && Sky && Lit && Leaves);
    GlassMaterial=UMaterialInstanceDynamic::Create(Lit,Estate);

    Batch Dome;
    Dome.Box(V(0,0,-4000),9000,9000,8500,FColor::White);
    SkyMaterial=UMaterialInstanceDynamic::Create(Sky,Estate);
    Dome.Submit(Estate,SkyMaterial,false,false);
    FWorkshop Kit;
    Landscape(Estate,Surface,Leaves,Kit);
    Staircase(Estate,Surface,Leaves);
    Batch Solid,Detail,Glow;
    Castle(Solid,Detail,Glow,Kit);
    Batch CrownGuard;
    Citadel(Solid,Detail,Glow,CrownGuard);
    CrownGuard.Submit(Estate,Surface,true,false,false,true);
    const V RavenScale(.62,.62,.62);
    for(double Row:{12.5,25.5}) Kit.Add(TEXT("Watchman"),V(161.4,Row,180.56),180.,RavenScale);
    for(double Row:{172.5,185.5}) Kit.Add(TEXT("Watchman"),V(Row,1.4,180.56),-90.,RavenScale);
    Solid.Submit(Estate,Surface,true);
    Detail.Submit(Estate,Surface,false);
    Glow.Submit(Estate,GlassMaterial,false,false);
    TArray<V> Lamps;
    Burgh(Solid,Detail,Glow,Lamps,Plots,Kit);
    HighWynd(Estate,Surface,GlassMaterial,Kit,Plots);
    Kit.Submit(Estate);
    // Haze catches the lower battlements, leaving the spires in clear air.
    for(V P:{V(61.,-58.,43.),V(26.,-109.,38.),V(101.,-9.,46.)})
    {
        auto* Bank=Place<ULocalFogVolumeComponent>(Estate,P);
        Bank->SetRelativeScale3D(V(14.));
        Bank->SetRadialFogExtinction(.023f);
        Bank->SetHeightFogExtinction(0.f);
        Bank->SetFogAlbedo(FLinearColor(.43f,.55f,.73f));
        Bank->RegisterComponent();
    }
    Solid.Submit(Estate,Surface,true);
    Detail.Submit(Estate,Surface,false);
    Glow.Submit(Estate,GlassMaterial,false,false);
#if WITH_EDITOR
    // Late-loaded foliage would otherwise draw opaque cards on a cold cache.
    // Leave PIE responsive and only wait during standalone game startup.
    if (!GIsEditor && FApp::CanEverRender() && GShaderCompilingManager)
    {
        UMaterialInterface::SubmitRemainingJobsForWorld(GetWorld());
        GShaderCompilingManager->FinishAllCompilation();
    }
#endif

    Sun=Place<UDirectionalLightComponent>(Estate,V(0,0,100));
    Sun->SetDynamicShadowDistanceMovableLight(29000);
    Sun->SetDynamicShadowCascades(4);
    Sun->SetCascadeDistributionExponent(2.45f);
    Sun->SetCascadeTransitionFraction(.27f);
    Sun->SetShadowBias(.3f);
    Sun->ContactShadowLength=.033f;
    Sun->SetLightSourceAngle(2.8f);
    Sun->SetVolumetricScatteringIntensity(.78f);
    Sun->SetAtmosphereSunLight(true);
    Sun->RegisterComponent();

    Haze=Place<UExponentialHeightFogComponent>(Estate,V(0,0,7));
    Haze->SetFogHeightFalloff(.34f);
    Haze->SetDirectionalInscatteringExponent(9.f);
    Haze->SetFogMaxOpacity(.97f);
    Haze->SetStartDistance(700);
    Haze->SetFogCutoffDistance(410000.f);
    Haze->SetSecondFogDensity(.056f);
    Haze->SetSecondFogHeightOffset(-780.f);
    Haze->SetSecondFogHeightFalloff(1.85f);
    Haze->SetVolumetricFog(true);
    Haze->SetVolumetricFogDistance(17800.f);
    Haze->SetVolumetricFogExtinctionScale(.88f);
    Haze->SetVolumetricFogScatteringDistribution(.49f);
    Haze->SetVolumetricFogAlbedo(FColor(205,215,227));
    Haze->RegisterComponent();

    SkyLight=Place<USkyLightComponent>(Estate,V(0,0,90));
    SkyLight->SetLightColor(FLinearColor(.84f,.91f,1.f));
    SkyLight->SetLowerHemisphereColor(FLinearColor(.022f,.023f,.024f));
    SkyLight->RegisterComponent();
    SetNight(bMoonlit);

    // Short-range lamps put warmth on nearby masonry without washing out the silhouette.
    auto Lamp=[Estate](V Position,float Intensity,float Range)
    {
        auto* Light=Place<UPointLightComponent>(Estate,Position);
        Light->SetIntensity(Intensity);
        Light->SetAttenuationRadius(Range);
        Light->SetVolumetricScatteringIntensity(.45f);
        Light->SetSourceRadius(19.f);
        Light->SetSourceLength(36.f);
        Light->SetCastShadows(false);
        Light->SetLightColor(FLinearColor(1.f,.49f,.18f),false);
        Light->RegisterComponent();
    };
    // Beyond the castle, light alternating stretches of street. The visible lanterns
    // live in one emissive mesh, with no shadow maps or fog injection per lantern.
    FRandomStream Brightness(753);
    for (int32 I=0;I<Lamps.Num();I++)
    {
        const V P=Lamps[I];
        const bool Local=FVector::DistSquared2D(P,Survey::CloseOrigin)<49.*49. &&
            FMath::Abs((P-Survey::CloseOrigin)|Survey::Across)<4.2;
        if (!Local && (P.Y< -495. || P.X< -320. || P.X>285. || I%3==2)) continue;
        auto* Light=Place<UPointLightComponent>(Estate,P);
        Light->SetCastShadows(false);
        Light->SetVolumetricScatteringIntensity(Local?.13f:0.f);
        Light->SetLightColor(Local?FLinearColor(1.f,.52f,.196f):FLinearColor(1.f,.392f,.085f),false);
        Light->SetSourceRadius(Local?21.f:63.f);
        Light->SetAttenuationRadius(Local?569.f:1480.f);
        Light->SetMaxDrawDistance(Local?9800.f:68000.f);
        Light->SetMaxDistanceFadeRange(Local?3200.f:18000.f);
        Light->SetIntensityUnits(ELightUnits::Lumens);
        Light->SetIntensity(Local?144.f+54.f*FMath::Cos(P.Y*1.3):Brightness.FRandRange(1950.f,4250.f));
        Light->RegisterComponent();
    }
    for(double North:{165.55,192.45}) for(double East:{7.72,30.28})
        Lamp(V(North,East,181.35),2850.f,740.f);
    for(double Side:{-1.,1.})
    {
        for(double XPos:{-101.,-48.,-9.,24.,32.})
            Lamp(V(XPos,Side*5.4,2.45),3950.f,795.f);
        Lamp(V(34.4,Side*2.9,2.8),2250.f,675.f);
    }
    auto* Camera=Place<UPostProcessComponent>(Estate,V(0,0,0));
    Camera->bUnbound=true;
    auto& Grade=Camera->Settings;
    Grade.bOverride_ColorSaturation=true;
    Grade.ColorSaturation=FVector4(.99,.98,.96,.76);
    Grade.bOverride_ColorContrast=true;
    Grade.ColorContrast=FVector4(1.,1.,1.,1.066);
    Grade.bOverride_VignetteIntensity=true;
    Grade.VignetteIntensity=.27f;
    Grade.bOverride_BloomIntensity=true;
    Grade.BloomIntensity=1.03f;
    Grade.bOverride_LensFlareIntensity=true;
    Grade.LensFlareIntensity=0;
    Grade.bOverride_AmbientOcclusionIntensity=true;
    Grade.AmbientOcclusionIntensity=1.f;
    Grade.bOverride_AmbientOcclusionRadius=true;
    Grade.AmbientOcclusionRadius=130.f;
    Grade.bOverride_AmbientOcclusionPower=true;
    Grade.AmbientOcclusionPower=2.05f;
    Grade.bOverride_ScreenSpaceReflectionIntensity=true;
    Grade.ScreenSpaceReflectionIntensity=80.f;
    Camera->RegisterComponent();
    UE_LOG(LogTemp,Display,TEXT("DUN_WORLD Castle grounds ready"));
}

void AGroundsMode::SetNight(bool bNight)
{
    bMoonlit=bNight;
    if (!SkyMaterial || !SkyLight || !Sun || !Haze) return;

    // The virtual light travels towards the terrain. The visible discs in M_Sky
    // use the opposite vectors, so silhouettes and reflections line up with them.
    SkyMaterial->SetScalarParameterValue(TEXT("Moonlight"),bNight?1.f:0.f);
    GlassMaterial->SetScalarParameterValue(TEXT("Moonlight"),bNight?1.f:0.f);
    Sun->SetWorldRotation((bNight?FVector(.517,.828,-.208):FVector(.535,.845,-.113)).Rotation());
    Sun->SetLightSourceAngle(bNight?2.8f:5.6f);
    Sun->SetIntensity(bNight?1.14f:2.95f);
    Sun->SetLightColor(bNight?FLinearColor(.52f,.69f,.98f):FLinearColor(1.f,.639f,.34f),false);
    SkyLight->SetIntensity(bNight?3.35f:1.7f);

    // Ground mist hugs the banks while a thinner veil softens the skyline.
    Haze->SetRelativeLocation(FVector(0,0,1800.));
    Haze->SetFogHeightFalloff(.167f);
    Haze->SetSecondFogDensity(bNight?.025f:.044f);
    Haze->SetSecondFogHeightOffset(-980.f);
    Haze->SetVolumetricFogDistance(34000);
    Haze->SetVolumetricFogScatteringDistribution(bNight?.21f:.41f);
    Haze->SetVolumetricFogExtinctionScale(bNight?.91f:1.06f);
    Haze->SetFogDensity(bNight?.0255f:.032f);
    Haze->SetFogInscatteringColor(bNight?FLinearColor(.053f,.076f,.104f):FLinearColor(.173f,.17f,.164f));
    Haze->SetDirectionalInscatteringColor(bNight?FLinearColor(.056f,.071f,.093f):FLinearColor(.31f,.18f,.083f));
    SkyLight->RecaptureSky();
    UE_LOG(LogTemp,Display,TEXT("BLACKTHORN_SKY %s"),bNight?TEXT("Night"):TEXT("Sunrise"));
}
