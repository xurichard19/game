#include "Hollows.h"
#include "RegentVigil.h"
#include "Masonry.h"
#include "Workshop.h"
#include "Async/ParallelFor.h"
#include "Components/PointLightComponent.h"
#include "Components/SpotLightComponent.h"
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
        {128,272,19.25,15.75,78.4,16.1},{169,263,11.8,10,91,10},
        {185,213,8.7,10.8,94,11.2}};

    // Use the same ellipse for carving, clearances and encounter boundaries.
    double MereRadius(double N,double E)
    {
        constexpr auto& Hall=Halls[4];
        return FMath::Sqrt(FMath::Square((N-500.+Hall.South)/Hall.RadiusS)
                         + FMath::Square((E+500.-Hall.East)/Hall.RadiusE));
    }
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
            // Shallow silt over the limestone pavement. The three surveyed
            // ramps lose their grade before the waterline. Allow the floor
            // to rise at their mouths, never along the path across the pool.
            if(N>206. && N<250. && E> -399. && E< -345.)
            {
                const double R=MereRadius(N,E);
                if(R<1.32)
                {
                    const double Blend=Fade(1.30,1.01,R);
                    const double Shore=V::Dist2D(P,V(Pools[1].N,Pools[1].E,0.))+.68*Fold+.27*Grain;
                    const double Shelf=Fade(6.8,12.1,Shore);
                    const double Run=Sum>0.? FMath::Max(0.,Level/Sum-Halls[4].Bed) : 0.;
                    const double Ramp=Run*Fade(8.5,1.35,Path);
                    const double Bench=Fade(5.7,2.6,V::Dist2D(P,FRegentPath::Origin()));
                    double Floor=FMath::Lerp(Pools[1].Level-.175,Halls[4].Bed,Shelf);
                    Floor=FMath::Lerp(Floor,FRegentPath::H,Bench);
                    Bed=FMath::Lerp(Bed,Floor+Ramp+.034*Fold+.019*Grain,Blend);
                    // Retain the jagged crown, but round off pinches at the
                    // water's edge. The same surface stops feet and projectiles.
                    Rock*=1.-.52*Blend;
                    const double Oval=(1.-R)*Halls[4].RadiusS;
                    Gap=FMath::Max(Gap,Oval+.42*Bank+.19*Fold);
                }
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
        }

        float Air(double N,double E,double H) const
        {
            double Void=-5.;
            if(Gap>=-2.7 && H>=Bed-1. && H<=Roof+1.8)
            {
                const double Height=H-Bed;
                const double Down=Roof-H;
                const double Joint=H+.117*N-.067*E;
                // Differential erosion exposes irregular ledges along the
                // dipping beds. Cross joints cut those beds at steep angles.
                const double Lamina=Noise(.21*N+.23*E,Joint,1.26);
                const double Ribs=Noise(N+H*.31,E-H*.15,2.4);
                const double Broken=Noise(E+H*.91,N-H*.53,.95);
                const double Layer=Joint+.21*Ribs+.073*Broken;
                const double Recess=Fade(.28,.04,FMath::Abs(Noise(.046*N+.039*E,Layer,1.11)));
                const double Seam=Fade(.22,.012,FMath::Abs(Noise(.89*N+.36*E+.065*H,H*.18,3.1)));
                const double Scar=.74*FMath::Abs(Lamina)+Ribs*.60+.35*Broken+.36*Recess+.39*Seam-.24;
                const double Arc=1.28*Fade(2.6,-.2,Down)+.55*Fade(1.2,0.,Height);
                const double Wall=Gap+Rock*(Scar-Arc-.32);
                Void=FMath::Min3(Height,Down+.58*Ribs+.31*Broken+.28*Seam,Wall);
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
            if(Root+.32>=C.Outer || Root-C.Bed<3.4+3.4*Scale.Z) return;
            // Seat the whole root in the rock, not just the centre point.
            // A sloping roof can otherwise expose the base of the colony.
            const double Reach=Name==TEXT("ValeCragCurtain")?1.46:1.;
            const FRotator Frame(0.,A,0.);
            double Socket=Root+.45*Scale.Z;
            for(const V End:{V(.7,0.,0.),V(-.7,0.,0.),V(0.,Reach,0.),V(0.,-Reach,0.)})
            {
                const V Q=V(N,E,0.)+Frame.RotateVector(End*Scale);
                FSection Adj;
                Adj.Sample(Q.X,Q.Y,Lines);
                if(Adj.Outer<Root+1.) return;
                Socket=FMath::Max(Socket,Adj.Roof+.28*Scale.Z);
            }
            if(Socket-Root<1.68*Scale.Z)
                Kit.Add(Name,V(N,E,Socket),A,Scale);
        };
        for(int I=0;I<34000;++I)
        {
            const double N=Rand(173,335),E=Rand(-448,-284);
            FSection C;
            C.Sample(N,E,Lines);
            if(C.Gap<.15 || C.Roof-C.Bed<3.3 || C.Path>18.) continue;
            const double Loft=C.Roof-C.Bed;
            const double A=Rand(-179,179);
            const double Vault=MereRadius(N,E);
            // Most dripstone grows along the same two sets of cross joints.
            // Keep curtains on sloping soffits, with smaller pendants above
            // the flat crowns. Both sides of a drip line share its strike.
            const double JointA=FMath::Abs(Noise(.89*N+.36*E+.065*C.Roof,C.Roof*.18,3.1));
            const double JointB=FMath::Abs(Noise(E-.39*N,.15*C.Roof,4.7));
            const double Axis=(JointA<JointB?22.:-69.)+.085*A;
            if(I%4==0 && C.Gap>1. && C.Roof<C.Outer-1. && Loft>5.)
            {
                const double Drop=FMath::Min((Loft-(Vault<1.12?6.4:4.1))/3.4,Rand(.24f,1.54f));
                if(Drop<.28 || FMath::Min(JointA,JointB)>.27 || Noise(N,E,6.)<-.14) continue;
                const bool Fold=C.Gap<3.2 && I%12==0;
                Drip(Fold?TEXT("ValeCragCurtain"):TEXT("ValeCragPendants"),
                    N,E,C,Axis,V(Drop*.91,Drop*1.15,Drop));
                if(I%16==0 && C.Path>3.1 && C.Gap>1.4 && Vault>1.15 && C.Bed>C.Water)
                {
                    const double S=FMath::Min(.69*Drop,(C.Path-1.5)/2.2);
                    Kit.Add(TEXT("ValeCragCandles"),V(N,E,C.Bed-.17*S),Axis,V(S,S,.92*S));
                }
            }
            // No boulders on the mere's banks or in its exit throats.
            if(Vault<1.17) continue;
            if(C.Path<1.55 || C.Gap<.35) continue;
            const double Size=FMath::Min3(Rand(.38f,1.45f),(C.Path-1.12)/2.53,Loft*.25);
            const V Foot(N,E,C.Bed);
            if(I%5==1 && Size>.24 && C.Gap<3.)
            {
                const bool Lime=Noise(N,E,8.)>.05 && C.Edge<0. && FMath::Min(JointA,JointB)<.30;
                if(Lime)
                {
                    Kit.Add(I%3?TEXT("ValeCragCandles"):TEXT("ValeCragOrgan"),Foot-Z*(.24*Size),
                        Axis,V(Size,Size,Size*Rand(.72f,1.16f)));
                }
                else
                {
                    // Intact bedding follows the dip. Only roof falls tumble.
                    const FRotator Tip=I%3?FRotator(Rand(-17.,17.),A,Rand(-14.,14.)):
                        FRotationMatrix::MakeFromZX(V(.117,-.067,1.),FRotator(0.,A,0.).Vector()).Rotator();
                    Kit.Slope(I%3?TEXT("ValeCragTalus"):TEXT("ValeCragBed"),Foot-Z*(.24*Size),Tip,
                        V(Size,Size,Size*Rand(.72f,1.16f)));
                }
            }
            else if(I%4!=0 && C.Gap<4.8)
            {
                const double S=FMath::Min(Size*1.4,FMath::Square(double(R.FRand()))*.43+.035);
                Kit.Slope(TEXT("ValeSpall"),Foot-Z*(.063*S),FRotator(Rand(-19.,19.),A,Rand(-14.,14.)),
                        V(S*.96,S*.84,S*.4));
            }
        }
        // Along the upper pool a column bridges the bedding fracture. Its
        // two halves overlap, with narrow satellite growths on the same line.
        for(auto P:{Station(82.4,215,1.78),Station(83.7,213.4,1.22),Station(87,216.4,.84),
                    Station(78,216,1.3),Station(91,211,1.23),Station(82,302,1.14),
                    Station(71,310,1.14),Station(68,268,1.06),Station(181,210,1.1),
                    Station(84,173,1.18),Station(173,259,.97)})
        {
            FSection C;
            C.Sample(P.X,P.Y,Lines);
            const double S=FMath::Min(P.Z,(C.Path-1.58)*.42);
            if(S<.48 || C.Gap<.6 || C.Bed>C.Outer) continue;
            P.Z=C.Bed;
            const bool Column=S>1.6;
            const double A=-41.+Rand(-13.,13.);
            const double Stretch=Column?(C.Roof-C.Bed)*.212:S*Rand(.88f,1.47f);
            Kit.Add(TEXT("ValeCragOrgan"),P-Z*(.30*S),A,V(S,.95*S,Stretch));
            Kit.Add(TEXT("ValeCragCandles"),P+V(.72,-.53,-.18)*S,A-54,V(.8*S,.9*S,1.27*S));
            Kit.Add(TEXT("ValeCragTalus"),P-Z*(.36*S),A+98,V(1.1*S,1.12*S,.92*S));
            if(Column)
                Kit.Add(TEXT("ValeCragPendants"),V(P.X,P.Y,C.Roof+1.15),A,V(1.28*S,1.37*S,(C.Roof-C.Bed)*.21));
            else
                Drip(TEXT("ValeCragCurtain"),P.X,P.Y,C,A-12,V(S,S,S*1.16));
        }
        // Flowstone aprons emerge from the outer wall. Trace the limestone
        // face from inside so each toe intersects the rock instead of
        // leaving a narrow slot between the deposit and the bank.
        const auto& Room=Halls[4];
        const V Centre=Station(Room.East,Room.South,Room.Bed);
        for(const FVector2D Run:{FVector2D(54.,1.31),FVector2D(166.,.82),
                                 FVector2D(203.,1.18),FVector2D(313.,.92)})
        {
            for(int Rib=-3;Rib<=3;++Rib)
            {
                const double Degrees=Run.X+Rib*4.44+Rand(-.73f,.73f);
                const V Out=FRotator(0.,Degrees,0.).Vector();
                V Toe=Centre+Out*13.;
                FSection Edge;
                for(int Step=0;Step<42;++Step)
                {
                    Edge=FSection{};
                    Edge.Sample(Toe.X,Toe.Y,Lines);
                    if(Edge.Air(Toe.X,Toe.Y,Edge.Bed+.64)<.49) break;
                    Toe+=Out*.19;
                }
                if(Edge.Path<4.4 || Edge.Gap<.05 || Edge.Gap>2. || Edge.Bed>80. ||
                    V::Dist2D(Toe,FRegentPath::Origin())<4.2) continue;
                Toe.Z=Edge.Bed;
                const double S=Run.Y*(1.-.121*FMath::Abs(Rib));
                const double Axis=Degrees+Rand(-11.f,11.f);
                // Older broad deposits alternate with short tapered fans.
                // Do not clamp every tip to the same height under a low roof.
                const double Crown=FMath::Min((Edge.Roof-Edge.Bed)*.234,S*Rand(1.01f,1.67f));
                const double H=Crown*(Rib==0?1.08:Rib==-1?.42:Rib==1?.61:Rib==2?.31:.68);
                if(Rib==-2 || Rib==3)
                    Kit.Add(TEXT("ValeCragBed"),Toe-Z*.23,Axis,V(.87*S,1.11*S,.72*S));
                else
                    Kit.Add(TEXT("ValeCragOrgan"),Toe+Out*.21-Z*.29,Axis+(Rib==1?152.:0.),
                        V((Rib==0?1.19:.84)*S,.88*S,H));
                Kit.Add(Rib%2?TEXT("ValeCragTalus"):TEXT("ValeCragCandles"),
                    Toe-Out*(.56*S)-Z*.21,Axis+Rand(-18.f,18.f),V(.71*S,1.02*S,.66*S));
                if(Rib%2==0)
                {
                    const V Lip=Toe-Out*1.12;
                    FSection Roof;
                    Roof.Sample(Lip.X,Lip.Y,Lines);
                    Drip(TEXT("ValeCragCurtain"),Lip.X,Lip.Y,Roof,Axis,V(.93*S,S,1.15*S));
                }
            }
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
            if(MereRadius(N,E)<1.1 && (S>.18 || MereRadius(N,E)<.73)) continue;
            Kit.Slope(TEXT("ValeSpall"),V(N,E,C.Bed-.066*S),FRotator(Rand(-9,9),Rand(-178,178),Rand(-9,9)),
                V(S,S*.79,S*.38));
        }
    }
    void LightCaves(AActor* Owner,FWorkshop& Kit,const TArray<FBore>& Lines)
    {
        // Cold light from the open sink and a little sky returning off the
        // two pools. There are no artificial light sources on the routes.
        const FLinearColor Sky(.43f,.59f,.74f);
        Shaft(Owner,Station(84,302,105),Station(67,295,91),Sky,1850,46);
        Glow(Owner,Station(75,298,99),Sky,243,17);
        const FLinearColor Bounce(.23f,.47f,.62f);
        Glow(Owner,Station(89,219,95.2),Bounce,421,18);
        Glow(Owner,Station(126,274,83.6),Bounce,546,20);
        Glow(Owner,Station(118,270,82.6),Sky,303,14);
        Glow(Owner,Station(136,265,83.3),Sky,342,14);
        // Subtle diffuse spill above the bends. Broad sources with no
        // specular image keep the next footing just visible at night.
        for(auto P:{Station(72,273,95),Station(66,241,95),Station(82,179,111),
                    Station(170,263,96),Station(184,214,99),Station(126,253,86),
                    Station(108,276,87),Station(137,261,84.6),Station(117,266,84.7)})
        {
            const bool NearWater=P.Z<89.;
            auto* Fill=Glow(Owner,P,Sky,NearWater?212.f:86.f,NearWater?13.f:15.f);
            Fill->SetSpecularScale(0.f);
            Fill->SetVolumetricScatteringIntensity(.02f);
            Fill->SetMaxDrawDistance(3000.f);
            Fill->SetMaxDistanceFadeRange(820.f);
        }
        // Broad indirect light grazing the wet columns and the far bank.
        Shaft(Owner,Station(92,217,104),Station(81,215,93),Sky,710,49);
        Shaft(Owner,Station(122,267,88),Station(132,279,79),Sky,1360,45);

        // A single low hand lantern sits on the dry stone beside the
        // empty helm, outside both the draw and the knight's first stride.
        const V Seat=FRegentPath::Origin();
        const FRotator Face(0.,FRegentPath::Yaw(),0.);
        V BasePoint=Seat+Face.RotateVector(V(.54,-1.29,0.));
        FSection C;
        C.Sample(BasePoint.X,BasePoint.Y,Lines);
        BasePoint.Z=C.Bed;
        Kit.Add(TEXT("ValeMereLantern"),BasePoint,Face.Yaw+25.);
        auto* Wick=Glow(Owner,BasePoint+Z*.16,FLinearColor(1.f,.51f,.211f),109.f,7.9f);
        Wick->SetSourceRadius(7.f);
        Wick->SetCastShadows(true);
        // A little warmth reflected back off the rock softens the visor.
        Glow(Owner,BasePoint+Z*.97,FLinearColor(1.f,.62f,.33f),34.f,4.4f);
        Glow(Owner,Seat+Face.RotateVector(V(2.,.53,2.37)),FLinearColor(.92f,.70f,.51f),82.f,6.6f);
    }
}
float SkyCover(FVector P)
{
    // Adjacent passages can be close in plan but well below a skylight.
    // Use the distance in three dimensions to the open part of each cut.
    const double Sink=Fade(15.,28.,V::Dist(P,Station(74,303,96)));
    const double Cleft=Fade(6.,17.,V::Dist(P,Station(134,195,113)));
    const double Ward=Fade(4.,16.,V::Dist(P,Station(192,320,97)));
    return float(FMath::Min3(Sink,Cleft,Ward));
}
bool InBlackMere(FVector P)
{
    // Use the very same chamber footprint as the carved rock, including
    // the dry shelf. The water disc is offset towards the deeper bank.
    const double Height=P.Z-Halls[4].Bed;
    return Height>=-3. && Height<Halls[4].Rise && MereRadius(P.X,P.Y)<=1. && UnderHill(P);
}

void Build(AActor* Estate,FWorkshop& Kit)
{
    const double Began=FPlatformTime::Seconds();
    auto* StoneSkin=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_Hollows.M_Hollows"));
    auto* PoolSkin=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_HollowsPool.M_HollowsPool"));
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
    // Reserve the seat and sword after scatter to keep the seeded cave intact.
    for(auto& Pair:Kit.Models)
    {
        const auto Model=Pair.Key.ToString();
        if(Model!=TEXT("ValeSpall") && !Model.StartsWith(TEXT("ValeCrag"))) continue;
        Pair.Value.RemoveAll([Spall=Model==TEXT("ValeSpall")](const FTransform& T)
        {
            const V P=T.GetLocation()*.01;
            return FMath::Abs(P.Z-FRegentPath::H)<2. &&
                V::Dist2D(P,FRegentPath::Origin())<(Spall?4.:1.93)+1.35*T.GetScale3D().GetMax();
        });
    }
    URegentVigil::Station(Estate);
    LightCaves(Estate,Kit,Lines);
    UE_LOG(LogTemp,Display,TEXT("HOLLOWS_BUILD %d faces, %.1f ms geometry, %.1f ms assembly"),
        Triangles,(Cook-Began)*1000.,(FPlatformTime::Seconds()-Cook)*1000.);
}
}
