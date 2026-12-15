#include "Masonry.h"
#include "Workshop.h"

namespace Masonry
{
    void FVale::Crossings()
    {
        for(bool High:{false,true})
        {
            const V Centre=High?V(120,10,76):V(-178,15,10);
            const double Width=High?3.1:4.,Coping=High?1.10:.83;
            Kit.Add(High?TEXT("ValeHighArch"):TEXT("ValeMarketBridge"),Centre);
            Floor.Box(Centre-Z*.45,Width*2,74.2,.45,Stone);
            for(double Side:{-1.,1.})
            {
                const V Edge=Centre+X*(Width*Side);
                Blockers.Box(Edge-Z*.16,.53,74.,1.83,Stone);
                for(double Along:{-3.,-1.,1.,3.})
                {
                    const V Lamp=Edge+Y*(Along*(High?9.25:11.72))+Z*Coping;
                    Kit.Add(TEXT("WyndLantern"),Lamp,0.,V(High?1.48:1.18));
                    Lights.Add(Lamp+Z*.35-X*Side*.47);
                }
                // Leaves catch against the raised lip of the drains. Keep the
                // cartway clear and the growth restricted to the wet joints.
                for(double Bank:{-1.,1.})
                {
                    const V Toe=Edge+Y*(37.*Bank);
                    Kit.Add(TEXT("WyndPost"),Toe-Z*.04,0.,V(1.35,1.35,High?1.18:.94));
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
        const V Mill(-88.,2.35,Survey::Water(-88.)-.32);
        Kit.Add(TEXT("ValeMill"),Mill,128.);
        const V F=FRotator(0.,128.,0.).Vector(),R=Z^F;
        Blockers.Block(Mill-F*5.-Z*3.,F*5.,R*7.,23.,Stone);
        Blockers.Block(Mill+F*2.48,F*2.5,R*4.55,9.5,Stone);
        Plots.Add({Mill-F*5.,F,7.,5.});
        Lights.Add(Mill+F*.6-R*5.7+Z*7.);
    }

    void FVale::Landmarks()
    {
        const V Keep(226.,-167.,130.);
        for(const TCHAR* Name:{TEXT("ValeKeep"),TEXT("ValeKeepWard"),TEXT("ValeKeepGate")})
            Kit.Add(Name,Keep,180.);
        Blockers.Box(Keep+X*2.-Z*6.,5.3,24.,21.,Stone);
        Blockers.Box(Keep+X*31.5-Z*13.,55.,77.,77.,Stone);
        for(double Side:{-1.,1.})
        {
            for(double Along:{9.,55.}) Blockers.Round(Keep+X*Along+Y*Side*35.75-Z*5.,5.75,43.,Stone,Wall,24);
            const V Post=Keep+Y*Side*5.8;
            Lights.Add(Post-X*1.24+Z*2.08);
            const V Socket=Post-X*.91;
            Kit.Add(TEXT("WyndPost"),Socket,0.,V(1.5,1.5,1.26));
            Kit.Add(TEXT("WyndLantern"),Socket+Z*1.57,0,V(2.));
            Blockers.Box(Socket,.73,.73,1.96,Stone);
            WallRun(Keep+Y*Side*45.-X*5.,Keep+Y*Side*45.+X*58.,true);
        }
        // Forecourt, gate and the viable pack-road opening on the western flank.
        for(int I=-3;I<=3;++I)
        {
            // The courtyard terrain bed is level outside the survey road.
            // Expose the cambered edges without a step above the gate sill.
            const V P=Keep+Y*I*6.4+Z*.052;
            Pave(P-X*10.,P,6.4);
        }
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
            Blockers.Box(Sill-X*4.21-Z*.64,8.46,8.5,10.9,Stone);
            Lights.Add(Sill+X*1.01+Y*2.12+Z*(2.43*Scale.Z));
            Pave(Sill,Sill+X*5.65,8.52);
            Kit.Add(TEXT("WyndIvy"),Sill+Y*3.28+X*.13+Z*(4.12*Scale.Z),0.,V(1.,1.24,1.51));
            Kit.Add(TEXT("WyndLeaves"),Sill+X*1.52-Y*2.19-Z*.012,74.*I,V(1.21));
        }
        Kit.Add(TEXT("InnStores"),V(217.94,-202.82,130.044),0.,V(.92,.75,.84));
        Blockers.Box({218.48,-204.35,130.},.65,3.99,.82,Stone);
        // Catchment weeds and loose slate at the foot of the outer curtain.
        for(double Side:{-1.,1.})
        for(int I=0;I<9;++I)
        {
            const V P=Keep+X*(15.7+I*4.04)+Y*(Side*44.7);
            if(I%3!=1) Kit.Add(TEXT("WyndIvy"),P+Z*.84,-Side*90.,V(.92,1.72,.74));
            Kit.Add(I%2?TEXT("FernA"):TEXT("FernD"),P-Y*Side*.41-Z*.097,I*53.,V(.71+.13*(I%4)));
            if(I%3==0) Kit.Add(TEXT("MossRockC"),P-Y*Side*.73-Z*.12,I*143.,V(.5,.37,.38));
        }
        // Outer ward at the last hairpin. A deep masonry revetment follows
        // the bank, with a half-round lookout over the lower approach.
        const V Elbow(189.,-193.,127.85),Turn(199.,-177.,127.85);
        WallRun({190.,-205.,127.85},Elbow,true);
        WallRun(Elbow,Turn,true);
        WallRun(Turn,{201.,-168.,127.85},true);
        const V Watch(189.,-197.,125.);
        Kit.Add(TEXT("ValeTurret"),Watch,161.,V(.9,.9,.85));
        Blockers.Round(Watch-Z*15.,3.1,24.,Stone,Wall,24);
        for(int I=0;I<5;++I)
        {
            const V P=FMath::Lerp(Elbow,Turn,.035+.2*I);
            Kit.Add(TEXT("WyndIvy"),P+V(-.24,.15,.83),148.,V(1.56,2.27,2.9-.37*I));
            if(I%2==0)
            {
                Kit.Add(TEXT("WyndLantern"),P+Z*.9,150.,V(1.4));
                Lights.Add(P+V(-.55,.36,1.44));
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
            const V Base(N,E,Survey::Elevation(N,E));
            if(Survey::RoadDistance(N,E)<.9) continue;
            if(I%3==0)
            {
                const double Size=Scree.FRandRange(.72f,1.85f);
                Kit.Add(I%2?TEXT("MossRockA"):TEXT("MossRockC"),Base-Z*.32*Size,I*79.,V(Size));
            }
            else Kit.Add(I%2?TEXT("FernC"):TEXT("FernB"),Base-Z*.085,I*73.,V(Scree.FRandRange(.85f,1.55f)));
        }
        // Crown stair wraps the east side. The massive retaining wall keys
        // into the rock. A separate continuous ramp carries the collision.
        const V Foot(201.,-115.,130.),Top(294.,-115.,179.);
        Pave({199,-120,130.052},{199,-113,130.052},4.);
        Pave(Foot,Top,4.24,true,true);
        // Seat each forged foot normal to the pitching coping. Both runs
        // stop before the landing, leaving the full width for the turn.
        const V Flight=Top-Foot;
        const FRotator RailAngle=Flight.Rotation();
        const V Plinth=RailAngle.RotateVector(Z*.912);
        const int Links=FMath::RoundToInt(Flight.Size()/3.);
        for(double Side:{-1.,1.})
        for(int I=0;I<Links;++I)
        {
            Kit.Slope(TEXT("ValeRail"),Foot+Y*(Side*2.12)+Plinth+Flight*((I+.5)/Links),
                RailAngle,V(Flight.Size()/(3.*Links),1.,1.));
            if((I+(Side<0.?1:3))%5==0)
            {
                const V Joint=Foot+Y*(Side*2.385)+Plinth+Flight*((I+.45)/Links);
                Kit.Slope(TEXT("WyndIvy"),Joint,FRotator(0.,90.*Side,RailAngle.Pitch*Side),
                    V(.94,1.41,1.57+.31*(I%4)));
            }
        }
        Pave(Top,{304.,-115.,179.},4.24);
        WallRun(Top+Y*2.12,{304.,-112.88,179.},true);
        WallRun(Top-Y*2.12,{304.,-117.12,179.},true);
        WallRun({304.,-117.12,179.},{304.,-112.88,179.},true);
        const V End(304.,-115.,179.);
        for(double Side:{-1.,1.})
        {
            const V Offset=Y*Side*2.;
            for(auto Pair:{TPair<V,V>(Foot,Top),TPair<V,V>(Top,End)})
            {
                const V A=Pair.Key+Offset,B=Pair.Value+Offset;
                const V C(B.X,B.Y,91.),D(A.X,A.Y,91.);
                if(Side>0) Trim.Quad(A,B,C,D,Stone,13);
                else Trim.Quad(B,A,D,C,Stone,13);
                Blockers.Quad(A,B,C,D,Stone);
                Blockers.Quad(B,A,D,C,Stone);
            }
        }
        Trim.Quad(End+Y*2.,End-Y*2.,End-Y*2.-Z*80.,End+Y*2.-Z*80.,Stone,13);
        for(int I=0;I<4;++I)
        {
            const V P=Foot+(Top-Foot)*(.13+I*.205)-Y*6.58-Z*5.3;
            Kit.Add(TEXT("ValeTurret"),P,0,V(1.,1.,1.+.025*I));
            Blockers.Round(P-Z*23.,3.42,34.,Stone,Wall,24);
            Kit.Add(TEXT("WyndLantern"),P+Y*4.46+Z*6.24,0.,V(1.12));
            Lights.Add(P+Y*5.+Z*6.6);
        }
        for(int I=0;I<=10;++I)
        {
            V P=Foot+(Top-Foot)*(I*.10);
            P.Z-=19.;
            Kit.Add(I%2?TEXT("ValeCragB"):TEXT("ValeCragC"),P-Y*7.,90.,V(1.18,1.14,1.96));
            // Offset shelves below the exposed east face soften its long
            // straight foundation without intruding onto the stairs.
            if(I>=4)
                Kit.Slope(I%3?TEXT("ValeCragA"):TEXT("ValeCragC"),P+Y*1.55-Z*(7.1+I*.53),
                    FRotator(-6.+I,82.+(I%3)*7.,I%2?8.:-12.),V(1.45,1.13,1.61+.042*I));
        }
        for(int I=0;I<4;++I)
        {
            const V P(204.-I*15.,-86.+I*8.8,121.-I*13.);
            Kit.Add(TEXT("ValeTurret"),P,0.,V(.95-.035*I));
            Blockers.Round(P-Z*22.,3.38,33.,Stone);
            if(I) WallRun(P,P+V(15.,-8.8,13.),true);
        }

        const V Door(123.,139.,82.);
        for(const TCHAR* Name:{TEXT("ValeOrraNave"),TEXT("ValeOrraAisles"),TEXT("ValeOrraWest"),
                                TEXT("ValeOrraBell"),TEXT("ValeOrraSpires"),TEXT("ValeOrraCross")})
            Kit.Add(Name,Door,-90.);
        Blockers.Box(Door+Y*9.-Z*6.,48.,18.65,78.,Stone);
        Blockers.Box(Door+Y*48.-Z*6.,39.,61.,56.,Stone);
        Blockers.Box(Door+Y*55.-Z*6.,60.,20.,57.,Stone);
        Blockers.Round(Door+Y*78.-Z*6.,15.,53.,Stone,Wall,32);
        for(double Side:{-1.,1.})
        {
            for(double J:{6.,10.,18.,23.}) Blockers.Box(Door+X*(Side*J)-Y*1.4,2.,3.,37.,Stone);
            for(double Along=20.;Along<78.;Along+=7.5)
                Blockers.Box(Door+X*Side*22.+Y*Along-Z*3.,8.,1.5,25.,Stone);
            Lights.Add(Door+X*Side*7.22-Y*2.6+Z*4.38);
        }
        Floor.Quad(Door-X*6.15-Y*6.5,Door+X*6.15-Y*6.5,Door+X*6.15-Y*2.6+Z*1.35,Door-X*6.15-Y*2.6+Z*1.35,Stone);
        Floor.Box(Door-Y*1.3,12.3,2.6,1.35,Stone);
        for(int I=-3;I<=3;++I)
        {
            const V P=Door+X*6.4*I+Z*.052;
            Pave(P-Y*10.5,P-Y*3.,6.4);
        }
        // Two runs of tracery frame the west door. Leave the south lane
        // and the fork to the cliff path clear of the enclosed courts.
        for(double Side:{-1.,1.})
        {
            const V Entry(123.+Side*6.,112.,81.17),Corner(Entry.X,124.,81.86);
            const V Wing=Corner+X*Side*(Side>0?23.:16.);
            WallRun(Entry,Corner,true);
            WallRun(Corner,Wing,true);
            for(int I=0;I<4;++I)
            {
                const V Footing=FMath::Lerp(Entry,Corner,(I+.5)*.25);
                Kit.Slope(TEXT("ValeRail"),Footing+Z*.914,(Corner-Entry).Rotation(),V(1.002,1.,1.));
            }
            for(const V& Pier:{Entry,Corner,Wing})
            {
                Kit.Add(TEXT("WyndLantern"),Pier+Z*.91,-90.,V(1.72));
                Lights.Add(Pier+Z*1.46);
            }
            for(int I=0;I<11;++I)
            {
                const V P=FMath::Lerp(Corner,Wing,(I+.5)/11.);
                if(I%3!=2) Kit.Add(TEXT("WyndIvy"),P-Y*.27+Z*.85,-90.,V(.85,1.15,.86+.25*(I%4)));
                const V Q=P-Y*(.7+.26*(I%3));
                Kit.Add(I%2?TEXT("FernA"):TEXT("FernB"),V(Q.X,Q.Y,Survey::Elevation(Q.X,Q.Y)-.06),I*147.,V(.91));
            }
        }
        const V Yard(146.,258.,82.);
        Kit.Add(TEXT("ValeYard"),Yard);
        for(double Side:{-1.,1.})
            Blockers.Box(Yard+X*Side*21.5-Z*.25,.6,33.,2.,Stone);
        Blockers.Box(Yard+Y*16.5-Z*.25,43.,.6,2.,Stone);
        Blockers.Box(Yard-Y*16.5+X*4.-Z*.25,35.,.6,2.,Stone);
        Blockers.Box(Yard-Y*16.5-X*19.5-Z*.25,4.,.6,2.,Stone);
        for(int I=-9;I<=18;I+=3)
        for(int J=-12;J<=13;J+=5)
        {
            if(I>=0 && I<=6 && (J==-2||J==3)) continue;
            Blockers.Box(Yard+X*I+Y*J,1.04,.56,1.18,Stone);
        }
        Blockers.Box(Yard+X*3.+Y*.5,1.8,3.4,1.4,Stone);
        for(int I=0;I<16;++I)
            Kit.Add(I%2?TEXT("FernA"):TEXT("FernB"),Yard-X*(17.+FMath::Sin(double(I)))+Y*(I*1.8-14.),I*32.,V(.68));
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
            Kit.Add(TEXT("WyndPost"),P,0,V(1.49,1.49,1.22));
            if(I%4==0)
            {
                Kit.Add(TEXT("WyndLantern"),P+Z*1.52,0.,V(1.35));
                Lights.Add(P-X*.29+Z*1.96);
            }
            if(I%3!=1) Kit.Add(TEXT("WyndIvy"),P-X*.27+Y*1.7+Z*.9,180.,V(1.4,1.8,.68));
            Kit.Add(I%2?TEXT("FernB"):TEXT("FernD"),P-X*.59+Y*1.55-Z*.084,I*37.,V(.89+.12*(I%4)));
            Kit.Add(TEXT("WyndLeaves"),P-X*1.77+Z*.05,33.*I,V(1.08));
        }
        // The lee of the kirkyard wall stays damp. Clusters taper off at
        // the gate and leave a clear path between the older grave markers.
        for(int I=0;I<18;++I)
        {
            const V P=Yard+X*(-9.45+I*1.56)+Y*(14.94+.71*FMath::Sin(I*3.68));
            Kit.Add(I%2?TEXT("FernA"):TEXT("FernC"),P-Z*.09,I*137.,V(.77+.16*(I%5)));
            Kit.Add(TEXT("WyndTuft"),P-Y*.54-Z*.03,I*93.,V(1.27));
            if(I%4==1) Kit.Add(TEXT("MossRockC"),P+Y*.32-Z*.18,I*31.,V(.53,.41,.37));
        }
    }
}
