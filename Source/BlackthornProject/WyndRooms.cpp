#include "WyndRooms.h"
#include "VesperStalker.h"
#include "VesperHatch.h"
#include "WyndFire.h"
#include "WyndImpact.h"
#include "WyndAcoustics.h"
#include "GroundsMode.h"
#include "Workshop.h"
#include "Components/BoxComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/RectLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/AssetManager.h"
#include "Engine/StreamableManager.h"
#include "Engine/World.h"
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
        {TEXT("Open the Moon Inn door"),       -1,6.60,3.30, .03,false,false},
        {TEXT("Open the cooper's door"),       -1,6.60,3.30,-.34,false,true},
        {TEXT("Open the armory door"),         -1,4.98,2.67,  0.,false,false},
        {TEXT("Open the weaver's door"),        0,6.60,3.30, .19,false,true},
        {TEXT("Open the chandler's door"),     -1,6.18,3.03, .33,false,false},
        {TEXT("Open the fisher's door"),        0,5.51,2.85,3.87,true,false},
        {TEXT("Open the tailor's door"),        1,7.38,3.20,4.74,true,true},
        {TEXT("Open the spinner's door"),      -1,5.66,2.67,-.13,false,false},
        {TEXT("Open the brewhouse door"),      -1,8.15,3.30,5.08,true,true},
        {TEXT("Open the net loft door"),        0,6.60,3.30,-.37,false,true},
        {TEXT("Open the laundress's door"),    -1,5.92,2.92, .28,false,false},
        {TEXT("Open the ragpicker's door"),     0,6.60,3.30,-.43,false,false},
        {TEXT("Open the smokehouse door"),      1,5.88,2.84,3.92,true,false},
        {TEXT("Open the Ripper's door"),       -1,6.65,3.08,0.,false,false},
        {TEXT("Open the fishwife's door"),     -1,5.38,2.69,3.68,true,false},
        {TEXT("Open the cobbler's door"),       1,5.34,2.68,-.12,false,true},
        {TEXT("Open the carter's door"),        0,5.67,2.75,3.61,true,false},
        {TEXT("Open the washerwoman's door"),  -1,5.18,2.72,.51,false,false},
        {TEXT("Open the widow's door"),         1,5.31,2.58,3.88,true,true},
        {TEXT("Open the potter's door"),        0,5.84,2.81,-.57,false,false},
        {TEXT("Open the tallow maker's door"), -1,5.63,2.84,-.26,false,true},
        {TEXT("Open the trapper's door"),       1,5.83,2.81,3.73,true,false},
        {TEXT("Open the lodging house door"),  -1,6.60,3.30,.27,false,true},
        {TEXT("Open the sailmaker's door"),     0,6.60,3.30,-.54,false,false},
        {TEXT("Open the flax worker's door"),  -1,6.60,3.30,.21,false,true}
    };
    static_assert(UE_ARRAY_COUNT(Plans)==int(Home::Count));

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

        void BoxAt(V Centre,V Size,FRotator Rotation,FName Surface=NAME_None)
        {
            auto* Box=Part<UBoxComponent>(Centre);
            Box->SetMobility(EComponentMobility::Static);
            Box->SetRelativeRotation(Rotation);
            Box->InitBoxExtent(Size*(.5*Survey::WorldScale));
            Box->SetCanEverAffectNavigation(false);
            Box->SetGenerateOverlapEvents(false);
            Box->SetCollisionProfileName(TEXT("BlockAll"));
            Box->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
            if(!Surface.IsNone()) Box->ComponentTags.Add(Surface);
            Box->RegisterComponent();
        }

        void Block(V Base,V Size,double Yaw=0.,FName Surface=NAME_None)
        {
            BoxAt(Base+V(0,0,Size.Z*.5),Size,FRotator(0,Yaw,0),Surface);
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

        void NightLight(V Wall,double Angle,float Lumens=43.f)
        {
            Kit.Add(TEXT("ValeNightLight"),Wall,Angle);
            Warm(Wall+FRotator(0,Angle,0).RotateVector({-.225,0,.489}),Lumens,4.65f,.061f,true);
        }

        void Garret(const FWyndDoor& Door)
        {
            const Home Kind=Door.Home;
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
            BoxAt(V(3.05,2.475,1.58)-Pitch.RotateVector({0,0,.12}),
                  {FMath::Sqrt(16.+3.16*3.16),1.45,.24},Pitch);
            WindowLight({-.15,-1.145,4.84},10.);
            NightLight({4.09,-3.19,4.49},-90.);
            Warm({3.52,1.26,4.94},51.f,5.4f,.52f,false);
            Warm({1.83,2.54,2.8},24.f,3.7f,.41f,false);
            Kit.Add(TEXT("ValePegRail"),{2.66,-3.142,3.16},180.);
            Kit.Add(TEXT("ValeRoomRushes"),{5.42,1.15,3.16},34.);
            Kit.Add(TEXT("ValeRoomWard"),{6.52,-2.29,3.16});
            if(Door.Household==2)
            {
                // A curtained berth by the window, with a workbench on the far side.
                Bed({1.94,-2.36,3.16},true,true);
                Place(TEXT("ValeRoomScreen"),{3.23,-2.31,3.16},{.18,1.69,2.63});
                Table({5.13,-2.34,3.16},87.,Kind==Home::Lodging?TEXT("ValeMeal"):TEXT("ValeMending"),false);
                Bed({2.41,.73,3.16},true,false);
                Kit.Add(TEXT("ValeRoomRug"),{4.46,-.66,3.16},-5.);
                Pail({3.97,.95,3.16},24.);
            }
            else if(Door.Household==1 || Door.Household==3)
            {
                Bed({4.89,-2.38,3.16},Door.Household==1,false);
                if(Kind==Home::Lodging) Bed({2.17,-2.42,3.16},true,true);
                else if(Kind==Home::Sailmaker) Rack(TEXT("ValeLoom"),{1.87,-3.14,3.16},-90.);
                else Rack(TEXT("ValeFlaxWheel"),{1.87,-3.14,3.16},-90.);
                if(Door.Household==1) Wash({1.61,.71,3.16},81.);
                else Bed({2.1,.82,3.16},true,true);
                Chest({3.94,.96,3.16},87.);
                Kit.Add(TEXT("ValeWashLine"),{3.29,-.38,5.915});
                Kit.Add(TEXT("ValeHamper"),{5.93,-.97,3.16},12.);
            }
            else if(Kind==Home::Inn)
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
            else if(Kind==Home::RagLoft)
            {
                Bed({4.96,-2.46,3.16},true,false);
                Bed({1.89,-2.37,3.16},true,true);
                Place(TEXT("ValeRagBale"),{3.47,-2.63,3.16},{.74,.52,.42},-8.);
                Kit.Add(TEXT("ValeCloseLath"),{1.38,-3.3,4.89},-90.,{1,.88,1.12});
                Chest({2.01,1.03,3.16},91.);
                Kit.Add(TEXT("ValeHamper"),{3.26,.94,3.16},9.);
                Kit.Add(TEXT("ValeCloseShards"),{4.23,-1.46,3.16},-29.);
            }
            else if(Kind==Home::Lodging)
            {
                // Three beds let by the night, a partition for the last.
                Bed({1.76,-2.45,3.16},true,true);
                Bed({2.18,.73,3.16},true,false);
                Bed({5.07,-2.37,3.16},true,false);
                Place(TEXT("ValeRoomScreen"),{3.46,-2.32,3.16},{.18,1.69,2.63});
                Chest({3.98,.84,3.16},86.);
                Pail({.68,-2.65,3.16},21.);
            }
            else if(Kind==Home::Sailmaker)
            {
                Bed({2.19,-2.44,3.16},true,true);
                Table({5.52,-1.54,3.16},173.,TEXT("ValeMending"),false);
                Place(TEXT("ValeRagBale"),{3.63,-2.37,3.16},{.74,.52,.42},-14.);
                Place(TEXT("ValeRagBale"),{3.93,-1.74,3.16},{.74,.52,.42},7.);
                Wash({1.31,.83,3.16},89.);
            }
            else if(Kind==Home::SpinnerLoft)
            {
                Bed({4.94,-2.34,3.16},false,false);
                Bed({2.23,-2.41,3.16},true,true);
                Kit.Add(TEXT("ValeRoomRug"),{3.39,-.46,3.16},11.);
                Kit.Add(TEXT("ValeWashLine"),{1.73,-.19,5.915});
                Kist({1.85,.89,3.16},180.);
                Kit.Add(TEXT("ValeCloseLath"),{1.51,-3.3,4.93},-90.);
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

        void Furnish(const FWyndDoor& Door)
        {
            const Home Kind=Door.Home;
            // Houses sharing a trade vary independently in where they work
            // and how they sleep. The doorway and loft approach stay clear.
            const bool Second=(Door.Household&1)!=0;
            const bool Rear=Door.Household>=2;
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
                Table({2.03,-1.58,0},-6.,TEXT("ValeMeal"),false);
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
            case Home::Laundress:
                // The line hangs from the joist above the tub, clear of the
                // path to the pallet. A second tub stands by the horn light.
                Wash({2.93,1.77,0},-14.);
                Wash({1.05,1.75,0},71.);
                Kit.Add(TEXT("ValeWashLine"),{3.29*5.92/6.6,1.43,2.88});
                Kit.Add(TEXT("ValeCloseLath"),{4.21,2.92,1.68},90.);
                Pail({2.17,.89,0},-26.);
                Kit.Add(TEXT("ValeCloseShards"),{3.77,1.14,0},24.);
                Place(TEXT("ValeBench"),{2.01,-2.42,0},{.34,1.22,.44},86.);
                Kit.Add(TEXT("ValeHamper"),{1.73,-2.41,.44},6.);
                Bed({4.48,-2.09,0},true,false);
                Kit.Add(TEXT("ValePegRail"),{4.61,-2.78,0},180.);
                NightLight({2.88,-2.8,1.18},-90.);
                break;
            case Home::RagLoft:
                Table({2.29,-1.86,0},-79.,TEXT("ValeMending"),false);
                Rack(TEXT("ValeFlaxWheel"),{4.65,-3.14,0},-90.);
                Kit.Add(TEXT("ValeCloseLath"),{4.99,-3.3,1.97},-90.,{1,1.17,.85});
                Place(TEXT("ValeRagBale"),{2.15,1.12,0},{.74,.52,.42},4.);
                Place(TEXT("ValeRagBale"),{3.07,1.16,0},{.74,.52,.42},-12.);
                Kist({4.28,1.13,0},180.);
                Kit.Add(TEXT("ValeHamper"),{3.58,-1.59,0},65.);
                Kit.Add(TEXT("ValeCloseShards"),{5.09,-1.32,0},122.);
                break;
            case Home::Smoker:
                Table({1.49,-1.23,0},-7.,TEXT("ValeMeal"),false);
                Rack(TEXT("ValeFishery"),{5.72,.14,0},0.);
                Kit.Add(TEXT("ValeCloseLath"),{5.88,1.54,1.66},0.,{1,1.18,1.09});
                Kit.Add(TEXT("ValeDryFish"),{4.85*5.88/6.6,-1.31,2.76});
                Kit.Add(TEXT("ValeDryFish"),{3.29*5.88/6.6,-1.65,2.88});
                Bed({4.48,2.03,0},true,false);
                Chest({1.83,2.35,0},90.);
                Pail({4.55,.83,0},21.);
                Ale({5.27,-1.84,0});
                Kit.Add(TEXT("ValeCloseShards"),{2.93,2.18,0},-16.);
                break;
            case Home::Ripper:
                // The empty room and its cellar are built as a single shell.
                break;
            case Home::Saltwife:
                Table({1.51,Rear?1.84:1.49,0},Rear?-87.:-5.,TEXT("ValeSaltCatch"),false);
                Bed({Rear?2.97:3.92,-1.91,0},!Second,!Rear);
                if(Rear) Chest({4.72,-1.77,0},2.);
                Rack(TEXT("ValeFishery"),{5.24,.14,0},0.);
                Kit.Add(TEXT("ValeDryFish"),{3.29*5.38/6.6,1.47,2.88});
                Kit.Add(TEXT("ValeCloseShards"),{3.68,-.64,0},41.);
                if(Second) Ale({.50,Rear?1.23:2.03,0}); else Pail({.48,1.67,0},69.);
                break;
            case Home::Cobbler:
                Table({Rear?3.75:1.64,-1.91,0},89.,TEXT("ValeCobblerTools"),false);
                Rack(TEXT("ValeHideFrame"),{Rear?1.54:3.77,-2.53,0},-90.);
                Bed({3.82,1.90,0},!Second,Rear);
                Kit.Add(TEXT("ValePegRail"),{3.88,2.53,0});
                Kit.Add(TEXT("ValeCloseLath"),{1.24,2.68,1.63},90.);
                if(Second) Supper({.63,-1.18,0},-19.); else Pail({.43,-2.13,0},-27.);
                break;
            case Home::Carter:
                Rack(TEXT("ValeGrainWeights"),{5.54,.22,0},0.);
                Bed({Rear?1.78:4.16,2.04,0},true,Rear);
                Place(TEXT("ValeBench"),{Rear?4.02:1.71,2.08,0},{.34,1.22,.44},92.);
                Supper({Rear?4.22:1.92,2.05,.44},-17.);
                Chest({1.04,-1.82,0},3.);
                Ale({1.84,-2.19,0});
                if(Second) Ale({1.75,-1.53,0}); else Pail({1.77,-1.46,0},-7.);
                Kit.Add(TEXT("ValeDryHerbs"),{1.73*5.67/6.6,1.66,2.76});
                break;
            case Home::Charwoman:
                Wash({Rear?3.41:1.32,1.55,0},Rear?71.:-22.);
                Kit.Add(TEXT("ValeWashLine"),{1.73*5.18/6.6,1.28,2.76});
                Place(TEXT("ValeRagBale"),{Rear?1.29:2.68,2.09,0},{.74,.52,.42},17.);
                Bed({3.75,-1.95,0},true,Second);
                Kit.Add(TEXT("ValeCloseLath"),{3.62,2.72,1.46},90.);
                Pail({Rear?2.16:2.36,1.33,0},68.);
                NightLight({2.96,-2.58,1.42},-90.);
                if(Second) Kist({Rear?1.49:4.21,Rear?-2.14:2.05,0},9.);
                break;
            case Home::Widow:
                Bed({3.87,1.79,0},true,Second);
                if(Rear) Chest({2.49,1.61,0},1.);
                else Place(TEXT("ValeRoomScreen"),{2.61,1.42,0},{.18,1.69,2.63});
                Table({1.74,Rear?-1.79:-1.42,0},Rear?86.:-6.,Second?TEXT("ValeMeal"):TEXT("ValeFlaxWork"),false);
                Kit.Add(TEXT("ValeDryHerbs"),{1.73*5.31/6.6,-1.59,2.76});
                Kit.Add(TEXT("ValeRoomWard"),{5.16,1.79,0});
                Kit.Add(TEXT("ValeCloseShards"),{3.67,.52,0},-62.);
                Kit.Add(TEXT("ValeHamper"),{.61,Rear?-.91:-1.47,0});
                break;
            case Home::Potter:
                Table({Rear?3.38:2.25,1.98,0},-88.,TEXT("ValeKilnWare"),false);
                Rack(TEXT("ValeRoomPantry"),{5.67,1.52,0},0.,true);
                Bed({Rear?3.52:1.88,-2.06,0},true,true);
                Kit.Add(TEXT("ValeCloseShards"),{3.56,1.46,0},-16.);
                Kit.Add(TEXT("ValeCloseShards"),{4.45,1.77,0},155.);
                if(Second) Pail({Rear?1.67:3.63,-2.21,0},11.); else Chest({Rear?1.53:3.75,-2.19,0},90.);
                NightLight({3.87,2.69,1.33},90.);
                break;
            case Home::Tallow:
                Rack(TEXT("ValeRoomDips"),{Rear?1.56:3.97,2.68,0},90.);
                Table({Rear?3.84:1.54,1.68,0},Rear?178.:-7.,Second?TEXT("ValeKilnWare"):TEXT("ValeMeal"),false);
                Bed({4.26,-2.12,0},!Second,false);
                Pail({Rear?1.89:3.61,1.37,0},71.);
                Kit.Add(TEXT("ValeCloseLath"),{1.36,2.84,1.93},90.);
                Kit.Add(TEXT("ValeDryHerbs"),{3.29*5.63/6.6,1.82,2.88});
                break;
            case Home::Trapper:
                Rack(TEXT("ValeHideFrame"),{5.69,.27,0},0.);
                Bed({Rear?3.18:4.25,2.06,0},true,Rear);
                Kit.Add(TEXT("ValePegRail"),{4.13,2.65,0});
                Wash({1.44,-1.74,0},68.);
                Pail({1.96,-1.01,0},-23.);
                Place(TEXT("ValeCloseBlock"),{Rear?1.3:3.45,Rear?.29:.16,0},{.78,1.16,.87},Rear?80.:-7.);
                if(Rear) Ale({4.91,2.11,0});
                if(Second) Supper({.44,-1.77,0},18.);
                break;
            case Home::Lodging:
                Table({Rear?3.97:2.81,Rear?-1.56:.19,0},Rear?2.:88.,Second?TEXT("ValeDraughts"):TEXT("ValeMeal"),true);
                Rack(TEXT("ValeRoomPantry"),{Rear?2.91:4.52,-3.15,0},-90.,true);
                Ale({1.07,-2.65,0}); Ale({1.81,-2.64,0});
                Kist({4.74,1.17,0},180.);
                Kit.Add(TEXT("ValeCloseShards"),{4.46,-1.82,0},56.);
                break;
            case Home::Sailmaker:
                Rack(TEXT("ValeLoom"),{Rear?1.87:4.45,-3.13,0},-90.);
                Table({Rear?4.12:1.81,-1.87,0},86.,Second?TEXT("ValeMending"):TEXT("ValeFlaxWork"),false);
                Kit.Add(TEXT("ValePegRail"),{Rear?4.12:1.88,-3.15,0},180.);
                Place(TEXT("ValeRagBale"),{2.65,1.03,0},{.74,.52,.42},-9.);
                Chest({4.27,1.,0},89.);
                if(Second) Pail({Rear?1.89:3.57,-1.67,0},37.);
                else Kit.Add(TEXT("ValeHamper"),{Rear?1.89:3.57,-1.67,0});
                break;
            case Home::SpinnerLoft:
                Rack(TEXT("ValeFlaxWheel"),{Rear?1.63:4.37,-3.15,0},-90.);
                Table({Rear?3.85:2.81,Rear?-1.74:.54,0},Rear?88.:-89.,TEXT("ValeFlaxWork"),false);
                Place(TEXT("ValeRagBale"),{4.56,1.06,0},{.74,.52,.42},-5.);
                if(Second) Chest({2.67,1.01,0},90.);
                else Place(TEXT("ValeRagBale"),{Rear?2.5:1.31,Rear?.99:-2.62,0},{.74,.52,.42},4.);
                if(Second) Wash({1.34,.62,0},82.);
                else Kit.Add(TEXT("ValeHamper"),{1.09,.73,0});
                Kit.Add(TEXT("ValeCloseLath"),{4.39,-3.3,1.95},-90.);
                break;
            case Home::Count:
                checkNoEntry();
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

        void SlaughterCellar(UMaterialInterface* Finish)
        {
            using namespace Vesper;
            constexpr double Z=-Depth;
            for(const TCHAR* Mesh:{TEXT("ValeHatchDeck"),TEXT("ValeHatchStair"),TEXT("ValeCellar")})
                Kit.Add(Mesh,{0,0,0});
            // Do not leave a solid floor across the hatch. The four strips
            // also act as the ceiling of the room below.
            auto Slab=[&](double X1,double X2,double Y1,double Y2)
            {
                Block({(X1+X2)/2,(Y1+Y2)/2,-.22},{X2-X1,Y2-Y1,.22});
            };
            Slab(-.12,Back+.1,Work-.1,Left);
            Slab(-.12,Back+.1,Right,Side+.1);
            Slab(-.12,Head,Left,Right);
            Slab(End,Back+.1,Left,Right);
            Block({End+.104,Centre,0.},{.14,1.85,.956},0.,WoodTag);
            constexpr double MidX=(Front+Back)/2,MidY=(Work+Side)/2;
            Block({MidX,MidY,Z-.26},{Back-Front+.22,Side-Work+.22,.26});
            for(double Y:{Work-.06,Side+.06}) Block({MidX,Y,Z},{Back-Front+.2,.28,3.2});
            for(double X:{Front-.06,Back+.06}) Block({X,MidY,Z},{.28,Side-Work+.2,3.2});
            Block({1.73,Centre,Z},{.26,1.75,3.1});
            for(double Y:{Left-.05,Right+.05}) Block({3.84,Y,Z},{4.41,.23,3.11});
            // A continuous ramp carries the capsule. One tread is visible
            // above and below each end so a step never catches the player.
            const FRotator Grade=V(Foot-Head,0,Z).Rotation();
            BoxAt(V((Head+Foot)/2,Centre,Z/2)-Grade.RotateVector({0,0,.105}),
                  {FMath::Sqrt(FMath::Square(Foot-Head)+Depth*Depth),1.735,.21},Grade);

            constexpr double Bench=-2.08;
            Place(TEXT("ValeButcherTable"),{3.22,Bench,Z},{.99,2.26,.88},180.);
            Kit.Add(TEXT("ValeButcherDrain"),{4.62,Bench,Z},180.);
            Kit.Add(TEXT("ValeButcherHooks"),{2.83,Bench,-.38},180.);
            Place(TEXT("ValeButcherChair"),{1.06,-1.73,Z},{.84,.87,1.43},163.);
            Place(TEXT("ValeButcherBones"),{1.02,1.67,Z},{.72,1.23,.57},180.);
            Rack(TEXT("ValeButcherShelf"),{Back-.11,-1.87,Z},0.,true);
            NightLight({Back-.10,1.47,Z+1.01},0.,16.f);
            NightLight({.15,-1.94,Z+1.39},180.,14.f);
            Warm({2.91,Bench-.85,Z+1.18},32.f,3.52f,.08f,true);
            Warm({3.79,Bench+.30,Z+1.83},8.f,3.45f,.47f,false);
            // A cool spill marks the bottom landing from above. Keep its
            // radius short enough that it cannot light the empty house.
            auto* Spill=Warm({5.75,1.35,-1.42},11.f,2.81f,.46f,true);
            Spill->SetLightColor(FLinearColor(.45f,.61f,.71f),false);
            auto* CellarFill=Warm({4.9,-.91,Z+1.64},14.f,5.48f,.72f,false);
            CellarFill->SetLightColor(FLinearColor(.46f,.56f,.64f),false);
            for(double X:{1.37,4.35,5.84}) Kit.Add(TEXT("ValeCloseSill"),{X,Work+.07,Z},-90.);
            Kit.Add(TEXT("ValeCloseSill"),{Back-.09,1.45,Z});
            Kit.Add(TEXT("ValeCloseSill"),{6.61,Side-.04,Z},90.);
            Kit.Add(TEXT("ValeCloseTread"),{6.73,1.95,Z},-100.);
            Kit.Add(TEXT("ValeCloseTread"),{-.09,-1.36,0});
            for(double Y:{-2.14,-.47,1.95}) Kit.Add(TEXT("ValeCloseSill"),{6.63,Y,0});
            for(double X:{1.06,3.41,5.77}) Kit.Add(TEXT("ValeCloseSill"),{X,-3.06,0},-90.);
            Kit.Add(TEXT("ValeCloseSill"),{4.43,3.06,0},90.);
            auto* Blue=Warm({2.81,-.44,1.99},94.f,7.52f,.91f,false);
            Blue->SetLightColor(FLinearColor(.46f,.59f,.67f),false);
            if(auto* Resident=UVesperStalker::Station(Owner,{4.79,-1.18,0.},180.))
                Resident->FitWindow(Finish,Blue,{.76,1.16,0.});
        }

        void Build(const FWyndDoor& Door,UMaterialInterface* Finish)
        {
            const Home Kind=Door.Home;
            const auto& P=Plans[int(Kind)];
            const double S=P.Door<0?1.:-1., W=P.HalfWidth, L=P.Depth;
            const double Window=P.Door==0?-1.94:S*1.39;
            const bool Loft=Door.HasGarret();
            const bool Oak=Door.Household==1?!P.Oak:P.Oak;
            if(Kind!=Home::Ripper) Block({L/2,0,-.25},{L+.3,W*2+.3,.25},0.,Oak?WoodTag:NAME_None);
            const double Top=Loft?6.4:3.1;
            Block({L+.09,0,-.1},{.46,W*2+.3,Top+.1});
            // The jamb is offset in most plans. Fit each shoulder to the
            // actual opening, keeping the lintel and upper storey solid.
            for(double Side:{-1.,1.})
            {
                Block({L/2,Side*(W+.09),-.1},{L+.3,.46,Top+.1});
                const double Corner=Side*(W+.15);
                const double Edge=Door.Jamb()+Side*FWyndDoor::Opening;
                Block({-.09,(Corner+Edge)*.5,-.1},{.46,FMath::Abs(Corner-Edge),Top+.1});
            }
            Block({-.09,Door.Jamb(),2.14},{.46,2.*FWyndDoor::Opening,Top-2.14});
            if(Kind==Home::Armory)
            {
                Block({L/2,0,2.86},{L+.3,W*2+.3,.45});
                Armory();
                return;
            }
            const V FloorSize(L/6.6,W/3.3,1.);
            if(Kind!=Home::Ripper) Kit.Add(Oak?TEXT("ValeRoomOak"):TEXT("ValeRoomFlags"),{0,0,0},0.,FloorSize);
            Kit.Add(Kind==Home::Ripper?TEXT("ValeBareFront"):
                    P.Door<0?TEXT("ValeRoomLeft"):P.Door>0?TEXT("ValeRoomRight"):TEXT("ValeRoomMid"),{0,0,0});
            Kit.Add(P.SideFire?TEXT("ValeRoomLime"):TEXT("ValeRoomStone"),{L,0,0},0.,{1,W/3.3,1});
            Kit.Add(P.SideFire?TEXT("ValeRoomStone"):TEXT("ValeRoomLime"),{L/2,S*W,0},90.*S,{1,L/6.6,1});
            Kit.Add(Kind==Home::Mender || Kind==Home::Spinner || Kind==Home::Cooper ||
                    Kind==Home::Ripper || Kind==Home::Laundress || Door.Household>=2 ?
                    TEXT("ValeRoomBoards"):TEXT("ValeRoomLime"),{L/2,-S*W,0},-90.*S,{1,L/6.6,1});
            if(Loft) Garret(Door);
            else
            {
                Kit.Add(TEXT("ValeRoomJoists"),{0,0,0},0.,FloorSize);
                Block({L/2,0,2.73},{L+.3,W*2+.3,.56});
            }
            WindowLight({-.15,Window+.255,1.68},-S*11.);
            if(Kind==Home::Ripper)
            {
                SlaughterCellar(Finish);
                return;
            }
            const V Fire=P.SideFire?V(P.Chimney,S*(W-.13),0.):V(L-.12,P.Chimney,0.);
            const double Angle=P.SideFire?90.*S:0.;
            const auto At=[&](V D){return Fire+FRotator(0,Angle,0).RotateVector(D);};
            Kit.Add(TEXT("ValeHearth"),Fire,Angle);
            const bool OpenFire=Kind==Home::Smoker || Kind==Home::Trapper || Kind==Home::Potter ||
                                Kind==Home::Tallow || Kind==Home::Carter;
            Kit.Add(OpenFire?TEXT("ValeCloseFire"):TEXT("ValeHearthDress"),Fire,Angle);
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
            Furnish(Door);
            if(Door.InClose())
            {
                Kit.Add(TEXT("ValeCloseTread"),{0,Door.Jamb(),0});
                Kit.Add(TEXT("ValeCloseSill"),{L,-S*(W-1.04),0});
                Kit.Add(TEXT("ValeCloseSill"),{L*.34,-S*W,0},-90.*S);
                Kit.Add(TEXT("ValeCloseSill"),{L*.72,S*W,0},90.*S,{.87,1.24,.93});
            }
            FRandomStream Sweep(741+int(Kind)+Door.Variant*67);
            for(V Patch:{V(.65,Door.Jamb(),0.),V(L*.66,-S*1.84,0.),V(L*.39,S*1.57,0.),At({-1.27,.77,0.})})
                Kit.Add(TEXT("ValeRoomRushes"),Patch,Sweep.FRandRange(-35,35));
        }
    };
}

const TCHAR* FWyndDoor::Prompt() const { return Wynd::Plans[int(Home)].Prompt; }
double FWyndDoor::Jamb() const { return Wynd::Plans[int(Home)].Door*1.36; }
double FWyndDoor::HalfWidth() const { return Wynd::Plans[int(Home)].HalfWidth; }
double FWyndDoor::Depth() const { return Wynd::Plans[int(Home)].Depth; }

void AGroundsMode::PrepareWynd(FVector Where)
{
    // Warm the furnishings on approach. Only the permanent exterior
    // panels and their collision remain when the player leaves the lane.
    const double WyndRange=FVector::DistSquared2D(Where,Survey::WyndSpawn());
    const double CloseRange=FVector::DistSquared2D(Where,Survey::TownPin());
    if(WyndRange>FMath::Square(112.*Survey::WorldScale)) WyndAssets.Reset();
    if(CloseRange>FMath::Square(118.*Survey::WorldScale)) CloseAssets.Reset();
    const bool Close=CloseRange<WyndRange;
    auto& Assets=Close?CloseAssets:WyndAssets;
    if(Assets || FMath::Min(WyndRange,CloseRange)>FMath::Square((Close?88.:78.)*Survey::WorldScale)) return;
    TArray<FSoftObjectPath> Paths;
    for(const TCHAR* Key:{TEXT("Bothy"),TEXT("WyndFlame"),TEXT("ValePail"),TEXT("ValeSeaChest"),
                          TEXT("ValeOnion"),TEXT("ValeHamper")})
        Paths.Emplace(FString::Printf(TEXT("/Game/Materials/M_%s.M_%s"),Key,Key));
    Paths.Emplace(TEXT("/Game/Audio/WyndFire.WyndFire"));
    for(const TCHAR* Key:{TEXT("RoomLeft"),TEXT("RoomMid"),TEXT("RoomRight"),
            TEXT("RoomStone"),TEXT("RoomLime"),TEXT("RoomFlags"),TEXT("RoomJoists"),TEXT("RoomOak"),
            TEXT("Hearth"),TEXT("HearthDress"),TEXT("Trestle"),TEXT("GarretStair"),TEXT("GarretDeck"),
            TEXT("GarretFront"),TEXT("Pail"),TEXT("Hamper"),TEXT("SeaChest"),TEXT("Onion"),
            TEXT("RoomBoards"),TEXT("Pallet"),TEXT("WashTub"),TEXT("RoomScreen"),TEXT("HideFrame"),
            TEXT("NightLight"),TEXT("RoomRushes"),TEXT("DryFish"),TEXT("Fishery"),TEXT("PegRail"),
            TEXT("FlaxWheel"),TEXT("Mending"),TEXT("RoomAle"),TEXT("RoomWard"),TEXT("Kist"),
            TEXT("Meal"),TEXT("Stool"),TEXT("Bench")})
        Paths.Emplace(FString::Printf(TEXT("/Game/Workshop/Vale%s.Vale%s"),Key,Key));
    if(Close)
    {
        Paths.Emplace(TEXT("/Game/Materials/M_Figures.M_Figures"));
        Paths.Emplace(TEXT("/Game/Figures/ValeWatchman_Body.ValeWatchman_Body"));
        for(const TCHAR* Key:{TEXT("VesperFace"),TEXT("CloseTread"),TEXT("CloseSill"),TEXT("CloseShards"),
                TEXT("VesperEye"),TEXT("WashLine"),TEXT("RagBale"),TEXT("RoomDips"),TEXT("RoomPantry"),
                TEXT("BareFront"),TEXT("ShutterL"),TEXT("ShutterR"),
                TEXT("HatchDeck"),TEXT("HatchLeaf"),TEXT("HatchStair"),TEXT("Cellar"),
                TEXT("ButcherTable"),TEXT("ButcherDrain"),TEXT("ButcherHooks"),TEXT("ButcherShelf"),
                TEXT("ButcherBones"),TEXT("ButcherChair"),TEXT("GrainWeights"),TEXT("DryHerbs"),
                TEXT("CloseFire"),TEXT("CloseLath"),TEXT("CloseBlock"),TEXT("CobblerTools"),
                TEXT("KilnWare"),TEXT("SaltCatch"),TEXT("FlaxWork"),TEXT("Loom"),TEXT("Draughts"),
                TEXT("BoxBed"),TEXT("RoomRug")})
            Paths.Emplace(FString::Printf(TEXT("/Game/Workshop/Vale%s.Vale%s"),Key,Key));
        Assets=StreamRoom(MoveTemp(Paths));
        return;
    }
    for(const TCHAR* Key:{TEXT("Armory"),TEXT("Stores"),TEXT("Gauntlet"),TEXT("WyndImpact"),TEXT("WyndSlash")})
        Paths.Emplace(FString::Printf(TEXT("/Game/Materials/M_%s.M_%s"),Key,Key));
    for(const TCHAR* Key:{TEXT("BoxBed"),TEXT("RoomRug"),TEXT("DryHerbs"),TEXT("Coopery"),TEXT("Draughts"),
            TEXT("GrainWeights"),TEXT("Loom"),TEXT("RoomDips"),TEXT("RoomPantry"),
            TEXT("Armory"),TEXT("Cabinet"),TEXT("Display"),TEXT("Lockers"),TEXT("Console"),TEXT("TransitCase"),
            TEXT("Knife"),TEXT("Sidearm"),TEXT("Compact"),TEXT("LongCase"),
            TEXT("CompactView"),TEXT("CompactInsert"),TEXT("LongCaseView"),TEXT("LongCaseInsert"),
            TEXT("HandRight"),TEXT("HandKnife"),TEXT("HandLeft"),TEXT("HandSupport"),TEXT("HandRifle"),
            TEXT("HandInsert"),TEXT("VambraceLeft"),TEXT("VambraceRight")})
        Paths.Emplace(FString::Printf(TEXT("/Game/Workshop/Vale%s.Vale%s"),Key,Key));
    for(const TCHAR* Key:{TEXT("Pickup"),TEXT("Reload"),TEXT("ShotA"),TEXT("ShotB"),TEXT("ShotC"),
                          TEXT("Harness"),TEXT("Clasp"),TEXT("SwishA"),TEXT("SwishB"),TEXT("Contact"),
                          TEXT("CompactA"),TEXT("CompactB"),TEXT("CompactC"),TEXT("CompactD"),TEXT("CompactReload"),
                          TEXT("RifleA"),TEXT("RifleB"),TEXT("RifleC"),TEXT("RifleD"),TEXT("RifleReload")})
        Paths.Emplace(FString::Printf(TEXT("/Game/Audio/Wynd%s.Wynd%s"),Key,Key));
    for(const TCHAR* Key:Wynd::ImpactCues)
        Paths.Emplace(FString::Printf(TEXT("/Game/Audio/Wynd%s.Wynd%s"),Key,Key));
    for(const TCHAR* Key:Wynd::EchoCues)
        Paths.Emplace(FString::Printf(TEXT("/Game/Audio/Wynd%s.Wynd%s"),Key,Key));
    WyndAssets=StreamRoom(MoveTemp(Paths));
}

bool AGroundsMode::OpenHouse(const FWyndDoor& Door)
{
    const double Start=FPlatformTime::Seconds();
    if(Room!=EOrraRoom::Outside || HouseDoor==&Door || !HouseLeaves.IsValidIndex(Door.LeafIndex)) return false;
    auto* Leaf=HouseLeaves[Door.LeafIndex].Get();
    auto* Finish=Leaf?Cast<UMaterialInstanceDynamic>(Leaf->GetMaterial(0)):nullptr;
    if(!Finish) return false;
    // A narrow close may put the opposite latch within reach before the
    // previous door has finished swinging shut.
    if(HouseDoor) ReleaseHouse();
    Interior=SpawnStaticGroup(Door.Inside(0.,0.,0.),Door.View(0.,0.),Door.RoomScale);
    if(!Interior) return false;
    HouseMaterial=Finish;
    // Faded woad, walnut and lichen dyes in the repeated cloth pieces.
    FLinearColor Dye(1.f,1.f,1.f,0.f);
    switch(Door.Home)
    {
    case EWyndHome::Cooper:
    case EWyndHome::Mender: Dye=FLinearColor(.19f,.36f,.49f,1.f); break;
    case EWyndHome::Laundress: Dye=FLinearColor(.23f,.38f,.37f,1.f); break;
    case EWyndHome::RagLoft: Dye=FLinearColor(.49f,.30f,.19f,1.f); break;
    case EWyndHome::Smoker: Dye=FLinearColor(.34f,.32f,.18f,1.f); break;
    case EWyndHome::Ripper: Dye=FLinearColor(.32f,.12f,.09f,1.f); break;
    case EWyndHome::Brewhouse: Dye=FLinearColor(.48f,.295f,.183f,1.f); break;
    case EWyndHome::Chandler:
    case EWyndHome::NetLoft: Dye=FLinearColor(.31f,.36f,.18f,1.f); break;
    default:
        if(Door.Variant)
        {
            FRandomStream Wool(8971+Door.Variant*11);
            Dye=FLinearColor(Wool.FRandRange(.16f,.46f),Wool.FRandRange(.15f,.34f),
                             Wool.FRandRange(.12f,.32f),1.f);
        }
        break;
    }
    HouseMaterial->SetVectorParameterValue(TEXT("Dye"),Dye);
    Wynd::FRoom House{Interior,{}};
    House.Build(Door,Finish);
    if(Door.Home==EWyndHome::Ripper) UVesperHatch::Fit(Interior,Finish);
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
    House.Kit.Submit(Interior,HouseMaterial,/*VisibleThisFrame=*/true);
#if WITH_EDITOR
    // A direct map jump can beat the background shader requests.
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
    LightWynd();
    UE_LOG(LogTemp,Display,TEXT("WYND_LOAD %d %.1f ms"),Door.LeafIndex,1000.*(FPlatformTime::Seconds()-Start));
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
    auto* Resident=Interior->FindComponentByClass<UVesperStalker>();
    if(Resident) Resident->SetNight(Dark);
    // The open threshold shares the exterior sky and fog. Only the light
    // through the casements changes here. The armory has no windows.
    if(HouseDoor->Home==EWyndHome::Armory) return;
    TInlineComponentArray<URectLightComponent*> Windows(Interior);
    for(auto* Window:Windows)
    {
        const float Lumens=Dark?104.f:Grey?311.f:381.f;
        if(Resident) Resident->LightWindow(Lumens);
        else Window->SetIntensity(Lumens);
        Window->SetLightColor(Dark?FLinearColor(.32f,.57f,1.f):Grey?
            FLinearColor(.59f,.78f,1.f):FLinearColor(.76f,.88f,1.f),false);
    }
}
