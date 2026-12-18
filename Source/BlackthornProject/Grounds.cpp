#include "GroundsMode.h"
#include "WyndPhysician.h"
#include "VillageWalk.h"
#include "VesperStalker.h"
#include "WyndHorse.h"
#include "Survey.h"
#include "Masonry.h"
#include "Workshop.h"
#include "Hollows.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/RectLightComponent.h"
#include "Components/SpotLightComponent.h"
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
    auto* Estate=SpawnStaticGroup(FVector::ZeroVector);
    auto* Surface=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_Moor.M_Moor"));
    auto* Sky=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_Sky.M_Sky"));
    auto* Rain=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_Rain.M_Rain"));
    auto* Leaves=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_Leaves.M_Leaves"));
    auto* Water=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_River.M_River"));
    ensure(Surface && Sky && Rain && Leaves && Water);
    RainStreaks=UMaterialInstanceDynamic::Create(Rain,Estate);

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
    Vale.Houses(WyndDoors);
    // The outfield ruins weather the same soil, but never get shop fronts,
    // laundry or the entrance logic of a habitable house.
    auto GroundPlans=Plots;
    Vale.Waysides(GroundPlans);
    Kit.Prepare();
    ValeTerrain(Estate,Surface,Water,Kit,GroundPlans);
    Vale.StreetLife();
    // Read the junction triangles before Submit transfers the mesh data.
    const bool RigCheck=FParse::Param(FCommandLine::Get(),TEXT("DunInspect")) &&
                        FParse::Param(FCommandLine::Get(),TEXT("ValeVillagers"));
    if(!RigCheck && !FParse::Param(FCommandLine::Get(),TEXT("ValeCast")))
    {
        Villagers=GetWorld()->SpawnActor<AVillageWalk>();
        if(Villagers) Villagers->SetStreet(Kit.Models,Vale.Trim);
    }
    Vale.Floor.Submit(Estate,Surface,true,false,true,true);
    Vale.Blockers.Submit(Estate,Surface,true,false,false,true);
    Vale.Trim.Submit(Estate,Surface,false);
    Wilds(Estate,Surface,Leaves,Kit,Plots);
    Hollows::Build(Estate,Kit);
    StoneMaterial=UMaterialInstanceDynamic::Create(
        LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_Inn.M_Inn")),Estate);
    check(StoneMaterial);
    // The distant massing occupies the same bays as the detailed nave.
    // Keep the west front and its passage in both views.
    ChurchShell=SpawnStaticGroup(FVector::ZeroVector);
    FWorkshop Shell;
    for(const TCHAR* Name:{TEXT("ValeOrraNave"),TEXT("ValeOrraAisles"),TEXT("ValeOrraBell"),TEXT("ValeOrraCross")})
        Shell.Models.Add(Name,Kit.Models.FindAndRemoveChecked(Name));
    Shell.Submit(ChurchShell,StoneMaterial);
    Kit.Submit(Estate,StoneMaterial);
    UWyndPhysician::Station(Estate,Kit.Models);
    AWyndHorse::Place(GetWorld(),Kit.Models);
    BuildPortal(Estate,false);
    BuildPortal(Estate,true);
    BuildHouseDoors(Estate);
    UVesperStalker::Watch(Estate);
    BuildWestCliff();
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
    Bank({257,130,101},52,13,226);
    Bank({129,-89,90},64,36,109);
    Bank({78,-174,89},77,33,246);
    Bank({-23,-188,53},28,15,215);
    Bank({-3,-182,65},41,17,135);
    Bank({-84,31,16},79,14,51);
    Bank({-151,-67,36},69,17,88);
    Bank({-251,22,27},130,24,192);
    Bank({-288,185,51},115,25,121);
    Bank({-405,-83,46},149,26,115);
    // Wind draws long, shallow tongues across the distant saddles. Keep
    // them below the summit path and leave the middle of each pass open.
    Bank({-360,310,79},147,19,102);
    Bank({-423,-304,97},173,24,127);
    Bank({38,394,113},156,28,129);
    Bank({366,237,144},109,17,146);
    Bank({352,-302,136},151,24,119);
    // A handful of peat fires are still dying down. Local sockets are the
    // mouths of the rear clay pots in ValeHouses.stack after the wall leans.
    // Reuse the mist pass so walls and roofs clip the smoke in depth.
    FRandomStream Embers(5603);
    auto Hearths=[&](FName House,V Pot)
    {
        const auto* Row=Kit.Models.Find(House);
        if(!Row) return;
        for(const FTransform& Home:*Row)
        {
            const V Mouth=Home.TransformPosition(Pot*100.)*.01;
            const bool Quay=FMath::Abs(Mouth.Y)<66. && Mouth.X< -62. && Mouth.X> -172.;
            if(Embers.FRand()>(Quay?.32f:.064f)) continue;
            Batch Hull;
            Hull.Block(Mouth+V(2.,-1.,0.),-X*5.,Y*4.,11.,
                       FColor(Embers.RandRange(118,209),0,255));
            for(auto& UV:Hull.UV) UV=FVector2D(5.,5.5);
            Hull.Submit(Estate,MistMaterial,false,false,false,false,28500.f);
        }
    };
    Hearths(TEXT("ValeHouseA"),{-7.953,.8,21.54});
    Hearths(TEXT("ValeHouseC"),{-7.900,-2.31,19.626});
    Hearths(TEXT("ValeHouseE"),{-7.476,.8,18.362});
    Hearths(TEXT("ValeHouseF"),{-4.219,-4.517,16.935});
    Hearths(TEXT("ValeHouseG"),{-4.548,-4.517,12.005});
    Hearths(TEXT("ValeHouseH"),{-4.549,4.412,12.250});
    Hearths(TEXT("ValeHouseI"),{-4.546,3.11,11.489});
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
    Sun->SetVolumetricScatteringIntensity(.71f);
    Sun->SetAtmosphereSunLight(true);
    Sun->RegisterComponent();

    Haze=Place<UExponentialHeightFogComponent>(Estate,V(0,0,7));
    Haze->SetDirectionalInscatteringExponent(9.f);
    Haze->SetFogMaxOpacity(.97f);
    Haze->SetFogCutoffDistance(410000.f);
    Haze->SetSecondFogHeightFalloff(1.85f);
    Haze->SetVolumetricFog(true);
    Haze->SetVolumetricFogDistance(26400.f);
    Haze->RegisterComponent();

    SkyLight=Place<USkyLightComponent>(Estate,V(0,0,90));
    SkyLight->SetLowerHemisphereColor(FLinearColor(.042f,.039f,.035f));
    SkyLight->RegisterComponent();

    // Long openings to the sky between the roofs. Diffuse skylight alone
    // misses these reflections when the source is above the screen.
    auto RoofGap=[&](V P,float Yaw,float Width,float Length)
    {
        auto* Gap=Place<URectLightComponent>(Estate,P);
        Gap->SetRelativeRotation(FRotator(-90.,Yaw,0.));
        Gap->SetSourceWidth(Width*100.f);
        Gap->SetSourceHeight(Length*100.f);
        Gap->SetAttenuationRadius(2080.f);
        Gap->SetCastShadows(true);
        Gap->SetShadowBias(.35f);
        Gap->SetMaxDrawDistance(4600.f);
        Gap->SetMaxDistanceFadeRange(2050.f);
        Gap->SetVolumetricScatteringIntensity(.14f);
        Gap->SetIntensityUnits(ELightUnits::Lumens);
        Gap->RegisterComponent();
        SkylightGaps.Add(Gap);
    };
    RoofGap({-55.6,-190.6,51.7},4.4f,2.75f,13.f);
    if(FParse::Param(FCommandLine::Get(),TEXT("ValeCast")))
    {
        // Soft reflection off the cooper's front at eye height. Retain the
        // directional light from the roof gap and pools from the real lamps.
        const V Window(-57.1,-189.3,42.7);
        auto* Fill=Place<URectLightComponent>(Estate,Window);
        Fill->SetRelativeRotation((V(-53.72,-190.43,41.4)-Window).Rotation());
        Fill->SetSourceWidth(350.f);
        Fill->SetSourceHeight(175.f);
        Fill->SetAttenuationRadius(665.f);
        Fill->SetCastShadows(false);
        Fill->SetVolumetricScatteringIntensity(0.f);
        Fill->SetIntensityUnits(ELightUnits::Lumens);
        Fill->SetLightColor(FLinearColor(.72f,.82f,1.f),false);
        Fill->SetIntensity(65.f);
        Fill->SetMaxDrawDistance(2300.f);
        Fill->RegisterComponent();
    }
    RoofGap({-36.,-189.,55.5},4.4f,3.8f,7.2f);
    RoofGap({-78.,155.,37.4},-15.f,4.f,11.f);
    // Skylight reflected from the forecourts rakes across the deep portals.
    // Broad sources illuminate the soffits without adding fictitious lamps.
    auto Court=[&](V P,V Target,float Span)
    {
        auto* Bounce=Place<URectLightComponent>(Estate,P);
        Bounce->SetRelativeRotation((Target-P).Rotation());
        Bounce->SetSourceWidth(Span*100.f);
        Bounce->SetSourceHeight(Span*47.f);
        Bounce->SetAttenuationRadius(3300.f);
        Bounce->SetIntensityUnits(ELightUnits::Lumens);
        Bounce->SetCastShadows(true);
        Bounce->SetVolumetricScatteringIntensity(0.f);
        Bounce->SetMaxDrawDistance(7600.f);
        Bounce->SetMaxDistanceFadeRange(3200.f);
        Bounce->RegisterComponent();
        CourtyardLight.Add(Bounce);
        return Bounce;
    };
    // Rake the iron rings and the first two wet steps as the oak swings.
    Court({119.6,134.,86.6},{123.,139.,85.85},5.4f)->ComponentTags.Add(TEXT("WestPorch"));
    Court({215.,-158.,134.},{226.,-167.,139.},10.f);
    // Small openings above the fir path. Let real branches break the light
    // across the track and occlude the lit mist beneath the crowns.
    for(const FVector2D Centre:{FVector2D(281.8,152.1),FVector2D(267.4,140.1)})
    {
        const V Ground(Centre,Understory::FloorAt(Centre.X,Centre.Y));
        const V Reach(31.,4.8,18.7);
        auto* Beam=Place<USpotLightComponent>(Estate,Ground+Reach);
        Beam->SetRelativeRotation((-Reach).Rotation());
        Beam->SetInnerConeAngle(3.5f);
        Beam->SetOuterConeAngle(10.f);
        Beam->SetAttenuationRadius(5460.f);
        Beam->SetSourceRadius(56.f);
        Beam->SetIntensityUnits(ELightUnits::Candelas);
        Beam->SetCastVolumetricShadow(true);
        Beam->SetVolumetricScatteringIntensity(9.f);
        Beam->SetMaxDrawDistance(9700.f);
        Beam->SetMaxDistanceFadeRange(3400.f);
        Beam->RegisterComponent();
        Sunbreaks.Add(Beam);
    }
    // Shielded pools near doors and landings leave a dark interval between buildings.
    Lanterns.Reserve(Lamps.Num());
    for(const V P:Lamps)
    {
        auto* Light=Place<UPointLightComponent>(Estate,P);
        Light->SetCastShadows(false);
        Light->SetVolumetricScatteringIntensity(.21f);
        Light->SetLightColor(FLinearColor(1.f,.50f,.186f),false);
        Light->SetSourceRadius(11.f);
        Light->SetAttenuationRadius(453.f);
        Light->SetMaxDrawDistance(11400.f);
        Light->SetMaxDistanceFadeRange(3600.f);
        Light->SetIntensityUnits(ELightUnits::Lumens);
        Lanterns.Add(Light);
        Light->RegisterComponent();
    }
    // Keep a pool of warm light on the turn under the gallery. Its
    // position is relative to the joist in the actual passage instance.
    if(Vale.GalleryLight)
    {
        GalleryLamp=Place<UPointLightComponent>(Estate,*Vale.GalleryLight);
        GalleryLamp->SetIntensityUnits(ELightUnits::Lumens);
        GalleryLamp->SetSourceRadius(14.f);
        GalleryLamp->SetAttenuationRadius(635.f);
        GalleryLamp->SetLightColor(FLinearColor(1.f,.507f,.208f),false);
        GalleryLamp->SetVolumetricScatteringIntensity(.34f);
        GalleryLamp->SetMaxDrawDistance(7800.f);
        GalleryLamp->SetMaxDistanceFadeRange(1800.f);
        GalleryLamp->SetCastShadows(false);
        GalleryLamp->RegisterComponent();
    }
    SetSky(CurrentSky);
    auto* Camera=Place<UPostProcessComponent>(Estate,V(0,0,0));
    Camera->bUnbound=true;
    auto& Grade=Camera->Settings;
    Grade.bOverride_ColorSaturation=true;
    Grade.ColorSaturation=FVector4(1.,1.,.91,.81);
    Grade.bOverride_ColorContrast=true;
    Grade.ColorContrast=FVector4(1.,1.,1.,1.025);
    Grade.bOverride_VignetteIntensity=true;
    Grade.VignetteIntensity=.235f;
    Grade.bOverride_BloomIntensity=true;
    Grade.BloomIntensity=.285f;
    Grade.bOverride_LensFlareIntensity=true;
    Grade.LensFlareIntensity=0;
    Grade.bOverride_AmbientOcclusionIntensity=true;
    Grade.AmbientOcclusionIntensity=1.f;
    Grade.bOverride_AmbientOcclusionRadius=true;
    Grade.AmbientOcclusionRadius=170.f;
    Grade.bOverride_AmbientOcclusionQuality=true;
    Grade.AmbientOcclusionQuality=92.f;
    Grade.bOverride_AmbientOcclusionPower=true;
    Grade.AmbientOcclusionPower=1.42f;
    Grade.bOverride_ScreenSpaceReflectionIntensity=true;
    Grade.ScreenSpaceReflectionIntensity=90.f;
    Grade.bOverride_ScreenSpaceReflectionQuality=true;
    Grade.ScreenSpaceReflectionQuality=89.f;
    Grade.bOverride_ScreenSpaceReflectionMaxRoughness=true;
    Grade.ScreenSpaceReflectionMaxRoughness=.68f;
    Camera->RegisterComponent();
    UE_LOG(LogTemp,Display,TEXT("DUN_WORLD Greywater Vale ready"));
}

void AGroundsMode::SetRain(int32 Rain)
{
    if(StoneMaterial) StoneMaterial->SetScalarParameterValue(TEXT("RainStrength"),Rain*.5f);
}

void AGroundsMode::Footfall(FVector Foot,bool Right)
{
    // Only the shallow water material reads the two most recent steps.
    // The Z test keeps a step on a landing from disturbing the street below.
    static const FName Feet[]={TEXT("StepLeft"),TEXT("StepRight")};
    if(StoneMaterial) StoneMaterial->SetVectorParameterValue(Feet[Right],
        FLinearColor(Foot.X,Foot.Y,Foot.Z,GetWorld()->GetTimeSeconds()));
}

void AGroundsMode::SetSky(Roam::ESky Sky)
{
    CurrentSky=Sky;
    const bool bNight=Sky==Roam::ESky::Night;
    const bool Grey=Sky==Roam::ESky::Overcast;
    if (!SkyMaterial || !SkyLight || !Sun || !Haze) return;
    if(HouseDoor) LightWynd();
    if(Nave) { LightChurch(); ChurchDepth=-1.f; }
    LightKeep();

    // The sun clears the High Arch when seen from Market Bridge. Use one
    // direction for its disc, the lit banks of mist and cast shadows.
    const FVector ToLight=(Grey?FVector(.54,.30,.79):
                           bNight?FVector(-.807,.359,.469):FVector(.959,.12,.256)).GetSafeNormal();
    const FLinearColor Direction(ToLight.X,ToLight.Y,ToLight.Z,0.f);
    for(UMaterialInstanceDynamic* Material:{SkyMaterial.Get(),MistMaterial.Get()})
    {
        Material->SetVectorParameterValue(TEXT("ToLight"),Direction);
    }
    for(UMaterialInstanceDynamic* Material:{SkyMaterial.Get(),MistMaterial.Get(),RainStreaks.Get(),StoneMaterial.Get()})
    {
        Material->SetScalarParameterValue(TEXT("Moonlight"),bNight?1.f:0.f);
        Material->SetScalarParameterValue(TEXT("Overcast"),Grey?1.f:0.f);
    }
    // Keep a narrow reflection between the roofs to pick out the wet
    // stairs at night. Let the lamps carry the light below the eaves.
    for(URectLightComponent* Gap:SkylightGaps)
    {
        Gap->SetIntensity(Grey?965.f:bNight?174.f:1050.f);
        Gap->SetLightColor(Grey?FLinearColor(.81f,.91f,1.f):
                           bNight?FLinearColor(.55f,.75f,1.f):FLinearColor(1.f,.84f,.61f),false);
    }
    for(URectLightComponent* Bounce:CourtyardLight)
    {
        // The porch source is much closer to the wood than the keep's
        // court bounce. Keep the rings readable without bleaching the oak.
        const bool Porch=Bounce->ComponentHasTag(TEXT("WestPorch"));
        Bounce->SetIntensity(bNight?135.f:Porch?(Grey?280.f:185.f):(Grey?1810.f:1160.f));
        Bounce->SetLightColor(Grey?FLinearColor(.77f,.87f,.96f):
                              bNight?FLinearColor(.56f,.72f,1.f):FLinearColor(1.f,.76f,.53f),false);
    }
    for(USpotLightComponent* Beam:Sunbreaks)
    {
        Beam->SetIntensity(Grey?5500.f:bNight?1870.f:18400.f);
        Beam->SetLightColor(Grey?FLinearColor(.78f,.86f,.93f):
                            bNight?FLinearColor(.38f,.61f,1.f):FLinearColor(1.f,.57f,.22f),false);
    }
    FRandomStream Brightness(753);
    if(GalleryLamp) GalleryLamp->SetIntensity(bNight?211.f:Grey?142.f:92.f);
    for(UPointLightComponent* Lamp:Lanterns)
        Lamp->SetIntensity(Brightness.FRandRange(.51f,1.38f)*(Grey?78.f:bNight?103.f:39.f));
    Sun->SetWorldRotation((-ToLight).Rotation());
    Sun->SetLightSourceAngle(Grey?9.f:bNight?2.65f:2.3f);
    Sun->SetIntensity(Grey?1.12f:bNight?.96f:4.35f);
    Sun->SetLightColor(Grey?FLinearColor(1.f,.98f,.92f):
                       bNight?FLinearColor(.55f,.76f,1.f):FLinearColor(1.f,.60f,.19f),false);
    // The sunlit horizon fills much of the capture. Cool the indirect
    // light so walls facing away from the sunrise retain their slate tones.
    SkyLight->SetLightColor(Grey?FLinearColor(.89f,.95f,1.f):
                            bNight?FLinearColor(.97f,1.f,1.f):FLinearColor(.61f,.82f,1.f));
    SkyLight->SetIntensity(Grey?1.12f:bNight?3.04f:2.26f);

    // Ground mist hugs the banks while a thinner veil softens the skyline.
    Haze->SetRelativeLocation(FVector(0,0,7400.));
    Haze->SetSecondFogDensity(Grey?.031f:bNight?.015f:.022f);
    Haze->SetSecondFogHeightOffset(-5920.f);
    Haze->SetVolumetricFogAlbedo(Grey?FColor(210,220,225):bNight?FColor(189,209,222):FColor(236,222,193));
    Haze->SetVolumetricFogScatteringDistribution(bNight?.25f:.24f);
    Haze->SetVolumetricFogExtinctionScale(bNight?.63f:.56f);
    SetBoundaryMist(Mist);
    Haze->SetFogInscatteringColor(Grey?FLinearColor(.176f,.218f,.241f):
                                 bNight?FLinearColor(.016f,.029f,.046f):FLinearColor(.187f,.169f,.141f));
    Haze->SetDirectionalInscatteringColor(Grey?FLinearColor(.26f,.27f,.27f):
                                         bNight?FLinearColor(.023f,.033f,.061f):FLinearColor(.44f,.254f,.058f));
    SkyLight->RecaptureSky();
    if(HollowDepth>0.f)
    {
        const float Depth=HollowDepth;
        HollowDepth=0.f;
        SetHollowLight(Depth);
    }
    UE_LOG(LogTemp,Display,TEXT("BLACKTHORN_SKY %s"),Grey?TEXT("Overcast"):bNight?TEXT("Night"):TEXT("Sunrise"));
}

// The outdoor sky capture otherwise fills every sealed chamber. Use the
// surveyed cut to ease out of the daylight, including after fast travel.
void AGroundsMode::SetHollowLight(float Depth)
{
    if(HollowDepth==Depth || !SkyLight || !Sun || !Haze) return;
    HollowDepth=Depth;
    const bool Grey=CurrentSky==Roam::ESky::Overcast,Night=CurrentSky==Roam::ESky::Night;
    const FLinearColor Sky=Grey?FLinearColor(.89f,.95f,1.f):
        Night?FLinearColor(.97f,1.f,1.f):FLinearColor(.61f,.82f,1.f);
    SkyLight->SetLightColor(FMath::Lerp(Sky,FLinearColor(.48f,.76f,1.f),Depth));
    SkyLight->SetIntensity((Grey?1.12f:Night?3.04f:2.26f)*FMath::Lerp(1.f,Night?.48f:.31f,Depth));
    Sun->SetIntensity((Grey?1.12f:Night?.96f:4.35f)*(1.f-Depth));
    Haze->SetVolumetricFogDistance(FMath::Lerp(26400.f,6900.f,Depth));
    Haze->SetVolumetricFogExtinctionScale(FMath::Lerp(Night?.63f:.56f,1.27f,Depth));
}

void AGroundsMode::SetBoundaryMist(float Amount)
{
    Mist=Amount;
    if(!Haze) return;
    // Lift the bank up the hills before the close veil reaches the camera.
    Haze->SetFogHeightFalloff(FMath::Lerp(.024f,.004f,Mist));
    const float Density=CurrentSky==Roam::ESky::Overcast?.036f:CurrentSky==Roam::ESky::Night?.020f:.0265f;
    Haze->SetFogDensity(FMath::Lerp(Density,.34f,Mist*Mist));
    Haze->SetStartDistance(700.f*(1.f-Mist));
}
