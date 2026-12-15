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
            Block({40.,0.,-.19},{80.,38.,.38});
            for(int I=0;I<8;++I)
            {
                const double X=10.*I;
                for(int J=0;J<4;++J)
                {
                    const bool Flip=(I+J)%2!=0;
                    Kit.Add(TEXT("ValeOrraMarble"),{X+10.*Flip,9.5*(J+Flip)-19.,0.},Flip?180.:0.);
                }
                if(I<=5) Kit.Add(TEXT("ValeOrraIntarsia"),{X,0.,0.});
                if(I==4) Kit.Add(TEXT("ValeOrraDome"),{X,0.,0.});
                else if(I!=5) Kit.Add(TEXT("ValeOrraVault"),{X,0.,0.});
            }
            for(double X:{5.,25.,45.}) Kit.Add(TEXT("ValeOrraOpus"),{X,0.,0.});
            Kit.Add(TEXT("ValeOrraCompass"),{55.,0.,.003});
            Kit.Add(TEXT("ValeOrraEast"),V::ZeroVector);
            Kit.Add(TEXT("ValeOrraNarthex"),V::ZeroVector);
            Kit.Add(TEXT("ValeOrraCryptDoor"),V::ZeroVector);
            Block({.02,0.,7.},{1.52,38.,15.});
            Block({80.,0.,7.},{1.9,38.,15.});
            for(double S:{-1.,1.})
            {
                Block({40.,19.*S,7.},{80.,1.6,15.});
                for(int I=0;I<=8;++I)
                {
                    const double X=10.*I;
                    Kit.Add(TEXT("ValeOrraPier"),{X,9.5*S,0.});
                    Block({X,9.5*S,5.},{2.86,3.22,10.});
                    if(I==8) continue;
                    const V Foot(X+(S<0.?10.:0.),0.,0.);
                    Kit.Add(TEXT("ValeOrraArcade"),Foot,S<0.?180.:0.);
                    Kit.Add(TEXT("ValeOrraAisle"),Foot,S<0.?180.:0.);
                    if(I) Block({X,18.45*S,4.},{1.55,1.13,8.});
                }

                // Keep both cross aisles and the crossing beneath the dome open.
                FRandomStream Wear(S>0.?534:812);
                for(double X:{10.,11.65,13.3,16.7,18.35,20.,21.65,23.3,26.7,28.35,30.,31.65,33.3,36.7,38.35})
                {
                    const V Seat(X+Wear.FRandRange(-.08f,.08f),6.08*S+Wear.FRandRange(-.09f,.09f),0.);
                    const double Angle=Wear.FRandRange(-1.52f,1.52f);
                    Kit.Add(TEXT("ValeOrraPew"),Seat,Angle);
                    if(Wear.FRand()<.19f) Kit.Add(TEXT("ValeOrraMissal"),Seat,Angle);
                    Block(Seat+V(0.,0.,.6),{.81,2.55,1.2},FRotator(0.,Angle,0.));
                }
                for(double X:{7.7,15.,25.,35.,41.6,50.,60.})
                {
                    Kit.Add(TEXT("ValeOrraVotive"),{X,5.67*S,0.});
                    Block({X,5.67*S,.48},{.73,.73,.96});
                    Flame({X,5.67*S,1.14},54.f,4.4f);
                }
                for(double X:{64.68,71.32})
                {
                    Block({X,4.08*S,4.},{1.62,1.62,8.});
                    Flame({X-1.16,3.31*S,2.23},110.f,6.f);
                }
                for(double X:{62.,67.})
                {
                    Kit.Add(TEXT("ValeOrraPricket"),{X,3.25*S,0.});
                    Block({X,3.25*S,1.1},{.57,.57,2.2});
                    Flame({X,3.25*S,2.51},116.f,6.f);
                }
                Flame({67.88,1.67*S,1.94},68.f,5.f);
                Flame({73.21,2.3*S,2.35},88.f,5.5f);
            }
            Kit.Add(TEXT("ValeOrraBaldachin"),{68.,0.,0.});
            Kit.Add(TEXT("ValeOrraAltar"),{68.,0.,0.});
            Kit.Add(TEXT("ValeOrraReredos"),{74.,0.,0.});
            Block({68.,0.,.62},{1.55,5.38,1.24});
            Block({74.,0.,4.},{1.37,10.4,8.});
            Flame({72.67,0.,3.55},112.f,7.f);
            Flame({55.,17.28,2.32},107.f,6.35f,Verdigris);

            // Broad side light gives the limestone relief. Smaller beams
            // pick out the crossing and the gilded work above the altar.
            Window({3.3,0.,5.4},{0.,0.,1.6},2.9f,4.6f,Wax,99.f,7.f);
            for(double X:{5.,25.,45.,65.})
            {
                Window({X,17.98,7.8},{X,7.,1.},2.6f,5.f,Pale,350.f,17.f);
                Window({X+10.,-17.98,7.8},{X+10.,-7.,1.},2.6f,5.f,Pale,466.f,17.f);
                Window({X,8.47,19.9},{X,-6.,9.},4.f,6.f,Pale,1180.f,28.f);
                Window({X+10.,-8.47,19.9},{X+10.,6.,9.},4.f,6.f,Pale,1950.f,28.f);
            }
            for(double X:{11.,31.,69.})
                Window({X,0.,20.8},{X,0.,33.},6.f,7.f,Pale,1490.f,22.f);
            Window({50.,0.,33.5},{50.,0.,46.},9.f,9.f,Pale,2240.f,21.f);
            Window({50.,0.,33.35},{50.,0.,0.},10.f,10.f,Pale,5340.f,46.f);
            Window({78.,0.,18.},{58.,0.,2.},9.f,10.f,Pale,3060.f,39.f);
            Window({2.,0.,12.},{18.,0.,1.},5.f,6.f,Pale,1130.f,20.f);
            for(double X:{15.,35.}) Shaft({X+1.2,-8.,21.3},{X+2.75,6.,0.},925.f,8.f,Pale);
            Shaft({50.,-7.85,36.},{54.,3.,0.},2020.f,7.f,Pale);
            Shaft({59.,-5.3,19.3},{68.,0.,4.4},915.f,19.f,{1.f,.8f,.55f});
            Window({64.,-2.,15.2},{68.,0.,10.},4.f,3.f,Wax,453.f,14.f);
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
                for(double X:{4.,12.,20.,28.,36.})
                    Kit.Add(TEXT("ValeOrraSpalls"),{X,S*11.39,0.},S>0.?180.:0.);
                for(double X:{4.,20.,36.}) Flame({X,11.52*S,1.67},93.f,6.3f);
                for(double X:{12.,28.})
                    Window({X,8.9*S,4.45},{X,13.7*S,1.9},1.8f,2.3f,{.56f,.61f,.65f},93.f,8.f);
                for(double X:{23.55,28.45}) Flame({X,1.8*S,1.51},75.f,5.f);
                Flame({38.47,S*2.3,1.62},73.f,4.6f);
            }
            Window({-33.,0.,17.9},{-36.,0.,16.},2.f,2.f,Wax,41.f,5.8f);
            for(double X:{-30.,-18.,-6.})
                Window({X,0.,Orra::Stair(X)+3.9},{X-2.,0.,Orra::Stair(X)+.7},2.4f,2.f,Pale,86.f,8.7f);
            Shaft({24.,-.9,13.6},{26.,0.,1.6},495.f,17.f,{.44f,.62f,.70f});
            Window({38.5,0.,8.45},{18.,0.,.82},4.f,5.f,Verdigris,639.f,31.f);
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
        const auto Moon=FLinearColor(.048f,.077f,.124f),Sunrise=FLinearColor(.268f,.253f,.226f);
        L->SetLightColor(FMath::Lerp(Moon,Sunrise,Day),true);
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
        if(FacingWestDoor()) return TEXT("to enter");
    }
    else if(Here==EOrraRoom::Nave)
    {
        if(P.X<3.6 && FMath::Abs(P.Y)<2.32 && Forward.X<-.45) return TEXT("Return to the churchyard");
        if(P.Y>15.52 && FMath::Abs(P.X-55.)<1.63 && Forward.Y>.56) return TEXT("Descend to the tomb");
    }
    else if(P.X< -32.6 && Forward.X<-.45) return TEXT("Return to the nave");
    return nullptr;
}

bool ARoamController::TakeDoor()
{
    if(!DoorPrompt()) return false;
    if(const auto* Door=FacingHome()) return CrossThreshold(*Door);
    const EOrraRoom From=Room();
    if(From==EOrraRoom::Outside) GetWorld()->GetAuthGameMode<AGroundsMode>()->SwingWestDoor(0.f);
    const bool Leaving=From==EOrraRoom::Nave && GetPawn()->GetActorLocation().X/Survey::WorldScale-Orra::Origin(From).X<3.6;
    if(Leaving) return FinishTravel(Orra::Porch()*Survey::WorldScale,FRotator(-6.,-90.,0.));
    const bool Down=From==EOrraRoom::Nave;
    const EOrraRoom Next=Down?EOrraRoom::Tomb:EOrraRoom::Nave;
    const FVector Point=Down?FVector(-34.18,0.,15.97):
        From==EOrraRoom::Tomb?FVector(55.,16.73,.97):FVector(2.45,0.,.97);
    const FRotator View=Down?FRotator(-26.,0.,0.):
        From==EOrraRoom::Tomb?FRotator(3.,-90.,0.):FRotator(9.,0.,0.);
    if(!FinishTravel((Orra::Origin(Next)+Point)*Survey::WorldScale,View)) return false;
    GetWorld()->GetAuthGameMode<AGroundsMode>()->SetRoom(Next);
    return true;
}
