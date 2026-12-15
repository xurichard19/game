#include "GroundsMode.h"
#include "Survey.h"
#include "Masonry.h"
#include "Workshop.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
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
    constexpr int Sides=12;
    V Ring[Sides];
    for(int I=0;I<Sides;++I)
    {
        const double A=I*(2.*UE_DOUBLE_PI/Sides);
        Ring[I]=V(255.*FMath::Cos(A),475.*FMath::Sin(A),-870.);
    }
    for(const TCHAR* Name:{TEXT("ValeCragA"),TEXT("ValeCragB"),TEXT("ValeCragC")})
    if(const auto* Formation=Kit.Models.Find(FName(Name)))
    for(const FTransform& M:*Formation)
    {
        const V Centre=M.GetLocation()*.01;
        const double Gap=Survey::RoadDistance(Centre.X,Centre.Y);
        if(Gap<3.)continue;
        const V Rise=M.TransformVector(V(0.,0.,1650.))*.01;
        const V First=M.TransformPosition(Ring[0])*.01;
        V A=First;
        for(int I=1;I<=Sides;++I)
        {
            const V B=I==Sides ? First : M.TransformPosition(Ring[I])*.01;
            Vale.Blockers.Quad(A,B,B+Rise,A+Rise,Stone);
            if(I>1 && I<Sides) Vale.Blockers.Triangle(First+Rise,A+Rise,B+Rise,Stone,0);
            A=B;
        }
    }
    Vale.Floor.Submit(Estate,Surface,true,false,true,true);
    Vale.Blockers.Submit(Estate,Surface,true,false,false,true);
    Vale.Trim.Submit(Estate,Surface,false);
    Wilds(Estate,Surface,Leaves,Kit,Plots);
    Kit.Submit(Estate);
    UE_LOG(LogTemp,Display,TEXT("VALE_LOAD %.3f seconds including asset loads"),FPlatformTime::Seconds()-Began);
    // Sculpted banks occupy the hollows below the skyline. Back faces give
    // each pixel one ray exit, including when walking inside the cloud.
    auto* Haar=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_Haar.M_Haar"));
    check(Haar);
    MistMaterial=UMaterialInstanceDynamic::Create(Haar,Estate);
    auto Bank=[&](V Hub,int Radius,int Depth,uint8 Density)
    {
        Batch Hull;
        Hull.Block(Hub-Z*Depth,-X*Radius,Y*Radius,2.*Depth,FColor(Density,0,0));
        for(auto& Pair:Hull.UV) Pair=FVector2D(Radius,Depth);
        Hull.Submit(Estate,MistMaterial,false,false,false,false,89000.f);
    };
    Bank({149,97,104},80,61,212);
    Bank({120,163,108},72,58,192);
    Bank({215,47,77},74,35,195);
    Bank({154,192,161},55,65,86);
    Bank({66,13,33},69,27,96);
    Bank({129,-89,90},64,36,109);
    Bank({92,-177,88},81,29,225);
    Bank({-111,35,21},79,16,35);
    Bank({-151,-67,36},69,17,76);
    Bank({-261,25,27},109,19,94);
    Bank({-288,185,51},115,25,86);
    Bank({-405,-83,46},149,26,115);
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
    Sun->SetShadowBias(.26f);
    Sun->ContactShadowLength=.033f;
    Sun->ShadowSharpen=.14f;
    Sun->SetVolumetricScatteringIntensity(.62f);
    Sun->SetAtmosphereSunLight(true);
    Sun->RegisterComponent();

    Haze=Place<UExponentialHeightFogComponent>(Estate,V(0,0,7));
    Haze->SetDirectionalInscatteringExponent(9.f);
    Haze->SetFogMaxOpacity(.97f);
    Haze->SetFogCutoffDistance(410000.f);
    Haze->SetSecondFogHeightFalloff(1.85f);
    Haze->SetVolumetricFog(true);
    Haze->SetVolumetricFogDistance(26800.f);
    Haze->SetVolumetricFogAlbedo(FColor(205,215,227));
    Haze->RegisterComponent();

    SkyLight=Place<USkyLightComponent>(Estate,V(0,0,90));
    SkyLight->SetLightColor(FLinearColor(.84f,.91f,1.f));
    SkyLight->SetLowerHemisphereColor(FLinearColor(.022f,.023f,.024f));
    SkyLight->RegisterComponent();

    // Short-range lamps put warmth on nearby masonry without washing out the silhouette.
    Lanterns.Reserve(Lamps.Num());
    for(const V P:Lamps)
    {
        auto* Light=Place<UPointLightComponent>(Estate,P);
        Light->SetCastShadows(false);
        Light->SetVolumetricScatteringIntensity(.12f);
        Light->SetLightColor(FLinearColor(1.f,.531f,.221f),false);
        Light->SetSourceRadius(12.f);
        Light->SetAttenuationRadius(513.f);
        Light->SetMaxDrawDistance(11400.f);
        Light->SetMaxDistanceFadeRange(3600.f);
        Light->SetIntensityUnits(ELightUnits::Lumens);
        Lanterns.Add(Light);
        Light->RegisterComponent();
    }
    SetNight(bMoonlit);
    auto* Camera=Place<UPostProcessComponent>(Estate,V(0,0,0));
    Camera->bUnbound=true;
    auto& Grade=Camera->Settings;
    Grade.bOverride_ColorSaturation=true;
    Grade.ColorSaturation=FVector4(.97,1.,.99,.71);
    Grade.bOverride_ColorContrast=true;
    Grade.ColorContrast=FVector4(1.,1.,1.,1.044);
    Grade.bOverride_VignetteIntensity=true;
    Grade.VignetteIntensity=.27f;
    Grade.bOverride_BloomIntensity=true;
    Grade.BloomIntensity=.31f;
    Grade.bOverride_LensFlareIntensity=true;
    Grade.LensFlareIntensity=0;
    Grade.bOverride_AmbientOcclusionIntensity=true;
    Grade.AmbientOcclusionIntensity=1.f;
    Grade.bOverride_AmbientOcclusionRadius=true;
    Grade.AmbientOcclusionRadius=170.f;
    Grade.bOverride_AmbientOcclusionQuality=true;
    Grade.AmbientOcclusionQuality=92.f;
    Grade.bOverride_AmbientOcclusionPower=true;
    Grade.AmbientOcclusionPower=1.67f;
    Grade.bOverride_ScreenSpaceReflectionIntensity=true;
    Grade.ScreenSpaceReflectionIntensity=90.f;
    Grade.bOverride_ScreenSpaceReflectionQuality=true;
    Grade.ScreenSpaceReflectionQuality=89.f;
    Grade.bOverride_ScreenSpaceReflectionMaxRoughness=true;
    Grade.ScreenSpaceReflectionMaxRoughness=.68f;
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
    MistMaterial->SetScalarParameterValue(TEXT("Moonlight"),bNight?1.f:0.f);
    FRandomStream Brightness(753);
    for(UPointLightComponent* Lamp:Lanterns)
        Lamp->SetIntensity(Brightness.FRandRange(.68f,1.31f)*(bNight?165.f:47.f));
    Sun->SetWorldRotation((bNight?FVector(.807,-.359,-.469):FVector(-.934,-.218,-.281)).Rotation());
    Sun->SetLightSourceAngle(bNight?2.8f:5.6f);
    Sun->SetIntensity(bNight?1.7f:2.71f);
    Sun->SetLightColor(bNight?FLinearColor(.54f,.73f,.89f):FLinearColor(1.f,.90f,.76f),false);
    SkyLight->SetIntensity(bNight?2.4f:1.49f);

    // Ground mist hugs the banks while a thinner veil softens the skyline.
    Haze->SetRelativeLocation(FVector(0,0,7400.));
    Haze->SetSecondFogDensity(bNight?.015f:.022f);
    Haze->SetSecondFogHeightOffset(-5920.f);
    Haze->SetVolumetricFogScatteringDistribution(bNight?.23f:.24f);
    Haze->SetVolumetricFogExtinctionScale(bNight?.64f:.81f);
    SetBoundaryMist(Mist);
    Haze->SetFogInscatteringColor(bNight?FLinearColor(.055f,.075f,.094f):FLinearColor(.244f,.268f,.274f));
    Haze->SetDirectionalInscatteringColor(bNight?FLinearColor(.056f,.071f,.093f):FLinearColor(.24f,.224f,.198f));
    SkyLight->RecaptureSky();
    UE_LOG(LogTemp,Display,TEXT("BLACKTHORN_SKY %s"),bNight?TEXT("Night"):TEXT("Sunrise"));
}

void AGroundsMode::SetBoundaryMist(float Amount)
{
    Mist=Amount;
    if(!Haze) return;
    // Lift the bank up the hills before the close veil reaches the camera.
    Haze->SetFogHeightFalloff(FMath::Lerp(.024f,.004f,Mist));
    Haze->SetFogDensity(FMath::Lerp(bMoonlit?.020f:.0265f,.34f,Mist*Mist));
    Haze->SetStartDistance(700.f*(1.f-Mist));
}
