#include "Survey.h"
#include "Async/ParallelFor.h"

namespace Survey
{
    // Survey stations are given as east, south, height from the north-west map corner.
    // The same polylines cut the hillsides and guide the stones, plots and map.
    static TArray<FStreet> ReadPlan()
    {
        TArray<FStreet> Plan;
        auto Lane=[&](EWay Type,std::initializer_list<FVector> Stations)
        {
            constexpr double Widths[]={3.25,2.56,2.32,1.59,1.26,1.66};
            FVector Last(0.);
            bool Start=true;
            for(FVector P:Stations)
            {
                const FVector Here(500.-P.Y,P.X-500.,P.Z);
                if(!Start) Plan.Add({Last,Here,Type,Widths[Type]});
                Last=Here;
                Start=false;
            }
        };
        Lane(Main, {{478,678,10},{472,678,10},{444,688,11},{414,677,13},{397,653,16},{370,637,19},{353,614,27},{322,607,30},{307,586,33},{309,561,40}});
        Lane(Main, {{309,561,40},{310,548,40.25},{312,524,47},{256,515,48},{250,491,51},{284,475,55},{317,469,64},{333,443,68},{307,432,78},{273,415,82},{247,386,87},{242,361,90},{257,347,93},{302,357,98},{338,346,102},{308,318,114},{290,318,116},{288,310,117},{292,305,119},{314,300,126},{333,287,130}});
        Lane(Main, {{333,287,130},{380,299,130},{384,303,130},{390,303,130},{398,292,125},{402,290,123},{404,294,122},{409,310,114},{387,326,111},{364,347,100},{400,355,95},{431,344,83},{448,353,81},{452,371,78},{473,380,76}});
        Lane(Main, {{547,380,76},{568,370,78},{594,369,80},{608,377,81},{627,377,82}});
        Lane(Main, {{627,377,82},{632,404,82},{639,409,82},{661,426,77},{695,432,74},{724,450,71},{727,466,69},{694,475,59},{647,463,55},{624,470,52},{601,490,43},{608,512,41},{639,518,38},{672,536,34},{686,556,27},{654,582,24}});
        Lane(Main, {{654,582,24},{632,593,22},{627,613,20},{593,630,17},{580,665,13},{552,678,10}});
        Lane(Cart, {{0,715,42},{70,709,42},{139,670,43},{185,666,38},{245,681,30},{296,661,24},{335,664,22},{370,637,19}});
        Lane(Cart, {{354,1000,13},{334,936,14},{342,898,15},{314,853,17},{307,821,19},{327,769,20},{354,746,21},{373,700,18},{397,653,16}});
        Lane(LaneWay, {{657,739,12},{641,690,9},{606,676,9},{580,665,13}});
        Lane(Cart, {{1000,816,26},{932,810,22},{848,777,17},{824,748,15},{752,731,14},{710,745,13},{657,739,12}});
        Lane(Cart, {{923,1000,27},{900,922,23},{889,861,20},{848,777,17}});
        Lane(LaneWay, {{245,681,30},{222,630,34},{259,600,34},{307,586,33}});
        Lane(LaneWay, {{307,586,33},{363,574,32},{390,590,27},{419,626,21},{397,653,16}});
        Lane(LaneWay, {{414,677,13},{426,654,12},{450,642,13},{469,606,13},{467,573,18}});
        Lane(LaneWay, {{363,574,32},{355,546,38},{375,521,41},{411,526,36},{442,552,27},{431,586,21},{390,590,27}});
        Lane(LaneWay, {{370,637,19},{384,611,23},{390,590,27}});
        Lane(LaneWay, {{469,606,13},{431,586,21}});
        Lane(LaneWay, {{444,688,11},{413,716,14},{373,700,18}});
        Lane(LaneWay, {{312,524,47},{352,532,43},{355,500,52},{317,469,64}});
        Lane(LaneWay, {{333,443,68},{353,431,71},{388,412,75},{428,413,74},{452,371,78}});
        Lane(LaneWay, {{686,556,27},{718,572,28},{726,612,25},{692,639,21},{676,673,16},{641,690,9}});
        Lane(LaneWay, {{641,690,9},{625,654,11},{593,630,17}});
        Lane(LaneWay, {{593,630,17},{571,610,17},{577,568,25},{608,512,41}});
        Lane(LaneWay, {{654,582,24},{632,554,29},{592,547,32}});
        Lane(LaneWay, {{692,639,21},{651,631,16},{627,613,20}});
        Lane(LaneWay, {{651,631,16},{641,690,9}});
        Lane(Cart, {{694,475,59},{709,483,60},{757,493,64},{815,474,66},{845,445,68},{910,461,69},{1000,440,71}});
        Lane(Cart, {{752,731,14},{791,703,19},{817,666,23},{795,608,32},{813,553,44},{757,493,64}});
        Lane(LaneWay, {{632,404,82},{647,407,82},{687,410,82},{708,410,82},{718,407,82},{739,406,82},{770,390,74},{787,422,70},{757,493,64}});
        Lane(Cart, {{139,670,43},{100,614,50},{126,562,56},{162,528,61},{129,488,67},{91,472,71},{78,423,77},{105,379,83},{157,361,89},{147,326,93},{97,304,99},{95,276,102},{130,251,106},{174,234,111},{185,197,115},{223,177,120},{240,200,123},{254,245,128}});
        Lane(Trail, {{130,251,106},{161,278,104},{187,327,97},{242,361,90}});
        Lane(Ledge, {{770,390,74},{782,376,81},{783,331,82},{755,322,83},{799,301,86},{851,263,90},{850,224,93},{817,202,97},{771,219,100},{747,198,102},{710,182,105},{660,211,99},{626,244,94},{581,259,90},{577,278,89},{581,323,84},{568,370,78}});
        Lane(Trail, {{342,898,15},{401,860,13},{423,787,12},{413,716,14}});
        Lane(Trail, {{185,666,38},{204,736,32},{239,791,27},{307,821,19}});
        Lane(Trail, {{500,1000,2},{495,939,5},{463,903,10},{401,860,13}});
        Lane(Trail, {{157,361,89},{190,397,79},{171,453,67},{220,475,58},{250,491,51}});
        Lane(Trail, {{335,664,22},{325,707,22},{354,746,21}});
        Lane(Trail, {{900,922,23},{813,898,18},{751,853,16},{724,789,15},{657,739,12}});
        Lane(Trail, {{771,219,100},{770,147,107},{715,95,116},{696,50,122},{708,0,129}});
        Lane(Trail, {{851,263,90},{917,286,91},{946,346,81},{914,392,77},{845,445,68}});
        Lane(Trail, {{130,251,106},{141,195,113},{123,141,125},{54,109,132},{0,114,135}});
        Lane(Trail, {{580,665,13},{575,716,10},{554,775,8},{571,824,7},{637,855,9},{710,884,12},{751,853,16}});
        Lane(Trail, {{848,777,17},{871,714,23},{901,667,28},{943,644,32},{1000,629,35}});
        Lane(Close, {{467,573,18},{442,552,27}});
        Lane(Close, {{467,573,18},{431,586,21}});
        Lane(Close, {{469,606,13},{483,637,11},{472,678,10}});
        Lane(Close, {{419,626,21},{450,642,13}});
        Lane(Close, {{335,664,22},{322,607,30}});
        Lane(Close, {{353,614,27},{363,574,32}});
        Lane(Close, {{256,515,48},{216,566,43},{259,600,34}});
        Lane(Close, {{373,700,18},{335,664,22}});
        Lane(Close, {{442,552,27},{400,504,41},{355,500,52}});
        Lane(Close, {{355,500,52},{388,412,75}});
        Lane(Close, {{400,504,41},{426,457,58},{428,413,74}});
        Lane(Close, {{375,521,41},{355,500,52}});
        Lane(Close, {{571,610,17},{632,593,22}});
        Lane(Close, {{632,554,29},{639,518,38}});
        Lane(Close, {{654,582,24},{692,639,21}});
        Lane(Close, {{571,610,17},{560,650,13},{552,678,10}});
        Lane(Close, {{718,572,28},{754,547,44},{757,493,64}});
        Lane(Close, {{726,612,25},{795,608,32}});
        Lane(Close, {{695,432,74},{718,418,80},{718,407,82}});
        Lane(Close, {{641,690,9},{681,706,10},{710,745,13}});
        Lane(Close, {{813,553,44},{866,579,37},{901,667,28}});
        Lane(Close, {{220,475,58},{191,540,47},{222,630,34}});
        // Processional steps climb back to the west porch from the
        // sheltered side of the bridge road, framing the rose window.
        Lane(Close, {{568,370,78},{571,384,76},{580,388,75.45},{601,380,80.5},{608,377,81}});
        // Leave the Crown terrace to the north. Across the saddle, take
        // the right fork to pass beneath the overhang facing St Orra's.
        Lane(Ledge, {{385,196,179},{385,181,179},{401,165,172},{431,173,165},
                     {447,206,158},{475,239,152},{492,252,151},{506,255,151},
                     {527,257,152},{537,253,153},{540,246,154},{538,231,152},
                     {522,215,149},{508,191,151},{474,164,157},{449,157,161},{431,173,165}});
        return Plan;
    }

    const TArray<FStreet>& Streets()
    {
        static const auto Plan=ReadPlan();
        return Plan;
    }

    const TArray<TArray<FVector>>& Hollows()
    {
        static const auto Routes=[]
        {
            TArray<TArray<FVector>> Walks;
            auto Way=[&](std::initializer_list<FVector> Stops)
            {
                auto& Line=Walks.AddDefaulted_GetRef();
                for(auto P:Stops) Line.Emplace(500.-P.Y,P.X-500.,P.Z);
            };
            const FVector Hewers(72,273,90),Vault(91,220,91),Loft(84,178,106);
            const FVector Mere(128,272,78),Tally(169,263,91);
            // Cart Door, the descent through the fallen roof, then the upper walk.
            Way({{97,304,99},{92,304,99},{85,309,97},{80,309,96},{76,305,95},
                {78,298,94},{76,294,93},{70,294,92},{65,298,91},{61,295,90},
                {61,287,90},{68,282,90},Hewers});
            Way({Hewers,{73,262,90},{68,255,90},{61,253,90.5},{60,246,91},{66,239,91},
                {75,237,91},{76,231,91},{81,225,91},Vault});
            Way({Vault,{86,209,92},{74,203,95},{65,201,96},{61,195,98},{65,188,100},
                {72,188,102},{76,182,104},Loft});
            Way({Loft,{96,174,107},{104,180,108},{104,186,109},{111,187,110},{115,193,111.5},
                {124,195,112.5},{131,195,113},{141,195,113}});
            // The Ward passage opens directly onto the lower hillside.
            Way({Vault,{103,214,91},{109,207,92},{121,207,93},{126,214,94},{138,212,94},
                {143,219,94},{141,228,93},{150,235,92},{160,236,92},{166,245,91},{165,254,91},Tally});
            Way({Tally,{180,266,91},{185,273,92},{183,282,92},{190,288,93},{203,285,94},
                {207,291,95},{201,299,96},{201,311,96.5},{194,320,97},{187,327,97}});
            // All three approaches touch the same shallow limestone shelf.
            Way({Hewers,{83,273,90},{89,280,89},{89,288,88},{98,290,87},{106,285,85},
                {108,277,83},{116,271,78.42},Mere});
            Way({Mere,{131,261,78.42},{126,252,82},{117,251,83},{112,243,85.5},{102,241,87},{96,235,89},Vault});
            Way({Mere,{140,275,78.42},{147,282,83},{155,280,85},{156,271,88},{162,265,90},Tally});
            Way({Tally,{176,253,92},{187,250,92},{193,243,93},{191,234,93},{184,231,94},
                {180,223,94},{185,213,94}});
            return Walks;
        }();
        return Routes;
    }

    // River cross sections use northing, centreline and half-width. A cubic curve
    // prevents the current and bank texture from kinking at the survey stations.
    struct FRiverSection
    {
        double North;
        FVector Bed;
        double Centre() const {return Bed.Y+1.1*Noise(North,51.,14.);}
        double HalfWidth() const {return Bed.Z+1.4*Noise(North,-27.,12.);}
    };

    static FRiverSection River(double X)
    {
        static const FVector Bed[]={{-500,33,21},{-444,47,22},{-391,28,19},{-328,-27,20},{-287,-31,19},{-216,7,21},{-178,15,19},{-117,13,16},{-52,21,14},{20,10,12},{68,-3,10},{120,10,8.5},{155,16,8},{230,53,10},{287,67,12},{346,42,13},{385,-11,14},{432,-35,16},{500,-11,17}};
        constexpr int32 End=UE_ARRAY_COUNT(Bed)-1;
        int I=0;
        while(I<End-1 && X>Bed[I+1].X) ++I;
        const FVector A=Bed[FMath::Max(0,I-1)], B=Bed[I], C=Bed[I+1], D=Bed[FMath::Min(End,I+2)];
        const double T=FMath::Clamp((X-B.X)/(C.X-B.X),0.,1.);
        return {X,B+.5*T*(C-A+T*(2.*A-5.*B+4.*C-D+T*(-A+3.*B-3.*C+D)))};
    }
    double Channel(double X){return River(X).Centre();}
    double Radius(double X){return River(X).HalfWidth();}
    double Water(double X){return (500.+X)*.011+7.18*Fade(-165.,120.,X);}
    double RiverDistance(double X,double Y)
    {
        const auto Section=River(X);
        return FMath::Abs(Y-Section.Centre())-Section.HalfWidth();
    }
    FVector Quay(double N,double Bank,double Datum)
    {
        const auto Section=River(N);
        return {N,Section.Centre()+Bank*(Section.HalfWidth()+.75),Datum+(N+178.)*.042};
    }

    namespace Falls
    {
        double Axis(double N)
        {
            return -14.8+17.1*Fade(512.,538.,N)+9.5*Fade(542.,584.,N)
                -21.*Fade(581.,626.,N)+26.*Fade(621.,674.,N)
                +Fade(540.,570.,N)*(4.4*Noise(N,33.,24.)+2.1*Noise(N,45.,12.));
        }
        double Width(double N)
        {
            return 8.6+2.5*Fade(512.,521.,N)-4.2*Fade(523.,537.,N)
                -.9*Fade(555.,650.,N)+1.2*Noise(N,16.,15.);
        }
        double Level(double N)
        {
            if(N<LowerLip) return Water(N);
            if(N<UpperLip) return 87.+.062*(N-LowerLip);
            return 148.+.103*(N-UpperLip)+2.9*Fade(569.,583.,N)+5.2*Fade(611.,621.,N);
        }
        // Shape the two benches only north of the map edge. The lip stations
        // coincide with rows on Valley's expanding mesh, keeping the water on
        // the last high row and leaving a free face below each overhang.
        static double Headwall(double N,double E,double Hill)
        {
            if(N<=500. || N>Spring+30. || FMath::Abs(E)>79.) return Hill;
            const double Fold=Noise(N,E,7.6), Break=Noise(E,N,3.2);
            const double D=FMath::Abs(E-Axis(N)), Margin=D-Width(N);
            const double Rib=Fade(-1.,8.,Margin);
            const double S=N+(2.5*Fold+1.45*Break)*Rib;
            const double Up=Fade(503.,LowerLip,S), High=Fade(528.,UpperLip,S);
            const double Low=FMath::Lerp(Water(N),87.+.062*(N-LowerLip),Up);
            const double Bed=FMath::Lerp(Low,Level(FMath::Max(N,UpperLip)),High);
            const double Rim=FMath::Max(Hill,Bed+8.+10.*Fold+5.*Break);
            const double Bank=Fade(-2.2,3.3,Margin+1.15*Fold);
            const double Cut=Bed-1.68+.28*Break+Bank*(3.2+1.42*Fold)+
                4.1*Fade(Spring-23.,Spring,N);
            const double Shelf=FMath::Lerp(Cut,Rim,Fade(.4,24.+5.*Fold,Margin));
            const double Weight=Fade(500.,505.,N)*Fade(Spring+23.,Spring-4.,N)
                *Fade(50.,26.,D);
            return FMath::Lerp(Hill,Shelf,Weight);
        }
    }

    namespace
    {
        struct FCell {float Level=0.f,Clear=128.f;};
        constexpr int Size=1001;

        // Preserve the full bench under the service passage and the gate paving,
        // including when the western slope is eroded in a later pass.
        double KeepBench(double X,double Y)
        {
            const double Rim=FMath::Max(FMath::Abs(X-249.)-43.,FMath::Abs(Y+168.)-46.);
            return 1.-Fade(0.,14.,Rim);
        }

        double Hill(double X,double Y)
        {
            const double Outer=FMath::Max(FMath::Abs(X),FMath::Abs(Y));
            const double Rim=Fade(495.,1350.,Outer);
            const double Rock=Noise(X,Y,45.)*11.+Noise(X,Y,18.)*4.+Noise(X,Y,7.)*1.5;
            const double Hills=FMath::Max(9.,34.+24.*Noise(X,Y,240.)+9.*Noise(X,Y,79.));
            const double Bench=FMath::Lerp(130.,82.,Fade(-45.,20.,Y));
            const double Shelf=Fade(-220.,115.,X);
            const double Dale=FMath::Lerp(8.+Hills*Fade(46.,346.,FMath::Abs(Y)),Bench,Shelf);
            double H=Dale+Rock*(.28+Shelf*.63);
            if(X>240.) H+=Fade(240.,500.,X)*(Hills+28.+46.*Noise(X,Y,153.));
            if(Rim>0.)
            {
                // Broken parallel ridges, with softer shoulders below the rocky tops.
                // Warp in metres before folding the noise so that channels meet in
                // shallow saddles instead of making an array of pointed summits.
                const double U=.81*X+.586*Y+114.*Noise(X,Y,416.);
                const double V=.81*Y-.586*X+68.*Noise(Y,X,266.);
                const double Spine=Noise(U,V*.64,368.)+.32*Noise(U,V*.72,123.);
                const double Ridge=FMath::Clamp(1.-1.53*FMath::Sqrt(.002+Spine*Spine),0.,1.);
                const double Basin=Noise(X-372.,Y+104.,545.);
                double Crest=90.+180.*Ridge*Ridge+175.*Basin+41.*Noise(U,V,147.);
                Crest+=Ridge*(23.*Noise(U,V,70.)+11.*Noise(V,U,39.));
                // Beyond the walkable valley, cut subsidiary spurs along the
                // strike of the ridge. A broad glen gathers the shorter
                // channels, leaving occasional shoulders below the skyline.
                if(Outer>560.)
                {
                    const double Flank=U+39.*Noise(V,U,171.);
                    const double Spur=Noise(Flank,V*.47,134.)+.16*Noise(Flank,V*.7,75.);
                    const double Rib=Fade(.76,.02,FMath::Abs(Spur));
                    const double Glen=Fade(.35,.03,FMath::Abs(Noise(Flank+69.,V*.53,238.)));
                    const double Drop=Fade(52.,216.,Crest);
                    Crest+=Fade(560.,960.,Outer)*Drop*((Rib-.46)*(9.+19.*Ridge)
                        -Glen*(14.+9.*Ridge)+4.*Noise(U+V*.23,V,71.));
                }
                H+=Rim*FMath::Max(28.,Crest)+Fade(1380.,1900.,Outer)*(76.+98.*Basin);
            }
            return H;
        }

        // Splat each segment into a one-metre grid once. Queries from the forest,
        // collision, the chart and the sound system then have constant cost.
        struct FSurveyGrid
        {
            TArray<FCell> Cells;
            // Each worker owns a row. Keep the plan order so overlapping lanes
            // have the same weights and nearest-segment tie breaks.
            static void BlendRoads(int X,const TArray<FStreet>& Plan,FCell* Row,FVector2f* Blend)
            {
                const auto Lo=[](double a,double b){return FMath::Max(-500,FMath::FloorToInt(FMath::Min(a,b))-61);};
                const auto Hi=[](double a,double b){return FMath::Min(500,FMath::CeilToInt(FMath::Max(a,b))+61);};
                for(const FStreet& S:Plan)
                {
                    if(X<Lo(S.A.X,S.B.X) || X>Hi(S.A.X,S.B.X)) continue;
                    const FVector2D A(S.A),B(S.B),D=B-A;
                    const double Inv=1./D.SizeSquared();
                    for(int Y=Lo(A.Y,B.Y);Y<=Hi(A.Y,B.Y);++Y)
                    {
                        const FVector2D P(X,Y);
                        const double T=FMath::Clamp(((P-A)|D)*Inv,0.,1.);
                        const double Gap=(P-A-T*D).Size()-S.Half;
                        if(Gap>56.) continue;
                        auto& C=Row[Y+500];
                        const double Z=FMath::Lerp(S.A.Z,S.B.Z,T);
                        const float W=float(FMath::Square(1.-Fade(0.,56.,Gap))/(1.+Gap*Gap*.009));
                        Blend[Y+500]+=FVector2f(W*Z,W);
                        if(Gap<C.Clear){C.Clear=Gap;C.Level=Z;}
                    }
                }
            }

            FSurveyGrid()
            {
                Cells.SetNum(Size*Size);
                const auto& Plan=Streets();
                ParallelFor(TEXT("SurveyHeights"),Size,8,[this,&Plan](int Row)
                {
                    const int X=Row-500;
                    FCell* const Line=Cells.GetData()+Row*Size;
                    FVector2f Blend[Size];
                    FMemory::Memzero(Blend);
                    BlendRoads(X,Plan,Line,Blend);
                    const auto Section=River(X);
                    const double Flow=Water(X), Mid=Section.Centre(), Spread=Section.HalfWidth();
                    const double Rise=Fade(-115.,85.,X);
                    const double Valley=(1.-Fade(63.,188.,X))*Fade(-225.,-136.,X);
                    const double Gorge=Fade(13.,110.,X)*(1.-Fade(130.,208.,X));
                    const double Mouth=FMath::Lerp(34.,26.,Fade(27.,116.,X));
                    const double Ford=1.-Fade(11.,36.,FMath::Abs(X-FordNorth));
                    for(int Y=-500;Y<=500;++Y)
                    {
                        auto& C=Line[Y+500];
                        const auto B=Blend[Y+500];
                        const double R=FMath::Abs(Y-Mid)-Spread;
                        double H=Hill(X,Y);
                        if(B.Y>0.) H=FMath::Lerp(H,double(B.X/B.Y),B.Y/(B.Y+.085));
                        // The two sides of a hairpin can be ten metres apart in
                        // height. Lose the nearest-lane bias before the divide,
                        // where the weighted grades of both roads must meet.
                        const double Bends=Fade(100.,150.,X)*Fade(-50.,-86.,Y);
                        H=FMath::Lerp(double(C.Level),H,Fade(.55,12.-8.5*Bends,C.Clear));
                        const double Roughness=Noise(X,Y,9.);
                        const double ShelfNoise=Noise(X,Y,36.);
                        const double Shelf=FMath::Lerp(13.,25.,Rise)+13.*ShelfNoise+4.*Roughness;
                        double EdgeHeight=Flow-1.8+R*.19;
                        H=FMath::Lerp(EdgeHeight,FMath::Max(Flow+1.,H),Fade(-2.,FMath::Max(6.,Shelf),R));
                        // The burgh rises in terraces from the working waterfront. Keep the
                        // ravine open to the sky between the two bridge abutments.
                        const double Cross=FMath::Abs(Y-10.);
                        const double TerraceWeight=Valley*(1.-Fade(63.,125.,R));
                        if(TerraceWeight>0.)
                        {
                            const double Terrace=Flow+6.3+FMath::Max(0.,X+138.)*.069+
                                FMath::Max(0.,R-14.)*(.43+.24*Rise)+2.2*Noise(X,Y,21.);
                            H=FMath::Lerp(H,FMath::Min(H,Terrace),TerraceWeight);
                        }
                        const double Quay=FMath::Max(FMath::Abs(X+112.)-56.,FMath::Abs(Y-18.)-34.);
                        if(Quay<15.) {
                            const double Walk=10.+(X+178.)*.042;
                            const double Lip=1.-Fade(-1.,2.2,R);
                            const double ShelfZ=FMath::Lerp(Walk,Flow+.18*R-1.8,Lip);
                            H=FMath::Lerp(H,ShelfZ,1.-Fade(0.,14.,Quay));
                        }
                        const double Under=Flow-2.+.29*R+3.*Roughness;
                        H=FMath::Lerp(H,FMath::Min(H,Under),Gorge*(1.-Fade(Mouth-6.,Mouth+7.,Cross)));
                        // Drop the hillside on the river side of the cathedral walk.
                        const double CliffEdge=81.-.089*(X-177.)-Y;
                        H=FMath::Lerp(H,FMath::Min(H,Flow+13.+.6*R),Fade(2.,13.,CliffEdge)*
                            Fade(137.,169.,X)*(1.-Fade(219.,252.,X)));
                        // Leave the river open under the western bluff. Only the
                        // rim is levelled to the path below, the summit stays rough.
                        if (X>172 && X<397 && Y>-122 && Y<Mid && R>4.)
                        {
                            const double Warp=Noise(X,Y,16.)*4.+Noise(X,Y,5.)*1.65;
                            const double Foot=Fade(172.,230.,X)*Fade(-122.,-74.,Y)
                                            *(1.-Fade(337.,397.,X))*Fade(4.,22.,R);
                            // A hanging valley opens below the Crown stair.
                            // The escarpment curls back north from St Orra's.
                            const double Bend=FMath::Max(0.,-1.08*Y);
                            const double Cliff=Fade(183.,251.,X-Bend+Warp*1.7);
                            const double Ridge=147.+Warp*2.9+27.*ShelfNoise+15.*Fade(265.,345.,X);
                            // Two spurs break the long skyline seen upriver. A
                            // narrower rib supports the needle beside the ledge.
                            const double Crown=FMath::Square((X-277.)/46.)+FMath::Square((Y+13.-Warp)/37.);
                            const double Rib=FMath::Square((X-225.)/26.)+FMath::Square((Y-9.+.28*(X-228.)+Warp)/15.);
                            const double Fell=FMath::Lerp(Flow+21.+R*.47,Ridge,Cliff);
                            const double Tor=FMath::Max(Fell,154.+Warp*2.+(1.-Fade(.04,1.,Crown))*33.);
                            H=FMath::Lerp(H,FMath::Lerp(Fell,Tor,1.-Fade(.12,1.,FMath::Min(Crown,Rib))),Foot);
                            // The river has eaten into the outside of the
                            // elbow, separating the spire from the footpath.
                            const double GorgeLip=Fade(3.,20.,Y)*Fade(173.,217.,X)*(1.-Fade(239.,251.,X));
                            H=FMath::Lerp(H,FMath::Min(H,Flow+16.+.69*R+Warp),GorgeLip);
                        }
                        // Soften the abrupt end of the upper terraces above the mills.
                        const double Bank=Fade(18.,58.,R)*(1.-Fade(64.,117.,R))*
                            Fade(-122.,-54.,X)*(1.-Fade(-13.,76.,X));
                        if(Bank>0.) H=FMath::Lerp(H,FMath::Min(H,Flow+26.+.30*R+7.*Noise(X,Y,25.)),Bank);
                        const double Yard=FMath::Max(FMath::Abs(X-146.)-23.,FMath::Abs(Y-258.)-18.);
                        H=FMath::Lerp(H,82.,1.-Fade(1.,9.,Yard));
                        const double Ward=KeepBench(X,Y);
                        H=FMath::Lerp(H,130.,Ward);
                        // St Orra's forecourt continues out to both wings of the
                        // western wall. Match the shallow incline between the rails.
                        const double Orra=FMath::Max(FMath::Abs(X-123.)-35.,FMath::Abs(Y-181.)-57.);
                        H=FMath::Lerp(H,82.,1.-Fade(0.,13.,Orra));
                        const double Porch=FMath::Max(FMath::Abs(X-123.)-6.,FMath::Abs(Y-116.)-8.);
                        if(Porch<7.)
                            H=FMath::Lerp(H,81.+FMath::Clamp((Y-108.)/19.,0.,1.),1.-Fade(0.,7.,Porch));
                        // Cut a continuous terrace for the last metres of the bridge approach.
                        const double High=FMath::Max(FMath::Abs(X-120.)-4.,FMath::Abs(Y-10.)-38.);
                        const double Low=FMath::Max(FMath::Abs(X+178.)-4.8,FMath::Abs(Y-15.)-38.);
                        if(High<9. && FMath::Abs(Y-10.)>30.)
                            H=FMath::Lerp(H,76.,Fade(30.,36.,FMath::Abs(Y-10.))*(1.-Fade(0.,7.,High)));
                        // Limit deck clearance to the span. A cut across the whole
                        // row digs a trench through both hills and the church walk.
                        if(High<3. && Cross<37.)
                            H=FMath::Lerp(H,FMath::Min(74.5,H),
                                (1.-Fade(3.4,7.,FMath::Abs(X-120.)))*(1.-Fade(30.,37.,Cross)));
                        if(Low<10. && FMath::Abs(Y-15.)>28.)
                            H=FMath::Lerp(H,10.,Fade(28.,36.,FMath::Abs(Y-15.))*(1.-Fade(0.,9.,Low)));
                        // Preserve the surveyed crossfall even in rock cuts near the river.
                        if(C.Clear<10. && R>2.)
                        {
                            double Shoulder=5.;
                            if(Ward>0.)
                            {
                                // The terrace edge turns north from the service
                                // wall to the gate sill as the road curls around it.
                                const double Lip=206.+10.*Fade(-186.,-178.,Y);
                                Shoulder=FMath::Lerp(Shoulder,FMath::Clamp(C.Clear+Lip-X,1.6,10.),
                                    Ward*Fade(195.,202.,X));
                            }
                            // The two-metre terrain triangles can span a steep
                            // cut diagonally. Leave a recess under both kerbs.
                            if(C.Level>140.f)
                            {
                                const double Rim=Fade(2.,9.,Y)*(1.-Fade(242.,246.,X));
                                H=FMath::Lerp(double(C.Level)-.17,H,Fade(2.2-Rim*2.7,6.8-Rim*2.1,C.Clear));
                            }
                            else H=FMath::Lerp(double(C.Level),H,Fade(.6,Shoulder,C.Clear));
                        }
                        // Keep the banks and low scrub below Market Bridge.
                        // Ease the recess out beneath the kerbs and the last
                        // two metres of flags where they meet the road bed.
                        if(Low<=0. && FMath::Abs(Y-15.)<=37.)
                            H=FMath::Min(H,9.90-.50*Fade(5.,3.,FMath::Abs(X+178.))*Fade(37.,35.,FMath::Abs(Y-15.)));
                        // Seat the ward's raised walk against the uphill side of
                        // the pack road. Leave a recess under the stone flight.
                        if(X>201 && X<221 && Y>=-190 && Y<=-168)
                        {
                            const auto Along=(X-200.)*13.+(Y+186.)*19.;
                            const auto Across=(X-200.)*19.-(Y+186.)*13.;
                            const double T=Along/23.021729, D=Across/23.021729;
                            const double Cut=Fade(1.2,3.3,T)*(1.-Fade(20.,22.,T));
                            const double Toe=126.+T*(4./23.021729)-.105;
                            const double Gap=1.-Fade(1.95,3.0,FMath::Abs(T-10.5));
                            const double Raised=FMath::Lerp(Toe,129.94,Fade(5.4,8.3,D));
                            H=FMath::Lerp(H,FMath::Lerp(Raised,Toe,Gap),Cut*Fade(3.1,4.,D)*(1.-Fade(8.9,10.,D)));
                        }
                        // Let the burn spread over a shingle bed south of town.
                        // Both margins of the ford are walkable all the way to the water.
                        if(X< -225. && R<18.+23.*Ford)
                        {
                            const double Grade=Flow-.055+R*(.125-.046*Ford)+
                                (.06+.14*Fade(1.,9.,R))*Noise(X,Y,6.);
                            H=FMath::Lerp(H,Grade,(1.-Fade(1.,18.+23.*Ford,R))*
                                Fade(-225.,-266.,X)*Fade(1.,5.,C.Clear));
                        }
                        C.Level=H;
                    }
                });
                WeatherSlopes();
                // Extend the bailey's rock west into a spur with a free
                // face over a ravine. Its lower lip drains south beyond
                // the end of the pack road. Preserve the surveyed roads.
                const FVector Hall=KeepHall(),Lip=Postern();
                for(int I=680;I<=820;++I)
                for(int J=219;J<=375;++J)
                {
                    FCell& Cell=Cells[I*Size+J];
                    const double X=I-500.-Hall.X,Y=J-500.-Hall.Y;
                    const double Core=FMath::Max(FMath::Abs(X-23.)-25.,FMath::Abs(Y)-37.);
                    const double Recess=FMath::Max(FMath::Abs(X-21.)-9.,FMath::Abs(Y+38.)-3.);
                    const double Cut=FMath::Max(Fade(2.5,0.,Core),Fade(2.,0.,Recess));
                    if(Cut>0.) Cell.Level=FMath::Lerp(Cell.Level,Hall.Z-KeepRise-3.,Cut);
                    const double U=I-500.-Lip.X,V=Lip.Y-(J-500.);
                    if(V< -1. || FMath::Abs(U)>75.) continue;
                    const double Split=Noise(U,V,11.)*3.1+Noise(V,U,4.)*1.1;
                    // Hold the service close at the gate elevation to the
                    // return wall. Start the drop on its outside face.
                    const double Spur=FMath::Max(Fade(235.,246.,I-500.),Fade(7.,18.,V));
                    // Break the straight shoulder below the western pack road.
                    // The road surface and the first 3 m of verge stay fixed.
                    const double Verge=Fade(3.,8.,Cell.Clear)*Fade(13.,24.,V);
                    const double Fracture=3.6*Noise(U+.34*V,V,6.8)+1.15*Noise(U,V,2.7);
                    const double Bank=Fade(3.,15.,Cell.Clear+Verge*Fracture);
                    const double Shape=Fade(-1.,4.,V+Split*.48)*Fade(73.,12.,FMath::Abs(U))
                                     *Fade(64.,23.,V+Split)*Bank*Spur;
                    const double Bed=Lip.Z-34.-.09*V+5.3*Noise(U,V,33.)+Split;
                    Cell.Level=FMath::Lerp(Cell.Level,FMath::Min(Cell.Level,Bed),Shape);
                }
            }

            // The uphill curves of the cart road can leave steep, isolated cones of
            // original hillside between road cuts. Relax the interstitial ground on
            // successively smaller scales, keeping surveyed levels at every path.
            void WeatherSlopes()
            {
                TArray<float> Buffer,Influence;
                Buffer.SetNumUninitialized(Cells.Num());
                Influence.SetNumZeroed(Cells.Num());
                ParallelFor(TEXT("SurveyInfluence"),Size,16,[&](int I)
                {
                    const double X=I-500.;
                    const double West=Fade(28.,124.,X),East=Fade(74.,161.,X),North=Fade(305.,368.,X);
                    if(West==0. && East==0. && North==0.) return;
                    for(int J=0;J<Size;++J)
                    {
                        const double Y=J-500.;
                        const int K=I*Size+J;
                        const double Mix=FMath::Max3(West*Fade(-201.,-248.,Y)*(1.-KeepBench(X,Y)),
                            East*Fade(271.,320.,Y),North*Fade(79.,132.,FMath::Abs(Y)));
                        if(Mix>0.) Influence[K]=Mix*Fade(.9,9.,Cells[K].Clear);
                    }
                });
                for(int Radius:{19,13,9,6,4,2})
                {
                    // Separable moving average. The fixed roads constrain each pass.
                    ParallelFor(TEXT("SurveyRows"),Size,16,[&](int I)
                    {
                        const FCell* Row=&Cells[I*Size];
                        double Sum=Radius*Row[0].Level;
                        for(int J=0;J<=Radius;++J) Sum+=Row[J].Level;
                        for(int J=0;J<Size;++J)
                        {
                            Buffer[I*Size+J]=Sum/(2*Radius+1);
                            Sum+=Row[FMath::Min(Size-1,J+Radius+1)].Level-Row[FMath::Max(0,J-Radius)].Level;
                        }
                    });
                    // Read adjacent columns together, preserving the summation order in each.
                    constexpr int Width=32;
                    ParallelFor(TEXT("SurveyColumns"),(Size+Width-1)/Width,1,[&](int Strip)
                    {
                        const int First=Strip*Width,Count=FMath::Min(Width,Size-First);
                        const float* Base=Buffer.GetData()+First;
                        double Sum[Width];
                        for(int J=0;J<Count;++J) Sum[J]=Radius*Base[J];
                        for(int I=0;I<=Radius;++I)
                            for(int J=0;J<Count;++J) Sum[J]+=Base[I*Size+J];
                        for(int I=0;I<Size;++I)
                        {
                            const float* Enter=Base+FMath::Min(Size-1,I+Radius+1)*Size;
                            const float* Leave=Base+FMath::Max(0,I-Radius)*Size;
                            for(int J=0;J<Count;++J)
                            {
                                const int K=I*Size+First+J;
                                if(Influence[K]>0.f)
                                {
                                    auto& H=Cells[K].Level;
                                    H=FMath::Lerp(H,float(Sum[J]/(2*Radius+1)),Influence[K]*.89f);
                                }
                                Sum[J]+=Enter[J]-Leave[J];
                            }
                        }
                    });
                }
                ParallelFor(TEXT("SurveyErosion"),Size,16,[&](int I)
                {
                    for(int J=0;J<Size;++J)
                    {
                        const int K=I*Size+J;
                        if(Influence[K]<.001f) continue;
                        const double X=I-500.,Y=J-500.;
                        Cells[K].Level+=Influence[K]*(1.95*Noise(X,Y,13.)+.61*Noise(Y,X,5.));
                    }
                });
            }
            double Read(double X,double Y,bool bRoad) const
            {
                if(FMath::Abs(X)>500. || FMath::Abs(Y)>500.)
                {
                    if(bRoad) return 128.;
                    const double R=FMath::Max(FMath::Abs(X),FMath::Abs(Y));
                    const double Border=Read(FMath::Clamp(X,-500.,500.),FMath::Clamp(Y,-500.,500.),false);
                    return Falls::Headwall(X,Y,FMath::Lerp(Border,Hill(X,Y),Fade(500.,595.,R)));
                }
                const int A=FMath::Min(499,FMath::FloorToInt(X)),B=FMath::Min(499,FMath::FloorToInt(Y));
                auto Row=[&](int X0)
                {
                    const auto* P=&Cells[(X0+500)*Size+B+500];
                    return FMath::Lerp(bRoad?P[0].Clear:P[0].Level,bRoad?P[1].Clear:P[1].Level,Y-B);
                };
                return FMath::Lerp(Row(A),Row(A+1),X-A);
            }
        };
        const FSurveyGrid& Grid(){static const FSurveyGrid Value; return Value;}
    }
    double Elevation(double X,double Y){return Grid().Read(X,Y,false);}
    double RoadDistance(double X,double Y){return Grid().Read(X,Y,true);}
}
