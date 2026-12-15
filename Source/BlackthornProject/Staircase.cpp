#include "Masonry.h"
#include "Survey.h"

namespace Masonry
{
    namespace Ascent
    {
        constexpr double Tread=.30, Rise=.175, Head=Survey::StairHeight, End=Survey::StairLength;
        constexpr int Coursed=13, Wet=14, Scarp=17;
        constexpr int Steps=768;
        static_assert(Steps*Tread>230.399 && Steps*Tread<230.401);
        // All positions are measured from the upper landing along the line of descent.
        V Step(double XMetres,double S,double Lift=0.)
        {
            return V(XMetres,105.-S,Head-FMath::Max(0.,S)*Rise/Tread+Lift);
        }

        struct Mason
        {
            Batch Hard, Edges, Vines, Floor;
            FRandomStream Random{19743};
            FRandomStream Foliage{221};
            double Rand(double L,double H){return L+(H-L)*Random.FRand();}
            FColor Granite(int Mid)
            {
                const int K=Mid+Random.RandRange(-14,14);
                return FColor(K,K+1,K+3);
            }
            // A cut block has battered corners, an angled arris and a subtly uneven
            // upper surface. A different offset on each stone keeps the strata irregular.
            void Block(V P,double W,double D,double H,FColor Tint,int Type,double Bevel)
            {
                const double A=W*.5,B=D*.5;
                const double e=Bevel*Rand(.63,1.24);
                const double u=Rand(0.,37.);
                V Outline[8]={
                    V(-A+e*Rand(1.,3.8),-B,0),V(A-e*Rand(1.,3.1),-B,0),
                    V(A,-B+e*Rand(1.,2.4),0),V(A,B-e*Rand(1.,2.4),0),
                    V(A-e*Rand(1.,2.8),B,0),V(-A+e*Rand(1.,2.4),B,0),
                    V(-A,B-e*Rand(1.,2.5),0),V(-A,-B+e*Rand(1.,2.6),0)};
                int First=Edges.Pos.Num();
                for(int I=0;I<8;I++)
                {
                    const V Dir=Outline[I];
                    const V N=V(Dir.X/A,Dir.Y/B,0.).GetSafeNormal();
                    const V Rim=P+Dir+Z*(H+Rand(-.17,.17)*e);
                    Edges.Push(P+Dir,N,Tint,Type,u);
                    Edges.Push(Rim-Z*Rand(.55,1.68)*e,N,Tint,Type,u);
                    Edges.Push(Rim-N*e,Z,Tint,Type,u);
                }
                const int Centre=Edges.Push(P+Z*(H-e*.08),Z,Tint,Type,u);
                for(int I=0;I<8;I++)
                {
                    const int L=First+3*I, R=First+3*((I+1)%8);
                    Edges.Indices.Append({L,L+1,R,R,L+1,R+1,L+1,L+2,R+1,R+1,L+2,R+2,L+2,Centre,R+2});
                }
            }

            void Sprig(V Root,V Axis,double Size)
            {
                V U=(Axis^Random.VRand()).GetSafeNormal()*Size*.51;
                V Tip=Root+Axis*Size;
                int Tone=Random.RandRange(111,187);
                FColor TipTint(Tone+Random.RandRange(-8,24),Tone,Tone-13),FootTint(Tone/2,Tone/2,Tone/2);
                int I=Vines.Push(Tip-U,Z,TipTint,0,0);
                Vines.Push(Tip+U,Z,TipTint,1,0);
                Vines.Push(Root+U,Z,FootTint,1,1);
                Vines.Push(Root-U,Z,FootTint,0,1);
                Vines.Indices.Append({I,I+2,I+1,I,I+3,I+2});
            }

            // Small five-lobed blades curve along the midrib. A separate random
            // stream keeps changes to the foliage from reshuffling the stonework.
            void Leaf(V P,V Axis,V Face,double Length)
            {
                const V L=Axis.GetSafeNormal()*Length;
                const V U=(Axis^Face).GetSafeNormal()*Length*Foliage.FRandRange(.36f,.60f);
                const V N=Face*Length;
                const int Tone=Foliage.RandRange(57,111);
                const FColor Tip(Tone-14,Tone,Tone-34);
                const FColor Shade(Tone/2,Tone*.62,Tone*.32);
                const FColor Vein(Tone-4,Tone+6,Tone-22);
                const int Centre=Edges.Push(P+L*.28+N*.09,Face,Vein,Organic);
                int Prev=Edges.Push(P,Face,Shade,Organic);
                for(double Side : {-1.,1.})
                {
                    auto Point=[&](double A,double B,double Lift,FColor C)
                    {
                        const int J=Edges.Push(P+L*A+U*(B*Side)+N*Lift,Face,C,Organic);
                        if(Side>0.) Edges.Indices.Append({Centre,Prev,J});
                        else Edges.Indices.Append({Centre,J,Prev});
                        Prev=J;
                    };
                    Prev=Centre+1;
                    Point(-.04,.75,-.04,Shade);
                    Point(.22,.63,.01,Tip);
                    Point(.41,1.,-.06,Tip);
                    Point(.54,.47,-.01,Tip);
                    Point(1.,0.,-.16,Tip);
                }
            }

            void Ivy(V P,V Along,V Growth,double Size)
            {
                double A=Rand(0,6.);
                V Base=P;
                V Face=Growth.Z<-.5 ? (P.X>150.?-X:X) : Z;
                for(double S=.04;S<Size;S+=Rand(.06,.14))
                {
                    V Centre=P+Along*(.15*FMath::Sin(S*3.+A))+Growth*S;
                    Edges.Rod(Base,Centre,.006,.004,Bark,Wood,4);
                    for(double Side:{-1.,1.})
                    {
                        V Axis=Growth*Rand(.27,1.1)+Along*(Side*Rand(.32,1.1))+Face*Rand(.18,.91);
                        V Normal=(Face+Foliage.VRand()*.47).GetSafeNormal();
                        Leaf(Centre,Axis,Normal,Rand(.073,.168));
                        Leaf((Base+Centre)*.5,Axis-Growth*.62,Normal,Rand(.061,.121));
                    }
                    Base=Centre;
                }
            }

            void Trail()
            {
                // A single uninterrupted collision plane avoids camera judder at sprint speed.
                Floor.Quad(Step(149.,0.),Step(149.,End),Step(151.35,End),Step(151.35,0.),Stone);
                Floor.Quad(Step(149.,0.),Step(151.35,0.),Step(151.35,-9.),Step(149.,-9.),Stone);
                for(int J=-30;J<Steps;J++)
                {
                    const double S=J*Tread;
                    const double H=Head-FMath::Max(0,J)*Rise;
                    const double Join=Rand(149.79,150.46);
                    const double Left=148.99,Right=151.21;
                    for(int K=0;K<2;K++)
                    {
                        double a=K?Join:Left,b=K?Right:Join;
                        Block(V((a+b)*.5,105.-S-Tread*.5,H-.25),b-a-.009,Tread-.003,.249+Rand(-.005,.003),Granite(134),Wet,.013);
                    }
                    if(Random.FRand()<.51f)
                    {
                        V Root(Random.FRand()<.46?149.085:150.99,105.-S-.15,H);
                        Sprig(Root,Random.VRand()*.47+Z*.58,Rand(.07,.22));
                    }
                }
                // A darker mortar bed seals the cracks below individual slabs.
                Edges.Quad(Step(149.,0.,-.17),Step(149.,End,-.17),Step(151.15,End,-.17),Step(151.15,0.,-.17),Iron,Coursed);
                Edges.Quad(Step(149.,0.,-.027),Step(151.15,0.,-.027),Step(151.15,-9.,-.027),Step(149.,-9.,-.027),Iron,Coursed);

                for(int I=-15;I<Steps/2;I++)
                {
                    double S=.6*I;
                    V Centre=Step(148.794,S+.30);
                    Block(Centre-Z*.31,.57,.594,1.06,Granite(128),Scarp,.025);
                    Block(Centre+Z*.718,.618,.594,.204,Granite(151),Wet,.022);
                    if(Random.FRand()<.24f || I==4 || I==8)
                    {
                        V Root=Centre+Z*.945;
                        Ivy(Root-X*.26,Y,X,.63);
                        Ivy(Root+X*.34,Y,-Z,Rand(.34,1.27));
                        for(int K=0;K<9;K++)
                            Leaf(Root+X*Rand(-.24,.23)+Y*Rand(-.18,.18),Random.VRand()*.61+Z*.53,Z,Rand(.074,.149));
                    }
                }
                for(int I=0;I<Steps/8;I++)
                {
                    double S=I*2.4;
                    V Rail=Step(150.78,S,.962),Next=Step(150.78,S+2.4,.962);
                    Edges.Rod(Rail,Next,.035,.035,FColor(83,81,73),Wood,12);
                    Edges.Rod(Rail,Rail-Z*.069-Y*.118,.052,.048,Iron,Wood,12);
                    Edges.Rod(Rail,Rail+X*.49-Z*.17,.024,.03,Iron,Wood,9);
                    Edges.Rod(Rail+X*.235-Z*.09,Rail+X*.315-Z*.09,.085,.08,Iron,Wood,12);
                }
                Edges.Rod(Step(150.78,-9.,.962),Step(150.78,0.,.962),.035,.035,Iron,Wood,10);
            }

            void Walls()
            {
                const FColor Grey(113,112,108);
                for(double S : {-9.,0.})
                {
                    const double Q=S<0?0.:End;
                    // Invisible safety line above the open parapet, clear of the stair treads.
                    Floor.Quad(Step(149.036,S,.69),Step(149.036,Q,.69),Step(149.036,Q,2.75),Step(149.036,S,2.75),Stone);
                    if(S<0.) Floor.Quad(Step(149.,S,.15),Step(151.3,S,.15),Step(151.3,S,2.75),Step(149.,S,2.75),Stone);
                    // The wall on the downslope is a low parapet. The uphill face
                    // leans into the mountain, exposing ledges for moss and ivy.
                    Hard.Quad(Step(149.036,S,-.51),Step(149.036,Q,-.51),Step(149.036,Q,.73),Step(149.036,S,.73),Grey,Coursed);
                    Hard.Quad(Step(148.51,S,.72),Step(148.51,Q,.72),Step(148.51,Q,-.49),Step(148.51,S,-.49),Grey,Coursed);
                    Hard.Quad(Step(151.16,S,-.57),Step(151.16,S,14.),Step(151.16,Q,14.),Step(151.16,Q,-.57),Grey,Coursed);
                    Hard.Quad(Step(151.16,S,14.),Step(158.,S,14.),Step(158.,Q,14.),Step(151.16,Q,14.),Stone,Wet);
                    Hard.Quad(Step(158.,S,14.),Step(158.,Q,14.),Step(158.,Q,-.45),Step(158.,S,-.45),Grey,Coursed);
                    Hard.Quad(Step(151.16,S,-.45),Step(226.,S,-.45),Step(226.,Q,-.45),Step(151.16,Q,-.45),Grey,Scarp);
                    Hard.Quad(Step(149.,S,-.45),Step(149.,Q,-.45),Step(151.18,Q,-.45),Step(151.18,S,-.45),Grey,Scarp);
                }
                Hard.Box(V(150.,114.43,133.63),2.97,.81,2.,Grey,Coursed);
                Hard.Box(V(154.56,114.53,133.7),6.86,.79,14.63,Grey,Coursed);
                Hard.Box(V(154.56,-125.27,-.61),6.86,.64,14.69,Grey,Coursed);
                for(int J=-12;J<288;J++)
                {
                    double S=J*.8;
                    V Low=Step(151.32,S+.4,-.84);
                    for(int K=0;K<9;K++)
                    {
                        double B=Rand(.35,.61);
                        double Offset=.08*FMath::Sin(K*1.27+S*.35)+Rand(-.054,.023);
                        Block(Low+X*(Offset+.021*K),.639,.797,B-.007,Granite(128),Scarp,.031);
                        Low+=Z*B;
                    }
                    if(Random.FRand()<.58f || J==2 || J==5)
                    {
                        V Root=Step(150.986,S,Rand(2.16,4.03));
                        Ivy(Root,Y,-Z,Rand(1.76,3.94));
                        Ivy(Root+Y*.095,Y,(-Z+Y*Rand(-.35,.41)).GetSafeNormal(),Rand(1.25,2.56));
                    }
                    if(Random.FRand()<.29f)
                        Ivy(Step(151.028,S,Rand(6.3,9.91)),Y,-Z,Rand(1.84,5.6));
                    if(J%6==0)
                    {
                        double C=FMath::Max(S,0.);
                        V Column=Step(151.22,C,3.24);
                        Edges.Box(Column,.55,.59,10.77,Grey,Coursed);
                        Edges.Box(Column+Z*10.66,.71,.68,.54,Stone,Wet);
                    }
                }

                // Fractured foundations taper into the hillside toward the foot.
                // One continuous strip per face, with an irregular rock toe.
                auto RockFace=[&](V Start,V Finish,V Out,double Width,int Runs)
                {
                    constexpr int Layers=16;
                    for(int J=0;J<=Runs;J++)
                    {
                        V Rim=FMath::Lerp(Start,Finish,double(J)/Runs);
                        const double Taper=Survey::Fade(0.,6.,FMath::Min(J,Runs-J));
                        for(int K=0;K<=Layers;K++)
                        {
                            double Depth=K/double(Layers);
                            double Distance=Depth*(.55+.22*FMath::Sin(.29*J)+.14*FMath::Cos(.14*J+.8*Depth));
                            V Q=Rim+Out*Width*Taper*(Distance+Depth*Rand(-.087,.087));
                            Q.Z=FMath::Lerp(Rim.Z,-53.,Depth);
                            int I=Hard.Push(Q,Out,Granite(124),Scarp);
                            if(!J || !K) continue;
                            int L=I-Layers-1;
                            Hard.Indices.Append({I,I-1,L,L,L-1,I-1});
                        }
                    }
                };
                for(const double S : {-9.,0.})
                {
                    double Q=S<0?0.:End;
                    RockFace(Step(148.51,S,-.27),Step(148.51,Q,-.27),-X,10.,S<0?8:144);
                    RockFace(Step(226.,Q,-.31),Step(226.,S,-.31),X,12.,S<0?8:144);
                }
                RockFace(Step(226.,-9.,-.31),Step(148.51,-9.,-.31),Y,12.,62);
                RockFace(Step(148.51,End,-.31),Step(226.,End,-.31),-Y,10.,62);
            }
        };
    }

    void Staircase(AActor* Owner, UMaterialInterface* Surface, UMaterialInterface* Leaves)
    {
        Ascent::Mason Stair;
        Stair.Trail();
        Stair.Walls();
        Stair.Floor.Submit(Owner,Surface,true,false,false,true);
        Stair.Hard.Submit(Owner,Surface,true);
        Stair.Edges.Submit(Owner,Surface,false);
        Stair.Vines.Submit(Owner,Leaves,false);
    }
}
