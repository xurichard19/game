#include "Masonry.h"
#include "Containers/StaticArray.h"
#include "Math/RotationMatrix.h"
#include "Orra.h"
#include "Workshop.h"

namespace Masonry
{
    namespace
    {
        // Seat the iron directly on a pitched coping. A thin upper rail
        // keeps the cap itself walkable to either side of the handhold.
        void Handrail(FVale& Vale,V A,V B,double HeightScale)
        {
            const V D=B-A;
            const FRotator Pitch=D.Rotation();
            const V Up=Pitch.RotateVector(Z);
            const int Links=FMath::Max(1,FMath::RoundToInt(D.Size()/3.));
            for(int I=0;I<Links;++I)
                Vale.Kit.Slope(TEXT("ValeRail"),A+Up*.912+D*((I+.5)/Links),
                    Pitch,V(D.Size()/(3.*Links),1.,HeightScale));
            Vale.Blockers.Block((A+B)*.5+Up*.912,D*.5,(Z^D).GetSafeNormal()*.035,
                .35*HeightScale/Up.Z,Iron);
        }

        void Newel(FVale& Vale,V P,double Scale,bool Lit)
        {
            Vale.Kit.Add(TEXT("WyndPost"),P,0.,V(1.35,1.35,Scale));
            Vale.Blockers.Box(P,.65,.65,1.25*Scale,Stone);
            if(Lit)
            {
                const V Lamp=P+Z*(1.25*Scale);
                Vale.Kit.Add(TEXT("WyndLantern"),Lamp,0.,V(1.28));
                Vale.Lights.Add(Lamp+Z*.42);
                Vale.Blockers.Box(Lamp,.26,.26,.66,Iron);
            }
        }

        // The outer wall is built from the same cold grey stone as the
        // cut blocks on the watchtowers above it.
        const FColor Whin(101,108,112);

        // Match ValeKeep.gallery's battered buttresses. A flat curtain
        // misses well over a metre of stone at the foot of each pier.
        void GalleryFeet(Batch& Solids,V Centre,V Out,double Half,int Bays)
        {
            const V Along=Z^Out;
            for(int I=1;I<Bays;++I)
            {
                if(I%2==0 && Bays>5) continue;
                const V Base=Centre+Along*(Half*(2.*I/Bays-1.));
                auto Section=[&](double Height,double Scale)
                {
                    const V Seat=Base+Z*Height;
                    const V W=Along*(.326*(Scale+.83)),D=Out*(1.47*Scale);
                    return TStaticArray<V,6>{Seat-Out*.26-W,Seat+D*.87-W,
                        Seat+D-W*.7,Seat+D+W*.7,Seat+D*.87+W,Seat-Out*.26+W};
                };
                auto Low=Section(-8.,1.);
                constexpr double Courses[][2]={{-7.,1.},{-6.,.83},{15.9,.67},
                                                {17.5,.48},{18.84,.48},{19.6,.13}};
                for(const auto& Step:Courses)
                {
                    const auto High=Section(Step[0],Step[1]);
                    for(int J=0;J<5;++J) Solids.Quad(Low[J],Low[J+1],High[J+1],High[J],Stone);
                    Low=High;
                }
                for(int J=1;J<5;++J) Solids.Triangle(Low[0],Low[J],Low[J+1],Stone,Wall);
            }
        }

        // The battered foot of ValeKeep.drum narrows by 28 cm between
        // 1.2 and 2 metres above its socket. Stagger the radial joints and
        // return each chipped edge into the rubble core behind the course.
        void DrumFoot(FVale& Vale,V Joint,V Scale)
        {
            FRandomStream Dress(1041);
            auto Radius=[&](double H)
            {
                return Scale.X*(3.4+.28*FMath::Clamp((2.-H)/.8,0.,1.));
            };
            for(int I=0;I<4;++I)
            {
                const int Count=26+I%2;
                const double Pitch=2.*UE_DOUBLE_PI/Count;
                const double H=.108+.49*I;
                for(int J=0;J<Count;++J)
                {
                    const double A=(J+.43*I)*Pitch;
                    const double R=Radius(H),S=Radius(H+.48);
                    const double Lip=Dress.FRandRange(.058f,.084f);
                    const uint8 Grey=Dress.RandRange(91,119);
                    const FColor Tint(Grey,Grey+2,Grey+4);
                    auto Edge=[&](double Angle)
                    {
                        const V N(FMath::Cos(Angle),FMath::Sin(Angle),0.);
                        const V P=Joint+Z*(H*Scale.Z);
                        return TStaticArray<V,4>{P+N*(R-.033),P+N*(R+Lip)+Z*.037,
                           P+N*(S+Lip)+Z*(.441*Scale.Z),P+N*(S-.045)+Z*(.48*Scale.Z)};
                    };
                    const auto Left=Edge(A+.002),Right=Edge(A+Pitch-.002);
                    for(int K=0;K<3;++K)
                        Vale.Trim.Quad(Left[K],Right[K],Right[K+1],Left[K+1],Tint,32);
                    Vale.Trim.Quad(Left[0],Left[1],Left[2],Left[3],Whin,32);
                    Vale.Trim.Quad(Right[3],Right[2],Right[1],Right[0],Whin,32);
                }
            }
            Vale.Blockers.Rod(Joint,Joint+Z*(2.*Scale.Z),Radius(0.)+.1,Radius(2.)+.04,Stone,Wall,24);
        }

        // The upper drums beside the stair sit above the volcanic shelf.
        // Continue each shaft down to its lowest exposed point with a
        // battered stone foot and a narrow drip mould beneath the joint.
        void WatchTower(FVale& Vale,V P,double Yaw,V Scale)
        {
            Vale.Kit.Add(TEXT("ValeTurret"),P,Yaw,Scale);
            const double Radius=3.4*Scale.X;
            const double Socket=22.*Scale.Z;
            double Drop=Socket;
            for(int I=0;I<32;++I)
            {
                const double Angle=I*(UE_DOUBLE_PI/16.);
                const V Q=P+V(FMath::Cos(Angle),FMath::Sin(Angle),0.)*(Radius+.98);
                Drop=FMath::Max(Drop,P.Z-Understory::FloorAt(Q.X,Q.Y)+1.45);
            }
            const V Foot=P-Z*Drop;
            if(Drop>Socket)
            {
                const V Joint=P-Z*Socket;
                DrumFoot(Vale,Joint,Scale);
                Vale.Trim.Rod(Foot,Joint+Z*.23,Radius+.89,Radius+.19,Whin,13,48);
                Vale.Trim.Rod(Joint-Z*.29,Joint-Z*.08,Radius+.22,Radius+.46,Stone,32,48);
                Vale.Trim.Rod(Joint-Z*.08,Joint+Z*.12,Radius+.46,Radius+.20,Masonry::Trim,32,48);
                // Cast water clear of the lower batter at each change of course.
                for(double H=6.75;H<Drop-Socket-1.;H+=6.75)
                {
                    const V Belt=Joint-Z*H;
                    const double R=Radius+.19+.70*(H+.23)/(Drop-Socket+.23);
                    Vale.Trim.Rod(Belt-Z*.29,Belt-Z*.07,R-.02,R+.16,Whin,32,48);
                    Vale.Trim.Rod(Belt-Z*.07,Belt+Z*.06,R+.16,R+.17,Stone,32,48);
                    Vale.Trim.Rod(Belt+Z*.06,Belt+Z*.19,R+.17,R-.02,Whin,32,48);
                }
                Vale.Blockers.Rod(Foot,Joint,Radius+.89,Radius+.23,Stone,Wall,24);
            }
            Vale.Blockers.Round(P-Z*Socket,Radius,Socket+9.*Scale.Z,Stone,Wall,32);
        }

        void Buttress(FVale& Vale,V P);

        // The descending curtain is several storeys high. A broad core
        // supports the slender dressed coping and its pairs of half-rounds.
        void CurtainBay(FVale& Vale,V A,V B)
        {
            const V Along=(B-A)*.5,Side=(Z^Along).GetSafeNormal(),Mid=(A+B)*.5;
            double Depth=2.;
            for(int I=0;I<=16;++I)
            for(double Edge:{-.87,.87})
            {
                const V P=FMath::Lerp(A,B,I/16.)+Side*Edge;
                Depth=FMath::Max(Depth,P.Z-Understory::FloorAt(P.X,P.Y)+2.);
            }
            Vale.WallRun(A,B,true);
            Vale.Trim.Block(Mid-Z*Depth,Along,Side*.81,Depth-.62,Whin,13);
            Vale.Trim.Block(Mid-Z*.64,Along,Side*.91,.19,Masonry::Trim,32);
            Vale.Blockers.Block(Mid-Z*Depth,Along,Side*.88,Depth-.45,Stone);
            // Horizontal bond courses meet the half-rounds on the steep
            // bank. Stepping the beds keeps them level below the raked cap.
            for(int I=0;I<3;++I)
            {
                const V Low=FMath::Lerp(A,B,I/3.);
                const V Foot=Low+Along/3.+Side;
                const double Base=Understory::FloorAt(Foot.X,Foot.Y);
                const V Line=Along.GetSafeNormal2D();
                const int Count=FMath::CeilToInt(Along.Size2D()*2./(3.*.94));
                const V Span=Line*(Along.Size2D()/(3.*Count));
                for(double H=Low.Z-1.9;H>Base+.6;H-=6.75)
                {
                    const V P(Foot.X,Foot.Y,H);
                    for(int J=0;J<Count;++J)
                    {
                        const double Height=(J+I)%3==0?.264:.251;
                        const V Seat=P-Side*.139+Span*(2*J+1-Count);
                        Vale.Trim.Block(Seat,Span-Line*.009,Side*.122,Height,J%4?Whin:Stone,32);
                    }
                    if(H>Base+2.63 && I==1)
                        Vale.Kit.Add(TEXT("WyndIvy"),P-Side*.043+Z*.204,Side.Rotation().Yaw,
                                    V(.9,1.92+FMath::Sin(H),1.32+.42*FMath::Cos(H)));
                }
            }
            for(double T:{.33,.67})
            {
                const V P=FMath::Lerp(A,B,T);
                Buttress(Vale,P+Side*.78);
                Vale.Kit.Add(TEXT("WyndIvy"),P-Side*.90-Z*.42,(-Side).Rotation().Yaw,V(1.1,1.61,2.53));
            }
        }

        // Nineteen reusable flights share one walking plane. The capstones
        // on the open side and iron on the sheer side have separate crests.
        void CrownStair(FVale& Vale)
        {
            const V Foot(201.,-115.,130.),Top(294.,-115.,Survey::CrownHeight);
            const V D=Top-Foot,Middle=Foot+D*.5,Edge=Y*1.42;
            Vale.Pave({199,-120,130.052},{199,-113,130.052},4.);
            Vale.Floor.Quad(Foot-Edge,Top-Edge,Top+Edge,Foot+Edge,Stone);
            Vale.Blockers.Block(Middle+Edge-Z*.41,D*.5,Y*.24,1.25,Stone);
            Vale.Blockers.Block(Middle-Edge-Z*.41,D*.5,Y*.24,.85,Stone);
            Vale.Blockers.Block(Middle-Y*1.35+Z*.44,D*.5,Y*.041,.59,Iron);
            const FName Runs[]={TEXT("ValeCrownA"),TEXT("ValeCrownB"),TEXT("ValeCrownC")};
            FRandomStream Joint(3617);
            for(int I=0;I<19;++I)
            {
                Vale.Kit.Add(Runs[(I+I/3+I/8)%3],Foot+D*(I/19.));
                // Roots sit in the sheltered corner of a specific tread.
                for(int Hand:{-1,1})
                {
                    const int K=I*16+Joint.RandRange(1,14);
                    const V Root=Foot+D*((K+.5)/304.)+Y*(1.13*Hand);
                    const double Size=Joint.FRandRange(.37f,.75f);
                    if(K%3!=0)
                        Vale.Kit.Add(K%2?TEXT("FernA"):TEXT("WyndTuft"),Root-Z*.061,K*117.,V(Size));
                    if(Hand<0)
                        Vale.Kit.Add(K%2?TEXT("MossRockA"):TEXT("MossRockD"),Root-Y*.31-Z*.22,
                            I*87.,V(.43,.33,.49));
                    else if(I%3!=0)
                        Vale.Kit.Add(TEXT("WyndIvy"),Root+V(0.,.519,.82),90.,V(.94,1.34,.96+.42*(I%4)));
                }
            }
            // The tail of the stair is cut into the rock. The low end of the
            // outcrop breaks into short spalls before the first watchtower.
            const FName Outcrops[]={TEXT("ValeCragA"),TEXT("ValeCragB"),TEXT("ValeCragC")};
            for(int I=0;I<=10;++I)
            {
                const V P=Foot+D*(.1*I);
                Vale.Kit.Add(Outcrops[(I+1)%3],P-Y*7.-Z*19.,90.,V(1.18,1.14,1.96));
                if(I<4) continue;
                Vale.Kit.Slope(Outcrops[I%3],P+Y*1.55-Z*(26.1+I*.53),
                    FRotator(-6.+I,82.+(I%3)*7.,I%2?8.:-12.),V(1.45,1.13,1.61+.042*I));
                const bool Crest=I>=9;
                Vale.Kit.Slope(Outcrops[(I+2)%3],P-Y*6.55-Z*(Crest?2.48:8.25),
                    FRotator(0.,90.,I%2?13.:27.),V(1.25,1.15,Crest?1.58+.18*(I%3):.78));
            }
            // Local +X points east. A fixed yaw bounds the projection over
            // the rail. Break the bank at the tower to expose its cap and
            // watch-room above the descending steps.
            for(int I=0;I<4;++I)
            {
                const V P=Foot+D*(.885+I*.041);
                const double Reach=Joint.FRandRange(.34f,.67f);
                const double Width=Joint.FRandRange(.43f,.74f);
                Vale.Kit.Slope(Outcrops[I%3],P-Y*(1.27+4.*Reach)+Z*((I+2)%3-.5),
                    FRotator(0.,90.,Joint.FRandRange(-12.f,34.f)),V(Reach,Width,.68+.11*I));
            }
            // Both abutments terminate on natural ground, including the
            // deep outer face below the last three pitches and terrace.
            double Base=127.;
            for(int I=0;I<=103;++I)
            for(double Side:{-1.64,1.64})
                Base=FMath::Min(Base,Understory::FloorAt(Foot.X+I,Foot.Y+Side)-.8);
            const double Depth=Top.Z-Base;
            Vale.Trim.Block(Middle-Z*Depth,D*.5,Y*1.61,Depth-.43,Stone,13);
            Vale.Blockers.Block(Middle-Z*Depth,D*.5,Y*1.61,Depth-.38,Stone);
            const V End=Top+X*10.;
            Vale.Pave(Top,End,2.84);
            Vale.WallRun(Top+Edge,End+Edge,true);
            Vale.WallRun(Top-Edge,End-Edge,true);
            // The ledge path leaves the terrace at its open north end.
            Vale.Trim.Box(Top+X*5.-Z*Depth,10.,2.84,Depth-.086,Stone,13);
            // Stagger the ward towers across the spur. Each lower turret
            // steps clear of its neighbour when seen from the summit.
            WatchTower(Vale,{249.,-120.4,160.},9.,V(.91,.91,.88));
            const V Gate(229.,-108.4,145.4);
            WatchTower(Vale,Gate,-38.,V(.91,.91,.92));
            // The lower curtain steps east from the gate. Turn some of the
            // inhabited windows towards the river rather than the stair.
            Vale.WallRun({229.,-113.54,144.52},Gate-Z*.88,true);
            const V Drop(18.,-16.8,17.);
            const double Facing[]={-16.,89.,-2.};
            for(int I=0;I<3;++I)
            {
                const V P=V(216.,-92.5,133.)-Drop*I;
                WatchTower(Vale,P,Facing[I],V(.95-.035*I));
                CurtainBay(Vale,P,I?P+Drop:Gate);
            }
        }

        // Half-round buttresses break the long exposed courses in the
        // outer ward. A weathered bevel carries the coping at each turn.
        void Buttress(FVale& Vale,V P)
        {
            const V Base(P.X,P.Y,Understory::FloorAt(P.X,P.Y)-1.6);
            if(Base.Z>P.Z-2.) return;
            Vale.Trim.Rod(Base,P-Z*.83,1.06,.72,Whin,13,32);
            Vale.Trim.Rod(P-Z*.83,P-Z*.62,.72,.805,Stone,32,32);
            Vale.Trim.Rod(P-Z*.62,P-Z*.44,.805,.79,Masonry::Trim,32,32);
            Vale.Trim.Rod(P-Z*.44,P+Z*.11,.79,.28,Stone,32,32);
            Vale.Trim.Rod(P+Z*.11,P+Z*.13,.28,0.,Stone,32,32);
            Vale.Blockers.Rod(Base,P-Z*.44,1.05,.75,Stone,Wall,24);
            Vale.Blockers.Rod(P-Z*.44,P+Z*.12,.75,.28,Stone,Wall,24);
        }

        // A stair cut through the retaining wall joins the sloping
        // pack road to the flat yard outside the service door.
        void WardSteps(FVale& Vale)
        {
            const V Along=V(13.,19.,0.).GetSafeNormal(), In=Along^Z;
            const auto Point=[&](double T,double D,double H=130.04)
            {
                return V(200.,-186.,H)+Along*T+In*D;
            };
            // Let the road swallow the first two treads on the uphill side.
            const V Low=Point(10.5,3.26,127.42),High=Point(10.5,9.35);
            Vale.Pave(Low,High,3.92,true);
            Vale.Pave(High,High+In*1.23,3.92);
            Vale.Trim.Block((Low+High)*.5-Z*4.,(High-Low)*.5,Along*1.94,3.87,Stone,13);
            // The abutments are solid from the road bed to the yard.
            for(auto Span:{FVector2D(3.15,8.54),FVector2D(12.46,20.3)})
            {
                const double Mid=(Span.X+Span.Y)*.5,Length=Span.Y-Span.X;
                const V Core=Point(Mid,7.39,123.);
                Vale.Floor.Block(Core,In*3.19,Along*(Length*.5),7.01,Stone);
                Vale.Trim.Block(Core,In*3.18,Along*(Length*.5),6.89,Stone,13);
                Vale.Pave(Point(Mid,4.2,130.026),Point(Mid,10.58,130.026),Length);
                const V First=Point(Span.X,4.2),Last=Point(Span.Y,4.2);
                Vale.WallRun(First,Last,true);
                for(V Post:{First,Last})
                {
                    const V Foot=Post-Z*6.;
                    Vale.Trim.Block(Foot,In*.376,Along*.376,5.86,Stone,13);
                    Vale.Trim.Block(Post-Z*.19,In*.405,Along*.405,.19,Masonry::Trim,32);
                    Vale.Blockers.Block(Foot,In*.376,Along*.376,6.,Stone);
                    Newel(Vale,Post,1.,FMath::Abs((Post-Low)|Along)<2.1);
                }
                const double Side=Mid<10.5?-1.:1.;
                for(int I=0;I<3;++I)
                {
                    const V Q=FMath::Lerp(First,Last,.24+I*.21)-In*.273+Z*.82;
                    Vale.Kit.Add(TEXT("WyndIvy"),Q,(-In).Rotation().Yaw,V(.81,.94,1.15+.27*Side-.22*I));
                }
                for(int I=1;I<6;++I)
                {
                    const V Q=Point(10.5+Side*2.34,5.15+.79*I);
                    Vale.Kit.Add(TEXT("WyndLeaves"),Q+Z*.023,I*75.,V(.89));
                }
            }
            Vale.WallRun({207.,-187.,130.},Point(3.15,4.2),true);
            Vale.Kit.Add(TEXT("WyndLeaves"),High+In*.52,39.,V(1.1));
        }

        // On the bare terraces the soil is close to level. Beside the steps
        // even adjacent clumps can be rooted on different cut slopes.
        void PlantAt(FVale& Vale,FName Plant,V P,double Yaw,V Size,double Sink=.012)
        {
            V Normal;
            P.Z=Understory::FloorAt(P.X,P.Y,&Normal);
            if(Normal.Z<.83 || Survey::RoadDistance(P.X,P.Y)<.56) return;
            const V Along=FRotator(0.,Yaw,0.).Vector();
            const auto Face=FRotationMatrix::MakeFromZX(Normal,Along);
            Vale.Kit.Slope(Plant,P-Z*Sink,Face.Rotator(),Size);
        }

        void Burials(FVale& Vale,V Yard)
        {
            // The wrought canopy stands on the existing four corners of the
            // table tomb. The last link holds the lantern by its little eye.
            const V Tomb=Yard+X*3.+Y*.5;
            Vale.Kit.Add(TEXT("ValeReliquary"),Tomb,90.);
            Vale.Kit.Add(TEXT("WyndLantern"),Tomb+Z*1.8,90.,V(1.25));
            Vale.Lights.Add(Tomb+Z*2.064);
            Vale.Blockers.Box(Tomb,1.8,3.4,2.96,Stone);

            // Cropped grass at the foot of the stones. Longer growth on
            // one shoulder follows the buried covers eastward. Leave the
            // curving path in ValeYard.footway clear of the taller plants.
            FRandomStream Grass(9484);
            FRandomStream Litter(9352);
            for(int I=-9;I<=18;I+=3)
            for(int J=-12;J<=13;J+=5)
            {
                if(I>=0 && I<=6 && (J==-2 || J==3)) continue;
                const V P=Yard+X*I+Y*J;
                Vale.Blockers.Box(P,1.04,.56,1.18,Stone);
                const double Hand=Grass.FRand()<.54?-1.:1.;
                const double Scale=Grass.FRandRange(.71f,1.21f);
                PlantAt(Vale,TEXT("ValeSward"),P-Y*.34,Grass.FRandRange(-28,28),V(1.02,.94,.91)*Scale);
                PlantAt(Vale,TEXT("ValeSward"),P+X*(Hand*.58)+Y*.77,
                        Grass.FRandRange(71,108),V(1.28,.84,1.03)*Scale);
                // Needles catch in the grass on the sheltered side. Flatten
                // against the soil so the slender twigs sit above the turf.
                if(Litter.FRand()<.67)
                {
                    const V Drift=P-X*(Hand*.83)+Y*Litter.FRandRange(.31f,1.85f);
                    PlantAt(Vale,TEXT("ValeDuff"),Drift,Litter.FRandRange(14,110),V(1.13),0.);
                    PlantAt(Vale,TEXT("WyndLeaves"),Drift-Y*.17,Litter.FRandRange(0,180),V(1.21),0.);
                }
                if(Grass.FRand()<.72)
                    PlantAt(Vale,TEXT("ValeBent"),P-X*(Hand*.49)-Y*.06,
                         Grass.FRandRange(-59,59),V(.74,.88,.71)*Scale);
                if(Grass.FRand()<.29)
                    PlantAt(Vale,TEXT("ValeHeather"),P+X*(Hand*.68)+Y*.28,
                         Grass.FRandRange(0,360),V(.83)*Scale);
            }
            for(double Side:{-1.,1.})
            {
                for(int I=0;I<27;++I)
                {
                    const V A=Yard+X*(Side*Grass.FRandRange(19.82f,20.95f))+Y*(I*1.14-14.81);
                    const V B=Yard+Y*(Side*Grass.FRandRange(14.87f,15.89f))+X*(I*1.48-19.24);
                    for(V P:{A,B})
                    {
                        if(P.Y<Yard.Y-13. && FMath::Abs(P.X-130.5)<3.3) continue;
                        const double Angle=Grass.FRandRange(-40,40)+(P.Equals(A)?90.:0.);
                        PlantAt(Vale,TEXT("ValeSward"),P,Angle,V(1.2,1.41,1.25));
                        if(Grass.FRand()<.47) PlantAt(Vale,I%3?TEXT("ValeBent"):TEXT("ValeBracken"),P,Angle,
                                                 V(Grass.FRandRange(.81f,1.32f)));
                    }
                }
                for(int I=0;I<4;++I)
                {
                    const V P=Tomb+X*(Side*1.02)+Y*(I*.86-1.37);
                    PlantAt(Vale,I==1?TEXT("ValeHeather"):TEXT("ValeSward"),P,I*73.,V(.88));
                }
                Vale.Kit.Add(TEXT("WyndUrn"),Tomb+V(.61*Side,-1.98,.0),Side*52.,V(.98));
            }
        }

        // Follow the grade of the processional stair in short courses.
        // The south run breaks off early where the bank falls away.
        void Processional(FVale& Vale)
        {
            const V Foot(112.,80.,75.45),Top(120.,101.,80.5),D=Top-Foot;
            const V Side=(Z^D).GetSafeNormal();
            FRandomStream Seed(9791);
            for(double Hand:{-1.,1.})
            {
                const V Across=Side*Hand;
                const V Start=Foot+Across*1.79+D*.10,End=Foot+Across*1.79+D*(Hand<0.?.68:.87);
                Vale.WallRun(Start,End);
                for(const V Post:{Start,End})
                    Newel(Vale,Post,1.04,Hand>0. || Post.Equals(Start));
                FRandomStream Turf(Hand<0.?7532:9621);
                for(int I=0;I<32;++I)
                {
                    const V P=FMath::Lerp(Start,End,I/32.)+Across*Turf.FRandRange(.58f,1.76f);
                    const double Yaw=D.Rotation().Yaw+Turf.FRandRange(-39,39);
                    PlantAt(Vale,I%3?TEXT("ValeSward"):TEXT("ValeBent"),P,Yaw,V(Turf.FRandRange(.79f,1.24f)));
                    if(I%5==1) PlantAt(Vale,TEXT("ValeHeather"),P+Across*.37,Yaw,V(1.12));
                }
                for(int I=0;I<24;++I)
                {
                    const V Edge=Foot+D*Seed.FRandRange(.06f,.97f)+Across*Seed.FRandRange(2.34f,4.8f);
                    V Normal;
                    const V Ground(Edge.X,Edge.Y,Understory::FloorAt(Edge.X,Edge.Y,&Normal));
                    if(Normal.Z<.83 || Survey::RoadDistance(Edge.X,Edge.Y)<.62) continue;
                    const double Size=Seed.FRandRange(.49f,1.27f);
                    if(I%4==0)
                        Vale.Kit.Add(I%8?TEXT("MossRockA"):TEXT("MossRockD"),Ground-Z*.31*Size,I*83.,V(Size,.76*Size,.74*Size));
                    else
                        Vale.Kit.Add(I%3?TEXT("FernC"):TEXT("WyndTuft"),Ground-Z*.095,I*117.,V(Size));
                }
                for(int I=0;I<4;++I)
                {
                    const V Q=FMath::Lerp(Start,End,.19+.2*I)-Across*.273+Z*.895;
                    Vale.Kit.Add(TEXT("WyndIvy"),Q,(-Across).Rotation().Yaw,V(.64,.92,.55+.16*(I%3)));
                }
            }
        }

        void ChurchShell(FVale& Vale,V Door)
        {
            Batch& Walls=Vale.Blockers;
            const V Foot=Door-Z*6.,Sill=Door+Z*1.35;
            constexpr double Depth=Orra::VestibuleDepth;

            // Preserve the top surfaces for map landing traces. The nave
            // and its crossing now occupy the space below these roofs.
            Walls.Box(Door+Y*9.+Z*71.,48.,18.65,1.,Stone);
            Walls.Box(Door+Y*48.+Z*49.,39.,61.,1.,Stone);
            Walls.Box(Door+Y*55.+Z*50.,60.,20.,1.,Stone);
            for(double Side:{-1.,1.})
            {
                const V Out=X*Side;
                // Bell towers, side aisles and the two arms of the transept.
                Walls.Box(Foot+Out*21.+Y*9.,6.,18.65,78.,Stone);
                if(Side<0.)
                {
                    // A 6.4 m bay carries the stair beneath the transept.
                    // At the outside face the stairs are below the footing.
                    Walls.Box(Foot+Out*18.75+Y*35.75,1.5,36.5,56.,Stone);
                    Walls.Box(Foot+Out*18.75+Y*69.45,1.5,18.1,56.,Stone);
                    Walls.Box(Foot+Out*24.75+Y*49.5,10.5,9.,57.,Stone);
                    Walls.Box(Foot+Out*24.75+Y*62.7,10.5,4.6,57.,Stone);
                    Walls.Box(Door+Out*29.75+Y*57.2-Z*.2,.5,6.4,51.2,Stone);
                }
                else
                {
                    Walls.Box(Foot+Out*18.75+Y*48.,1.5,61.,56.,Stone);
                    Walls.Box(Foot+Out*24.75+Y*55.,10.5,20.,57.,Stone);
                }

                // The vestibule opens out into the narthex at the rear of
                // the west wall. Leave the centre clear between the jambs.
                Walls.Box(Foot+Out*10.56+Y*((Depth-.325)*.5),14.88,Depth+.325,78.,Stone);
                Walls.Box(Door+Out*2.96-Y*.2,.4,.8,6.3,Stone);
                Walls.Box(Door+Out*4.1-Y*.95,1.8,1.9,6.3,Stone);
                for(double Along:{3.135,6.324})
                    Walls.Box(Sill+Out*3.137+Y*Along,.68,.68,3.1,Stone);
                // Oak screen and two pairs of candle stands in ValeOrraWest.
                Walls.Box(Sill+Out*2.26+Y*5.859,1.94,.28,5.62,Bark,Wood);
                for(double Along:{3.579,6.817})
                    Walls.Box(Sill+Out*1.786+Y*Along,.66,.5,1.68,Iron);
            }
            Walls.Box(Sill+Z*4.91,5.83,1.8,.3,Stone);
            Walls.Box(Sill+Y*(Depth*.5)+Z*6.28,6.89,Depth,.51,Stone);

            // Only the outward half of the apse projects past the east
            // wall. A full cylinder cuts across the choir and high altar.
            Walls.Box(Foot+Y*78.25,39.,.5,56.,Stone);
            const V Centre=Foot+Y*78.,Rise=Z*53.;
            V A=Centre+X*15.;
            for(int I=1;I<=16;++I)
            {
                const double Angle=UE_DOUBLE_PI*I/16.;
                const V B=Centre+(X*FMath::Cos(Angle)+Y*FMath::Sin(Angle))*15.;
                Walls.Quad(A,B,B+Rise,A+Rise,Stone);
                Walls.Triangle(Centre+Rise,A+Rise,B+Rise,Stone,Wall);
                A=B;
            }

            // One flush walking surface from the last stair to the nave.
            Vale.Floor.Box(Door+Y*((Depth-2.6)*.5),12.3,Depth+2.6,1.35,Stone);
        }

        // Rain from the projecting string courses soaks the feet of the
        // flyers. Keep the dry gap between piers and the procession route.
        void AisleGardens(FVale& Vale,V Door)
        {
            FRandomStream Runoff(6122);
            for(double Side:{-1.,1.})
            for(double Bay:{18.,27.,36.,63.,72.})
            {
                // ValeCathedral.flying_buttress steps out 26.32 metres.
                const V Pier=Door+X*(Side*26.32)+Y*Bay;
                const double Yaw=Side>0.?0.:180.;
                const double Hand=Runoff.FRand()<.5?-1.:1.;
                const bool Basin=Side>0. && Bay==27.;
                if(Basin)
                {
                    const V Pool=Pier+X*.61;
                    Vale.Kit.Add(TEXT("ValeTrough"),Pool,0.,V(1.32));
                    Vale.Blockers.Box(Pool,.81,1.94,.83,Stone);
                }
                else if(Runoff.FRand()<.67)
                {
                    Vale.Kit.Add(TEXT("WyndIvy"),Pier+X*(Side*.14)+Y*(Hand*.61)+Z*1.81,
                                 Yaw,V(1.,1.22,Runoff.FRandRange(.72f,1.42f)));
                }
                for(int I=0;I<12;++I)
                {
                    const double Across=Runoff.FRandRange(-2.36f,2.36f);
                    if(Basin && FMath::Abs(Across)<1.2) continue;
                    const V P=Pier+X*(Side*Runoff.FRandRange(.22f,1.41f))+Y*Across;
                    PlantAt(Vale,I%3?TEXT("ValeSward"):TEXT("ValeBent"),P,
                         Runoff.FRandRange(31,142),V(Runoff.FRandRange(.64f,1.1f)));
                }
                for(int I=0;I<7;++I)
                {
                    const V P=Pier-X*(Side*Runoff.FRandRange(.27f,6.62f))+Y*(Hand*Runoff.FRandRange(1.55f,2.43f));
                    PlantAt(Vale,I%3?TEXT("ValeSward"):TEXT("FernC"),P,I*117.,V(.83+.12*(I%4)));
                }
                // The taller leaves gather against the wall under the sills.
                const V Bed=Pier-X*(Side*6.73)+Y*(Hand*3.17);
                PlantAt(Vale,TEXT("ValeHeather"),Bed,Yaw,V(1.12));
                PlantAt(Vale,TEXT("ValeBracken"),Bed+Y*Hand,Yaw,V(1.23));
            }
        }

        // Brace each light back to the gable. The socket and two small
        // retaining collars keep the copper foot clear of the timber.
        void Bracket(FVale& Vale,V Base,V Out)
        {
            constexpr int Wrought=34;
            const V Socket=Base+Out*.51;
            Vale.Trim.Block(Base-Z*.42,Out*.069,(Z^Out)*.081,.521,Iron,Wrought);
            Vale.Trim.Rod(Base,Socket,.041,.034,Iron,Wrought,8);
            Vale.Trim.Rod(Base-Z*.371,Socket-Out*.089,.036,.028,Iron,Wrought,8);
            Vale.Trim.Round(Socket-Z*.061,.119,.074,Iron,Wrought,10);
            Vale.Trim.Round(Socket+Z*.009,.147,.031,FColor(112,86,54),Wrought,10);
            Vale.Kit.Add(TEXT("WyndLantern"),Socket+Z*.04,Out.Rotation().Yaw,V(1.06));
            Vale.Lights.Add(Socket+Z*.29+Out*.17);
        }

        // Only the flat courts use the wider flags. The original walking
        // planes terminate at the same sills and share the lane landings.
        void Forecourt(FVale& Vale,V Start,V End)
        {
            const V Run=End-Start,Along=Run.GetSafeNormal2D();
            const V Wing=(Z^Along)*3.2;
            for(int I=-3;I<=3;++I)
            {
                const V P=Start+Wing*(2.*I);
                Vale.Floor.Quad(P-Wing,P+Run-Wing,P+Run+Wing,P+Wing,Stone);
                for(int K=0;K<2;++K)
                {
                    const double Facing=Along.Rotation().Yaw+((I+K)%2?180.:0.);
                    Vale.Kit.Add(TEXT("ValePaveCourt"),P+Run*(.25+.5*K),Facing,V(Run.Size2D()*.1,1.,1.));
                }
            }
        }

        // A paved drain between the backs of the service houses and the
        // curtain. The passage returns around both gables into the ward.
        void ServiceClose(FVale& Vale)
        {
            auto& Kit=Vale.Kit;
            const double Level=130.052;
            Vale.Pave({208.2,-209.74,Level},{208.2,-186.42,Level},2.12);
            Vale.Pave({209.26,-208.18,Level},{217.70,-208.18,Level},3.12);
            Vale.Pave({209.26,-188.03,Level},{217.70,-188.03,Level},3.22);
            // The back door occupies the blind bay between two paired
            // lancets. Its carved arch is offset in the source inn mesh.
            const V Sill(213.34,-189.65,Level);
            Kit.Add(TEXT("InnDoor"),Sill+X*(2.4*.76),90.,V(.82,.76,.806));
            Vale.Blockers.Box(Sill+Y*.145,1.87,.29,2.12,Stone);
            Vale.Floor.Box(Sill+Y*.31,1.63,.62,.122,Stone);
            Kit.Add(TEXT("ValeWoodpile"),{214.1,-207.22,Level},-90.,V(.83,.96,.90));
            Vale.Blockers.Box({214.1,-207.22,Level},2.83,.89,1.46,Bark);
            Kit.Add(TEXT("ValeCooper"),{209.92,-189.08,Level},90.,V(.70));
            Vale.Blockers.Box({209.92,-189.08,Level},1.2,.77,.76,Bark);
            // The last wash is still on the line. Both pegs bite into
            // the masonry above the high windows of the service range.
            Kit.Add(TEXT("ValeFaceHouseLine"),Sill-Y*.013+Z*4.59,90.,V(.92));
            Kit.Add(TEXT("ValeTrough"),Sill-X*1.87+Y*.54,90.,V(.94));
            Vale.Blockers.Box(Sill-X*1.87+Y*.54,1.35,.59,.593,Stone);
            Bracket(Vale,Sill-X*1.34+Z*1.69,Y);
            Bracket(Vale,{212.21,-206.646,131.84},-Y);
            Kit.Add(TEXT("WyndIvy"),Sill+X*2.99+Z*2.68,90.,V(1.2,1.82,1.13));
            Kit.Add(TEXT("WyndIvy"),Sill-X*3.14+Z*2.67,90.,V(.72,1.32,.91));
            Kit.Add(TEXT("WyndUrn"),Sill+X*1.38+Y*.57,131.,V(1.16));
            Vale.Blockers.Box(Sill+X*1.38+Y*.57,.51,.51,.45,Stone);
            Kit.Add(TEXT("WyndIvy"),{214.25,-206.646,132.4},-90.,V(1.12,1.66,.71));
            for(int I=0;I<8;++I)
            {
                const V P=Sill+X*(I<4?1.25+.49*I:-1.22-.35*(I-4))+Y*(.73+.13*(I%3));
                Kit.Add(I%3?TEXT("WyndLeaves"):TEXT("WyndTuft"),P+Z*.003,I*71.,V(.86));
            }
            for(double End:{-212.,-187.}) Newel(Vale,{207.,End,130.},1.09,true);
            Newel(Vale,{207.,-198.16,130.},.94,true);
            // Roots and fallen leaves collect under the sills and in the
            // shallow channel at the foot of the wall. Leave the centre dry.
            FRandomStream Fallen(28741);
            for(int I=0;I<25;++I)
            {
                const double East=Fallen.FRandRange(-209.55f,-186.69f);
                const V P(I%3?207.51:209.,East,Level);
                if(I%3==0) Kit.Add(TEXT("WyndTuft"),P-Z*.054,I*51.,V(.67));
                else Kit.Add(TEXT("WyndLeaves"),P+Z*.006,I*103.,V(.86));
            }
            for(double East:{-205.84,-197.94,-190.41})
                Kit.Add(TEXT("WyndIvy"),{209.19,East,132.64},180.,V(.71,.82,1.33));
        }
    }

    // Match the short quay tangents used by the retaining walls in Burgh.cpp.
    static V WharfEdge(double N,double Bank)
    {
        const double E=Survey::Channel(N)+Bank*(Survey::Radius(N)+.75);
        return V(N,E,10.+(N+178.)*.042);
    }

    // Timber loading stages above the river, with a hoist on the eastern bank.
    static void FreightBay(FVale& Vale,double North,double Bank)
    {
        const V A=WharfEdge(North-5.5,Bank),B=WharfEdge(North+5.5,Bank);
        const V Deck=(A+B)*.5,Out=-Bank*(Z^(B-A).GetSafeNormal2D()),Along=Z^Out;
        const double Facing=Out.Rotation().Yaw;
        Vale.Kit.Add(TEXT("ValeLanding"),Deck,Facing);
        Vale.Floor.Block(Deck+Out*1.94-Z*.36,Out*1.81,Along*2.1,.36,Stone);
        if(Bank>0.)
        {
            const V Crane=Deck+Out*1.99+Along*.26;
            Vale.Kit.Add(TEXT("ValeDavit"),Crane,Facing);
            Vale.Blockers.Block(Crane,Out*.26,Along*.65,2.51,Stone);
            Vale.Blockers.Block(Crane-Out*.71,Out*.64,Along*.63,1.24,Stone);
        }
        else
        {
            const V Cargo=Deck+Out*1.66+Along*.52;
            Vale.Kit.Add(TEXT("ValeCooper"),Cargo,Facing-4.);
            Vale.Blockers.Block(Cargo,Out*.61,Along*.93,1.16,Stone);
        }
        const V Lamp=Deck+Out*2.6-Along*1.86+Z*.956;
        Vale.Kit.Add(TEXT("WyndLantern"),Lamp,Facing,V(1.46));
        Vale.Lights.Add(Lamp+Z*.46);
        // Keep the thwarts clear of the rippled water even on the steeper
        // upstream reach. Seat the clinker hull by its central waterline.
        V Boat=Deck+Out*(Bank>0.?5.83:5.36);
        Boat.Z=Survey::Water(Boat.X)+.046;
        Vale.Kit.Add(TEXT("ValeSkiff"),Boat,Facing);
        Vale.Blockers.Block(Boat-Z*.74,Out*.94,Along*1.57,1.19,Stone);
        for(double Side:{-1.,1.})
        {
            const V Pile=Deck+Out*3.36+Along*(Side*1.86);
            Vale.Blockers.Round(Pile-Z*12.,.196,12.71,Stone,Wall,8);
            Vale.Blockers.Block(Deck+Out*1.51+Along*(Side*1.86),Out*1.25,Along*.073,.96,Stone);
            Vale.Blockers.Block(Boat+Along*(Side*2.47)-Z*.74,Out*.49,Along*.96,1.36,Stone);
            // Tie off just above the water. The soft line sags between
            // the spliced end at the stem and the turns around the pile.
            const V Cleat=Boat+Along*(Side*3.61)+Z*(1.26+.11*Side);
            V Hitch=Pile;
            Hitch.Z=Boat.Z+1.32;
            for(int I=0;I<3;++I)
                Vale.Trim.Round(Hitch+Z*(I*.057-.057),.229,.044,FColor(137,114,79),Wood,12);
            V From=Cleat;
            for(int I=1;I<=8;++I)
            {
                const double T=I*.125;
                const V To=FMath::Lerp(Cleat,Hitch,T)-Z*(1.85*T*(1.-T));
                Vale.Trim.Rod(From,To,.031,.031,FColor(134,112,82),Wood,6);
                From=To;
            }
        }
    }

    // Old access to the sluice predates the ferry flight. A pair of dressed
    // stone returns carry iron ties and the ladder down to the old waterline.
    static void TideLadder(FVale& Vale)
    {
        const V A=WharfEdge(-159.,1.),B=WharfEdge(-148.,1.);
        const V Along=(B-A).GetSafeNormal2D(),Out=Along^Z;
        const V Edge=FMath::Lerp(A,B,.407);
        const double Fall=Edge.Z-Survey::Water(Edge.X);
        const V Head=Edge+Out*.559;
        for(double Side:{-1.,1.})
        {
            const V Spar=Head+Along*(Side*.337);
            Vale.Trim.Round(Spar-Z*(Fall+.18),.074,Fall+1.4,Bark,Wood,9);
            Vale.Trim.Round(Spar+Z*1.07,.084,.098,Iron,34,10);
            const V Pier=Edge+Along*(Side*.828)+Out*.189;
            for(int I=1;I<=13;++I)
            {
                const double Reach=I%2?.244:.192;
                Vale.Trim.Block(Pier-Z*(.62*I),Out*Reach,Along*(.45-Reach),.609,Stone,32);
            }
            Vale.Trim.Block(Pier,Out*.309,Along*.313,.206,FColor(145,138,133),32);
            Vale.Trim.Block(Pier+Z*.206,Out*.285,Along*.283,.941,Stone,32);
            Vale.Trim.Block(Pier+Z*1.147,Out*.354,Along*.342,.146,Stone,32);
        }
        for(double H=.848;H> -Fall;H-=.32)
            Vale.Trim.Rod(Head-Along*.374+Z*H,Head+Along*.374+Z*H,.038,.038,Bark,Wood,7);
        for(double H:{.48,-2.05,-4.51,-6.8})
            Vale.Trim.Block(Head+Z*H-Out*.176,Out*.22,Along*.621,.103,Iron,34);
        Vale.Blockers.Block(Edge+Out*.313-Z*Fall,Out*.31,Along*1.03,Fall+1.18,Stone);
        const V Lamp=Edge+Along*.828+Out*.189+Z*1.293;
        Vale.Kit.Add(TEXT("WyndLantern"),Lamp,Out.Rotation().Yaw,V(1.39));
        Vale.Lights.Add(Lamp+Out*.284+Z*.415);
    }

    // Short tongues of washed stone interrupt the straight retaining walls.
    // Register them before the river is built so they leave foam trails.
    static void Shoals(FVale& Vale)
    {
        struct FOutcrop {double North,East,Size;};
        const FOutcrop Heads[]={{-143.,6.4,2.12},{-132.,-3.8,1.7},{-112.,-8.3,2.8},
                                {-109.4,-5.64,1.1},{-87.,7.9,2.2},{-84.,6.3,1.16},
                                {-78.,-7.9,3.1},{-72.,-6.5,1.45}};
        FRandomStream Tide(4121);
        for(const auto& H:Heads)
        {
            for(int I=0;I<8;++I)
            {
                const double S=I ? H.Size*Tide.FRandRange(.21f,.57f) : H.Size;
                const double N=H.North-(I?H.Size*Tide.FRandRange(-.54f,1.88f):0.);
                const double E=Survey::Channel(N)+H.East+(I?H.Size*Tide.FRandRange(-.58f,.91f):0.);
                const V Root(N,E,Survey::Water(N)-.24*S);
                Vale.Kit.Add(I%3 ? TEXT("MossRockB"):TEXT("MossRockC"),Root,
                    Tide.FRandRange(-25.f,23.f),V(S,S*.74,S*(I?.56:.63)));
            }
        }
    }

    void FVale::Crossings()
    {
        for(bool High:{false,true})
        {
            const V Centre=High?V(120,10,76):V(-178,15,10);
            const double Width=High?3.1:4.,Coping=High?1.10:.83;
            Kit.Add(High?TEXT("ValeHighArch"):TEXT("ValeMarketBridge"),Centre);
            Floor.Box(Centre-Z*1.48,Width*2,74.2,1.48,Stone);
            for(double Side:{-1.,1.})
            {
                const V Edge=Centre+X*(Width*Side);
                // Follow the stone crest in ValeBridges.py. Only the actual
                // lamp standards and newels project above the parapet.
                Blockers.Box(Edge-Z*.16,High?.54:.606,74.,Coping+.16,Stone);
                for(double Along:{-3.,-1.,1.,3.})
                {
                    const V Lamp=Edge+Y*(Along*(High?9.25:11.72))+Z*Coping;
                    Kit.Add(TEXT("WyndLantern"),Lamp,0.,V(High?1.48:1.18));
                    Lights.Add(Lamp+Z*.35-X*Side*.47);
                    Blockers.Box(Lamp,.28,.28,High?.79:.63,Iron);
                }
                if(High)
                {
                    Blockers.Box(Centre+Y*(34.69*Side)-Z*65.1,6.42,4.62,13.86,Stone);
                    Blockers.Box(Centre+Y*(35.97*Side)-Z*51.6,5.46,2.12,50.5,Stone);
                }
                else
                {
                    // Keep the three archways open when wading under the
                    // market crossing, with solid piers and projecting prows.
                    const V Pier=Centre+Y*(Side*11.72);
                    Blockers.Box(Pier-Z*11.86,8.08,2.48,10.57,Stone);
                    Blockers.Box(Centre+Y*(Side*35.44)-Z*11.8,8.05,3.24,10.51,Stone);
                    for(double End:{-1.,1.})
                        Blockers.Box(Pier+X*(End*4.87)-Z*11.7,1.95,1.91,7.03,Stone);
                }
                // Leaves catch against the raised lip of the drains. Keep the
                // cartway clear and the growth restricted to the wet joints.
                for(double Bank:{-1.,1.})
                {
                    const V Toe=Edge+Y*(37.*Bank);
                    Newel(*this,Toe-Z*.04,High?1.18:.94,false);
                    for(double Span:{3.13,6.7,19.2,30.5})
                    {
                        const V P=Toe-Y*(Bank*Span)+Y*(.71*Side);
                        Kit.Add(TEXT("WyndLeaves"),P-X*Side*.89+Z*.016,Span*43.,V(.71));
                        if(Span<7.) Kit.Add(TEXT("WyndTuft"),P-X*Side*.27-Z*.03,Span*31.,V(.74));
                    }
                    const V Root=Toe-Y*(Bank*(High?3.2:5.7))+X*(Side*.245)+Z*(Coping-.04);
                    Kit.Add(TEXT("WyndIvy"),Root,Side<0.?180.:0.,V(1.1,1.64,High?2.23:1.41));
                    if(High)
                    {
                        // Flared wing walls continue into the first bend.
                        // Sheared basalt carries the springing into the gorge.
                        const V End=Toe+Y*(Bank*11.)+X*(5.26+Side*1.38)+Z*1.04;
                        WallRun(Toe,End,true);
                        const V Rock=Centre+X*Side*8.6+Y*Bank*32.;
                        Kit.Slope(Bank*Side>0.?TEXT("ValeCragA"):TEXT("ValeCragC"),
                            Rock-Z*25.,FRotator(4.,-Bank*83.,Side*6.),V(1.55,1.28,2.08));
                        Kit.Slope(TEXT("ValeCragB"),Rock-Y*(Bank*2.36)-Z*47.1,
                            FRotator(-9.,-Bank*94.,Side*8.),V(1.69,1.53,1.95));
                    }
                    else if(Side<0.)
                    {
                        // The first piles on the downstream side are broken
                        // short. Leave a clear reach under the middle arch.
                        for(double N:{-186.6,-190.3,-193.7})
                        {
                            const double E=Survey::Channel(N)+Bank*(Survey::Radius(N)-1.46);
                            Kit.Add(TEXT("ValeMooring"),V(N,E,Survey::Water(N)-.42),
                                -Bank*86.,V(.9,.9,N < -192. ? .6 : 1.12));
                        }
                    }
                }
            }
        }
        const V Mill(-139.9,-3.62,Survey::Water(-139.9)-.32);
        Kit.Add(TEXT("ValeMill"),Mill,128.);
        Kit.Add(TEXT("ValeLouver"),Mill,128.);
        const V F=FRotator(0.,128.,0.).Vector(),R=Z^F;
        Blockers.Block(Mill-F*5.-Z*3.,F*5.,R*7.,23.,Stone);
        Blockers.Block(Mill+F*2.48,F*2.5,R*4.55,9.5,Stone);
        Plots.Add({Mill-F*5.,F,7.,5.});
        Lights.Add(Mill+F*.6-R*5.7+Z*7.);
        FreightBay(*this,-120.5,1.);
        FreightBay(*this,-98.5,-1.);
        TideLadder(*this);
        Shoals(*this);
    }

    void FVale::Landmarks()
    {
        const V Keep=Survey::KeepGate();
        for(const TCHAR* Name:{TEXT("ValeKeep"),TEXT("ValeKeepWard"),TEXT("ValeKeepGate")})
            Kit.Add(Name,Keep,180.);
        // Separate gate cheeks and perimeter walls. A single sealed box
        // here would put an invisible wall across the passage at X=230.
        Blockers.Box(Keep+X*59.5-Z*16.,1.,77.,77.,Stone);
        GalleryFeet(Blockers,Keep+X*59.955,X,31.,10);
        GalleryFeet(Blockers,Keep+X*31.5+Y*38.5,Y,22.,7);
        Blockers.Box(Keep+X*4.+Z*7.98,1.,5.1,38.,Stone);
        Blockers.Box(Keep+X*10.12-Z*.24,1.06,4.6,.24,Stone);
        // The continuous flag slab bears on a recessed stone foundation.
        // The block beneath the projecting rock meets the undisturbed
        // ground below the cut, including when the watch is unloaded.
        const V Lip=Survey::Postern();
        Trim.Box(Lip-Y*6.18-Z*3.64,12.03,12.05,2.96,Stone,13);
        Blockers.Box(Lip-Y*6.18-Z*48.,12.03,12.05,47.27,Stone);
        // Catch the outer slope of the fan beneath the non-playable
        // shelf. Match ValeOssuary.soil at the centre of each strip.
        for(int I=0;I<17;++I)
        {
            const double D=12.5+I,Tail=FMath::Max(0.,D-23.);
            const double ZTop=-12.5-.243*(D-21.5)-.235*Tail*Tail
                +.193*FMath::Square(FMath::Max(17.2-D,0.));
            const double U=(D-20.625)/7.3;
            Blockers.Box(Lip-Y*D-Z*48.,2.*(9.28-2.2*U*U-.96*U),1.01,48.+ZTop,Stone);
        }
        const V Ramp(9.48,0.,-.17);
        Blockers.Box(Keep+X*.28-Z*.17,1.68,4.6,.34,Stone);
        const V L=Keep+X*1.12+Z*.17-Y*2.3,R=L+Y*4.6;
        Blockers.Quad(L,L+Ramp,R+Ramp,R,Stone);
        for(double Side:{-1.,1.})
        {
            Blockers.Box(Keep+X*5.+Y*(Side*7.08)-Z*6.,11.22,9.86,21.,Stone);
            Blockers.Round(Keep+X*4.73+Y*(Side*10.796)-Z*15.,3.813,42.,Stone,Wall,32);
            Blockers.Box(Keep+X*5.45+Y*(Side*25.25)-Z*8.,2.9,26.5,45.,Stone);
            GalleryFeet(Blockers,Keep+X*4.+Y*(Side*22.),-X,10.,3);
            // Match the open-backed arcs in ValeKeep.drum. A complete
            // cylinder would seal the tower doors on both inhabited floors.
            for(const double End:{10.72,55.})
            {
                const double Radius=End<20.?5.9:5.42;
                auto Arc=[&](double I)
                {
                    const double A=I*UE_TWO_PI/48.;
                    return V(End+Radius*FMath::Cos(A),Side*35.75+Radius*FMath::Sin(A),-22.);
                };
                for(int I=0;I<48;++I)
                {
                    const V Middle=Arc(I+.5);
                    if(FMath::Abs(Middle.Y)<37.7 && Middle.X>5.5 && Middle.X<59.5) continue;
                    const V A=Keep+Arc(I),B=Keep+Arc(I+1);
                    Blockers.Quad(A,B,B+Z*46.,A+Z*46.,Stone);
                }
            }
            // Leave an opening in the cliff curtain at dungeon level.
            // The round rooms have their own inner collision and doors.
            for(double End:{12.2,51.3})
                Blockers.Box(Keep+X*End+Y*(Side*38.5)-Z*20.,17.8,.6,41.,Stone);
            if(Side>0.)
                Blockers.Box(Keep+X*31.6+Y*38.5-Z*20.,22.,.6,41.,Stone);
            else
            {
                for(double End:{25.2,38.})
                    Blockers.Box(Keep+X*End-Y*38.5-Z*20.,8.8,.6,41.,Stone);
                Blockers.Box(Keep+X*31.6-Y*38.5-Z*4.2,4.1,.6,26.,Stone);
            }
            const V Post=Keep+Y*Side*5.8;
            Lights.Add(Post-X*1.24+Z*2.08);
            const V Socket=Post-X*.91;
            Kit.Add(TEXT("WyndPost"),Socket,0.,V(1.5,1.5,1.26));
            Kit.Add(TEXT("WyndLantern"),Socket+Z*1.57,0,V(2.));
            Blockers.Box(Socket,.73,.73,1.96,Stone);
            if(Side>0.) WallRun(Keep+Y*45.-X*5.,Keep+Y*45.+X*58.,true);
            else
            {
                WallRun(Keep-Y*45.-X*5.,Keep-Y*45.+X*9.,true);
                WallRun(Keep-Y*45.+X*9.,Keep-Y*39.+X*9.,true);
            }
        }
        // Forecourt, gate and the viable pack-road opening on the western flank.
        Forecourt(*this,Keep-X*10.+Z*.052,Keep+Z*.052);
        WallRun({207,-212,130},{221,-212,130},true);
        WallRun({207,-212,130},{207,-187,130},true);
        WallRun({214,-155,130},{212,-128,130},true);
        // Low service range in the angle of the curtain. The two doors
        // face the ward, well back from the last turn of the pack road.
        for(int I=0;I<2;++I)
        {
            const V Sill(217.7,-202.42+I*8.52,130.05);
            const V Scale(.94,.85,.68+I*.091);
            Kit.Add(I?TEXT("ValeHouseB"):TEXT("ValeHouseE"),Sill,0.,Scale);
            Kit.Add(I?TEXT("ValeFaceB"):TEXT("ValeFaceE"),Sill,0.,Scale);
            // The house mesh extends six local metres beneath the sill.
            // Seat a continuous, slightly projecting plinth in the bank so
            // erosion at the gable can never expose the bottom of the mesh.
            const V Mid=Sill-X*4.23;
            double Depth=6.;
            for(int U=-4;U<=4;++U)
            for(int W=-4;W<=4;++W)
            {
                const V P=Mid+V(U*1.08,W*1.07,0.);
                Depth=FMath::Max(Depth,Sill.Z-Understory::FloorAt(P.X,P.Y)+.85);
            }
            Trim.Box(Mid-X*.06-Z*Depth,8.56,8.46,Depth+.23,Stone,13);
            Trim.Box(Mid-X*.08+Z*.21,8.61,8.47,.085,Masonry::Trim,32);
            Blockers.Box(Mid-Z*Depth,8.46,8.5,Depth+Scale.Z*10.,Stone);
            Lights.Add(Sill+X*1.01+Y*2.12+Z*(2.43*Scale.Z));
            Pave(Sill,Sill+X*5.65,8.52);
            Kit.Add(TEXT("WyndIvy"),Sill+Y*3.28+X*.13+Z*(4.12*Scale.Z),0.,V(1.,1.24,1.51));
            Kit.Add(TEXT("WyndLeaves"),Sill+X*1.52-Y*2.19-Z*.012,74.*I,V(1.21));
        }
        ServiceClose(*this);
        WardSteps(*this);
        // Delivery from the pack road pulled tight against the stores.
        // The shafts point toward the gate, clear of the processional axis.
        const V Cart(227.24,-190.64,130.);
        const V Pull=V(.14,1.,0.).GetSafeNormal(),Across=Z^Pull;
        Kit.Add(TEXT("ValeCart"),Cart,Pull.Rotation().Yaw,V(.91));
        Blockers.Block(Cart-Pull*.91,Pull*1.01,Across*.83,1.42,Bark);
        Blockers.Block(Cart+Pull*1.03,Pull*.89,Across*.37,.56,Bark);
        Kit.Add(TEXT("ValeCooper"),{228.59,-193.75,130.},177.,V(.93));
        Blockers.Box({228.59,-193.75,130.},1.13,1.62,1.03,Bark);
        Kit.Add(TEXT("WyndIvy"),{229.64,-190.63,131.06},180.,V(1.46,2.34,.81));
        FRandomStream Stores(9217);
        for(int I=0;I<25;++I)
        {
            const V P(Stores.FRandRange(228.21f,229.32f),Stores.FRandRange(-198.5f,-182.73f),0.);
            PlantAt(*this,I%3?TEXT("WyndTuft"):TEXT("ValeSward"),P,I*68.,V(.73+.17*(I%4)));
        }
        Kit.Add(TEXT("InnStores"),V(217.94,-202.82,130.044),0.,V(.92,.75,.84));
        Blockers.Box({218.48,-204.35,130.},.65,3.99,.82,Stone);
        // Only the eastern curtain continues beyond the front towers.
        for(int I=0;I<9;++I)
        {
            const V P=Keep+X*(15.7+I*4.04)+Y*44.7;
            if(I%3!=1) Kit.Add(TEXT("WyndIvy"),P+Z*.84,-90.,V(.92,1.72,.74));
            Kit.Add(I%2?TEXT("FernA"):TEXT("FernD"),P-Y*.41-Z*.097,I*53.,V(.71+.13*(I%4)));
            if(I%3==0) Kit.Add(TEXT("MossRockC"),P-Y*.73-Z*.12,I*143.,V(.5,.37,.38));
        }
        // Outer ward at the last hairpin. A deep masonry revetment follows
        // the bank, with a half-round lookout over the lower approach.
        const V Elbow(189.,-193.,127.85),Turn(199.,-177.,127.85);
        const V Heel(190.,-205.,127.85),Tip(201.,-168.,127.85);
        WallRun(Heel,Elbow,true);
        WallRun(Elbow,Turn,true);
        WallRun(Turn,Tip,true);
        for(const V& P:{Heel,Elbow,FMath::Lerp(Elbow,Turn,.49),Turn,Tip}) Buttress(*this,P);
        const V Watch(189.,-197.,125.);
        WatchTower(*this,Watch,161.,V(.9,.9,.85));
        for(int I=0;I<5;++I)
        {
            const V P=FMath::Lerp(Elbow,Turn,.035+.2*I);
            Kit.Add(TEXT("WyndIvy"),P+V(-.24,.15,.83),148.,V(1.56,2.27,2.9-.37*I));
            if(I%2==0)
            {
                Kit.Add(TEXT("WyndLantern"),P+Z*.9,150.,V(1.4));
                Lights.Add(P+V(-.55,.36,1.44));
                Blockers.Box(P+Z*.91,.30,.30,.75,Iron);
            }
        }
        // Bedded stone shows through the steep bank on the outside of the turn.
        Kit.Slope(TEXT("ValeCragA"),{188.8,-189.5,118.7},FRotator(9.,151.,-8.),V(.56,.52,.71));
        Kit.Slope(TEXT("ValeCragC"),{191.7,-184.7,118.1},FRotator(-6.,136.,12.),V(.74,.58,.83));
        Kit.Slope(TEXT("ValeCragB"),{193.2,-178.7,116.6},FRotator(12.,158.,-9.),V(.87,.72,.89));
        FRandomStream Scree(385);
        for(int I=0;I<46;++I)
        {
            const double S=I/45.,N=185.95+S*7.3+Scree.FRandRange(-.65f,.86f),E=-192.+S*15.;
            const V Base(N,E,Understory::FloorAt(N,E));
            if(Survey::RoadDistance(N,E)<.9) continue;
            if(I%3==0)
            {
                const double Size=Scree.FRandRange(.72f,1.85f);
                Kit.Add(I%2?TEXT("MossRockA"):TEXT("MossRockC"),Base-Z*.32*Size,I*79.,V(Size));
            }
            else Kit.Add(I%2?TEXT("FernC"):TEXT("FernB"),Base-Z*.085,I*73.,V(Scree.FRandRange(.85f,1.55f)));
        }
        CrownStair(*this);

        Processional(*this);
        const V Door=Orra::West();
        AisleGardens(*this,Door);
        for(const TCHAR* Name:{TEXT("ValeOrraNave"),TEXT("ValeOrraAisles"),TEXT("ValeOrraWest"),
                                TEXT("ValeOrraBell"),TEXT("ValeOrraSpires"),TEXT("ValeOrraCross"),
                                TEXT("ValeFaceOrra")})
            Kit.Add(Name,Door,-90.);
        ChurchShell(*this,Door);
        for(double Side:{-1.,1.})
        {
            for(double J:{6.,10.,18.,23.}) Blockers.Box(Door+X*(Side*J)-Y*1.4,2.,3.,37.,Stone);
            for(double Along=20.;Along<78.;Along+=7.5)
            {
                if(Along>45. && Along<65.) continue;
                Blockers.Box(Door+X*Side*22.+Y*Along-Z*3.,8.,1.5,25.,Stone);
            }
            Lights.Add(Door+X*Side*7.22-Y*2.6+Z*4.38);
        }
        Floor.Quad(Door-X*6.15-Y*6.5,Door+X*6.15-Y*6.5,Door+X*6.15-Y*2.6+Z*1.35,Door-X*6.15-Y*2.6+Z*1.35,Stone);
        Forecourt(*this,Door-Y*10.5+Z*.052,Door-Y*3.+Z*.052);
        // Two runs of tracery frame the west door. Leave the south lane
        // and the fork to the cliff path clear of the enclosed courts.
        for(double Side:{-1.,1.})
        {
            const V Entry(123.+Side*6.,112.,81.17),Corner(Entry.X,124.,81.86);
            const V Wing=Corner+X*Side*(Side>0?23.:16.);
            WallRun(Entry,Corner,true);
            WallRun(Corner,Wing,true);
            Handrail(*this,Entry,Corner,.86);
            for(const V& Pier:{Entry,Corner,Wing})
            {
                Kit.Add(TEXT("WyndLantern"),Pier+Z*.91,-90.,V(1.72));
                Lights.Add(Pier+Z*1.46);
                Blockers.Box(Pier+Z*.91,.32,.32,.91,Iron);
            }
            for(int I=0;I<11;++I)
            {
                const V P=FMath::Lerp(Corner,Wing,(I+.5)/11.);
                if(I%3!=2) Kit.Add(TEXT("WyndIvy"),P-Y*.27+Z*.85,-90.,V(.85,1.15,.86+.25*(I%4)));
                const V Q=P-Y*(.7+.26*(I%3));
                Kit.Add(I%2?TEXT("FernA"):TEXT("FernB"),V(Q.X,Q.Y,Understory::FloorAt(Q.X,Q.Y)-.06),I*147.,V(.91));
            }
        }
        const V Yard(146.,258.,82.);
        Kit.Add(TEXT("ValeYard"),Yard);
        for(double Side:{-1.,1.})
            Blockers.Box(Yard+X*Side*21.5-Z*.25,.6,33.,2.,Stone);
        Blockers.Box(Yard+Y*16.5-Z*.25,43.,.6,2.,Stone);
        Blockers.Box(Yard-Y*16.5+X*4.-Z*.25,35.,.6,2.,Stone);
        Blockers.Box(Yard-Y*16.5-X*19.5-Z*.25,4.,.6,2.,Stone);
        Burials(*this,Yard);
        Plots.Add({Yard,X,17.,22.});
        // Enclosed kirkyard and clipped cloister wall, open toward Fir Wood.
        WallRun({159.,148.,82.},{159.,236.,82.},true);
        WallRun({159.,236.,82.},{137.,236.,82.},true);
        WallRun({124.,236.,82.},{99.,236.,82.},true);
        Pave({130.5,234.,82.052},{130.5,241.,82.052},3.62);
        WallRun({87.,151.,82.},{87.,186.,82.},true);
        // A narrow processional walk skirts the flying buttresses. Leave
        // the transept its full projection and return behind the apse.
        Pave({145.4,133.775,82.052},{157.775,133.775,82.052},3.55);
        Pave({156.,135.55,82.052},{156.,231.5,82.052},3.55);
        Pave({128.69,232.75,82.052},{157.775,232.75,82.052},2.5);
        for(int I=0;I<=12;++I)
        {
            const V P(159.,149.+I*7.,81.98);
            Newel(*this,P,1.22,I%4==0);
            if(I%3!=1) Kit.Add(TEXT("WyndIvy"),P-X*.27+Y*1.7+Z*.9,180.,V(1.4,1.8,.68));
            Kit.Add(I%2?TEXT("FernB"):TEXT("FernD"),P-X*.59+Y*1.55-Z*.084,I*37.,V(.89+.12*(I%4)));
            Kit.Add(TEXT("WyndLeaves"),P-X*1.77+Z*.05,33.*I,V(1.08));
        }
        // The lee of the kirkyard wall stays damp. Clusters taper off at
        // the gate and leave a clear path between the older grave markers.
        FRandomStream YardWall(18634);
        for(int I=0;I<18;++I)
        {
            const V P=Yard+X*YardWall.FRandRange(-18.9f,19.f)+Y*YardWall.FRandRange(14.34f,15.7f);
            PlantAt(*this,I%2?TEXT("FernA"):TEXT("FernC"),P,I*137.,V(.71+.13*(I%5)));
            if(I%4==1) Kit.Add(TEXT("MossRockC"),P+Y*.32-Z*.18,I*31.,V(.53,.41,.37));
        }
    }
}
