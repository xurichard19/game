#include "GroundsMode.h"
#include "CourtWatch.h"
#include "VaultedRoom.h"
#include "WyndFire.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace BlackKeep
{
    // All three floors share one continuous collision space. The side
    // passages turn twice so the other rooms can be hidden behind masonry.
    enum EBay { HallBay, Court, Prison, RoyalStair, PrisonStair, BayCount };

    struct FStorey : FVaultedRoom
    {
        using FVaultedRoom::FVaultedRoom;

        // One broad, steady pool per chandelier. The static geometry can
        // reuse virtual shadow pages while the individual flames flicker.
        void Downlight(V P,V At,float Flux,float Radius,float Cone)
        {
            auto* L=Emitter<USpotLightComponent>(P,Wax,Flux,Radius);
            L->SetRelativeRotation((At-P).Rotation());
            L->SetInnerConeAngle(.46f*Cone);
            L->SetOuterConeAngle(Cone);
            L->SetSourceRadius(19.f);
            L->SetShadowBias(.31f);
            L->SetCastShadows(true);
            L->SetVolumetricScatteringIntensity(.32f);
            L->RegisterComponent();
        }

        void Shell(EBay Bay)
        {
            Block({24.,0.,-.19},{48.,24.,.38});
            for(int I=0;I<8;++I)
            for(int J=0;J<4;++J)
            {
                const int Flip=(I+J)%2;
                Kit.Add(TEXT("ValeFeastFlags"),{6.*(I+Flip),6.*(J+Flip)-12.,0.},180.*Flip);
            }
            for(double X:{0.,48.}) Block({X,0.,3.6},{1.18,24.,7.4});
            for(double S:{-1.,1.})
            {
                const double Door=Bay==HallBay?3.:27.;
                if(Bay==Court && S<0.)
                    Block({24.,12.*S,3.6},{48.,.72,7.4});
                else
                {
                    Block({(Door-1.8)*.5,12.*S,3.6},{Door-1.8,.72,7.4});
                    Block({(Door+49.8)*.5,12.*S,3.6},{46.2-Door,.72,7.4});
                }
            }
        }

        void Brazier(V P)
        {
            Kit.Add(TEXT("ValeSeatBrazier"),P);
            Block(P+V(0.,0.,.803),{1.04,1.04,1.606});
            auto* Lamp=Flame(P+V(0.,0.,1.93),127.f,6.7f,{1.f,.391f,.123f});
            Wynd::LightFire(Owner,P+V(.596,0.,1.236),0.,Lamp,{1.04,.93,1.34},float(.57*P.X+.314*P.Y),false);
        }

        void Feast()
        {
            Shell(HallBay);
            Kit.Add(TEXT("ValeFeastEnds"),{});
            Block({46.3,0.,2.},{3.46,8.,4.});
            Kit.Add(TEXT("ValeSeatCrest"),{44.905,0.,5.351});
            for(double X=0.;X<48.;X+=6.)
            {
                Kit.Add(TEXT("ValeFeastBay"),{X,0.,0.});
                Kit.Add(TEXT("ValeFeastBorder"),{X,0.,0.});
                for(double S:{-1.,1.})
                {
                    Kit.Add(X==0.?TEXT("ValeFeastPass"):TEXT("ValeFeastWall"),{X+3.,12.*S,0.},S>0.?0.:180.);
                    Kit.Add(TEXT("ValeFeastPier"),{X,6.*S,0.});
                    Block({X,6.*S,2.8},{1.55,1.55,5.6});
                    if(X>0.) Window({X+3.,S*11.32,4.45},{X+2.,S*2.,1.},2.57f,3.46f,Pale,S>0.?264.f:376.f,13.7f);
                }
            }
            for(double S:{-1.,1.})
            {
                for(int J=0;J<4;++J)
                {
                    const double X=11.+6.*J+(J>=2?4.:0.);
                    const bool Other=(J%2==0)==(S>0.);
                    const bool Reverse=J>=2;
                    Kit.Add(Other?TEXT("ValeFeastSupper"):TEXT("ValeFeastBoard"),{X,S*3.87,0.},Reverse?180.:0.);
                    Block({X,S*3.87,.447},{5.99,2.53,.894});
                    Flame({X+(Other?-1.21:1.14)*(Reverse?-1.:1.),S*3.87,1.681},25.f,3.8f);
                }
                Kit.Add(TEXT("ValeSeatStandard"),{36.,6.*S,7.76},S>0.?0.:180.,{.76,.76,.74});
                Brazier({39.5,4.35*S,0.});
                Flame({44.4,2.975*S,4.38},61.f,5.f);
                Flame({1.34,3.9*S,2.5},81.f,6.f);
            }
            Kit.Add(TEXT("ValeSeatCrest"),{3.,11.46,5.97},90.);
            for(double X:{9.,21.,33.})
            {
                Kit.Add(TEXT("ValeFeastWheel"),{X,0.,4.58});
                Flame({X,0.,5.65},193.f,8.2f);
                Downlight({X,0.,4.48},{X,0.,.1},247.f,9.7f,71.f);
            }
            Window({45.03,0.,1.4},{39.,0.,.51},3.29f,1.67f,{1.f,.362f,.088f},426.f,10.2f);
            auto* Lamp=Flame({45.21,0.,1.55},154.f,6.8f,{1.f,.323f,.084f});
            for(int J=-1;J<=1;++J)
                Wynd::LightFire(Owner,{47.21,1.42*J,.016},0.,J?nullptr:Lamp,{2.37,1.94,3.92},5.17f+J*2.95f,!J);
            Window({41.,0.,4.},{46.,0.,5.1},3.f,2.f,Wax,232.f,10.f);
            for(double X:{9.,27.,39.}) Shaft({X,-11.,5.8},{X+2.,3.,0.},464.f,11.f,Pale);
            Window({3.,9.1,4.99},{3.,12.,2.1},1.87f,2.71f,Wax,164.f,7.f);
            Window({3.,-9.1,4.99},{3.,-12.,2.1},1.87f,2.71f,{.189f,.446f,.66f},183.f,7.f);
        }

        void Audience()
        {
            Shell(Court);
            Kit.Add(TEXT("ValeCourtCrown"),{48.,0.,0.});
            Kit.Add(TEXT("ValeCourtScreen"),{});
            for(double X=0.;X<=48.;X+=6.)
            {
                Kit.Add(TEXT("ValeCourtTruss"),{X,0.,0.});
                for(double S:{-1.,1.})
                {
                    Kit.Add(TEXT("ValeCourtPier"),{X,7.85*S,0.});
                    Block({X,7.85*S,3.5},{1.91,1.91,7.});
                    if(X==48.) continue;
                    const bool Passage=S>0. && X==24.;
                    Kit.Add(Passage?TEXT("ValeCourtDoor"):TEXT("ValeCourtWall"),{X+3.,12.*S,0.},S>0.?0.:180.);
                    Window({X+3.,S*11.03,Passage?7.61:6.91},{X+1.,2.*S,1.1},3.46f,5.6f,Pale,S>0.?268.f:395.f,16.9f);
                }
                if(X==48.) break;
                Kit.Add(TEXT("ValeCourtRoof"),{X,0.,0.});
                Kit.Add(TEXT("ValeCourtArcade"),{X,0.,0.});
                if(X<36.)
                {
                    Kit.Add(TEXT("ValeSeatRunner"),{X+1.,0.,0.});
                    Kit.Add(TEXT("ValeFeastBorder"),{X,0.,0.});
                }
            }
            for(double S:{-1.,1.})
            {
                for(double X:{6.,18.,30.,42.})
                    Kit.Add(TEXT("ValeSeatStandard"),{X,7.85*S,9.1},S>0.?0.:180.);
                for(double X:{7.,19.,31.,36.}) Brazier({X,(X==36.?4.2:5.9)*S,0.});
                Flame({41.2,2.83*S,2.35},62.f,5.3f);
                for(double X:{12.,24.,36.})
                    Window({X,S*3.75,8.2},{X,S*7.9,9.7},4.4f,3.57f,Wax,103.f,11.f);
            }
            Kit.Add(TEXT("ValeSeatDais"),{});
            Kit.Add(TEXT("ValeSeatThrone"),{42.,0.,.85});
            // Separate treads taper on three sides. All are below the walker's step height.
            for(int I=0;I<5;++I)
            {
                const double D=.42*I;
                Block({42.+D*.5,0.,.17*I+.085},{10.-D,10.-2.*D,.17});
            }
            Block({42.26,0.,3.53},{2.01,3.64,5.44});
            Window({46.4,0.,12.5},{30.,0.,3.},7.f,8.8f,Pale,1310.f,31.f);
            Window({2.2,0.,8.},{19.,0.,5.},6.f,8.f,Pale,1240.f,28.f);
            for(double X:{9.,21.,33.,43.})
            {
                Window({X,0.,10.94},{X,0.,18.},5.f,5.f,Pale,708.f,15.f);
                Window({X,0.,12.3},{X,0.,2.3},5.f,6.f,Pale,407.f,19.f);
            }
            for(double X:{9.,21.,33.}) Shaft({X,-10.97,9.1},{X+4.,6.,.4},733.f,9.5f,Pale);
            Shaft({46.,-3.36,13.6},{31.,2.4,1.7},429.f,9.f,Pale);
            Shaft({35.,-4.41,10.},{41.6,0.,2.1},394.f,21.f,{1.f,.692f,.39f});
            Downlight({37.,.74,5.5},{42.,0.,3.7},141.f,10.f,48.f);
        }

        void CliffCourt()
        {
            // Local datum at the outside face of the dungeon gate. Positive
            // Y looks out over the ravine, with the stairs directly behind.
            const V Gate(27.,12.,0.);
            for(const TCHAR* Name:{TEXT("ValeYardFlags"),TEXT("ValeYardGate"),TEXT("ValeYardEdge"),
                TEXT("ValeYardStage"),TEXT("ValeYardScars"),TEXT("ValeYardRidge"),TEXT("ValeYardSky"),
                TEXT("ValeYardRelics"),TEXT("ValeYardOssuary")})
                Kit.Add(FName(Name),Gate);
            // Leave enough clear deck for a full pivot behind the block.
            Block(Gate+V(0.,6.2,-.245),{12.4,12.4,.49});
            for(double S:{-1.,1.})
            {
                Block(Gate+V(S*6.03,6.14,.84),{.48,12.36,1.72});
                Block(Gate+V(S*4.,.16,3.7),{4.39,.5,7.4});
                Block(Gate+V(S*2.73,.53,3.45),{1.22,1.04,6.9});
                for(double T:{3.15,8.97})
                    Block(Gate+V(S*5.70,T,1.34),{.89,.88,2.68});
                Block(Gate+V(S*2.38,6.81,.69),{.10,4.38,1.38});
                for(double T:{4.62,9.})
                    Block(Gate+V(S*2.38,T,.82),{.23,.23,1.64});
                Flame(Gate+V(S*2.71,1.36,2.47),79.f,5.6f,{1.f,.36f,.086f});
                Flame(Gate+V(S*5.48,8.97,2.25),91.f,7.9f,{1.f,.396f,.113f});
            }
            Flame(Gate+V(2.75,1.67,1.48),12.f,1.38f,{1.f,.417f,.15f});
            // A continuous chain guards the brink. In the two broken bays
            // the walker can approach the iron without standing on masonry.
            Block(Gate+V(0.,12.237,.843),{12.36,.108,1.72});
            Block(Gate+V(0.,12.17,.844),{1.73,.50,1.72});
            for(double S:{-1.,1.}) Block(Gate+V(S*4.39,12.17,.844),{3.61,.50,1.72});
            for(int I=0;I<3;++I)
            {
                const double Start=4.1+.38*I;
                Block(Gate+V(0.,(Start+9.25)*.5,.08+.16*I),{4.92,9.25-Start,.16});
            }
            Block(Gate+V(.36,6.64,.81),{.91,.91,.69});
            Block(Gate+V(-.62,8.,1.44),{.67,.65,1.92});
            Block(Gate+V(1.88,8.65,.73),{.5,.53,.51});
            // The far ledges use the same tree silhouettes as Fir Wood.
            // Roots are buried in the lower terrace of the matching ridge.
            FRandomStream Grove(7145);
            const FName Fir[]={TEXT("PineA"),TEXT("PineB"),TEXT("PineC"),TEXT("PineD")};
            for(int Row=0;Row<2;++Row)
            for(int J=0;J<=60;++J)
            {
                const double T=(J/60.-.5)*4.78+.007*Row;
                const double R=(Row?68.:39.)*(1.+.13*FMath::Sin(6.*T+Row)+.048*FMath::Sin(23.*T));
                const double H=(Row?1.2:-6.)+(Row?10.:6.)*(.62*FMath::Sin(4.8*T-1.5+Row)
                    +.28*FMath::Cos(14.*T-Row)+.27*FMath::Sin(22.*T+Row));
                if(FMath::Abs(T)<.35 || FMath::Abs(T+.56)<.116) continue;
                const int Count=Grove.RandRange(1,4);
                for(int I=0;I<Count;++I)
                {
                    const double U=T+Grove.FRandRange(-.028f,.028f);
                    const double D=R+Grove.FRandRange(-.75f,.75f);
                    const double Size=Grove.FRandRange(.34f,.60f)*(Row?1.23:1.);
                    const double W=Size*Grove.FRandRange(.72f,.99f);
                    Kit.Add(Fir[Grove.RandRange(0,3)],Gate+V(D*FMath::Sin(U),6.+D*FMath::Cos(U),H-4.25),
                            Grove.FRandRange(-180.f,180.f),V(W,W,Size));
                }
            }
            // One low sun through the broken crenels, with reflected light
            // from the sky on the other side. The hall has no outdoor sun.
            auto* Key=Emitter<USpotLightComponent>(Gate+V(8.16,10.47,6.03),Pale,1220.f,22.f);
            Key->SetRelativeRotation(V(-8.39,-4.26,-5.12).Rotation());
            Key->SetInnerConeAngle(23.f);
            Key->SetOuterConeAngle(53.f);
            Key->SetSourceRadius(22.f);
            Key->SetCastShadows(true);
            Key->SetShadowBias(.22f);
            Key->SetVolumetricScatteringIntensity(.076f);
            Key->ComponentTags.Add(TEXT("YardSun"));
            Key->RegisterComponent();
            Window(Gate+V(-4.2,5.1,5.17),Gate+V(.17,7.1,1.),5.1f,4.1f,Pale,247.f,13.f);
            Window(Gate+V(.68,11.75,4.16),Gate+V(-.36,6.9,1.63),5.1f,3.2f,Pale,226.f,12.f);
            Window(Gate+V(.36,1.8,3.2),Gate+V(.35,-4.,1.07),3.5f,3.2f,Pale,124.f,12.f);
            Window(Gate+V(-1.,4.04,2.18),Gate+V(-.5,7.7,1.98),2.1f,1.8f,Wax,30.f,5.9f);
            Window(Gate+V(-2.87,4.6,3.97),Gate+V(-.5,7.3,1.3),2.74f,2.14f,{.26f,.373f,.58f},128.f,9.6f);
            // Reflected sky in the cleft, raked from the open side. The
            // smaller key keeps the bones legible against wet debris.
            Window(Gate+V(-1.,21.,-5.5),Gate+V(0.,22.,-12.),9.f,8.f,Pale,565.f,20.f);
            auto* Rift=Emitter<USpotLightComponent>(Gate+V(3.73,18.05,-6.84),Pale,845.f,16.f);
            Rift->SetRelativeRotation(V(-3.73,3.2,-5.61).Rotation());
            Rift->SetInnerConeAngle(25.f);
            Rift->SetOuterConeAngle(61.f);
            Rift->SetCastShadows(true);
            Rift->SetSourceRadius(38.f);
            Rift->SetShadowBias(.14f);
            Rift->SetVolumetricScatteringIntensity(.012f);
            Rift->ComponentTags.Add(TEXT("ShelfLight"));
            Rift->RegisterComponent();
        }

        void Gaol()
        {
            Shell(Prison);
            CliffCourt();
            Kit.Add(TEXT("ValeGaolSluice"),{});
            Kit.Add(TEXT("ValeGaolWatch"),{});
            Block({3.3,-.85,.62},{2.6,4.1,1.24});
            Block({.7,0.,2.},{1.4,9.,4.});
            Block({47.,0.,2.},{2.,10.,4.});
            for(double X=3.;X<48.;X+=6.)
            {
                Kit.Add(TEXT("ValeGaolVault"),{X,0.,0.});
                for(double S:{1.,-1.})
                {
                    const bool Entry=X==27.;
                    const bool Open=S>0.?(X==15. || X==33.):(X==9. || X==39.);
                    Kit.Add(Entry?TEXT("ValeGaolEntry"):Open?TEXT("ValeGaolOpen"):TEXT("ValeGaolCell"),
                            {X,S*5.5,0.},S>0.?0.:180.);
                    if(Open)
                    {
                        for(double D:{-2.,2.}) Block({X+D,S*5.5,2.},{2.,.22,4.});
                        Block({X+.97*S,6.46*S,1.62},{.22,1.84,3.24});
                        Block({X-2.02*S,9.7*S,.38},{1.27,2.42,.76});
                    }
                    else if(!Entry) Block({X,S*5.5,2.},{6.,.22,4.});
                    if(!Entry) Window({X,S*10.98,3.5},{X,0.,.58},.81f,1.23f,{.23f,.483f,.69f},Open?164.f:85.f,12.4f);
                }
            }
            for(double S:{1.,-1.})
            {
                for(double X=0.;X<=48.;X+=6.)
                {
                    Kit.Add(TEXT("ValeGaolPier"),{X,5.5*S,0.},S>0.?0.:180.);
                    Block({X,5.5*S,2.9},{1.55,1.55,5.8});
                    Block({X,9.*S,2.8},{.54,6.1,5.6});
                }
                for(double X:{6.,18.,30.,42.})
                {
                    Kit.Add(TEXT("ValeGaolLamp"),{X,5.5*S,0.},S>0.?0.:180.);
                    Flame({X,4.23*S,2.16},72.f,5.4f);
                }
            }
            Flame({3.64,-1.63,1.34},42.f,4.5f);
            Flame({3.58,.79,1.43},42.f,4.5f);
            Flame({27.,-9.,3.8},102.f,6.f,{.28f,.49f,.66f});
            const Colour Cyan(.19f,.516f,.651f);
            // The spill starts behind the bars, inside the culvert.
            Shaft({49.37,.18,2.62},{34.,0.,.09},252.f,15.f,Cyan);
            Shaft({.81,0.,5.42},{10.,0.,.2},193.f,11.f,Cyan);
            Shaft({15.,10.88,3.64},{16.5,-1.,.48},252.f,8.f,Cyan);
            Window({45.,0.,3.12},{24.,0.,1.},4.3f,4.46f,Cyan,474.f,29.f);
            Window({47.72,0.,2.},{50.9,0.,1.48},2.6f,1.54f,Cyan,85.f,5.6f);
            Downlight({4.91,-.57,2.86},{.2,0.,1.54},89.f,6.74f,57.f);
            for(double X:{9.,21.,33.}) Window({X,.34,6.4},{X,0.,0.},4.3f,3.6f,Cyan,188.f,13.f);
        }

        void Stair(double S)
        {
            Kit.Add(TEXT("ValeStairVault"),S>0.?V(0.,15.,0.):V(30.,-15.,-9.),S>0.?0.:180.);
            const V Normal=V(-.5*S,0.,1.).GetSafeNormal();
            Block(V(15.,15.*S,4.5*S)-Normal*.25,{FMath::Sqrt(405.),6.,.5},{S*26.565051,0.,0.});
            for(double X:{3.,27.})
            {
                const double Z=S*Rise(X);
                Block({X,15.*S,Z-.25},{6.,6.,.5});
                Block({X==3.?0.:30.,15.*S,Z+3.},{.54,6.,7.});
                Flame({X,15.*S,Z+4.1},96.f,5.8f,S>0.?Wax:Colour(.19f,.45f,.61f));
            }
            // End the upper stair walls above the walk from the cells to the cliff.
            Block({15.,18.*S,4.5*S},{30.,1.18,20.});
            Block({15.,12.*S,4.5*S},{20.4,1.18,20.});
            // Guard the far side of each opening on the OTHER storey.
            for(double X:{3.,27.}) Block({X==3.?0.:30.,12.*S,4.5*S},{2.4,1.18,20.});
            for(double X:{2.,7.5,13.5,19.5,26.})
            {
                const double Z=Rise(X)*S;
                Kit.Add(TEXT("ValeStairSconce"),{X,17.677*S,Z+2.16},S>0.?0.:180.);
                Flame({X,17.18*S,Z+2.19},S>0.?89.f:61.f,6.61f);
            }
            if(S>0.) Kit.Add(TEXT("ValeSeatCrest"),{29.742,15.,11.68});
        }
    };
}

void AGroundsMode::BuildKeep()
{
    using namespace BlackKeep;
    auto* Surface=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_Keep.M_Keep"));
    check(Surface);
    for(int I=0;I<BayCount;++I)
    {
        const auto Bay=EBay(I);
        const FVector Base=Hall()+FVector(0.,0.,Bay==Court?9.:Bay==Prison?-9.:0.);
        auto* Wing=SpawnStaticGroup(Base);
        KeepBays.Add(Wing);
        auto* Finish=UMaterialInstanceDynamic::Create(Surface,Wing);
        KeepMaterials.Add(Finish);
        static constexpr float Layer[]={0,2,1,-1,-2};
        Finish->SetVectorParameterValue(TEXT("Origin"),FLinearColor(Base.X,Base.Y,Base.Z,Layer[I]));
        FStorey Floor(Wing);
        switch(Bay)
        {
            case HallBay: Floor.Feast(); break;
            case Court: Floor.Audience(); break;
            case Prison: Floor.Gaol(); break;
            case RoyalStair: Floor.Stair(1.); break;
            case PrisonStair: Floor.Stair(-1.); break;
            default: checkNoEntry();
        }
        Floor.Kit.Submit(Wing,Finish);
        if(Bay==Prison)
        {
            // Layer 1.25 reads the skin stream in linear colour and anchors
            // procedural details to the undistorted bind pose.
            auto* Skin=UMaterialInstanceDynamic::Create(Surface,Wing);
            KeepMaterials.Add(Skin);
            Skin->SetVectorParameterValue(TEXT("Origin"),FLinearColor(Base.X,Base.Y,Base.Z,1.25f));
            UCourtWatch::Station(Wing,{26.38,20.,.48},Skin,Finish);
        }
    }
#if WITH_EDITOR
    if(!Surface->IsComplete()) Surface->EnsureIsComplete();
#endif
    LightKeep();
    KeepAssets.Reset();
    UpdateKeep({2.4,0.,.98});
}

void AGroundsMode::UpdateKeep(FVector P)
{
    using namespace BlackKeep;
    // Blend from the cellar haze into the ravine mist as the arch opens
    // up. Keep the near volume lit by the lamps, with blue air beyond it.
    const float Outdoors=P.Z< -4.?FMath::SmoothStep(5.f,14.f,float(P.Y)):0.f;
    const FLinearColor Air=CurrentSky==Roam::ESky::Night?FLinearColor(.047f,.076f,.14f):FLinearColor(.31f,.419f,.53f);
    Haze->SetVolumetricFogDistance(FMath::Lerp(6530.f,1750.f,Outdoors));
    Haze->SetFogDensity(.077f+.09f*Outdoors);
    Haze->SetFogInscatteringColor(FMath::Lerp(FLinearColor(.022f,.036f,.055f),Air,Outdoors));
    // During a stair turn the player can see one landing at a time. Retain
    // collision everywhere and hide remote actors and their light sources.
    const bool InFlight=P.Y< -11.52 || (P.Y>11.52 && P.Z> -4.);
    const bool Above=InFlight?P.Y>0. && P.X>11.:P.Z>5.;
    const bool Below=InFlight?P.Y<0. && P.X>11.:P.Z< -4.;
    const bool HallVisible=InFlight?P.X<19.:!Above && !Below;
    const bool Show[]={HallVisible,Above,Below,!Below,!Above};
    for(int I=0;I<KeepBays.Num();++I)
    {
        auto* Bay=KeepBays[I].Get();
        if(Bay->IsHidden()!=Show[I]) continue;
        Bay->SetActorHiddenInGame(!Show[I]);
        TInlineComponentArray<ULightComponent*> Lights(Bay);
        for(auto* L:Lights) L->SetVisibility(Show[I]);
    }
}

void AGroundsMode::LightKeep()
{
    const float Day=CurrentSky==Roam::ESky::Night?0.f:CurrentSky==Roam::ESky::Overcast?.51f:1.f;
    Haze->SetRelativeLocation(FVector(0.,0.,BlackKeep::Hall().Z*Survey::WorldScale));
    Haze->SetSecondFogDensity(0.f);
    Haze->SetFogHeightFalloff(.34f);
    Haze->SetFogDensity(.077f);
    Haze->SetStartDistance(0.f);
    Haze->SetVolumetricFogDistance(6530.f);
    Haze->SetFogInscatteringColor(FLinearColor(.022f,.036f,.055f));
    Haze->SetVolumetricFogAlbedo(FColor(176,196,207));
    Haze->SetVolumetricFogScatteringDistribution(.32f);
    Haze->SetVolumetricFogExtinctionScale(.76f);
    for(auto& M:KeepMaterials) M->SetScalarParameterValue(TEXT("Daylight"),Day);
    for(auto& Wing:KeepBays)
    {
        TInlineComponentArray<ULightComponent*> Lights(Wing.Get());
        for(auto* L:Lights)
        {
            const bool Shelf=L->ComponentHasTag(TEXT("ShelfLight"));
            if(Shelf || L->ComponentHasTag(TEXT("YardSun")))
            {
                // The ledge sees open sky, but none of the lamps on the walk.
                const FLinearColor Moon=Shelf?FLinearColor(.308f,.452f,.682f):FLinearColor(.125f,.235f,.442f);
                L->SetLightColor(FMath::Lerp(Moon,FLinearColor(.872f,.565f,.302f),Day),false);
                continue;
            }
            if(!L->ComponentHasTag(TEXT("Daylight"))) continue;
            L->SetLightColor(FMath::Lerp(FLinearColor(.037f,.071f,.132f),FLinearColor(.249f,.29f,.34f),Day),true);
        }
    }
}
