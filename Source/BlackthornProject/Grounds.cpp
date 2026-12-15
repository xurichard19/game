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
    auto* Water=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_River.M_River"));
    ensure(Surface && Sky && Lit && Leaves && Water);
    GlassMaterial=UMaterialInstanceDynamic::Create(Lit,Estate);

    Batch Dome;
    Dome.Box(V(0,0,-4000),9000,9000,8500,FColor::White);
    SkyMaterial=UMaterialInstanceDynamic::Create(Sky,Estate);
    Dome.Submit(Estate,SkyMaterial,false,false);
    FWorkshop Kit;
    const double Began=FPlatformTime::Seconds();
    TArray<V> Lamps;
    FVale Vale{Kit,Plots,Lamps,{},{},{}};
    Vale.Streets();
    Vale.Crossings();
    Vale.Landmarks();
    Vale.Houses();
    ValeTerrain(Estate,Surface,Water,Kit,Plots);
    Vale.StreetLife();
    // The sculpted crags have a common eight-by-fourteen metre footprint.
    // Give the solid core an elliptical collision hull. Small flakes and
    // projecting ledges stay clear of the walker's capsule.
    for(const TCHAR* Name:{TEXT("ValeCragA"),TEXT("ValeCragB"),TEXT("ValeCragC")})
    if(const auto* Formation=Kit.Models.Find(FName(Name)))
    for(const FTransform& M:*Formation)
    {
        const V Centre=M.GetLocation()*.01;
        const double Gap=Survey::RoadDistance(Centre.X,Centre.Y);
        if(Gap<3.)continue;
        auto Layer=[&M](int I,double H)
        {
            const double A=I*(UE_DOUBLE_PI/6.);
            return M.TransformPosition(V(2.55*FMath::Cos(A),4.75*FMath::Sin(A),H)*100.)*.01;
        };
        for(int I=0;I<12;++I)
        {
            const V A=Layer(I,-8.7),B=Layer(I+1,-8.7),C=Layer(I+1,7.8),D=Layer(I,7.8);
            Vale.Blockers.Quad(A,B,C,D,Stone);
            if(I>0 && I<11) Vale.Blockers.Triangle(Layer(0,7.8),D,C,Stone,0);
        }
    }
    Vale.Floor.Submit(Estate,Surface,true,false,true,true);
    Vale.Blockers.Submit(Estate,Surface,true,false,false,true);
    Vale.Trim.Submit(Estate,Surface,false);
    Wilds(Estate,Surface,Leaves,Kit,Plots);
    Kit.Submit(Estate);
    UE_LOG(LogTemp,Display,TEXT("VALE_LOAD %.3f seconds including asset loads"),FPlatformTime::Seconds()-Began);
    // Cool, low banks of mist follow the watercourse below the two bridges.
    for(V P:{V(-37.,14.,8.),V(73.,3.,28.),V(215.,52.,56.),V(162.,-65.,87.),V(167.,127.,93.),V(169.,55.,84.),V(225.,132.,100.),V(289.,166.,98.),V(78.,-134.,79.)})
    {
        auto* Bank=Place<ULocalFogVolumeComponent>(Estate,P);
        Bank->SetRelativeScale3D(P.Y>100.?V(13.,11.,7.):V(18.,16.,7.));
        Bank->SetRadialFogExtinction(P.Y>100.?1.62f:.34f);
        Bank->SetHeightFogExtinction(0.f);
        Bank->SetFogAlbedo(FLinearColor(.51f,.59f,.63f));
        Bank->RegisterComponent();
    }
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
    Sun->SetDynamicShadowDistanceMovableLight(32800);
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
    FRandomStream Brightness(753);
    for(const V P:Lamps)
    {
        auto* Light=Place<UPointLightComponent>(Estate,P);
        Light->SetCastShadows(false);
        Light->SetVolumetricScatteringIntensity(.12f);
        Light->SetLightColor(FLinearColor(1.f,.456f,.164f),false);
        Light->SetSourceRadius(18.f);
        Light->SetAttenuationRadius(593.f);
        Light->SetMaxDrawDistance(11400.f);
        Light->SetMaxDistanceFadeRange(3600.f);
        Light->SetIntensityUnits(ELightUnits::Lumens);
        Light->SetIntensity(Brightness.FRandRange(130.f,268.f));
        Light->RegisterComponent();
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
    Grade.BloomIntensity=.71f;
    Grade.bOverride_LensFlareIntensity=true;
    Grade.LensFlareIntensity=0;
    Grade.bOverride_AmbientOcclusionIntensity=true;
    Grade.AmbientOcclusionIntensity=1.f;
    Grade.bOverride_AmbientOcclusionRadius=true;
    Grade.AmbientOcclusionRadius=130.f;
    Grade.bOverride_AmbientOcclusionPower=true;
    Grade.AmbientOcclusionPower=2.05f;
    Grade.bOverride_ScreenSpaceReflectionIntensity=true;
    Grade.ScreenSpaceReflectionIntensity=90.f;
    Grade.bOverride_ScreenSpaceReflectionQuality=true;
    Grade.ScreenSpaceReflectionQuality=78.f;
    Camera->RegisterComponent();
    UE_LOG(LogTemp,Display,TEXT("DUN_WORLD Greywater Vale ready"));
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
    Sun->SetIntensity(bNight?1.14f:2.12f);
    Sun->SetLightColor(bNight?FLinearColor(.52f,.69f,.98f):FLinearColor(1.f,.83f,.686f),false);
    SkyLight->SetIntensity(bNight?2.75f:1.36f);

    // Ground mist hugs the banks while a thinner veil softens the skyline.
    Haze->SetRelativeLocation(FVector(0,0,4400.));
    Haze->SetSecondFogDensity(bNight?.016f:.034f);
    Haze->SetSecondFogHeightOffset(-2920.f);
    Haze->SetVolumetricFogDistance(26800);
    Haze->SetVolumetricFogScatteringDistribution(bNight?.21f:.41f);
    Haze->SetVolumetricFogExtinctionScale(bNight?.77f:.98f);
    SetBoundaryMist(Mist);
    Haze->SetFogInscatteringColor(bNight?FLinearColor(.049f,.075f,.118f):FLinearColor(.194f,.23f,.275f));
    Haze->SetDirectionalInscatteringColor(bNight?FLinearColor(.056f,.071f,.093f):FLinearColor(.24f,.224f,.198f));
    SkyLight->RecaptureSky();
    UE_LOG(LogTemp,Display,TEXT("BLACKTHORN_SKY %s"),bNight?TEXT("Night"):TEXT("Sunrise"));
}

void AGroundsMode::SetBoundaryMist(float Amount)
{
    Mist=Amount;
    if(!Haze) return;
    // Lift the bank up the hills before the close veil reaches the camera.
    Haze->SetFogHeightFalloff(FMath::Lerp(.042f,.004f,Mist));
    Haze->SetFogDensity(FMath::Lerp(bMoonlit?.0265f:.035f,.34f,Mist*Mist));
    Haze->SetStartDistance(700.f*(1.f-Mist));
}
