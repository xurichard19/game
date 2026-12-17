#include "Masonry.h"
#include "Workshop.h"

namespace Masonry
{
namespace
{
    using namespace Survey::Falls;
    using Survey::Fade;
    using Survey::Noise;

    void Stitch(Batch& M,int Last,int Stride)
    {
        M.Indices.Append({Last-Stride-1,Last-1,Last,Last-Stride-1,Last,Last-Stride});
    }

    // Continue the wet surface from each weir up to its collecting basin.
    // The bed rises through the margins so no cut edge is visible.
    void Reach(Batch& Water,double Start,double End)
    {
        constexpr int Columns=40;
        const int Rows=FMath::CeilToInt((End-Start)*1.6);
        for(int I=0;I<=Rows;++I)
        {
            const double N=FMath::Lerp(Start,End,1.-double(I)/Rows);
            const double Mid=Axis(N), Spread=Width(N);
            for(int J=0;J<=Columns;++J)
            {
                const double Side=2.*J/Columns-1., E=Mid+Side*(Spread+3.);
                const double Foam=FMath::Max(Fade(6.,0.,N-Start),
                    Start==LowerLip ? Fade(12.,0.,FMath::Abs(N-521.)) : .1);
                const double H=Level(N)+.074*Noise(N,E,4.)+.032*Noise(N,E,1.5);
                const int Vtx=Water.Push(V(N,E,H),Z,FColor(117,255*Fade(1.,.42,FMath::Abs(Side)),228*Foam),22);
                if(I && J) Stitch(Water,Vtx,Columns+1);
            }
        }
    }

    struct FCataract
    {
        double Lip,Landing,Base,Drift;
        // Each tongue follows a separate ballistic arc from the last ledge.
        // Small changes of initial speed separate the strands on the way down.
        void Ribbon(Batch& M,double Offset,double Half,double Speed,double DriftY,int Seed,bool Veil) const
        {
            const double Top=Level(Lip), Height=Top-Base;
            const double Run=(Lip-Landing)*Speed;
            const int Cols=Veil?9:25;
            constexpr int Rows=64,Above=6;
            for(int I=-Above;I<=Rows;++I)
            {
                const double T=double(I)/Rows;
                const double Time=FMath::Max(0.,T);
                const double Arc=Time*Time;
                const double Reach=FMath::Max(0.,-T*Run*2.);
                const double Drop=(Height+1.4)*Arc;
                const double Length=FMath::Sqrt(FMath::Square(Run*Time)+Drop*Drop);
                for(int J=0;J<=Cols;++J)
                {
                    const double U=double(J)/Cols, Cross=U*2.-1.;
                    const double Flute=Noise(Cross*Half,Seed,1.21);
                    const double Air=Fade(0.,.49,Time);
                    const double Pitch=Run*(1.+.18*Flute);
                    const double Lead=Time*Pitch;
                    const double Waver=Noise(U*4.+Seed*.37,Length*.096,1.5);
                    const double Shelf=1.2*Noise(Offset+Cross*Half,Lip,4.)+.18*Offset;
                    const double N=Lip+Reach-Lead+Shelf*Fade(2.,0.,Reach)+.38*Flute+.48*Waver*Air;
                    const double Spread=1.-.19*Fade(0.,.38,Time)+(Veil?.93:.59)*Fade(.47,1.,Time);
                    const double E=Axis(Lip)+Offset+Cross*Half*Spread+(Drift+DriftY)*Time
                                  +Air*(.59*Flute+.78*Waver);
                    const double H=Top+.23+.075*Reach-Drop+.18*Waver+.16*Flute;
                    const V Normal=V(-2.*Height*Time,Air*Flute*5.,Pitch).GetSafeNormal();
                    const int Id=M.Push({N,E,H},Normal,FColor(Veil?64:0,
                        uint8((Veil?181.:243.)*Fade(3.1,.1,Reach)),uint8(Seed),uint8(255.*Arc)),0);
                    M.UV[Id]={U,Length-Reach};
                    if(I>-Above && J) Stitch(M,Id,Cols+1);
                }
            }
        }

        void Impact(Batch& Froth,Batch& Mist,FRandomStream& Seed,bool Upper) const
        {
            const double E=Axis(Lip)+Drift;
            // Match the pool's local slope and waves, with a small separation
            // to keep the foam legible at a grazing angle.
            for(int Patch=0;Patch<6;++Patch)
            {
                const double Shift=Patch?Seed.FRandRange(-6.f,4.f):0.;
                const double Across=Patch?Seed.FRandRange(-7.f,7.f):0.;
                const double Span=(Patch?Seed.FRandRange(3.f,7.f):13.)*(Upper?.73:1.);
                constexpr int Grid=16;
                for(int I=0;I<=Grid;++I)
                for(int J=0;J<=Grid;++J)
                {
                    const double U=double(I)/Grid,W=double(J)/Grid;
                    const double N=Landing+Shift+Span*1.18*(.5-U);
                    const double Y0=E+Across+(W-.5)*Span*2.32;
                    const double H=Upper ? Level(N)+.074*Noise(N,Y0,4.)+.032*Noise(N,Y0,1.5)
                        : Survey::Water(N)+.021*Noise(N,Y0,3.)+.044*Noise(N,Y0,8.);
                    const int Id=Froth.Push({N,Y0,H+.068+.013*Patch},Z,FColor(192,Patch?195:255,39*Patch+3),0);
                    Froth.UV[Id]={U,W};
                    if(I && J) Stitch(Froth,Id,Grid+1);
                }
            }
            for(int I=0;I<14;++I)
            {
                const double Size=Upper?.66:1.;
                const double S=Size*(I<3?17.:Seed.FRandRange(5.f,12.f));
                const double H=Size*(I<3?25.:Seed.FRandRange(6.f,16.f));
                const V Foot(Landing+Seed.FRandRange(-4.8f,3.2f),E+Seed.FRandRange(-7.f,7.f),Base-1.8);
                const double Angle=Seed.FRandRange(-1.38f,1.38f);
                const V Right(FMath::Sin(Angle),FMath::Cos(Angle),0.);
                const V Lift=Z*H+V(-S*.38,Seed.FRandRange(-3.f,3.f),0.);
                // Tilt a few sheets almost flat to carry the spray downstream.
                const V Height=I%4?Lift:V(-1.18*S,0.,H*.27);
                const V Normal=(Height^Right).GetSafeNormal();
                for(int J=0;J<4;++J)
                {
                    const double U=J%2,T=J/2;
                    const int Id=Mist.Push(Foot+Right*(S*(2.*U-1.))+Height*T,
                        -Normal,FColor(128,I<3?128:181,I*17+1),0);
                    Mist.UV[Id]={U,T};
                    if(J==3) Stitch(Mist,Id,2);
                }
            }
        }
    };


    void Dress(FWorkshop& Kit,const FCataract& Fall,bool Upper,FRandomStream& R)
    {
        static const FName Scar[]={TEXT("ValeCragA"),TEXT("ValeCragB"),TEXT("ValeCragC")};
        auto Rand=[&](float A,float B){return R.FRandRange(A,B);};
        const double Centre=Axis(Fall.Lip);
        const double Scale=Upper?.81:1.;
        const double Top=Level(Fall.Lip);
        // Broken bedding runs behind the water. The largest stacks grow
        // into the two abutments, keeping the middle of the race open.
        for(int Side:{-1,1})
        for(int Rib=0;Rib<=3;++Rib)
        {
            const double E=Centre+Side*(7.7+6.6*Rib+Rand(-1.f,1.f))*Scale;
            const double Extent=Rib?FMath::Max(Top+4.,Understory::FloorAt(Fall.Lip+3.,E)+2.):Top+Rand(-3.f,2.f);
            const double Face=Fall.Lip-Rib*(Upper?2.:3.)+Rand(-1.2f,1.f);
            for(double H=Extent; H>Fall.Base; )
            {
                const double S=Rand(.72f,1.3f)*Scale;
                const V Place(Face-(Extent-H)*.076+Rand(-1.1f,1.1f),E+Rand(-1.1f,1.1f),H-9.*S);
                Kit.Slope(Scar[R.RandRange(0,2)],Place,FRotator(Rand(-9.f,10.f),Rand(153.f,201.f),Rand(-9.f,8.f)),
                    V(Scale*Rand(.88f,1.44f),Scale*Rand(.64f,.98f),S));
                H-=14.*S;
            }
        }
        for(int I=0;I<28;++I)
        {
            const double Z0=Rand(Fall.Base-2.,Top-3.);
            const double North=Fall.Lip-(Top-Z0)*.088;
            Kit.Slope(Scar[I%3],V(North+Rand(-1.8f,2.f),Centre+Rand(-10.f,10.f),Z0-4.),
                FRotator(Rand(-10.f,11.f),Rand(155.f,211.f),Rand(-8.f,11.f)),
                V(Rand(.45f,.82f),Rand(.42f,.72f),Rand(.52f,.97f)));
        }
        // Jointed noses pierce the rim and split the flow. A low rock fin
        // catches one side of each fall, with scree stepping down to the pool.
        const double Sideward=Upper?-1.:1.;
        for(int I=0;I<12;++I)
        {
            const double Edge=I<4?Sideward*(1.7+.48*I):((I%2)?1.:-1.)*Rand(6.8f,9.4f);
            const double S=Rand(1.18f,2.66f)*Scale;
            Kit.Slope(I%2?TEXT("MossRockC"):TEXT("MossRockD"),
                V(Fall.Lip+Rand(-1.8f,1.1f),Centre+Edge*Scale,Top-S*.56),
                FRotator(Rand(-18.f,18.f),Rand(-164.f,175.f),Rand(-11.f,15.f)),V(1.37*S,S*.91,S));
        }
        for(int I=0;I<9;++I)
        {
            const double Height=Fall.Base+(6.+I*2.91)*Scale;
            const double Overhang=(Fall.Lip-Fall.Landing)*.69;
            const V P(Fall.Lip-Overhang+.64*I,Centre+Sideward*(6.9+Rand(-1.f,2.f)),Height-6.2);
            Kit.Slope(Scar[I%3],P,FRotator(Rand(-17.f,5.f),Rand(153.f,201.f),Sideward*12.),
                V(1.1, .68+.27*Rand(0.f,1.f),1.04));
        }
        // Scoured toe stones, heaviest at either shoulder, taper into the pool.
        for(int Side:{-1,1})
        for(int I=0;I<48;++I)
        {
            const double N=Fall.Landing+Rand(-7.f,10.f)*Scale;
            const double E=Centre+Fall.Drift+Side*Rand(9.1f,17.4f)*Scale;
            const double S=Rand(.43f,2.9f)*Scale;
            const double H=Understory::FloorAt(N,E);
            if(H>Fall.Base+8. || H<Fall.Base-5.) continue;
            Kit.Slope(I%2?TEXT("MossRockC"):TEXT("MossRockD"),V(N,E,H-S*.18),
                FRotator(Rand(-16.f,18.f),Rand(-180.f,180.f),Rand(-15.f,19.f)),V(1.3*S,S,S*Rand(.83f,1.38f)));
        }
    }
}

void Headwaters(AActor* Owner,UMaterialInterface* River,FWorkshop& Kit)
{
    using namespace Survey::Falls;
    auto* Skin=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_Falls.M_Falls"));
    if(!ensure(Skin)) return;
    FRandomStream R(517740);
    Batch Basins;
    Reach(Basins,LowerLip,531.);
    Reach(Basins,UpperLip,Spring);
    Basins.Submit(Owner,River,false,false,false,false,78000.f);
    for(bool Upper:{false,true})
    {
        const FCataract Fall=Upper ? FCataract{UpperLip,521.,Level(521.),-7.8} :
                                    FCataract{LowerLip,Plunge,Survey::Water(Plunge),-1.1};
        Dress(Kit,Fall,Upper,R);
        Batch Ribbons,Mist,Froth;
        const double S=Upper?.84:1.;
        const double Split=Upper?-1.:1.;
        Fall.Ribbon(Ribbons,-3.92*S*Split,3.97*S,1.1,-1.33*Split,Upper?12:82,false);
        Fall.Ribbon(Ribbons,-.37*S*Split,1.91*S,.94,.37*Split,Upper?165:107,false);
        Fall.Ribbon(Ribbons,5.76*S*Split,2.34*S,.74,2.35*Split,Upper?219:132,false);
        for(int I=0;I<10;++I)
        {
            const double Offset=(-9.2+I*2.1+R.FRandRange(-.74f,.74f))*S;
            const double Drift=R.FRandRange(-2.3f,2.3f)+Offset*.39;
            const double Half=R.FRandRange(.42f,1.32f)*S;
            Fall.Ribbon(Ribbons,Offset,Half,R.FRandRange(.52f,1.22f),Drift,17*I+(Upper?61:22),true);
        }
        Fall.Impact(Froth,Mist,R,Upper);
        Ribbons.Submit(Owner,Skin,false,false,false,false,75000.f);
        Froth.Submit(Owner,Skin,false,false,false,false,43000.f);
        Mist.Submit(Owner,Skin,false,false,false,false,59000.f);
    }
    // A sheltered slot feeds the upper reach out of sight behind the ridge.
    for(double N=UpperLip+5.;N<=Spring+2.;N+=3.4)
    for(int Side:{-1,1})
    {
        const double E=Axis(N)+Side*(Width(N)+R.FRandRange(.7f,4.7f));
        const double H=Understory::FloorAt(N,E);
        const double S=R.FRandRange(.51f,1.31f);
        Kit.Slope(Side>0?TEXT("ValeCragC"):TEXT("ValeCragA"),V(N,E,H-7.2*S),
            FRotator(R.FRandRange(-14.f,10.f),-Side*90.+R.FRandRange(-27.f,27.f),R.FRandRange(-8.f,8.f)),
            V(.69*S,.63*S,S));
    }
    UE_LOG(LogTemp,Display,TEXT("VALE_FALLS heights=%.1f/%.1f m, tail=%.2f"),Level(UpperLip)-Level(521.),
           Level(LowerLip)-Survey::Water(Plunge),Survey::Water(Plunge));
}
}

