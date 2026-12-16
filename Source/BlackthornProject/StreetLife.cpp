#include "Masonry.h"
#include "Workshop.h"
#include "Math/RotationMatrix.h"

namespace Masonry
{

void FVale::StreetLife()
{
    struct FGoods
    {
        FName Model;
        double Depth, Width, Height;
    };
    const FGoods Cart{TEXT("ValeCart"),4.35,1.86,1.72}, Logs{TEXT("ValeWoodpile"),1.45,3.1,1.92},
        Casks{TEXT("ValeCooper"),1.28,1.91,1.28}, Booth{TEXT("ValeStall"),2.1,3.5,2.56},
        Well{TEXT("ValeWell"),2.1,2.15,3.4}, Basin{TEXT("ValeTrough"),.68,1.5,.68};
    FRandomStream Rng(61373);
    TArray<Survey::FTownPlot> Occupied;
    // Use the actual front walls of the three fixed High Wynd plots.
    // The jug sits on the inn washstand, the sieves on the cooper's wood
    // shelter and the dyer's timber sockets on the projecting floor above.
    const V Wynd(-61.,-191.,40.),Uphill=V(13.,1.,0.).GetSafeNormal(),East=Z^Uphill;
    for(const auto& Plot:Plots)
    {
        const V Sill=Plot.Origin+Plot.Face*Plot.HalfDepth;
        const double Yaw=Plot.Face.Rotation().Yaw;
        if(V::DistSquared2D(Sill,Wynd+Uphill*5.9-East*3.55)<.01)
            Kit.Add(TEXT("ValeFaceWashday"),Sill,Yaw);
        else if(V::DistSquared2D(Sill,Wynd+Uphill*5.95+East*3.56)<.01)
            Kit.Add(TEXT("ValeFaceRiddles"),Sill-Uphill*.81-East*.451+Z*(.942*.92),Yaw);
        else if(V::DistSquared2D(Sill,Wynd+Uphill*16.05+East*3.46)<.01)
            Kit.Add(TEXT("ValeFaceDyeLine"),Sill-East*.36+Z*4.85,Yaw);
    }
    auto Clear=[&](V P,V Face,double Depth,double Width)
    {
        const V Right=Z^Face;
        auto Intersects=[&](const Survey::FTownPlot& O)
        {
            const V D=O.Origin-P;
            if(D.SizeSquared2D()>576.) return false;
            const V R=Z^O.Face;
            for(V N:{Face,Right,O.Face,R})
            {
                const double Extent=FMath::Abs(Face|N)*Depth+FMath::Abs(Right|N)*Width+
                    FMath::Abs(O.Face|N)*O.HalfDepth+FMath::Abs(R|N)*O.HalfWidth;
                if(FMath::Abs(D|N)>Extent+.12) return false;
            }
            return true;
        };
        for(const auto& O:Plots)
        {
            if(V::DistSquared2D(O.Origin,P)>36.*36.) continue;
            if(Intersects(O)) return false;
            // Keep the full width of the doorsteps clear.
            if(Intersects({O.Origin+O.Face*(O.HalfDepth+.53),O.Face,O.HalfWidth,.53})) return false;
        }
        for(const auto& O:Occupied) if(Intersects(O)) return false;
        return true;
    };
    auto Goods=[&](const FGoods& G,V P,V Face,double Size,V Up)
    {
        const V Right=Z^Face;
        const double D=G.Depth*.5*Size,W=G.Width*.5*Size;
        const FRotator Facing=FRotationMatrix::MakeFromZX(Up,Face).Rotator();
        Kit.Slope(G.Model,P,Facing,V(Size));
        if(G.Model==Booth.Model && Occupied.Num()%3!=2)
            Kit.Slope(TEXT("ValeFaceRiddles"),P+Facing.RotateVector(V(.726,-.292,.923)*Size),
                      Facing,V(.81*Size));
        Occupied.Add({P,Face,W,D});
        // The shafts have open space under them. Keep the wide blocker over
        // the bed, with a lower narrow one between the two handles.
        if(G.Model==Cart.Model)
        {
            Blockers.Block(P-Face*(D*.46)-Z*.3,Face*(D*.53),Right*(W*.91),1.71*Size,Stone);
            Blockers.Block(P+Face*(D*.51)-Z*.3,Face*(D*.42),Right*(W*.46),.86*Size,Stone);
        }
        else if(G.Model==Well.Model)
            Blockers.Round(P-Z*.24,.94*Size,1.62*Size,Stone,Wall,12);
        else Blockers.Block(P-Z*.26,Face*(D*.82),Right*(W*.89),G.Height*Size*.86+.21,Stone);
    };
    auto Newel=[&](V P)
    {
        Kit.Add(TEXT("WyndPost"),P,0.,V(1.2,1.2,1.13));
        Kit.Add(TEXT("WyndLantern"),P+Z*1.41,0.,V(1.33));
        Lights.Add(P+Z*1.86);
        Blockers.Box(P-Z*.08,.47,.47,1.87,Stone);
    };
    // Seat both the landing and its skirt on the full footprint, including
    // the downhill edge beside the market. Follow the triangles of the bed.
    auto Pitch=[&](V P,V Face,double D,double W)
    {
        const V Right=Z^Face;
        double Bed=P.Z-1.;
        for(double U:{-D,0.,D})
        for(double T:{-W,0.,W})
        {
            const V Q=P+Face*U+Right*T;
            Bed=FMath::Min(Bed,Understory::FloorAt(Q.X,Q.Y)-.55);
        }
        const double Drop=P.Z-Bed;
        Pave(P-Face*D,P+Face*D,W*2.);
        Trim.Block(P-Z*Drop,Face*(D-.022),Right*(W-.022),Drop-.12,Stone,13);
        Floor.Block(P-Z*Drop,Face*(D-.025),Right*(W-.025),Drop-.04,Stone);
    };
    auto HighPoint=[](V P,double D,double W)
    {
        double H=P.Z;
        for(double U:{-D,0.,D})
        for(double T:{-W,0.,W})
            H=FMath::Max(H,Understory::FloorAt(P.X+U,P.Y+T)+.054);
        return H;
    };
    // Lower market, tucked below the west bridgehead. Stagger the stalls
    // behind the open approach rather than filling the crossing with carts.
    const V Market(-186.,-28.,10.31);
    for(double Side:{-1.,1.})
    {
        V P=Market+Y*(Side*1.99);
        if(!Clear(P,X,2.34,1.96)) continue;
        P.Z=HighPoint(P,2.36,1.99);
        Pitch(P,X,2.36,1.99);
        Goods(Booth,P-X*.94,X,Side>0?.91:1.02,Z);
        if(Side<0.) Goods(Casks,P+X*1.26-Y*.94,X,.79,Z);
        else
        {
            Goods(Basin,P+X*1.63+Y*.94,X,.93,Z);
            Newel(P+X*1.91-Y*1.55);
        }
        Kit.Add(TEXT("WyndLeaves"),P+X*.65+Z*.01,17.,V(1.4));
    }
    // Ward service yard and the church cart, both outside the processional way.
    Pitch({220.,-138.,130.12},X,1.97,2.22);
    Goods(Well,{220.,-138.,130.11},V(.24,-.971,0.).GetSafeNormal(),1.06,Z);
    Goods(Cart,{138.,131.,82.046},V(-.984,.178,0.).GetSafeNormal(),.94,Z);
    Goods(Casks,{141.4,131.7,82.046},-Y,.84,Z);
    // The close widens at this bend. The extra trials keep the well off the
    // roadway if a later change to the house seed takes the first site.
    for(int I=0;I<77;++I)
    {
        V P(-84.8+I%7*.72,159.2+I/7*.74,0.);
        if(!Clear(P,X,1.9,1.9) || Survey::RoadDistance(P.X,P.Y)<2.)continue;
        UE_LOG(LogTemp,Display,TEXT("VALE_WELL %s"),*P.ToString());
        P.Z=HighPoint(P,1.92,1.93);
        Pitch(P,X,1.92,1.93);
        Goods(Well,P-Z*.01,V(-.19,-.98,0).GetSafeNormal(),.93,Z);
        Goods(Basin,P+X*1.39,-X,.86,Z);
        Newel(P-X*1.48-Y*1.47);
        Kit.Add(TEXT("WyndLeaves"),P-Y*1.41+Z*.009,8.,V(1.32));
        break;
    }
    // Handling points on each quay. The grade here is the raised
    // causeway itself, not the ground beneath the quay wall.
    for(double Side:{-1.,1.})
    for(int I:{1,4,8})
    {
        auto Edge=[Side](double N)
        {
            return V(N,Survey::Channel(N)+Side*(Survey::Radius(N)+.75),10.12+(N+178.)*.042);
        };
        const V A=Edge(-170.+11.*I),B=Edge(-159.+11.*I),Along=(B-A).GetSafeNormal2D();
        const V In=(Z^Along)*Side;
        const V P=FMath::Lerp(A,B,(I==4?.29:.76))+In*.88;
        Goods(Casks,P-Z*.014,In,.79,(Z-Along*((B.Z-A.Z)/(B-A).Size2D())).GetSafeNormal());
    }

    // Seats for freestanding goods. Keep all four corners off paths and
    // refuse sites where a wheel would hang over a bank or sink in a hollow.
    auto Seat=[&](const FGoods& G,V P,V Face,double Size)
    {
        if(Survey::RiverDistance(P.X,P.Y)<8. || Survey::InCastle(P.X,P.Y,9.)) return false;
        V Up;
        P.Z=Understory::FloorAt(P.X,P.Y,&Up);
        if(Up.Z<.989) return false;
        const double D=G.Depth*Size*.5,W=G.Width*Size*.5;
        const V Right=Z^Face;
        double Sink=.028;
        for(double A:{-D,0.,D})
        for(double B:{-W,0.,W})
        {
            const V Q=P+Face*A+Right*B;
            if(Survey::RoadDistance(Q.X,Q.Y)<.24) return false;
            const double Error=Understory::FloorAt(Q.X,Q.Y,nullptr)-P.Z+((Q-P)|Up)/Up.Z;
            if(FMath::Abs(Error)>.095) return false;
            Sink=FMath::Max(Sink,-Error+.008);
        }
        if(!Clear(P,Face,D,W))return false;
        if(G.Model==Cart.Model)
        {
            // The wheel line lies a metre behind the model origin. Fit the
            // axle and the lowered hand grips to their own contact triangle.
            auto Rest=[&](double X0,double Y0)
            {
                V Q=P+(Face*X0+Right*Y0)*Size;
                Q.Z=Understory::FloorAt(Q.X,Q.Y);
                return Q;
            };
            const V Left=Rest(-.993,-.778),Wheel=Rest(-.993,.778);
            const V Grip=Rest(2.07,0.);
            Up=((Grip-Left)^(Wheel-Left)).GetSafeNormal();
            if(Up.Z<.97)return false;
            P.Z-=((P-Left)|Up)/Up.Z;
            Sink=.016;
        }
        Goods(G,P-Z*Sink,Face,Size,Up);
        return true;
    };
    // Windblown leaf pockets, broken stone and ferns in the unplanted
    // margins of the plots. Let one patch cross the return of a wall.
    const FName Rocks[]={TEXT("MossRockA"),TEXT("MossRockB"),TEXT("MossRockC")};
    const FName Ferns[]={TEXT("FernA"),TEXT("FernB"),TEXT("FernC"),TEXT("FernD")};
    auto Pocket=[&](V Point,V Along)
    {
        for(int I=0;I<8;++I)
        {
            V P=Point+Along*Rng.FRandRange(-1.32f,1.32f)+(Z^Along)*Rng.FRandRange(-.38f,.46f);
            if(Survey::RoadDistance(P.X,P.Y)<.07)continue;
            V Up;
            P.Z=Understory::FloorAt(P.X,P.Y,&Up);
            if(Up.Z<.64)continue;
            const double Yaw=Rng.FRandRange(-180,180);
            if(I<4)
            {
                const double S=Rng.FRandRange(.078f,.29f);
                Kit.Add(Rocks[Rng.RandRange(0,2)],P-Z*(.31*S),Yaw,V(S,.76*S,.7*S));
            }
            else
            {
                const FName Name=I==4?Ferns[Rng.RandRange(0,3)]:FName(TEXT("WyndTuft"));
                const auto Basis=FRotationMatrix::MakeFromZX(Up,FRotator(0,Yaw,0).Vector());
                Kit.Slope(Name,P-Z*.029,Basis.Rotator(),V(Rng.FRandRange(.66f,1.33f)));
            }
        }
    };
    for(const auto& Plot:Plots)
    {
        if(Plot.HalfDepth>4.51)continue;
        const V F=Plot.Face,R=Z^F,Back=Plot.Origin-F*Plot.HalfDepth;
        const double Side=Rng.FRand()>.5?1.:-1.;
        const V End=Back+R*(Side*(Plot.HalfWidth-.88));
        const bool Rural=Plot.Origin.X< -224. || FMath::Abs(Plot.Origin.Y)>270.;
        if(Clear(End-F*.61,F,.36,.46))
        {
            Pocket(End-F*.69,R);
            if(Rng.FRand()<.64)
            {
                const V Tie=End+Z*Rng.FRandRange(3.7f,6.4f);
                Kit.Add(TEXT("WyndIvy"),Tie,(-F).Rotation().Yaw,V(1.,1.58,Rng.FRandRange(1.5f,2.65f)));
                Kit.Add(TEXT("WyndIvy"),Tie-R*Side*.94-Z*.28,(-F).Rotation().Yaw,V(.81,1.09,1.41));
            }
        }
        const V Return=Plot.Origin+R*Side*(Plot.HalfWidth+.74)+F*2.67;
        if(Clear(Return,F,.53,.42)) Pocket(Return,F);
        if(Rural || Rng.FRand()<.49)
        {
            const double Size=Rng.FRandRange(.83f,1.06f);
            const bool Firewood=Rural || Rng.FRand()<.71;
            const FGoods& Load=Firewood?Logs:Casks;
            const double Offset=Load.Depth*.5*Size+.21;
            if(!Seat(Load,Back-F*Offset-R*(Side*1.39),-F,Size))
                Seat(Load,Plot.Origin+R*Side*(Plot.HalfWidth+Offset),R*Side,Size);
        }
    }

    // Short courts on both sides of town. Fit carts parallel to the verge,
    // and let water troughs and stalls face the bend. Keep a long gap between
    // recurring silhouettes even where several lanes meet at the same node.
    TArray<V> Stops;
    int Carts=0,Stalls=0;
    for(const auto& Way:Survey::Streets())
    {
        if(Way.Type>Survey::Close || Way.A.X>79. || Way.B.X>79.)continue;
        const V Along=(Way.B-Way.A).GetSafeNormal2D(),Across=Z^Along;
        const bool CartRoad=Way.Type==Survey::Cart;
        for(double Side:{-1.,1.})
        {
            const V Face=-Across*Side;
            const V P=FMath::Lerp(Way.A,Way.B,Rng.FRandRange(.09f,.52f))-Face*(Way.Half+1.73);
            if(Stops.ContainsByPredicate([&](const V& Stop){return V::DistSquared2D(P,Stop)<1024.;}))continue;
            if(CartRoad && Rng.FRand()>.36)continue;
            if(Carts<10 && (CartRoad || Rng.FRand()<.31) && Seat(Cart,P,Along*Side,.91))
                ++Carts;
            else if(!CartRoad && Stalls<6 && Rng.FRand()<.5 && Seat(Booth,P,Face,.89))
                ++Stalls;
            else if(!Seat(Rng.FRand()<.56?Basin:Casks,P,Face,Rng.FRandRange(.82f,1.04f))) continue;
            Stops.Add(P);
            Pocket(P-Face*1.18,Along);
        }
    }
    // The yards where streets split are often too narrow for a cart.
    // Look for an unobstructed verge with enough depth for a small stack.
    FRandomStream Stacks(51109);
    for(const auto& Plot:Plots)
    {
        if(Plot.HalfDepth>4.51 || Plot.Origin.X>75.)continue;
        const V F=Plot.Face;
        for(double Sign:{-1.,1.})
        {
            const V Out=(Z^F)*Sign;
            const V P=Plot.Origin+Out*(Plot.HalfWidth+.83)+F*Stacks.FRandRange(-.72f,2.12f);
            if(Survey::RoadDistance(P.X,P.Y)>5. ||
               Stops.ContainsByPredicate([&](const V& Other){return V::DistSquared2D(P,Other)<138.;})) continue;
            const double S=Stacks.FRandRange(.73f,.90f);
            if(Seat(Logs,P,Out,S) || Seat(Casks,P+F*1.21,Out,S) || Seat(Basin,P-F*1.6,Out,S))
                Stops.Add(P);
        }
    }
    // Leave a line of weathering below the returns of exposed gables.
    // Plant in drifts and interrupt them where the lane is trodden bare.
    FRandomStream Verge(3021);
    FRandomStream Laundry(74426);
    TArray<V> Lines;
    int Returns=0;
    for(const auto& Plot:Plots)
    {
        if(Plot.HalfDepth>4.51) continue;
        for(double Sign:{-1.,1.})
        {
            const V F=Plot.Face,A=(Z^F)*Sign,C=Plot.Origin+A*Plot.HalfWidth;
            const V Seed=C+F*Verge.FRandRange(-2.85f,2.9f);
            if(!Clear(Seed+A*.51,A,.32,.58) || Survey::RiverDistance(Seed.X,Seed.Y)<3.)continue;
            ++Returns;
            // Shallow brackets fit exposed gable walls. Check both ends
            // against the slope and leave adjacent roofs and lines clear.
            if(Plot.HalfDepth==4.5 && C.Z<58. && V::DistSquared2D(C,Wynd)>900. &&
               Laundry.FRand()<.28 && Clear(C+A*1.19,A,1.,2.55) &&
               !Lines.ContainsByPredicate([&](const V& Other){ return V::DistSquared2D(C,Other)<841.; }))
            {
                const V Rail=C+Z*4.46;
                bool HighEnough=true;
                for(double T:{-2.4,0.,2.4})
                {
                    const V Q=Rail+A*1.61+F*T;
                    if(Q.Z-Understory::FloorAt(Q.X,Q.Y)<4.04) HighEnough=false;
                }
                if(HighEnough)
                {
                    Kit.Add(Laundry.FRand()<.74?TEXT("ValeFaceHouseLine"):TEXT("ValeFaceDyeLine"),
                            Rail,A.Rotation().Yaw,V(.88,Laundry.FRandRange(.72f,.99f),.91));
                    Lines.Add(C);
                }
            }
            if(Verge.FRand()<.53)
            {
                const double Base=Understory::FloorAt(Seed.X,Seed.Y);
                const V At(Seed.X,Seed.Y,FMath::Max(Base+.8,Seed.Z+2.6)+Verge.FRandRange(.43f,2.3f));
                Kit.Add(TEXT("WyndIvy"),At+A*.048,A.Rotation().Yaw,V(1.,1.61,1.45));
                Kit.Add(TEXT("WyndIvy"),At+A*.095+F*.61-Z*.36,A.Rotation().Yaw,V(.86,1.24,1.97));
            }
            for(int J=0;J<22;++J)
            {
                const double T=Verge.FRandRange(-2.f,2.f);
                V P=Seed+F*T+A*Verge.FRandRange(.14f,.73f);
                if(FMath::Abs((P-C)|F)>Plot.HalfDepth+.16 || Survey::RoadDistance(P.X,P.Y)<.055)continue;
                V Up;
                P.Z=Understory::FloorAt(P.X,P.Y,&Up);
                if(Up.Z<.72 || FMath::Abs(P.Z-C.Z)>4.) continue;
                const auto Facing=FRotationMatrix::MakeFromZX(Up,FRotator(0.,Verge.FRandRange(0.f,360.f),0.).Vector()).Rotator();
                if(J==0 && Up.Z>.953)
                    Kit.Slope(TEXT("ValeGravel"),P-Z*.006,FRotationMatrix::MakeFromZX(Up,A).Rotator(),V(.65,.86,.82));
                else if(J<6)
                {
                    const double S=Verge.FRandRange(.086f,.264f);
                    // Rubble under a dripline breaks into small chips. A
                    // single low-detail fan takes the place of a boulder scan
                    // on shallow, stable ground. Keep the larger keystones.
                    if(J!=1 && S<.238 && Up.Z>.86)
                        Kit.Slope(TEXT("ValeSpall"),P-Up*(.05*S),Facing,V(S,.83*S,.68*S));
                    else
                        Kit.Slope(Rocks[J%3],P-Z*.23*S,Facing,V(S,.84*S,S*.74));
                }
                else if(J<10) Kit.Slope(Ferns[J%4],P-Z*.057,Facing,V(Verge.FRandRange(.39f,.92f)));
                else Kit.Slope(TEXT("WyndTuft"),P-Z*.026,Facing,V(Verge.FRandRange(.71f,1.43f)));
            }
        }
    }
    UE_LOG(LogTemp,Display,TEXT("VALE_RETURNS %d exposed walls"),Returns);
    UE_LOG(LogTemp,Display,TEXT("VALE_TRADE %d goods groups, %d roadside stops"),Occupied.Num(),Stops.Num());
}
}
