#include "WyndRooms.h"
#include "Explorer.h"
#include "GroundsMode.h"
#include "Workshop.h"
#include "Components/BoxComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/RectLightComponent.h"
#include "Components/SkyLightComponent.h"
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
        const TCHAR* Work;
        int Door; // left, middle, right as seen on entering
        double TableX,TableY,Angle;
        double Chimney;
        bool SideFire,Oak,Screen,Patchwork;
    };

    constexpr FPlan Plans[]={
        {TEXT("Enter the Moon Inn"),TEXT("ValeRoomPantry"),-1,2.18,1.38,  7., .03,false,false,false,false},
        {TEXT("Enter the cooper's house"),TEXT("ValeCoopery"),-1,1.75,1.55,-12.,-.34,false,true,true,false},
        {TEXT("Enter the widow's house"),TEXT("ValeRoomPantry"),-1,2.34,1.47, 80.,4.55,true,false,true,true},
        {TEXT("Enter the weaver's house"),TEXT("ValeLoom"),0,2.22,-1.71,-79.,-.45,false,true,false,true},
        {TEXT("Enter the chandler's house"),TEXT("ValeRoomDips"),-1,1.84,1.74, 16., .63,false,false,false,false},
        {TEXT("Enter the fisher's house"),TEXT("ValeFishery"),0,1.94,-1.56,-8.,4.78,true,false,false,false},
        {TEXT("Enter the tailor's house"),TEXT("ValeLoom"),1,1.99,-1.43, 11.,4.48,true,true,true,true},
        {TEXT("Enter the spinner's house"),TEXT("ValeLoom"),-1,2.13,1.72, -5.,-.33,false,false,true,true},
        {TEXT("Enter the brewhouse"),TEXT("ValeRoomPantry"),-1,1.98,1.54, 92.,4.53,true,true,false,false},
        {TEXT("Enter the net loft"),TEXT("ValeFishery"),1,2.23,-1.43, 87.,-.37,false,true,true,true}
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

        void Block(V Base,V Size,double Yaw=0.)
        {
            auto* Box=Part<UBoxComponent>(Base+V(0,0,Size.Z*.5));
            Box->SetMobility(EComponentMobility::Static);
            Box->SetRelativeRotation(FRotator(0,Yaw,0));
            Box->InitBoxExtent(Size*(.5*Survey::WorldScale));
            Box->SetCanEverAffectNavigation(false);
            Box->SetGenerateOverlapEvents(false);
            Box->SetCollisionProfileName(TEXT("BlockAll"));
            Box->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
            Box->RegisterComponent();
        }

        void Place(FName Model,V Foot,V Size,double Yaw=0.)
        {
            Kit.Add(Model,Foot,Yaw);
            Block(Foot,Size,Yaw);
        }

        void Warm(V At,float Strength,float Radius,float Size,bool Shadow)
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

        void Build(Home Kind)
        {
            const auto& P=Plans[int(Kind)];
            const double S=P.Door<0?1.:-1.; // window side
            const double Window=P.Door==0?-1.94:S*1.39;
            const bool Inn=Kind==Home::Inn;
            const bool Beer=Kind==Home::Brewhouse;
            Kit.Add(P.Oak?TEXT("ValeRoomOak"):TEXT("ValeRoomFlags"),V::ZeroVector);
            Kit.Add(TEXT("ValeRoomJoists"),V::ZeroVector);
            Kit.Add(P.Door<0?TEXT("ValeRoomLeft"):P.Door>0?TEXT("ValeRoomRight"):TEXT("ValeRoomMid"),V::ZeroVector);
            Kit.Add(P.SideFire?TEXT("ValeRoomLime"):TEXT("ValeRoomStone"),{6.6,0,0});
            Kit.Add(P.SideFire?TEXT("ValeRoomStone"):TEXT("ValeRoomLime"),{3.3,S*3.3,0},90.*S);
            Kit.Add(P.Screen?TEXT("ValeRoomBoards"):TEXT("ValeRoomLime"),{3.3,-S*3.3,0},-90.*S);
            // Separate closed collision keeps the capsule off lips, nails,
            // and bed covers. The ceiling includes clearance for the joists.
            Block({3.3,0,-.25},{6.9,6.9,.25});
            Block({3.3,0,2.73},{6.9,6.9,.56});
            for(double Side:{-1.,1.})
            {
                Block({3.3,Side*3.39,-.1},{6.9,.46,3.2});
                Block({3.3+3.39*Side,0,-.1},{.46,6.9,3.2});
            }
            auto* Light=Part<URectLightComponent>(V(-.195,Window+.255,1.68));
            Light->SetMobility(EComponentMobility::Movable);
            Light->SetRelativeRotation(FRotator(-7.,-S*11.,0.));
            Light->SetSourceWidth(46.);
            Light->SetSourceHeight(108.);
            Light->SetCastShadows(true);
            Light->SetAttenuationRadius(785.);
            Light->SetIntensityUnits(ELightUnits::Lumens);
            Light->SetVolumetricScatteringIntensity(.63f);
            Light->RegisterComponent();

            const V Fire=P.SideFire?V(P.Chimney,S*3.17,0.):V(6.48,P.Chimney,0.);
            const double Angle=P.SideFire?90.*S:0.;
            const auto At=[&](V D){return Fire+FRotator(0,Angle,0).RotateVector(D);};
            Kit.Add(TEXT("ValeHearth"),Fire,Angle);
            Kit.Add(TEXT("ValeHearthDress"),Fire,Angle);
            Block(At({-.49,0,0}),{1.,2.,2.74},Angle);
            Block(At({-.406,-1.19,0}),{.67,.38,.56},Angle);
            Warm(At({-.925,-.08,.43}),87.f,4.52f,.15f,true);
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
            const double WorkAngle=P.SideFire?0.:S*90.;
            const V Trade=P.SideFire?V(6.45,.84*S,0.):V(4.71,S*3.138,0.);
            Kit.Add(P.Work,Trade,WorkAngle);
            const bool Shelf=Inn || Beer || Kind==Home::Chandler || Kind==Home::Widow;
            Block(Trade-FRotator(0,WorkAngle,0).Vector()*(Shelf?.27:.39),
                  Shelf?V(.54,1.63,2.17):V(.78,2.01,1.97),WorkAngle);
            Table({P.TableX,P.TableY,0},P.Angle,P.Patchwork?TEXT("ValeMending"):TEXT("ValeMeal"),
                  Inn || Beer || Kind==Home::Fisher);
            Kit.Add(TEXT("ValePegRail"),{1.72,-3.142*S,0},S>0.?180.:0.);
            if(Inn || Beer)
            {
                Table({3.52,-1.82,0},-84.,TEXT("ValeDraughts"),true);
                for(V C:{V(5.97,-2.67,0),V(5.22,-2.62,0),V(5.76,-1.94,0)})
                    Place(TEXT("ValeRoomAle"),C,{.59,.59,.86},C.X*58.);
            }
            else
            {
                const bool Poor=Kind==Home::Widow || Kind==Home::Fisher || Kind==Home::Spinner;
                const double Back=S>0.?180.:0.;
                Place(Poor?TEXT("ValePallet"):TEXT("ValeBoxBed"),{4.91,-S*2.49,0},
                      Poor?V(1.87,.91,.29):V(2.08,1.047,.58),Back);
                if(!Poor) Block({4.91-S*.974,-S*2.49,.53},{.09,1.06,.417});
                if(P.Screen) Place(TEXT("ValeRoomScreen"),{3.46,-S*2.32,0},{.184,1.65,2.63});
                Place(TEXT("ValeKist"),{2.48,-S*2.76,0},{1.048,.599,.58},Back);
                if(Poor || Kind==Home::Chandler || Kind==Home::Mender)
                    Kit.Add(TEXT("ValeRoomWard"),{6.52,-2.38*S,0});
                if(Kind==Home::Cooper || Kind==Home::Chandler)
                    Place(TEXT("ValeRoomAle"),{5.99,2.61,0},{.595,.595,.86});
                if(Kind==Home::Weaver || Kind==Home::NetLoft)
                    Place(TEXT("ValePallet"),{4.68,1.33,0},{1.86,.88,.3},180.);
            }
            if(P.Patchwork || Inn || Kind==Home::Chandler)
                Kit.Add(TEXT("ValeRoomRug"),{3.59,-.18*S,0},S*5.8);
            FRandomStream Sweep(741+int(Kind));
            for(V Patch:{V(.65,P.Door*1.36,0.),V(4.64,-S*1.84,0.),Trade,At({-1.27,.77,0.})})
                Kit.Add(TEXT("ValeRoomRushes"),Patch,Sweep.FRandRange(-35,35));
        }
    };
}

const TCHAR* FWyndDoor::Prompt() const { return Wynd::Plans[int(Home)].Prompt; }
double FWyndDoor::Jamb() const { return Wynd::Plans[int(Home)].Door*1.36; }

bool AGroundsMode::OpenHouse(const FWyndDoor& Door)
{
    const double Start=FPlatformTime::Seconds();
    auto* Finish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_Bothy.M_Bothy"));
    if(!Finish || Interior) return false;
    Interior=GetWorld()->SpawnActor<AActor>();
    if(!Interior) return false;
    auto* Root=NewObject<USceneComponent>(Interior);
    Root->SetMobility(EComponentMobility::Static);
    Interior->SetRootComponent(Root);
    Root->SetWorldLocationAndRotation(Door.Inside(0.,0.,0.)*Survey::WorldScale,Door.View(0.,0.));
    Root->RegisterComponent();
    HouseMaterial=UMaterialInstanceDynamic::Create(Finish,Interior);
    // Faded woad, walnut and lichen dyes in the repeated cloth pieces.
    FLinearColor Dye(1.f,1.f,1.f,0.f);
    switch(Door.Home)
    {
    case EWyndHome::Cooper:
    case EWyndHome::Mender: Dye=FLinearColor(.19f,.36f,.49f,1.f); break;
    case EWyndHome::Widow:
    case EWyndHome::Brewhouse: Dye=FLinearColor(.48f,.295f,.183f,1.f); break;
    case EWyndHome::Chandler:
    case EWyndHome::NetLoft: Dye=FLinearColor(.31f,.36f,.18f,1.f); break;
    default: break;
    }
    HouseMaterial->SetVectorParameterValue(TEXT("Dye"),Dye);
    Wynd::FRoom House{Interior,{}};
    House.Build(Door.Home);
    House.Kit.Prepare();
    House.Kit.Submit(Interior,HouseMaterial);
    HouseDoor=&Door;
    Room=EOrraRoom::Wynd;
    Sun->SetVisibility(false);
    SkyLight->SetVisibility(false);
    LightWynd();
    UE_LOG(LogTemp,Display,TEXT("WYND_LOAD %d %.1f ms"),int(Door.Home),1000.*(FPlatformTime::Seconds()-Start));
    return true;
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
    if(FinishTravel(Entry,Door.View(-9.,-Door.Jamb()*11.))) return true;
    Mode->SetRoom(EOrraRoom::Outside);
    return false;
}
