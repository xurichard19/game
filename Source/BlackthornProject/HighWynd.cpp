#include "Masonry.h"
#include "Workshop.h"
#include "Components/PointLightComponent.h"
#include "Components/RectLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/BoxComponent.h"
#include "Components/PostProcessComponent.h"
#include "Components/LocalFogVolumeComponent.h"

namespace Masonry
{
    namespace
    {
        using Survey::WyndYaw;
        const V& D=Survey::WyndForward;
        const V& R=Survey::WyndRight;
        V At(double Along,double Right,double Height=0.)
        {
            return Survey::WyndBase+D*Along+R*Right+Z*Height;
        }
        constexpr int Ashlar=13, Wet=14, Brass=25, Granite=26;
        const FColor Grey(130,127,120), Coal(82,81,82), Honey(218,132,52);
        struct Street
        {
            AActor* Owner;
            FWorkshop& Kit;
            TArray<Survey::FTownPlot>& Plots;
            Batch Hard, Ornament, Glasswork, Guard;
            FRandomStream Seed{1624};

            // A short-range cone casts the silhouettes of the sign, chairs and
            // tracery. Only the two primary lanterns need shadow maps.
            enum class ESource { Lantern, Wick, Inn };
            void Light(V Point,float Power,float Radius,V Aim=V::ZeroVector,ESource Source=ESource::Lantern)
            {
                const bool Focus=!Aim.IsZero();
                const bool Candle=Source==ESource::Wick;
                UPointLightComponent* L;
                if(Focus)
                {
                    auto* Spot=NewObject<USpotLightComponent>(Owner);
                    Spot->SetInnerConeAngle(33.f);
                    Spot->SetOuterConeAngle(76.f);
                    Spot->SetRelativeRotation(Aim.Rotation());
                    Spot->SetShadowBias(.35f);
                    Spot->ShadowResolutionScale=.68f;
                    // The inn has baked contact detail. A second screen
                    // trace at centimetre scale picks out individual triangles.
                    Spot->ContactShadowLength=Source==ESource::Inn?0.f:.021f;
                    L=Spot;
                }
                else L=NewObject<UPointLightComponent>(Owner);
                L->SetupAttachment(Owner->GetRootComponent());
                L->SetMobility(EComponentMobility::Movable);
                L->SetRelativeLocation(Point*100.);
                L->SetIntensityUnits(ELightUnits::Lumens);
                L->SetIntensity(Power);
                L->SetLightColor(FLinearColor(1.f,.505f,.132f),false);
                L->SetSourceRadius(Candle?1.05f:(Focus?6.f:13.f));
                if(Candle)
                {
                    L->SetLightColor(FLinearColor(1.f,.412f,.114f),false);
                    L->SetSpecularScale(.43f);
                }
                L->SetAttenuationRadius(Radius*100.);
                L->SetCastShadows(Focus);
                L->SetMaxDrawDistance(Focus?4700.f:8700.f);
                L->SetMaxDistanceFadeRange(1850.f);
                L->SetVolumetricScatteringIntensity(.44f);
                L->RegisterComponent();
            }
            void Lantern(V P,double Scale,float Lumens)
            {
                const double Size=Scale*2.37;
                Kit.Add(TEXT("WyndLantern"),P,0.,V(Size));
                const int32 Base=Glasswork.Pos.Num();
                Glasswork.Rod(P+Z*(.066*Size),P+Z*(.36*Size),.096*Size,.107*Size,Honey,37,8);
                for(int32 J=Base;J<Glasswork.Pos.Num();J++)
                    Glasswork.UV[J].Y=(Glasswork.Pos[J].Z-P.Z*100.-6.6*Size)/(29.4*Size);
                Light(P+Z*(.213*Size),Lumens,6.25f);
            }
            void Votives(V Ledge)
            {
                // Three beeswax candles share one light. Their saucers catch the
                // running wax and overlap the coping slightly to avoid a gap.
                for(int I=0;I<3;I++)
                {
                    V P=Ledge+D*((I-1)*.165)+R*(.023-I*.018);
                    double H=I==1?.229:(I==0?.11:.153);
                    Ornament.Round(P-Z*.01,.074,.024,Trim,Brass,12);
                    Ornament.Round(P+Z*.012,.043,H,FColor(202,175,119),24,14);
                    V Wick=P+Z*(H+.009);
                    Ornament.Round(Wick,.006,.021,Coal,34,6);
                    Glasswork.Rod(Wick+Z*.014,Wick+Z*.047,.007,.019,Honey,15,7);
                    Glasswork.Rod(Wick+Z*.047,Wick+Z*.118-D*.022,.019,0.,Honey,15,7);
                }
                Light(Ledge-R*.154+Z*.192,24.f,2.68f);
            }
            // Keep the cost of detailed reflections and indirect light in the lane.
            void StreetLight()
            {
                auto* Zone=NewObject<UBoxComponent>(Owner);
                Zone->SetupAttachment(Owner->GetRootComponent());
                Zone->SetCollisionEnabled(ECollisionEnabled::NoCollision);
                Zone->SetGenerateOverlapEvents(false);
                Zone->SetCanEverAffectNavigation(false);
                Zone->SetRelativeLocation(At(17.,0.,3.5)*100.);
                Zone->SetRelativeRotation(FRotator(0.,WyndYaw,0.));
                Zone->SetBoxExtent(V(2330.,880.,760.));
                Zone->RegisterComponent();
                auto* Exposure=NewObject<UPostProcessComponent>(Owner);
                Exposure->SetupAttachment(Zone);
                Exposure->bUnbound=false;
                Exposure->Priority=5;
                Exposure->BlendRadius=1150.f;
                auto& G=Exposure->Settings;
                G.bOverride_DynamicGlobalIlluminationMethod=true;
                G.DynamicGlobalIlluminationMethod=EDynamicGlobalIlluminationMethod::ScreenSpace;
                G.bOverride_ScreenSpaceReflectionQuality=true;
                G.ScreenSpaceReflectionQuality=88.f;
                G.bOverride_ScreenSpaceReflectionIntensity=true;
                G.ScreenSpaceReflectionIntensity=97.f;
                G.bOverride_ColorSaturation=true;
                G.ColorSaturation=FVector4(1.,1.,1.,.83);
                G.bOverride_ColorGammaShadows=true;
                G.ColorGammaShadows=FVector4(.965,1.,1.018,1.);
                G.bOverride_LocalExposureDetailStrength=true;
                G.LocalExposureDetailStrength=1.14f;
                G.bOverride_BloomIntensity=true;
                G.BloomIntensity=.93f;
                G.bOverride_DepthOfFieldFocalDistance=true;
                G.DepthOfFieldFocalDistance=740.f;
                G.bOverride_DepthOfFieldFstop=true;
                G.DepthOfFieldFstop=4.8f;
                Exposure->RegisterComponent();

                // A thin wisp on the slope below the terrace gives the eye
                // distance cues between the parapet, roofs and high church.
                auto* Veil=NewObject<ULocalFogVolumeComponent>(Owner);
                Veil->SetupAttachment(Owner->GetRootComponent());
                Veil->SetRelativeLocation(At(76.,31.,-5.)*100.);
                Veil->SetRelativeScale3D(V(10.5));
                Veil->SetRadialFogExtinction(.039f);
                Veil->SetHeightFogExtinction(.149f);
                Veil->SetHeightFogFalloff(3.8f);
                Veil->SetFogAlbedo(FLinearColor(.38f,.49f,.58f));
                Veil->RegisterComponent();
            }
            void Inn()
            {
                const V Wall=At(6.4,-3.1,.107);
                Hard.Block(Wall-R*4.04-Z*1.1,D*5.01,R*4.,12.47,Grey,Ashlar);
                Plots.Add({Wall-R*4.,R,5.,4.});
                Kit.Add(TEXT("MoonInn"),Wall,WyndYaw+90.);
                V Sign=Wall+D*.44+R*1.277+Z*3.73;
                Kit.Add(TEXT("Crescent"),Sign,WyndYaw+180.);
                Light(Sign-D*.58-Z*.32,16.f,1.56f);
                V Table=Wall+R*.966-D*.12;
                Kit.Add(TEXT("Supper"),Table,WyndYaw+90.);
                Guard.Block(Table,D*1.01,R*.53,.91,Stone);
                V Wick=Table+Z*1.108;
                const int32 Start=Glasswork.Pos.Num();
                const V Bulb=Wick+Z*.012, Neck=Wick+Z*.026+D*.002;
                Glasswork.Rod(Wick-Z*.004,Bulb,.004,.011,Honey,38,14);
                Glasswork.Rod(Bulb,Neck,.011,.008,Honey,38,14);
                Glasswork.Rod(Neck,Wick+Z*.051+D*.006,.008,0.,Honey,38,14);
                for(int32 I=Start;I<Glasswork.Pos.Num();I++)
                    Glasswork.UV[I].Y=(Glasswork.Pos[I].Z-Wick.Z*100.+.4)/5.5;
                Light(Wick+Z*.035,1.5f,1.13f,V::ZeroVector,ESource::Wick);
                // A soft reflection of the sky from the open side of the
                // terrace. Fade it out before the table needs its distant LOD.
                auto* Fill=NewObject<URectLightComponent>(Owner);
                Fill->SetupAttachment(Owner->GetRootComponent());
                Fill->SetMobility(EComponentMobility::Movable);
                V Bounce=R*.96+D*.41+Z*.34;
                Fill->SetRelativeLocation((Table+Z*.85+Bounce)*100.);
                Fill->SetRelativeRotation((-Bounce).Rotation());
                Fill->SetSourceWidth(91.f);
                Fill->SetSourceHeight(61.f);
                Fill->SetIntensityUnits(ELightUnits::Lumens);
                Fill->SetIntensity(4.1f);
                Fill->SetLightColor(FLinearColor(.54f,.71f,1.f),false);
                Fill->SetAttenuationRadius(175.f);
                Fill->SetCastShadows(false);
                Fill->SetMaxDrawDistance(1050.f);
                Fill->SetMaxDistanceFadeRange(320.f);
                Fill->RegisterComponent();
                Light(Wall+D*2.18+R*.76+Z*1.5,77.f,4.6f);
                const V Hook=Wall-D*.9+R*.593+Z*2.14;
                Lantern(Hook,.61,77.f);
                Light(Hook-Z*.069+D*.16,192.f,6.85f,D*.35+R*.51-Z,ESource::Inn);
                Kit.Add(TEXT("WyndIvy"),Wall-D*3.71+R*.11+Z*3.68,WyndYaw+90.,V(1.32,1.78,1.26));
                Kit.Add(TEXT("WyndIvy"),Wall+D*1.01+R*.13+Z*3.54,WyndYaw+90.,V(1.,.74,.51));
                Kit.Add(TEXT("WyndIvy"),Wall+D*3.89+R*.13+Z*3.61,WyndYaw+90.,V(1.,1.27,1.48));
                Ornament.Rod(Hook+Z*.88,Hook+Z*.88-R*.78,.034,.046,Iron,Carved);
                Ornament.Rod(Hook+Z*.88,Hook+Z*.57-R*.67,.024,.034,Iron,Carved);
                // Keep the glass behind the metal cames on the three sides of the oriel.
                V Pane[]={Wall+D*.29,Wall-D*.47+R*1.08,Wall-D*2.73+R*1.08,Wall-D*3.49};
                for(int I=0;I<3;I++)
                {
                    V A=Pane[I]-R*.014, B=Pane[I+1]-R*.014;
                    Glasswork.Quad(A+Z*4.69,B+Z*4.69,B+Z*6.59,A+Z*6.59,Honey,23);
                }
                for(auto H:{FVector2D(.92,2.56),FVector2D(4.69,6.59)})
                {
                    V A=Wall+D*1.36+R*.025,B=A+D*1.76;
                    Glasswork.Quad(A+Z*H.X,B+Z*H.X,B+Z*H.Y,A+Z*H.Y,FColor(173,110,58),23);
                }
                Ornament.Block(Wall-D*2.4+R*.24,D*1.17,R*.29,.146,Stone,Wet);
                for(double H:{.02,3.52,7.07,10.83})
                    Ornament.Block(Wall+Z*H-R*.058,D*5.08,R*.147,.18,Stone,Carved);
                for(int I=-2;I<=2;I++)
                {
                    V P=Wall+D*(I*1.95);
                    Ornament.Block(P+Z*7.29,D*.084,R*.146,3.62,Bark,20);
                    Kit.Add(TEXT("ArchFrame"),P+Z*7.92,WyndYaw+90.,V(.8,.91,.44));
                }
            }

            void Post(V A,double H=1.16)
            {
                Kit.Add(TEXT("WyndPost"),A,WyndYaw,V(1.,1.,(H+.09)/1.25));
            }
            void Rail(V A,V B)
            {
                V Delta=B-A, U=Delta.GetSafeNormal(), N=Z^U;
                int Count=FMath::Max(1,FMath::RoundToInt(Delta.Size()/2.4));
                for(int J=0;J<Count;J++)
                {
                    const V Mid=A+Delta*((J+.5)/Count);
                    Kit.Add(TEXT("WyndRail"),Mid,U.Rotation().Yaw-90.,V(1.,Delta.Size()/(2.4*Count),1.));
                    if(J && J%2==0) Post(A+Delta*(J/double(Count)));
                }
                Guard.Block((A+B)*.5,U*(Delta.Size()*.5),N*.14,2.5,Stone);
            }
            void Crossing()
            {
                constexpr double Span=.84, Deck=5.58*Span;
                V Q=At(20.,-2.16);
                Kit.Add(TEXT("WyndIvy"),Q-R*3.24-D*.12+Z*4.75,WyndYaw+180.,V(1.,1.88,1.67));
                Kit.Add(TEXT("WyndIvy"),Q-R*2.5-D*.13+Z*4.71,WyndYaw+180.,V(1.,1.89,.52));
                Kit.Add(TEXT("WyndIvy"),Q+R*2.68-D*.11+Z*4.73,WyndYaw+180.,V(1.,1.37,1.24));
                Kit.Add(TEXT("WyndIvy"),Q+R*3.28-D*.14+Z*4.75,WyndYaw+180.,V(1.,.89,.43));
                Kit.Add(TEXT("WyndArch"),Q,WyndYaw+180.,V(1.,Span,Span));
                Glasswork.Rod(Q+Z*(6.19*Span)+D*.065,Q+Z*(6.19*Span)+D*.069,.735*Span,0.,Honey,23,48);
                Light(Q+Z*(6.25*Span)-D*.54,23.f,2.7f);
                Guard.Block(Q+D+Z*(Deck-.5),D*1.02,R*(5.4*Span),.5,Stone);
                for(double S:{-1.,1.})
                {
                    V Pier=Q+R*(S*4.22*Span);
                    Guard.Block(Pier+D,D*1.03,R*(1.2*Span),Deck,Stone);
                    Guard.Block(Q+D+Z*Deck+D*.94*S,D*.095,R*(5.43*Span),2.5,Stone);
                    V Foot=Pier-D*.56;
                    Post(Foot,1.42);
                    Lantern(Foot+Z*1.524,.53,189.f);
                    if(S>0.) Light(Foot-D*.16+Z*1.47,309.f,6.1f,-D*.24-R*.63-Z);
                }
                // A raised landing and steps on the right, then a return stair
                // beyond the arch reaches the walk on top of the vault.
                Hard.Block(At(8.25,4.75,-7.),D*2.25,R*2.31,7.89,Stone,13);
                for(int I=0;I<5;I++)
                    Hard.Block(At(4.18+.4*I,4.75,-1.1),D*.206,R*2.31,1.278+I*.178,Grey,Wet);
                Rail(At(6.,2.44,.89),At(10.5,2.44,.89));
                Rail(At(6.,7.06,.89),At(10.5,7.06,.89));
                Rail(At(10.5,2.44,.89),At(10.5,7.06,.89));
                Post(At(6.,2.44,.89));
                Post(At(10.5,2.44,.89));
                Post(At(6.,7.06,.89));
                Lantern(At(10.5,2.44,2.14),.46,148.f);
                const V Mast=At(5.97,4.51,.89);
                Ornament.Round(Mast,.057,4.41,Iron,Carved,9);
                Ornament.Rod(Mast+Z*4.41,Mast+Z*4.77,.116,0.,Trim,Brass,8);
                Kit.Add(TEXT("Banner"),Mast-R*.55+Z*3.51,WyndYaw+180.);
                Rail(At(10.51,2.44),At(19.94,1.83));
                Rail(At(-16.,2.44),At(3.96,2.44));
                Post(At(4.,2.44));
                Kit.Add(TEXT("WyndUrn"),At(4.,2.44,1.25),WyndYaw+142.,V(1.18));
                Votives(At(6.,2.44,2.14));
                Votives(At(11.7,2.36,.91));
                Kit.Add(TEXT("WyndUrn"),At(6.,7.06,2.14),WyndYaw+176.);
                Kit.Add(TEXT("WyndIvy"),At(8.6,2.27,1.79),WyndYaw-90.,V(1.,1.68,.89));
                Kit.Add(TEXT("WyndIvy"),At(15.1,1.97,.95),WyndYaw-86.,V(1.,1.1,.63));
                Hard.Block(At(21.,2.47,-8.),D*1.01,R*1.09,8.+Deck,Stone,13);
                for(double H:{.14,Deck-.4,Deck-.17})
                    Ornament.Block(At(21.,2.47,H),D*1.11,R*1.17,.14,Trim,Carved);
                Kit.Add(TEXT("ArchFrame"),At(19.96,2.66,.44),WyndYaw+180.,V(.73,.81,.69));
                Ornament.Block(At(19.97,2.66,.42),D*.047,R*.436,3.034,Coal,Carved);
                Rail(At(20.,2.34,Deck),At(20.,3.56,Deck));
                for(int I=0;I<32;I++)
                {
                    V P=At(22.185+I*.37,2.47);
                    double H=(31-I)*Deck/32.;
                    Hard.Block(P-Z*9.,D*.187,R*1.09,9.+H,Grey,Wet);
                    for(double S:{1.,-1.})
                    {
                        V Edge=P+R*1.055*S+Z*H;
                        Ornament.Block(Edge,D*.188,R*.13,.88,Stone,13);
                        Ornament.Block(Edge+Z*.88,D*.19,R*.167,.13,Trim,Wet);
                        Guard.Block(Edge,D*.19,R*.13,2.38,Stone);
                    }
                }
                Rail(At(20.,3.56,Deck),At(22.,3.56,Deck));
                Guard.Block(At(21.,-6.64,Deck),D*1.04,R*.1,2.6,Stone);
            }
            // Walking collision stays smooth. The shallow bed below the setts
            // catches lamplight where the worn tracks dip under the water.
            void Paving()
            {
                // Each slab shares its seventeen vertices between all 24 triangles.
                // Reserve the whole approach once so the arrays need no growth copies.
                constexpr int ExpectedSlabs=3000;
                Ornament.Pos.Reserve(ExpectedSlabs*17);
                Ornament.UV.Reserve(ExpectedSlabs*17);
                Ornament.Normals.Reserve(ExpectedSlabs*17);
                Ornament.Paint.Reserve(ExpectedSlabs*17);
                Ornament.Indices.Reserve(ExpectedSlabs*72);
                constexpr int Limestone=32, WroughtIron=34, Rainwater=36;
                constexpr double Start=-2.96, Arch=19.92;
                Hard.Block(At(11.,-3.3,-1.2),D*26.,R*5.74,1.2,Coal,21);
                Hard.Block(At(29.5,4.14,-14.),D*7.5,R*1.7,14.,Stone,21);
                FRandomStream Cut(5489);

                // Eight hand-cut corners around a slightly crowned face. The
                // material takes its normals from the surface derivatives, so
                // the bevel and face share their vertices even at sharp edges.
                auto Slab=[&](V A,V B,V C,V E,double Bed,double H,FColor Tint,int Style,double Film=0.)
                {
                    const V Corners[]={A,B,C,E};
                    const int32 Base=Ornament.Pos.Num();
                    const FColor Edge(Tint.R*5/8,Tint.G*5/8,Tint.B*5/8);
                    for(int K=0;K<4;K++)
                    {
                        const V P=Corners[K];
                        V U=(Corners[(K+3)%4]-P).GetSafeNormal();
                        V W=(Corners[(K+1)%4]-P).GetSafeNormal();
                        const double Gap=Cut.FRandRange(.002f,.004f);
                        const double Lip=Cut.FRandRange(.007f,.014f);
                        for(int J=0;J<2;J++)
                        {
                            const double Chip=Cut.FRandRange(.011f,.027f);
                            Ornament.Push(P+U*Chip+W*Gap+Z*Bed,Z,Edge,Style,Film);
                            Ornament.Push(P+U*(Chip+.005)+W*Lip+Z*(H+Cut.FRandRange(-.0018f,.0018f)),Z,Tint,Style,Film);
                            Swap(U,W);
                        }
                    }
                    const int32 Crown=Ornament.Push((A+B+C+E)*.25+Z*(H+.0018),Z,Tint,Style,Film);
                    for(int K=0;K<8;K++)
                    {
                        const int32 I=Base+2*K, J=Base+2*((K+1)%8);
                        Ornament.Indices.Append({I,J+1,J, I,I+1,J+1, I+1,Crown,J+1});
                    }
                };

                auto Kerb=[](double X0){ return -1.457-1.39*Survey::Fade(9.,17.,X0); };
                for(int I=0;I<44;I++)
                {
                    const double X0=Start+.52*I, X1=X0+.52;
                    const V A=At(X0,Kerb(X0)), B=At(X1,Kerb(X1));
                    const V U=B-A;
                    // Match the cut of the pavement to the curved inn frontage.
                    Hard.Quad(A-R*1.86+Z*.104,B-R*1.86+Z*.104,B+Z*.104,A+Z*.104,Coal,Limestone);
                    Hard.Quad(B,A,A+Z*.104,B+Z*.104,Coal,Limestone);
                    for(int J=0;J<3;J++)
                    {
                        V W=R*(.206+.55*J);
                        Slab(A-W-R*.55,B-W-R*.55,B-W,A-W,.102,.108,Stone,Limestone);
                    }
                    Slab(A-R*.206,B-R*.206,B,A,.007,.124,Grey,Limestone);
                    Slab(A+R*.18,B+R*.18,B+R*.25,A+R*.25,.008,.024,Grey,Limestone);
                    if(I==14 || I==26 || I==37)
                    {
                        const V P=A+U*.5+R*.09+Z*.013;
                        Ornament.Block(P,U*.497,R*.089,.004,Iron,WroughtIron);
                        for(double S:{-1.,1.})
                        {
                            V RailBase=P+R*(S*.071);
                            Ornament.Block(RailBase,U*.493,R*.012,.014,Coal,WroughtIron);
                            for(double T:{-.425,.425})
                                Ornament.Round(RailBase+U*T+Z*.014,.009,.004,FColor(145,111,72),Brass,6);
                        }
                        for(int K=-6;K<=6;K++)
                            Ornament.Block(P+U*(K*.073),U*.017,R*.06,.012,Coal,WroughtIron);
                    }
                }

                // Bow the courses toward the arch. Both edges share a single
                // mapping so adjacent rows meet as the street widens.
                auto Site=[&](double X0,double T,bool Beyond)
                {
                    if(Beyond) return At(X0,FMath::Lerp(-5.1,1.39,T));
                    const double Bow=(.43+.08*FMath::Sin(X0*.95))*Survey::Fade(0.,1.4,FMath::Min(X0-Start,Arch-X0));
                    const double U=X0+4.*T*(1.-T)*Bow;
                    return At(U,FMath::Lerp(Kerb(U)+.25,2.434,T));
                };
                for(bool Beyond:{false,true})
                {
                    const double Stop=Beyond?29.15:Arch;
                    double X0=Beyond?Arch:Start;
                    while(X0<Stop)
                    {
                        const double Depth=Beyond?.264:Cut.FRandRange(.153f,.189f);
                        const double X1=(X0+Depth+.122>Stop)?Stop:X0+Depth;
                        const double Width=Beyond?6.49:2.184-Kerb(X0);
                        const double Rut=.073*FMath::Sin(X0*1.53)+.052*FMath::Sin(X0*.72);
                        const double Left=Beyond?-5.1:Kerb(X0), Right=Beyond?1.39:2.437;
                        const V Lift=Z*.012;
                        Ornament.Quad(At(X0,Left)+Lift,At(X1,Beyond?Left:Kerb(X1))+Lift,
                            At(X1,Right)+Lift,At(X0,Right)+Lift,FColor(68,65,59),Rainwater);
                        double T=0.;
                        V A=Site(X0,T,Beyond), B=Site(X1,T,Beyond);
                        while(T<1.)
                        {
                            const double W=Beyond?Cut.FRandRange(.33f,.48f):Cut.FRandRange(.209f,.331f);
                            const double Next=(1.-T)*Width<W+.134?1.:T+W/Width;
                            V C=Site(X1,Next,Beyond), E=Site(X0,Next,Beyond);
                            const double Across=(T+Next-1.)*Width*.5;
                            const double Track=FMath::Abs(FMath::Abs(Across-Rut)-.71);
                            const double Water=1.-Survey::Fade(.03,.34,Track);
                            const double H=.024-.010*Water-.0012*FMath::Abs(Across)+Cut.FRandRange(-.002f,.004f);
                            const int G=Cut.RandRange(87,123), Warm=Cut.RandRange(1,13);
                            Slab(A,B,C,E,.006,H,FColor(G+Warm,G,G-Warm*3/5),Granite,Water);
                            T=Next;
                            A=E;
                            B=C;
                        }
                        X0=X1;
                    }
                }
            }
            // Closed slate-roofed houses frame the arch and step down into the valley.
            void House(V P,V F,double Width,double H,bool Fine)
            {
                const V T=Z^F, U=F*3.52, W=T*Width, E=P+Z*H;
                const FColor Rock(Seed.RandRange(97,136),114,109);
                Plots.Add({P-U,F,Width,3.52});
                Hard.Block(P-U-Z*9.,U,W,H+9.,Rock,13);
                V Ridge=E+Z*(Width*1.29);
                for(double S:{-1.,1.})
                {
                    V J=E+W*S, G=J+T*S*.23-Z*.26;
                    Ornament.Quad(G+F*.28,Ridge+F*.28,Ridge-U*2.07,G-U*2.07,Slate,Roof);
                    Ornament.Rod(G+F*.28,Ridge+F*.28,.115,.115,Coal,Carved,6);
                    Ornament.Block(J-Z*(H+2.),T*.24,F*.16,H+2.,Stone,13);
                    for(int I=0;I<int((H-.35)/3.);I++)
                    {
                        V Pane=E+W*S*.47+F*.024-Z*(2.68+I*3.);
                        bool Lit=Seed.FRand()<.49;
                        V End=T*.53, Top=Z*1.65;
                        (Lit?Glasswork:Ornament).Quad(Pane-End,Pane+End,Pane+End+Top,Pane-End+Top,
                            Lit?FColor(216,122,52):Glass,Lit?23:Carved);
                        Ornament.Block(Pane-Z*.12,F*.19,T*.72,.14,Trim,Carved);
                        Ornament.Block(Pane,F*.061,T*.038,1.66,Bark,Wood);
                        if(Fine) Kit.Add(TEXT("ArchFrame"),Pane,F.Rotation().Yaw,V(.88,.86,.38));
                    }
                }
                Ornament.Triangle(E-W,E+W,Ridge,Rock,Ashlar);
                Ornament.Block(E-Z*.224,W,F*.183,.25,Stone,Carved);
                V Stub=Ridge-F*4.+W*.415;
                Ornament.Block(Stub-Z*2.8,F*.43,T*.36,3.55,Grey,Ashlar);
                Ornament.Block(Stub+Z*.74,F*.52,T*.44,.18,Trim,Carved);
                if(Fine)
                {
                    Kit.Add(TEXT("Skyline"),Ridge+F*.23);
                    // Projecting gable and carved verge stones catch the skylight.
                    for(double S:{-1.,1.})
                    {
                        V A=E+W*S;
                        Ornament.Rod(A+F*.19,Ridge+F*.19,.17,.126,Trim,32,8);
                        Ornament.Rod(A+F*.18-Z*.22,Ridge+F*.18-Z*.22,.067,.079,Stone,32,6);
                        for(int I=0;I<10;I++)
                        {
                            V Cap=A+F*.22+(Ridge-A)*(I*.097);
                            Ornament.Rod(Cap,Cap+Z*.32,.102,.031,Stone,32,5);
                        }
                        V Shaft=A+F*.11;
                        Ornament.Round(Shaft-Z*.66,.246,1.1,Stone,32,8);
                        Ornament.Round(Shaft+Z*.43,.286,.13,Trim,32,8);
                        Ornament.Rod(Shaft+Z*.56,Shaft+Z*2.29,.241,.012,Slate,Roof,8);
                        Kit.Add(TEXT("WyndIvy"),A+F*.16-Z*.05,F.Rotation().Yaw,V(1.,1.6,1.86));
                    }
                    for(double Ht=3.;Ht<H;Ht+=3.)
                        Ornament.Block(P+Z*Ht,W,F*.12,.16,Stone,Carved);
                    Ornament.Block(P+F*.045,F*.07,T*.81,2.56,Bark,20);
                    Kit.Add(TEXT("Portal"),P,F.Rotation().Yaw,V(.41,.43,.37));
                    const V Hook=P+F*.52+T*1.56+Z*2.11;
                    Lantern(Hook,.44,137.f);
                    Ornament.Rod(Hook+Z*.61,Hook+Z*.61-F*.58,.039,.039,Iron,Carved,6);
                    Ornament.Rod(Hook+Z*.61,Hook+Z*.27-F*.57,.024,.029,Iron,Carved,6);
                }
            }
            // Three leaded lancets above the upper landing step with the roof pitch.
            void Gable(V P)
            {
                for(int I=-3;I<=3;I++)
                    Kit.Add(TEXT("StringCourse"),P+R*I-Z*.18,WyndYaw+180.,V(1.,1.,.81));
                for(int I=-1;I<=1;I++)
                {
                    V Bottom=P+R*(I*1.019)+Z*.167;
                    double H=I==0?3.13:2.17;
                    V A=Bottom-R*.342, B=Bottom+R*.342;
                    Kit.Add(TEXT("ArchFrame"),Bottom,WyndYaw+180.,V(.89,.56,H/5.55));
                    V Spring=Z*(H*.782);
                    FColor Amber=I==0 ? Honey : FColor(158,92,35);
                    Glasswork.Quad(A,B,B+Spring,A+Spring,Amber,23);
                    Glasswork.Triangle(A+Spring,B+Spring,Bottom+Z*H,Amber,23);
                    Ornament.Block(Bottom-D*.053,D*.049,R*.024,H*.81,Iron,34);
                    for(double S:{.3,.61})
                        Ornament.Block(Bottom-D*.041+Z*H*S,D*.031,R*.356,.039,Iron,34);
                }
            }
            void Quarter()
            {
                House(At(-2.54,-3.06),R,3.93,10.,true);
                House(At(15.69,-4.99),R,4.27,13.,true);
                House(At(25.72,-5.79),R,3.73,10.,true);
                House(At(33.25,-6.42),R,3.79,12.7,true);
                for(int I=0;I<14;I++)
                {
                    const V Base=At(29.33+I*.372,-1.888,-.18);
                    const double H=.18+.163*(I+1);
                    Hard.Block(Base,D*.187,R*2.27,H,Grey,Wet);
                    Ornament.Block(Base+Z*(H-.05)-D*.18,D*.046,R*2.28,.046,Trim,Carved);
                }
                Hard.Block(At(35.84,-1.888,-.18),D*1.32,R*2.28,2.46,Stone,Wet);
                House(At(37.12,-2.82,2.28),-D,3.72,8.17,true);
                Gable(At(37.04,-2.82,10.45));
                Light(At(32.,-1.88,3.61),285.f,6.3f);
                Light(At(36.13,-2.82,11.82),58.f,3.55f);
                for(double S:{-1.,1.})
                {
                    V Start=At(29.16,-1.88+S*2.18);
                    Lantern(Start+Z*.993,.48,154.f);
                    Lantern(Start+D*5.21+Z*3.27,.48,146.f);
                    for(int J=0;J<=7;J++)
                        Post(Start+D*(J*.744)+Z*(J*.326),.88);
                    Ornament.Rod(Start+Z*.88,Start+Z*3.16+D*5.21,.098,.098,Stone,Carved,8);
                }
                FRandomStream Herbs(172);
                for(double U=-2.;U<19.;U+=Herbs.FRandRange(.29f,2.12f))
                {
                    double Side=-1.51-1.39*Survey::Fade(9.,17.,U);
                    double S=Herbs.FRandRange(.44f,1.1f);
                    Kit.Add(TEXT("WyndTuft"),At(U,Side,.122),U*175.,V(S));
                    Kit.Add(TEXT("WyndTuft"),At(U,2.19-.57*Survey::Fade(10.5,20.,U),.012),U*29.,V(1.2*S));
                    Kit.Add(TEXT("WyndLeaves"),At(U,Side+.14,.014),WyndYaw+U*.7,V(.85*S));
                    Kit.Add(TEXT("WyndLeaves"),At(U+.42,2.12-.63*Survey::Fade(10.5,20.,U),.023),U*9.,V(S));
                }
                // Stepped row of gables below the rail, with space for a lane behind.
                for(int J=0;J<8;J++)
                {
                    V P=At(-12.+J*8.48,18.8+Seed.FRandRange(-1.67,1.8));
                    P.Z=Survey::Highland(P.X,P.Y);
                    House(P,-R,Seed.FRandRange(3.25,4.18),Seed.FRandRange(7.6,11.7),false);
                }
            }
        };
    }

    void HighWynd(AActor* Owner,UMaterialInterface* Surface,UMaterialInterface* Lit,
        FWorkshop& Kit,TArray<Survey::FTownPlot>& Plots)
    {
        const double Start=FPlatformTime::Seconds();
        Street Row{Owner,Kit,Plots};
        Row.StreetLight();
        Row.Paving();
        // The smooth bed remains visible from the citadel. Only draw the
        // individual stones within the district, with no extra physics mesh.
        Row.Ornament.Submit(Owner,Surface,false,false,false,false,9800.f);
        Row.Inn();
        Row.Crossing();
        Row.Quarter();
        Row.Hard.Submit(Owner,Surface,true);
        Row.Ornament.Submit(Owner,Surface,false);
        Row.Glasswork.Submit(Owner,Lit,false,false);
        Row.Guard.Submit(Owner,Surface,true,false,false,true);
        UE_LOG(LogTemp,Display,TEXT("WYND_LOAD street geometry %.2f ms"),(FPlatformTime::Seconds()-Start)*1000.);
    }
}
