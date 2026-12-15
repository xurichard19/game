#include "Masonry.h"
#include "Survey.h"
#include "Workshop.h"

namespace Masonry
{
    namespace
    {
        constexpr int LanternLight=15, ReflectedLight=16;
        constexpr int Limewash=19, OakBoard=20, Cobbles=21, CanalWater=22;
        constexpr double Water=-18.4, Towpath=-16.;
        constexpr double Crossings[]={190.,230.,342.,472.,532.};
        const FColor Ember(248,125,50), QuayStone(96,92,89);

        using Survey::Uphill;
        using Survey::Across;
        V Close(double D,double Side=0.)
        {
            return Survey::CloseOrigin+Uphill*D+Across*Side+Z*Survey::Grade(D);
        }
        bool InClose(V P)
        {
            const V A=P-Survey::CloseOrigin;
            return FMath::Abs(A|Uphill)<49. && FMath::Abs(A|Across)<17.;
        }

        // D measures distance down the valley, with the river centreline as the origin across it.
        double Channel(double D)
        {
            return Survey::CanalCentre(D);
        }

        V Bank(double Offset,double D,double H)
        {
            return V(Channel(D)+Offset,-D,H);
        }

        double Land(V P)
        {
            return Survey::Highland(P.X,P.Y);
        }

        bool Reserved(V P)
        {
            return !Survey::InBurgh(P.X,P.Y) || Survey::InWynd(P) || (P.X>130 && P.Y>-160)
                || FMath::Square(P.X+330.)+FMath::Square(P.Y+222.)<19.*19.
                || FMath::Square(P.X-318.)+FMath::Square(P.Y+224.)<19.*19.;
        }

        // Trades within a district follow the river, but the lanes split and rejoin uphill.
        V Lane(double L,double D)
        {
            double F=Survey::Fade(53.,240.,FMath::Abs(L));
            double Drift=F*(21.*FMath::Sin(D*.013+L*.005)+9.*FMath::Sin(D*.028-L*.012));
            return Bank(L+Drift,D,0.);
        }

        double CloseDepth(double L,double D)
        {
            return D+Survey::Fade(20.,115.,FMath::Abs(L))*
                (13.*FMath::Sin(L*.017+D*.015)+5.*FMath::Sin(L*.036-D*.01));
        }

        struct FOldTown
        {
            Batch& Solid;
            Batch& Detail;
            Batch& Glow;
            TArray<V>& Lamps;
            TArray<Survey::FTownPlot>& Plots;
            FWorkshop& Kit;
            FRandomStream Random{1928};
            // Never consume a street-layout draw while decorating an existing property.
            FRandomStream Joinery{67143};
            int Homes=0, Lights=0;

            double Range(double Low,double High) { return Low+(High-Low)*Random.FRand(); }

            // Rasterise the lanes onto the same two-metre grid and diagonal as the terrain.
            // Interpolate the edges within each triangle so every intersection shares one surface.
            void Pave()
            {
                constexpr int NX=461, NY=190;
                TArray<float> Field;
                Field.Init(-5.f,NX*NY);
                auto Mark=[&](V P,double Radius)
                {
                    if(!Survey::InBurgh(P.X,P.Y) || Survey::InWynd(P) || !NearHouse(P,30.)) return;
                    int A=FMath::RoundToInt(P.X*.5)+230, B=FMath::RoundToInt(P.Y*.5)+250;
                    for(int J=FMath::Max(0,B-3);J<=FMath::Min(NY-1,B+3);J++)
                    for(int I=FMath::Max(0,A-3);I<=FMath::Min(NX-1,A+3);I++)
                    {
                        double Dist=FMath::Sqrt(FMath::Square(I*2.-460.-P.X)+FMath::Square(J*2.-500.-P.Y));
                        float& S=Field[J*NX+I];
                        S=FMath::Max(S,float(Radius-Dist));
                    }
                };
                for(double L:{-601.,-556.,-512.,-463.,-423.,-381.,-334.,-284.,-240.,-192.,-147.,-99.,-54.,
                               54.,105.,148.,198.,241.,289.,334.,380.,425.,473.,519.,564.})
                    for(double D=159.;D<503.;D+=1.35)
                        Mark(Lane(L,D),4.63+.36*FMath::Sin(.15*D+L));
                for(double D:{230.,286.,342.,415.,472.})
                for(double L=-558.;L<540.;L+=1.33)
                {
                    if(FMath::Abs(L)<(D==286. || D==415.?53.:17.)) continue;
                    Mark(Lane(L,CloseDepth(L,D)),3.74);
                }
                for (int S=-51;S<=41;S++) Mark(Close(S),5.65);
                auto Point=[](int K)
                {
                    V P((K%NX)*2.-460.,(K/NX)*2.-500.,0.);
                    P.Z=Land(P)+.026;
                    return P;
                };
                auto Clip=[&](int A,int B,int C)
                {
                    if(Field[A]<=0 && Field[B]<=0 && Field[C]<=0) return;
                    V Corners[4];
                    int N=0, Prev=C;
                    for(int K:{A,B,C})
                    {
                        if((Field[K]>0)!=(Field[Prev]>0))
                            Corners[N++]=FMath::Lerp(Point(Prev),Point(K),double(Field[Prev])/(Field[Prev]-Field[K]));
                        if(Field[K]>0) Corners[N++]=Point(K);
                        Prev=K;
                    }
                    const FColor Granite(123,118,110);
                    if(N==4) Detail.Quad(Corners[0],Corners[1],Corners[2],Corners[3],Granite,Cobbles);
                    else if(N==3) Detail.Triangle(Corners[0],Corners[1],Corners[2],Granite,Cobbles);
                };
                for(int J=1;J<NY;J++) for(int I=1;I<NX;I++)
                {
                    int K=J*NX+I;
                    Clip(K-NX-1,K-NX,K);
                    Clip(K-NX-1,K,K-1);
                }
            }

            // The whole town uses the same three mesh sections. A tapered glass body emits
            // from all angles without drawing translucent billboards or hundreds of shadow maps.
            void Lantern(V Base,double Height,double Radius)
            {
                ++Lights;
                V Foot=Base+Z*Height;
                Lamps.Add(Foot);
                V Head=Foot+Z*(1.8*Radius);
                Detail.Rod(Base-Z*.43,Foot,.115,.076,Iron,Wood,4);
                Detail.Rod(Foot-Z*.32,Foot,.092,Radius,Iron,Roof,4);
                Glow.Rod(Foot,Head,Radius*.83,Radius,Ember,LanternLight,5);
                Detail.Rod(Head,Head+Z*(Radius*1.05),Radius*1.13,0.,Iron,Roof,5);
                if(Base.Z>Water && Base.Y>-503.)
                {
                    Detail.Rod(Base-Z*.12,Base+Z*.41,.215,.15,QuayStone,Carved,6);
                    for(int J=0;J<5;J++)
                    {
                        double Angle=J*2.*UE_DOUBLE_PI/5.;
                        V Edge=-Radius*(X*FMath::Cos(Angle)+Y*FMath::Sin(Angle));
                        V Rim=(Z^Edge)*.062;
                        Detail.Quad(Foot+Edge*.86-Rim,Foot+Edge*.86+Rim,Head+Edge*1.03+Rim,Head+Edge*1.03-Rim,Iron,Roof);
                    }
                    Detail.Rod(Head+Z*Radius,Head+Z*Radius*1.53,.08,.018,Iron,Roof,5);
                }
            }

            // Stop the street lighting where the housing gives way to bare hills.
            bool NearHouse(V P,double Radius) const
            {
                for(const auto& Home:Plots)
                    if((P-Home.Origin).SizeSquared2D()<Radius*Radius) return true;
                return false;
            }

            void Bridge(double D)
            {
                // The cambered deck and parapets run exactly into the breaks in the quay wall.
                auto Deck=[D](double A,double B)
                {
                    return Bank(A,D+B,Towpath+1.85*(1.-FMath::Square(A/11.5)));
                };
                for(int I=0;I<16;I++)
                {
                    double L=-11.5+23.*I/16., R=L+23./16.;
                    Solid.Quad(Deck(L,4.),Deck(R,4.),Deck(R,-4.),Deck(L,-4.),QuayStone,Cobbles);
                    for(double Sign:{-1.,1.})
                    {
                        V A=Deck(L,Sign*4.),B=Deck(R,Sign*4.);
                        V In=Y*(Sign*.44)-X*(Sign*.44*(Channel(D+1.)-Channel(D)));
                        V H=Z*.88;
                        auto Arch=[](double T){return Z*(.82+3.94*FMath::Pow(FMath::Abs(T)/11.5,4.));};
                        Solid.Quad(A-Arch(L),B-Arch(R),B+H,A+H,QuayStone);
                        Solid.Quad(A+In,B+In,B+In+H,A+In+H,QuayStone);
                        Solid.Quad(A+H,B+H,B+In+H,A+In+H,Trim,Carved);
                        Detail.Quad(A-Arch(L),B-Arch(R),B-Arch(R)+In,A-Arch(L)+In,Trim,Carved);
                        V Course=B-A;
                        V Delta=Z*.62;
                        V First=A-Arch(L)-In*.12+Course*.011, Last=B-Arch(R)-In*.12-Course*.011;
                        Detail.Quad(First,Last,Last+Delta,First+Delta,I%3?Trim:Stone,Carved);
                        Detail.Quad(First+Delta,Last+Delta,Last+Delta+In*.14,First+Delta+In*.14,Stone,Carved);
                        Detail.Block((A+B)*.5+H+In*.5,Course*.492,In*(Sign*.69),.13,I%2?Stone:Trim,Carved);
                        if(I%4==0)
                            Detail.Block(A+H+In*.5-Z*.93,X*.33,Y*.35,1.26,Trim,Carved);
                    }
                }
                for(double A:{-10.,0.,10.}) for(double B:{-3.8,3.8})
                    Lantern(Deck(A,B)+Z*.88,2.75,.42);
            }

            void Canal()
            {
                constexpr int Start=172, End=548;
                for(int D=Start;D<End;D+=2)
                {
                    bool Crossing=false;
                    for(double Span:Crossings) Crossing|=FMath::Abs(D+1.-Span)<3.1;
                    // The bed blocks teleporting under the water, but is flush with the surface.
                    auto Left=[](double T){return Bank(-11.,T,Water);};
                    auto Right=[](double T){return Bank(11.,T,Water);};
                    Solid.Quad(Left(D+2),Right(D+2),Right(D),Left(D),Slate,Roof);
                    // Dark reflections of the quay fall away towards a narrow strip of bright sky.
                    for(double Sign:{-1.,1.})
                    {
                        auto Pair=[&](double A,FColor Tint)
                        {
                            auto Shade=[](double T)
                            {
                                double F=1.;
                                for(double Span:Crossings) F=FMath::Min(F,.27+.73*Survey::Fade(2.,8.,FMath::Abs(T-Span)));
                                return F;
                            };
                            auto Light=[&](double T)
                            {
                                double F=Shade(T);
                                Glow.Push(Bank(A*Sign,T,Water+.018),Z,FColor(Tint.R*F,Tint.G*F,Tint.B*F),CanalWater);
                            };
                            Light(D);
                            Light(D+2.);
                            if(A>0.)
                            {
                                int K=Glow.Pos.Num();
                                Glow.Indices.Append({K-4,K-3,K-2,K-2,K-3,K-1});
                            }
                        };
                        Pair(0.,FColor(161,174,181));
                        Pair(Range(6.,8.),FColor(142,153,168));
                        Pair(11.,FColor(31,42,59));

                        V A=Bank(Sign*11.,D,Towpath),B=Bank(Sign*11.,D+2,Towpath);
                        V Edge=X*(Sign*.5), Walk=X*(Sign*5.);
                        V Ramp=X*(Sign*19.)-Z*6.;
                        V H=Z*(Crossing ? 0. : .93);
                        Solid.Quad(A-Z*5.,B-Z*5.,B+H,A+H,QuayStone);
                        if(!Crossing)
                        {
                            Solid.Quad(A+H,B+H,B+Edge+H,A+Edge+H,Trim,Carved);
                            Solid.Quad(A+Edge,B+Edge,B+Edge+H,A+Edge+H,QuayStone);
                        }
                        if(Sign<0.) Swap(A,B);
                        Solid.Quad(A,B,B+Walk,A+Walk,QuayStone,Cobbles);
                        if(!Crossing)
                        {
                            V U=(B-A)*.243;
                            for(double T:{.25,.75})
                                Detail.Block(A+(B-A)*T+Edge*.5+H,U,Edge*.65,.12,Trim,Carved);
                        }
                        // Slopes feather into the natural shore instead of leaving a sheer ledge.
                        Solid.Quad(A+Walk,B+Walk,B+Ramp,A+Ramp,QuayStone,Flagstone);
                        if((D-Start)%8==0 && !Crossing)
                            Detail.Box(A+Edge*.5,.77,.7,1.12,Trim,Carved);
                        if(D<Start+9 || D>End-9 || (D-Start)%(Sign<0?12:24)!=0 || Crossing || Random.FRand()<.13f) continue;
                        Lantern(A+Edge*.5+H,3.1,.41);
                        // Scattered horizontal slivers break up the lamps reflected in the water.
                        for(int I=0;I<13;I++)
                        {
                            V P=Bank(Sign*Range(7.9,10.96),D-Range(.3,6.),Water+.042);
                            V U=X*Range(.09,.55), W=Y*Range(.036,.12);
                            Glow.Quad(P-U-W,P+U-W,P+U+W,P-U+W,FColor(241,147,65),ReflectedLight);
                        }
                    }
                }
                for(double Span:Crossings) Bridge(Span);
                // Shallow slipways at either end provide exits even if the player reaches the bed.
                for(double D:{double(Start),double(End)})
                {
                    double Inside=D==Start?D+9.:D-9.;
                    double S=D==Start?-1.:1.;
                    Solid.Quad(Bank(-11.*S,D,Towpath),Bank(11.*S,D,Towpath),
                               Bank(11.*S,Inside,Water-.04),Bank(-11.*S,Inside,Water-.04),QuayStone,Flagstone);
                    double Outside=D==Start?D-11.:D+11.;
                    Solid.Quad(Bank(16.*S,D,Towpath),Bank(-16.*S,D,Towpath),
                               Bank(-16.*S,Outside,Towpath-4.),Bank(16.*S,Outside,Towpath-4.),QuayStone,Flagstone);
                }
            }

            void Belfry(Batch& Shell,V P,double R)
            {
                double Height=Range(15.,23.);
                Shell.Box(P-Z*5.,2.*R,2.*R,Height+5.,QuayStone);
                P+=Z*Height;
                for(double Level:{-4.5,-.55})
                    Detail.Box(P+Z*Level,2.*R+.58,2.*R+.58,.48,Trim,Carved);
                for(V F:{X,Y,-X,-Y})
                {
                    V T=Z^F;
                    for(double S:{-1.,1.})
                    {
                        V Q=P+F*(R+.025)+T*(S*.31*R)-Z*3.72;
                        V W=T*.41;
                        Glow.Quad(Q-W,Q+W,Q+W+Z*1.78,Q-W+Z*1.78,Ember,Wood);
                        Glow.Triangle(Q-W+Z*1.78,Q+W+Z*1.78,Q+Z*2.53,Ember,Wood);
                    }
                    V Corner=P+(T+F)*(R-.22);
                    Detail.Round(Corner-Z*1.1,.49,2.1,Stone,Wall,6);
                    Detail.Rod(Corner+Z,Corner+Z*3.12,.59,0.,Slate,Roof,6);
                }
                V Tip=P+Z*Range(10.,17.);
                Detail.Rod(P,P+Z*2.8,R*1.17,R*.59,Slate,Roof,8);
                Detail.Rod(P+Z*2.8,Tip,R*.59,.08,Slate,Roof,8);
                Detail.Rod(Tip,Tip+Z*1.8,.09,.017,Iron,Wood,4);
                Detail.Rod(Tip+Z-X*.59,Tip+Z+X*.59,.063,.063,Iron,Wood,4);
            }

            // Timber sections let into a wall have three visible faces. The rear and
            // sawn ends stay buried in masonry or the adjoining post.
            void Beam(V A,V B,V Out,double Width,double Projection,FColor Tint,int Style=OakBoard)
            {
                const V D=(B-A).GetSafeNormal();
                const V R=(D^Out)*(Width*.5);
                const V Offset=Projection*Out;
                auto Face=[&](V P,V Q,V S,V T)
                {
                    const int Start=Detail.Pos.Num();
                    Detail.Quad(P,Q,S,T,Tint,Style);
                    if(Style==OakBoard && FMath::Abs(D.Z)<.65)
                        for(int K=Start;K<Start+4;K++) Detail.UV[K].Y=1.;
                };
                Face(A-R+Offset,A+R+Offset,B+R+Offset,B-R+Offset);
                if(Projection<.019) return;
                Face(A-R,A-R+Offset,B-R+Offset,B-R);
                Face(A+R,B+R,B+R+Offset,A+R+Offset);
            }

            void Entrance(V P,V F,V T,FColor Timber,bool Rich)
            {
                const V Top=P+Z*2.32;
                Detail.Quad(P-T*.665,P+T*.665,Top+T*.665,Top-T*.665,Iron,OakBoard);
                for(int N=0;N<7;N++)
                {
                    V A=P+T*((N-3)*.181)+F*.016;
                    int Tone=Joinery.RandRange(67,91);
                    Beam(A,A+Z*2.29,F,.176,.012,FColor(Tone+11,Tone-6,Tone-23));
                }
                for(double S:{-1.,1.})
                    Beam(P+T*(S*.72),Top+T*(S*.72),F,.18,.18,Timber);
                Beam(Top-T*.92,Top+T*.92,F,.22,.215,Timber);
                for(double H:{.52,1.92})
                    Beam(P+F*.032-T*.64+Z*H,P+F*.032+T*.13+Z*H,F,.078,.014,Iron,Roof);
                V Grip=P+T*.44+Z*1.19+F*.035;
                Beam(Grip-Z*.13,Grip+Z*.13,F,.135,.015,Iron,Roof);
                if(!Rich) return;
                Detail.Rod(Grip,Grip+F*.097,.052,.047,Trim,Carved,5);
                V Ring=Grip+F*.097-Z*.074;
                for(int I=0;I<9;I++)
                {
                    auto R=[&](int K,double Radius)
                    {
                        double A=K*2.*UE_DOUBLE_PI/9.;
                        return Ring+(Z*FMath::Cos(A)+T*FMath::Sin(A))*Radius;
                    };
                    Detail.Quad(R(I,.102),R(I+1,.102),R(I+1,.073),R(I,.073),Trim,Roof);
                }
                Detail.Block(P+F*.18+Z*.15,F*.23,T*.91,.14,Stone,Carved);
            }

            void Bracket(V Foot,V F,V T,bool Sign)
            {
                V Start=Foot+Z*3.22, End=Start+F*1.32;
                Beam(Start,End,T,.115,.068,Bark);
                Beam(Start-Z*.54,Start+F*.71,T,.105,.068,Bark);
                if(Sign)
                {
                    V Centre=End-F*.52-Z*.91;
                    for(double Offset:{-.31,.31})
                        Detail.Rod(Centre+F*Offset+Z*.68,Centre+F*Offset+Z*.91,.026,.026,Iron,Roof,4);
                    Detail.Block(Centre,F*.51,T*.061,.67,FColor(58,68,60),OakBoard);
                    for(double Side:{1.,-1.})
                    {
                        V Mid=Centre+T*(Side*.068)+Z*.335;
                        V R=F*.255, U=Z*.241;
                        Detail.Quad(Mid-R,Mid-U,Mid+R,Mid+U,FColor(171,130,68),Roof);
                        Mid+=T*(Side*.005);
                        Detail.Quad(Mid-R*.67,Mid-U*.67,Mid+R*.67,Mid+U*.67,Bark,OakBoard);
                    }
                }
                else
                {
                    V Top=End-F*.23-Z*.36;
                    Detail.Rod(Top,Top+Z*.36,.04,.035,Iron,Roof,5);
                    Detail.Rod(Top-Z*.19,Top,.247,.05,Iron,Roof,5);
                    Glow.Rod(Top-Z*.56,Top-Z*.19,.154,.196,FColor(238,142,62),Wood,5);
                    Detail.Rod(Top-Z*.67,Top-Z*.56,.043,.185,Iron,Roof,5);
                }
            }

            void Shopfront(V Front,V F,double Width,int Floors,FColor Timber,FColor Plaster,bool Rich)
            {
                const V T=Z^F,W=T*(Width-.025);
                V Foot=Front;
                Foot.Z=Land(Foot)-.21;
                Entrance(Foot,F,T,Timber,Rich);
                const V Upper=Front-Z*((Floors-1)*2.72);
                if(Floors>1)
                {
                    const V Lip=F*.144;
                    Detail.Quad(Upper-W+Lip,Upper+W+Lip,Front+W+Lip,Front-W+Lip,Plaster,Limewash);
                    Detail.Quad(Upper-W,Upper+W,Upper+W+Lip,Upper-W+Lip,Bark,OakBoard);
                    for(double S:{-1.,1.})
                    {
                        V Corner=W*S;
                        Detail.Quad(Upper+Corner,Upper+Corner+Lip,Front+Corner+Lip,Front+Corner,Timber,OakBoard);
                        V Post=(W-T*.125)*S;
                        Beam(Upper+Post,Front+Post,F,.21,.23,Timber);
                        Beam(Upper+Post+Z*.12+Lip,Upper+Post-T*S*(Width*.25)+Z*2.52+Lip,F,.142,.056,Timber);
                        Beam(Upper+Post-Z*.76,Upper+Post+F*.27-Z*.08,T,.16,.14,Timber);
                    }
                    Beam(Upper,Front,F,.19,.228,Timber);
                    for(int I=1;I<Floors;I++)
                    {
                        V Floor=Front-Z*(I*2.72);
                        Beam(Floor-W,Floor+W,F,.236,.269,Timber);
                    }
                }
                Beam(Front-W-Z*.12,Front+W-Z*.12,F,.258,.255,Timber);
                for(double S:{-1.,1.})
                {
                    V Post=Upper+S*(W-T*.129);
                    V Root=Post;
                    Root.Z=Land(Root)-.43;
                    Beam(Root,Post,F,.27,.155,Timber);
                }
                if(Rich && Upper.Z-Foot.Z>3.17)
                    Bracket(Foot+T*1.07,F,T,Joinery.FRand()>.45f);
                if(!Rich || Joinery.FRand()>.42f) return;
                // Staved rain barrel and hoops beneath the projecting upper floor.
                V Tub=Front+F*.64-T*(Width-.76);
                Tub.Z=Land(Tub)-.13;
                Detail.Rod(Tub,Tub+Z*.54,.32,.419,Bark,OakBoard,10);
                Detail.Rod(Tub+Z*.54,Tub+Z*1.05,.419,.34,Bark,OakBoard,10);
                for(double H:{.34,.88,1.04})
                {
                    double R=H<.4?.409:(H<1.?.386:.359);
                    Detail.Rod(Tub+Z*H,Tub+Z*(H+.063),R,R,Iron,Roof,10);
                }
                Detail.Round(Tub+Z*.987,.334,.036,Bark,OakBoard,10);
            }

            void Casement(V P,V F,bool Lit,bool GroundFloor,bool Rich,FColor Timber)
            {
                V T=Z^F;
                const double Width=GroundFloor && Rich?.79:.517;
                V W=T*Width, L=P-W, R=P+W, H=Z*1.43;
                (Lit?Glow:Detail).Quad(L,R,R+H,L+H,Lit?FColor(232,139,71):Glass,Wood);
                FColor Stonework=GroundFloor?Trim:Timber;
                const int Style=GroundFloor?int(Carved):OakBoard;
                for(double S:{-1.,1.})
                {
                    V J=P+T*(S*(Width+.048));
                    Beam(J,J+H,F,.128,.093,Stonework,Style);
                }
                Beam(L-T*.164+H,R+T*.164+H,F,.143,.126,Stonework,Style);
                Beam(L-T*.202,R+T*.202,F,.135,.18,Stonework,Style);
                Beam(P+F*.024,P+F*.024+H,F,.06,.013,Timber);
                Beam(L+F*.043+Z*.88,R+F*.043+Z*.88,F,.05,.012,Timber);
                if(!Rich || !GroundFloor) return;
                for(double S:{-1.,1.})
                {
                    V J=P+W*S*.5+F*.025;
                    Beam(J,J+H,F,.033,.013,Iron);
                }
                // A shallow slate drip roof sits on a pair of oak brackets.
                V Top=P+Z*1.88;
                V Eave=Top+F*.72-Z*.32, Side=W+T*.31;
                Detail.Quad(Top-Side,Eave-Side,Eave+Side,Top+Side,Slate,Roof);
                Beam(Eave-Side,Eave+Side,F,.091,.068,Timber);
                for(double S:{-1.,1.})
                    Beam(Top+W*S-Z*.64,Eave+W*S,T,.095,.082,Timber);
            }

            void House(V P,V Face,double HalfWidth,double HalfDepth,bool Waterside=false)
            {
                // Fit foundations to all four corners. Skip the very steep scarps above the town.
                const V Along=Z^Face, U=Face*HalfDepth, W=Along*HalfWidth;
                double Low=Land(P), High=Low;
                for(V Corner:{P-U-W,P-U+W,P+U-W,P+U+W})
                {
                    double H=Land(Corner);
                    Low=FMath::Min(Low,H);
                    High=FMath::Max(High,H);
                }
                if(InClose(P) || High-Low>(Waterside?14.:7.)) return;
                Plots.Add(Survey::FTownPlot{P,Face,HalfWidth,HalfDepth});
                bool Near=P.Y>-510.;
                Batch& Shell=Near?Solid:Detail;
                P.Z=Low-(Near?.95:3.5);
                ++Homes;
                if(!Waterside && Homes%163==38)
                {
                    Belfry(Shell,V(P.X,P.Y,High),FMath::Min(HalfWidth,HalfDepth)*.92);
                    return;
                }
                int Floors=Random.FRand()<.24f?3:2;
                if(Random.FRand()<.16f) Floors=1;
                double Eaves=High+Floors*Range(2.63,3.1);
                const int Tint=Random.RandRange(81,142), Tile=Random.RandRange(41,68);
                FColor Ashlar(Tint+6,Tint,Tint-8), Shingle(Tile-4,Tile,Tile+7);
                if(Random.FRand()<.17f) Shingle=FColor(Tile+19,Tile-4,Tile-9);
                Shell.Block(P,U,W,Eaves-P.Z,Ashlar);
                // Alternate end gables and long ridges, with differently pitched wet slate roofs.
                const bool Gable=Random.FRand()<.56f;
                V A=Gable?U:W, B=Gable?W:-U;
                V E(P.X,P.Y,Eaves);
                V Rise=Z*(B.Size()*Range(.72,1.36));
                const bool Rich=Near && (Waterside || (FMath::Abs(P.X-Channel(-P.Y))<185. && P.Y>-433.));
                int Chalk=Joinery.RandRange(143,188), Oak=Joinery.RandRange(51,75);
                FColor Plaster(Chalk+9,Chalk,Chalk-Joinery.RandRange(7,24)), Timber(Oak+8,Oak-3,Oak-14);
                for(double Side:{-1.,1.})
                {
                    V G=E+A*Side;
                    Shell.Triangle(G-B*Side,G+B*Side,G+Rise,Near?Plaster:Ashlar,Near?Limewash:int(Wall));
                    if(Near)
                    {
                        V F=A.GetSafeNormal()*Side;
                        Beam(G-B,G+B,F,.185,Rich?.148:.016,Timber);
                        for(double J:{-.53,.53})
                            Beam(G+B*J,G+B*J+Rise*.47,F,.159,Rich?.091:.016,Timber);
                        V Ends=E+Along*(HalfWidth*Side), N=Along*Side;
                        for(double K:{-.96,.96})
                            Beam(Ends+U*K-Z*(Eaves-P.Z),Ends+U*K,N,.21,.108,Timber);
                        if(Floors>1)
                        {
                            V Base=Ends-Z*(2.72*(Floors-1));
                            V Offset=N*.045;
                            Detail.Quad(Base-U+Offset,Base+U+Offset,Ends+U+Offset,Ends-U+Offset,Plaster,Limewash);
                            Beam(Base-U,Base+U,N,.209,.114,Timber);
                            Beam(Base+Offset,Ends+Offset,N,.177,Rich?.095:.016,Timber);
                            Beam(Base+U*.93+Offset,Ends+Offset,N,.162,Rich?.043:.012,Timber);
                            Beam(Base-U*.93+Offset,Ends+Offset,N,.162,Rich?.043:.012,Timber);
                        }
                    }
                }
                A+=A.GetSafeNormal()*.21;
                B+=B.GetSafeNormal()*.24;
                V Ridge=E+Rise;
                Shell.Quad(E-A-B-Z*.22,E+A-B-Z*.22,Ridge+A,Ridge-A,Shingle,Roof);
                Shell.Quad(Ridge-A,Ridge+A,E+A+B-Z*.22,E-A+B-Z*.22,Shingle,Roof);
                // Broad chimney stacks and narrow pots give even the silhouette some fine detail.
                if(Random.FRand()<.85f)
                {
                    V Foot=E+A*(Random.FRand()<.5f?.71:-.75)+B*Range(-.48,.48);
                    double Tall=Rise.Z+Range(.56,2.48);
                    Detail.Block(Foot,Face*.39,Along*.54,Tall,QuayStone);
                    if(Near)
                    {
                        Detail.Block(Foot+Z*Tall,Face*.48,Along*.62,.24,Stone,Carved);
                        if(Rich)
                            Detail.Block(Foot+Z*(Tall-.36),Face*.44,Along*.595,.107,Trim,Carved);
                        if(Random.FRand()<.53f)
                            for(double I:{-.26,.26}) Detail.Round(Foot+Z*(Tall+.24)+Along*I,.17,.68,Bark,Wall,5);
                    }
                }
                if(Near && Random.FRand()<.45f)
                    Detail.Rod(Ridge-A,Ridge+A,.15,.15,Iron,Roof,4);

                // Ashlar ground floors, boarded doors, timber-framed upper storeys and leaded panes.
                const bool Warm=Random.FRand()<(Waterside?.86f:.63f);
                if(Near)
                {
                    // Bargeboards frame a small loft light at the exposed gable end.
                    V End=A.Y<0.?-A:A;
                    V G=E+End+End.GetSafeNormal()*.025;
                    V Peak=G+Rise;
                    for(double S:{-1.,1.})
                    {
                        V Toe=G+B*S-Z*.22;
                        Detail.Quad(Toe,Peak,Peak-Z*.25,Toe-Z*.25,Iron,Wood);
                    }
                    V Loft=G+Rise*.19, Half=B.GetSafeNormal()*.39;
                    bool Lit=Warm && Homes%3==1;
                    (Lit?Glow:Detail).Quad(Loft-Half,Loft+Half,Loft+Half+Z*1.07,Loft-Half+Z*1.07,
                                           Lit?FColor(214,115,45):Glass,Wood);
                }
                for(double Side:{1.,-1.})
                {
                    if(!Near && Side<0. && Face.Y>0.) continue;
                    const V Front=E+Side*(U+Face*.029);
                    auto Panel=[&](V Base,double Width,double H,FColor C,int Code,Batch& Mesh)
                    {
                        V Dir=Along*(Width*.5*Side);
                        Mesh.Quad(Base-Dir,Base+Dir,Base+Dir+Z*H,Base-Dir+Z*H,C,Code);
                    };
                    if(Near && Side>0.)
                    {
                        Shopfront(Front,Face,HalfWidth,Floors,Timber,Plaster,Rich);
                    }
                    else if(Near)
                    {
                        V Door=Front;
                        Door.Z=Land(Door)-.28;
                        Panel(Door,1.44,2.65,Bark,OakBoard,Detail);
                        Beam(Door-Along*.84+Z*2.55,Door+Along*.84+Z*2.55,-Face,.17,.14,Trim,Carved);
                        for(double H:{.67,2.03}) Panel(Door+Z*H-Face*.026,1.43,.161,Timber,OakBoard,Detail);
                    }
                    for(int J=0;J<Floors;J++) for(double I:{-1.,1.})
                    {
                        const bool Lit=Warm && Random.FRand()<(Side>0.?.41f:.31f);
                        if(!Lit && !Near) continue;
                        V Sill=Front+Along*(I*HalfWidth*.53)-Z*(2.14+J*2.72);
                        if(Near && Side>0.)
                        {
                            const bool GroundFloor=J==Floors-1;
                            if(GroundFloor)
                                Sill.Z=FMath::Min(Sill.Z,FMath::Max(Land(Sill)+.83,Land(Front)+.93));
                            else Sill+=Face*.151;
                            Casement(Sill,Face,Lit,GroundFloor,Rich,Timber);
                            continue;
                        }
                        Panel(Sill,1.03,1.47,Lit?FColor(236,132,54):Glass,Wood,Lit?Glow:Detail);
                        if(Near && Lit)
                        {
                            Sill+=Face*(Side*.023);
                            Panel(Sill,.077,1.47,Iron,Wood,Detail);
                            Panel(Sill+Z*.85,1.03,.082,Iron,Wood,Detail);
                        }
                    }
                }
            }

            // The bell passage spans the street. Keep the vault completely open underneath.
            void BellPassage(double D)
            {
                const V P=Close(D), F=-Uphill, T=Across;
                const FColor Ash(122,119,112);
                for(double S:{-1.,1.})
                {
                    V Foot=P+T*S*4.03;
                    Solid.Block(Foot-Z*.48,F*2.12,T*1.4,17.2,Ash,13);
                    Plots.Add({Foot,F,1.4,2.12});
                    for(double H:{.23,3.47,8.21,15.91,16.65})
                        Detail.Block(Foot+Z*H,F*2.37,T*1.57,.29,Trim,Carved);
                    for(double K:{-1.,1.})
                    {
                        V Pier=Foot+F*K*2.12;
                        Kit.Add(TEXT("Canopy"),Pier,(F*K).Rotation().Yaw,V(1.3,1.7,1.42));
                        Kit.Add(TEXT("ArchFrame"),Pier+Z*9.,(F*K).Rotation().Yaw,V(1.,1.,1.12));
                        for(double Q:{-1.,1.})
                        {
                            V Post=Pier+T*Q*1.21;
                            Detail.Round(Post-Z*.15,.31,16.92,Stone,Carved,8);
                            Detail.Rod(Post+Z*16.76,Post+Z*19.74,.46,.01,Slate,Roof,8);
                        }
                    }
                    Detail.Rod(Foot+Z*16.95,Foot+Z*17.74,2.29,1.62,Slate,Roof);
                    Detail.Rod(Foot+Z*17.74,Foot+Z*(S<0?27.:24.),1.62,.047,Slate,Roof);
                    Kit.Add(TEXT("Skyline"),Foot+Z*(S<0?26.8:23.8));
                    // Radiating voussoirs and two inset ribs around a pointed arch.
                    auto Arc=[&](double A){return P+T*S*(2.63+4.22*(FMath::Cos(A)-1.))+Z*(3.54+4.22*FMath::Sin(A));};
                    for(int J=0;J<16;J++)
                    {
                        V A=Arc(J*.07403), B=Arc((J+1)*.07403);
                        Detail.Quad(A-F*2.,B-F*2.,B+F*2.,A+F*2.,Ash,13);
                        for(double K:{-1.,1.})
                        {
                            V Offset=F*K*2.;
                            V C=A+Offset,E=B+Offset;
                            Detail.Quad(C,E,E+Z*(8.42+P.Z-B.Z),C+Z*(8.42+P.Z-A.Z),Ash,13);
                            Detail.Rod(C,E,.16,.16,J%3?Stone:Trim,Carved,7);
                            Detail.Rod(C+Z*.37,E+Z*.37,.092,.092,Trim,Carved,7);
                        }
                    }
                }
                Detail.Block(P+Z*8.4,F*2.,T*2.69,5.63,Ash,13);
                for(double H:{8.29,13.92}) Detail.Block(P+Z*H,F*2.28,T*3.23,.26,Trim,Carved);
                for(double K:{-1.,1.})
                {
                    V Q=P+F*K*2.04+Z*11.17;
                    Kit.Add(TEXT("GuildRose"),Q,(F*K).Rotation().Yaw);
                    Glow.Rod(Q,Q+F*K*.009,1.88,0.,FColor(232,122,59),23,48);
                    V Rim=P+Z*14.12+F*K*2.22;
                    Detail.Quad(Rim-T*3.,Rim+T*3.,P+T*3.+Z*17.,P-T*3.+Z*17.,Slate,Roof);
                }
                Kit.Add(TEXT("Skyline"),P+Z*16.9,0.,V(1.43));
            }

            void Sconce(V P,V F)
            {
                V Q=P+F*.9+Z*2.48;
                V A=Q+Z*.87;
                Detail.Rod(A-F*.96,A+F*.1,.047,.034,Iron,Carved,7);
                Detail.Rod(A-F*.88-Z*.55,A-F*.19,.043,.032,Iron,Carved,7);
                Kit.Add(TEXT("Cresset"),Q,0.,V(.56));
                Glow.Rod(Q+Z*.061,Q+Z*.46,.174,.189,Ember,LanternLight,8);
                Lamps.Add(Q+Z*.24+F*.12);
                ++Lights;
            }

            void Tenement(double Start,double End,double Side,int Storeys,int Index)
            {
                const V F=-Across*Side, T=Z^F;
                const double D=(Start+End)*.5, Width=(End-Start)*.5-.034;
                const double Setback=3.52+.38*FMath::Sin(Index*4.6);
                const V Base=Close(D,Side*Setback), Span=T*Width;
                Plots.Add({Base-F*4.,F,Width,4.});
                ++Homes;
                const bool Guild=Index%4==2;
                const int Tone=Joinery.RandRange(126,182);
                const FColor Chalk(Tone+9,Tone,Tone-17), Oak(79,61,49);
                const V E=Base+Z*(3.73+2.86*Storeys);
                Solid.Block(Base-F*4.-Z*.78,F*4.,Span,E.Z-Base.Z+.78,QuayStone,13);
                for(double S:{-1.,1.})
                {
                    V J=Base+(Span-T*.15)*S;
                    Detail.Block(J-Z*.45,F*.17,T*.17,4.1,Stone,13);
                    for(int I=0; I<7; I++) Detail.Block(J+Z*(.54*I),F*.23,T*(I%2?.24:.36),.508,Stone,Carved);
                    V Sill=Base+T*S*Width*.569+Z*.87+F*.03;
                    Casement(Sill,F,(Index+(S>0))%3==1,true,true,Oak);
                }
                Entrance(Base+F*.04-Z*.17,F,T,Oak,true);
                for(int J=0;J<3;J++)
                    Detail.Block(Base+F*(.13+.26*J)-Z*.21,F*.16,T*(1.02+.07*J),.52-J*.103,Stone,14);
                if(Index%2 && Index!=13) Sconce(Base+F*.16+T*(Index==3?-2.97:1.04),F);
                if(Index==4 || Index==10 || Index==14)
                {
                    V Sign=Base+Z*3.51+F*1.29-T*1.58;
                    Kit.Add(TEXT("MoonSign"),Sign,(-Uphill).Rotation().Yaw,V(.89));
                    Detail.Rod(Sign+Z*.94-F*1.14,Sign+Z*.94-F*.72,.064,.06,Iron,Carved);
                }
                // Each successive timber floor projects further over the pavement.
                double Lip=0.;
                for(int J=0;J<Storeys;J++)
                {
                    Lip+=(J?.18:.46)+(Index%3)*.052;
                    V A=Base+Z*(3.73+2.86*J)+F*Lip;
                    V B=A+Z*2.86;
                    Detail.Block(A-F*Lip*.5,F*Lip*.5,Span,2.86,Guild?Stone:Chalk,Guild?13:Limewash);
                    Beam(A-Span,A+Span,F,.27,.17,Oak);
                    Beam(B-Span,B+Span,F,.19,.12,Oak);
                    for(int K=-1; K<=1; K++)
                    {
                        V Post=A+T*(Width-.13)*K;
                        Beam(Post,Post+Z*2.86,F,.18,.107,Oak);
                        for(double S:{-1.,1.})
                        {
                            if(S*K>0.) continue;
                            Beam(Post+Z*.15,Post+T*(S*.73)+Z*1.65,F,.132,.078,Oak);
                        }
                    }
                    for(double S:{-1.,1.})
                    {
                        V Q=A+T*Width*.5*S+F*.024+Z*.64;
                        bool Lit=(Index*17+J*3+(S>0?1:4))%7<3;
                        V W=T*.68;
                        (Lit?Glow:Detail).Quad(Q-W,Q+W,Q+W+Z*1.5,Q-W+Z*1.5,
                            Lit?FColor(215,123,63):Glass,Lit?23:Wood);
                        Kit.Add(TEXT("Shutters"),Q,F.Rotation().Yaw);
                    }
                }
                for(int K=-4; K<=4; K++)
                {
                    V Joist=Base+Z*3.61+F*.77+T*(K*Width*.213);
                    Detail.Block(Joist-F*.49,F*.55,T*.104,.17,Oak,OakBoard);
                    Beam(Joist-F*.73-Z*.6,Joist-F*.068,T,.14,.13,Oak);
                }
                const V G=E+F*Lip, Peak=G+Z*(Width*(Guild?1.48:1.08));
                const V Back=-F*(8.2+Lip);
                for(V Offset:{V::ZeroVector,Back})
                    Detail.Triangle(G-Span+Offset,G+Span+Offset,Peak+Offset,Chalk,Limewash);
                V Ridge=Peak+F*.35;
                for(double S:{-1.,1.})
                {
                    V Edge=G+F*.35+S*(Span+T*.21)-Z*.23;
                    Detail.Quad(Edge,Ridge,Peak+Back,Edge+Back-F*.35,Slate,Roof);
                    Beam(Edge,Ridge,F,.218,.12,Oak);
                    Beam(G+Span*.48*S,G+Span*.48*S+(Peak-G)*.52,F,.16,.091,Oak);
                }
                Beam(G,Peak,F,.19,.105,Oak);
                V Stack=Peak-F*(Index%2?1.91:5.3)+T*.96;
                Detail.Block(Stack-Z*2.2,F*.51,T*.38,3.39,Stone,13);
                Detail.Block(Stack+Z*1.16,F*.61,T*.47,.23,Trim,Carved);
                for(double S:{-1.,1.}) Detail.Round(Stack+Z*1.39+F*S*.255,.16,.54,QuayStone,Carved,8);
                if(Guild) Kit.Add(TEXT("Skyline"),Ridge,0.,V(.83));
            }

            // A sagging, scalloped wool awning stretched over two oak standards.
            void Stall(double D,double S)
            {
                const V P=Close(D,1.86*S), F=-Across*S;
                const FColor Wine(109,40,36), Flax(161,135,93);
                for(double End:{-1.,1.})
                {
                    const V A=P+Uphill*End*1.54;
                    Detail.Round(A-Z*.16,.072,2.91,Bark,Wood,8);
                    Detail.Rod(A+Z*2.52,A+Z*3.45-F*2.,.062,.077,Bark,Wood,7);
                    Detail.Rod(A+Z*2.54,A+Z*2.96,.124,.015,Trim,Carved,7);
                }
                V U=Uphill*1.69;
                const V Hook=P-U+Z*1.77;
                Detail.Rod(Hook+Z*.72,Hook+Z*.51,.013,.013,Iron,Carved,6);
                Kit.Add(TEXT("Cresset"),Hook,0.,V(.37));
                Glow.Rod(Hook+Z*.04,Hook+Z*.3,.109,.125,Ember,LanternLight,8);
                Lamps.Add(Hook+Z*.19);
                ++Lights;
                Detail.Rod(P-U+Z*2.49,P+U+Z*2.49,.06,.06,Bark,Wood,8);
                for(int I=0; I<24; ++I)
                {
                    auto Cloth=[&](int K,double W){
                        double A=K/12.-1.;
                        return P+U*A-F*(W*2.1-.17)+Z*(2.53+.98*W-.22*FMath::Sin(W*UE_DOUBLE_PI)
                            -.17*(1.-A*A)+.034*FMath::Cos(K*1.59+.8*W));
                    };
                    const FColor Tint=I/4%2?Flax:Wine;
                    for(int J=0; J<6; ++J)
                        Detail.Quad(Cloth(I,J/6.),Cloth(I+1,J/6.),Cloth(I+1,(J+1)/6.),Cloth(I,(J+1)/6.),Tint,24);
                    V A=Cloth(I,0.), B=Cloth(I+1,0.);
                    auto Drop=[](int K){return Z*(.21-.093*FMath::Cos(K*UE_DOUBLE_PI*.5));};
                    Detail.Quad(A,B,B-Drop(I+1),A-Drop(I),Tint,24);
                }
                Solid.Block(P-F*.21-Z*.12,U*.91,F*.47,1.04,Bark,OakBoard);
                for(int J=0;J<5;J++) Detail.Block(P+F*(.27-.212*J)+Z*.92,U*.96,F*.102,.083,Bark,OakBoard);
                for(int J=0;J<3;J++)
                {
                    V Box=P-U*.68+U*(J*.57)+Z*1.01-F*.22;
                    for(double Sign:{-1.,1.})
                    {
                        Detail.Block(Box+Uphill*Sign*.4,Uphill*.036,F*.368,.31,Bark,OakBoard);
                        for(double H:{.0,.19}) Detail.Block(Box+F*Sign*.34+Z*H,Uphill*.396,F*.03,.114,Stone,OakBoard);
                    }
                }
            }

            void ChapterHouse()
            {
                V P=Close(40.), F=-Uphill;
                Solid.Block(P-F*3.5-Z*.54,F*3.5,Across*3.66,18.,Stone,13);
                Plots.Add({P-F*3.5,F,3.66,3.5});
                for(int I=0;I<8;I++)
                    Solid.Block(P+F*(3.14-.38*I)-Z*.25,F*.196,Across*(3.48-.1*I),.37+I*.16,Stone,14);
                V Foot=P+Z*1.23;
                Kit.Add(TEXT("Portal"),Foot,F.Rotation().Yaw,V(.72));
                Entrance(Foot+F*.02,F,Across,Bark,true);
                for(double Side:{-1.,1.})
                {
                    V Pier=P+Across*Side*3.;
                    Kit.Add(TEXT("Canopy"),Pier,F.Rotation().Yaw);
                    Sconce(Pier+F*.43,F);
                    // Stepped retaining walls behind the chapel turn the route towards the quays.
                    for(int J=0;J<5;J++)
                    {
                        V Wing=Pier+Across*Side*(2.+J*3.)-F*(1.+J*.46);
                        double H=9.6-J*1.22;
                        Solid.Block(Wing-Z*4.,F*.54,Across*1.53,H+4.,Stone,13);
                        Detail.Block(Wing+Z*H,F*.68,Across*1.59,.24,Trim,Carved);
                        Kit.Add(TEXT("ArchFrame"),Wing+F*.53+Z*.89,F.Rotation().Yaw,V(.86,1.16,(H-1.)/6.));
                        Detail.Block(Wing+F*.55+Across*Side*1.34-Z*3.,F*.41,Across*.31,H+3.52,Stone,13);
                    }
                }
                for(int I=-1;I<=1;I++)
                {
                    V J=P+Across*I*1.96+Z*8.7;
                    Kit.Add(TEXT("ArchFrame"),J,F.Rotation().Yaw,V(1.,1.,1.25));
                    V A=J+F*.02, W=Across*.61;
                    Glow.Quad(A-W,A+W,A+W+Z*5.42,A-W+Z*5.42,Ember,23);
                }
                Detail.Block(P-F*3.5+Z*17.16,F*3.79,Across*3.91,.59,Trim,Carved);
                Detail.Rod(P-F*3.5+Z*17.75,P-F*3.5+Z*31.,4.59,.024,Slate,Roof,8);
            }

            void VesperClose()
            {
                BellPassage(19.);
                ChapterHouse();
                Stall(2.67,1.);
                Stall(-13.,-1.);
                Stall(25.,-1.);
                int Index=0;
                for(double S:{-1.,1.})
                {
                    // Keep both cross streets clear and vary the skyline on each bank.
                    for(auto Span:{FVector2D(-44,-35),FVector2D(-35,-26),FVector2D(-18,-9),
                        FVector2D(-9,-1),FVector2D(-1,8),FVector2D(8,16.8),FVector2D(21.2,29)})
                    {
                        int Levels=1+(Index*5+Index/3)%3;
                        Tenement(Span.X,Span.Y,S,Levels,Index);
                        Index++;
                        for(double D=Span.X+.36;D<Span.Y;D+=.74)
                        {
                            V P=Close(D,S*2.48);
                            Detail.Block(P-Z*.042,Uphill*.364,Across*.153,Joinery.FRandRange(.177,.203),Stone,14);
                            Detail.Block(P+Across*S*.71-Z*.1,Uphill*.367,Across*.563,.23,QuayStone,14);
                            if(Joinery.FRand()<.29)
                                Kit.Add(TEXT("FernB"),P-Across*S*.21+Z*.035,D*17.,V(Joinery.FRandRange(.22,.57)));
                            for(int K=0;K<4;K++)
                            {
                                double R=Joinery.FRandRange(.021,.087);
                                V Q=Close(D+Joinery.FRandRange(-.34,.34),S*(2.31-1.13*FMath::Square(Joinery.FRand())));
                                Detail.Rod(Q+Z*.019,Q+Z*(.03+.59*R),R,.008,QuayStone,17,5);
                            }
                        }
                    }
                    ++Index;
                    Sconce(Close(17.,S*2.63),-Across*S);
                }
            }

            void Streets()
            {
                constexpr double Links[]={230.,286.,342.,415.,472.,563.,641.};
                for(double L:{-601.,-556.,-512.,-463.,-423.,-381.,-334.,-284.,-240.,-192.,-147.,-99.,-54.,
                               54.,105.,148.,198.,241.,289.,334.,380.,425.,473.,519.,564.})
                {
                    // Thin out the rows into hillside hamlets beyond the city centre.
                    double Start=Range(164.,181.), End=Range(606.,700.);
                    for(double Side:{-1.,1.})
                    {
                        for(double D=Start+Range(0.,9.);D<End;)
                        {
                            V T=Lane(L,D+1.)-Lane(L,D);
                            double Width=Range(7.1,13.6), Depth=Range(7.25,11.6);
                            V P=Lane(L,D);
                            V Face=(Z^T).GetSafeNormal()*Side;
                            P-=Face*(Range(4.1,5.47)+Depth*.5);
                            D+=(Width+Range(.28,1.5))/T.Size();
                            if(Reserved(P) || P.X<-442. || P.X>414. || P.Y> -170.) continue;
                            bool Alley=false;
                            for(double Link:Links)
                                if(FMath::Abs(P.Y+CloseDepth(L,Link))<9.2) Alley=true;
                            if(Alley) continue;
                            const double Fringe=Survey::Fade(445.,705.,-P.Y)+Survey::Fade(236.,425.,FMath::Abs(P.X));
                            if(Random.FRand()<.038+.23*Fringe) continue;
                            House(P,Face,Width*.5,Depth*.5);
                        }
                    }
                    // Place the standards on one side of a street so they form a continuous line.
                    const double Side=Random.FRand()<.5f?-1.:1.;
                    for(double D=Start;D<End;D+=Range(10.7,17.))
                    {
                        V T=(Lane(L,D+1.)-Lane(L,D)).GetSafeNormal();
                        V P=Lane(L,D)+(Z^T)*(Side*2.85);
                        if(Reserved(P) || InClose(P) || !NearHouse(P,13.) || Random.FRand()<.13+.43*Survey::Fade(375.,635.,D)) continue;
                        P.Z=Land(P);
                        Lantern(P,Range(3.45,4.63),Range(.36,.49));
                    }
                }
                // Narrow cross streets run down to the bridges and pick out the turns in the fog.
                for(double Link:Links)
                for(double L=-558.;L<540.;L+=Range(12.,19.))
                {
                    if(FMath::Abs(L)<44. || Random.FRand()<.21f) continue;
                    V P=Lane(L,CloseDepth(L,Link));
                    if(Reserved(P) || InClose(P) || !NearHouse(P,13.)) continue;
                    P.Z=Land(P);
                    Lantern(P,Range(3.4,4.25),Range(.35,.47));
                }
            }

            void Frontage()
            {
                // Stone warehouses back into the slope above the quays. Keep each bridge approach open.
                for(double S:{-1.,1.})
                for(double D=177.;D<527.;D+=Range(8.5,12.))
                {
                    bool Gap=false;
                    for(double Span:Crossings) Gap|=FMath::Abs(D-Span)<11.;
                    if(Gap || Random.FRand()<.14f) continue;
                    V P=Bank(S*Range(25.5,28.),D,0.);
                    if(Reserved(P) || NearHouse(P,10.)) continue;
                    V Face=(Z^(Bank(0.,D+1.,0.)-Bank(0.,D,0.))).GetSafeNormal()*(-S);
                    House(P,Face,Range(3.6,4.72),Range(3.1,3.89),true);
                }
                // A broken line of cottages and small workshops faces the castle's ring road.
                for(double A=-322.;A<9.;A+=Range(11.,14.))
                {
                    double D=146.+8.*FMath::Sin(A*.042)+Survey::Fade(-124.,-66.,A)*17.;
                    V P(A,-D,0.);
                    if(FMath::Abs(A+48.)<13. || FMath::Abs(A-Channel(D))<35. || NearHouse(P,12.) || Survey::Path(A,-D+9.)>.01 ||
                       (P-X*12.).Size2D()<159. || Random.FRand()<.12f) continue;
                    V Face=V(.34*FMath::Cos(A*.042),1.,0.).GetSafeNormal();
                    House(P,Face,Range(4.,5.5),Range(3.45,4.8));
                }
            }
        };
    }

    void Burgh(Batch& Solid,Batch& Detail,Batch& Glow,TArray<V>& Lamps,TArray<Survey::FTownPlot>& Plots,FWorkshop& Kit)
    {
        const int Before=Solid.Indices.Num()+Detail.Indices.Num()+Glow.Indices.Num();
        FOldTown Town{Solid,Detail,Glow,Lamps,Plots,Kit};
        Town.Canal();
        Town.Streets();
        Town.Frontage();
        Town.VesperClose();
        Town.Pave();
        const int Triangles=(Solid.Indices.Num()+Detail.Indices.Num()+Glow.Indices.Num()-Before)/3;
        UE_LOG(LogTemp,Display,TEXT("DUN_BURGH %d buildings, %d lanterns, %d triangles"),Town.Homes,Town.Lights,Triangles);
    }
}
