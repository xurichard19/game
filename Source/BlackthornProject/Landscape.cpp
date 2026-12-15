#include "Masonry.h"
#include "Workshop.h"
#include "Survey.h"
#include "Components/BoxComponent.h"

namespace Masonry
{
    namespace
    {
        // UV0.x selects the bark, vegetation and natural rock surfaces in M_Moor.
        constexpr int TreeBark=10, Foliage=11, Outcrop=12;
        constexpr double Circle=UE_DOUBLE_PI*2.;

        double Grid(int K)
        {
            if(FMath::Abs(K)<=252) return K*2.;
            double R=FMath::Abs(K)-252.;
            return FMath::Sign(K)*(504.+R*2.+R*R*.24);
        }

        V Radial(double Angle)
        {
            return V(FMath::Cos(Angle),FMath::Sin(Angle),0);
        }

        double RidgeHeight(double A,double B)
        {
            double Rise=Survey::Elevation(A,B);
            const double Range=FMath::Sqrt(A*A+B*B);
            if(Range<=555.) return Rise;
            // Long eroded shoulders behind the glen. Beyond 1 km the coarser
            // elevation grid needs long wavelengths to keep the skyline rounded.
            const double Fold=Survey::Noise(A,B,585.)*78.;
            const double Valley=.38+.62*Survey::Fade(64.,670.,FMath::Abs(B+.62*A));
            const double Hills=165.+126.*Survey::Noise(A+Fold,B,515.)+
                46.*Survey::Noise(A,B-Fold,270.)+34.*Survey::Noise(A,B,132.)
                +8.*Survey::Noise(A,B+Fold,75.);
            return FMath::Lerp(Rise,Valley*Hills,Survey::Fade(555.,925.,Range));
        }

        // Sample the same triangle the character stands on, including between grid vertices.
        double FloorAt(double A, double B)
        {
            if(A*A+B*B>550.*550. || FMath::Abs(A)>504 || FMath::Abs(B)>504)
            {
                // Hills use a coarser quadratic mesh. Interpolate the actual
                // triangle, otherwise trees can float above steep ridge lines.
                auto Cell=[](double P)
                {
                    if(FMath::Abs(P)<=504.) return FMath::FloorToInt(P*.5);
                    const double R=(FMath::Sqrt(1.+.24*(FMath::Abs(P)-504.))-1.)/.24;
                    return FMath::FloorToInt(FMath::Sign(P)*(252.+R));
                };
                const int I=Cell(A),J=Cell(B);
                const double A0=Grid(I),A1=Grid(I+1),B0=Grid(J),B1=Grid(J+1);
                const double U=(A-A0)/(A1-A0),W=(B-B0)/(B1-B0);
                return RidgeHeight(A0,B0)*(1.-FMath::Max(U,W))+RidgeHeight(A1,B1)*FMath::Min(U,W)
                    +(U>W?RidgeHeight(A1,B0)*(U-W):RidgeHeight(A0,B1)*(W-U));
            }
            if (FMath::Abs(A-12.)+FMath::Abs(B)*1.18 < 96.) return 0.;
            const double U=FMath::FloorToDouble(A*.5)*2., W=FMath::FloorToDouble(B*.5)*2.;
            const double Tx=(A-U)*.5, Ty=(B-W)*.5;
            double H=Survey::Elevation(U,W)*(1.-FMath::Max(Tx,Ty))+Survey::Elevation(U+2,W+2)*FMath::Min(Tx,Ty);
            H+=Tx>Ty?Survey::Elevation(U+2,W)*(Tx-Ty):Survey::Elevation(U,W+2)*(Ty-Tx);
            return H;
        }

        // Consecutive rings share vertices along curved branches and yew hedges.
        void Stitch(Batch& Mesh,int Sides)
        {
            const int Start=Mesh.Pos.Num()-Sides*2;
            for(int I=0;I<Sides;I++)
            {
                int A=Start+I, B=Start+(I+1)%Sides;
                Mesh.Indices.Append({A,A+Sides,B,B,A+Sides,B+Sides});
            }
        }

        struct Flora
        {
            FRandomStream Rng;
            Batch Sprays;
            explicit Flora(int Seed):Rng(Seed) {}
            double Unit() { return Rng.FRand(); }
            double Range(double A,double B) { return A+(B-A)*Unit(); }

            // Bottom-centred branch texture. Each spray has its own outward angle
            // and a dark root, so a hedge catches a soft rim of light at the tips.
            void Spray(V Stem,V Growth,double Width,FColor Tip)
            {
                const V Axis=Growth.GetSafeNormal();
                V Across=(Axis^Rng.VRand()).GetSafeNormal();
                if(Across.IsNearlyZero()) Across=(Axis^X).GetSafeNormal();
                const V Edge=Across*(.5*Width);
                V N=(Growth^Edge).GetSafeNormal();
                if(N.Z<0.) N*=-1.;
                N=(N*.47+Z*.7).GetSafeNormal();
                const FColor Shadow(Tip.R*6/10,Tip.G*6/10,Tip.B*6/10);
                const int32 I=Sprays.Push(Stem+Growth-Edge,N,Tip,0,0.);
                Sprays.Push(Stem+Growth+Edge,N,Tip,1,0.);
                Sprays.Push(Stem+Edge,N,Shadow,1,1.);
                Sprays.Push(Stem-Edge,N,Shadow,0,1.);
                Sprays.Indices.Append({I,I+2,I+1,I,I+3,I+2});
            }

            void StoneMass(Batch& Rock,V P,double R,double Aspect)
            {
                V U=Radial(Unit()*Circle), W=Z^U;
                const double Tall=R*Range(.42,.95);
                const double Slant=Range(-.39,.39);
                const int Sides=R>.35?10:6;
                const int BaseTone=Rng.RandRange(68,113);
                for(int J=0;J<4;J++)
                {
                    const double Width=J==0?.74:(J==1?1.:(J==2?.77:.5));
                    const double High=J==0?-1.55:(J==1?.02:(J==2?.74:.96));
                    const int Tone=BaseTone+6*J;
                    for(int I=0;I<Sides;I++)
                    {
                        double Angle=Circle*I/Sides+Range(-.085,.085);
                        V D=Radial(Angle);
                        V Q=P+R*(U*(D.X*Width*Range(.85,1.25)+High*Slant)
                            +W*D.Y*Width*Aspect*Range(.84,1.16))+Z*Tall*(High+.12*D.X+Range(-.09,.09));
                        Rock.Push(Q,(Q-P).GetSafeNormal(),FColor(Tone,Tone+3,Tone-2),Outcrop);
                    }
                    if(J) Stitch(Rock,Sides);
                }
                int Cap=Rock.Push(P+R*U*Slant+Z*Tall,Z,FColor(BaseTone+17,BaseTone+22,BaseTone+16),Outcrop);
                for(int I=0;I<Sides;I++) Rock.Indices.Append({Cap,Cap-Sides+(I+1)%Sides,Cap-Sides+I});
            }

            // A lobed trunk that narrows and bends along a continuous centre line.
            void Limb(Batch& Mesh,V Base,V Aim,double Length,double Radius,int Depth,FColor BarkTint)
            {
                int Sides=Depth>3?9:(Depth>1?5:3);
                int Steps=Depth>2?6:3;
                V Lateral=(Aim^Y).GetSafeNormal();
                V Bend=Rng.VRand()*.32+V(.035,-.018,.16);
                const V Bias=Rng.VRand()*Range(.07,.14);
                double Phase=Circle*Unit();
                V Point=Base, Tangent=Aim, SideRoot=Base;
                for(int J=0;J<=Steps;J++)
                {
                    const double T=double(J)/Steps;
                    const double Wave=FMath::Sin(T*5.);
                    Point=Base+Length*(Aim*T+Bend*T*T+Bias*Wave*T);
                    Tangent=(Aim+Bend*(2.*T)+Bias*(Wave+5.*T*FMath::Cos(5.*T))).GetSafeNormal();
                    Lateral=(Lateral-Tangent*(Tangent|Lateral)).GetSafeNormal();
                    V Up=Tangent^Lateral;
                    const double Thickness=FMath::Max(.011,Radius*(1.-T*(Depth==0?.76:.46)));
                    for(int I=0;I<Sides;I++)
                    {
                        double A=Circle*I/Sides;
                        V Normal=Lateral*FMath::Cos(A)+Up*FMath::Sin(A);
                        Mesh.Push(Point+Normal*Thickness*(1.+.12*FMath::Cos(3.*A+Phase+T)),Normal,BarkTint,TreeBark);
                    }
                    if(J) Stitch(Mesh,Sides);
                    if(J==Steps/2) SideRoot=Point;
                }

                if(Depth>0)
                {
                    V Fork=Lateral*FMath::Cos(Phase)+(Tangent^Lateral)*FMath::Sin(Phase);
                    // Progressively smaller offsets and a lighter crown at the tips.
                    V Leader=(Tangent+Fork*.19+Z*.17).GetSafeNormal();
                    V Secondary=(Aim*.59-Fork*.63+Z*.24).GetSafeNormal();
                    Limb(Mesh,Point-Leader*Radius*.12,Leader,Length*Range(.62,.79),Radius*.63,Depth-1,BarkTint);
                    Limb(Mesh,SideRoot,Secondary,Length*Range(.54,.88),Radius*.54,Depth-1,BarkTint);
                    if(Depth>=2)
                    {
                        V Third=(Tangent*.52+(Tangent^Fork)*.61+Z*.18).GetSafeNormal();
                        Limb(Mesh,Point-Third*Radius*.28,Third,Length*Range(.48,.72),Radius*.49,Depth-2,BarkTint);
                    }
                    return;
                }

                // Leave most of the crown bare. Attach the remaining autumn leaves
                // directly to branch joints, where the wood still reads from afar.
                for(int I=0;I<2;I++)
                {
                    V A=I?Point:SideRoot;
                    V Axis=(Tangent*.76+Rng.VRand()*.72+Z*.2).GetSafeNormal();
                    V Tip=A+Axis*Length*Range(.35,.66);
                    Mesh.Triangle(A-Lateral*.014,A+Lateral*.014,Tip,BarkTint,TreeBark);
                    if(Unit()<.10)
                    {
                        V Stem=Axis*Range(.064,.13), Span=Lateral*Range(.024,.052);
                        V Side=Rng.VRand()*.041;
                        Mesh.Triangle(A,A+Stem-Span,A+Stem+Span,FColor(151,72,38),Foliage);
                        Mesh.Triangle(A,A+Side-Z*.076,A-Side-Z*.087,FColor(126,69,24),Foliage);
                    }
                }
            }

            void Oak(Batch& Solid,Batch& Branches,double A,double B,double H,bool Close)
            {
                V P(A,B,FloorAt(A,B));
                const double R=H*Range(.023,.036);
                const double Twist=Range(.42,1.06);
                const double Heading=Range(0.,Circle);
                V Lean=Radial(Heading)*R*.84;
                int Tone=Rng.RandRange(70,91);
                FColor WoodTone(Tone,Tone-8,Tone-14);
                // Flare the bole into anchored roots, then taper towards the crown.
                V Last=P;
                constexpr int Sides=14;
                for(int J=0;J<=12;J++)
                {
                    double T=double(J)/12., Radius=R*(1.-.77*T+.95*FMath::Exp(-T*20.));
                    Last=P+Z*(H*.57*T-.43)+Lean*T+V(.18*FMath::Sin(7.*T),R*.42*FMath::Sin(10.*T),0);
                    for(int I=0;I<Sides;I++)
                    {
                        double HeadingAt=Circle*I/Sides;
                        V Face=Radial(HeadingAt);
                        double Flute=1.+(.09+.12*FMath::Exp(-T*10.))*FMath::Sin(HeadingAt*6.+Twist*T*3.);
                        Solid.Push(Last+Face*Radius*Flute,Face,WoodTone,TreeBark);
                    }
                    if(J) Stitch(Solid,Sides);
                    if(J>3 && (Close || J%2==0))
                    {
                        double Elev=Range(.46,.85)+T*.19;
                        V Aim=(Radial(Heading+J*2.399)+Z*Elev).GetSafeNormal();
                        double Length=H*Range(.151,.226);
                        Limb(Branches,Last,Aim,Length,Radius*.61,Close?5:3,WoodTone);
                    }
                }
                Limb(Branches,Last-Z*.06,(Z+Lean*.24).GetSafeNormal(),H*.147,R*.28,Close?5:3,WoodTone);
                for(int I=0;I<7;I++)
                {
                    V D=Radial(Heading+I*2.399);
                    V Foot=P+D*R*Range(2.2,4.6);
                    Foot.Z=FloorAt(Foot.X,Foot.Y)-.09;
                    Branches.Rod(P+Z*.79,Foot,R*.59,.042,WoodTone,TreeBark,6);
                }
            }

            // Broken limbs settle independently at both ends on uneven ground.
            void Deadwood(Batch& Mesh,V P)
            {
                V Along=Radial(Unit()*Circle), Side=Z^Along;
                const double Length=Range(1.6,4.8), Width=Length*Range(.025,.058);
                V End=P+Along*Length;
                if(FMath::Max(FMath::Abs(End.X),FMath::Abs(End.Y))>499. ||
                    Survey::Path(End.X,End.Y)>.01 || Survey::InBurgh(End.X,End.Y)) return;
                P.Z=FloorAt(P.X,P.Y)+Width*.63;
                End.Z=FloorAt(End.X,End.Y)+Width*.24;
                const V N=(End-P).GetSafeNormal();
                Mesh.Rod(P,End,Width,Width*.57,Bark,TreeBark,9);
                Mesh.Rod(P,P-N*.022,Width,0.,FColor(127,96,59),Wood,9);
                Mesh.Rod(End,End+N*.031,Width*.57,0.,FColor(99,74,42),Wood,9);
                for(int I=0;I<5;I++)
                {
                    V Root=FMath::Lerp(P,End,Range(.11,.97));
                    V Tip=Root+(Side*(I%2?-.68:.68)+N*Range(.32,.91)+Z*Range(.05,.54))*Width*Range(1.8,4.8);
                    Mesh.Rod(Root,Tip,Width*.36,Width*.093,Bark,TreeBark,5);
                }
            }


            // Overlap a loose core of upright branches with a second ring
            // of splayed, wind-combed tips instead of enclosing the shrub in a shell.
            void Bush(V P,double D,double W,double Height,int Count)
            {
                const int Tone=Rng.RandRange(167,210);
                const double Start=Circle*Unit();
                for(int K=0;K<Count;K++)
                {
                    V Face=Radial(Start+K*2.39996+Range(-.24,.24));
                    V Reach(Face.X*D,Face.Y*W,0.);
                    double Rad=FMath::Sqrt(Unit());
                    V Stem=P+Reach*(Rad*.47);
                    V Growth=Reach*(Rad*.65)+Z*(Height*Range(.83,1.18)*(1.-.28*Rad*Rad));
                    const int Tint=Tone+Rng.RandRange(-15,30);
                    Spray(Stem,Growth,FMath::Min((D+W)*.67,Height)*Range(.67,1.08),FColor(Tint,Tint,Tint-21));
                }
            }

            // A spreading interior and fine tips grow from a common spine.
            void Yew(Batch& Solid,V P,double H)
            {
                Solid.Round(P,.17,1.18,Bark,TreeBark,8);
                const double Heading=Unit()*Circle;
                const double BaseWidth=Range(.98,1.36);
                const V Tilt=Radial(Heading)*Range(.11,.35);
                const V Root=P+Z*.23;
                constexpr int Count=175;
                for(int J=0;J<Count;J++)
                {
                    double T=J/double(Count);
                    V Face=Radial(Heading+2.39996*J+Range(-.26,.26));
                    V Spine=Root+Z*(H*.82*T)+Tilt*T;
                    double Radius=BaseWidth*Range(.69,1.13)*(.23+.77*FMath::Cos(T*1.51));
                    V Arm=Face*Radius+Z*Range(.21,.54);
                    int Tone=Rng.RandRange(149,204)+int(T*20.);
                    Spray(Spine,Arm,Range(.66,1.11),FColor(Tone-5,Tone,Tone-6));
                    Spray(Spine+Arm*.58,Arm*.42+Z*Range(.36,.71),Range(.47,.94),FColor(Tone+10,Tone+16,Tone));
                }
            }

            void Gardens(Batch& Solid)
            {
                for(double Side:{-1.,1.})
                for(double A:{-78.,-28.})
                {
                    double Span=A<-60?39.:26.;
                    for(double B:{12.,39.})
                    {
                        for(double Q=-Span*.5+.99;Q<Span*.5-.72;Q+=.55)
                            Bush(V(A+Q,B*Side,.81),.49,.53,Range(.79,1.03),31);
                    }
                    for(double B:{20.,31.})
                    {
                        for(double Q=-Span*.5+3.;Q<Span*.5-2.;Q+=1.25)
                        for(double Offset:{-1.34,0.,1.34})
                            Bush(V(A+Q,B*Side+Offset,.41),.79,.91,Range(.61,1.06),27);
                        for(int I=-2;I<=2;I++)
                        {
                            V Root(A+I*.175*Span,B*Side,.36);
                            Yew(Solid,Root,Range(3.6,6.8));
                        }
                    }
                }
            }
            void Tuft(Batch& B,V P,double Size,bool Close)
            {
                // Tufts lean into the prevailing wind. A mid-point gives each blade an arc.
                int Tone=Rng.RandRange(96,146);
                V Drift(.08,.09,0);
                int Count=Close?8:5;
                for(int K=0;K<Count;K++)
                {
                    V Fan=Radial(Unit()*Circle);
                    V Toe=P+Fan*Range(.01,.135)-Z*.026;
                    V Blade=(Fan^Z)*Range(.007,.019);
                    V H=Z*Size*Range(.7,1.12);
                    V Bent=(Fan*Range(.13,.78)+Drift)*Size;
                    V Tip=Toe+H+Bent;
                    FColor Paint(Tone+9,Tone,Tone-44);
                    if(!Close) B.Triangle(Toe-Blade,Toe+Blade,Tip,Paint,Foliage);
                    else
                    {
                        V Mid=Toe+H*.66+Bent*.26;
                        int I=B.Push(Toe-Blade,Z,FColor(58,59,32),Foliage);
                        B.Push(Toe+Blade,Z,FColor(58,59,32),Foliage);
                        B.Push(Mid+Blade*.61,Z,Paint,Foliage);
                        B.Push(Mid-Blade*.61,Z,Paint,Foliage);
                        B.Push(Tip,Z,FColor(Tone+26,Tone+17,Tone-21),Foliage);
                        B.Indices.Append({I,I+2,I+1,I,I+3,I+2,I+3,I+4,I+2});
                    }
                }
            }

            // Vines follow the flat faces of the stonework. Branches share a root,
            // thin as they spread up the wall, and trail over the projecting plinth.
            void Climber(Batch& Wood,V Root,V Out,double Tall,double Spread,double Plinth)
            {
                V Along=Z^Out;
                auto Offset=[&](double T)
                {
                    return Out*(.038+Plinth*(1.-Survey::Fade(1.21,1.53,T)));
                };
                const int Shoots=FMath::Max(4,FMath::RoundToInt(Spread*5.));
                for(int J=0;J<Shoots;J++)
                {
                    const double Side=Range(-1.,1.);
                    double Length=Tall*Range(.65,1.04)*(1.-.66*FMath::Abs(Side));
                    double Turn=Range(0.,Circle);
                    V Previous=Root+Offset(0.);
                    for(double H=.07;H<Length;H+=Range(.086,.164))
                    {
                        double T=H/Length;
                        double Width=Spread*Side*FMath::Sin(1.94*T)+FMath::Min(.21*Spread,.28)*FMath::Sin(H*1.7+Turn)*T;
                        V P=Root+Z*H+Along*Width+Offset(H);
                        Wood.Rod(Previous,P,.017-.011*T,.015-.011*T,Bark,TreeBark,4);
                        Previous=P;
                        int Colour=Rng.RandRange(128,202);
                        V Reach=Along*Range(-.24,.24)+Z*Range(.15,.37)+Out*Range(.01,.11);
                        Spray(P,Reach,Range(.22,.45),FColor(Colour-9,Colour,Colour-20));
                    }
                }
            }

            void ReclaimStone(Batch& Details)
            {
                for(double Side:{-1.,1.})
                {
                    // West and east wings, then the wall on either side of the gate.
                    for(double North:{-3.8,3.,18.4,25.2,33.5})
                        Climber(Details,V(North,46.5*Side,.06),-Y*Side,Range(4.2,15.),Range(1.6,4.1),.3);
                    for(double East:{11.9,16.1,22.5,27.4,34.})
                        Climber(Details,V(45.,East*Side,.06),-X,Range(6.,18.),Range(1.5,3.7),.3);
                    Climber(Details,V(35.845,4.66*Side,.06),-X,Side<0?7.84:3.21,.49,.02);
                    for(double North:{-97.5,-58.5,-41.,-15.})
                    {
                        if(Unit()<.25) continue;
                        Climber(Details,V(North-.86,12.*Side,0.),-X,Range(1.18,2.24),.64,0.);
                    }
                    for(double North:{-92.,-75.,-67.,-34.,-21.})
                        Climber(Details,V(North,11.41*Side,0.),-Y*Side,Range(.7,1.44),1.7,0.);
                }
                // Low growth and windblown litter collect around the walls, leaving
                // the exposed centre of the court and the door threshold clear.
                for(int I=0;I<2450;I++)
                {
                    double Side=I%2?1.:-1.;
                    double Depth=FMath::Square(Unit())*2.75;
                    V P=I%3?V(44.6-Depth,Side*Range(10.,37.),.061)
                           :V(Range(-5.,35.),Side*(46.1-Depth),.061);
                    if(Depth<.72 && Unit()<.6)
                        Tuft(Details,P,Range(.12,.54),true);
                    else
                    {
                        V Rib=Radial(Unit()*Circle)*Range(.053,.114);
                        V Twin=(Z^Rib)*.54;
                        Details.Quad(P-Rib+Z*.005,P+Twin+Z*.018,P+Rib+Z*.004,P-Twin+Z*.027,
                            FColor(Rng.RandRange(85,148),Rng.RandRange(46,79),24),Foliage);
                    }
                }
            }

            void Verge(Batch& Scatter)
            {
                // Build denser bands of sod, russet litter and loose gravel along the avenue.
                for(int I=0;I<10000;I++)
                {
                    double A=Range(-142.,-9.);
                    double B=Range(3.5,10.5)*(I%2?1.:-1.);
                    if(Survey::Path(A,B)>.65) continue;
                    V Base(A,B,FloorAt(A,B));
                    double Patch=Survey::Noise(A,B,4.);
                    Tuft(Scatter,Base,Range(.16,.44)*(1.+.46*Patch),true);
                    if(Unit()<.11 && Patch>-.25)
                        Bush(Base-Z*.035,.26,.23,Range(.17,.36),9);
                    if(Unit()<.055) StoneMass(Scatter,Base,Range(.055,.24),Range(.5,.98));
                }
                for(int I=0;I<4200;I++)
                {
                    double A=Range(-132.,-8.2);
                    double B=Range(-7.,7.);
                    double K=FMath::Abs(B);
                    if(K<2.9 && Unit()>.13) continue;
                    V P(A,B,FloorAt(A,B));
                    if(Unit()<.51)
                    {
                        StoneMass(Scatter,P-Z*.006,Range(.018,.072),Range(.45,.87));
                        continue;
                    }
                    V Rib=Radial(Unit()*Circle)*Range(.028,.095);
                    V Wing=(Rib^Z)*.43;
                    FColor Paint(Rng.RandRange(97,140),Rng.RandRange(58,89),26);
                    Scatter.Quad(P-Rib+Z*.013,P+Wing+Z*.024,P+Rib+Z*.011,P-Wing+Z*.018,Paint,Foliage);
                }
            }
        };

        bool ClearSpot(double A,double B)
        {
            for(V P:{V(330,260,0),V(-330,-222,0),V(-380,321,0),V(318,-224,0),V(-156,126,0)})
                if(FMath::Square(A-P.X)+FMath::Square(B-P.Y)<64.) return true;
            return false;
        }

        struct Woodland
        {
            FWorkshop& Kit;
            Flora Canopy{1620}, Undergrowth{5021}, Minerals{808};
            Batch Obstacles;
            // Keep small procedural details in 100 m patches for frustum culling.
            Batch Litter[100];
            int Trees=0, Ferns=0, Rocks=0;

            explicit Woodland(FWorkshop& InKit) : Kit(InKit) {}

            static bool Inside(V P)
            {
                return FMath::Max(FMath::Abs(P.X),FMath::Abs(P.Y))<Survey::Edge;
            }

            static bool Open(V P)
            {
                return Inside(P) && !Survey::InBurgh(P.X,P.Y) && Survey::Path(P.X,P.Y)<.01;
            }

            Batch& Patch(V P)
            {
                const int I=FMath::Clamp(FMath::FloorToInt((P.X+Survey::Edge)*.01),0,9);
                const int J=FMath::Clamp(FMath::FloorToInt((P.Y+Survey::Edge)*.01),0,9);
                return Litter[I*10+J];
            }

            void Boulder(V P,double R)
            {
                static const FName Stones[]={TEXT("MossRockA"),TEXT("MossRockB"),TEXT("MossRockC"),
                                             TEXT("MossRockD"),TEXT("MossRockE"),TEXT("MossRockF")};
                if(Rocks>=3000 || !Open(P) || ClearSpot(P.X,P.Y) || Survey::InCastle(P.X,P.Y,12.) ||
                    (P.X>118. && P.X<235. && P.Y>-139. && P.Y<120.)) return;
                for(int I=0;I<8;I++)
                {
                    const V Rim=P+Radial(I*Circle/8.)*(R+.25);
                    if(!Open(Rim)) return;
                }
                const double Height=R*Minerals.Range(.65,1.18);
                P.Z=FloorAt(P.X,P.Y)-.16*Height;
                Kit.Add(Stones[Minerals.Rng.RandRange(0,5)],P,Minerals.Range(0.,360.),V(R,R*Minerals.Range(.81,1.09),Height));
                ++Rocks;
                if(R<.33) return;
                const V Rim=P+Z*(Height*.68);
                Obstacles.Rod(P-Z*.6,Rim,R*.81,R*.61,FColor::White,Outcrop,8);
                Obstacles.Rod(Rim,P+Z*Height*.85,R*.61,0.,FColor::White,Outcrop,8);
            }

            void Outcrops()
            {
                // Cluster long, low ridges of glacial debris outside the avenue.
                for(int K=0;K<242;K++)
                {
                    V Centre=Radial(Minerals.Unit()*Circle)*Minerals.Range(144.,570.);
                    const V Long=Radial(Minerals.Range(-.55,.4));
                    for(int J=0;J<7;J++)
                    {
                        V P=Centre+Long*Minerals.Range(-8.,8.)+(Long^Z)*Minerals.Range(-2.,2.);
                        Boulder(P,Minerals.Range(.34,2.25));
                    }
                }
            }

            void Fern(V P,double Size)
            {
                static const FName Fronds[]={TEXT("FernA"),TEXT("FernB"),TEXT("FernC"),TEXT("FernD")};
                if(Ferns>=25000 || !Open(P)) return;
                P.Z=FloorAt(P.X,P.Y)-.025*Size;
                Kit.Add(Fronds[Undergrowth.Rng.RandRange(0,3)],P,Undergrowth.Range(0.,360.),
                    V(Size,Size,Size*Undergrowth.Range(.81,1.29)));
                ++Ferns;
            }

            void GroundCover(V P,bool Dense)
            {
                if(!Open(P)) return;
                auto& R=Undergrowth;
                auto& Mesh=Patch(P);
                const double Vigour=R.Range(.64,1.47);
                const V Axis=Radial(R.Unit()*Circle);
                // A crown of fresh fronds spreads along a short underground runner.
                int Sprouts=Dense?R.Rng.RandRange(2,5):R.Rng.RandRange(3,7);
                for(int J=0;J<Sprouts;J++)
                {
                    V Leaf=P+Axis*(J*.37)+(Z^Axis)*R.Range(-.46,.46);
                    Fern(Leaf,Vigour*R.Range(.56,1.24));
                }
                const int Tufts=Dense?13:4;
                for(int J=0;J<Tufts;J++)
                {
                    V Toe=P+Radial(R.Unit()*Circle)*R.Range(.21,1.87);
                    if(!Open(Toe)) continue;
                    Toe.Z=FloorAt(Toe.X,Toe.Y);
                    R.Tuft(Mesh,Toe,Vigour*(J%3?R.Range(.09,.22):R.Range(.25,.48)),Dense);
                    if(Dense && J%3==0)
                    {
                        V Rib=Radial(R.Unit()*Circle)*R.Range(.05,.19);
                        V Side=(Z^Rib)*.28;
                        Mesh.Quad(Toe-Rib+Z*.009,Toe+Side+Z*.019,Toe+Rib+Z*.004,
                                  Toe-Side+Z*.018,FColor(R.Rng.RandRange(81,130),61,31),Foliage);
                    }
                }
                if(R.Unit()<.046 && !ClearSpot(P.X,P.Y)) R.Deadwood(Mesh,P);
            }

            void Glade(V Centre)
            {
                // Thicker banks of bracken at the edge of the clearings. Keep
                // the central landing and the first step out of it free of stems.
                for(int I=0;I<280;I++)
                {
                    const double R=Undergrowth.Range(2.3,37.);
                    V P=Centre+Radial(Undergrowth.Unit()*Circle)*R;
                    if(R>3.5) GroundCover(P,true);
                    else Fern(P,Undergrowth.Range(.53,1.05));
                    if(I%4==0) Boulder(P,Minerals.Range(.22,1.28));
                }
            }

            void Grove(bool Distant)
            {
                using namespace Survey;
                static const FName Conifers[]={TEXT("PineA"),TEXT("PineB"),TEXT("PineC"),TEXT("PineD")};
                // Jitter one candidate per cell. The second lattice is coarser
                // beyond the playable boundary, where only the skyline is seen.
                TArray<V> Sites;
                const int GridSize=Distant?72:92;
                const double Spacing=(Distant?1060.:Edge)/GridSize;
                for(int I=-GridSize;I<GridSize;I++)
                for(int J=-GridSize;J<GridSize;J++)
                {
                    const double A=(I+Canopy.Range(.1,.9))*Spacing;
                    const double B=(J+Canopy.Range(.1,.9))*Spacing;
                    V P(A,B,0.);
                    const double R=P.Size2D();
                    if(Inside(P)==Distant || R<262. || R>1060. || InBurgh(A,B) ||
                       Path(A,B)>.01 || ClearSpot(A,B)) continue;
                    const double Density=Noise(A,B,128.)+.38*Noise(A,B,35.)+.61*Fade(180.,650.,R);
                    double Chance=(.045+.93*Fade(.09,.56,Density))*Fade(262.,317.,R);
                    if(!Distant)
                    {
                        const double Clearing=FMath::Min(FVector::Dist2D(P,V(-380,321,0)),FVector::Dist2D(P,V(330,260,0)));
                        Chance=FMath::Max(Chance,.99*(1.-Fade(46.,125.,Clearing)));
                    }
                    if(Canopy.Unit()<Chance) Sites.Add(P);
                }
                // Thin overfull stands uniformly so one side of the map never
                // loses all its cover when the instance budget is reached.
                const int Budget=Distant?13000-Trees:7100;
                while(Sites.Num()>Budget) Sites.RemoveAtSwap(Canopy.Rng.RandRange(0,Sites.Num()-1),1,EAllowShrinking::No);
                for(V P:Sites)
                {
                    const double Scale=Canopy.Range(.65,1.48)+.19*Noise(P.X,P.Y,42.);
                    P.Z=FloorAt(P.X,P.Y)-.14*Scale;
                    Kit.Add(Conifers[Canopy.Rng.RandRange(0,3)],P,Canopy.Range(0.,360.),V(Scale,Scale,Scale));
                    ++Trees;
                    if(Distant) continue;
                    Obstacles.Rod(P-Z*.47,P+Z*5.6,.235*Scale,.146*Scale,Bark,TreeBark,7);
                    const V Offset=Radial(Undergrowth.Unit()*Circle);
                    if(Undergrowth.Unit()<.59) GroundCover(P+Offset*Undergrowth.Range(.52,2.95),false);
                    if(Minerals.Unit()<.22) Boulder(P-Offset*Minerals.Range(1.1,3.2),Minerals.Range(.23,1.48));
                }
            }

            void Plant(AActor* Owner,UMaterialInterface* Surface)
            {
                Outcrops();
                Glade(V(-380.,321.,0.));
                Glade(V(330.,260.,0.));
                Grove(false);
                Grove(true);
                // The scanned models supply the visible silhouettes. Only the
                // low-cost trunk and rock hulls participate in gameplay collision.
                Obstacles.Submit(Owner,Surface,true,false,false,true);
                for(Batch& PatchMesh:Litter) PatchMesh.Submit(Owner,Surface,false);
                UE_LOG(LogTemp,Display,TEXT("BLACKTHORN_WOODS %d conifers, %d ferns, %d boulders"),Trees,Ferns,Rocks);
            }
        };
    }

    void Landscape(AActor* Owner, UMaterialInterface* Surface, UMaterialInterface* Leaves,FWorkshop& Kit)
    {
        using namespace Survey;
        Batch Terrain;
        constexpr int Limit=350, Row=Limit*2+1;
        for(int I=-Limit; I<=Limit;I++)
        for(int J=-Limit; J<=Limit;J++)
        {
            double A=Grid(I),B=Grid(J);
            int Vtx=Terrain.Push(V(A,B,Highland(A,B)),Z,FColor::White,Ground,
                A*A+B*B<570.*570.?Path(A,B):0.);
            if(I==-Limit || J==-Limit) continue;
            Terrain.Indices.Append({Vtx-Row-1,Vtx-Row,Vtx,Vtx-Row-1,Vtx,Vtx-1});
        }
        Terrain.Submit(Owner,Surface,true,true,true);
        Batch Paving;
        Paving.Box(V(22,0,-.14),60,96,.2,FColor(99,98,95),Flagstone);
        Paving.Submit(Owner,Surface,true,true,true);
        for(int I=0;I<4;I++)
        {
            auto* WallBox=NewObject<UBoxComponent>(Owner);
            WallBox->SetupAttachment(Owner->GetRootComponent());
            WallBox->SetBoxExtent(I<2?V(100,51000,50000):V(51000,100,50000));
            WallBox->SetRelativeLocation((I<2?X:Y)*(I%2?-50100.:50100.));
            WallBox->SetCollisionProfileName(TEXT("BlockAll"));
            WallBox->RegisterComponent();
        }

        Flora Avenue(9731);
        Batch Hard, Soft;
        Avenue.Gardens(Hard);
        Avenue.Sprays.Submit(Owner,Leaves,false);
        for(auto P:{V(-93,-9,14),V(-87,10,12),V(-31,-9,12),V(-21,10,13),V(-113,-24,18),V(-124,18,15),
                    V(36,-89,15),V(75,98,13),V(-131,74,12),V(-203,38,12),V(162,-25,17),V(16,91,15)})
            Avenue.Oak(Hard,Soft,P.X,P.Y,P.Z,P.X>-125 && P.X<-10 && FMath::Abs(P.Y)<25.);
        Hard.Submit(Owner,Surface,true);
        Soft.Submit(Owner,Surface,false);
        Avenue.Verge(Soft);
        Avenue.Sprays.Submit(Owner,Leaves,false);
        Soft.Submit(Owner,Surface,false);
        Flora Ivy(340);
        Ivy.ReclaimStone(Soft);
        Ivy.Sprays.Submit(Owner,Leaves,false);
        Soft.Submit(Owner,Surface,false);

        Woodland(Kit).Plant(Owner,Surface);

        Flora Grass(2380);
        for(int I=-5;I<5;I++) for(int J=-5;J<5;J++)
        {
            Batch Stems;
            const bool Ridge=(I==-5 || I==-4) && (J==2 || J==3);
            const int Patches=Ridge?8650:570;
            for(int K=0;K<Patches;K++)
            {
                double A=(I+Grass.Unit())*38.,B=(J+Grass.Unit())*38.;
                if(InCastle(A,B) || InBurgh(A,B) || InCitadel(A,B) || Court(A,B) || Path(A,B)>.25) continue;
                double Patch=Noise(A,B,11.);
                if(!Ridge && Patch<-.31) continue;
                V Root(A,B,FloorAt(A,B));
                Grass.Tuft(Stems,Root,Grass.Range(.14,.42)*(1.+.54*Patch),Ridge);
                if((Patch>.18 || Ridge) && Grass.Unit()<.09)
                    Grass.Bush(Root-Z*.054,.37,.33,Grass.Range(.24,.54),Ridge?18:12);
            }
            Stems.Submit(Owner,Surface,false);
            if(Grass.Sprays.Pos.Num()>9000) Grass.Sprays.Submit(Owner,Leaves,false);
        }
        Grass.Sprays.Submit(Owner,Leaves,false);
    }
}

double Survey::Highland(double A,double B){return Masonry::RidgeHeight(A,B);}
