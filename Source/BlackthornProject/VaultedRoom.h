#pragma once
#include "Workshop.h"
#include "Survey.h"
#include "Components/BoxComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/RectLightComponent.h"
#include "Components/SpotLightComponent.h"

// Shared construction rules for the church and the keep. Positions are in
// local metres. Light output is in lumens and collision is independent of art.
struct FVaultedRoom
{
    using V=FVector;
    using Colour=FLinearColor;
    inline static const Colour Wax{1.f,.55f,.26f};
    inline static const Colour Pale{.39f,.51f,.68f};

    AActor* Owner;
    Masonry::FWorkshop Kit;
    explicit FVaultedRoom(AActor* InOwner):Owner(InOwner){}

    template<class T> T* Part(V Position)
    {
        auto* Item=NewObject<T>(Owner);
        Item->SetupAttachment(Owner->GetRootComponent());
        Item->SetRelativeLocation(Position*Survey::WorldScale);
        return Item;
    }

    void Block(V Centre,V Size,FRotator Facing=FRotator::ZeroRotator)
    {
        auto* Body=Part<UBoxComponent>(Centre);
        Body->SetMobility(EComponentMobility::Static);
        Body->SetRelativeRotation(Facing);
        Body->InitBoxExtent(Size*(.5*Survey::WorldScale));
        Body->SetCanEverAffectNavigation(false);
        Body->SetGenerateOverlapEvents(false);
        Body->SetCollisionProfileName(TEXT("BlockAll"));
        Body->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        Body->RegisterComponent();
    }

    template<class T> T* Emitter(V P,Colour Tint,float Flux,float Radius)
    {
        auto* L=Part<T>(P);
        L->SetMobility(EComponentMobility::Movable);
        L->SetIntensityUnits(ELightUnits::Lumens);
        L->SetAttenuationRadius(Radius*100.f);
        L->SetIntensity(Flux);
        L->SetLightColor(Tint,false);
        L->SetCastShadows(false);
        L->SetVolumetricScatteringIntensity(.19f);
        return L;
    }

    UPointLightComponent* Flame(V P,float Lumens=48.f,float Radius=3.8f,Colour ColourOfLight=Wax)
    {
        auto* Lamp=Emitter<UPointLightComponent>(P,ColourOfLight,Lumens,Radius);
        Lamp->SetSourceRadius(12.f);
        // Keep the high altar visible from the far end of the nave.
        Lamp->SetMaxDrawDistance(P.X>=52.?7200.f:5100.f);
        Lamp->SetMaxDistanceFadeRange(1050.f);
        Lamp->RegisterComponent();
        return Lamp;
    }

    void Window(V P,V At,float Width,float Height,Colour Tint,float Flux,float Radius)
    {
        auto* L=Emitter<URectLightComponent>(P,Tint,Flux,Radius);
        L->SetRelativeRotation((At-P).Rotation());
        L->SetSourceWidth(100.f*Width);
        L->SetSourceHeight(100.f*Height);
        if(Tint==Pale) L->ComponentTags.Add(TEXT("Daylight"));
        L->RegisterComponent();
    }

    void Shaft(V P,V At,float Flux,float Cone,Colour Tint)
    {
        auto* L=Emitter<USpotLightComponent>(P,Tint,Flux,(At-P).Size()+9.);
        L->SetRelativeRotation((At-P).Rotation());
        L->SetInnerConeAngle(Cone*.35f);
        L->SetOuterConeAngle(Cone);
        L->SetCastShadows(true);
        L->SetCastVolumetricShadow(true);
        L->SetSourceRadius(32.f);
        L->SetVolumetricScatteringIntensity(4.f);
        if(Tint==Pale) L->ComponentTags.Add(TEXT("Daylight"));
        L->RegisterComponent();
    }
};
