#include "Masonry.h"
#include "Survey.h"
#include "Workshop.h"

namespace Masonry
{
    namespace
    {
        const FColor Lead(53,56,59), Oak(96,65,43), Ochre(177,138,81), Copper(77,97,92);
        constexpr double Tau = 2. * UE_DOUBLE_PI;
        constexpr int Carpentry = 20;
        V Radial(double A) { return X*FMath::Cos(A)+Y*FMath::Sin(A); }

        struct Builder
        {
            Batch &Solid, &D, &Glow;
            FWorkshop& Kit;
            FRandomStream Rand{326};
            FRandomStream Mason{808};

            FColor Patina(FColor C, int Spread=13)
            {
                int K=Rand.RandRange(-Spread,Spread);
                return FColor(C.R+K,C.G+K,C.B+K);
            }

            void Ring(V Centre,V U,V W,double Radius,double Width,FColor Color,int N=16)
            {
                V Previous=Centre+U*Radius;
                for(int I=1; I<=N; ++I)
                {
                    double A=Tau*I/N;
                    V Next=Centre+(U*FMath::Cos(A)+W*FMath::Sin(A))*Radius;
                    D.Rod(Previous,Next,Width,Width,Color,Carved,6);
                    Previous=Next;
                }
            }

            // Gothic mouldings use paired circular arcs tangent to the jambs.
            static V Arch(V Base,V Axis,double Half,double Rise,double T)
            {
                double R=(Half*Half+Rise*Rise)/(2.*Half);
                double A=T*FMath::Atan2(Rise,R-Half);
                return Base+Axis*(Half+R*(FMath::Cos(A)-1.))+Z*(R*FMath::Sin(A));
            }

            void Hood(V Spring,V F,double R,double H,double Width,double Depth,int N=8)
            {
                for(double Sign:{-1.,1.})
                {
                    V L=(Z^F)*Sign;
                    for(int I=0;I<N;I++)
                    {
                        double A=I/double(N),B=(I+1.)/N;
                        V P=Arch(Spring,L,R,H,A), Q=Arch(Spring,L,R,H,B);
                        V S=Arch(Spring,L,R+Width,H+Width*1.13,A), T=Arch(Spring,L,R+Width,H+Width*1.13,B);
                        V Offset=F*(Depth+Rand.FRandRange(-.006f,.006f));
                        D.Quad(P+Offset,S+Offset,T+Offset,Q+Offset,Patina(Trim),Carved);
                        D.Quad(P,Q,Q+Offset,P+Offset,Stone,Carved);
                        D.Quad(S,T,T+Offset,S+Offset,Trim,Carved);
                    }
                }
            }

            void Lancet(V P,V F,double R,double H,bool Lit=false)
            {
                V T=Z^F;
                // Each frame fits the same glass and masonry opening as the original.
                // The smaller arrises reuse the same asset by varying the two axes.
                if(R>=.48 || (P.Z<4. && R>=.32))
                    Kit.Add(TEXT("ArchFrame"),P,F.Rotation().Yaw,V(1.,R/.66,H/5.4));
                double Rise=FMath::Min(H*.43,1.54*R);
                double J=H-Rise;
                V GlassBase=P+F*.038, Spring=GlassBase+Z*J;
                Batch& Panel=Lit?Glow:D;
                FColor Color=Lit ? Patina(FColor(128,83,43),25) : Patina(Glass,6);
                Panel.Quad(GlassBase-T*R,GlassBase+T*R,Spring+T*R,Spring-T*R,Color,Wood);
                for(double Side:{-1.,1.})
                {
                    V Last=Spring+T*Side*R;
                    for(int I=1;I<=8;I++)
                    {
                        V A=Arch(Spring,T*Side,R,Rise,I/8.);
                        Panel.Triangle(Spring,Last,A,Color,Wood);
                        Last=A;
                    }
                    V Jamb=P+T*Side*(R+.102);
                    D.Block(Jamb+F*.082,F*.16,T*.1,J+.08,Trim,Carved);
                    D.Block(Jamb+F*.11+Z*(J-.076),F*.18,T*.146,.135,Trim,Carved);
                    D.Block(Jamb+F*.063-T*Side*.11,F*.083,T*.048,J,Lead,Carved);
                }
                Hood(P+Z*J,F,R,Rise,.196,.246);
                D.Block(P+F*.083-Z*.19,F*.32,T*(R+.31),.20,Trim,Carved);
                D.Block(P+F*.067-Z*.26,F*.25,T*(R+.22),.075,Stone,Carved);
                if(R>.46)
                {
                    D.Block(P+F*.104,F*.071,T*.047,H*.94,Lead,Carved);
                    if(H>3.8)
                    {
                        Ring(P+F*.106+Z*(J+Rise*.53),T,Z,R*.28,.052,Stone,12);
                        for(double Side:{-1.,1.}) Hood(P+T*(Side*R*.5)+Z*(J-.32),F,R*.45,R*.68,.075,.142,4);
                    }
                }
                for(int I=1; I<=int(J/.84); I++)
                    D.Block(P+Z*(J*I/(1+int(J/.84)))+F*.094,F*.028,T*R,.045,Lead,Carved);
            }

            void Pinnacle(V P,double R,double H)
            {
                D.Round(P,R,H*.22,Trim,Carved,8);
                D.Round(P+Z*H*.18,R*1.2,H*.058,Trim,Carved,8);
                D.Rod(P+Z*H*.238,P+Z*H,R*1.12,0,Slate,Roof,8);
                D.Round(P+Z*(H*.93),R*.075,H*.21,Iron,Wood,6);
                D.Round(P+Z*(H*1.03),R*.17,H*.045,Ochre,Carved,6);
            }

            void Buttress(V P,V F,double H)
            {
                V T=Z^F;
                for(int K=0;K<3;K++)
                {
                    double Depth=1.36-.34*K,Half=.59-.102*K;
                    V Base=P+Z*(K*H/3.-.11);
                    V End=Base+Z*(H/3.-.39);
                    Batch& Pier=K?D:Solid;
                    Pier.Block(Base+F*(Depth*.48),F*(Depth*.52),T*Half,H/3.-.39,Patina(Stone));
                    D.Block(End,F*Depth*.99,T*(Half+.065),.17,Patina(Trim),Carved);
                    V Q=End+Z*.16+F*Depth;
                    V Tip=Q-F*.43+Z*.31;
                    D.Quad(Q-T*Half,Q+T*Half,Tip+T*Half,Tip-T*Half,Stone,Carved);
                    for(double Side:{-1.,1.})
                        D.Triangle(Q+T*Half*Side,Tip+T*Half*Side,Q+T*Half*Side-F*.43,Trim,Carved);
                }
                D.Block(P+F*.67,F*.79,T*.68,1.09,Patina(Stone));
                D.Block(P+F*.64+Z*1.09,F*.83,T*.71,.13,Trim,Carved);
                // Proud end-stones and two reveal lines articulate each change
                // of pitch at the buttress without changing its collision.
                for(int I=0;I<3;I++)
                {
                    const double Depth=1.36-.34*I,Half=.59-.102*I;
                    const double B=I*H/3., End=B+H/3.-.52;
                    for(double Ht=B+.11;Ht<End-.41;Ht+=.39)
                    {
                        const double Out=Mason.FRandRange(.025f,.082f);
                        const int C=Mason.RandRange(111,144);
                        D.Block(P+F*(Depth-.12+Out)+Z*Ht,F*.121,T*(Half+.02),.378,
                                FColor(C,C-6,C-15),Carved);
                    }
                    V Nosing=P+F*(Depth*.49)+Z*(End-.147);
                    D.Block(Nosing,F*(Depth*.56),T*(Half+.033),.071,Stone,Carved);
                }
            }

            // Keep openings clear of the intersecting wings and turrets.
            bool Occluded(V P)
            {
                for(auto H:Survey::Halls)
                    if(FMath::Abs(P.X-H.X)<H.Depth*.5 && FMath::Abs(P.Y-H.Y)<H.Width*.5 && P.Z<H.Height) return true;
                for(auto T:Survey::Towers)
                    if(FMath::Square(P.X-T.X)+FMath::Square(P.Y-T.Y)<T.Depth*T.Depth && P.Z<T.Height) return true;
                return P.X>=36. && P.X<=45.1 && FMath::Abs(P.Y)<11. && P.Z<31.;
            }

            void Facade(V P,V F,double Length,double H,bool InnerGallery)
            {
                V T=Z^F;
                int Bays=FMath::Max(2,FMath::RoundToInt(Length/6.1));
                double Pitch=Length/Bays;
                for(int I=0;I<=Bays;I++)
                {
                    V Pier=P+T*(I*Pitch-Length*.5);
                    if(!Occluded(Pier+F*.34))
                    {
                        if(I==0 || I==Bays || I%3==0)
                        {
                            Buttress(Pier,F,H-.8);
                            if(I%2==0) Pinnacle(Pier+F*.26+Z*(H-.5),.61,4.62);
                        }
                        else if(!InnerGallery)
                        {
                            // Downpipe, rain hopper and metal saddles.
                            V Foot=Pier+F*.43;
                            D.Round(Foot-Z*.07,.099,H-.47,Copper,Carved,7);
                            D.Rod(Foot+Z*(H-1.17),Foot+Z*(H-.64),.12,.34,Copper,Carved,7);
                            for(double J=1.;J<H-1.;J+=3.48)
                                D.Block(Foot-F*.19+Z*J,F*.33,T*.135,.10,Lead,Carved);
                        }
                    }
                    if(I==Bays) break;
                    V Bay=Pier+T*Pitch*.5;
                    if(Occluded(Bay+F*.35)) continue;
                    // Deep corbel tables under the parapet, with the stone
                    // soffit divided by individual angled bearing blocks.
                    for(int J=0;J<5;J++)
                    {
                        V End=Bay+T*((J-2.)*Pitch*.2)+Z*(H-1.17);
                        D.Block(End-Z*.219,F*.36,T*.158,.229,Trim,Carved);
                        D.Block(End-Z*.552,F*.199,T*.119,.336,Stone,Carved);
                        D.Quad(End-T*.126+F*.194-Z*.512,End+T*.126+F*.194-Z*.512,
                               End+T*.126+F*.347-Z*.21,End-T*.126+F*.347-Z*.21,Trim,Carved);
                        for(double Side:{-1.,1.})
                        {
                            V Q=End+T*(Side*.125)-Z*.211;
                            D.Triangle(Q+F*.347,Q+F*.195,Q+F*.195-Z*.309,Trim,Carved);
                        }
                    }
                    // Alternate the ashlar sizes and projection of the battered
                    // plinths to disrupt the long flat panel at human eye height.
                    for(int J=0;J<3;J++)
                    {
                        double At=-Pitch*.5;
                        while(At<Pitch*.5-.07)
                        {
                            double Remaining=Pitch*.5-At;
                            double L=Remaining<1.39?Remaining:Mason.FRandRange(.56f,1.23f);
                            double Relief=Mason.FRandRange(.045f,.132f);
                            V Joint=Bay+T*(At+L*.5)+F*Relief+Z*(.093+.327*J);
                            int Tint=Mason.RandRange(80,126);
                            D.Block(Joint,F*(Relief+.036),T*(L*.5-.0085),.318,
                                    FColor(Tint,Tint-5,Tint-11),Carved);
                            At+=L;
                        }
                    }
                    D.Block(Bay+Z*1.349,F*.245,T*(Pitch*.5),.063,Stone,Carved);
                    double Storey=H>=30?6.9:(H>=20?5.75:5.1);
                    for(double Level=1.57;Level<H-3.2;Level+=Storey)
                    {
                        if(InnerGallery && Level<5.) continue;
                        V Base=Bay+Z*Level;
                        bool Lit=Rand.FRand()<(Level>6. && Level<16.?.19f:.06f);
                        if(Level<3.)
                        {
                            if(I%4!=0) Lancet(Base+Z*.57,F,.34,1.94,Lit);
                        }
                        else if((I%4)==1 || H<20 || Level>15.)
                        {
                            for(double Side:{-1.,1.})
                                Lancet(Base+T*Side*.88,F,.55,Storey*.65,Lit);
                        }
                        else Lancet(Base,F,.92,Storey*.75,Lit);
                    }
                }
            }

            void Chimney(V P,double H)
            {
                D.Box(P,1.54,2.48,H,Patina(Stone));
                D.Box(P+Z*(H-.78),1.7,2.64,.19,Trim,Carved);
                D.Box(P+Z*H,1.95,2.9,.35,Trim,Carved);
                for(int K=-1;K<=1;K++)
                {
                    V Pot=P+Z*(H+.35)+Y*.746*K;
                    double L=Rand.FRandRange(.68f,1.15f);
                    D.Rod(Pot,Pot+Z*L,.29,.22,Bark,Carved,9);
                    D.Round(Pot+Z*(L-.097),.28,.137,Iron,Carved,9);
                }
            }

            void Hall(Survey::FFootprint H)
            {
                V C(H.X,H.Y,0);
                double Depth=H.Depth,W=H.Width,Height=H.Height;
                // Lower, battered footings close small gaps where the terrain falls away.
                Solid.Box(C-Z*6,Depth,W,Height+6,Patina(Stone,7));
                Solid.Box(C-Z*5,Depth+.57,W+.57,6.09,Stone);
                D.Box(C+Z*1.09,Depth+.76,W+.76,.21,Trim,Carved);
                D.Box(C+Z*(Height-1.15),Depth+.4,W+.4,.58,Stone);
                D.Box(C+Z*(Height-.59),Depth+.85,W+.85,.60,Trim,Carved);
                for(double Side:{-1.,1.})
                {
                    Facade(C+X*(Depth*.5*Side),X*Side,W,Height,false);
                    Facade(C+Y*(W*.5*Side),Y*Side,Depth,Height,H.Y==55 && Side<0);
                }
                V U=Depth>W?X:Y, R=Z^U;
                double L=FMath::Max(Depth,W)*.5,B=FMath::Min(Depth,W)*.5;
                V Base=C+Z*(Height-.05), Top=Base+Z*B*(Height>30?.42:.83);
                double Peak=FMath::Max(1.,L-B*.46);
                for(double Side:{-1.,1.})
                {
                    D.Quad(Base+R*(Side*B)-U*L,Base+R*(Side*B)+U*L,Top+U*Peak,Top-U*Peak,Slate,Roof);
                    D.Triangle(Base+U*(Side*L)+R*B,Base+U*(Side*L)-R*B,Top+U*(Side*Peak),Slate,Roof);
                    for(double S:{-1.,1.})
                        D.Rod(Base+U*L*Side+R*B*S,Top+U*Peak*Side,.12,.12,Lead,Carved,6);
                    for(double A=-L+.71;A<L;A+=2.52)
                    {
                        V P=Base+U*A+R*(Side*B);
                        D.Block(P,U*.71,R*.40,1.13,Patina(Stone));
                        D.Block(P+Z*1.13,U*.81,R*.49,.17,Trim,Carved);
                    }
                    for(double A=-B+.64;A<B;A+=2.52)
                        D.Block(Base+R*A+U*(Side*L),U*.41,R*.74,1.22,Stone);
                    if(Height<32) Chimney(Base+U*Peak*.68*Side+R*B*.47,B*.84+Rand.FRandRange(.1f,2.1f));
                    if(L>20)
                    {
                        // Stepped dormers divide the long slate roof.
                        for(double At=-Peak+3.8;At<Peak;At+=9.55)
                        {
                            V P=Base+U*At+R*(B-1.6)*Side;
                            double DH=4.83;
                            D.Block(P-R*2.3*Side,R*2.3,-U*1.43,DH,Patina(Stone));
                            Lancet(P+Z*1.83,Side*R,.46,2.11,Rand.FRand()<.09f);
                            for(double Q:{-1.,1.})
                            {
                                V Eave=P+Z*DH+U*1.63*Q, Tip=P+Z*(DH+1.64);
                                D.Triangle(P+Z*DH,Eave,Tip,Trim,Carved);
                                D.Quad(Eave,Tip,Tip-R*Side*6.7,Eave-R*Side*6.7,Slate,Roof);
                                D.Rod(Eave,Tip,.111,.111,Trim,Carved,5);
                            }
                        }
                    }
                }
                D.Rod(Top-U*Peak,Top+U*Peak,.18,.18,Lead,Carved,6);
                if(Height>30)
                {
                    Bartizan(C+V(-8.8,-15.,32.),3.18,19.);
                    Bartizan(C+V(-8.8,15.,32.),2.77,14.);
                    Chimney(C+V(2.,-5.,40.),11.43);
                }
            }

            // Small projecting turrets sit on a corbel that transfers back to the tower wall.
            void Bartizan(V P,double R,double H)
            {
                D.Rod(P-Z*2.,P+Z*1.15,.29*R,R,Stone,Wall,14);
                for(double T:{.39,.65,.89})
                    D.Round(P+Z*(3.15*T-2.),R*(.38+.71*T),.23,Trim,Carved,14);
                D.Round(P+Z*1.1,R,H-1.1,Patina(Stone,7),Wall,14);
                for(double A:{1.31,H-1.03,H-.29})
                    D.Round(P+Z*A,R*1.08,.28,Trim,Carved,14);
                for(int I=0;I<4;I++)
                {
                    V F=Radial(Tau*I/4.);
                    Lancet(P+R*F+Z*(H-4.5),F,.32,2.49);
                }
                Spire(P+Z*H,R*1.12,4.85*R,16);
            }

            void Spire(V P,double R,double H,int N)
            {
                V Top=P+Z*H;
                Kit.Add(TEXT("Skyline"),Top);
                // The bell-shaped skirt sheds rain clear of the corbel table.
                D.Rod(P,P+Z*(H*.085),R,R*.77,Slate,Roof,N);
                D.Rod(P+Z*(H*.085),P+Z*(H*.15),R*.77,R*.68,Slate,Roof,N);
                D.Rod(P+Z*(H*.15),Top,R*.68,.057,Slate,Roof,N);
                D.Round(P-Z*.11,R*1.01,.16,Lead,Carved,N);
                for(int I=0;I<N;I+=2)
                {
                    V F=Radial(Tau*I/N);
                    V Knee=P+Z*H*.15+F*R*.68;
                    D.Rod(Knee,Top,.061,.031,Lead,Carved,4);
                }
                D.Round(Top-Z*.35,.082,2.46,Lead,Carved,7);
                D.Rod(Top+Z*.12,Top+Z*.49,.115,.289,Ochre,Carved,9);
                D.Rod(Top+Z*.49,Top+Z*.82,.289,.078,Ochre,Carved,9);
                D.Rod(Top+Z*1.48-Y*.49,Top+Z*1.48+Y*.49,.048,.048,Lead,Carved,7);
            }

            void Tower(Survey::FFootprint T)
            {
                V P(T.X,T.Y,0.);
                double R=T.Depth,H=T.Height;
                bool Flat=(T.X==-5 && T.Y<0) || (T.X==45 && T.Y>0) || (T.X==79 && T.Y<0);
                if(Flat) H+=2.5;
                Solid.Round(P-Z*5.,R,H+5.,Patina(Stone,5),Wall,32);
                Solid.Rod(P-Z*5.,P+Z*1.57,R+1.01,R+.32,Stone,Wall,32);
                for(double A:{1.53,H*.54,H-2.11,H-.95})
                    D.Round(P+Z*A,R+.41,.28,Trim,Carved,32);
                D.Rod(P+Z*(H-1.85),P+Z*(H-.55),R+.1,R+.97,Stone,Carved,32);
                D.Round(P+Z*(H-.65),R+1.04,.69,Trim,Carved,32);
                D.Round(P+Z*H,R+.83,.63,Stone,Wall,32);
                if(Flat)
                {
                    for(double A:{.57,2.51,4.37})
                        Bartizan(P+Radial(A)*R+Z*(H-3.85),1.56,8.6);
                    if(T.X==45)
                    {
                        D.Round(P+Z*H,3.62,10.,Stone,Wall,12);
                        D.Round(P+Z*(H+9.4),4.,.65,Trim,Carved,12);
                        Spire(P+Z*(H+10),4.18,19.,16);
                    }
                    else
                    {
                        // A low roof keeps the parapet skyline distinct from the taller spires.
                        D.Rod(P+Z*(H+.62),P+Z*(H+3.62),R-.51,.31,Slate,Roof,24);
                        Chimney(P+Z*H+Y*3,4.37);
                    }
                }
                else
                {
                    double Height=R*(T.X>89?4.1:(T.Y<0?2.35:2.95));
                    Spire(P+Z*(H+.48),R+.49,Height,32);
                }
                for(int I=0;I<16;I++)
                {
                    double A=(I+.5)*(Tau/16.);
                    V F=Radial(A), Tangent=Z^F;
                    V Parapet=P+F*(R+.58)+Z*(H+.61);
                    D.Block(Parapet,F*.461,Tangent*(R*.117),1.04,Patina(Stone));
                    D.Block(Parapet+Z*1.04,F*.54,Tangent*(R*.117+.082),.16,Trim,Carved);
                    V Rib=P+F*R;
                    if(!Occluded(Rib+.55*F) && I%2==0)
                    {
                        for(double L=3.3;L<H-4.4;L+=6.55)
                            Lancet(Rib+Z*L,F,L<5.?.24:.50,L<5.?1.88:3.31,Rand.FRand()<.074f);
                    }
                    else if(I%2==1)
                    {
                        D.Block(Rib,F*.21,Tangent*.31,H-1.48,Stone);
                        D.Block(Rib+Z*(H-3),F*.38,Tangent*.43,1.77,Trim,Carved);
                    }
                    V Toe=Rib+Z*(H-2.76);
                    D.Block(Toe+.28*F,F*.36,Tangent*.25,1.23,Patina(Stone));
                    D.Block(Toe+.52*F+Z*.68,F*.37,Tangent*.29,1.32,Patina(Trim));
                }
            }

            void TimberDoors(V P)
            {
                // Double doors, individually scribed and iron-bound under a recessed stone hood.
                const double R=2.08,J=3.42,H=3.19;
                Kit.Add(TEXT("Portal"),P,180.);
                const double ArcRadius=(R*R+H*H)/(2*R);
                V Spring=P+Z*J;
                for(int I=0;I<24;I++)
                {
                    double A=(I-12)*R/12.,B=A+R/12.;
                    auto Crown=[&](double U)
                    {
                        return FMath::Sqrt(ArcRadius*ArcRadius-FMath::Square(FMath::Abs(U)+ArcRadius-R));
                    };
                    V Base=P-X*Rand.FRandRange(.069f,.099f);
                    V Left=Base+Y*A,Right=Base+Y*B;
                    double Ha=J+Crown(A), Hb=J+Crown(B);
                    D.Quad(Left+Z*Ha,Right+Z*Hb,Right,Left,Patina(Oak,16),Carpentry);
                    D.Box(Left,.047,.017,Ha,Iron,Wood);
                    D.Box(Left+X*.027,.066,.009,Ha,Bark,Wood);
                }
                D.Box(P-X*.13,.11,.106,J+H,Lead,Carved);
                for(double Side:{-1.,1.})
                {
                    V S=Y*Side;
                    // Round stone back plates carry the carved spandrel flowers.
                    V Cartouche=P+S*2.907+Z*7.547;
                    D.Rod(Cartouche+X*.019,Cartouche-X*.107,.635,.64,Stone,Carved,32);
                    D.Rod(Cartouche-X*.106,Cartouche-X*.209,.599,.552,Lead,Carved,32);
                    for(double L:{.38,1.12,2.84,4.})
                    {
                        V Band=P+S*.99-X*.166+Z*L;
                        D.Box(Band,.086,1.93,.12,Iron,Carved);
                        for(int K=0;K<7;K++)
                        {
                            V Boss=Band+Z*.06+S*(K-3)*.26;
                            D.Rod(Boss-X*.045,Boss-X*.079,.04,.021,Lead,Carved,7);
                        }
                        for(double A:{-.27,.27})
                        {
                            V End=Band-X*.06+S*.61+Z*(.06+A);
                            D.Rod(Band-X*.05+S*.04+Z*.06,End,.059,.042,Iron,Carved,6);
                            Ring(End,S,Z,.102,.029,Lead,12);
                        }
                    }
                    V Handle=P+Z*1.61+S*.34;
                    D.Rod(Handle-X*.13,Handle-X*.218,.142,.097,Ochre,Carved,12);
                    Ring(Handle-X*.237-Z*.127,S,Z,.139,.029,Ochre,18);
                    for(int I=0;I<5;I++)
                    {
                        double Half=R+.142+I*.245;
                        V Jamb=P+S*Half-X*(.22+I*.184);
                        D.Round(Jamb,.161,J,Patina(Trim),Carved,10);
                        for(double A:{0.,.18,J-.25,J-.105})
                            D.Round(Jamb+Z*A,.226,.15,Patina(Stone),Carved,10);
                    }
                    Solid.Box(P+S*3.08-X*.57,1.27,1.88,J,Stone);
                }
                for(int I=0;I<5;++I)
                    Hood(Spring,-X,R+I*.244,H+I*.278,.249,.346+I*.191,16);
                // Layers of radial arch stones and impost blocks above the carved arch.
                for(double S:{-1.,1.})
                {
                    V Last=Spring+Y*S*3.42-X*1.22;
                    for(int I=1;I<=17;I++)
                    {
                        V Next=Arch(Spring,Y*S,3.42,H+1.67,I/17.)-X*1.22;
                        D.Rod(Last,Next,.14,.14,Patina(Trim),Carved,8);
                        Last=Next;
                    }
                }
            }

            void Rose(V C)
            {
                // Vary the opacity and colour of the individual pieces of stained glass.
                constexpr int Segments=96;
                auto Ray=[](double Angle){return Y*FMath::Cos(Angle)+Z*FMath::Sin(Angle);};
                const FColor Hues[]={FColor(82,32,16),FColor(143,78,35),FColor(35,37,48),FColor(181,112,64)};
                for(int I=0;I<Segments;I++)
                {
                    V A=Ray(Tau*I/Segments),B=Ray(Tau*(I+1)/Segments);
                    double Inner=0;
                    for(double R:{.52,1.21,2.25,3.33,3.89,4.44})
                    {
                        int Index=Inner==0 ? 3 : (I/2+int(Inner*10))%4;
                        FColor Hue=Patina(Hues[Index],8);
                        if(Inner==0) Glow.Triangle(C,C+A*R,C+B*R,Hue,Carved);
                        else Glow.Quad(C+A*Inner,C+A*R,C+B*R,C+B*Inner,Hue,Carved);
                        double Width=(R>4.?.244:(R==2.25 || R==3.33?.028:.108));
                        D.Rod(C-X*.19+A*R,C-X*.19+B*R,Width,Width,R>4?Trim:Lead,Carved,5);
                        Inner=R;
                    }
                    if(I%8==0)
                    {
                        V Petal=C-X*.21+A*2.54;
                        D.Rod(C-X*.147+A*.51,C-X*.147+A*4.42,.092,.092,Stone,Carved,6);
                        Ring(Petal,A*1.34,(A^X)*.537,1.,.106,Stone,18);
                        Ring(C-X*.211+Ray(Tau*(I+4)/Segments)*3.41,A,A^X,.37,.084,Trim,12);
                    }
                }
                Ring(C-X*.2,Y,Z,4.89,.184,Trim,64);
                Ring(C-X*.165,Y,Z,5.12,.095,Stone,64);
                // Cut stone voussoirs and a second dark ring behind the outer
                // archivolt leave deep radial joints in the rose surround.
                for(int I=0;I<64;I++)
                {
                    double A=(I+.026)*Tau/64.,B=(I+.974)*Tau/64.;
                    V L=Ray(A),R=Ray(B),Face=C-X*Mason.FRandRange(.086f,.146f);
                    V Cut[]={L*4.578,L*5.148,R*5.148,R*4.578};
                    int Tint=Mason.RandRange(124,161);
                    D.Quad(Face+Cut[0],Face+Cut[1],Face+Cut[2],Face+Cut[3],
                           FColor(Tint,Tint-8,Tint-17),Carved);
                    for(int J=0;J<4;J++)
                    {
                        V U=Cut[J],W=Cut[(J+1)%4];
                        D.Quad(Face+U,Face+W,C+W+X*.208,C+U+X*.208,Stone,Carved);
                    }
                }
                Ring(C-X*.193,Y,Z,4.681,.063,Lead,64);
                Ring(C-X*.219,Y,Z,5.054,.041,Ochre,64);
            }

            void Gatehouse()
            {
                const V Front(38.,0,0);
                Solid.Box(V(41.5,0,-.5),7.,19.,31.5,Stone);
                D.Triangle(Front-Y*9.5+Z*31,Front+Y*9.5+Z*31,Front+Z*44,Stone,Wall);
                for(double S:{-1.,1.})
                {
                    V Eave=Front+Y*9.5*S+Z*31;
                    V Tip=Front+Z*44;
                    D.Quad(Eave,Eave+X*13,Tip+X*13,Tip,Slate,Roof);
                    D.Rod(Eave-X*.23,Tip-X*.23,.36,.36,Trim,Carved,8);
                    for(int K=0;K<=5;K++)
                    {
                        V Step=FMath::Lerp(Eave,Tip,K/6.);
                        D.Box(Step,1.32,1.55,1.84,Patina(Trim),Carved);
                        D.Box(Step+Z*1.84,1.57,1.77,.25,Trim,Carved);
                    }
                    V Post=Front+Y*S*8.46;
                    Solid.Round(Post,2.,32.,Stone,Wall,12);
                    for(double Level:{1.,10.8,21.,30.6,31.6})
                        D.Round(Post+Z*Level,2.29,.44,Trim,Carved,12);
                    Spire(Post+Z*32.,2.49,12.83,12);
                    for(double H:{3.,14.,24.}) Lancet(Post-X*2.+Z*H,-X,.38,3.58);
                    for(double B:{1.33,3.43,5.44})
                        Lancet(Front+Y*S*B+Z*11.8,-X,.66,5.4,B<2);
                    Solid.Box(Post-X*1.05-Y*S*3.96,2.21,1.31,10.13,Stone);
                    V Pier=Front+Y*4.5*S;
                    Kit.Add(TEXT("Canopy"),Pier-X*2.15+Z*.052,180.);
                    for(double I:{1.,5.1,9.96})
                        D.Box(Pier-X*1.15+Z*I,2.45,1.68,.26,Trim,Carved);
                    Pinnacle(Pier-X*1.29+Z*10.22,.76,4.83);
                    V LanternBase=Front+Y*2.95*S-X*3.32;
                    Solid.Box(LanternBase,.85,.85,1.65,Stone,Carved);
                    D.Box(LanternBase+Z*1.65,1.06,1.06,.19,Trim,Carved);
                    Cage(LanternBase+Z*1.84);
                }
                Pinnacle(Front+Z*44.,.72,5.);
                for(double H:{10.45,18.4,30.35})
                {
                    D.Box(Front+Z*H,1.,17.6,.37,Trim,Carved);
                    for(int K=-6;K<=6;K++)
                        Kit.Add(TEXT("StringCourse"),Front-X*.505+Y*K+Z*(H+.176),180.);
                    for(int K=-7;K<=7;K++)
                        D.Box(Front-X*.21+Y*K*.886+Z*(H-.37),.56,.29,.37,Patina(Stone),Carved);
                }
                for(int I=0;I<6;I++)
                {
                    double Depth=4.19-.391*I;
                    Solid.Box(Front-X*(Depth*.5)+Z*(.06+.157*I),Depth,6.05-.115*I,.157,Patina(Stone),Flagstone);
                    D.Box(Front-X*Depth+Z*(.17+.157*I),.094,6.09-.115*I,.047,Trim,Carved);
                }
                TimberDoors(Front+Z*1.002);
                Rose(Front-X*.19+Z*24.5);
                for(double B:{-2.3,0.,2.3}) Lancet(Front+Z*32+Y*B,-X,.49,5.62-FMath::Abs(B));
            }

            void Cage(V P)
            {
                Kit.Add(TEXT("Cresset"),P);
                D.Round(P,.365,.094,Lead,Carved,8);
                V L=P+Z*.094,H=P+Z*.842;
                for(int I=0;I<8;I++)
                {
                    V U=Radial(Tau*I/8.),W=Radial(Tau*(I+1)/8.);
                    Glow.Quad(L+U*.24,L+W*.24,H+W*.323,H+U*.323,Patina(FColor(211,146,80),9),Wood);
                    D.Rod(L+U*.246,H+U*.33,.019,.025,Iron,Carved,6);
                    D.Rod(L+U*.251,H+W*.337,.009,.009,Iron,Carved,4);
                    D.Rod(L+W*.251,H+U*.337,.009,.009,Iron,Carved,4);
                }
                D.Round(H,.401,.097,Iron,Carved,8);
                D.Rod(H+Z*.09,H+Z*.318,.443,.13,Copper,Roof,8);
                D.Round(H+Z*.31,.094,.22,Lead,Carved,8);
                D.Rod(H+Z*.51,H+Z*.71,.081,0,Ochre,Carved,8);
            }

            void Lamp(V Base)
            {
                Solid.Box(Base-Z*.25,.83,.83,.57,Stone,Carved);
                Solid.Box(Base+Z*.32,.71,.71,.2,Trim,Carved);
                Solid.Round(Base+Z*.52,.149,1.46,Lead,Carved,8);
                for(double H:{.55,.72,1.69,1.83}) D.Round(Base+Z*H,.189,.056,Copper,Carved,10);
                D.Rod(Base+Z*1.78,Base+Z*1.98,.149,.33,Iron,Carved,8);
                for(int K=0;K<8;K++)
                {
                    V F=Radial((K+.5)*Tau/8),Foot=Base+F*.135;
                    D.Rod(Foot+Z*.769,Foot+Z*1.693,.026,.021,Copper,Carved,6);
                    V Scroll=Base+F*.186+Z*1.68;
                    V Tip=Scroll+F*.101+Z*.318;
                    D.Rod(Scroll,Tip,.032,.041,Lead,Carved,6);
                }
                Cage(Base+Z*1.98);
            }

            void Standard(V P,double Side)
            {
                Solid.Box(P,1.07,1.07,.53,Stone);
                D.Box(P+Z*.53,1.22,1.22,.17,Trim,Carved);
                Solid.Round(P+Z*.7,.082,7.85,Lead,Carved,8);
                D.Rod(P+Z*8.11,P+Z*8.11+Y*Side*2.13,.058,.058,Lead,Carved);
                Pinnacle(P+Z*8.55,.137,.63);
                double Phase=Rand.FRandRange(.1f,5.f);
                auto Cloth=[&](double U,double T)
                {
                    double Fringe=(.16*FMath::Sin(U*45+Phase)+.061*FMath::Sin(U*90+Phase))*FMath::Pow(T,9.);
                    double Wave=.14*FMath::Sin(12.*U+Phase+T*7.)+.052*FMath::Sin(23.*U+Phase);
                    return P+Y*Side*(.14+1.84*U+.21*T*T)+Z*(8.08-T*(4.16+.63*(1.-FMath::Abs(2.*U-1.)))+Fringe)
                            +X*(Wave+.29*T+.18*T*FMath::Cos(4.*T+Phase));
                };
                for(int I=0;I<40;I++)
                for(int J=0;J<40;J++)
                {
                    double U=I/40.,T=J/40.;
                    bool Edge=I==1 || I==38 || J==1 || J==35;
                    if(J>34 && (I==11 || I==29 || (I>35 && J>38))) continue;
                    int Wear=FMath::RoundToInt(7.*FMath::Sin(U*9.+T*3.)-19.*T);
                    FColor Dye=Edge?FColor(163+Wear,130+Wear,79+Wear):FColor(99+Wear,35+Wear,37+Wear);
                    D.Quad(Cloth(U,T),Cloth(U+.025,T),Cloth(U+.025,T+.025),Cloth(U,T+.025),Dye,Organic);
                }
                // Raised thread follows the actual folds on both sides of the standard.
                for(double Face:{-1.,1.})
                {
                    auto Stitch=[&](double U,double T,double V2,double T2,double Width)
                    {
                        V Last=Cloth(U,T)+X*(Face*.012);
                        for(int I=1;I<=9;I++)
                        {
                            double A=I/9.;
                            V End=Cloth(U+(V2-U)*A,T+(T2-T)*A)+X*(Face*.012);
                            D.Rod(Last,End,Width,Width,Ochre,Carved,4);
                            Last=End;
                        }
                    };
                    for(double Sign:{-1.,1.})
                    {
                        Stitch(.5,.217,.5+Sign*.344,.411,.023);
                        Stitch(.5,.606,.5+Sign*.344,.411,.023);
                        for(int I=0;I<3;I++)
                        {
                            double T=.364+I*.063;
                            Stitch(.5,T+.045,.5+Sign*(.138-I*.021),T-.021,.017);
                        }
                    }
                    Stitch(.5,.29,.5,.54,.021);
                }
                for(int K=0;K<7;K++)
                {
                    double U=(K+.5)/7.;
                    V Hook=P+Y*Side*(.14+1.84*U)+Z*8.11;
                    Ring(Hook,X,Z,.081,.012,Copper,9);
                    D.Rod(Hook-Z*.062,Cloth(U,.031),.016,.019,Ochre,Carved,5);
                }
            }

            void Garden()
            {
                for(double Side:{-1.,1.})
                {
                    for(double A:{-101.,-48.,-9.,24.,32.}) Lamp(V(A,Side*5.4,Survey::Elevation(A,Side*5.4)));
                    // Landscape.cpp supplies the clipped hedges, yew rows and trees.
                    for(double A:{-78.,-28.})
                    {
                        double Span=A<-60?39.:26.;
                        for(double B:{12.,39.})
                        {
                            V P(A,Side*B,-.24);
                            Solid.Box(P,Span,1.18,.92,Stone);
                            Solid.Box(P+Z*.92,Span+.12,1.34,.17,Trim,Carved);
                            // Rain-dark copings are laid individually along the yews.
                            for(int I=0;I<int(Span);I++)
                            {
                                V Slab=P+Z*1.089+X*(I+.5-Span*.5);
                                int C=Mason.RandRange(128,165);
                                D.Box(Slab,.988,1.361,Mason.FRandRange(.049f,.095f),FColor(C,C-7,C-11),14);
                            }
                            for(int K:{-1,1})
                            {
                                V Post=P+X*(K*Span*.5);
                                Solid.Box(Post,1.72,1.72,2.09,Stone);
                                D.Box(Post+Z*2.09,1.87,1.87,.25,Trim,Carved);
                                Kit.Add(TEXT("GardenUrn"),Post+Z*2.34,90.);
                                for(double H:{.29,.45,1.73,1.99})
                                    D.Box(Post+Z*H,1.83,1.83,.082,Trim,Carved);
                            }
                        }
                        for(double B:{20.,31.})
                            Solid.Box(V(A,Side*B,-.2),Span-4.,4.8,.63,FColor(74,62,47),Organic);
                    }
                    for(double A:{4.,29.}) Standard(V(A,Side*11.,.06),Side);
                }
            }

            // The open east cloister gives walkers an alternate route through the courtyard.
            void Cloister()
            {
                constexpr double Start=3.8, Length=6.37;
                for(int I=0;I<=5;I++)
                {
                    V P(Start+I*Length,39.,.06);
                    Solid.Box(P,1.48,1.48,.51,Stone,Carved);
                    Solid.Round(P+Z*.51,.587,3.21,Stone,Wall,10);
                    for(double K:{.51,.68,3.32,3.52}) D.Round(P+Z*K,.74,.157,Trim,Carved,10);
                    for(int K=0;K<8;K++)
                        D.Round(P+Z*.68+Radial(Tau*K/8.)*.551,.098,2.76,Patina(Trim),Carved,7);
                    D.Box(P+Z*3.64,1.67,1.67,.18,Trim,Carved);
                    D.Box(P+Z*3.82,1.05,1.25,3.44,Stone);
                    if(I==5) break;
                    V Bay=P+X*Length*.5+Z*3.82;
                    Hood(Bay+Y*.62,-Y,2.65,2.87,.49,1.25,11);
                    Hood(Bay-Y*.62,-Y,2.66,2.88,.19,.22,11);
                    for(double S:{-1.,1.})
                    {
                        V Old=Bay+X*3.14*S;
                        for(int K=1;K<=11;K++)
                        {
                            V Next=Arch(Bay,X*S,3.14,3.42,K/11.);
                            V TopA=Old+Z*(7.33-Old.Z),TopB=Next+Z*(7.33-Next.Z);
                            // Fill both faces of the spandrel over the arcade soffit.
                            D.Quad(Old-Y*.62,Next-Y*.62,TopB-Y*.62,TopA-Y*.62,Stone);
                            D.Quad(Next+Y*.62,Old+Y*.62,TopA+Y*.62,TopB+Y*.62,Stone);
                            Old=Next;
                        }
                    }
                }
                D.Box(V(19.72,39.,7.24),34.3,2.,.43,Trim,Carved);
                D.Box(V(19.72,42.45,7.68),34.25,8.32,.35,Oak,Wood);
                for(double A=3.6;A<=36.;A+=1.51)
                    D.Box(V(A,42.26,7.39),.22,8.83,.36,Bark,Wood);
                for(double A:{2.62,36.8})
                    D.Triangle(V(A,38.,7.97),V(A,46.6,7.97),V(A,46.6,10.15),Stone,Wall);
                D.Quad(V(2.59,37.88,7.99),V(36.83,37.88,7.99),V(36.83,46.7,10.24),V(2.59,46.7,10.24),Slate,Roof);
            }

            void Cask(V P)
            {
                // Bent staves share a dark core that doubles as the collision shape.
                Solid.Rod(P,P+Z*.57,.368,.427,Bark,Carpentry,18);
                Solid.Rod(P+Z*.57,P+Z*1.14,.427,.368,Bark,Carpentry,18);
                Solid.Round(P+Z*1.118,.379,.025,Oak,Carpentry,18);
                auto Swell=[](double H){return .448-.063*FMath::Square((H-.57)/.57);};
                for(int I=0;I<18;I++)
                {
                    V L=Radial(Tau*(I+.019)/18.), R=Radial(Tau*(I+.981)/18.);
                    int K=Mason.RandRange(-17,21);
                    FColor Timber(Oak.R+K,Oak.G+K,Oak.B+K);
                    for(int J=0;J<6;J++)
                    {
                        double Lower=J*.19,Upper=Lower+.19;
                        V B=P+Z*Lower,T=P+Z*Upper;
                        D.Quad(B+L*Swell(Lower),B+R*Swell(Lower),T+R*Swell(Upper),T+L*Swell(Upper),Timber,Carpentry);
                    }
                    V Head=P+Z*1.14;
                    D.Quad(Head+L*.386,Head+R*.386,Head+R*.36,Head+L*.36,Timber,Carpentry);
                }
                for(int K=-3;K<=3;K++)
                {
                    V Joint=P+Z*1.144+X*(K*.093);
                    double W=FMath::Sqrt(.364*.364-FMath::Square(K*.093));
                    D.Rod(Joint-Y*W,Joint+Y*W,.004,.004,Iron,Wood,4);
                }
                D.Round(P+Z*1.14+V(-.153,.091,0),.052,.024,Bark,Carpentry,10);
                for(double H:{.07,.34,.76,1.08})
                {
                    double R=Swell(H)+.023;
                    D.Rod(P+Z*H,P+Z*(H+.051),R,Swell(H+.051)+.023,Lead,Carved,18);
                    for(int K=0;K<9;K++)
                    {
                        V F=Radial(Tau*K/9),Boss=P+Z*(H+.026)+F*(R-.01);
                        D.Rod(Boss,Boss+F*.02,.016,.011,Copper,Carved,6);
                    }
                }
            }

            void Wain(V P)
            {
                // An empty handcart, still beside the old service wing.
                for(double Side:{-1.,1.})
                {
                    V Hub=P+Y*Side*1.04+Z*.69;
                    Ring(Hub,X,Z,.63,.069,Oak,24);
                    Ring(Hub,X,Z,.686,.027,Iron,24);
                    D.Rod(Hub-Y*.187,Hub+Y*.187,.118,.118,Bark,Wood,10);
                    for(int K=0;K<12;K++)
                    {
                        double A=K*Tau/12.;
                        D.Rod(Hub,Hub+(X*FMath::Cos(A)+Z*FMath::Sin(A))*.61,.034,.025,Oak,Wood,5);
                    }
                    V Rail=P+Y*Side*.781;
                    for(int K=0;K<4;K++) Solid.Box(Rail+Z*(.929+K*.189),2.88,.077,.164,Patina(Oak),Carpentry);
                    for(double I:{-1.31,0.,1.31})
                    {
                        V Post=Rail+Y*Side*.072+X*I;
                        D.Box(Post+Z*.72,.12,.073,1.01,Bark,Carpentry);
                        for(int K=0;K<4;K++)
                        {
                            V Nail=Post+Z*(1.011+K*.189)+Y*Side*.036;
                            D.Rod(Nail,Nail+Y*Side*.023,.018,.012,Lead,Carved,7);
                        }
                    }
                    Solid.Rod(P+Y*Side*.59-X*1.22+Z*.73,P+Y*Side*.59+X*3.61+Z*.09,.092,.052,Bark,Wood,6);
                }
                for(int K=0;K<4;K++) D.Box(P-X*1.4+Z*(.929+K*.189),.082,1.44,.164,Patina(Oak),Carpentry);
                Solid.Rod(P-Y*1.08+Z*.69,P+Y*1.08+Z*.69,.125,.125,Lead,Carved,8);
                Solid.Box(P+Z*.786,2.89,1.78,.126,Bark,Carpentry);
                for(int I=-4;I<=4;I++) D.Box(P+Y*(I*.175)+Z*.912,2.86,.17,.019,Oak,Carpentry);
            }
        };
    }

    void Castle(Batch& Solid,Batch& Detail,Batch& Glow,FWorkshop& Kit)
    {
        Builder B{Solid,Detail,Glow,Kit};
        for(auto H:Survey::Halls) B.Hall(H);
        for(auto T:Survey::Towers) B.Tower(T);
        B.Gatehouse();
        B.Garden();
        B.Cloister();
        B.Wain(V(18.,-37.,.06));
        for(V P:{V(14.,-39.,.06),V(15.,-39.4,.06),V(14.6,-38.,.06),V(35.,-27.,.06),V(35.3,-28.,.06),V(6.,44.,.06)})
            B.Cask(P);
    }
}
