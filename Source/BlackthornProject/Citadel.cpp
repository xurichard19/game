#include "Masonry.h"

namespace Masonry
{
    namespace HighWard
    {
        constexpr int Ashlar = 13, Coping = 14, Rock = 12;
        constexpr double Turn = 2. * UE_DOUBLE_PI;
        const FColor Granite(134,134,128), Cornice(154,152,144), Recess(29,29,33),
                     Lead(56,61,63), BlackSlate(45,52,59), Metal(44,44,42),
                     Dripstone(110,112,106), Verdigris(63,77,73);

        V Spoke(double Fraction)
        {
            return X*FMath::Cos(Turn*Fraction) + Y*FMath::Sin(Turn*Fraction);
        }

        struct Builder
        {
            Batch &Solid, &Detail, &Glow;
            FRandomStream Random{4181};
            FRandomStream Growth{867};

            // One lancet is shared by the drum, the clerestory and the tower galleries.
            // Form the hood and intrados from the same pair of circular arcs as the glass.
            void Light(V P, V Normal, double Half, double Height, bool Lit, bool Exposed=false)
            {
                V Tangent = Z ^ Normal;
                V L = Tangent*Half;
                V B = P + Normal*.042;
                double Rise = Half*1.52;
                V Spring = B + Z*(Height-Rise);
                V Depth = Normal*(.083+.16*Half);
                V Width = Tangent*(.055+.15*Half);
                int Finish = Exposed ? Coping : Carved;
                FColor Jamb=Exposed ? Dripstone : Granite;
                FColor Hood=Exposed ? Dripstone : Cornice;
                Batch& Pane = Lit ? Glow : Detail;
                FColor Tint = Lit ? (P.Z>88. && !Exposed ? FColor(202,139,72) : FColor(148,102,57)) : Recess;
                Pane.Quad(B-L,B+L,Spring+L,Spring-L,Tint,Wood);
                Detail.Block(P+Depth*.5-Z*.14,Depth*1.24,L+Width*1.7,.16,Hood,Coping);
                for(double Side : {-1.,1.})
                {
                    V A = Spring+L*Side;
                    V Outer = A+Depth+Width*Side;
                    Detail.Block(B+(L+Width*.5)*Side+Depth*.37,Depth*.63,Width*.5,
                                 Height-Rise,Jamb,Finish);
                    double Radius = (Rise*Rise+Half*Half)/(2.*Half);
                    double Angle = FMath::Atan2(Rise,Radius-Half);
                    for(int I=1;I<=5;I++)
                    {
                        double Theta = I*.2*Angle;
                        double Offset = Half+Radius*(FMath::Cos(Theta)-1.);
                        V Q = Spring+Tangent*Side*Offset+Z*Radius*FMath::Sin(Theta);
                        V Upper = Q+Depth+Width*Side*(Offset/Half)+Z*Width.Size()*(I*.2);
                        Pane.Triangle(Spring,A,Q,Tint,Wood);
                        Detail.Quad(A,Q,Q+Depth,A+Depth,Lead,Coping);
                        Detail.Quad(A+Depth,Q+Depth,Upper,Outer,Hood,Finish);
                        Detail.Quad(Outer,Upper,Upper-Depth,Outer-Depth,Jamb,Finish);
                        A=Q;
                        Outer=Upper;
                    }
                }
                if(Half>.64)
                {
                    Detail.Block(B+Depth*.53,Depth*.47,Tangent*.077,Height-.18,Granite,Carved);
                    for(double T : {.31,.64})
                        Detail.Block(B+Z*(Height-Rise)*T+Depth*.47,Depth*.29,L,.094,Metal,Wood);
                }
            }

            // The wrought ends turn up above each arm. Scale these with the spire
            // so the upper silhouette still reads against the lighter valley fog.
            void Finial(V P, double Height, bool Ornate, int Arms)
            {
                double R = Height*.024;
                Detail.Rod(P,P+Z*Height,R*1.23,R*.25,Metal,Wood,7);
                V Axis = Spoke(-.043);
                int Count = Ornate ? Arms : 1;
                for(int I=0;I<Count;I++)
                {
                    V Centre = P+Z*Height*(.69-.238*I);
                    V End = Axis*Height*(.148+.032*I);
                    Detail.Rod(Centre-End,Centre+End,.71*R,.71*R,Metal,Wood,5);
                    Detail.Rod(Centre-Z*R*1.8,Centre+Z*R*1.6,R*1.72,R*1.2,Lead,Carved,6);
                    for(double Side : {-1.,1.})
                    {
                        V Tip = Centre+End*Side;
                        Detail.Rod(Tip-Z*R,Tip+Z*R*2.27,R*.82,0.,Metal,Wood,5);
                        if(Ornate)
                        {
                            V Knuckle=Centre+Side*End*.54+Z*R*1.82;
                            Detail.Rod(Tip,Knuckle,R*.59,R*.83,Metal,Wood,5);
                            Detail.Rod(Knuckle,Centre+Z*R*.9,R*.83,R*.46,Metal,Wood,5);
                            Detail.Rod(Tip,Tip+Side*End*.15-Z*R*1.4,R*.89,0.,Metal,Wood,5);
                        }
                    }
                }
                Detail.Rod(P+Z*Height*.83,P+Z*Height*.91,R*.65,R*1.36,Metal,Wood,6);
                Detail.Rod(P+Z*Height*.91,P+Z*Height,R*1.36,0.,Metal,Wood,6);
            }

            // A bell cast at the eaves, concave swept slate, then the lead cap.
            // Individual raised hips follow every change of pitch.
            void Spire(V Eaves, double R, double Height, int Sides, bool Crockets, bool Ornate, int Arms=3)
            {
                double H = Height*(Ornate?.802:.86);
                constexpr double Levels[] = {0.,.023,.065,.148,.29,.54,.83,1.};
                constexpr double Radii[] = {1.,.985,.855,.708,.552,.337,.133,.045};
                V Last=Eaves;
                for(int I=1;I<8;I++)
                {
                    V Next = Eaves+Z*Levels[I]*H;
                    double A = R*Radii[I-1], B = R*Radii[I];
                    Detail.Rod(Last,Next,A,B,I==1?Lead:BlackSlate,I==1?Coping:Roof,Sides);
                    if(Ornate && (I==2 || I==4 || I==6))
                    {
                        double Lip=R*(I==2?.032:.017);
                        Detail.Rod(Next-Z*Lip,Next,B+Lip,B+Lip,Verdigris,Wood,Sides);
                        Detail.Rod(Next,Next+Z*Lip,B+Lip,B*.99,Lead,Wood,Sides);
                    }
                    if(Ornate && I>1)
                        for(int J=0;J<8;J++)
                        {
                            V U=Spoke(J/8.);
                            Detail.Rod(Last+U*A,Next+U*B,.016*R,.013*R,Lead,Wood,4);
                        }
                    Last=Next;
                }
                Detail.Rod(Eaves-Z*.071*R,Eaves,R*.81,R,Lead,Coping,Sides);
                if(Crockets)
                {
                    // Iron leaves climb the seams, diminishing in size toward the lantern.
                    for(int I=0;I<12;I++)
                    {
                        double T = .216+I*.063;
                        int J=1;
                        while(J<7 && Levels[J]<T) ++J;
                        double U=(T-Levels[J-1])/(Levels[J]-Levels[J-1]);
                        double Width=R*FMath::Lerp(Radii[J-1],Radii[J],U);
                        for(int K=0;K<8;K++)
                        {
                            V Out=Spoke(K/8.);
                            V Base=Eaves+Z*H*T+Out*(Width*.96);
                            double Size=R*(.125-.047*T);
                            V Joint=Base+Out*.98*Size+Z*.36*Size;
                            Detail.Rod(Base,Joint,Size*.39,Size*.29,Lead,Wood,4);
                            Detail.Rod(Joint,Joint+(Z*1.04-Out*.26)*Size,Size*.39,0.,Lead,Wood,4);
                        }
                    }
                }
                Detail.Rod(Last-Z*(H*.032),Last+Z*(H*.024),R*.084,R*.052,Lead,Wood,8);
                Finial(Last,Height-H,Ornate,Arms);
            }

            void Pinnacle(V Base, double R, double Height)
            {
                Detail.Rod(Base,Base+Z*Height*.37,R*.87,R*.87,Granite,Ashlar,8);
                Detail.Rod(Base+Z*Height*.352,Base+Z*Height*.385,R,R,Cornice,Coping,8);
                Detail.Rod(Base+Z*Height*.385,Base+Z*Height*.95,R*.94,R*.057,Lead,Roof,8);
                Detail.Rod(Base+Z*Height*.90,Base+Z*Height,R*.122,0.,Metal,Wood,5);
            }

            // Shoots follow water draining from a projecting stone. Alternate
            // folded leaves along the stem, thinning toward the tip.
            void Ivy(V Root, V Out, double Length)
            {
                V Side=Z^Out;
                for(int I=-1;I<=1;I++)
                {
                    V P=Root+Side*(I*.11);
                    int Count=FMath::RoundToInt(Length*Growth.FRandRange(4.f,8.f));
                    for(int J=0;J<Count;J++)
                    {
                        V Q=P+Side*Growth.FRandRange(-.09f,.09f)-Z*.14;
                        Detail.Rod(P,Q,.021,.016,Bark,Wood,3);
                        double Size=Growth.FRandRange(.105f,.22f)*(1.-.52*J/Count);
                        double Sign=((J+I)%2==0)?1.:-1.;
                        V Point=P+(Side*Sign+Out*.63-Z*.92)*Size;
                        V Fold=(P+Point)*.5+Out*(Size*.27);
                        V Wing=(Side*Sign+Z)*(.62*Size);
                        int Tone=Growth.RandRange(38,65);
                        FColor Leaf(Tone-15,Tone,Tone-22);
                        Detail.Quad(P,Fold-Wing,Point,Fold,Leaf,Organic);
                        Detail.Quad(P,Fold,Point,Fold+Wing,Leaf,Organic);
                        P=Q;
                    }
                }
            }

            // Only the outside of the stair's retaining wall meets this mesh.
            // Taper the entire buttress into the cliff at either end of the ridge.
            void Outcrop()
            {
                constexpr int Rows = 88, Columns = 13;
                V Previous[Columns+1];
                for(int I=0;I<=Rows;I++)
                {
                    double East = -90.+2.*I;
                    double Envelope=FMath::Min(1.,FMath::Min(I,Rows-I)*.056);
                    double Width=Envelope*(14.+8.3*FMath::Exp(-FMath::Square((East-30.)/14.))
                                          +4.8*FMath::Exp(-FMath::Square((East+41.)/17.))
                                          +1.7*FMath::Sin(.29*East)+1.2*FMath::Sin(.98*East));
                    V Row[Columns+1];
                    for(int J=0;J<=Columns;J++)
                    {
                        double T=J/double(Columns);
                        double Distance=Width*(1.-FMath::Pow(1.-T,2.2));
                        double H=134.4-(105.-East)*7./12.-1.22;
                        double Fall=Distance*(.42+Distance*.015);
                        double Lower=FMath::Pow(T,6.);
                        double Height=FMath::Lerp(H-Fall,-22.,Lower);
                        double Edge=FMath::Min(1.,Distance*.3);
                        V Jitter=V(Random.FRandRange(-.75f,.75f),Random.FRandRange(-.46f,.46f),
                                   Random.FRandRange(-1.27f,.72f))*Edge;
                        Row[J]=V(148.49-Distance,East,Height)+Jitter;
                        if(I && J)
                        {
                            V A=Previous[J-1], B=Row[J-1], C=Row[J], E=Previous[J];
                            int Tone=Random.RandRange(84,105);
                            FColor Face(Tone,Tone+1,Tone-6);
                            Solid.Triangle(A,B,C,Face,Rock);
                            Solid.Triangle(A,C,E,Face,Rock);
                            if(J>=3 && J<=9 && C.X>123. && C.X<145. && C.Z>5. && Growth.FRand()<.47f)
                            {
                                // Ledges of fractured bedrock with smaller broken caps.
                                double R=Growth.FRandRange(.48f,1.52f);
                                V Crown=C+V(-.39,.18,.36)*R;
                                V Tip=Crown+V(.38,-.14,.75)*R;
                                Detail.Rod(C-Z*R*1.7,Crown,R*.62,R,Face,Rock,6);
                                Detail.Rod(Crown,Tip,R,R*.59,Face,Rock,6);
                                Detail.Rod(Tip,Tip+Z*.28*R,R*.59,0.,FColor(77,86,63),Rock,6);
                                if(Growth.FRand()<.32f) Ivy(Crown-X*(R*.97),-X,R*1.92);
                            }
                        }
                    }
                    for(int J=0;J<=Columns;J++) Previous[J]=Row[J];
                }
            }

            // Each satellite has a broad battered foot, a plain shaft, a cantilevered
            // gallery and a leaded roof. Connect the shaft to the ridge below the walk.
            void Satellite(V Tip, double R, double H, bool Primary, bool Crockets=false, int Arms=3)
            {
                V Eaves=Tip-Z*H;
                V Floor=Eaves-Z*R*1.83;
                V Root(Tip.X,Tip.Y,-21.);
                V Shoulder=Floor-Z*R*2.46;
                int Sides=Primary?24:16;
                Solid.Rod(Root,Shoulder,R*1.42,R*.906,Granite,Ashlar,Sides);
                Solid.Round(Shoulder,.906*R,(Floor-Shoulder).Z,Granite,Ashlar,Sides);
                Detail.Rod(Floor-Z*.29*R,Floor,.90*R,1.068*R,Granite,Carved,Sides);
                Detail.Rod(Floor,Floor+Z*.115*R,R*1.068,R*1.072,Cornice,Coping,Sides);
                Detail.Rod(Floor+Z*.115*R,Floor+Z*.166*R,1.072*R,R,Lead,Coping,Sides);
                Detail.Rod(Floor+Z*.166*R,Eaves,R,R,Granite,Ashlar,Sides);
                Detail.Rod(Eaves-Z*.24*R,Eaves-Z*.117*R,R,1.126*R,Dripstone,Coping,Sides);
                Detail.Rod(Eaves-Z*.117*R,Eaves,1.126*R,1.148*R,Granite,Coping,Sides);

                // Interrupt the cylinder with narrow projecting ribs and an alternating
                // rhythm of slit windows and shadow under the corbel table.
                for(int I=0;I<8;I++)
                {
                    V Out=Spoke(I/8.);
                    V Side=Z^Out;
                    if(Primary || I%2==0)
                        Light(Floor+Z*R*.412+Out*R,Out,R*.166,R*.93,false,true);
                    double Length=FMath::Min(Floor.Z+12.,R*8.28);
                    V Rib=Spoke((I+.5)/8.);
                    Detail.Block(Floor+Rib*(.90*R)-Z*Length,Rib*(.117*R),(Z^Rib)*(.094*R),
                                 Length-.094*R,Granite,Ashlar);
                    Detail.Block(Floor+Rib*R-Z*(.28*R),Rib*(.12*R),(Z^Rib)*(.12*R),
                                 .315*R,Cornice,Coping);
                    Detail.Block(Eaves+Rib*R-Z*(.365*R),Rib*(.112*R),(Z^Rib)*(.094*R),
                                 .197*R,Dripstone,Coping);
                    if(Primary)
                    {
                        V Spout=Eaves+Rib*(R*1.08)-Z*(R*.206);
                        V Mouth=Spout+Rib*(R*.262)-Z*.061;
                        Detail.Rod(Spout,Mouth,.125,.079,Dripstone,Coping,6);
                        Detail.Rod(Mouth+Z*.062,Mouth-Z*.16,.112,.143,Lead,Coping,6);
                        if(Growth.FRand()<.52f) Ivy(Spout,Rib,Growth.FRandRange(.98f,2.33f));
                        if(I%3==0) Ivy(Floor+Out*(R*1.065),Out,R*1.22);
                        for(int K=0;K<=2;K++)
                        {
                            V Bay=Floor+Out*.906*R-Z*R*(1.78+K*2.13);
                            if(K>0) Bay+=Out*(R*.032*(K+1));
                            Light(Bay,Out,.089*R,R*1.06,K==1 && I%4==0,true);
                        }
                        for(double Sign : {-1.,1.})
                        {
                            V Post=Floor+Out*(.94*R)+Side*(.291*R*Sign)+Z*(.11*R);
                            Detail.Rod(Post,Post+Z*(1.524*R),R*.039,R*.039,Dripstone,Coping,6);
                        }
                    }
                }
                Spire(Eaves,1.286*R,H,Sides,Crockets,Primary,Arms);
                double Span=148.49-Tip.X;
                double Top=FMath::Min(Floor.Z-1.84*R,134.4-(105.-Tip.Y)*7./12.-4.);
                V Foot=Root+X*(Span*.5);
                Solid.Box(Foot,Span,R*1.24,Top-Root.Z,Granite,Ashlar);
                Detail.Box(Foot+Z*(Top-Root.Z),Span,R*1.44,.36,Cornice,Coping);
            }

            void OuterWard()
            {
                Outcrop();
                Satellite(V(136.,49.,121.),2.37,16.52,true);
                Satellite(V(124.9,30.,107.),2.31,17.08,true,true);
                Satellite(V(138.5,27.,111.),2.57,17.51,true,false,2);
                Satellite(V(125.4,46.6,83.2),1.38,10.44,false);
                Satellite(V(128.5,54.7,77.),1.17,8.8,false);
                Satellite(V(132.,-40.,70.6),2.52,18.6,true);
                Satellite(V(140.1,-21.,79.2),1.87,14.9,false);
                Satellite(V(141.,-72.,53.),2.21,14.6,true,true);
                Satellite(V(140.,-7.,120.),3.45,25.1,false);
                Satellite(V(140.,14.,104.),2.13,16.3,false);
                Satellite(V(137.,69.,146.),4.38,28.6,true);
                Satellite(V(136.,84.,137.),2.36,16.2,false);
            }

            // A narrow flying arch connects each outer pier to the nave. The soffit
            // is curved, the water table falls straight down toward the pinnacle.
            void Flyer(V End, V Out, double Span, double Rise)
            {
                V Side = (Z^Out)*.69;
                V A=End-Z*2.23, B=End;
                for(int I=1;I<=9;I++)
                {
                    double T=I/9.;
                    V C=End+Out*(Span*T)-Z*(2.23+Rise*(1.-FMath::Sqrt(1.-T*T)));
                    V E=End+Out*(Span*T)-Z*(Rise*.65*T);
                    Detail.Quad(A-Side,C-Side,E-Side,B-Side,Granite,Ashlar);
                    Detail.Quad(A+Side,B+Side,E+Side,C+Side,Granite,Ashlar);
                    Detail.Quad(A-Side,A+Side,C+Side,C-Side,Granite,Carved);
                    Detail.Quad(B-Side,E-Side,E+Side,B+Side,Cornice,Coping);
                    A=C;
                    B=E;
                }
                V Tip=End+Out*Span-Z*(Rise*.65);
                for(double Sign : {-1.,1.})
                {
                    Detail.Rod(End+Side*Sign,Tip+Side*Sign,.16,.16,Cornice,Coping,6);
                    Detail.Rod(End+Side*Sign-Z*.52,Tip+Side*Sign-Z*.52,.115,.115,Lead,Coping,5);
                }
            }

            // Storeys and flying buttresses share a single bay grid, with a lower
            // aisle along each flank. The roof ridge runs east to west.
            void Nave(V Eaves, double Width, double Length, int Bays, bool Great)
            {
                double H=Eaves.Z, Half=Width*.5, Pitch=Length/Bays;
                double Span=Great?12.:7.5;
                V Base=Eaves-Z*(H+9.);
                Solid.Box(Base,Width,Length,H+9.,Granite,Ashlar);
                Solid.Box(Base,Width+Span*1.3,Length-.48,H-19.,Granite,Ashlar);
                Detail.Box(Eaves-Z*.88,Width+1.,Length+1.,.93,Cornice,Coping);
                V Edge=X*(Half+.69), Run=Y*(Length*.5+.5);
                V Ridge=Eaves+Z*Half*1.33;
                for(double Sign : {-1.,1.})
                {
                    V Out=X*Sign;
                    V Slope=Eaves+Edge*Sign;
                    V LeanTop=Eaves+Out*(Half-.1)-Z*23.7;
                    V Lean=Eaves+Out*(Half+.65*Span+.38)-Z*27.91;
                    Detail.Quad(Slope-Run,Slope+Run,Ridge+Run,Ridge-Run,BlackSlate,Roof);
                    Detail.Quad(Lean-Run,Lean+Run,LeanTop+Run,LeanTop-Run,BlackSlate,Roof);
                    Detail.Rod(Lean-Run,Lean+Run,.18,.18,Lead,Coping,7);
                    Detail.Rod(Slope-Run,Slope+Run,.24,.24,Lead,Coping,7);
                    for(double End : {-1.,1.})
                        Detail.Triangle(Lean+Run*End,LeanTop+Run*End,LeanTop+Run*End-Z*4.21,Granite,Ashlar);
                    for(int I=0;I<=Bays;I++)
                    {
                        V Wall=Eaves+Out*Half+Y*(Pitch*I-Length*.5);
                        V Pier=Wall+Out*Span;
                        double Cap=Great?14.6:12.8;
                        Detail.Box(Pier-Z*(H+6.),3.14,2.45,H+6.-Cap,Granite,Ashlar);
                        Detail.Box(Pier-Z*Cap,3.57,2.8,.74,Cornice,Coping);
                        for(double Distance : {2.3,9.7,24.9})
                            Detail.Box(Pier-Z*(Distance+Cap),3.45,2.62,.47,Cornice,Carved);
                        Detail.Box(Wall-Z*26.3,1.61,2.15,26.36,Granite,Ashlar);
                        Pinnacle(Pier-Z*(Cap-.61),1.46,(I%3==0?16.2:12.4));
                        Flyer(Wall-Z*6.45,Out,Span,15.1);
                        if(I%2==0) Pinnacle(Wall,.89,8.);
                        if(I==Bays) break;
                        V Bay=Wall+Y*Pitch*.5;
                        bool Lit=Random.FRand() < .28f;
                        for(double Side : {-1.,1.})
                            Light(Bay+Y*Side*1.42-Z*20.26,Out,1.052,16.35,Lit);
                        Light(Bay+Out*(.65*Span)-Z*40.,Out,1.3,8.62,Random.FRand()<.23f);
                    }
                    V Gable=Eaves+Run*Sign;
                    Detail.Triangle(Gable-Edge,Gable+Edge,Ridge+Run*Sign,Granite,Ashlar);
                    Detail.Rod(Gable-Edge,Ridge+Run*Sign,.31,.31,Cornice,Coping,8);
                    Detail.Rod(Gable+Edge,Ridge+Run*Sign,.31,.31,Cornice,Coping,8);
                    Pinnacle(Ridge+Run*Sign-Z*.66,.76,7.8);
                    for(int I=-2;I<=2;I++)
                    {
                        double Size=Half*.25;
                        V Window=Eaves+Y*(Length*.5*Sign)+X*(I*Size);
                        Light(Window-Z*20.,Y*Sign,Size*.37,23.-2.34*FMath::Abs(I),I==1);
                        Light(Window-Z*37.,Y*Sign,Size*.31,11.56,I==-2);
                    }
                }
                Detail.Rod(Ridge-Run,Ridge+Run,.35,.35,Lead,Coping,8);
            }

            // The stone screen is open on both sides. Each bay consists of two
            // splayed half-arches cut to a three-lobed profile.
            void Tracery(V Base, V Along, V Out, double Pitch, FColor Stonework)
            {
                constexpr double U[]={.377,.377,.35,.29,.216,.25,.229,.16,.08,0.};
                constexpr double H[]={.11,.426,.487,.531,.558,.585,.65,.705,.742,.778};
                V Depth=Out*.075;
                for(double S : {-1.,1.})
                {
                    V W=Along*S*Pitch;
                    V P=Base+W*U[0]+Z*H[0];
                    V Edge=Base+W*.5+Z*H[0];
                    for(int K=1;K<10;K++)
                    {
                        V Q=Base+W*U[K]+Z*H[K];
                        V End=Base+W*.5+Z*H[K];
                        Detail.Quad(P-Depth,Q-Depth,Q+Depth,P+Depth,Dripstone,Coping);
                        for(double Face : {-1.,1.})
                        {
                            V D=Depth*Face;
                            V Bevel=(W*.041+Z*.017)+Out*Face*.022;
                            Detail.Quad(P+D,Q+D,Q+D+Bevel,P+D+Bevel,Stonework,Coping);
                            Detail.Quad(P+D+Bevel,Q+D+Bevel,End+D+Out*Face*.022,
                                        Edge+D+Out*Face*.022,Stonework,Coping);
                        }
                        P=Q;
                        Edge=End;
                    }
                }
            }

            void Newel(V P, V Along, V Out, bool Tall)
            {
                Detail.Block(P,Along*.248,Out*.248,.188,Cornice,Coping);
                Detail.Block(P+Z*.183,Along*.175,Out*.175,.75,Dripstone,Ashlar);
                for(double S : {-1.,1.})
                    for(double T : {-1.,1.})
                    {
                        V Shaft=P+(Along*S+Out*T)*.149+Z*.189;
                        Detail.Rod(Shaft,Shaft+Z*.723,.048,.043,Cornice,Coping,8);
                        for(double D : {.019,.633})
                            Detail.Rod(Shaft+Z*D,Shaft+Z*(D+.055),.061,.063,Granite,Coping,8);
                    }
                Detail.Block(P+Z*.865,Along*.208,Out*.208,.081,Cornice,Coping);
                Detail.Block(P+Z*.94,Along*.241,Out*.241,.075,Dripstone,Coping);
                Detail.Block(P+Z*1.01,Along*.273,Out*.273,.15,Cornice,Coping);
                if(Tall)
                {
                    Detail.Rod(P+Z*1.16,P+Z*1.28,.256,.211,Granite,Coping,8);
                    Pinnacle(P+Z*1.26,.198,1.27);
                }
            }

            // Individual, pitched capstones with a flat crown and recessed drip.
            void CopingStone(V P, V Along, V Out, double Half, FColor Tint)
            {
                V End=Along*(Half-.004);
                Detail.Block(P+Z*.768,End,Out*.125,.044,Dripstone,Coping);
                Detail.Block(P+Z*.812,End,Out*.152,.049,Tint,Coping);
                Detail.Block(P+Z*.861,End,Out*.165,.068,Tint,Coping);
                V UpperEnd=End-Along*.014;
                for(double S : {-1.,1.})
                {
                    V A=P+Z*.929+Out*S*.165;
                    V B=P+Z*.955+Out*S*.124;
                    Detail.Quad(A-End,A+End,B+UpperEnd,B-UpperEnd,Tint,Coping);
                    V C=P+Z*.929+End*S;
                    V D=P+Z*.955+UpperEnd*S;
                    Detail.Quad(C-Out*.165,D-Out*.124,D+Out*.124,C+Out*.165,Tint,Coping);
                }
                V Top=P+Z*.955;
                Detail.Quad(Top-UpperEnd-Out*.124,Top+UpperEnd-Out*.124,
                            Top+UpperEnd+Out*.124,Top-UpperEnd+Out*.124,Tint,Coping);
            }

            // Masonry brackets carry the projecting walk back into the crossing.
            void Corbel(V Root, V Out, V Across, double Reach)
            {
                V Side=Across*.53;
                V A=Root-Z*1.51, B=A-Z*7.6;
                for(int I=1;I<=8;I++)
                {
                    double T=I*.125;
                    V C=Root-Z*1.51+Out*Reach*T;
                    V D=C-Z*(.86+6.74*(1.-FMath::Sqrt(1.-FMath::Square(1.-T))));
                    Detail.Quad(A+Side,B+Side,D+Side,C+Side,Granite,Ashlar);
                    Detail.Quad(A-Side,C-Side,D-Side,B-Side,Granite,Ashlar);
                    Detail.Quad(B-Side,D-Side,D+Side,B+Side,Dripstone,Coping);
                    for(double S:{-1.,1.})
                        Detail.Rod(B+Side*S,D+Side*S,.158,.165,Cornice,Coping,6);
                    A=C;
                    B=D;
                }
                Detail.Quad(A+Side,A-Side,B-Side,B+Side,Granite,Coping);
                Detail.Block(A-Z*.42,Out*.32,Across*.72,.48,Cornice,Coping);
            }

            void GalleryEdge(V Centre, V A, V B, int Bays, Batch& Guard)
            {
                V U=(B-A).GetSafeNormal(), Out=U^Z;
                V Mid=(A+B)*.5;
                double Length=(B-A).Size();
                V Span=U*(Length*.5);
                // One continuous contact surface. Carry it above the visible
                // tracery so a running jump cannot land on the coping.
                Guard.Block(Mid-Z*.19,Out*.147,Span+U*.09,2.94,Granite);
                Solid.Triangle(Centre,A,B,Lead,Coping);
                Detail.Quad(A,B,B-Z*1.76,A-Z*1.76,Granite,Ashlar);
                Detail.Triangle(Centre-Z*1.76,B-Z*1.76,A-Z*1.76,Dripstone,Ashlar);
                Detail.Block(Mid-Z*.155,Out*.215,Span,.297,Granite,Coping);
                Detail.Block(Mid-Z*.44,Out*.243,Span,.216,Cornice,Coping);
                Detail.Block(Mid-Z*1.76,Out*.187,Span,.31,Cornice,Coping);
                double Pitch=Length/Bays;
                for(int I=0;I<Bays;I++)
                {
                    V Post=A+U*Pitch*I;
                    Newel(Post,U,Out,I==0);
                    for(int K=0;K<10;K++)
                    {
                        V Bay=Post+U*Pitch*((K+.5)/10.);
                        int Tone=Growth.RandRange(126,157);
                        Tracery(Bay,U,Out,Pitch*.1,FColor(Tone,Tone-2,Tone-12));
                        Detail.Block(Bay-Z*.795,U*.137,Out*.153,.37,Dripstone,Coping);
                    }
                    for(int K=0;K<5;K++)
                    {
                        V Cap=Post+U*Pitch*((K+.5)/5.);
                        int Tone=Growth.RandRange(134,158);
                        CopingStone(Cap,U,Out,Pitch*.1,FColor(Tone,Tone-4,Tone-12));
                    }
                    if(Bays>1)
                    {
                        V Pier=Post+U*Pitch*.5;
                        Corbel(Pier-Out*6.63,Out,U,6.35);
                        if(I%2==0) Ivy(Pier+Out*.19-Z*.22,Out,1.07);
                    }
                    else
                        Corbel(Mid-Out*6.84,Out,U,6.54);
                }
            }

            // Lay the flagstones in a running bond, clipping the last stones of
            // each course to the four diagonal returns of the octagonal deck.
            void Paving(V Centre)
            {
                constexpr double Half=17.6, Step=.55;
                for(int I=0;I<64;I++)
                {
                    double A=-Half+Step*I, B=A+Step;
                    double L=FMath::Min(Half,30.6-FMath::Abs(A));
                    double R=FMath::Min(Half,30.6-FMath::Abs(B));
                    int Count=FMath::RoundToInt(L+R);
                    for(int J=0;J<Count;J++)
                    {
                        double P=J*2./Count-1., Q=(J+1.)*2./Count-1.;
                        if(A*A+P*P*L*L<95.) continue;
                        double Stagger=(I%2==0)?.346:0.;
                        double F=J>0?Stagger:0., G=J<Count-1?Stagger:0.;
                        V Edge[4]={V(A,P*L+F,0.),V(B,P*R+F,0.),V(B,Q*R+G,0.),V(A,Q*L+G,0.)};
                        V Hub=(Edge[0]+Edge[1]+Edge[2]+Edge[3])*.25;
                        double H=Growth.FRandRange(.012f,.024f);
                        int Tone=Growth.RandRange(119,147);
                        FColor Tint(Tone,Tone-3,Tone-8);
                        V Top[4];
                        for(int K=0;K<4;K++)
                        {
                            V In=(Hub-Edge[K]).GetSafeNormal();
                            Top[K]=Centre+Edge[K]+In*Growth.FRandRange(.017f,.033f)+Z*H;
                            Edge[K]=Centre+Edge[K]+In*.004;
                        }
                        Detail.Quad(Top[0],Top[1],Top[2],Top[3],Tint,Coping);
                        for(int K=0;K<4;K++)
                        {
                            int Next=(K+1)%4;
                            Detail.Quad(Edge[K],Edge[Next],Top[Next],Top[K],Dripstone,Coping);
                        }
                    }
                }
            }

            // A glazed brass lantern suspended from two forged masonry straps.
            void Lantern(V P, V Out)
            {
                V U=Z^Out;
                V Stem=P-Out*.49;
                for(double H : {-.36,.49})
                {
                    V Bracket=Stem+Z*H;
                    Detail.Block(Bracket,Out*.087,U*.093,.17,Lead,Wood);
                    Detail.Rod(Bracket+Z*.085,P+Z*(H+.085),.032,.032,Metal,Wood,6);
                }
                Detail.Rod(Stem-Z*.22,P+Z*.573,.025,.021,Metal,Wood,6);
                Detail.Rod(P-Z*.451,P-Z*.255,.032,.184,Verdigris,Wood,8);
                Detail.Rod(P+Z*.253,P+Z*.473,.242,.045,Verdigris,Wood,8);
                Detail.Rod(P+Z*.452,P+Z*.612,.044,.021,Metal,Wood,7);
                for(double H : {-.279,.222})
                    Detail.Round(P+Z*H,.221,.046,Lead,Wood,8);
                Glow.Rod(P-Z*.244,P+Z*.226,.153,.181,FColor(190,123,66),Wood,8);
                for(int I=0;I<8;I++)
                {
                    V L=Spoke(I/8.), W=Spoke((I+1)/8.);
                    V A=P-Z*.245+L*.17, B=P+Z*.236+L*.195;
                    Detail.Rod(A,B,.013,.016,Metal,Wood,5);
                    Detail.Rod(A,P+Z*.236+W*.195,.006,.006,Metal,Wood,4);
                }
            }

            // The four corner pinnacles rise through the deck. Fluted detached
            // shafts are gathered by rings, then divide around the steep cap.
            void CornerTurret(V P,V Out,Batch& Guard)
            {
                Solid.Round(P,1.84,4.82,Granite,Ashlar,16);
                for(double H : {.023,.38,3.45,4.31})
                {
                    Detail.Round(P+Z*H,1.952,.204,Granite,Coping,16);
                    Detail.Rod(P+Z*(H+.204),P+Z*(H+.27),1.95,1.84,Cornice,Coping,16);
                }
                for(int I=0;I<8;I++)
                {
                    V Radial=Spoke((I+.5)/8.);
                    V Post=P+Radial*1.81;
                    for(double Side:{-.087,.087})
                    {
                        V Flute=Post+(Z^Radial)*Side;
                        Detail.Rod(Flute+Z*.61,Flute+Z*3.56,.083,.076,Cornice,Coping,9);
                        for(double Ring : {.63,3.32})
                            Detail.Round(Flute+Z*Ring,.105,.118,Dripstone,Coping,9);
                    }
                    if(I%2==0)
                    {
                        Detail.Block(Post+Z*3.54,Radial*.31,(Z^Radial)*.245,1.32,Granite,Ashlar);
                        Pinnacle(Post+Z*4.85,.34,3.08);
                    }
                    V Face=Spoke(I/8.);
                    if((Face|Out)<.9)
                        Light(P+Face*1.846+Z*.89,Face,.294,2.17,false,true);
                }
                Detail.Round(P+Z*4.68,2.,.185,Cornice,Coping,16);
                Spire(P+Z*4.865,2.07,14.42,16,false,true,2);
                Lantern(P+Out*2.17+Z*1.95,Out);
                Guard.Block(P+Out*2.06+Z*1.43,Out*.35,(Z^Out)*.24,1.18,Metal);
            }

            // Pointed arches tie the four stair turrets to the main lantern.
            // Both faces and the ribs use the same radius as the soffit.
            void TieArch(V Centre, V Out)
            {
                V Origin=Centre+Out*12.76+Z*2.72, Side=(Z^Out)*.367;
                constexpr double Half=1.53, Rise=1.59;
                constexpr double Radius=(Half*Half+Rise*Rise)/(2.*Half);
                double Sweep=FMath::Atan2(Rise,Radius-Half);
                for(double S : {-1.,1.})
                {
                    V A=Origin+Out*Half*S, B=A+Z*1.99;
                    for(int I=1;I<=12;I++)
                    {
                        double Angle=Sweep*I/12.;
                        V D=Origin+Out*S*(Half+Radius*(FMath::Cos(Angle)-1.));
                        V C=D+Z*(Radius*FMath::Sin(Angle));
                        V E=D+Z*1.99;
                        Detail.Quad(A-Side,A+Side,C+Side,C-Side,Granite,Coping);
                        for(double Face : {-1.,1.})
                        {
                            V W=Side*Face;
                            Detail.Quad(A+W,C+W,E+W,B+W,Granite,Ashlar);
                            Detail.Rod(A+W,C+W,.088,.088,Cornice,Coping,7);
                            Detail.Rod(A+W+Z*.184,C+W+Z*.184,.053,.053,Dripstone,Coping,7);
                        }
                        A=C;
                        B=E;
                    }
                }
                Detail.Block(Origin+Z*1.97,Out*1.53,Side*1.19,.123,Cornice,Coping);
                Detail.Block(Origin+Z*1.514,Out*.148,Side*1.27,.536,Dripstone,Coping);
                Detail.Rod(Origin+Z*1.21,Origin+Z*1.56,.028,.187,Granite,Coping,8);
                Detail.Round(Origin+Z*1.467,.194,.074,Cornice,Coping,8);
            }

            void Crown(Batch& Guard)
            {
                const V Centre(179.,19.,Survey::CrownHeight);
                constexpr double Outer=17.6, Straight=13.;
                Paving(Centre);
                for(int I=0;I<4;I++)
                {
                    V Out=Spoke(I*.25), U=Z^Out;
                    V A=Centre+Out*Outer-U*Straight;
                    V B=Centre+Out*Outer+U*Straight;
                    V C=Centre+Out*Straight+U*Outer;
                    GalleryEdge(Centre,A,B,4,Guard);
                    GalleryEdge(Centre,B,C,1,Guard);
                    CornerTurret(Centre+(Out+U)*11.28,I==0 || I==3 ? X : -X,Guard);
                    TieArch(Centre,(Out+U).GetSafeNormal());
                }

                // The crossing's lantern sits inside the walk. Offset the lights
                // to the flat faces between arrises instead of the vertices.
                constexpr double Radius=11.24;
                constexpr int Segments=24;
                Solid.Round(Centre,Radius,4.16,Granite,Ashlar,Segments);
                for(double H : {.04,.487,3.53,3.98})
                {
                    Detail.Round(Centre+Z*H,Radius+.19,.135,Cornice,Coping,Segments);
                    Detail.Round(Centre+Z*(H-.044),Radius+.118,.048,Dripstone,Coping,Segments);
                }
                for(int I=0;I<Segments;I++)
                {
                    V Out=Spoke(I/double(Segments));
                    V Pillar=Centre+Out*Radius;
                    Solid.Block(Pillar,Out*.303,(Z^Out)*.19,4.24,Granite,Ashlar);
                    for(double H : {.021,.61,3.36,3.91})
                        Detail.Block(Pillar+Z*H,Out*.345,(Z^Out)*.242,.145,Cornice,Coping);
                    for(double S : {-1.,1.})
                    {
                        V Shaft=Pillar+Out*.29+(Z^Out)*S*.119;
                        Detail.Rod(Shaft+Z*.7,Shaft+Z*3.465,.068,.069,Dripstone,Coping,8);
                    }
                    V F=Spoke((I+.5)/Segments);
                    V Bay=Centre+F*(Radius*FMath::Cos(UE_DOUBLE_PI/Segments))+Z*.86;
                    for(double S : {-1.,1.})
                        Light(Bay+(Z^F)*S*.529,F,.364,2.385,(I%7==4 || I%7==5),true);
                    if(I%4==0) Ivy(Pillar+Out*.322+Z*3.89,Out,1.95);
                }
                Detail.Rod(Centre+Z*4.1,Centre+Z*4.36,Radius+.24,Radius+.54,Cornice,Coping,Segments);
                Spire(Centre+Z*4.36,Radius+1.,42.39,24,true,true);
            }

            void Crossing(V Eaves, double Radius, double Height, bool HasWalk=false)
            {
                V Base=Eaves-Z*(Eaves.Z+6.);
                Solid.Box(Base,Radius*2.,Radius*2.,Eaves.Z+6.,Granite,Ashlar);
                for(double D : {1.2,2.8,23.7,37.})
                    Detail.Box(Eaves-Z*D,Radius*2.+1.2,Radius*2.+1.2,.8,Cornice,Coping);
                Detail.Box(Eaves-Z*.49,Radius*2.+.47,Radius*2.+.47,.66,Lead,Coping);
                for(int I=0;I<4;I++)
                {
                    V Out=Spoke(I*.25);
                    V Tangent=Z^Out;
                    V Front=Eaves+Out*Radius;
                    V Corner=Front+Tangent*Radius;
                    Detail.Box(Corner-Z*42.,3.6,3.6,HasWalk?42.2:42.8,Granite,Ashlar);
                    if(!HasWalk)
                    {
                        Detail.Box(Corner-Z*.3,4.2,4.2,.85,Cornice,Coping);
                        Pinnacle(Corner,1.98,Height*.43);
                    }
                    for(int J=-1;J<=1;J++)
                    {
                        V Bay=Front+Tangent*(J*Radius*.45);
                        Light(Bay-Z*21.,Out,Radius*.144,16.9,Random.FRand()<.32f);
                        Light(Bay-Z*34.,Out,Radius*.12,8.4,J==0 || Random.FRand()<.25f);
                    }
                    if(!HasWalk) Pinnacle(Front,.99,Height*.24);
                }
                if(!HasWalk) Spire(Eaves+Z*.15,Radius*.98,Height,16,true,true);
            }

            // A diagonal transept faces the high street. The two corner shafts
            // rise clear of the stair wall, with the roof tucked under the Crown.
            void WestFront()
            {
                const V F(-.8,-.6,0.), U=Z^F;
                const V E(169.,-34.,148.), Top=E+Z*23., Run=-F*25.;
                Solid.Block(E+Run*.5-Z*169.,F*12.5,U*16.,169.,Granite,Ashlar);
                Detail.Triangle(E-U*16.,E+U*16.,Top,Granite,Ashlar);
                for(double S:{-1.,1.})
                {
                    V End=E+U*S*16.;
                    Detail.Quad(End,End+Run,Top+Run,Top,BlackSlate,Roof);
                    Detail.Rod(End,Top,.56,.47,Cornice,Coping,7);
                    for(int I=1;I<9;I++)
                    {
                        V A=FMath::Lerp(End,Top,I*.11);
                        Detail.Rod(A,A+Z*1.74,.48,.052,Cornice,Carved,6);
                    }
                    V Drum=End+Z*(S<0.?15.:10.);
                    V Foot=End-Z*67.;
                    Solid.Rod(End-Z*169.,Foot,4.55,3.35,Dripstone,Ashlar,12);
                    Detail.Rod(Foot,Drum,3.35,2.89,Granite,Ashlar,12);
                    for(double H:{-43.,-34.,-24.,-3.,7.})
                        Detail.Rod(End+Z*H,End+Z*(H+.71),3.64,3.75,Dripstone,Coping,12);
                    for(int J=0;J<8;J++)
                    {
                        V Out=Spoke((J+.5)/8.);
                        Light(Drum+Out*2.98-Z*9.,Out,.67,7.5,J%3!=0);
                        V Post=Drum+Spoke(J/8.)*3.21;
                        Detail.Rod(Post-Z*59.,Post,.53,.38,Cornice,Carved,6);
                        Pinnacle(Post,.55,7.8);
                    }
                    Spire(Drum,3.6,S<0.?39.:32.,12,true,true,2);
                }
                Pinnacle(Top,.83,9.3);
                for(double Level:{-47.,-38.,-30.,-2.1})
                    Detail.Block(E+Z*Level,F*.68,U*16.3,.68,Cornice,Coping);
                for(int I=0;I<3;I++)
                {
                    // Stagger the lower galleries with the landing wall behind the stair.
                    V Head=E+U*(I-1)*9.-Z*(51.+I*6.);
                    Detail.Block(Head-Z*48.,F*1.69,U*4.57,48.,Dripstone,Ashlar);
                    Detail.Block(Head,F*2.,U*4.67,.71,Cornice,Coping);
                    for(double Side:{-1.,1.})
                        Light(Head+U*Side*1.86+F*1.69-Z*10.2,F,1.29,8.11,Side>0. || I==0);
                }
                for(int I=-3;I<=3;I++)
                {
                    V Bay=E+U*(I*3.55);
                    Light(Bay-Z*28.4,F,1.18,25.-2.11*FMath::Abs(I),I!=2);
                    for(double H:{-46.,-37.2})
                        Light(Bay+Z*H,F,.88,6.62,(I+int(H))%3!=0);
                    Detail.Block(Bay+U*1.77-Z*67.,F*.46,U*.28,64.4,Granite,Carved);
                }
                // Three rings of tracery and radiating cames, large enough to
                // resolve across the valley without modelling individual panes.
                V Rose=E+F*.15+Z*6.3;
                Glow.Rod(Rose,Rose+F*.02,5.66,0.,FColor(235,136,67),Wood,48);
                for(int I=0;I<48;I++)
                {
                    auto Ray=[&](int J){return U*FMath::Cos(Turn*J/48.)+Z*FMath::Sin(Turn*J/48.);};
                    for(double R:{1.47,4.08,5.67})
                    {
                        double Width=R>5.?.45:.22;
                        Detail.Rod(Rose+Ray(I)*R,Rose+Ray(I+1)*R,Width,Width,Granite,Carved,6);
                    }
                    if(I%3==0)
                        Detail.Rod(Rose+Ray(I)*1.47,Rose+Ray(I)*5.67,.17,.23,Lead,Carved,5);
                }
            }

            // Ashlar viaduct on the eastern ridge. Only the narrow battered
            // piers and the terminal crag touch walkable ground.
            void HighBridge()
            {
                constexpr double Span=32., Width=4.7;
                const V Start(202.,94.,118.);
                for(int I=0;I<=5;I++)
                {
                    V P=Start+Y*(Span*I);
                    Solid.Rod(P-Z*172.,P-Z*24.,6.14,3.7,Granite,Ashlar,10);
                    Detail.Rod(P-Z*26.,P-Z*22.,3.94,5.34,Dripstone,Coping,10);
                    Detail.Box(P-Z*24.,Width*2.,6.2,25.6,Granite,Ashlar);
                    for(double S:{-1.,1.})
                    {
                        V Q=P+X*Width*S;
                        Detail.Block(Q-Z*24.,X*.96,Y*.92,26.,Cornice,Carved);
                        Pinnacle(Q+Z*2.,.96,I%2?6.61:4.43);
                    }
                    if(I==5) break;
                    V Centre=P+Y*(.5*Span);
                    Detail.Box(Centre-Z*1.15,Width*2.+1.,Span,1.15,Cornice,Coping);
                    for(double S:{-1.,1.})
                    {
                        V Face=X*Width*S;
                        Detail.Block(Centre+Face,X*.44,Y*(Span*.5),1.31,Granite,Ashlar);
                        for(int J=1;J<=7;J++)
                            Detail.Box(P+Face+Y*(J*4.),1.27,.92,1.92,Cornice,Coping);
                    }
                    for(int J=0;J<24;J++)
                    {
                        auto Arch=[&](int K){
                            const double Angle=K*Turn/48.;
                            return Centre-Y*(13.*FMath::Cos(Angle))+Z*(19.7*FMath::Sin(Angle)-24.);
                        };
                        V A=Arch(J), B=Arch(J+1), W=X*Width;
                        V C(A.X,A.Y,Start.Z-1.), D(B.X,B.Y,Start.Z-1.);
                        Detail.Quad(A-W,A+W,B+W,B-W,Granite,Ashlar);
                        for(double S:{-1.,1.})
                        {
                            Detail.Quad(A+W*S,B+W*S,D+W*S,C+W*S,Granite,Ashlar);
                            Detail.Rod(A+W*S,B+W*S,.71,.71,J%2?Cornice:Dripstone,Coping,6);
                        }
                    }
                }
                const V Peak=Start+Y*190.-Z*.37;
                FRandomStream Crag(1312);
                constexpr int N=64;
                V Ring[N], Last[N];
                for(int J=0;J<=16;J++)
                {
                    double T=J/16.;
                    for(int I=0;I<N;I++)
                    {
                        const double R=27.+34.*T+8.*FMath::Sin(I*Turn*5./N+.88*T)+Crag.FRandRange(-2.f,2.f);
                        V D=Spoke(I/double(N));
                        Ring[I]=Peak+V(D.X*.72,D.Y,0.)*R-Z*(174.*T+Crag.FRandRange(0.f,4.f));
                    }
                    for(int I=0;I<N;I++)
                    {
                        int K=(I+1)%N;
                        if(J==0) Solid.Triangle(Peak,Ring[I],Ring[K],FColor(78,85,66),Rock);
                        else
                        {
                            Solid.Triangle(Ring[I],Ring[K],Last[I],Dripstone,Rock);
                            Solid.Triangle(Last[I],Ring[K],Last[K],Dripstone,Rock);
                        }
                    }
                    for(int I=0;I<N;I++) Last[I]=Ring[I];
                }
                Detail.Box(Peak-Y*15.-Z*7.,10.,32.,7.37,Granite,Ashlar);
                for(double S:{-1.,1.}) Pinnacle(Peak+X*S*4.9-Y*20.-Z*3.,1.62,15.);
            }

            void HighChurch()
            {
                Nave(V(179.,22.,147.),21.,100.,10,true);
                Crossing(V(179.,19.,179.),11.28,47.,true);
                Crossing(V(202.,85.,164.),10.6,39.2);
                Nave(V(175.,-59.,99.),17.,64.,7,false);
                Crossing(V(180.,-47.,123.),9.48,39.);
                // Stair turrets straddle the gables. Their different roof pitches
                // keep the transepts distinct from the tall central crossing.
                SatelliteOnShelf(V(168.1,-27.,156.),3.37,34.);
                SatelliteOnShelf(V(189.9,-27.,156.),3.37,34.);
                SatelliteOnShelf(V(166.4,-90.,99.),3.22,24.);
                SatelliteOnShelf(V(183.6,-90.,99.),3.22,24.);
                SatelliteOnShelf(V(167.2,72.,165.),4.62,35.);
                SatelliteOnShelf(V(210.,-14.,122.),5.11,37.);
            }

            void SatelliteOnShelf(V Eaves, double R, double Height)
            {
                V Base=Eaves-Z*(Eaves.Z+5.);
                Solid.Round(Base,R,Eaves.Z+5.,Granite,Ashlar,16);
                for(double Drop : {.7,2.,13.2,28.})
                    Detail.Rod(Eaves-Z*Drop,Eaves-Z*(Drop-.51),R*1.11,R*1.11,Cornice,Coping,16);
                for(int I=0;I<8;I++)
                {
                    V Out=Spoke(I/8.);
                    Light(Eaves+Out*R-Z*11.,Out,.71,7.52,Random.FRand()<.18f);
                    Light(Eaves+Out*R-Z*25.,Out,.52,6.38,false);
                }
                Spire(Eaves,R*1.19,Height,16,false,false);
            }
        };
    }

    void Citadel(Batch& Solid,Batch& Detail,Batch& Glow,Batch& CrownGuard)
    {
        HighWard::Builder Ward{Solid,Detail,Glow};
        Ward.OuterWard();
        Ward.HighChurch();
        Ward.Crown(CrownGuard);
        Ward.WestFront();
        Ward.HighBridge();
    }
}
