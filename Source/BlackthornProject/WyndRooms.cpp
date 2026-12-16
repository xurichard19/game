#include "WyndRooms.h"
#include "WyndFire.h"
#include "WyndImpact.h"
#include "WyndAcoustics.h"
#include "Explorer.h"
#include "GroundsMode.h"
#include "Workshop.h"
#include "Components/BoxComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/RectLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/AssetManager.h"
#include "Engine/StreamableManager.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace Wynd
{
    using V=FVector;
    using Home=EWyndHome;
    struct FPlan
    {
        const TCHAR* Prompt;
        int Door; // left, middle, right as seen on entering
        double Depth,HalfWidth,Chimney;
        bool SideFire,Oak;
    };

    constexpr FPlan Plans[]={
        {TEXT("Enter the Moon Inn"),          -1,6.60,3.30, .03,false,false},
        {TEXT("Enter the cooper's house"),    -1,6.60,3.30,-.34,false,true},
        {TEXT("Enter the armory"),            -1,4.98,2.67,  0.,false,false},
        {TEXT("Enter the weaver's house"),     0,6.60,3.30, .19,false,true},
        {TEXT("Enter the chandler's house"),  -1,6.18,3.03, .33,false,false},
        {TEXT("Enter the fisher's house"),     0,5.51,2.85,3.87,true,false},
        {TEXT("Enter the tailor's house"),     1,7.38,3.20,4.74,true,true},
        {TEXT("Enter the spinner's house"),   -1,5.66,2.67,-.13,false,false},
        {TEXT("Enter the brewhouse"),         -1,8.15,3.30,5.08,true,true},
        {TEXT("Enter the net loft"),           0,6.60,3.30,-.37,false,true}
    };

    struct FRoom
    {
        AActor* Owner;
        Masonry::FWorkshop Kit;

        template<class T> T* Part(V Position)
        {
            auto* Item=NewObject<T>(Owner);
            Item->SetupAttachment(Owner->GetRootComponent());
            Item->SetRelativeLocation(Position*Survey::WorldScale);
            return Item;
        }

        void Block(V Base,V Size,double Yaw=0.,FName Surface=NAME_None)
        {
            auto* Box=Part<UBoxComponent>(Base+V(0,0,Size.Z*.5));
            Box->SetMobility(EComponentMobility::Static);
            Box->SetRelativeRotation(FRotator(0,Yaw,0));
            Box->InitBoxExtent(Size*(.5*Survey::WorldScale));
            Box->SetCanEverAffectNavigation(false);
            Box->SetGenerateOverlapEvents(false);
            Box->SetCollisionProfileName(TEXT("BlockAll"));
            Box->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
            if(!Surface.IsNone()) Box->ComponentTags.Add(Surface);
            Box->RegisterComponent();
        }

        void Place(FName Model,V Foot,V Size,double Yaw=0.)
        {
            Kit.Add(Model,Foot,Yaw);
            Block(Foot,Size,Yaw,Model==TEXT("ValeTransitCase")?MetalTag:WoodTag);
        }

        UPointLightComponent* Warm(V At,float Strength,float Radius,float Size,bool Shadow)
        {
            auto* Light=Part<UPointLightComponent>(At);
            Light->SetMobility(EComponentMobility::Movable);
            Light->SetIntensityUnits(ELightUnits::Lumens);
            Light->SetSourceRadius(Size*100.f);
            Light->SetIntensity(Strength);
            Light->SetAttenuationRadius(Radius*100.f);
            Light->SetLightColor(FLinearColor(1.f,.52f,.216f),false);
            Light->SetSpecularScale(Shadow?.21f:0.f);
            Light->SetCastShadows(Shadow);
            Light->SetVolumetricScatteringIntensity(.24f);
            Light->RegisterComponent();
            return Light;
        }

        void Table(V Foot,double Yaw,FName Setting,bool LongSeat)
        {
            auto At=[=](double X,double Y,double Z=0.){
                return Foot+FRotator(0.,Yaw,0.).RotateVector(V(X,Y,Z));
            };
            Place(TEXT("ValeTrestle"),Foot,{.795,1.6,.78},Yaw);
            Kit.Add(Setting,At(0.,0.,.78),Yaw);
            Warm(At(.105,.165,1.063),23.f,3.72f,.056f,true);
            Place(TEXT("ValeStool"),At(.69,-.19),{.35,.35,.45},Yaw-19.);
            if(LongSeat) Place(TEXT("ValeBench"),At(-.68,0.),{.34,1.22,.44},Yaw+3.);
        }

        void Bed(V Foot,bool Straw,bool Reverse)
        {
            Place(Straw?TEXT("ValePallet"):TEXT("ValeBoxBed"),Foot,
                  Straw?V(1.87,.91,.29):V(2.08,1.047,.58),Reverse?180.:0.);
            if(!Straw) Block(Foot+V(Reverse?-.974:.974,0,.53),{.09,1.06,.417});
        }

        void Rack(FName Model,V Wall,double Angle,bool Shelf=false)
        {
            Kit.Add(Model,Wall,Angle);
            Block(Wall-FRotator(0,Angle,0).Vector()*(Shelf?.27:.39),
                  Shelf?V(.54,1.63,2.17):V(.78,2.01,1.97),Angle,WoodTag);
        }

        void Ale(V P) { Place(TEXT("ValeRoomAle"),P,{.59,.59,.86},P.X*58.); }
        void Kist(V P,double Angle) { Place(TEXT("ValeKist"),P,{1.048,.599,.58},Angle); }
        void Chest(V P,double Angle) { Place(TEXT("ValeSeaChest"),P,{.53,1.16,.46},Angle); }
        void Pail(V P,double Angle) { Place(TEXT("ValePail"),P,{.35,.35,.35},Angle); }
        void Wash(V P,double Angle) { Place(TEXT("ValeWashTub"),P,{.91,1.28,.71},Angle); }

        void Supper(V Foot,double Yaw)
        {
            Kit.Add(TEXT("ValeHamper"),Foot,Yaw);
            int I=0;
            for(V Onion:{V(.09,.038,.023),V(-.016,.051,.022),V(-.08,-.031,.023),
                         V(.02,-.041,.023),V(.052,.007,.085)})
                Kit.Add(TEXT("ValeOnion"),Foot+FRotator(0,Yaw,0).RotateVector(Onion),Yaw+I++*77.);
        }

        void WindowLight(V At,double Angle)
        {
            auto* Light=Part<URectLightComponent>(At);
            Light->SetMobility(EComponentMobility::Movable);
            Light->SetRelativeRotation(FRotator(-7.,Angle,0.));
            Light->SetSourceWidth(46.);
            Light->SetSourceHeight(108.);
            Light->SetCastShadows(true);
            Light->SetAttenuationRadius(785.);
            Light->SetIntensityUnits(ELightUnits::Lumens);
            Light->SetVolumetricScatteringIntensity(.63f);
            Light->RegisterComponent();
        }

        void NightLight(V Wall,double Angle)
        {
            Kit.Add(TEXT("ValeNightLight"),Wall,Angle);
            Warm(Wall+FRotator(0,Angle,0).RotateVector({-.225,0,.489}),43.f,4.65f,.061f,true);
        }

        void Garret(Home Kind)
        {
            Kit.Add(TEXT("ValeGarretStair"),{0,0,0});
            Kit.Add(TEXT("ValeGarretDeck"),{0,0,0});
            Kit.Add(TEXT("ValeGarretFront"),{0,0,3.16});
            Kit.Add(TEXT("ValeRoomJoists"),{0,0,3.16});
            Kit.Add(TEXT("ValeRoomStone"),{6.6,0,3.16});
            Kit.Add(TEXT("ValeRoomBoards"),{3.3,3.3,3.16},90.);
            Kit.Add(TEXT("ValeRoomLime"),{3.3,-3.3,3.16},-90.);
            // Trim the continuous deck around the stair well. The lower
            // rail closes off the underside without stepping on the treads.
            Block({3.3,-.8,2.76},{6.8,5.,.4});
            Block({.35,2.5,2.76},{.70,1.6,.4});
            Block({5.825,2.5,2.76},{1.55,1.6,.4});
            Block({3.3,0,5.89},{6.9,6.9,.56});
            Block({2.805,1.625,3.16},{4.49,.15,1.04});
            Block({.63,2.42,3.16},{.14,1.74,1.04});
            Block({3.02,1.73,0},{4.06,.14,3.16});
            const FRotator Pitch=V(4.,0,3.16).Rotation();
            auto* Ramp=Part<UBoxComponent>(V(3.05,2.475,1.58)-Pitch.RotateVector({0,0,.12}));
            Ramp->SetMobility(EComponentMobility::Static);
            Ramp->SetRelativeRotation(Pitch);
            Ramp->InitBoxExtent(V(FMath::Sqrt(16.+3.16*3.16),1.45,.24)*(.5*Survey::WorldScale));
            Ramp->SetCanEverAffectNavigation(false);
            Ramp->SetGenerateOverlapEvents(false);
            Ramp->SetCollisionProfileName(TEXT("BlockAll"));
            Ramp->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
            Ramp->RegisterComponent();
            WindowLight({-.195,-1.145,4.84},10.);
            NightLight({4.09,-3.19,4.49},-90.);
            Warm({3.52,1.26,4.94},51.f,5.4f,.52f,false);
            Warm({1.83,2.54,2.8},24.f,3.7f,.41f,false);
            Kit.Add(TEXT("ValePegRail"),{2.66,-3.142,3.16},180.);
            Kit.Add(TEXT("ValeRoomRushes"),{5.42,1.15,3.16},34.);
            Kit.Add(TEXT("ValeRoomWard"),{6.52,-2.29,3.16});
            if(Kind==Home::Inn)
            {
                Bed({5.04,-2.42,3.16},false,false);
                Bed({2.26,-2.39,3.16},true,true);
                Bed({2.35,.75,3.16},true,true);
                Kist({5.95,-.72,3.16},90.);
                Kit.Add(TEXT("ValeRoomRug"),{3.51,-.59,3.16},-9.);
                Pail({.53,-2.6,3.16},62.);
            }
            else if(Kind==Home::Cooper)
            {
                Bed({2.19,-2.39,3.16},false,true);
                Place(TEXT("ValeRoomScreen"),{3.55,-2.24,3.16},{.18,1.65,2.63});
                Wash({5.55,-2.26,3.16},74.);
                Chest({2.19,1.05,3.16},90.);
                Kit.Add(TEXT("ValeDryHerbs"),{4.85,-1.81,5.915});
            }
            else if(Kind==Home::Weaver)
            {
                Bed({4.95,-2.41,3.16},false,false);
                Bed({2.37,.76,3.16},true,true);
                Rack(TEXT("ValeFlaxWheel"),{2.06,-3.14,3.16},-90.);
                Kist({5.93,-.6,3.16},90.);
                Kit.Add(TEXT("ValeRoomRug"),{3.49,-.61,3.16},7.);
                Kit.Add(TEXT("ValeHamper"),{.84,-1.76,3.16},30.);
            }
            else
            {
                Rack(TEXT("ValeFishery"),{6.43,-1.75,3.16},0.);
                Kit.Add(TEXT("ValeDryFish"),{4.85,-1.98,5.915});
                Bed({1.99,-2.38,3.16},true,true);
                Chest({2.35,1.,3.16},86.);
                Pail({3.76,-2.62,3.16},-20.);
            }
        }

        void Furnish(Home Kind)
        {
            switch(Kind)
            {
            case Home::Inn:
                Table({3.27,-2.01,0},-84.,TEXT("ValeDraughts"),true);
                Table({3.06,.39,0},88.,TEXT("ValeMeal"),false);
                Rack(TEXT("ValeRoomPantry"),{5.16,-3.14,0},-90.,true);
                Ale({1.28,-2.67,0}); Ale({.56,-2.73,0});
                Supper({4.69,-2.29,0},21.);
                Kit.Add(TEXT("ValeDryHerbs"),{4.85,-2.29,2.76});
                Kit.Add(TEXT("ValeRoomRug"),{4.55,-.65,0},83.);
                break;
            case Home::Cooper:
                Rack(TEXT("ValeCoopery"),{4.63,-3.14,0},-90.);
                Table({2.66,.21,0},82.,TEXT("ValeMeal"),false);
                Ale({1.56,-2.66,0}); Ale({2.38,-2.65,0}); Ale({5.97,-2.64,0});
                Pail({3.12,-2.03,0},-43.);
                Chest({.53,.48,0},-4.);
                break;
            case Home::Armory: break; // Separate shell and lighting.
            case Home::Weaver:
                Table({1.93,-1.88,0},-79.,TEXT("ValeMending"),false);
                Rack(TEXT("ValeLoom"),{4.59,-3.14,0},-90.);
                Kit.Add(TEXT("ValeHamper"),{3.36,-2.11,0},43.);
                Kit.Add(TEXT("ValeRoomRug"),{3.45,-.28,0},-5.);
                Chest({.49,-1.82,0},1.);
                break;
            case Home::Chandler:
                Table({1.76,1.38,0},16.,TEXT("ValeMeal"),false);
                Rack(TEXT("ValeRoomDips"),{4.53,2.87,0},90.,true);
                Bed({4.72,-2.26,0},false,true);
                Place(TEXT("ValeRoomScreen"),{3.36,-2.06,0},{.184,1.65,2.63});
                Kist({2.44,-2.52,0},180.);
                Kit.Add(TEXT("ValeRoomWard"),{6.10,-2.19,0});
                Pail({3.14,2.28,0},52.);
                break;
            case Home::Fisher:
                Table({1.41,-1.24,0},-6.,TEXT("ValeMeal"),false);
                Rack(TEXT("ValeFishery"),{5.36,-.96,0},0.);
                Bed({3.71,2.08,0},true,false);
                Kit.Add(TEXT("ValeDryFish"),{4.04,-1.44,2.76});
                Chest({1.6,2.28,0},90.);
                Pail({3.96,-.05,0},-25.);
                break;
            case Home::Mender:
                Table({1.98,-1.46,0},11.,TEXT("ValeMending"),false);
                Rack(TEXT("ValeHideFrame"),{7.23,-1.03,0},0.);
                Bed({5.89,2.37,0},false,false);
                Wash({3.58,2.20,0},-88.);
                Kist({1.81,2.69,0},0.);
                Kit.Add(TEXT("ValeRoomScreen"),{4.49,2.24,0});
                Block({4.49,2.24,0},{.184,1.65,2.63});
                Kit.Add(TEXT("ValeRoomRug"),{3.63,.38,0},6.);
                Kit.Add(TEXT("ValeRoomWard"),{7.30,2.36,0});
                break;
            case Home::Spinner:
                Table({1.62,1.32,0},-5.,TEXT("ValeMending"),false);
                Rack(TEXT("ValeFlaxWheel"),{4.09,2.5,0},90.);
                Bed({4.18,-1.86,0},true,true);
                Kist({2.31,-2.12,0},180.);
                Kit.Add(TEXT("ValeRoomRug"),{3.11,-.26,0},7.);
                Kit.Add(TEXT("ValeHamper"),{3.11,1.51,0},-10.);
                break;
            case Home::Brewhouse:
                NightLight({8.04,-.41,1.41},0.);
                Table({1.93,1.65,0},92.,TEXT("ValeMeal"),true);
                Rack(TEXT("ValeGrainWeights"),{7.99,1.36,0},0.);
                Wash({5.54,-2.28,0},-82.);
                Rack(TEXT("ValeRoomPantry"),{3.44,-3.14,0},-90.,true);
                for(V P:{V(7.5,-2.58,0),V(7.47,-1.84,0),V(7.4,-1.10,0),V(6.68,-2.54,0)}) Ale(P);
                Pail({4.8,-1.61,0},-31.);
                Supper({3.26,-2.37,0},-11.);
                Kit.Add(TEXT("ValeDryHerbs"),{6.,-1.84,2.76});
                break;
            case Home::NetLoft:
                Table({2.23,-1.88,0},87.,TEXT("ValeMeal"),false);
                Kit.Add(TEXT("ValeDryFish"),{4.85,-1.94,2.76});
                Rack(TEXT("ValeFishery"),{4.74,-3.14,0},-90.);
                Chest({.56,-1.82,0},-12.);
                Pail({4.06,-1.77,0},83.);
                break;
            }
        }

        void Armory()
        {
            // The cabinet, wall fittings and deck share the sill as origin.
            // Keep the swing of the oak door and the centre aisle clear.
            for(const TCHAR* Mesh:{TEXT("ValeArmory"),TEXT("ValeCabinet"),TEXT("ValeDisplay")})
                Kit.Add(Mesh,{0,0,0});
            // Selectable props are registered individually in OpenHouse.
            Block({4.70,0,0},{.66,5.28,2.93},0.,MetalTag);
            Kit.Add(TEXT("ValeLockers"),{2.84,-2.62,0},-90.);
            Block({2.84,-2.317,0},{3.04,.606,2.46},0.,MetalTag);
            Block({2.30,-1.94,.14},{.57,.16,1.82},0.,MetalTag);
            Kit.Add(TEXT("ValeConsole"),{2.97,2.61,0},90.);
            Block({2.97,2.26,0},{1.96,.70,.78},0.,WoodTag);
            Block({2.97,2.46,.78},{1.96,.30,1.36},0.,MetalTag);
            Block({2.81,1.55,0},{.58,.61,.96},-18.,MetalTag);
            Place(TEXT("ValeTransitCase"),{1.16,2.21,0},{.51,.88,.37},78.);
            Place(TEXT("ValeTransitCase"),{.46,.49,0},{.51,.88,.37},172.);
            Place(TEXT("ValeTransitCase"),{.46,.49,.37},{.51,.88,.37},182.);

            auto Strip=[&](V At,FRotator Aim,float Width,float Height,FLinearColor Tint,
                           float Lumens,float Range,bool Shadows)
            {
                auto* Light=Part<URectLightComponent>(At);
                Light->SetMobility(EComponentMobility::Movable);
                Light->SetRelativeRotation(Aim);
                Light->SetIntensityUnits(ELightUnits::Lumens);
                Light->SetIntensity(Lumens);
                Light->SetLightColor(Tint,false);
                Light->SetSourceWidth(Width*100.f);
                Light->SetSourceHeight(Height*100.f);
                Light->SetAttenuationRadius(Range*100.f);
                Light->SetCastShadows(Shadows);
                Light->SetSpecularScale(.55f);
                Light->SetVolumetricScatteringIntensity(.04f);
                Light->RegisterComponent();
            };
            Strip({3.68,0,2.73},{-64,0,0},3.18f,.16f,{.84f,1.f,.96f},112.f,4.46f,true);
            Strip({2.78,0,1.68},{-6,0,0},3.75f,1.24f,{.86f,.91f,1.f},29.f,3.54f,false);
            Strip({1.91,0,2.73},{-75,180,0},2.14f,.18f,{1.f,.93f,.78f},128.f,4.86f,true);
            Strip({3.06,2.24,1.12},{-16,-90,0},.38f,.27f,{.48f,.73f,1.f},2.5f,1.22f,false);
        }

        UStaticMeshComponent* Build(const FWyndDoor& Door,UStaticMesh* LeafMesh,UMaterialInstanceDynamic* Finish)
        {
            const Home Kind=Door.Home;
            const auto& P=Plans[int(Kind)];
            const double S=P.Door<0?1.:-1., W=P.HalfWidth, L=P.Depth;
            const double Window=P.Door==0?-1.94:S*1.39;
            const bool Loft=Door.HasGarret();
            Block({L/2,0,-.25},{L+.3,W*2+.3,.25},0.,P.Oak?WoodTag:NAME_None);
            for(double Side:{-1.,1.})
            {
                Block({L/2,Side*(W+.09),-.1},{L+.3,.46,Loft?6.5:3.2});
                Block({L/2+(L/2+.09)*Side,0,-.1},{.46,W*2+.3,Loft?6.5:3.2});
            }
            auto* Leaf=Part<UStaticMeshComponent>({.06,Door.Jamb()-.661,0});
            Leaf->SetMobility(EComponentMobility::Movable);
            Leaf->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Leaf->SetCanEverAffectNavigation(false);
            Leaf->SetStaticMesh(LeafMesh);
            Leaf->SetMaterial(0,Finish);
            Leaf->RegisterComponent();
            if(Kind==Home::Armory)
            {
                Block({L/2,0,2.86},{L+.3,W*2+.3,.45});
                Armory();
                return Leaf;
            }
            const V FloorSize(L/6.6,W/3.3,1.);
            Kit.Add(P.Oak?TEXT("ValeRoomOak"):TEXT("ValeRoomFlags"),{0,0,0},0.,FloorSize);
            Kit.Add(P.Door<0?TEXT("ValeRoomLeft"):P.Door>0?TEXT("ValeRoomRight"):TEXT("ValeRoomMid"),{0,0,0});
            Kit.Add(P.SideFire?TEXT("ValeRoomLime"):TEXT("ValeRoomStone"),{L,0,0},0.,{1,W/3.3,1});
            Kit.Add(P.SideFire?TEXT("ValeRoomStone"):TEXT("ValeRoomLime"),{L/2,S*W,0},90.*S,{1,L/6.6,1});
            Kit.Add(Kind==Home::Mender || Kind==Home::Spinner || Kind==Home::Cooper ?
                    TEXT("ValeRoomBoards"):TEXT("ValeRoomLime"),{L/2,-S*W,0},-90.*S,{1,L/6.6,1});
            if(Loft) Garret(Kind);
            else
            {
                Kit.Add(TEXT("ValeRoomJoists"),{0,0,0},0.,FloorSize);
                Block({L/2,0,2.73},{L+.3,W*2+.3,.56});
            }
            WindowLight({-.195,Window+.255,1.68},-S*11.);
            const V Fire=P.SideFire?V(P.Chimney,S*(W-.13),0.):V(L-.12,P.Chimney,0.);
            const double Angle=P.SideFire?90.*S:0.;
            const auto At=[&](V D){return Fire+FRotator(0,Angle,0).RotateVector(D);};
            Kit.Add(TEXT("ValeHearth"),Fire,Angle);
            Kit.Add(TEXT("ValeHearthDress"),Fire,Angle);
            Block(At({-.49,0,0}),{1.,2.,2.74},Angle);
            Block(At({-.406,-1.19,0}),{.67,.38,.56},Angle);
            auto* Firelight=Warm(At({-.925,-.08,.43}),87.f,4.52f,.15f,true);
            Wynd::LightFire(Owner,Fire,Angle,Firelight);
            Warm(At({-1.28,0,.92}),29.f,4.2f,.38f,false);
            // Soft return from the floor picks out the latch and the end of
            // the box bed even when the shutters face away from the fire.
            auto* Bounce=Part<UPointLightComponent>({2.79,-S*.19,1.94});
            Bounce->SetMobility(EComponentMobility::Movable);
            Bounce->SetIntensityUnits(ELightUnits::Lumens);
            Bounce->SetIntensity(69.f);
            Bounce->SetSourceRadius(95.f);
            Bounce->SetAttenuationRadius(609.f);
            Bounce->SetLightColor(FLinearColor(.62f,.73f,.87f),false);
            Bounce->SetSpecularScale(0.f);
            Bounce->SetCastShadows(false);
            Bounce->SetVolumetricScatteringIntensity(0.f);
            Bounce->RegisterComponent();
            Warm({1.19,P.Door*1.36+.56*S,1.69},23.f,3.5f,.48f,false);
            Furnish(Kind);
            FRandomStream Sweep(741+int(Kind));
            for(V Patch:{V(.65,Door.Jamb(),0.),V(L*.66,-S*1.84,0.),V(L*.39,S*1.57,0.),At({-1.27,.77,0.})})
                Kit.Add(TEXT("ValeRoomRushes"),Patch,Sweep.FRandRange(-35,35));
            return Leaf;
        }
    };
}

const TCHAR* FWyndDoor::Prompt() const { return Wynd::Plans[int(Home)].Prompt; }
double FWyndDoor::Jamb() const { return Wynd::Plans[int(Home)].Door*1.36; }

void AGroundsMode::PrepareWynd(FVector Where)
{
    // Warm shared resources on approach. No extra collision or lights
    // exist in the street, and distant valleys can release the cache.
    const double Range=FVector::DistSquared2D(Where,Survey::WyndSpawn());
    if(Range>FMath::Square(112.*Survey::WorldScale)) { WyndAssets.Reset(); return; }
    if(WyndAssets || Range>FMath::Square(78.*Survey::WorldScale)) return;
    TArray<FSoftObjectPath> Paths;
    for(const TCHAR* Key:{TEXT("Bothy"),TEXT("Armory"),TEXT("Stores"),TEXT("Gauntlet"),TEXT("WyndFlame"),TEXT("WyndImpact"),TEXT("WyndSlash"),TEXT("ValePail"),TEXT("ValeSeaChest"),
                          TEXT("ValeOnion"),TEXT("ValeHamper")})
        Paths.Emplace(FString::Printf(TEXT("/Game/Materials/M_%s.M_%s"),Key,Key));
    for(const TCHAR* Key:{TEXT("RoomLeaf"),TEXT("RoomLeft"),TEXT("RoomMid"),TEXT("RoomRight"),
            TEXT("RoomStone"),TEXT("RoomLime"),TEXT("RoomFlags"),TEXT("RoomJoists"),TEXT("RoomOak"),
            TEXT("Hearth"),TEXT("HearthDress"),TEXT("Trestle"),TEXT("GarretStair"),TEXT("GarretDeck"),
            TEXT("GarretFront"),TEXT("Pail"),TEXT("Hamper"),TEXT("SeaChest"),TEXT("Onion"),
            TEXT("Armory"),TEXT("Cabinet"),TEXT("Display"),TEXT("Lockers"),TEXT("Console"),TEXT("TransitCase"),
            TEXT("Knife"),TEXT("Sidearm"),TEXT("Compact"),TEXT("LongCase"),
            TEXT("CompactView"),TEXT("CompactInsert"),TEXT("LongCaseView"),TEXT("LongCaseInsert"),
            TEXT("HandRight"),TEXT("HandKnife"),TEXT("HandLeft"),TEXT("HandSupport"),TEXT("HandRifle"),
            TEXT("HandInsert"),TEXT("VambraceLeft"),TEXT("VambraceRight")})
        Paths.Emplace(FString::Printf(TEXT("/Game/Workshop/Vale%s.Vale%s"),Key,Key));
    for(const TCHAR* Key:{TEXT("Fire"),TEXT("Pickup"),TEXT("Reload"),TEXT("ShotA"),TEXT("ShotB"),TEXT("ShotC"),
                          TEXT("Harness"),TEXT("Clasp"),TEXT("SwishA"),TEXT("SwishB"),TEXT("Contact"),
                          TEXT("CompactA"),TEXT("CompactB"),TEXT("CompactC"),TEXT("CompactD"),TEXT("CompactReload"),
                          TEXT("RifleA"),TEXT("RifleB"),TEXT("RifleC"),TEXT("RifleD"),TEXT("RifleReload")})
        Paths.Emplace(FString::Printf(TEXT("/Game/Audio/Wynd%s.Wynd%s"),Key,Key));
    for(const TCHAR* Key:Wynd::ImpactCues)
        Paths.Emplace(FString::Printf(TEXT("/Game/Audio/Wynd%s.Wynd%s"),Key,Key));
    for(const TCHAR* Key:Wynd::EchoCues)
        Paths.Emplace(FString::Printf(TEXT("/Game/Audio/Wynd%s.Wynd%s"),Key,Key));
    WyndAssets=UAssetManager::GetStreamableManager().RequestAsyncLoad(MoveTemp(Paths));
}

bool AGroundsMode::OpenHouse(const FWyndDoor& Door)
{
    const double Start=FPlatformTime::Seconds();
    auto* Finish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_Bothy.M_Bothy"));
    auto* LeafMesh=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Workshop/ValeRoomLeaf.ValeRoomLeaf"));
    if(!Finish || !LeafMesh || Interior) return false;
    Interior=SpawnStaticGroup(Door.Inside(0.,0.,0.),Door.View(0.,0.));
    if(!Interior) return false;
    HouseMaterial=UMaterialInstanceDynamic::Create(Finish,Interior);
    // Faded woad, walnut and lichen dyes in the repeated cloth pieces.
    FLinearColor Dye(1.f,1.f,1.f,0.f);
    switch(Door.Home)
    {
    case EWyndHome::Cooper:
    case EWyndHome::Mender: Dye=FLinearColor(.19f,.36f,.49f,1.f); break;
    case EWyndHome::Brewhouse: Dye=FLinearColor(.48f,.295f,.183f,1.f); break;
    case EWyndHome::Chandler:
    case EWyndHome::NetLoft: Dye=FLinearColor(.31f,.36f,.18f,1.f); break;
    default: break;
    }
    HouseMaterial->SetVectorParameterValue(TEXT("Dye"),Dye);
    Wynd::FRoom House{Interior,{}};
    HouseLeaf=House.Build(Door,LeafMesh,HouseMaterial);
    DisplayItems.Reset();
    if(Door.Home==EWyndHome::Armory)
    {
        // Keep each selectable piece separate from the permanent brackets.
        auto Display=[&](UStaticMesh* Model,FVector Position)
        {
            const int32 Slot=DisplayItems.AddDefaulted();
            const int32* Empty=EmptyBrackets.Find(Wynd::RackType(Slot));
            const bool Taken=Empty && *Empty==Slot;
            // Keep a hidden stand-in for returning a primary, even after travel.
            if((Taken && !Wynd::Primary(Wynd::RackType(Slot))) || !Model) return;
            auto* Item=House.Part<UStaticMeshComponent>(Position);
            Item->SetMobility(EComponentMobility::Static);
            Item->SetCanEverAffectNavigation(false);
            Item->SetGenerateOverlapEvents(false);
            Item->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Item->SetStaticMesh(Model);
            Item->SetVisibility(!Taken);
            Item->RegisterComponent();
            DisplayItems[Slot]=Item;
        };
        auto* Pistol=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Workshop/ValeSidearm.ValeSidearm"));
        auto* Knife=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Workshop/ValeKnife.ValeKnife"));
        for(int I=0;I<2;I++)
            for(double Y:{1.17,1.814})
                Display(Pistol,{4.606,Y,1.035+I*.398});
        for(int I=0;I<6;I++)
            Display(Knife,{4.618,1.492+(I-2.5)*.201,1.984});
        auto* Compact=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Workshop/ValeCompact.ValeCompact"));
        auto* Rifle=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Workshop/ValeLongCase.ValeLongCase"));
        for(int I=0;I<3;I++) Display(Compact,{4.598,.047,2.033-I*.498});
        for(int I=0;I<3;I++) Display(Rifle,{4.598,-1.494,2.043-I*.498});
    }
    House.Kit.Submit(Interior,HouseMaterial);
#if WITH_EDITOR
    // A fresh editor cache can still be compiling on the first map jump.
    // Do not expose the temporary checkerboard on the moving panel.
    Finish->EnsureIsComplete();
    TInlineComponentArray<UStaticMeshComponent*> Fittings(Interior);
    for(auto* Mesh:Fittings)
        if(auto* Material=Mesh->GetMaterial(0); Material && Material!=HouseMaterial)
            Material->EnsureIsComplete();
    // The held items and impact marks only acquire components after pickup.
    if(Door.Home==EWyndHome::Armory)
        for(const TCHAR* Path:{TEXT("/Game/Materials/M_Gauntlet.M_Gauntlet"),TEXT("/Game/Materials/M_WyndImpact.M_WyndImpact"),
                              TEXT("/Game/Materials/M_WyndSlash.M_WyndSlash")})
            if(auto* Surface=LoadObject<UMaterialInterface>(nullptr,Path)) Surface->EnsureIsComplete();
#endif
    HouseDoor=&Door;
    Room=EOrraRoom::Wynd;
    Sun->SetVisibility(false);
    SkyLight->SetVisibility(false);
    LightWynd();
    UE_LOG(LogTemp,Display,TEXT("WYND_LOAD %d %.1f ms"),int(Door.Home),1000.*(FPlatformTime::Seconds()-Start));
    return true;
}

int32 AGroundsMode::RackItemAt(FVector Eye,FVector Look) const
{
    if(!HouseDoor || HouseDoor->Home!=EWyndHome::Armory) return INDEX_NONE;
    // The cabinet has a single solid collision proxy in front of all bays.
    // Intersect the display plane and choose the closest occupied bracket.
    const double Facing=Look|-HouseDoor->Out;
    if(Facing<.28) return INDEX_NONE;
    double Best=1.;
    int32 Found=INDEX_NONE;
    for(int32 Slot=0;Slot<DisplayItems.Num();++Slot)
    {
        const auto Type=Wynd::RackType(Slot);
        if(EmptyBrackets.Contains(Type)) continue;
        auto* Item=DisplayItems[Slot].Get();
        if(!Item) continue;
        const FVector Delta=(Item->GetComponentLocation()-Eye)/Survey::WorldScale;
        if(Delta.SizeSquared()>FMath::Square(2.15)) continue;
        const double Distance=(Delta|-HouseDoor->Out)/Facing;
        if(Distance<=0.) continue;
        const FVector Miss=Delta-Distance*Look;
        const double Width=Type==Wynd::EItem::Knife?.142:Type==Wynd::EItem::Rifle?.65:
                           Type==Wynd::EItem::Compact?.54:.39;
        const double Score=Miss.SizeSquared2D()/FMath::Square(Width)+FMath::Square(Miss.Z/.265);
        if(Score<Best) { Found=Slot; Best=Score; }
    }
    return Found;
}

UStaticMeshComponent* AGroundsMode::ClaimRackItem(int32 Slot,TWeakObjectPtr<UStaticMeshComponent>& Returned)
{
    const auto Type=Wynd::RackType(Slot);
    if(EmptyBrackets.Contains(Type) || !DisplayItems.IsValidIndex(Slot) || !DisplayItems[Slot].IsValid()) return nullptr;
    // Reserve the new slot now. Exchange updates both brackets together
    // once the outgoing model is clear of the camera.
    Returned.Reset();
    if(Wynd::Primary(Type))
    {
        int32 Old;
        if(EmptyBrackets.RemoveAndCopyValue(Wynd::OtherPrimary(Type),Old))
            Returned=DisplayItems[Old];
    }
    EmptyBrackets.Add(Type,Slot);
    return DisplayItems[Slot].Get(); // Hide it once the previous draw has lowered.
}

void AGroundsMode::LightWynd()
{
    const bool Dark=CurrentSky==Roam::ESky::Night;
    const bool Grey=CurrentSky==Roam::ESky::Overcast;
    HouseMaterial->SetScalarParameterValue(TEXT("Moonlight"),Dark?1.f:0.f);
    HouseMaterial->SetScalarParameterValue(TEXT("Overcast"),Grey?1.f:0.f);
    Haze->SetRelativeLocation(Interior->GetActorLocation());
    Haze->SetSecondFogDensity(0.f);
    Haze->SetFogHeightFalloff(.18f);
    Haze->SetFogDensity(.054f);
    Haze->SetStartDistance(0.f);
    Haze->SetVolumetricFogDistance(1800.f);
    Haze->SetFogInscatteringColor(FLinearColor(.034f,.033f,.032f));
    Haze->SetVolumetricFogAlbedo(FColor(202,196,184));
    Haze->SetVolumetricFogScatteringDistribution(.15f);
    Haze->SetVolumetricFogExtinctionScale(.68f);
    if(HouseDoor && HouseDoor->Home==EWyndHome::Armory)
    {
        // This room has no windows. Leave the fluorescents on their own circuit.
        Haze->SetFogDensity(.006f);
        return;
    }
    TInlineComponentArray<URectLightComponent*> Windows(Interior);
    for(auto* Window:Windows)
    {
        Window->SetIntensity(Dark?104.f:Grey?311.f:381.f);
        Window->SetLightColor(Dark?FLinearColor(.32f,.57f,1.f):Grey?
            FLinearColor(.59f,.78f,1.f):FLinearColor(.76f,.88f,1.f),false);
    }
}

const FWyndDoor* ARoamController::FacingHome() const
{
    const auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
    const auto* Walker=GetCharacter();
    if(!Mode || !Walker || !Walker->GetCharacterMovement()->IsMovingOnGround()) return nullptr;
    const FVector P=Walker->GetActorLocation()/Survey::WorldScale;
    const FVector Look=GetControlRotation().Vector();
    auto AtDoor=[&](FVector Sill,FVector Out)
    {
        const FVector Offset=P-Sill;
        const double Ahead=Offset|Out;
        // On the steepest approach the sill is 83 cm above the lane.
        if(Ahead<.18 || Ahead>2.27 || Offset.Z<-.21 || Offset.Z>1.67 || (Look|Out)>-.43) return false;
        const FVector Across=FVector::UpVector^Out;
        const double Side=Offset|Across;
        if(FMath::Abs(Side)>1.12 || FMath::Abs(Side-Ahead*(Look|Across)/(Look|Out))>.93) return false;
        FCollisionQueryParams Test(SCENE_QUERY_STAT(WyndHandle),false,Walker);
        return !GetWorld()->LineTraceTestByChannel((P+FVector::UpVector*.73)*Survey::WorldScale,
            (Sill+Out*.21+FVector::UpVector*1.17)*Survey::WorldScale,ECC_Visibility,Test);
    };
    if(const FWyndDoor* Door=Mode->OccupiedHome())
        return AtDoor(Door->Inside(0,Door->Jamb(),0),-Door->Out)?Door:nullptr;
    if(Mode->GetRoom()==EOrraRoom::Outside)
        for(const auto& Door:Mode->WyndHomes()) if(AtDoor(Door.Sill,Door.Out)) return &Door;
    return nullptr;
}

bool ARoamController::CrossThreshold(const FWyndDoor& Door)
{
    if(Room()==EOrraRoom::Wynd)
        return FinishTravel(PorchReturn,FRotator(-5.,Door.Out.Rotation().Yaw,0.));
    auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
    PorchReturn=GetPawn()->GetActorLocation();
    if(!Mode->OpenHouse(Door)) return false;
    const FVector Entry=Door.Inside(.83,Door.Jamb(),.935)*Survey::WorldScale;
    const FRotator Look=Door.Home==EWyndHome::Armory?Door.View(-6.,18.):Door.View(-9.,-Door.Jamb()*11.);
    if(FinishTravel(Entry,Look)) return true;
    Mode->SetRoom(EOrraRoom::Outside);
    return false;
}
