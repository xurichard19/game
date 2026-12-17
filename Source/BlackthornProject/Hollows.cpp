#include "Hollows.h"
#include "Masonry.h"
#include "Workshop.h"
#include "Async/ParallelFor.h"
#include "Components/PointLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "GroundsMode.h"
#include "Engine/World.h"

namespace Hollows
{
using namespace Masonry;
namespace
{
    using Survey::Fade;
    using Survey::Noise;
    V Station(double East,double South,double Height){return {500.-South,East-500.,Height};}
    struct FRoom
    {
        double East,South,RadiusE,RadiusS,Bed,Rise;
    };
    constexpr FRoom Halls[]={
        {74,302,16.5,13.,94,17.5}, {72,273,11,12,90,12},
        {91,220,17.6,15.7,91,22.8},{84,178,10,8,106,10.5},
        {128,272,16.8,13.6,78,14.8},{169,263,11.8,10,91,10},
        {185,213,8.7,10.8,94,11.2}};
    struct FBore
    {
        V A,Dir;
        double Length,Grade,Width;
    };
    // A signed field in world metres. Positive samples are open air.
    // The floor follows the surveyed route, not the ceiling undulations.
    struct FSection
    {
        double Bed=0,Roof=0,Gap=-20,Path=100,Rock=0,Outer=1000,Water=0,Edge=-100;
        void Sample(double N,double E,const TArray<FBore>& Nearby)
        {
            Edge=Survey::PortalMargin(N,E);
            const bool Porch=Edge>=-2.;
            double Level=0.,Sum=0.;
            const V P(N,E,0.);
            for(const auto& B:Nearby)
            {
                const V D=P-B.A;
                const double Along=FMath::Clamp(D|B.Dir,0.,B.Length);
                const double R2=(D-Along*B.Dir).SizeSquared2D();
                if(R2>100.) continue;
                const double R=FMath::Sqrt(R2);
                const double W=1./FMath::Square(.65+R2);
                Level+=W*(B.A.Z+Along*B.Grade);
                Sum+=W;
                Gap=FMath::Max(Gap,B.Width-R);
                Path=FMath::Min(Path,R);
            }
            Bed=Sum>0. ? Level/Sum : 0.;
            double Span=0.;
            for(const auto& C:Halls)
            {
                const double R=FMath::Square((E+500.-C.East)/C.RadiusE)+FMath::Square((500.-N-C.South)/C.RadiusS);
                if(R>1.8) continue;
                const double Border=(1.-FMath::Sqrt(R))*FMath::Min(C.RadiusE,C.RadiusS);
                Gap=FMath::Max(Gap,Border);
                const double Weight=Fade(1.15,6.8,Path);
                Bed=FMath::Lerp(Bed,C.Bed,Weight);
                Span=FMath::Max(Span,C.Rise*FMath::Sqrt(FMath::Max(0.,1.-.92*R)));
            }
            if(!Porch && Gap< -2.7) return;
            const double Turf=Understory::FloorAt(N,E);
            // The outer course continues under the undisturbed ground. The
            // free boundary is outside the cut, hidden below the adjoining tile.
            if(Porch) Outer=Turf-.42*Fade(.26,-.79,Edge);
            if(Gap< -2.7) return;
            const double Ledge=Fade(1.18,3.6,Path);
            const double Bank=Noise(N,E,8.3);
            const double Fold=Noise(N,E,3.7);
            const double Grain=Noise(E,N,1.54);
            const double Karst=Noise(N+Bank,E,13.);
            Gap+=Ledge*(1.48*Bank+.7*Fold+.32*Grain);
            Rock=Ledge;
            Bed+=Ledge*(.72*Fold+.3*Grain+.63*Karst+.24*Fade(2.,.2,Gap))+.046*Fold+.02*Grain;
            // Only the road-facing lip reaches grade. The uphill boundary
            // crosses deep tunnels and needs both a roof and separate turf.
            const bool Approach=(E< -389. && E> -411. && FMath::Abs(N-196.)<10.)
                || (E> -371. && FMath::Abs(N-305.)<11.)
                || (E> -319. && N<183.);
            if(Approach)
            {
                Bed=FMath::Min(Bed,Turf);
                if(Edge<=.25) Gap=-10.;
            }
            for(auto W:Pools)
            {
                const double Distance=FMath::Sqrt(FMath::Square(N-W.N)+FMath::Square(E-W.E));
                if(Distance>W.Radius+3.) continue;
                Water=W.Level;
                const double Bowl=Distance+.73*Fold+.34*Grain;
                const double Inner=Fade(W.Radius-1.4,W.Radius-5.,Bowl);
                const double Shore=Fade(W.Radius+2.6,W.Radius-.75,Distance);
                const double Shelf=Fade(4.8,.75,Path);
                const double Basin=W.Level+.21-Inner*(.98+.065*Bank)+.054*Fold;
                const double Shallows=W.Level+(W.Level>85.?.21:-.16);
                const double Terrace=FMath::Lerp(Basin,FMath::Max(Basin,Shallows),Shelf);
                const double Rise=FMath::Max(0.,Bed-W.Level-.22);
                Bed=FMath::Lerp(Bed,Terrace+Rise*Fade(5.4,1.1,Path),Shore);
            }
            // Constrain headroom where real roads pass above the cut. At the
            // mouths the air above the ground and the passage merge smoothly.
            const double Hall=FMath::Max(Span,5.35+2.2*Karst+1.1*Bank+.53*Fold);
            Roof=Bed+FMath::Max(3.55,Hall+.82*Fold+.57*Grain);
            if(E> -421 && E< -402 && FMath::Abs(N-196)<10. && Edge>=0.)
            {
                const double Opening=Fade(14.,7.,FMath::Abs(N-196));
                Roof=FMath::Max(Roof,Bed+Opening*12.);
            }
            if(Edge<2.6 && !Approach) Roof=FMath::Min(Roof,Turf-2.36);
            if(FMath::Abs(N-195.)<3.1 && FMath::Abs(E+299.)<6.)
            {
                const double Bar=Fade(3.,1.,FMath::Abs(N-195.));
                Gap=FMath::Lerp(Gap,1.68-FMath::Abs(E+299.),Bar);
                Roof=FMath::Lerp(Roof,Bed+3.6,Bar);
            }
        }

        float Air(double N,double E,double H) const
        {
            double Void=-5.;
            if(Gap>=-2.7 && H>=Bed-1. && H<=Roof+1.8)
            {
                const double Height=H-Bed;
                const double Down=Roof-H;
                const double Joint=H+.117*N-.067*E;
                const double Course=Noise(.24*N+.21*E,Joint,1.47);
                const double Ribs=Noise(N+H*.31,E-H*.15,2.4);
                const double Broken=Noise(E+H*.91,N-H*.53,.95);
                const double Scar=FMath::Abs(Course)*1.12+Ribs*.63+.43*Broken-.11;
                const double Arc=1.28*Fade(2.6,-.2,Down)+.55*Fade(1.2,0.,Height);
                const double Wall=Gap+Rock*(Scar-Arc-.32);
                Void=FMath::Min3(Height,Down+.58*Ribs+.31*Broken,Wall);
            }
            return float(FMath::Max(Void,H-Outer));
        }
    };
    // Surface nets share all junctions, including the underside of the
    // overhangs. Each tile has a one-cell halo and owns its low edges.
    constexpr int Cells=50,Width=Cells+3,High=174;
    constexpr double Pitch=.4,Base=72.;
    constexpr int DX=Width*High,DY=High,DZ=1;
    constexpr int Strides[]={DX,DY,DZ};
    struct FTile
    {
        TArray<FBore> Nearby;
        V Origin;
        Batch Mesh;
        void Sculpt()
        {
            if(Nearby.IsEmpty()) return;
            TArray<FSection> Cols;
            Cols.SetNum(Width*Width);
            TArray<float> D;
            D.Init(-5.f,Width*Width*High);
            TArray<int> Nodes;
            Nodes.Init(-1,D.Num());
            int Bottom=High-2,Top=1;
            for(int I=0;I<Width;++I)
            for(int J=0;J<Width;++J)
            {
                auto& C=Cols[I*Width+J];
                const double N=Origin.X+(I-1)*Pitch,E=Origin.Y+(J-1)*Pitch;
                C.Sample(N,E,Nearby);
                const bool Tunnel=C.Gap>=-2.7;
                if(!Tunnel && C.Outer>999.) continue;
                const int Low=FMath::Max(0,int((FMath::Min(Tunnel?C.Bed:1000.,C.Outer)-Base-1.)/Pitch));
                const int Peak=FMath::Min(High-1,int((FMath::Max(Tunnel?C.Roof:0.,C.Outer>999.?0.:C.Outer)-Base+2.4)/Pitch));
                Bottom=FMath::Min(Bottom,Low);
                Top=FMath::Max(Top,Peak);
                auto* Values=D.GetData()+I*DX+J*DY;
                for(int K=Low;K<=Peak;++K) Values[K]=C.Air(N,E,Base+Pitch*K);
                if(C.Outer<999.)
                    for(int K=Peak+1;K<High;++K) Values[K]=3.f;
            }
            if(Top<=Bottom) return;
            Mesh.Reserve(5300,10500);
            auto Point=[&](int Index)
            {
                int& Id=Nodes[Index];
                if(Id>=0) return Id;
                const int I=Index/DX,J=Index/DY%Width,K=Index%High;
                const auto& C=Cols[I*Width+J];
                const float* S=D.GetData()+Index;
                V Sum(0.),Grad(0.);
                int Count=0;
                for(int Axis=0;Axis<3;++Axis)
                {
                    const int U=(Axis+1)%3,W=(Axis+2)%3;
                    for(int A=0;A<=1;++A)
                    for(int B=0;B<=1;++B)
                    {
                        const int T=A*Strides[U]+B*Strides[W];
                        const float P=S[T],Q=S[T+Strides[Axis]];
                        Grad[Axis]+=Q-P;
                        if((P>0.f)==(Q>0.f)) continue;
                        Sum[U]+=A; Sum[W]+=B; Sum[Axis]+=P/(P-Q);
                        ++Count;
                    }
                }
                const V Q=Origin+(V(I-1,J-1,K)+Sum/FMath::Max(1,Count))*Pitch;
                const V Normal=Grad.GetSafeNormal(1.e-12,Z);
                const double Foot=Fade(1.8,.54,C.Path)*Fade(.48,.86,Normal.Z)*Fade(1.5,.38,FMath::Abs(Q.Z-C.Bed));
                const double Wet=Fade(1.7,.03,FMath::Abs(Q.Z-C.Water));
                const double Light=.67+.33*Fade(.2,2.8,C.Gap);
                const double Calcite=Fade(.01,.72,Noise(Q.X,Q.Y,9.));
                Id=Mesh.Push(Q,Normal,FColor(uint8(Light*255.),uint8(150.*Calcite),uint8(Wet*255.)),0);
                Mesh.UV[Id]={Foot,Wet};
                return Id;
            };
            for(int I=1;I<=Cells;++I)
            for(int J=1;J<=Cells;++J)
            {
                const auto& C=Cols[I*Width+J];
                for(int K=FMath::Max(1,Bottom-1);K<FMath::Min(Top+1,High-1);++K)
                {
                    const int Id=I*DX+J*DY+K;
                    const bool Inside=D[Id]>0.f;
                    for(int Axis=0;Axis<3;++Axis)
                    {
                        if((D[Id+Strides[Axis]]>0.f)==Inside) continue;
                        if(C.Edge< -1. && C.Edge> -3. &&
                            Base+K*Pitch>Understory::FloorAt(Origin.X+(I-1)*Pitch,Origin.Y+(J-1)*Pitch)-1.42) continue;
                        const int U=Strides[(Axis+1)%3],W=Strides[(Axis+2)%3];
                        const int A=Point(Id-U-W),B=Point(Id-W),R=Point(Id),T=Point(Id-U);
                        if(Inside) Mesh.Indices.Append({A,B,R,A,R,T});
                        else Mesh.Indices.Append({A,R,B,A,T,R});
                    }
                }
            }
        }
    };


    UPointLightComponent* Glow(AActor* Owner,V P,FLinearColor Color,float Power,float Radius)
    {
        auto* Light=NewObject<UPointLightComponent>(Owner);
        Light->SetupAttachment(Owner->GetRootComponent());
        Light->SetMobility(EComponentMobility::Movable);
        Light->SetRelativeLocation(P*100.);
        Light->SetLightColor(Color,false);
        Light->SetIntensityUnits(ELightUnits::Lumens);
        Light->SetIntensity(Power);
        Light->SetAttenuationRadius(100.f*Radius);
        Light->SetSourceRadius(14.f);
        Light->SetCastShadows(false);
        Light->SetMaxDrawDistance(5200.);
        Light->SetVolumetricScatteringIntensity(.16f);
        Light->RegisterComponent();
        return Light;
    }
    void Shaft(AActor* Owner,V P,V Target,FLinearColor Color,float Power,float Cone)
    {
        auto* Light=NewObject<USpotLightComponent>(Owner);
        Light->SetupAttachment(Owner->GetRootComponent());
        Light->SetMobility(EComponentMobility::Movable);
        Light->SetRelativeLocation(P*100.);
        Light->SetRelativeRotation((Target-P).Rotation());
        Light->SetLightColor(Color,false);
        Light->SetIntensityUnits(ELightUnits::Lumens);
        Light->SetIntensity(Power);
        Light->SetAttenuationRadius((P-Target).Size()*160.);
        Light->SetSourceRadius(27.f);
        Light->SetInnerConeAngle(Cone*.42f);
        Light->SetOuterConeAngle(Cone);
        Light->SetCastShadows(true);
        Light->SetMaxDrawDistance(5500.);
        Light->SetVolumetricScatteringIntensity(1.6f);
        Light->RegisterComponent();
    }

    // Break up the daylight boundary with tipped beds, spill and then the
    // same heather, ferns and mossy stones found further along the track.
    void Rims(FWorkshop& Kit,const TArray<FBore>& Lines)
    {
        FRandomStream Seed(975214);
        auto Range=[&](float A,float B){return Seed.FRandRange(A,B);};
        for(const V Site:{V(196,-428,24),V(306,-370,12),V(184,-304,14)})
        for(int I=0;I<Site.Z*65;++I)
        {
            const double N=Site.X+Range(-Site.Z,Site.Z), E=Site.Y+Range(-Site.Z,Site.Z);
            const double Border=Survey::PortalMargin(N,E);
            if(Border< -1.95 || Survey::RoadDistance(N,E)<.84) continue;
            FSection C;
            C.Sample(N,E,Lines);
            V Up;
            V P(N,E,Understory::FloorAt(N,E,&Up));
            if(C.Gap>-.8 && C.Roof>P.Z-1.3) continue;
            if(C.Path<2.54 && P.Z<C.Bed+6.) continue;
            const double Face=Range(-180,180);
            const auto Tip=FRotationMatrix::MakeFromZX(Up+Z*.14,FRotator(0,Face,0).Vector()).Rotator();
            const double M=Noise(N,E,4.6);
            const bool Lip=C.Roof>P.Z-4. && C.Gap>-2.5;
            if(I%9==0 && (Lip || M>.1 || Border<1.4))
            {
                const double S=FMath::Min3(double(Range(.42f,1.54f)),.49*Survey::RoadDistance(N,E),.32*C.Path);
                if(S<.29) continue;
                if(I%27==0 || Lip)
                {
                    Kit.Slope(I%2?TEXT("ValeCragBed"):TEXT("ValeCragTalus"),P-Up*(S*(I%2?.76:.32)),
                        Tip,V(S*.95,S*1.23,S*.84));
                }
                else
                {
                    Kit.Slope(I%2?TEXT("MossRockD"):TEXT("MossRockC"),P-Up*(S*.45),Tip,V(S,S*1.18,S*.89));
                }
            }
            else if(Up.Z>.56 && (M<-.02 || Border<1.6))
            {
                const double S=Range(.48f,1.13f);
                if(I%7==0) Kit.Slope(TEXT("ValeHeather"),P-Up*.056,Tip,V(.7,.7,S));
                else if(I%4==0) Kit.Slope(I%8?TEXT("FernA"):TEXT("FernD"),P-Up*.074,Tip,V(S));
                else Kit.Slope(TEXT("ValeSward"),P-Up*.034,Tip,V(.55,.53,S*.73));
            }
        }
    }

    // Scatter by actual height and distance to every branch. The lower
    // ends of the pendants clear even a jumping capsule above the path.
    void Formations(FWorkshop& Kit,const TArray<FBore>& Lines)
    {
        FRandomStream R(31449);
        auto Rand=[&](float A,float B){return R.FRandRange(A,B);};
        auto Drip=[&](FName Name,double N,double E,const FSection& C,double A,V Scale)
        {
            // Locate the noisy underside, even beside a sloping lip.
            double Root=C.Roof-1.25;
            if(C.Air(N,E,Root)<=0.) return;
            while(Root<C.Roof+1.2 && C.Air(N,E,Root)>0.) Root+=.12;
            if(Root+.32>=C.Outer || Root-C.Bed<3.13+3.4*Scale.Z) return;
            Kit.Add(Name,V(N,E,Root+.54*Scale.Z),A,Scale);
        };
        for(int I=0;I<34000;++I)
        {
            const double N=Rand(173,335),E=Rand(-448,-284);
            FSection C;
            C.Sample(N,E,Lines);
            if(C.Gap<.15 || C.Roof-C.Bed<3.3 || C.Path>18.) continue;
            const double Loft=C.Roof-C.Bed;
            const double A=Rand(-179,179);
            const bool Gate=FMath::Abs(N-195.)<5. && FMath::Abs(E+299.)<5.;
            if(Gate || (FMath::Abs(N-285.)<4. && FMath::Abs(E+415.)<4.)) continue;
            if(I%4==0 && C.Gap>1. && C.Roof<C.Outer-1. && Loft>5.)
            {
                const double Drop=FMath::Min((Loft-3.9)/3.4,Rand(.24f,1.54f));
                if(Drop<.28 || Noise(N,E,6.)<-.1) continue;
                Drip(I%12?TEXT("ValeCragPendants"):TEXT("ValeCragCurtain"),
                    N,E,C,A,V(Drop*.91,Drop*1.15,Drop));
            }
            if(C.Path<1.55 || C.Gap<.35) continue;
            const double Size=FMath::Min3(Rand(.38f,1.45f),(C.Path-1.12)/2.53,Loft*.25);
            const V Foot(N,E,C.Bed);
            const double Clear=FMath::Min3(V::Dist2D(Foot,Station(83,173,0)),V::Dist2D(Foot,Station(173,259,0)),
                V::Dist2D(Foot,Station(66,274,0)));
            if(Clear<2.05+1.6*Size) continue;
            if(I%5==1 && Size>.24 && C.Gap<3.)
            {
                const bool Lime=Noise(N,E,8.)>.04 && C.Edge<0.;
                const FName Name=Lime?(I%3?TEXT("ValeCragCandles"):TEXT("ValeCragOrgan")):
                    (I%3?TEXT("ValeCragTalus"):TEXT("ValeCragBed"));
                Kit.Slope(Name,Foot-Z*(.24*Size),FRotator(Rand(-5.,5.),A,Rand(-6.,6.)),
                          V(Size,Size,Size*Rand(.72f,1.16f)));
            }
            else if(I%4!=0 && C.Gap<4.8)
            {
                const double S=FMath::Min(Size*1.4,FMath::Square(double(R.FRand()))*.43+.035);
                Kit.Slope(TEXT("ValeSpall"),Foot-Z*(.063*S),FRotator(Rand(-19.,19.),A,Rand(-14.,14.)),
                        V(S*.96,S*.84,S*.4));
            }
        }
        // Calcite islands climb toward their matching drapes over the mere.
        // Each fan has a broken foot at water level and a lower satellite.
        for(auto P:{Station(130,281,1.52),Station(135,280,1.12),Station(122,279,.78),
                    Station(125,265,1.06),Station(137,268,.83),Station(78,216,1.3),
                    Station(91,211,1.23),Station(82,302,1.14),Station(71,310,1.14)})
        {
            FSection C;
            C.Sample(P.X,P.Y,Lines);
            const double S=FMath::Min(P.Z,(C.Path-1.42)*.42);
            if(S<.48 || C.Gap<.6 || C.Bed>C.Outer) continue;
            P.Z=C.Bed;
            const double A=Rand(-155,155);
            const double Stretch=P.X<205.?.79:1.09+.22*Noise(P.X,P.Y,5.);
            Kit.Add(TEXT("ValeCragOrgan"),P-Z*(.32*S),A,V(S,.95*S,Stretch*S));
            Kit.Add(TEXT("ValeCragCandles"),P+V(.72,-.53,-.18)*S,A-76,V(.8*S,.9*S,1.24*S));
            Kit.Add(TEXT("ValeCragTalus"),P-Z*(.36*S),A+98,V(1.1*S,1.12*S,.92*S));
            Drip(TEXT("ValeCragCurtain"),P.X,P.Y,C,A-12,V(S,S,S*1.16));
        }
        // Low, broken stone beds in the pockets beside the walked shelf.
        for(int I=0;I<13800;++I)
        {
            const double N=Rand(173,335),E=Rand(-448,-284);
            FSection C;
            C.Sample(N,E,Lines);
            if(C.Gap<.55 || C.Path<.94 || C.Path>5. || C.Roof<C.Bed+2.6) continue;
            if(Noise(N,E,2.8)<-.19) continue;
            const double S=FMath::Min(.6*(C.Path-.78),.08+.48*FMath::Square(double(R.FRand())));
            Kit.Slope(TEXT("ValeSpall"),V(N,E,C.Bed-.066*S),FRotator(Rand(-9,9),Rand(-178,178),Rand(-9,9)),
                V(S,S*.79,S*.38));
        }
    }
    // An abandoned lift line disappears below the surface of Black Mere.
    // Alternate the forged links, with a slight twist over the whole drop.
    void LiftChain(Batch& Work,Batch& Stops,const TArray<FBore>& Lines)
    {
        const V Bottom=Station(127,278,77.24);
        FSection C;
        C.Sample(Bottom.X,Bottom.Y,Lines);
        const int Count=FMath::CeilToInt((C.Roof+.96-Bottom.Z)/.342);
        constexpr int Rings=20,Sides=8;
        for(int Link=0;Link<Count;++Link)
        {
            const V Mid=Bottom+Z*(Link*.342);
            const double Twist=.41+Link*1.592+.035*FMath::Sin(Link*.81);
            const V Axis(FMath::Cos(Twist),FMath::Sin(Twist),0.);
            const V Across=Z^Axis;
            const int First=Work.Pos.Num();
            for(int I=0;I<Rings;++I)
            {
                const double A=I*UE_DOUBLE_TWO_PI/Rings;
                const V Rim=Mid+Axis*(.093*FMath::Cos(A))+Z*(.201*FMath::Sin(A));
                const V Out=(Axis*(.201*FMath::Cos(A))+Z*(.093*FMath::Sin(A))).GetSafeNormal();
                for(int J=0;J<Sides;++J)
                {
                    const double B=J*UE_DOUBLE_TWO_PI/Sides;
                    const V Normal=Out*FMath::Cos(B)+Across*FMath::Sin(B);
                    const bool Edge=Normal.Z>.63;
                    const FColor Color=Edge ? FColor(107,90,67) : Rim.Z<78.66 ? FColor(55,31,19) : FColor(52,43,37);
                    Work.Push(Rim+Normal*.027,Normal,Color,Wall);
                    const int Next=(J+1)%Sides,Line=First+I*Sides,Row=First+((I+1)%Rings)*Sides;
                    Work.Indices.Append({Line+J,Row+J,Line+Next,Line+Next,Row+J,Row+Next});
                }
            }
        }
        Stops.Round(Bottom-Z*.4,.117,Count*.342+.4,Iron,Wall,10);
    }

    void Furnish(AActor* Owner,FWorkshop& Kit,Batch& Solid,Batch& Work,const TArray<FBore>& Lines)
    {
        const FLinearColor Flame(1.f,.424f,.138f),Cold(.35f,.64f,.84f);
        auto Floor=[&](V P)
        {
            FSection C;
            C.Sample(P.X,P.Y,Lines);
            return V(P.X,P.Y,C.Bed);
        };
        Batch Stops;
        LiftChain(Work,Stops,Lines);
        auto Lamp=[&](V P,float Flux,float Reach)
        {
            Kit.Add(TEXT("WyndPost"),P-Z*.12,0.,V(.81,.81,.79));
            Kit.Add(TEXT("WyndLantern"),P+Z*.86,0.,V(1.03));
            Stops.Round(P-Z*.16,.165,1.59,Iron,Wall,8);
            Glow(Owner,P+Z*1.15,Flame,Flux,Reach);
        };
        // Bisect the bends so consecutive ropes and the blocking rails meet.
        FRandomStream Random(1574);
        auto R=[&](float A,float B){return Random.FRandRange(A,B);};
        for(int L=0;L<Survey::Hollows().Num();++L)
        {
            const auto& Path=Survey::Hollows()[L];
            for(int I=1;I<Path.Num();++I)
            {
                const V A=Path[I-1],B=Path[I],Dir=(B-A).GetSafeNormal2D(),Side=Z^Dir;
                const V P=(A+B)*.5;
                if(L==0 && I>=2 && I<=9)
                {
                    auto Corner=[&](int J)
                    {
                        const V D=(Path[J]-Path[J-1]).GetSafeNormal2D()+(Path[J+1]-Path[J]).GetSafeNormal2D();
                        return Path[J]+(Z^D.GetSafeNormal2D())*1.82;
                    };
                    const V Start=Corner(I-1),End=Corner(I);
                    const int Count=FMath::Max(1,FMath::RoundToInt(V::Dist2D(Start,End)/3.));
                    V Low=Floor(Start);
                    for(int J=1;J<=Count;++J)
                    {
                        const V HighPoint=Floor(FMath::Lerp(Start,End,double(J)/Count));
                        const V Mid=(Low+HighPoint)*.5;
                        const V Rail=HighPoint-Low;
                        Kit.Slope(TEXT("ValeHollowRail"),Mid,Rail.Rotation(),V(Rail.Size()/3.,1.,1.));
                        const V WidthAxis=(Z^Rail.GetSafeNormal2D())*.086;
                        Stops.Block(Mid-Z*.32,Rail*.5,WidthAxis,1.31,Bark);
                        Low=HighPoint;
                    }
                }
                if(I%2==1 && !(L==5 && I>5) && !(L==0 && I<9))
                {
                    const V Place=Floor(P+Side*(I%4==1?1.58:-1.58));
                    FSection C;
                    C.Sample(Place.X,Place.Y,Lines);
                    if(C.Path>1.34 && C.Gap>.55 && Place.Z>C.Water+.04 && C.Roof>Place.Z+2.8
                        && V::Dist2D(Place,Station(173,259,0))>2.24)
                        Lamp(Place,110.f,7.3f);
                }
                if(I%2==0 || L==9) Glow(Owner,P+Z*2.68,Cold,134.f,10.8f);
                if((L==0 && I==11) || (L==4 && I==5) || (L==5 && I==3) || (L==6 && I==4))
                {
                    for(double Offset:{-1.75,0.,1.75})
                    {
                        const V Foot=P+Dir*Offset;
                        for(int Sign:{-1,1})
                        {
                            const V Corner=Floor(Foot+Side*(Sign*1.81));
                            Solid.Block(Corner-Z*.51,Dir*.136,Side*.146,4.23,Bark,Wood);
                            for(double Band:{.17,2.72,3.24})
                                Work.Block(Corner+Z*Band,Dir*.149,Side*.155,.112,Iron);
                            Work.Rod(Corner+Z*2.28,Foot+Z*3.3+Side*(Sign*.71),.124,.124,Bark,Wood,6);
                        }
                        Solid.Block(Foot+Z*3.19,Dir*.18,Side*2.36,.38,Bark,Wood);
                    }
                    for(int J=-3;J<=3;++J)
                        Work.Block(P+Side*(J*.53)+Z*3.58,Dir*R(2.f,2.35f),Side*.21,.12,Bark,Wood);
                }
            }
        }
        Lamp(Floor(Station(88,310,99)),115,9);
        Lamp(Floor(Station(74,301,99)),94,9);
        const V Hoist=Floor(Station(83,173,106)), Shrine=Floor(Station(185,208,94));
        Kit.Add(TEXT("ValeHollowBell"),Station(85,215,94.6),-23.);
        Kit.Add(TEXT("ValeHollowWindlass"),Hoist-Z*.075);
        Kit.Add(TEXT("ValeHollowShrine"),Shrine-Z*.05);
        Stops.Box(Hoist-Z*.4,1.91,3.08,2.19,Iron);
        Stops.Box(Shrine-Z*.32,1.21,2.78,3.47,Stone);
        for(int I=-1;I<=1;++I)
            Glow(Owner,Shrine+V(-.74,I*.76,1.66),Flame,134.f,6.f);
        const V Cart=Floor(Station(66,274,90));
        Kit.Slope(TEXT("ValeCart"),Cart-Z*.1,FRotator(0.,-13.,4.),V(1.27));
        Stops.Block(Cart-Z*.25,V(2.07,-.48,0.),V(.22,.98,0.),2.1,Bark);
        const V Stores=Floor(Station(173,259,91));
        Kit.Add(TEXT("ValeHollowTally"),Stores-Z*.075);
        Stops.Box(Stores-Z*.33,1.07,2.34,1.19,Bark);
        Glow(Owner,Stores+V(-.12,.83,1.32),Flame,72,5.8f);
        Stops.Submit(Owner,nullptr,true,false,false,true);
        // The grille fits a masonry rebate. Both jambs extend into the rock.
        for(int Side:{-1,1})
        {
            const V Jamb(195.,-299.+Side*2.,95.7);
            for(int I=0;I<10;++I)
                Solid.Box(Jamb+Z*(I*.57),1.08,1.62,.562,Stone);
            Solid.Box(Jamb+Z*3.21,1.28,1.84,.19,Trim);
        }
        Solid.Box(V(195.,-299.,99.45),1.22,4.6,1.34,Stone);
        // Focus light on the mineral fans and the rim of the casting.
        Shaft(Owner,Station(88,304,104),Station(66,295,91),Cold,5450,48);
        Shaft(Owner,Station(97,223,105),Station(85,215,96),FLinearColor(1.f,.75f,.48f),5100,39);
        Shaft(Owner,Station(119,268,88),Station(130,279,78),Cold,4500,43);
        Shaft(Owner,Station(75,268,99),Cart,Cold,2600,46);
        Glow(Owner,Station(82,213,93.1),FLinearColor(.09f,.69f,.8f),760,15);
        Glow(Owner,Station(132,277,81.2),FLinearColor(.09f,.63f,.78f),265,14);
        Glow(Owner,Station(121,275,80.3),FLinearColor(.16f,.54f,.69f),310,10);
        Glow(Owner,Station(93,227,96),Cold,960,17);
        Glow(Owner,Station(84,177,108),Flame,410,9);
        Glow(Owner,Station(71,274,94),Flame,720,13);
        Glow(Owner,Station(169,262,95),Flame,810,13);
        Glow(Owner,Station(187,215,97),Cold,306,11);
        Glow(Owner,Station(72,298,99),Cold,860,18);
    }
}
UGroundsMesh* Build(AActor* Estate,FWorkshop& Kit)
{
    const double Began=FPlatformTime::Seconds();
    auto* StoneSkin=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_Hollows.M_Hollows"));
    auto* PoolSkin=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_HollowsPool.M_HollowsPool"));
    auto* Timber=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_Moor.M_Moor"));
    ensure(StoneSkin && PoolSkin);
    // Reserve roots as well as trunks near the freshly opened faces.
    for(auto& Pair:Kit.Models)
    {
        const double Margin=Pair.Key.ToString().StartsWith(TEXT("ValeCrag"))?11.:2.2;
        Pair.Value.RemoveAll([&](const FTransform& T)
        {
            const V P=T.GetLocation()*.01;
            return Survey::PortalMargin(P.X,P.Y)>-Margin;
        });
    }
    TArray<FBore> Lines;
    int Lane=0;
    for(const auto& Path:Survey::Hollows())
    {
        for(int I=1;I<Path.Num();++I)
        {
            const V D=Path[I]-Path[I-1];
            const double Span=D.Size2D();
            Lines.Add({Path[I-1],D.GetSafeNormal2D(),Span,D.Z/Span,
                (Lane==9?2.9:Lane==0?4.75:3.81)+.72*Noise(Path[I].X,Path[I].Y,21.)});
        }
        ++Lane;
    }
    TArray<FTile> Tiles;
    for(int N=160;N<360;N+=20)
    for(int E=-460;E< -280;E+=20)
    {
        FTile& Cell=Tiles.AddDefaulted_GetRef();
        Cell.Origin=V(N,E,Base);
        for(const auto& B:Lines)
        {
            const V End=B.A+B.Dir*B.Length;
            if(FMath::Max(B.A.X,End.X)<N-21 || FMath::Min(B.A.X,End.X)>N+41 ||
               FMath::Max(B.A.Y,End.Y)<E-21 || FMath::Min(B.A.Y,End.Y)>E+41) continue;
            Cell.Nearby.Add(B);
        }
    }
    ParallelFor(Tiles.Num(),[&](int I){ Tiles[I].Sculpt(); });
    const double Cook=FPlatformTime::Seconds();
    int Triangles=0;
    for(FTile& Tile:Tiles)
    {
        Triangles+=Tile.Mesh.Indices.Num()/3;
        const bool Opening=Survey::PortalMargin(Tile.Origin.X+10.,Tile.Origin.Y+10.)> -14.;
        Tile.Mesh.Submit(Estate,StoneSkin,true,true,false,false,Opening?0.f:10400.f,TEXT("HollowRock"));
    }
    for(auto W:Pools)
    {
        Batch Pool;
        const V Mid(W.N,W.E,W.Level);
        for(int I=0;I<80;++I)
        {
            auto Rim=[&](int K)
            {
                const double Theta=K*UE_DOUBLE_TWO_PI/80.;
                return Mid+V(FMath::Cos(Theta),FMath::Sin(Theta),0.)*W.Radius;
            };
            Pool.Triangle(Mid,Rim(I),Rim(I+1),FColor::White,0);
        }
        Pool.Submit(Estate,PoolSkin,false,false,false,false,8000.f,TEXT("HollowPool"));
    }
    Rims(Kit,Lines);
    Formations(Kit,Lines);
    // Keep the sockets clear. An outcrop centred on the upper lip can
    // project past the lower lamp even if its anchor lies off the path.
    for(FName Kind:{FName(TEXT("ValeCragBed")),FName(TEXT("ValeCragTalus"))})
        Kit.Models.FindOrAdd(Kind).RemoveAll([](const FTransform& T)
        {
            const double Radius=.55+2.*T.GetScale3D().GetMax();
            const V P=T.GetLocation()*.01;
            return V::Dist2D(P,Station(88,310,0))<Radius || V::Dist2D(P,Station(74,301,0))<Radius;
        });
    Batch Solid,Work,Gate;
    Furnish(Estate,Kit,Solid,Work,Lines);
    Solid.Submit(Estate,Timber,true,true,false,false,8200.f);
    Work.Submit(Estate,Timber,false,true,false,false,8200.f);
    const V Sill(195.,-299.,96.06);
    for(int I=-7;I<=7;++I)
        Gate.Round(Sill+Y*(I*.169),.034,3.58,Iron,Wall,8);
    for(double H:{.23,.94,2.64,3.26})
        Gate.Box(Sill+Z*H,.13,2.64,.087,Iron);
    UE_LOG(LogTemp,Display,TEXT("HOLLOWS_BUILD %d faces, %.1f ms geometry, %.1f ms assembly"),
        Triangles,(Cook-Began)*1000.,(FPlatformTime::Seconds()-Cook)*1000.);
    return Gate.Submit(Estate,Timber,true,true,false,false,7000.f,TEXT("WardGrille"));
}
}

void AGroundsMode::ApproachGrille(FVector P,double Dt)
{
    if(!WardGrille || GrilleRise>=1.) return;
    if(GrilleRise==0. && (P.X<195.5 || P.X>200. || FMath::Abs(P.Y+299.)>1.8 || FMath::Abs(P.Z-97.2)>1.8)) return;
    GrilleRise=FMath::Min(1.,GrilleRise+Dt*.57);
    WardGrille->SetRelativeLocation(FVector(0.,0.,374.*Survey::Fade(0.,1.,GrilleRise)));
}
