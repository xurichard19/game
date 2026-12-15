#include "Orra.h"
#include "Explorer.h"
#include "GroundsMode.h"
#include "Workshop.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/RectLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace
{
    using V=FVector;
    using Colour=FLinearColor;
    const Colour Wax(1.f,.55f,.26f);
    const Colour Pale(.39f,.51f,.68f);
    const Colour Verdigris(.235f,.61f,.57f);

    // Build this room only when crossing its threshold. The exterior never
    // loads its mesh packages, sets up its lights or submits its draw calls.
    struct FChurch
    {
        AActor* Owner;
        Masonry::FWorkshop Kit;
        explicit FChurch(AActor* InOwner):Owner(InOwner){}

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

        void Flame(V P,float Lumens=48.f,float Radius=3.8f,Colour ColourOfLight=Wax)
        {
            auto* Lamp=Emitter<UPointLightComponent>(P,ColourOfLight,Lumens,Radius);
            Lamp->SetSourceRadius(12.f);
            // Keep the high altar visible from the far end of the nave.
            Lamp->SetMaxDrawDistance(P.X>=52.?7200.f:5100.f);
            Lamp->SetMaxDistanceFadeRange(1050.f);
            Lamp->RegisterComponent();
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

        void Paving(int Bays)
        {
            Block({4.*Bays,0.,-.19},{8.*Bays,30.,.38});
            for(int I=0;I<Bays;++I)
            for(int J=0;J<5;++J)
            {
                const bool Flip=(I+J)%2!=0;
                Kit.Add(TEXT("ValeOrraFlags"),{8.*(I+Flip),6.*(J+Flip)-15.,0.},Flip?180.:0.);
            }
        }

        void Nave()
        {
            Paving(8);
            Kit.Add(TEXT("ValeOrraEast"),V::ZeroVector);
            Kit.Add(TEXT("ValeOrraNarthex"),V::ZeroVector);
            Kit.Add(TEXT("ValeOrraCryptDoor"),V::ZeroVector);
            Block({.02,0.,7.},{1.3,30.,15.});
            Block({64.,0.,7.},{1.7,30.,15.});
            for(double S:{-1.,1.})
            {
                Block({32.,15.*S,7.},{64.,1.4,15.});
                for(int I=0;I<=8;++I)
                {
                    const double X=8.*I;
                    Kit.Add(TEXT("ValeOrraPier"),{X,7.*S,0.});
                    if(I>0 && I<8) Block({X,7.*S,5.},{1.79,1.79,10.});
                    if(I==8) continue;
                    const V Foot(X+(S<0.?8.:0.),0.,0.);
                    Kit.Add(TEXT("ValeOrraArcade"),Foot,S<0.?180.:0.);
                    Kit.Add(TEXT("ValeOrraAisle"),Foot,S<0.?180.:0.);
                    if(S>0.) Kit.Add(TEXT("ValeOrraVault"),Foot);
                    // Shafts and plinths projecting from the outer walls.
                    if(I) Block({X,14.16*S,4.},{1.32,1.12,8.});
                }

                for(double X:{10.5,12.,13.5,15.,18.5,20.,21.5,23.,26.5,28.,29.5,31.,34.5,36.,37.5})
                {
                    Kit.Add(TEXT("ValeOrraPew"),{X,4.4*S,0.});
                    Block({X,4.4*S,.6},{.81,2.55,1.2});
                }
                for(double X:{8.,24.,40.,56.})
                {
                    const int I=int(X-8.)/16;
                    Kit.Add((I+int(S<0.))%2?TEXT("ValeOrraBannerA"):TEXT("ValeOrraBannerB"),
                            {X,7.*S,0.},S<0.?180.:0.);
                }
                for(double X:{12.,28.,44.,50.})
                {
                    Kit.Add(TEXT("ValeOrraCenser"),{X,4.05*S,0.});
                    Flame({X,4.05*S,6.62},148.f,6.6f);
                }
                for(double X:{8.,24.,40.,48.})
                {
                    Kit.Add(TEXT("ValeOrraVotive"),{X,5.1*S,0.});
                    Block({X,5.1*S,.48},{.73,.73,.96});
                    Flame({X,5.02*S,1.14},64.f,4.5f);
                }
                for(double X:{52.,55.9})
                {
                    Kit.Add(TEXT("ValeOrraPricket"),{X,3.62*S,0.});
                    Block({X,3.62*S,1.1},{.57,.57,2.2});
                    Flame({X,3.62*S,2.51},132.f,6.f);
                }
                Flame({53.61,1.7*S,2.03},72.f,5.f);
            }
            for(double X:{16.,32.,48.}) Kit.Add(TEXT("ValeOrraSwag"),{X,0.,0.});
            Kit.Add(TEXT("ValeOrraAltar"),{54.,0.,0.});
            Kit.Add(TEXT("ValeOrraReredos"),{58.,0.,0.});
            Kit.Add(TEXT("ValeOrraReliquary"),{54.,0.,0.});
            Block({54.,0.,.62},{1.55,5.38,1.24});
            Block({58.,0.,4.},{1.37,10.4,8.});
            Flame({56.65,0.,3.55},181.f,7.f);
            Window({3.1,0.,5.4},{0.,0.,1.6},2.9f,4.6f,Wax,111.f,7.f);
            Flame({44.,13.4,2.32},145.f,6.5f,Verdigris);
            for(int I=0;I<5;++I) Kit.Add(TEXT("ValeOrraBorder"),{I*8.,0.,0.});
            for(int I=1;I<10;++I) Kit.Add(TEXT("ValeOrraRunner"),{I*4.,0.,0.});
            Kit.Add(TEXT("ValeOrraCompass"),{44.,0.,0.});
            Kit.Add(TEXT("ValeOrraRunner"),{48.,0.,0.});
            Kit.Add(TEXT("ValeOrraBorder"),{48.,0.,0.});

            for(double X:{4.,20.,36.,52.})
            {
                Window({X,13.9,6.7},{X,6.,1.},2.3f,5.f,Pale,345.f,14.f);
                Window({X+8.,-13.9,6.7},{X+8.,-6.,1.},2.3f,5.f,Pale,474.f,14.f);
                Window({X,6.1,21.6},{X,-6.,10.},3.f,6.f,Pale,1450.f,26.f);
                Window({X+8.,-6.1,21.6},{X+8.,6.,10.},3.f,6.f,Pale,1850.f,26.f);
            }
            Window({62.,0.,18.},{45.,0.,2.},9.f,10.f,Pale,3550.f,35.f);
            Window({2.,0.,12.},{18.,0.,1.},5.f,6.f,Pale,1130.f,20.f);
            for(double X:{12.,28.,44.}) Shaft({X+1.93,-5.87,20.5},{X+2.21,7.82,0.},1100.f,8.f,Pale);
            Shaft({50.,-3.8,12.8},{54.,0.,1.},440.f,16.f,{1.f,.72f,.45f});
        }

        void Tomb()
        {
            Paving(5);
            for(auto* Name:{TEXT("ValeOrraCrypt"),TEXT("ValeOrraCryptStair"),TEXT("ValeOrraShrine"),TEXT("ValeOrraVotives")})
                Kit.Add(Name,V::ZeroVector);
            // A continuous ramp through the centres of the ninety nosings.
            // Offset its box along the ramp normal so the landings are flush.
            const V Normal=V(.5,0.,1.).GetSafeNormal();
            Block(V(-17.,0.,7.5)-Normal*.25,{FMath::Sqrt(1125.),5.,.5},{-26.565051,0.,0.});
            Block({-34.,0.,14.8},{4.,5.,.4});
            Block({-1.,0.,-.2},{2.,5.,.4});
            Block({-36.,0.,17.},{.78,5.,6.});
            Block({39.6,0.,4.},{2.3,28.,10.});
            Block({26.,0.,3.9},{6.23,4.53,8.});
            Kit.Add(TEXT("ValeOrraCompass"),{26.,0.,0.},0.,{1.65,1.65,1.});
            for(double S:{-1.,1.})
            {
                Block({-18.,S*2.6,8.},{36.,1.1,26.});
                Block({-.12,S*8.,5.},{.85,12.,12.});
                Block({20.,S*13.,6.},{40.,2.54,14.});
                for(double X:{8.,16.,24.,32.}) Block({X,7.*S,4.},{1.71,1.71,8.});
                for(double X:{-33.5,-28.,-22.,-16.,-10.,-4.})
                    Flame({X,1.91*S,Orra::Stair(X)+1.7},47.f,5.25f);
                for(double X:{4.,20.,36.}) Flame({X,11.65*S,1.62},65.f,5.4f);
                for(double X:{23.55,28.45}) Flame({X,1.8*S,1.51},75.f,5.f);
                Flame({38.47,S*2.3,1.62},73.f,4.6f);
            }
            Window({-33.,0.,17.9},{-36.,0.,16.},2.f,2.f,Wax,41.f,5.8f);
            for(double X:{-30.,-18.,-6.})
                Window({X,0.,Orra::Stair(X)+3.9},{X-2.,0.,Orra::Stair(X)+.7},2.4f,2.f,Pale,86.f,8.7f);
            Shaft({24.,-.9,13.6},{26.,0.,1.6},495.f,17.f,{.44f,.62f,.70f});
            Window({38.5,0.,8.45},{18.,0.,.82},4.f,5.f,Verdigris,948.f,31.f);
            Window({2.,0.,8.},{20.,0.,0.},3.f,4.f,Pale,372.f,22.f);
            Window({19.,-9.,6.8},{19.,4.,1.},4.f,6.f,Pale,581.f,24.f);
            Window({11.,10.,7.},{14.,-3.,2.},4.f,6.f,Pale,442.f,23.f);
            Flame({26.,0.,2.3},56.f,6.f,Verdigris);
        }
    };
}

void AGroundsMode::SetRoom(EOrraRoom Next)
{
    if(Next==Room) return;
    const double Began=FPlatformTime::Seconds();
    if(Interior)
    {
        Interior->Destroy();
        Interior=nullptr;
        ChurchMaterial=nullptr;
        HouseMaterial=nullptr;
        HouseDoor=nullptr;
    }
    Room=Next;
    const bool Outside=Next==EOrraRoom::Outside;
    Sun->SetVisibility(Outside);
    SkyLight->SetVisibility(Outside);
    if(Outside)
    {
        Haze->SetVolumetricFogDistance(26400.f);
        SetSky(CurrentSky);
        return;
    }
    Interior=GetWorld()->SpawnActor<AActor>();
    auto* Root=NewObject<USceneComponent>(Interior);
    Root->SetMobility(EComponentMobility::Static);
    Interior->SetRootComponent(Root);
    const FVector Base=Orra::Origin(Next);
    Root->SetWorldLocation(Base*Survey::WorldScale);
    Root->RegisterComponent();

    auto* Material=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_Orra.M_Orra"));
    ChurchMaterial=UMaterialInstanceDynamic::Create(Material,Interior);
    const bool Tomb=Room==EOrraRoom::Tomb;
    ChurchMaterial->SetVectorParameterValue(TEXT("Origin"),FLinearColor(Base.X,Base.Y,Base.Z,Tomb?1.f:0.f));
    FChurch Church(Interior);
    if(Tomb) Church.Tomb();
    else Church.Nave();
    Church.Kit.Prepare();
    Church.Kit.Submit(Interior,ChurchMaterial);
#if WITH_EDITOR
    // A freshly imported material may still be compiling on first use.
    // Keep the door closed until the stone and glass shaders are ready.
    if(!Material->IsComplete()) Material->EnsureIsComplete();
#endif
    LightChurch();
    UE_LOG(LogTemp,Display,TEXT("ORRA_LOAD %s %.1f ms"),Tomb?TEXT("tomb"):TEXT("nave"),
           1000.*(FPlatformTime::Seconds()-Began));
}

void AGroundsMode::LightChurch()
{
    const bool Tomb=Room==EOrraRoom::Tomb;
    const bool Dark=CurrentSky==Roam::ESky::Night;
    const float Day=Dark?0.f:CurrentSky==Roam::ESky::Overcast?.52f:1.f;
    ChurchMaterial->SetScalarParameterValue(TEXT("Daylight"),Day);
    Haze->SetRelativeLocation(FVector(0.,0.,Orra::Origin(Room).Z*Survey::WorldScale));
    Haze->SetSecondFogDensity(0.f);
    Haze->SetFogHeightFalloff(.18f);
    Haze->SetFogDensity(Tomb?.117f:.087f);
    Haze->SetStartDistance(0.f);
    Haze->SetVolumetricFogDistance(8400.f);
    Haze->SetFogInscatteringColor(Tomb?FLinearColor(.012f,.021f,.025f):FLinearColor(.026f,.043f,.071f));
    Haze->SetVolumetricFogAlbedo(FColor(189,204,217));
    Haze->SetVolumetricFogScatteringDistribution(.28f);
    Haze->SetVolumetricFogExtinctionScale(.85f);
    // The crypt has no windows. In the nave, dim only the borrowed
    // daylight. The lamps and the votives retain their warmth.
    if(Tomb) return;
    TInlineComponentArray<ULightComponent*> Lights(Interior);
    for(auto* L:Lights)
    {
        if(!L->ComponentHasTag(TEXT("Daylight"))) continue;
        L->SetLightColor(FLinearColor(.215f,.33f,.535f)*(.275f+.725f*Day),true);
    }
}

EOrraRoom ARoamController::Room() const
{
    const auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
    return Mode?Mode->GetRoom():EOrraRoom::Outside;
}

const TCHAR* ARoamController::DoorPrompt() const
{
    if(!GetCharacter() || !GetCharacter()->GetCharacterMovement()->IsMovingOnGround()) return nullptr;
    const auto Here=Room();
    if(Here==EOrraRoom::Wynd || Here==EOrraRoom::Outside)
    {
        if(const auto* Door=FacingHome())
            return Here==EOrraRoom::Wynd?TEXT("Return to High Wynd"):Door->Prompt();
        if(Here==EOrraRoom::Wynd) return nullptr;
    }
    const FVector P=GetPawn()->GetActorLocation()/Survey::WorldScale-Orra::Origin(Here);
    const FVector Forward=FRotator(0.,GetControlRotation().Yaw,0.).Vector();
    if(Here==EOrraRoom::Outside)
    {
        if(P.Y>134.7 && P.Y<139.1 && FMath::Abs(P.X-123.)<2.91 &&
           P.Z>82.7 && P.Z<86. && Forward.Y>.45) return TEXT("Enter St Orra's");
    }
    else if(Here==EOrraRoom::Nave)
    {
        if(P.X<3.6 && FMath::Abs(P.Y)<2.32 && Forward.X<-.45) return TEXT("Return to the churchyard");
        if(P.Y>11.45 && FMath::Abs(P.X-44.)<1.85 && Forward.Y>.45) return TEXT("Descend to the tomb");
    }
    else if(P.X< -32.6 && Forward.X<-.45) return TEXT("Return to the nave");
    return nullptr;
}

bool ARoamController::TakeDoor()
{
    if(!DoorPrompt()) return false;
    if(const auto* Door=FacingHome()) return CrossThreshold(*Door);
    const EOrraRoom From=Room();
    const bool Leaving=From==EOrraRoom::Nave && GetPawn()->GetActorLocation().X/Survey::WorldScale-Orra::Origin(From).X<3.6;
    if(Leaving) return FinishTravel(Orra::Porch()*Survey::WorldScale,FRotator(-6.,-90.,0.));
    const bool Down=From==EOrraRoom::Nave;
    const EOrraRoom Next=Down?EOrraRoom::Tomb:EOrraRoom::Nave;
    const FVector Point=Down?FVector(-34.18,0.,15.97):
        From==EOrraRoom::Tomb?FVector(44.,12.78,.97):FVector(2.45,0.,.97);
    const FRotator View=Down?FRotator(-26.,0.,0.):
        From==EOrraRoom::Tomb?FRotator(3.,-90.,0.):FRotator(9.,0.,0.);
    if(!FinishTravel((Orra::Origin(Next)+Point)*Survey::WorldScale,View)) return false;
    GetWorld()->GetAuthGameMode<AGroundsMode>()->SetRoom(Next);
    return true;
}
