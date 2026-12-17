#include "GroundsMode.h"
#include "CourtWatch.h"
#include "KeepHousehold.h"
#include "Chambers.h"
#include "Undercroft.h"
#include "Turrets.h"
#include "Turnpike.h"
#include "VaultedRoom.h"
#include "WyndFire.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"

namespace BlackKeep
{
    // Both levels of the public court share one sightline. Keep the
    // residential ranges behind the transverse passages independently cullable.
    enum EBay { HallBay, Court, Prison, RoyalStair, PrisonStair, PrivyStairs, Offices, Lodgings, BayCount };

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
            // The gallery, banquet and north bridge share a single continuous
            // promenade. Leave the full 12 x 33 m well open through the slab.
            if(Bay==Court)
            {
                for(double S:{-1.,1.})
                {
                    Block({24.,9.*S,-.19},{48.,6.,.38});
                    Block({28.5,6.*S,.74},{33.,.36,1.48});
                }
                Block({6.,0.,-.19},{12.,12.,.38});
                Block({46.5,0.,-.19},{3.,12.,.38});
                for(double X:{12.,45.}) Block({X,0.,.74},{.36,12.,1.48});
            }
            else Block({24.,0.,-.19},{48.,24.,.38});
            for(int I=0;I<8;++I)
            for(int J=0;J<4;++J)
            {
                const bool Centre=Bay==Court && (J==1 || J==2);
                if(Centre && I>=2 && I<7) continue;
                const int Flip=(I+J)%2;
                const double Width=Centre && I==7?3.:6.;
                Kit.Add(TEXT("ValeFeastFlags"),{6.*(I+1)-Width*(1-Flip),6.*(J+Flip)-12.,0.},
                        180.*Flip,{Width/6.,1.,1.});
            }
            Block({48.,0.,3.6},{1.18,24.,7.4});
            if(Bay!=HallBay) Block({0.,0.,3.6},{1.18,24.,7.4});
            else
            {
                for(double S:{-1.,1.}) Block({0.,S*7.08,3.6},{1.18,9.84,7.4});
                Flame({-5.94,-1.69,2.67},132.f,5.5f);
                Flame({-2.50,1.69,2.67},125.f,5.5f);
            }
            for(double S:{-1.,1.})
            {
                // Each passage occupies one six-metre bay. The left stair
                // lands in bay 4. The low door in bay 5 leads to the cliff.
                double Start=0.;
                for(int J=0;J<8;++J)
                {
                    const bool Opening=Bay==HallBay?(J==0 || J==6):
                        Bay==Court?(J==6 || (S>0. && J==4)):(J==4 || (S<0. && J==5));
                    if(!Opening) continue;
                    const double Centre=J*6.+3.;
                    Block({(Start+Centre-1.8)*.5,12.*S,3.6},{Centre-1.8-Start,.72,7.4});
                    Start=Centre+1.8;
                }
                Block({(Start+48.)*.5,12.*S,3.6},{48.-Start,.72,7.4});
                const double Entry=Bay==Prison?(S>0.?27.:33.):39.;
                const TCHAR* Link=Bay==Prison?TEXT("ValeKeepLink"):
                    S>0.?TEXT("ValeViseEast"):TEXT("ValeViseWest");
                Kit.Add(Link,{Entry,12.*S,0.},S>0.?0.:180.);
                Block({Entry,15.6*S,-.185},{4.6,7.26,.37});
                Block({Entry-2.23,15.6*S,2.7},{.45,7.2,6.});
                if(Bay==Prison) Block({Entry+2.23,15.6*S,2.7},{.45,7.2,6.});
                else for(double D:{-2.27,2.27})
                    Block({Entry+2.23,15.6*S+D,2.7},{.45,2.66,6.});
                Flame({Entry+(Bay==Prison?1.54*S:-1.54),15.65*S,2.4},91.f,5.6f);
                Window({Entry,18.9*S,3.15},{Entry,10.*S,1.2},2.3f,2.8f,
                    Bay==Prison?Colour(.24f,.42f,.51f):Wax,130.f,10.f);
            }
        }

        void Brazier(V P)
        {
            Kit.Add(TEXT("ValeSeatBrazier"),P);
            Block(P+V(0.,0.,.803),{1.04,1.04,1.606});
            auto* Lamp=Flame(P+V(0.,0.,1.93),127.f,6.7f,{1.f,.391f,.123f});
            Wynd::LightFire(Owner,P+V(.596,0.,1.236),0.,Lamp,{1.04,.93,1.34},float(.57*P.X+.314*P.Y),false);
        }

        void Audience()
        {
            Shell(HallBay);
            Kit.Add(TEXT("ValeGrandEnds"),{});
            Kit.Add(TEXT("ValeGrandVault"),{});
            Kit.Add(TEXT("ValeGrandCornice"),{});
            Kit.Add(TEXT("ValeGrandRail"),{});
            Kit.Add(TEXT("ValeRoyalScreen"),{});
            Kit.Add(TEXT("ValePorterScreen"),{});
            Block({2.75,-9.,2.26},{4.2,.36,4.52});
            Flame({2.53,-7.81,2.7},49.f,3.62f);
            Block({47.,0.,3.95},{1.75,10.1,7.9});
            for(double X=0.;X<48.;X+=6.)
            {
                Kit.Add(TEXT("ValeGrandFlanks"),{X,0.,0.});
                if(X<36.)
                {
                    // Six lengths of damask meet the brass rod on the bottom tread.
                    Kit.Add(TEXT("ValeSeatRunner"),{X*35./36.,0.,0.},0.,{35./36.,1.,1.});
                    Kit.Add(TEXT("ValeFeastBorder"),{X*35./36.,0.,0.},0.,{35./36.,1.,1.});
                    Kit.Add(TEXT("ValeGrandInlay"),{X*35./36.,0.,0.},0.,{35./36.,1.,1.});
                }
                for(double S:{-1.,1.})
                {
                    Kit.Add((X==0. || X==36.)?TEXT("ValeFeastPass"):TEXT("ValeFeastWall"),{X+3.,12.*S,0.},S>0.?0.:180.);
                    Kit.Add(TEXT("ValeFeastPier"),{X,6.*S,0.});
                    Block({X,6.*S,2.8},{1.55,1.55,5.6});
                    if(X>0. && X!=36.) Window({X+3.,S*11.32,4.45},{X+2.,S*2.,1.2},2.57f,3.46f,Pale,S>0.?264.f:376.f,13.7f);
                }
            }
            Kit.Add(TEXT("ValeSeatDais"),{-2.,0.,0.});
            Kit.Add(TEXT("ValeSeatThrone"),{40.,0.,.85});
            for(int I=0;I<5;++I)
            {
                const double D=.42*I;
                Block({40.+D*.5,0.,.17*I+.085},{10.-D,10.-2.*D,.17});
            }
            Block({40.26,0.,3.53},{2.01,3.64,5.44});
            for(double S:{-1.,1.})
            {
                // Above the queue, the standards project into the open nave.
                for(double X:{12.,24.,36.})
                    Kit.Add(TEXT("ValeSeatStandard"),{X,6.*S,7.99},S>0.?0.:180.,{.82,.82,.82});
                for(double X:{11.96,23.96,33.58}) Brazier({X,4.43*S,0.});
                Block({44.,2.64*S,2.1},{.92,.92,2.5});
                Flame({44.,2.64*S,3.24},132.f,6.2f);
                Flame({39.2,2.83*S,2.35},72.f,5.3f);
                Flame({1.34,3.9*S,2.5},81.f,6.f);
            }

            Kit.Add(TEXT("ValeSeatCrest"),{3.,11.46,5.97},90.);
            Kit.Add(TEXT("ValeFeastWheel"),{9.,0.,4.58});
            Flame({9.,0.,5.65},186.f,8.2f);
            Downlight({9.,0.,4.48},{9.,0.,.1},242.f,9.7f,71.f);
            for(double X:{18.,30.})
            {
                Kit.Add(TEXT("ValeGrandCorona"),{X,0.,11.3});
                Flame({X,0.,13.05},538.f,10.9f);
                Downlight({X,0.,11.12},{X,0.,.1},1064.f,17.8f,52.f);
            }
            // Let the side light pick out the carving. A strong frontal
            // wash flattens the recesses between the gilded branches.
            Window({46.03,0.,5.15},{40.,0.,2.},5.f,4.37f,{1.f,.49f,.205f},334.f,10.8f);
            Window({36.5,1.88,6.83},{40.,0.,3.1},3.4f,3.6f,{.8f,.77f,.72f},144.f,10.f);
            Shaft({35.,-4.41,12.},{39.8,0.,2.1},794.f,24.f,{1.f,.783f,.537f});
            for(double X:{9.,27.,39.}) Shaft({X,-11.,5.8},{X+2.,3.,0.},433.f,11.f,Pale);
            Window({3.,9.1,4.99},{3.,12.,2.1},1.87f,2.71f,Wax,232.f,7.f);
            Window({3.,-9.1,4.99},{3.,-12.,2.1},1.87f,2.71f,{.189f,.446f,.66f},183.f,7.f);
        }

        void Gallery()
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
                    const bool Passage=X==36. || (S>0. && X==24.);
                    Kit.Add(Passage?TEXT("ValeCourtDoor"):TEXT("ValeCourtWall"),{X+3.,12.*S,0.},S>0.?0.:180.);
                    Window({X+3.,S*11.03,Passage?7.61:6.91},{X+1.,2.*S,1.1},3.46f,5.6f,Pale,S>0.?268.f:395.f,16.9f);
                }
                if(X==48.) break;
                Kit.Add(TEXT("ValeCourtRoof"),{X,0.,0.});
                Kit.Add(TEXT("ValeCourtArcade"),{X,0.,0.});
            }
            // The two courses run across the gate vault. Leave a central
            // aisle along X=6 for the public stair and the west gallery.
            for(double S:{-1.,1.})
            {
                // A contrasting stone border leads past the shafts to the
                // apartments. Bracket lamps mark alternate arcade bays.
                for(double X=0.;X<48.;X+=6.)
                    Kit.Add(TEXT("ValeFeastBorder"),{X,10.06*S,0.},0.,{1.,.538,1.});
                for(double X:{6.,18.,30.,42.})
                {
                    Kit.Add(TEXT("ValeStairSconce"),{X,8.795*S,2.55},S>0.?180.:0.);
                    Flame({X,9.13*S,2.71},66.f,4.51f);
                    Kit.Add(TEXT("ValeSeatCrest"),{X,8.61*S,4.27},-90.*S,{.68,.68,.68});
                }
                for(double X:{3.,9.})
                {
                    const bool Supper=(X==3.)==(S>0.);
                    Kit.Add(Supper?TEXT("ValeFeastSupper"):TEXT("ValeFeastBoard"),{X,3.*S,0.},S*90.);
                    Block({X,3.*S,.447},{2.53,5.99,.894});
                    Flame({X,S*(3.+(Supper?-1.21:1.14)),1.681},32.f,4.1f);
                }
                Kit.Add(TEXT("ValeFeastWheel"),{6.,4.4*S,5.61});
                Flame({6.,4.4*S,6.75},214.f,9.6f);
                for(double X:{12.,24.,36.,42.})
                    Kit.Add(TEXT("ValeSeatStandard"),{X,7.85*S,9.1},S>0.?0.:180.);
                for(double X:{12.,24.,36.})
                    Window({X,S*3.75,8.2},{X,S*7.9,9.7},4.4f,3.57f,Wax,103.f,11.f);
            }
            Window({46.4,0.,12.5},{30.,0.,3.},7.f,8.8f,Pale,1310.f,31.f);
            Window({2.2,0.,8.},{6.,0.,.6},6.f,5.f,Pale,821.f,15.f);
            Downlight({6.,0.,6.6},{6.,0.,.7},579.f,12.f,58.f);
            for(double X:{9.,21.,33.,43.})
            {
                Window({X,0.,10.94},{X,0.,18.},5.f,5.f,Pale,708.f,15.f);
                Window({X,0.,12.3},{X,0.,2.3},5.f,6.f,Pale,407.f,19.f);
            }
            for(double X:{9.,21.,33.}) Shaft({X,-10.97,9.1},{X+4.,6.,-4.},741.f,9.7f,Pale);
            Shaft({46.,-3.36,13.6},{31.,2.4,-8.},1108.f,10.1f,Pale);
        }

        void CliffCourt()
        {
            // Local datum at the outside face of the dungeon gate. Positive
            // Y looks out over the ravine, with the stairs directly behind.
            const V Gate(27.,12.,0.);
            Kit.Add(TEXT("ValeYardRelics"),Gate);
            Kit.Add(TEXT("ValeYardOssuary"),Gate);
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
            const V GuardSize=V(.67,.65,1.92)*UCourtWatch::Stature;
            Block(Gate+V(-.62,8.,.48+GuardSize.Z*.5),GuardSize);
            Block(Gate+V(1.88,8.65,.73),{.5,.53,.51});
            // Reflected daylight under the projecting stone gallery.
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
                    const bool Entry=X==27. || (X==33. && S<0.);
                    const bool Open=S>0.?(X==15. || X==33.):(X==9. || X==39.);
                    Kit.Add(Entry?TEXT("ValeGaolEntry"):Open?TEXT("ValeGaolOpen"):TEXT("ValeGaolCell"),
                            {X,S*5.5,0.},S>0.?0.:180.);
                    if(Open)
                    {
                        for(double D:{-2.,2.}) Block({X+D,S*5.5,2.},{2.,.66,4.});
                        Block({X+.95*S,6.46*S,1.25},{.257,1.84,2.5});
                        Block({X,S*5.5,3.405},{2.,.18,1.67});
                        Block({X-2.02*S,9.7*S,.38},{1.27,2.42,.76});
                    }
                    else if(!Entry) Block({X,S*5.5,2.9},{6.,.697,5.8});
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
            // The service cross-passage meets the stair and the two ranges
            // without sending the household through either locked ward.
            // The open leaves swing into the wards, clear of this passage.
            for(double End:{-1.,1.})
            {
                const double X=30.+6.*End;
                Kit.Add(TEXT("ValeGaolWard"),{X,0.,0.},End<0.?180.:0.);
                for(double S:{-1.,1.})
                {
                    Block({X,3.52*S,3.9},{.758,3.96,7.8});
                    Block({X+End*1.195,1.566*S,1.18},{1.627,.255,2.36});
                }
                Block({X,0.,5.186},{.328,3.1,5.71});
                Window({X-End*2.03,0.,3.18},{X,0.,1.8},2.45f,1.65f,Wax,69.f,5.6f);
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

void AGroundsMode::BuildWestCliff()
{
    const FVector Base=BlackKeep::StageOrigin();
    auto* Ward=SpawnStaticGroup(Base,{0.,180.,0.});
    auto* Material=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_Keep.M_Keep"));
    check(Material);
    YardFinish=UMaterialInstanceDynamic::Create(Material,Ward);
    YardFinish->SetVectorParameterValue(TEXT("Origin"),FLinearColor(Base.X,Base.Y,Base.Z,1.125f));
    // Layer 1.25 reads the skin stream in linear colour and anchors
    // procedural details to the undistorted bind pose.
    GuardSkin=UMaterialInstanceDynamic::Create(Material,Ward);
    GuardSkin->SetVectorParameterValue(TEXT("Origin"),FLinearColor(Base.X,Base.Y,Base.Z,1.25f));
    Masonry::FWorkshop Yard;
    for(const TCHAR* Name:{TEXT("ValeYardFlags"),TEXT("ValeYardGate"),TEXT("ValeYardEdge"),
                           TEXT("ValeYardStage"),TEXT("ValeYardScars"),TEXT("ValeYardRidge")})
        Yard.Add(FName(Name),{27.,12.,0.});
    Yard.Submit(Ward,YardFinish);

    // The postern is visible from the opposite bank with the house
    // unloaded. Keep its masonry throat and one dark vault in silhouette.
    // The complete furnished range takes over when the main doors open.
    const FVector Sill=BlackKeep::Hall()-FVector(0.,0.,Survey::KeepRise);
    PosternView=SpawnStaticGroup(Sill);
    auto* Shadow=UMaterialInstanceDynamic::Create(Material,PosternView);
    Shadow->SetVectorParameterValue(TEXT("Origin"),FLinearColor(Sill.X,Sill.Y,Sill.Z,1.f));
    Shadow->SetScalarParameterValue(TEXT("Daylight"),0.f);
    Masonry::FWorkshop Recess;
    Recess.Add(TEXT("ValeCellarBridge"),{21.,-37.84,0.});
    Recess.Add(TEXT("ValeCellarArch"),{21.,-36.64,0.},90.);
    Recess.Add(TEXT("ValeCellarBay"),{21.,-34.1,0.},0.,{1.,5.8/6.,1.});
    Recess.Add(TEXT("ValeCellarWall"),{21.,-31.2,0.},-90.);
    Recess.Add(TEXT("ValeCellarWall"),{18.,-34.1,0.});
    Recess.Add(TEXT("ValeCellarWall"),{24.,-34.1,0.},180.);
    Recess.Submit(PosternView,Shadow);
}

void AGroundsMode::PostExecutioner()
{
    if(CliffWatch) return;
    CliffWatch=SpawnStaticGroup(BlackKeep::StageOrigin(),{0.,180.,0.});
    BlackKeep::FStorey Deck(CliffWatch);
    Deck.CliffCourt();
    Deck.Kit.Submit(CliffWatch,YardFinish);
    UCourtWatch::Station(CliffWatch,{26.38,20.,.48},GuardSkin,YardFinish);
    LightKeep();
}

void AGroundsMode::ReleaseKeep()
{
    for(auto& Bay:KeepBays) Bay->Destroy();
    KeepBays.Reset();
    KeepMaterials.Reset();
    KeepStandards.Reset();
    CourtDraft=FKeepDraft{};
}

void AGroundsMode::BuildKeep(bool Preparing)
{
    using namespace BlackKeep;
    static const bool ExportPlan=FParse::Param(FCommandLine::Get(),TEXT("KeepPlan"));
    if(Preparing && (ExportPlan || KeepBays.Num()==BayCount)) return;
    const double Began=FPlatformTime::Seconds();
    const int32 Ready=KeepBays.Num();
    FString Plan;
    auto* Surface=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_Keep.M_Keep"));
    check(Surface);
    auto* Silk=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_KeepStandard.M_KeepStandard"));
    check(Silk);
    // If the walker beat the stream, finish just the remaining wings.
    for(int I=Ready;I<(Preparing?Ready+1:BayCount);++I)
    {
        const auto Bay=EBay(I);
        const bool Upper=Bay==Court || Bay==Lodgings;
        const FVector Base=Hall()+FVector(0.,0.,Upper?Survey::KeepRise:Bay==Prison?-Survey::KeepRise:0.);
        auto* Wing=SpawnStaticGroup(Base);
        if(Preparing)
        {
            Wing->SetActorHiddenInGame(true);
            Wing->SetActorEnableCollision(false);
        }
        KeepBays.Add(Wing);
        auto* Finish=UMaterialInstanceDynamic::Create(Surface,Wing);
        KeepMaterials.Add(Finish);
        // M_Keep follows the two helical flights in the PrivyStairs bay.
        static constexpr float Layer[BayCount]={0,2,1,-1,-2,.25f,0,2};
        Finish->SetVectorParameterValue(TEXT("Origin"),FLinearColor(Base.X,Base.Y,Base.Z,Layer[I]));
        FStorey Floor(Wing);
        switch(Bay)
        {
            case HallBay: Floor.Audience(); break;
            case Court: Floor.Gallery(); break;
            case Offices: Household(Floor); Turrets(Floor,false); break;
            case Lodgings: Chambers(Floor); Turrets(Floor,true); break;
            case Prison: Floor.Gaol(); Undercroft(Floor); break;
            case RoyalStair: Floor.Stair(1.); break;
            case PrisonStair: Floor.Stair(-1.); break;
            case PrivyStairs: Turnpike::Build(Floor); break;
            default: checkNoEntry();
        }
        // Pass actual placements to the offline contact and wear bake.
        // This includes every movable chair and repeated bay at its
        // authored angle. There is no duplicate floor plan in Python.
        if(ExportPlan && (Bay==HallBay || Bay==Offices || Upper || Bay==Prison))
        {
            const int LayerIndex=Upper?1:Bay==Prison?2:0;
            for(const auto& Pair:Floor.Kit.Models)
            for(const auto& Matrix:Pair.Value)
            {
                const auto Pos=Matrix.GetLocation()/Survey::WorldScale;
                const auto S=Matrix.GetScale3D();
                Plan+=FString::Printf(TEXT("%d,%s,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f\n"),
                    LayerIndex,*Pair.Key.ToString(),Pos.X,Pos.Y,Pos.Z,Matrix.Rotator().Yaw,S.X,S.Y,S.Z);
            }
        }
        Floor.Kit.Submit(Wing,Finish);
        // Keep WPO off the architecture. Only the instanced standards
        // need the dynamic material, with one driver per visible group.
        TInlineComponentArray<UHierarchicalInstancedStaticMeshComponent*> Groups(Wing);
        for(auto* Group:Groups)
        {
            if(Group->GetStaticMesh()->GetFName()!=TEXT("ValeSeatStandard")) continue;
            auto* Cloth=UMaterialInstanceDynamic::Create(Silk,Wing);
            Cloth->SetVectorParameterValue(TEXT("Origin"),FLinearColor(Base.X,Base.Y,Base.Z,Layer[I]));
            Group->SetBoundsScale(1.08f);
            Group->SetMaterial(0,Cloth);
            KeepStandards.Add(Cloth);
            KeepMaterials.Add(Cloth);
        }
        if(Preparing)
        {
            TInlineComponentArray<ULightComponent*> Lights(Wing);
            for(auto* Light:Lights) Light->SetVisibility(false);
        }
    }
    if(Preparing)
    {
        UE_LOG(LogTemp,Display,TEXT("KEEP_PREPARE wing=%d %.2f ms"),Ready,1000.*(FPlatformTime::Seconds()-Began));
        return;
    }
    for(int I=0;I<Ready;++I) KeepBays[I]->SetActorEnableCollision(true);
    UE_LOG(LogTemp,Display,TEXT("KEEP_PREPARED %d/%d wings"),Ready,int(BayCount));
    if(ExportPlan)
    {
        const FString Path=FPaths::ProjectSavedDir()/TEXT("KeepPlan.csv");
        if(!FFileHelper::SaveStringToFile(Plan,*Path,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
            UE_LOG(LogTemp,Error,TEXT("Could not save %s"),*Path);
    }
    PostExecutioner();
#if WITH_EDITOR
    if(!Surface->IsComplete()) Surface->EnsureIsComplete();
    if(!Silk->IsComplete()) Silk->EnsureIsComplete();
#endif
    LightKeep();
    UpdateKeep({-Survey::GateDepth,0.,1.});
}

void AGroundsMode::UpdateKeep(FVector P)
{
    using namespace BlackKeep;
    // Keep the real sun and sky on the court and the forecourt. A short
    // transition down the vaulted passage brings in the damp cellar air.
    const float Yard=P.Z< -4.?FMath::SmoothStep(30.f,39.5f,float(-P.Y)):0.f;
    const float Porch=FMath::SmoothStep(0.f,1.f,float(-P.X/Survey::GateDepth));
    const float Outside=FMath::Max(Yard,Porch);
    const bool Night=CurrentSky==Roam::ESky::Night;
    const bool Grey=CurrentSky==Roam::ESky::Overcast;
    // The capture above the burgh does not account for the masonry
    // overhead. Fade skylight in at the gatehouse and the postern.
    const float OpenSky=Grey?1.12f:Night?3.04f:2.26f;
    SkyLight->SetIntensity(OpenSky*FMath::Lerp(.034f,1.f,Outside));
    const FLinearColor Air=Night?FLinearColor(.016f,.029f,.046f):Grey?
        FLinearColor(.176f,.218f,.241f):FLinearColor(.187f,.241f,.326f);
    Haze->SetRelativeLocation(FVector(0.,0.,FMath::Lerp(Hall().Z,74.,double(Outside))*Survey::WorldScale));
    Haze->SetVolumetricFogDistance(FMath::Lerp(6530.f,26400.f,Outside));
    Haze->SetFogHeightFalloff(FMath::Lerp(.34f,.024f,Outside));
    Haze->SetFogDensity(FMath::Lerp(.077f,Grey?.036f:Night?.020f:.0265f,Outside));
    Haze->SetStartDistance(700.f*Outside);
    Haze->SetFogInscatteringColor(FMath::Lerp(FLinearColor(.022f,.036f,.055f),Air,Outside));
    // The audience floor and gallery now share one open volume. Only
    // the enclosed west stair can hide the entire hall from view.
    const bool WestFlight=P.Y< -11.52 && P.Y> -18.8 && P.X<30.2 && P.Z<5.;
    const bool Below=WestFlight?P.X>11.:P.Z< -4.;
    const bool HallVisible=WestFlight?P.X<19.:!Below;
    // Each passage crosses from |Y|=12 to 19.2 at X=39. Even a ray
    // grazing both opposite jambs (X=37.2, 40.8) cannot see the first
    // apartment from X < 25.2 within the central block. Wake it early.
    const bool Ranges=HallVisible && (P.X>20. || FMath::Abs(P.Y)>11.5);
    const bool Show[BayCount]={HallVisible,HallVisible,Below,HallVisible,true,Ranges,Ranges,Ranges};
    if(HallVisible && KeepStandards.Num())
    {
        const FLinearColor A=CourtDraft.Left,B=CourtDraft.Right;
        CourtDraft.Advance(GetWorld()->GetDeltaSeconds(),(Grey?1.18f:.91f)+.42f*Porch);
        for(auto& Cloth:KeepStandards)
        {
            Cloth->SetVectorParameterValue(TEXT("LastLeft"),A);
            Cloth->SetVectorParameterValue(TEXT("LastRight"),B);
            Cloth->SetVectorParameterValue(TEXT("ClothLeft"),CourtDraft.Left);
            Cloth->SetVectorParameterValue(TEXT("ClothRight"),CourtDraft.Right);
        }
    }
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
    if(YardFinish) YardFinish->SetScalarParameterValue(TEXT("Daylight"),Day);
    if(GuardSkin) GuardSkin->SetScalarParameterValue(TEXT("Daylight"),Day);
    for(auto& M:KeepMaterials) M->SetScalarParameterValue(TEXT("Daylight"),Day);
    auto Illuminate=[Day](AActor* Wing)
    {
        TInlineComponentArray<ULightComponent*> Lights(Wing);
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
    };
    for(auto& Wing:KeepBays) Illuminate(Wing);
    if(CliffWatch) Illuminate(CliffWatch);
}
