#include "Masonry.h"
#include "Workshop.h"
#include "Math/RotationMatrix.h"

namespace Masonry
{
namespace
{
    bool Overlaps(const Survey::FTownPlot& A,const Survey::FTownPlot& B)
    {
        const V D=B.Origin-A.Origin;
        if(D.SizeSquared2D()>600.)return false;
        auto Radius=[](const Survey::FTownPlot& Plot,V Axis)
        {
            return FMath::Abs(Plot.Face|Axis)*Plot.HalfDepth+FMath::Abs((Z^Plot.Face)|Axis)*Plot.HalfWidth;
        };
        for(V Axis:{A.Face,B.Face,Z^A.Face,Z^B.Face})
            if(FMath::Abs(D|Axis)>Radius(A,Axis)+Radius(B,Axis)+.09)return false;
        return true;
    }

    bool ClearPlot(const Survey::FTownPlot& Plot,const TArray<Survey::FTownPlot>& Taken)
    {
        for(const auto& T:Taken) if(Overlaps(Plot,T)) return false;
        const V F=Plot.Face,R=Z^F;
        for(int S=-2;S<=2;++S)
        for(int T=-2;T<=2;++T)
        {
            const V P=Plot.Origin+F*(Plot.HalfDepth*S*.5)+R*(Plot.HalfWidth*T*.5);
            if(Survey::InCastle(P.X,P.Y,6.) || Survey::RiverDistance(P.X,P.Y)<2.)return false;
            if(Survey::RoadDistance(P.X,P.Y)<-.07)return false;
            const double Rise=Survey::Elevation(P.X,P.Y)-P.Z;
            if(Rise< -5.1 || Rise>4.1 || (S==2 && FMath::Abs(Rise)>1.53)) return false;
        }
        return true;
    }

    // Check the exposed edges on the same triangles the player stands on.
    // The shell's six metre cellar is shortened by the house height scale.
    // A slope can therefore show a gap even on an accepted plot.
    double FootingDepth(V Centre,V U,V W)
    {
        double Low=Centre.Z;
        for(int I=-5;I<=5;++I)
        {
            const double T=.2*I;
            for(V P:{Centre+U+W*T,Centre-U+W*T,Centre+W+U*T,Centre-W+U*T})
                Low=FMath::Min(Low,Understory::FloorAt(P.X,P.Y));
        }
        return Centre.Z-Low;
    }

    // Low unloading stages. The pile caps take the ends of the deck joists,
    // leaving a gap at the quay face for a ladder or a hanging fender.
    void Stage(FVale& Town,V Quay,V Out,double Length,double Reach,FRandomStream& Grain)
    {
        auto& Timber=Town.Trim;
        const V Along=Z^Out;
        const V Edge(Quay.X,Quay.Y,Survey::Water(Quay.X)+1.19);
        const V Deck=Edge+Out*(Reach*.5+.12);
        const double End=Length*.5-.35;
        const FColor Oak(92,72,57),Tar(56,51,46);
        for(double Offset:{-End,0.,End})
        {
            const V Joist=Deck+Along*Offset;
            Timber.Block(Joist-Z*.38,Out*(Reach*.5+.28),Along*.14,.25,Oak,Wood);
            const V Post=Joist+Out*(Reach*.5-.26);
            const double Top=Grain.FRandRange(.41f,.77f);
            Timber.Round(Post-Z*4.5,.194,Top+4.5,Tar,Wood,10);
            Timber.Round(Post+Z*(Top-.14),.203,.064,Iron,34,10);
            Town.Blockers.Round(Post-Z*4.5,.18,Top+4.5,Stone,Wall,8);
            for(double Sign:{-1.,1.})
            {
                if(Sign*Offset>0.) continue;
                Timber.Rod(Post-Z*1.2,Post+Along*Sign*(End*.47)-Z*.22,.11,.105,Oak,Wood,6);
            }
        }
        const int Planks=FMath::RoundToInt(Length/.264);
        const double Width=Length/Planks;
        for(int I=0;I<Planks;++I)
        {
            const V P=Deck+Along*((I+.5)*Width-Length*.5);
            const uint8 Tone=Grain.RandRange(72,104);
            Timber.Block(P-Z*.143,Out*(Reach*.5+Grain.FRandRange(-.032f,.051f)),
                Along*(Width*.5-.006),Grain.FRandRange(.133f,.153f),FColor(Tone,Tone-15,Tone-29),Wood);
        }
        Town.Floor.Block(Deck-Z*.37,Out*(Reach*.5),Along*(Length*.5),.37,Stone);
        const V Load=Deck+Along*(End*.41)-Out*.28;
        Town.Kit.Add(TEXT("ValeCooper"),Load,Out.Rotation().Yaw+6.,V(.92));
        Town.Blockers.Block(Load,Out*.53,Along*.81,1.01,Stone);
        // Fender eyes are bedded in the face of the transverse beam. The
        // outboard posts stop a boat catching on the sharp plank ends.
        for(double Side:{-1.,1.})
            Town.Kit.Add(TEXT("ValeFaceMooring"),Deck+Along*(End*Side)+Out*(Reach*.5+.256)-Z*.211,
                Out.Rotation().Yaw,V(.84,.78,Side>0.?.94:.81));
        const V Creel=Load-Along*1.16+Out*.37-Z*.008;
        Town.Kit.Add(TEXT("ValeFaceCreel"),Creel,Out.Rotation().Yaw-47.,V(.86));
        Town.Blockers.Round(Creel,.27,.55,Stone,Wall,8);
        const V Ladder=Edge-Along*(End*.48)+Out*.505;
        const double Rise=Quay.Z-Edge.Z;
        for(double Sign:{-1.,1.})
            Timber.Round(Ladder+Along*(Sign*.32)-Z*.08,.063,Rise+1.1,Oak,Wood,8);
        for(double H=.29;H<Rise+.93;H+=.32)
            Timber.Rod(Ladder-Along*.37+Z*H,Ladder+Along*.37+Z*H,.041,.041,Oak,Wood,7);
        // Keep the ladder hard against the masonry, tied into the wall.
        for(double H:{.44,Rise-.42})
            Timber.Block(Ladder-Out*.175+Z*H,Out*.18,Along*.41,.091,Tar,Wood);
    }

    // A stair for the ferry landing. Start at wading height and cut the
    // guard at the upper turn so the river has a way back to the east quay.
    void FerryStair(FVale& Town,V A,V B,V Out)
    {
        const V Run=(B-A)/(B-A).Size2D(),Along=Run.GetSafeNormal2D(),Width=-Out*1.44;
        const V Mouth=B-Run*2.61;
        Town.WallRun(A,Mouth,true);
        const V Top=Mouth+Out*1.48;
        V Toe=A-Along*2.4+Out*1.48;
        Toe.Z=Survey::Water(Toe.X)+.24;
        auto Course=[&](V Low,V High,bool Flight)
        {
            const V Axis=(High-Low)*.5;
            const double Depth=High.Z-Toe.Z+2.9;
            const V Bottom=Low+Axis-Z*Depth;
            Town.Pave(Low,High,Width.Size()*2.,Flight);
            Town.Trim.Block(Bottom,Axis,Width,Depth-.132,Stone,13);
            Town.Blockers.Block(Bottom,Axis,Width,Depth-.048,Stone);
        };
        // Submerged steps meet the wading shelf beyond the shallows.
        const V Landing=Toe-Along*2.25;
        Course(Landing-Along*2.26-Z*1.04,Landing,true);
        Course(Landing,Toe,false);
        Course(Toe,Top,true);
        Course(Top,B+Out*1.48,false);
        // Course the outer string in pairs of treads. An open lower end
        // keeps the view to the water and the full width of the landing.
        const V Nosing=Toe+Out*1.38;
        const int Count=FMath::RoundToInt((Top.Z-Toe.Z)/.322);
        const V Step=(Top-Toe)/Count;
        const V Bed=Along*(Step.Size2D()*.493);
        for(int I=0;I<Count;++I)
        {
            const V P=Nosing+Step*(I+.5);
            Town.Trim.Block(P-Z*.92,Bed,Width*.128,1.12,Stone,32);
            Town.Trim.Block(P+Z*.19,Bed,Width*.151,.087,FColor(147,141,130),32);
        }
        // Line the exposed return below the first wall. Key its foot into
        // the submerged shelf to hide the cut bank behind the treads.
        const V Face=A-Out*.04-Along*.2;
        Town.Trim.Block(Face-Z*9.,Along*3.48,Width*.52,8.68,Stone,13);
        Town.Blockers.Block(Face-Z*9.,Along*3.48,Width*.51,8.68,Stone);
        for(int I=0;I<9;++I)
        {
            const V P=Face+Out*.718-Z*(.64+.762*I);
            Town.Trim.Block(P,Along*3.52,Width*(I%3==0?.128:.067),.147,Stone,32);
        }
        // A ferry rope follows the two faces of the retaining wall. Turn
        // the line round the end of the projecting lower courses, then
        // pick it up on the narrower upper wall. All eyes sit off the run.
        const double Length=(Top-Toe).Size2D();
        V Prior=V::ZeroVector;
        for(double D:{.02,1.76,3.63,5.64,6.29,7.59,9.14,Length-.31})
        {
            const V Tread=FMath::Lerp(Toe,Top,D/Length);
            const V Seat=Tread-Out*(D<5.68?.784:1.268)+Z*.986;
            const V Eye=Seat+Out*.284;
            Town.Trim.Block(Seat-Z*.182,Out*.069,Along*.075,.364,Iron,34);
            Town.Trim.Rod(Seat,Eye, .042,.032,Iron,34,8);
            for(double Sign:{-1.,1.})
                Town.Trim.Rod(Seat+Z*(Sign*.135),Seat+Out*.086+Z*(Sign*.135),.026,.018,Iron,34,7);
            Town.Trim.Round(Eye-Z*.117,.068,.213,FColor(92,78,63),34,10);
            if(!Prior.IsZero())
            {
                V From=Prior;
                const double Sag=FMath::Min(.104,V::Dist2D(Prior,Eye)*.046);
                for(int J=1;J<=9;++J)
                {
                    const double T=J/9.;
                    const V To=FMath::Lerp(Prior,Eye,T)-Z*(Sag*4.*T*(1.-T));
                    Town.Trim.Rod(From,To,.041,.041,FColor(188,159,114),Wood,8);
                    From=To;
                }
            }
            Prior=Eye;
        }
        Town.Kit.Add(TEXT("ValeFaceMooring"),Toe-Out*.777-Along*.464+Z*1.48,Out.Rotation().Yaw,V(.79));
        for(double T:{.08,.27,.72,.88})
        {
            const V Joint=FMath::Lerp(A,Mouth,T)+Out*.281+Z*.912;
            Town.Kit.Add(TEXT("WyndIvy"),Joint,Out.Rotation().Yaw,V(.57,.81,.98+.61*T));
        }
        const V Point=Top+Out*1.17+Along*.32;
        Town.Kit.Add(TEXT("WyndPost"),Point,0.,V(1.2,1.2,1.13));
        Town.Kit.Add(TEXT("WyndLantern"),Point+Z*1.41,0.,V(1.33));
        Town.Lights.Add(Point+Z*1.86);
        Town.Blockers.Box(Point-Z*.08,.47,.47,1.87,Stone);
    }

    // The mill's launder overhangs its foundations. Support the projecting
    // timber sluice at both ends without intruding on the wheel's sweep.
    void MillSupports(FVale& Town)
    {
        const auto* Mills=Town.Kit.Models.Find(TEXT("ValeMill"));
        if(!Mills || Mills->IsEmpty()) return;
        const auto& Mill=(*Mills)[0];
        const V Foot=Mill.GetLocation()*.01, F=Mill.GetUnitAxis(EAxis::X), R=Z^F;
        const V Base=Foot+F*2.44+R*6.58;
        Town.Trim.Block(Base-Z*2.4,F*1.35,R*.76,7.91,Stone,13);
        Town.Blockers.Block(Base-Z*2.4,F*1.34,R*.75,7.91,Stone);
        for(double Level:{1.28,3.23,5.42})
            Town.Trim.Block(Base+Z*Level,F*1.46,R*.84,.213,Stone,32);
        for(double Sign:{-1.,1.})
        {
            const V Post=Base+F*(Sign*.941);
            Town.Trim.Block(Post+Z*5.49,F*.183,R*.403,3.21,Bark,Wood);
            Town.Trim.Rod(Post+Z*6.05,Post-R*1.53+Z*8.71,.16,.139,Bark,Wood,7);
            Town.Trim.Block(Post+Z*8.45,F*.224,R*1.21,.31,Bark,Wood);
            Town.Trim.Block(Post+Z*5.86,F*.202,R*.42,.153,Iron,34);
        }
        Town.Trim.Rod(Base-F*.94+Z*5.86,Base+F*.94+Z*8.47,.122,.116,Bark,Wood,7);
        Town.Trim.Rod(Base+F*.94+Z*5.86,Base-F*.94+Z*8.47,.113,.102,Bark,Wood,7);
        // The sluice keeper's landing in ValeBridges.py runs down the -Y
        // side of the mill. Fit out the two ends and keep the hatch clear.
        const V Loft=Foot-F*5.-R*7.+Z*5.889;
        Town.Kit.Add(TEXT("ValeCooper"),Loft+F*3.78-R*.784,(-R).Rotation().Yaw-6.,V(.92));
        Town.Kit.Add(TEXT("ValeFaceCreel"),Loft+F*2.58-R*1.166,F.Rotation().Yaw+8.);
        Town.Kit.Add(TEXT("ValeFaceHerring"),Loft-F*3.04-R*2.041-Z*.287,(-R).Rotation().Yaw,
            V(1.,.82,1.18));
        Town.Kit.Add(TEXT("WyndIvy"),Foot-F*1.67-R*7.164+Z*5.48,(-R).Rotation().Yaw,V(1.,1.27,1.394));
    }

    // Cellars turn with the uphill street. Low cheeks enclose the apron,
    // leaving the folded rock and the distant keep visible above the gallery.
    void WyndCellar(FVale& Town)
    {
        const V Face=V(-6.,-1.,0.).GetSafeNormal(),Right=Z^Face;
        const V Sill(-18.,-188.,47.17);
        const double Yaw=Face.Rotation().Yaw;
        const V Back=Sill-Face*1.24-Z*2.5;
        Town.Trim.Block(Back,Face*1.24,Right*4.87,6.82,Stone,13);
        Town.Blockers.Block(Back,Face*1.24,Right*4.87,6.86,Stone);
        Town.Plots.Add({Sill-Face*1.24,Face,4.87,1.24});
        const V Crest=Sill-Face*.39+Z*4.41;
        Town.Trim.Block(Crest-Z*.195,Face*.81,Right*4.84,.194,Stone,32);
        Town.WallRun(Crest-Right*4.84,Crest+Right*4.84);
        Town.Pave(Sill,Sill+Face*3.54,9.41);
        Town.Trim.Block(Sill+Face*1.76-Z*2.51,Face*1.76,Right*4.68,2.36,Stone,13);
        Town.Kit.Add(TEXT("InnDoor"),Sill-Right*1.12,Yaw);
        for(double Offset:{-3.89,-.61,3.26})
        {
            const V Pier=Sill+Right*Offset;
            Town.Kit.Add(TEXT("ValeWall"),Pier+Z*3.41,Yaw,V(.28,1.53,1.));
            Town.Trim.Block(Pier-Z*.15,Face*.47,Right*.34,3.14,Stone,32);
            Town.Blockers.Block(Pier-Z*.15,Face*.47,Right*.34,4.46,Stone);
            Town.Kit.Add(TEXT("WyndIvy"),Pier+Face*.51+Z*4.29,Yaw,V(1.,1.33,1.58));
        }
        Town.Kit.Add(TEXT("ValeWoodpile"),Sill+Face*.91-Right*2.27,Yaw,V(.89));
        Town.Blockers.Block(Sill+Face*.91-Right*2.27,Face*.58,Right*1.27,1.58,Stone);
        Town.Kit.Add(TEXT("WyndLantern"),Crest+Right*2.91+Z*.91,Yaw,V(1.33));
        Town.Lights.Add(Crest+Right*2.91+Face*.36+Z*1.33);
        Town.Kit.Slope(TEXT("ValeCragB"),V(-11.,-187.,55.),FRotator(-8.,185.,6.),V(.93,.66,1.33));
        Town.Kit.Slope(TEXT("ValeCragC"),V(-6.,-195.,57.),FRotator(-14.,178.,-11.),V(.98,.95,1.37));
        Town.Kit.Slope(TEXT("ValeCragA"),V(1.,-180.,59.),FRotator(-18.,204.,12.),V(1.31,1.32,1.89));
    }

    struct FTenement
    {
        int32 Plot;
        int Form;
        V Scale;
        bool Basin,Sign;
        V Sill;
        double Cellar;
    };

    constexpr double Jetty[]={0.,.70,.36,0.,.56,.70,0.};
    constexpr double DoorCentres[]={1.06,-.52,-3.1,1.11,1.04,-.52,1.04};
    // Match porch() in ValeHouses.py. The merchant front brings its
    // entrance inboard to leave room for the right-hand interior.
    double OpenCentre(int Form) { return Form==2?-2.54:DoorCentres[Form]; }

    void Plinth(FVale& Town,const Survey::FTownPlot& Plot,double Cellar,bool Hollow=false)
    {
        if(Cellar<=1.78) return;
        // A rubble plinth with a dressed weather course runs round all
        // three returns. Keep the middle clear under a working trapdoor.
        const V F=Plot.Face,R=Z^F;
        auto Course=[&](double Drop,double Lip,double Height,FColor Tint,int Finish)
        {
            const V Base=Plot.Origin-Z*Drop;
            const V U=F*(Plot.HalfDepth+Lip),W=R*(Plot.HalfWidth+Lip);
            if(!Hollow) Town.Trim.Block(Base,U,W,Height,Tint,Finish);
            else for(double S:{-1.,1.})
            {
                Town.Trim.Block(Base+(U-F*.09)*S,F*.09,W,Height,Tint,Finish);
                Town.Trim.Block(Base+(W-R*.09)*S,U-F*.18,R*.09,Height,Tint,Finish);
            }
        };
        Course(Cellar,.036,Cellar-.36,Stone,13);
        Course(.395,.082,.153,FColor(124,120,111),32);
    }

    void OpenHouse(FVale& Town,Survey::FTownPlot& Plot,V Scale,int Form,double Cellar,FWyndDoor& Door)
    {
        Plot.Occupied=true;
        Door.Passage=Form==1 || Form==4 || Form==5;
        const V F=Plot.Face,R=Z^F;
        const V P=Plot.Origin+F*Plot.HalfDepth;
        const double Yaw=F.Rotation().Yaw;
        const bool Hollow=Door.Home==EWyndHome::Ripper;
        Plinth(Town,Plot,Cellar,Hollow);
        if(Form<0) Town.Kit.Add(TEXT("ValeHouseOpenInn"),P,Yaw);
        else
        {
            const FString Suffix=FString::Chr(TCHAR('A'+Form));
            const FName Shell=Hollow?FName(TEXT("ValeHouseCellar")):FName(*(TEXT("ValeHouseOpen")+Suffix));
            Town.Kit.Add(Shell,P,Yaw,Scale);
            Town.Kit.Add(FName(*(TEXT("ValeFaceOpen")+Suffix)),P,Yaw,Scale);
        }
        Town.Kit.Add(Door.Passage?TEXT("ValeOpenPassage"):TEXT("ValeOpenJamb"),Door.Sill,Yaw);

        // Keep the original roof for map probes and a continuous perimeter
        // for the street even when this room's furnishings are unloaded.
        const double Height=Scale.Z*13.6;
        const V U=F*Plot.HalfDepth,W=R*Plot.HalfWidth;
        Town.Blockers.Block(Plot.Origin+Z*(Height-.25),U,W,.25,Stone);
        Town.Blockers.Block(Plot.Origin-U+F*.09-Z*Cellar,F*.09,W,Cellar+Height,Stone);
        for(double S:{-1.,1.})
        {
            Town.Blockers.Block(Plot.Origin+S*(W-R*.09)-Z*Cellar,U,R*.09,Cellar+Height,Stone);
            const V Corner=P+W*S,Jamb=Door.Sill+R*(S*Door.Opening);
            Town.Blockers.Block((Corner+Jamb)*.5-F*(Door.Reveal*.5)-Z*Cellar,
                F*(Door.Reveal*.5),R*(V::Dist2D(Corner,Jamb)*.5),Cellar+Height,Stone);
        }
        const V Reveal=Door.Sill-F*(Door.Reveal*.5);
        Town.Blockers.Block(Reveal+Z*2.14,F*(Door.Reveal*.5),R*Door.Opening,Height-2.14,Stone);
        Town.Floor.Block(Reveal-Z*.24,F*(Door.Reveal*.5),R*Door.Opening,.24,Stone);

        // Follow the worn treads down to the lane without making the
        // capsule climb the vertical edge of the flagged apron.
        const V Lip=Door.Sill+F*(Form<0?1.42:1.05);
        V Toe=Lip+F*1.14;
        Toe.Z=Understory::FloorAt(Toe.X,Toe.Y)+.104*Survey::Path(Toe.X,Toe.Y);
        const V Wing=R*.83;
        Town.Floor.Quad(Lip-Wing,Toe-Wing,Toe+Wing,Lip+Wing,Stone,Ground);
        if(FMath::Abs(Lip.Z-Toe.Z)>.085)
        {
            const int Steps=FMath::CeilToInt(FMath::Abs(Lip.Z-Toe.Z)/.165);
            for(int I=0;I<Steps;++I)
            {
                const V Step=FMath::Lerp(Lip,Toe,(I+.5)/Steps);
                Town.Kit.Add(I%2?TEXT("ValeTreadB"):TEXT("ValeTreadA"),Step,Yaw+180.,
                    V(1.14/(Steps*.42),.415,1.));
                Town.Trim.Block(Step-Z,F*(.57/Steps),Wing,.79,Stone,13);
            }
        }
    }

    bool InVesperClose(V P)
    {
        return P.Y>98. && P.Y<214. && P.X> -144. && P.X< -26.;
    }

    bool CloseHouse(const Survey::FTownPlot& Plot,const FTenement& House)
    {
        // Include both sides of the boundary lane. On a bend the door can
        // be in the Close while the plot centre lies across the boundary.
        const V Front=Plot.Origin+Plot.Face*Plot.HalfDepth;
        return InVesperClose(Plot.Origin) || InVesperClose(Front) || InVesperClose(House.Sill)
            || InVesperClose(Front+(Z^Plot.Face)*(OpenCentre(House.Form)*House.Scale.Y));
    }

    void VesperHomes(FVale& Town,TArray<FTenement>& Houses,TArray<FWyndDoor>& Doors)
    {
        const int Start=Doors.Num();
        int Frontages=0;
        for(const auto& House:Houses)
            if(CloseHouse(Town.Plots[House.Plot],House)) ++Frontages;

        // Pick finished plots along the lanes, never plot indices. Their order
        // can change when the survey rejects a house elsewhere in the burgh.
        const V Crossing=Survey::TownPin()/Survey::WorldScale;
        struct FAddress { EWyndHome Home; V Lane; };
        const FAddress Addresses[]={
            {EWyndHome::Laundress,Crossing},
            {EWyndHome::RagLoft,{-92.,135.,0.}},
            {EWyndHome::Smoker,{-103.,168.,0.}},
            {EWyndHome::Ripper,{-130.,186.,0.}}
        };
        for(const auto& Address:Addresses)
        {
            const bool Outer=Address.Home==EWyndHome::Ripper;
            FTenement* Best=nullptr;
            int BestForm=-1;
            V BestSill=V::ZeroVector;
            double Distance=DBL_MAX;
            for(auto& House:Houses)
            {
                const auto& Plot=Town.Plots[House.Plot];
                // ValeHouseCellar shares the openings, wall lean and
                // joinery of the timber-framed factor's lodging (E).
                if(Plot.Occupied || (Outer && House.Form!=4)) continue;
                const V Face=Plot.Face,Across=Z^Face;
                int Form=House.Form;
                const FWyndDoor Plan{House.Sill,Face,Address.Home};
                // Align the real interior jamb, including a full-width
                // garret, rather than letting a side wall enter a neighbour.
                auto Offset=[&](){return OpenCentre(Form)*House.Scale.Y;};
                if(FMath::Abs(Offset()+Plan.Jamb())+Plan.HalfWidth()>Plot.HalfWidth-.34)
                    Form=Plan.Jamb()<0.?0:1;
                if(FMath::Abs(Offset()+Plan.Jamb())+Plan.HalfWidth()>Plot.HalfWidth-.34) continue;
                const V Sill=Plot.Origin+Face*Plot.HalfDepth+Across*Offset();
                if(!InVesperClose(Sill) || House.Scale.Z<.8) continue;
                const double Radius=V::DistSquared2D(Sill,Crossing);
                if(Outer?Radius<42.*42.:Radius>36.*36.) continue;
                const V Step=Sill+Face*1.76;
                const double Gap=V::DistSquared2D(Step,Address.Lane);
                if(Gap>=Distance || Doors.ContainsByPredicate([&](const FWyndDoor& D)
                    { return V::DistSquared2D(D.Sill,Sill)<9.*9.; })) continue;
                // Reject buried thresholds and party walls across a narrow
                // turn. Keep the full approach clear for the walking capsule.
                const double Bed=Understory::FloorAt(Step.X,Step.Y)+.104*Survey::Path(Step.X,Step.Y);
                if(FMath::Abs(Bed-Sill.Z)>.42) continue;
                const Survey::FTownPlot Approach{Sill+Face*1.35,Face,.58,1.1};
                if(Town.Plots.ContainsByPredicate([&](const Survey::FTownPlot& P)
                    { return Overlaps(Approach,P); })) continue;
                Best=&House;
                BestForm=Form;
                BestSill=Sill;
                Distance=Gap;
            }
            if(!Best)
            {
                UE_LOG(LogTemp,Error,TEXT("VESPER_DOOR missing address %d"),int(Address.Home));
                continue;
            }
            Best->Form=BestForm;
            Best->Sill=BestSill;
            const V Sill=Best->Sill,F=Town.Plots[Best->Plot].Face;
            // Narrow, boarded leaves in ValeHouses.passage_door.
            const int Form=Best->Form;
            Doors.Add({Sill,F,Address.Home});
            OpenHouse(Town,Town.Plots[Best->Plot],Best->Scale,Form,Best->Cellar,Doors.Last());
            UE_LOG(LogTemp,Display,TEXT("VESPER_DOOR %d sill=%s facing=%.1f distance=%.1f"),
                   int(Address.Home),*Sill.ToString(),(-F).Rotation().Yaw,V::Dist2D(Sill,Crossing));
            if(Outer)
            {
                // One low copper lantern on a bent iron bracket beside the
                // right jamb, outside the path of the swinging leaf.
                const V Hook=Sill-(Z^F)*(.80*Best->Scale.Y)+Z*2.08;
                const V Eye=Hook+F*.62;
                Town.Trim.Rod(Hook,Eye+F*.06,.028,.022,Iron,34,8);
                Town.Trim.Rod(Hook-Z*.3,Eye-F*.13,.022,.016,Iron,34,8);
                Town.Trim.Rod(Eye,Eye-Z*.094,.014,.014,Iron,34,8);
                const V Lamp=Eye-Z*.671;
                Town.Kit.Add(TEXT("WyndLantern"),Lamp,F.Rotation().Yaw-13.);
                Town.Lights.Add(Lamp+F*.22+Z*.238);
            }
        }

        // Keep the four landmarks first. Fit every remaining household to
        // its street opening without narrowing the door or scaling furniture.
        using Home=EWyndHome;
        constexpr Home Plans[]={Home::Saltwife,Home::Cobbler,Home::Carter,Home::Charwoman,
            Home::Widow,Home::Potter,Home::Tallow,Home::Trapper,Home::Lodging,
            Home::Sailmaker,Home::SpinnerLoft};
        constexpr int Count=UE_ARRAY_COUNT(Plans);
        const bool Audit=FParse::Param(FCommandLine::Get(),TEXT("ValeVesperCheck"));
        int32 Households[int(Home::Count)]{};
        int Variant=0;
        for(auto& House:Houses)
        {
            auto& Plot=Town.Plots[House.Plot];
            if(Plot.Occupied || !CloseHouse(Plot,House)) continue;
            const V F=Plot.Face,R=Z^F,Front=Plot.Origin+F*Plot.HalfDepth;
            int BestScore=MAX_int32;
            const int Original=House.Form;
            FWyndDoor Best{};
            // Prefer the surveyed facade. On the narrowest merchant lots
            // the casement can pass through a party wall even in a small
            // room. The stone frontage has the same lamp and a closer jamb.
            for(int Form:{Original,0,1})
            {
                const double Offset=OpenCentre(Form)*House.Scale.Y;
                const V Sill=Front+R*Offset;
                const Survey::FTownPlot Approach{Sill+F*1.35,F,.58,1.1};
                if(Town.Plots.ContainsByPredicate([&](const Survey::FTownPlot& P)
                    { return Overlaps(Approach,P); })) continue;
                for(int I=0;I<Count;++I)
                {
                    const FWyndDoor Plan{Sill,F,Plans[(Variant+I)%Count]};
                    // The front wall spans 6.8 m even in the smallest
                    // room, and the side wall boxes extend another 32 cm.
                    const double Half=FMath::Max(3.41,Plan.HalfWidth()+.34);
                    if(FMath::Abs(Offset+Plan.Jamb())+Half>Plot.HalfWidth ||
                       Plan.Depth()+Plan.Reveal+.34>2.*Plot.HalfDepth) continue;
                    // Spread repeat trades out along the street, preferring
                    // a less common plan when several fit the same jamb.
                    int Score=0;
                    for(const auto& Other:Doors)
                        if(Other.Home==Plan.Home)
                            Score+=V::DistSquared2D(Other.Sill,Sill)<24.*24.?3:1;
                    if(Score>=BestScore) continue;
                    BestScore=Score;
                    Best=Plan;
                    House.Form=Form;
                }
                if(BestScore!=MAX_int32) break;
            }
            if(BestScore==MAX_int32)
            {
                UE_LOG(LogTemp,Error,TEXT("VESPER_DOOR no clear approach at %s"),*Front.ToString());
                continue;
            }
            Best.Variant=++Variant;
            Best.Household=Households[int(Best.Home)]++;
            House.Sill=Best.Sill;
            Doors.Add(Best);
            OpenHouse(Town,Plot,House.Scale,House.Form,House.Cellar,Doors.Last());
            if(Audit)
            {
                const V Toe=Best.Sill+F*2.19;
                const double Rise=Best.Sill.Z-Understory::FloorAt(Toe.X,Toe.Y)-.104*Survey::Path(Toe.X,Toe.Y);
                UE_LOG(LogTemp,Display,TEXT("VESPER_DOOR %d variant=%d plan=%d household=%d form=%d/%d sill=%s facing=%.1f rise=%.2f"),
                    Doors.Num()-1,Variant,int(Best.Home),Best.Household,House.Form,Original,
                    *Best.Sill.ToString(),(-F).Rotation().Yaw,Rise);
            }
        }
        const int Opened=Doors.Num()-Start;
        if(Opened!=Frontages || Opened-Variant!=int(UE_ARRAY_COUNT(Addresses)))
        {
            UE_LOG(LogTemp,Error,TEXT("VESPER_COVERAGE FAIL %d/%d frontages (%d landmark homes)"),
                Opened,Frontages,Opened-Variant);
        }
        else
        {
            UE_LOG(LogTemp,Display,TEXT("VESPER_COVERAGE %d/%d frontages (%d additional homes)"),
                Opened,Frontages,Variant);
        }
    }

    // String a few lines between facing first-floor beams, away from the
    // principal views. Both end plates must have a wall to bear against.
    void PulleyLines(FVale& Town,const TArray<FTenement>& Houses)
    {
        auto Anchor=[&](const FTenement& Home,double Offset)
        {
            const auto& Plot=Town.Plots[Home.Plot];
            return Plot.Origin+Plot.Face*(Plot.HalfDepth+Jetty[Home.Form]+.083)
                +(Z^Plot.Face)*(Offset*Home.Scale.Y)+Z*(6.594*Home.Scale.Z);
        };
        TArray<V> Lines;
        for(int I=0;I<Houses.Num();++I)
        {
            const auto& A=Houses[I];
            const auto& Wall=Town.Plots[A.Plot];
            const V Start=Anchor(A,(I%2 || A.Form==3)?-1.61:1.61);
            if(Start.Z>53. || Start.X< -208. || FMath::Abs(Start.Y)>238. ||
               Survey::RiverDistance(Start.X,Start.Y)<32. ||
               V::DistSquared2D(Start,V(-57.,-191.,0.))<2116.)continue;
            for(int J=I+1;J<Houses.Num();++J)
            {
                const auto& B=Houses[J];
                const auto& Opposite=Town.Plots[B.Plot];
                if(V::DistSquared2D(Wall.Origin,Opposite.Origin)>592. ||
                   (Wall.Face|Opposite.Face)>-.96)continue;
                // Stay between two uprights and below the eaves. The tall
                // lodging's enclosed stair turret occupies its right bay.
                const double Offset=FMath::Clamp((Start-Opposite.Origin)|(Z^Opposite.Face),
                    -2.75,B.Form==3?-.92:2.75);
                const V End=Anchor(B,Offset);
                const V Span=End-Start,Across=Span.GetSafeNormal2D(),Centre=(Start+End)*.5;
                if((Across|Wall.Face)<.949 || (Across|Opposite.Face)>-.949 ||
                   Span.SizeSquared2D()<49. || Span.SizeSquared2D()>164. ||
                   FMath::Abs(Span.Z)>.99 || Survey::RoadDistance(Centre.X,Centre.Y)>-.48)continue;
                if(Lines.ContainsByPredicate([&](V P){return V::DistSquared2D(P,Centre)<1225.;}))continue;
                bool Clear=true;
                for(double T:{.1,.3,.5,.7,.9})
                {
                    const V P=Start+Span*T;
                    if(P.Z-Understory::FloorAt(P.X,P.Y)<4.81)Clear=false;
                }
                if(!Clear)continue;
                const Survey::FTownPlot Crossing{Centre,Across,.52,Span.Size2D()*.5};
                for(const auto& Other:Town.Plots)
                    if(&Other!=&Wall && &Other!=&Opposite && Overlaps(Crossing,Other))Clear=false;
                if(!Clear)continue;
                Town.Kit.Slope(TEXT("ValeFacePulleyLine"),Centre,FRotationMatrix::MakeFromYZ(Span,Z).Rotator(),
                    V(1.,Span.Size()*.1,Lines.Num()%2?.82:1.04));
                Lines.Add(Centre);
                break;
            }
        }
        UE_LOG(LogTemp,Display,TEXT("VALE_PULLEYS %d suspended crossings"),Lines.Num());
    }

    // Use the original sill, jetty and storey heights from ValeHouses.py.
    // Wait for all plots so that a later neighbour cannot bury a hood or
    // drying spar in a party wall. Keep this stream independent of planning.
    void FitCloses(FVale& Town,const TArray<FTenement>& Houses)
    {
        FRandomStream Tenant(83077);
        TArray<V> Counters,Nets,Cloths,Bays;
        FRandomStream Joiner(26082);
        auto Spaced=[](const TArray<V>& Points,V P,double Radius)
        {
            return !Points.ContainsByPredicate([&](V Q){return V::DistSquared2D(P,Q)<Radius*Radius;});
        };
        for(const auto& House:Houses)
        {
            const auto& Plot=Town.Plots[House.Plot];
            const V F=Plot.Face,R=Z^F,P=Plot.Origin+F*Plot.HalfDepth;
            const V Scale=House.Scale;
            const int Form=House.Form;
            const double Yaw=F.Rotation().Yaw;
            const bool Wharf=P.Z<17. && Survey::RiverDistance(P.X,P.Y)<23.;
            const bool Close=InVesperClose(P);
            const bool Trade=Wharf || Close || (P.Z<52. && Tenant.FRand()<.3f);
            auto Exposed=[&](V Root,V Face,double Depth,double Half)
            {
                const Survey::FTownPlot Bay{Root+Face*(Depth*.5),Face,Half,Depth*.5};
                for(const auto& Other:Town.Plots)
                    if(&Other!=&Plot && Overlaps(Bay,Other))return false;
                return true;
            };
            // Deep rear windows open onto a drying cupboard in some service
            // lanes. Its knees sit above head height, even on a rising lane.
            if(Form<6 && (Close || Wharf || P.Z<52.) && Joiner.FRand()<.42f)
            {
                const V Back=Plot.Origin-F*Plot.HalfDepth;
                const V Window=Back+R*(2.9*Scale.Y*Joiner.RandRange(-1,1));
                const V Sill=Window+Z*(4.47*Scale.Z);
                bool Free=Exposed(Window,-F,1.34,1.04*Scale.Y) && Spaced(Bays,Window,19.);
                for(double End:{-1.,0.,1.})
                {
                    const V Foot=Window-F*.89+R*End;
                    if(Sill.Z-.87*Scale.Z-Understory::FloorAt(Foot.X,Foot.Y)<2.73) Free=false;
                }
                if(Free)
                {
                    Town.Kit.Add(TEXT("ValeFaceLouvre"),Sill,Yaw+180.,Scale);
                    Bays.Add(Window);
                }
            }
            // Shop boards occupy the existing flagged entrance apron. Leave
            // both door jambs and the downspout clear, even on narrow plots.
            if(Trade && Scale.Z>.75)
            {
                // Offset the two stone counters half a board to clear the
                // built-in billet store on A and the rain butt on C.
                constexpr double Windows[]={-2.583,-3.128,-.224,-2.12,-2.672,-3.128};
                const V Bay=P+R*(Windows[Form]*Scale.Y);
                const bool Shop=(Form==0 && !House.Basin) || Form==1 || Form==2;
                if(Shop && !House.Sign && Spaced(Counters,Bay,28.) && Exposed(Bay,F,1.5,1.31*Scale.Y))
                {
                    Town.Kit.Add(TEXT("ValeFaceShambles"),Bay,Yaw,Scale);
                    Town.Blockers.Block(Bay+F*.637-Z*.018,F*.362,R*(1.13*Scale.Y),.823*Scale.Z,Stone);
                    Counters.Add(Bay);
                }
                else if(Form==4)
                {
                    // The drying board is part of the original shop front.
                    const V Shelf=Bay+F*.533+Z*(.775*Scale.Z);
                    Town.Kit.Add(TEXT("ValeFaceRiddles"),Shelf+R*.36,Yaw-4.,V(.68));
                    Town.Kit.Add(TEXT("ValeFaceCreel"),Shelf-R*.603,Yaw+28.,V(.61));
                }
                else if(Form==0 && Tenant.FRand()<.62f)
                    Town.Kit.Add(TEXT("ValeFaceBillets"),P-R*(.782*Scale.Y)+F*.431+Z*(1.06*Scale.Z),
                        Yaw,V(.69,.74*Scale.Y,.69));
                if(!House.Sign && (Form==3 || Form==4 || Form==5) &&
                   Spaced(Cloths,Bay,24.) && Exposed(Bay,F,1.84,1.66*Scale.Y))
                {
                    // Project the eave into the air above the kerb, well
                    // clear of even the lowest sloping stone thresholds.
                    const V Base=Bay+Z*(3.39*Scale.Z-2.851);
                    Town.Kit.Add(TEXT("ValeFaceCanopy"),Base,Yaw,V(.91,.89*Scale.Y,.88));
                    if(Form==3 && !House.Basin)
                        Town.Kit.Add(TEXT("ValeFaceFlax"),Base+Z*2.27,Yaw,V(.89,.84*Scale.Y,.91));
                    Cloths.Add(Bay);
                }
            }

            // The side lights are on a common nine-metre return, unscaled
            // along the gable. Some upper hoods survive on the weather side.
            for(double Sign:{-1.,1.})
            {
                const V Out=R*Sign,Along=Z^Out;
                const V WallCentre=Plot.Origin+Out*(4.99*Scale.Y);
                const double Turn=Out.Rotation().Yaw;
                const bool WaterEnd=Wharf && FMath::Abs(Out.X)>.73;
                const bool Hillside=WallCentre.X> -14. && WallCentre.X<34. &&
                    WallCentre.Y> -214. && WallCentre.Y< -140.;
                if(!WaterEnd && !Hillside && Tenant.FRand()>(Close?.84f:.38f))continue;
                const bool LowSide=Tenant.FRand()<.5f;
                for(int I=0;I<2;++I)
                {
                    const V Bay=WallCentre+Along*(I?2.51:-2.22);
                    if(!Exposed(Bay,Out,.87,.88))continue;
                    const V Test=Bay+Out*.82;
                    const double GroundLevel=Understory::FloorAt(Test.X,Test.Y);
                    const int Level=Hillside && I ? 2 : int(LowSide!=bool(I));
                    const double Sill=(.83+(Level?3.64+(Level-1)*3.07:0.))*Scale.Z;
                    if(Bay.Z+Sill-GroundLevel>.64 && (WaterEnd || Hillside || I==0 || Tenant.FRand()<.44))
                        Town.Kit.Add(TEXT("ValeFaceReturn"),Bay+Z*Sill,Turn,V(1.,1.,Scale.Z));
                }
                if(WaterEnd && Out.X<0. && Spaced(Nets,WallCentre,21.) &&
                   Exposed(WallCentre,Out,.86,1.81))
                {
                    // The brackets straddle the flue. The lifted footrope
                    // clears even the widest part of the chimney breast.
                    const V Peg=WallCentre+Along*.157+Z*(3.09*Scale.Z);
                    Town.Kit.Add(TEXT("ValeFaceHerring"),Peg,Turn,V(.98,.764,.93*Scale.Z));
                    Nets.Add(WallCentre);
                }
            }
        }
        UE_LOG(LogTemp,Display,TEXT("VALE_CLOSES %d counters, %d awnings, %d net racks on gables, %d drying bays"),
               Counters.Num(),Cloths.Num(),Nets.Num(),Bays.Num());
    }
}

void FVale::Houses(TArray<FWyndDoor>& WyndDoors)
{
    FRandomStream Build(51173),Joinery(27563),Roofs(56893);
    TArray<TPair<V,int>> Fronts;
    TArray<TPair<V,int>> Crofts;
    TArray<FTenement> Tenements;
    const FName Family[]={TEXT("ValeHouseA"),TEXT("ValeHouseB"),TEXT("ValeHouseC"),TEXT("ValeHouseD"),
                          TEXT("ValeHouseE"),TEXT("ValeHouseF"),TEXT("ValeHouseG")};
    const FName Detail[]={TEXT("ValeFaceA"),TEXT("ValeFaceB"),TEXT("ValeFaceC"),TEXT("ValeFaceD"),
                          TEXT("ValeFaceE"),TEXT("ValeFaceF"),TEXT("ValeFaceG")};
    // The sealed houses keep their short stoops where the verge allows.
    auto Stoop=[&](V Sill,V Face,double WidthScale)
    {
        const V R=Z^Face,Wing=R*(1.09*WidthScale);
        for(int I=1;I<=3;++I)
        {
            const V Step=Sill+Face*(1.05+.34*(I-.5))-Z*(.165*I);
            const double Level=Understory::FloorAt(Step.X,Step.Y)+.104*Survey::Path(Step.X,Step.Y);
            if(Step.Z-Level<.07) break;
            bool Clear=true;
            for(V Sample:{Step-Wing,Step,Step+Wing})
                if(Survey::RoadDistance(Sample.X,Sample.Y)<-.38) Clear=false;
            if(!Clear)break;
            const double H=FootingDepth(Step,Face*.17,Wing)+.4;
            Kit.Add(I%2?TEXT("ValeTreadB"):TEXT("ValeTreadA"),Step,Face.Rotation().Yaw+180.,V(.34/.42,.545*WidthScale,1.));
            Trim.Block(Step-Z*H,Face*.161,Wing-R*.014,H-.21,Stone,13);
            Floor.Block(Step-Z*H,Face*.17,Wing,H,Stone);
        }
    };
    auto House=[&](V P,V Face,double Width,double Height,int Style,bool Fixed=false,
                   TOptional<EWyndHome> Home={})
    {
        const V R=Z^Face;
        const bool Inn=Style<0;
        const double Depth=Inn?8.:9.;
        Survey::FTownPlot Plot{P-Face*(Depth*.5),Face,Width*.5,Depth*.5};
        // Protect the narrow sightline above High Wynd's gallery even when a
        // different seed changes the tenements on the next two switchbacks.
        if(!Fixed && Plot.Origin.X>-24. && Plot.Origin.X<93. &&
            FMath::Abs(Plot.Origin.Y+191.5-.084*(Plot.Origin.X+65.2))<12.4) return;
        if(!Fixed&&!ClearPlot(Plot,Plots))return;
        // Retain the surveyed lots and the random stream used by town planning.
        // Avoid repeating the same skyline and lit panes in consecutive bays.
        if(!Fixed && Height>.7)
        {
            uint32 Neighbours=0;
            for(const auto& T:Fronts)
                if(V::DistSquared2D(P,T.Key)<254.) Neighbours|=1u<<T.Value;
            for(int J=0;J<4 && (Neighbours&(1u<<Style));++J) Style=(Style+3)%5;
            Height*=Joinery.FRandRange(.96f,1.08f);
        }
        if(!Inn) Fronts.Emplace(P,Style);
        const FRotator Yaw=Face.Rotation();
        // F and G share the porch and plan of B and E. The low crofts use
        // two full storeys instead of compressing three, the door included.
        const bool Croft=Style==4 && Height<.70;
        const bool Loft=Style==1 && (P.Z<21. || (!Fixed && Roofs.FRand()<.48));
        const int Model=Croft?6:Loft?5:Style;
        const V Scale(1.,Width*.1,Croft?.50+.74*Height:Height);
        // ValeHouseOpenC brings the jamb inboard to clear the fitted room.
        const V Jamb=R*((Inn?2.4:Home?OpenCentre(Model):DoorCentres[Model])*Scale.Y);
        if(!Fixed)
        {
            const V Sill=P+Jamb+Face*.47;
            const double Bed=Understory::FloorAt(Sill.X,Sill.Y)+.104*Survey::Path(Sill.X,Sill.Y);
            P.Z+=FMath::Clamp(Bed+.1-P.Z,-.22,.36);
            Plot.Origin.Z=P.Z;
        }
        Plots.Add(Plot);
        const V U=Face*Plot.HalfDepth,W=R*Plot.HalfWidth;
        const double Drop=FootingDepth(Plot.Origin,U,W);
        const double Cellar=Drop+1.2;
        if(Home)
        {
            WyndDoors.Add({P+Jamb,Face,*Home});
            OpenHouse(*this,Plots.Last(),Scale,Model,Cellar,WyndDoors.Last());
        }
        else if(Croft)
        {
            Blockers.Block(Plot.Origin-Z*Cellar,U,W,Cellar+Height*13.6,Stone);
            Plinth(*this,Plot,Cellar);
        }
        // Maintain a level doorway even when the approach changes grade.
        const double Reach=Inn?1.45:1.08;
        const V Walk=P+Face*(Reach*.5-.03);
        if(!Inn) Kit.Add(TEXT("ValePaveB"),Walk-Z*.017,Yaw.Yaw,V((Reach+.1)/4.,Width/6.4,1.));
        const double Skirt=FMath::Max(Cellar,FootingDepth(Walk,Face*(Reach*.5),W)+.65);
        Floor.Block(Walk-Z*Skirt,Face*(Reach*.5),W,Skirt-.005,Stone);
        Trim.Block(Walk-Z*Skirt,Face*(Reach*.5-.02),W-R*.02,Skirt-(Inn?.01:.13),Stone,13);
        if(Inn)
        {
            for(const TCHAR* Name:{TEXT("InnRoof"),TEXT("InnStores"),TEXT("InnWalk")})
                Kit.Add(Name,P,Yaw.Yaw);
            // Fill the recess beside the jamb with a waist-high wood shelter.
            // Scale around the shelter's centre to keep the pail on the verge.
            Kit.Add(TEXT("InnGarden"),P-R*2.395,Yaw.Yaw,V(1.24,1.57,1.61));
            Trim.Block(Plot.Origin-Face*3.94-Z*Cellar,Face*.12,R*4.99,Cellar+7.1,Stone,13);
            Lights.Add(P+Face*.84+R*.9+Z*2.49);
            for(double Y0:{-4.3,4.26})
                Kit.Add(TEXT("WyndIvy"),P+Face*.068+R*Y0+Z*3.8,Yaw.Yaw,V(1.,1.13,1.3));
            for(double Y0:{-4.26,-.1,4.21})
                Blockers.Block(P+R*Y0+Face*.22,Face*.61,R*.46,1.48,Stone);
            return;
        }
        if(Croft)
        {
            Stoop(P+Jamb,Face,Scale.Y);
            // Each outfield has a slightly different mix of byres, dairies
            // and wool lofts. Prefer another roofline within sight of a neighbour.
            // Keep the town planner's random stream and original street datum.
            const FName Shell[]={TEXT("ValeHouseG"),TEXT("ValeHouseH"),TEXT("ValeHouseI")};
            const int First=(Crofts.Num()+1)%3;
            int Roof=First;
            double Best=-1.;
            for(int I=0;I<3;++I)
            {
                const int Choice=(First+I)%3;
                double Gap=60.*60.;
                for(const auto& Other:Crofts)
                    if(Other.Value==Choice) Gap=FMath::Min(Gap,V::DistSquared2D(P,Other.Key));
                if(Gap>Best) { Roof=Choice; Best=Gap; }
            }
            Crofts.Emplace(P,Roof);
            Kit.Add(Shell[Roof],P,Yaw.Yaw,Scale);
            if(FParse::Param(FCommandLine::Get(),TEXT("AuditCrofts")))
            {
                const V Road=P+Face*7.;
                UE_LOG(LogTemp,Display,TEXT("VALE_CROFT %s%d %.2f %.2f %.1f 13 0"),
                    *Shell[Roof].ToString(),Crofts.Num(),Road.X,Road.Y,(-Face).Rotation().Yaw);
            }
            if(Roof) Kit.Add(Roof==1?TEXT("ValeFaceDairy"):TEXT("ValeFaceFleece"),P,Yaw.Yaw,Scale);
            // The crocks and working tools all stand on the same paved apron.
            // Stop short of the arched doorway and leave the full path open.
            const double End=Roof?-.53:-1.31;
            Blockers.Block(P+Face*.42+R*((End-4.01)*.5*Scale.Y)-Z*.03,
                Face*.36,R*((End+4.01)*.5*Scale.Y),.971*Scale.Z,Bark,Wood);
        }
        if(Croft) Kit.Add(Detail[Model],P,Yaw.Yaw,Scale);
        // Match the surviving oil lamps on the stone and merchant fronts in ValeHouses.py.
        if(Style==0 || Style==2) Lights.Add(P+Face*.96+R*2.5*Scale.Y+Z*2.43*Height);
        if(Build.FRand()<.41)
            Kit.Add(TEXT("WyndIvy"),P+Face*.12+R*(Width*.435)+Z*Build.FRandRange(3.4,5.6),
                Yaw.Yaw,V(.9,1.2,Build.FRandRange(.82,1.62)));
        for(int I=0;I<3;++I)
        {
            const V Q=P+Face*Build.FRandRange(.84,1.07)+R*Build.FRandRange(-Width*.49,Width*.49);
            Kit.Add(I==0?TEXT("WyndLeaves"):TEXT("WyndTuft"),Q,Build.FRandRange(0,360),V(.7));
        }
        // Attach signs to the projecting upper floor. A rain trough sits under
        // the opposite window, clear of the door and the built-in wood store.
        const bool Cooper=Fronts.Num()==1;
        const bool Tradesman=P.Z<55. && Height>.84 && (Joinery.FRand()<.195 || Cooper);
        if(Tradesman)
        {
            const double Size=Joinery.FRandRange(.78f,1.03f);
            // The cooper's projecting oilskin takes the place of the sign.
            // Retain its size draw to keep the other plots reproducible.
            if(!Cooper)
                Kit.Add(TEXT("ValeShingle"),P+Face*Jetty[Style]-R*(1.65*Scale.Y)+Z*(4.16*Height),
                    Yaw.Yaw,V(Size));
        }
        const bool Basin=Height>.78 && Joinery.FRand()<.16;
        if(Basin)
        {
            const V Step=P+R*((Style==0 || Style==3 ? -2.89:3.57)*Scale.Y)+Face*.635;
            Kit.Add(TEXT("ValeTrough"),Step-Z*.028,Yaw.Yaw,V(.91,Scale.Y,.94));
            Blockers.Block(Step-Z*.1,Face*.275,R*(.68*Scale.Y),.64,Stone);
        }
        if(!Home && !Croft)Tenements.Add({Plots.Num()-1,Model,Scale,Basin,Tradesman && !Cooper,P+Jamb,Cellar});
    };

    // The first two bays frame the distant keep. An inhabited gallery crosses
    // above the landing. The old six-piece inn keeps its original proportions.
    const V Base(-61.,-191.,40.),D=V(13.,1.,0.).GetSafeNormal(),R=Z^D;
    auto Street=[&](double U,double Side,double Z0){return Base+D*U+R*Side+Z*Z0;};
    if(FParse::Param(FCommandLine::Get(),TEXT("ValeCast")))
    {
        // One walkable review of all six sculpts. Keep the real frontage,
        // thresholds and collision intact. Match the grade of the inn landing.
        const auto Figure=[&](const TCHAR* Name,double Along,double Across,double Turn)
        {
            const V P=Street(Along,Across,.25*Along/FMath::Sqrt(170.)-.006);
            Kit.Cast.Emplace(Name,FTransform(FRotator(0.,(-D).Rotation().Yaw+Turn,0.),P));
            UE_LOG(LogTemp,Display,TEXT("WYND_CAST %s %s"),Name,*P.ToString());
        };
        // Stagger the larger wings. Keep the three upright humans level
        // with one another so perspective doesn't mask the height differences.
        Figure(TEXT("ValeBenediction"),6.80,-2.62,-16.);
        Figure(TEXT("ValeLament"),7.68,-1.35,-11.);
        Figure(TEXT("ValeKnight"),7.12,.115,1.);
        Figure(TEXT("ValeSorcerer"),7.13,.97,8.);
        Figure(TEXT("ValeWatchman"),7.10,1.778,13.);
        Figure(TEXT("ValeWatcher"),6.81,2.68,16.);
    }
    House(Street(5.9,-3.55,.16),R,10.,1.,-1,true,EWyndHome::Inn);
    House(Street(5.95,3.56,.15),-R,10.,.92,0,true,EWyndHome::Cooper);
    for(double Side:{-1.,1.})
    {
        House(Street(-4.68,Side*3.87,-1.02),-Side*R,10.,1.,Side<0?3:1,true,
              Side<0?EWyndHome::Armory:EWyndHome::Fisher);
        House(Street(16.05,Side*3.46,1.08),-Side*R,9.9,.95,Side<0?1:2,true,
              Side<0?EWyndHome::Weaver:EWyndHome::Mender);
        House(Street(26.42,Side*3.65,4.11),-Side*R,10.6,.96,Side<0?0:4,true,
              Side<0?EWyndHome::Chandler:EWyndHome::Spinner);
    }
    // Leave a break in the uphill row below the keep.
    for(int I:{-1,1})
        House(V(-18.-I*1.66,-188.+I*9.6,47.-I*.36),V(-.9864,-.1644,0.).GetSafeNormal(),
            9.61,.82+.05*I,I<0?0:1,true,I<0?EWyndHome::Brewhouse:EWyndHome::NetLoft);
    const V Passage=Street(21.,0.,6.18);
    Kit.Add(TEXT("ValeGallery"),Passage,R.Rotation().Yaw,V(1.12,1.,1.));
    Blockers.Block(Passage,R*3.62,D*1.53,3.66,Stone);
    // Hang the lamp from the first joist left of centre. Leave the
    // middle of the arch open so the continuation of the stair is visible.
    const V Hook=Passage-D*1.32-R*(.918*1.12)-Z*.093;
    const V Pendant=Hook-Z*.79;
    Trim.Rod(Hook,Pendant+Z*.68,.018,.019,Iron,34,6);
    Kit.Add(TEXT("WyndLantern"),Pendant,0.,V(1.26));
    GalleryLight=Pendant+Z*.28-D*.18;
    // A pitched cloth shelters the cooper's stacks and a rack of drying flax.
    const V Rack=Street(3.18,3.56,.15);
    Kit.Add(TEXT("ValeFaceCanopy"),Rack+Z*.137,(-R).Rotation().Yaw);
    Kit.Add(TEXT("ValeFaceFlax"),Rack+Z*2.543,(-R).Rotation().Yaw);
    Kit.Add(TEXT("ValeFaceBillets"),Street(1.59,-2.93,1.287),R.Rotation().Yaw);
    const V Creel=Street(1.481,2.946,.129);
    Kit.Add(TEXT("ValeFaceCreel"),Creel,D.Rotation().Yaw+19.);
    Blockers.Round(Creel,.319,.62,Stone,Wall,10);
    // Damp runs down one side of the gallery from a break in the gutter.
    const V Spout=Passage-D*1.685-R*2.896+Z*2.468;
    Kit.Add(TEXT("WyndIvy"),Spout,(-D).Rotation().Yaw,V(1.12,1.51,1.98));
    Kit.Add(TEXT("WyndIvy"),Spout+R*.839,(-D).Rotation().Yaw+4.,V(1.,.89,.83));
    const V Draper=Street(12.84,-2.77,1.077);
    Kit.Add(TEXT("ValeDraper"),Draper,D.Rotation().Yaw);
    Blockers.Block(Draper-Z*.05,D*1.18,R*.45,1.29,Stone);
    const V Barrels=Street(2.71,2.92,.145);
    Kit.Add(TEXT("ValeCooper"),Barrels,(-R).Rotation().Yaw-9.,V(.84));
    Blockers.Block(Barrels,D*.73,R*.48,.97,Stone);
    for(double U:{1.36,3.49,6.07})
        Kit.Add(TEXT("WyndLeaves"),Street(U,2.32,.009),U*29.,V(1.32));
    WyndCellar(*this);
    // Winding residential terraces and tightly built riverfronts. Set short
    // facades on narrow lots and reject plots that would cover a path or quay.
    // Set the quay walls in short tangents along the river. The wall foot
    // runs below water and roofs loosely follow the climb of the quay.
    FRandomStream Tide(7391);
    MillSupports(*this);
    for(double Side:{-1.,1.})
    {
        V PreviousToe=V::ZeroVector;
        for(int I=0;I<11;++I)
        {
            const V A=Survey::Quay(-170.+I*11.,Side),B=Survey::Quay(-159.+I*11.,Side);
            const V F=-Side*(Z^(B-A).GetSafeNormal2D());
            const V M=(A+B)*.5;
            const bool Mill=Side<0. && (I==2 || I==3);
            if(Mill){PreviousToe=V::ZeroVector;continue;}
            const bool Slip=Side>0. && I==2;
            if(Slip) FerryStair(*this,A,B,F);
            else WallRun(A,B,true);
            Pave(A-F*1.51,B-F*1.51,3.24);
            // Carry the cobbles to the sill and close the edge at the
            // landings. Turn the winding on the opposite bank.
            const V Sill=A-F*3.45,Toe=B-F*3.45;
            const int32 Surface=Trim.Pos.Num();
            for(V Vtx:{A,B,Toe,Sill})
                Trim.Push(Vtx-Z*.052,Z,FColor(165,156,143),Ground,2.);
            if(Side>0.) Trim.Indices.Append({Surface,Surface+2,Surface+1,Surface,Surface+3,Surface+2});
            else Trim.Indices.Append({Surface,Surface+1,Surface+2,Surface,Surface+2,Surface+3});
            // Fill the wedge left by a bend on the outer bank. The inside
            // of the turn is already covered by the overlapping flights.
            if(!PreviousToe.IsZero() && ((Sill-PreviousToe)|(B-A))>.01)
            {
                const int32 Last=Trim.Push(PreviousToe-Z*.052,Z,FColor(165,156,143),Ground,2.);
                if(Side>0.)
                {
                    Trim.Indices.Append({Surface,Last,Surface+3});
                    Floor.Triangle(A,Sill,PreviousToe,Stone,Ground);
                }
                else
                {
                    Trim.Indices.Append({Surface,Surface+3,Last});
                    Floor.Triangle(A,PreviousToe,Sill,Stone,Ground);
                }
            }
            PreviousToe=Toe;
            // Both returns are visible beside the mill's short forebay.
            const bool StartPier=I==0 || (Side<0. && I==4);
            const bool FinalPier=I==10 || (Side<0. && I==1);
            for(bool EndPier:{false,true})
            {
                if(!(EndPier?FinalPier:StartPier)) continue;
                const V End=EndPier?B:A;
                const V Outer=End-F*.09,Inner=End-F*3.41;
                const bool Flip=EndPier?Side<0.:Side>0.;
                const V L=(Flip?Inner:Outer)-Z*.094,H=(Flip?Outer:Inner)-Z*.094;
                const V Drop=Z*(End.Z-Survey::Water(End.X)+.55);
                Trim.Quad(L-Drop,H-Drop,H,L,Stone,13);
                Blockers.Quad(L-Drop,H-Drop,H,L,Stone);
            }
            const V Porch=M-F*Tide.FRandRange(3.13f,3.6f)+Z*.14;
            // Lower timber bays in front of the keep and the cathedral leave
            // gaps between the stone gables for the distant skyline.
            constexpr int West[]={0,2,0,0,4,0,1,4,2,0,4},East[]={2,0,4,1,4,2,0,4,1,0,1};
            const int Form=Side<0.?West[I]:East[I];
            const double Width=FMath::Min(10.2,(B-A).Size2D()-Tide.FRandRange(.95f,2.38f));
            const bool Wharf=Side>0. ? I<10 : (I>=4 && I<6);
            if(Side>0. && I==3)
            {
                // A low covered trading yard above the landing opens a gap
                // between the tall roofs, directly below the east spires.
                const V Row=Z^F;
                const V Stalls=Porch-F*1.35-Z*.034;
                for(double Sign:{-1.,1.})
                {
                    const V Booth=Stalls+Row*(2.33*Sign)+Z*(.103*Sign);
                    const V Landing=Booth+F*.17;
                    Kit.Add(TEXT("ValePaveB"),Landing,F.Rotation().Yaw,V(.83,.68,1.));
                    Trim.Block(Landing-Z*1.3,F*1.64,Row*2.14,1.15,Stone,13);
                    Floor.Block(Landing-Z*1.3,F*1.66,Row*2.16,1.3,Stone);
                    Kit.Add(Sign<0.?TEXT("ValeWoodpile"):TEXT("ValeStall"),Booth,F.Rotation().Yaw,V(1.22));
                    Blockers.Block(Booth-Z*.22,F*.94,Row*1.98,Sign<0.?2.28:2.97,Stone);
                    Plots.Add({Booth,F,2.1,1.12});
                }
            }
            else House(Porch,F,Width,(Form==4?.77:Form==1?.91:.83)+Build.FRandRange(-.035,.064),Form,Wharf);
            if(Slip) continue;
            const bool Dock=Side>0. ? (I==3 || I==6 || I==9) : (I==4 || I==7);
            if(Dock)
                Stage(*this,M,F,Tide.FRandRange(6.2f,9.2f),I==3?3.86:2.94,Tide);
            else if(I%4!=2)
            {
                V Tie=FMath::Lerp(A,B,(I%3==2?.68:.23))+F*.70;
                const double Bed=Survey::Water(Tie.X);
                const double Reach=(Tie.Z-Bed)*.234;
                Tie.Z=Bed-.35;
                Kit.Add(TEXT("ValeMooring"),Tie,F.Rotation().Yaw,V(1.12,1.12,Reach));
            }
            // Hang one length of repaired net outside each working quay.
            // Fasten the ends to a single pitched wall run above the boats.
            if((Side>0. && I==1) || (Side<0. && I==5))
            {
                const V Spar=FMath::Lerp(A,B,Side>0.?.78:.29)+F*.227+Z*.673;
                const V Along=Z^F;
                const double Rise=((B.Z-A.Z)/(B-A).Size2D())*Side;
                Kit.Slope(TEXT("ValeFaceHerring"),Spar,
                    FRotationMatrix::MakeFromXY(F,Along+Z*Rise).Rotator(),V(1.,.926,.912));
            }
            // A smaller spare fender dries on the path side beside the casks.
            if(I==1 && Side>0.)
            {
                const V Hitch=FMath::Lerp(A,B,.605)-F*.231+Z*.762;
                Kit.Add(TEXT("ValeFaceMooring"),Hitch,(-F).Rotation().Yaw,V(.72,.66,.49));
                Kit.Slope(TEXT("WyndLeaves"),FMath::Lerp(A,B,.651)-F*.69+Z*.008,
                    (B-A).Rotation(),V(.78,.72,.67));
            }
            // Offset spurs and tide-worn stones interrupt the retaining wall.
            // The water pass reads the rocks to draw their downstream wakes.
            const V Spur=FMath::Lerp(A,B,Side>0.?.08:.92);
            const double Flow=Survey::Water(Spur.X);
            const V Foot(Spur.X,Spur.Y,Flow-.61);
            // Battered buttresses step back from a heavy water table into
            // alternating dressed necks. Rise varies with the quay grade.
            const V Tangent=Z^F;
            const int Courses=I%3==1 ? 3:2;
            const double Drop=I%4==3?.52:I%3==0?1.38:.84;
            const double Lift=(Spur.Z-Foot.Z-Drop)/Courses;
            for(int K=0;K<Courses;++K)
            {
                const double Depth=.257+.148*(Courses-K);
                const V Root=Foot+Z*(K*Lift)+F*(Depth-.06);
                Trim.Block(Root,F*Depth,Tangent*(Depth+.16),Lift-.146,Stone,32);
                Trim.Block(Root+Z*(Lift-.153),F*(Depth+.07),Tangent*(Depth+.23),.153,FColor(148,141,129),32);
                // A split chamfer on the nose catches a thin raking highlight.
                const V Head=Root+Z*(Lift-.196)+F*(Depth-.074);
                Trim.Block(Head,Tangent*.239-F*.239,-Tangent*.239-F*.239,.193,Stone,32);
                Blockers.Block(Root,F*Depth,Tangent*(Depth+.16),Lift,Stone);
            }
            // Projecting stone runnels carry gutter water clear of the wall.
            if(!Dock && I%3!=2)
            {
                const V Drain=M+F*.62-Z*.16;
                Trim.Block(Drain-Z*.13,F*.58,Tangent*.23,.13,Stone,32);
                for(double Sign:{-1.,1.})
                {
                    Trim.Block(Drain+Tangent*(Sign*.176),F*.58,Tangent*.054,.152,Stone,32);
                    Trim.Rod(Drain-F*.46-Z*.74+Tangent*(Sign*.134),Drain+F*.26+Tangent*(Sign*.134),
                        .13,.099,Stone,13,6);
                }
            }
            for(int J=0;J<6;++J)
            {
                const double S=Tide.FRandRange(.49f,1.63f);
                const V Rock=Foot+F*Tide.FRandRange(.6f,2.1f)+(Z^F)*Tide.FRandRange(-1.46f,1.46f);
                Kit.Add(J%2?TEXT("MossRockB"):TEXT("MossRockC"),Rock+Z*(.53-.25*S),
                    Tide.FRandRange(-180.f,180.f),V(S,.92*S,.69*S));
            }
            // Lamplight marks the working landings.
            if(Dock)
            {
                const V Point=FMath::Lerp(A,B,.72)+Z*.90;
                Kit.Add(TEXT("WyndLantern"),Point,F.Rotation().Yaw,V(1.54));
                Lights.Add(Point+Z*.53+F*.24);
            }
            if((Side>0.?I:I+1)%3!=2)
            {
                const V Root=FMath::Lerp(A,B,Tide.FRandRange(.16,.68))+F*.29+Z*.94;
                Kit.Add(TEXT("WyndIvy"),Root,F.Rotation().Yaw,V(1.38,1.93,Tide.FRandRange(1.1,2.8)));
                Kit.Add(TEXT("WyndIvy"),Root+(B-A)*.085-Z*.04,F.Rotation().Yaw,V(.84,1.63,Tide.FRandRange(1.9,3.9)));
            }
        }
    }
    for(const auto& S:Survey::Streets())
    {
        if(S.Type==Survey::Trail || S.Type==Survey::Ledge)continue;
        const V Along=(S.B-S.A).GetSafeNormal2D(),Across=Z^Along;
        const double Run=V::Dist2D(S.A,S.B);
        if(FMath::Abs(S.B.Z-S.A.Z)/Run>.32)continue;
        for(double Side:{-1.,1.})
        for(double U=Build.FRandRange(4.5,7.9);U<Run-3.;U+=Build.FRandRange(10.95,13.05))
        {
            const V P=FMath::Lerp(S.A,S.B,U/Run);
            const bool Croft=P.X< -224. || FMath::Abs(P.Y)>270.;
            if(P.X>85. || (P.X>56.&&P.Y<0.) || (Croft && (P.X>8. || Build.FRand()>.14)))continue;
            const double Setback=S.Half+Build.FRandRange(.78,1.94)+(Croft?3.:0.);
            const V Front=P+Side*Setback*Across+Z*.11;
            House(Front,-Side*Across,Build.FRandRange(8.25,10.83),
                Croft?Build.FRandRange(.54,.67):Build.FRandRange(.76,1.1),Croft?4:Build.RandRange(0,4));
        }
    }
    // Choose the occupied plots before batching the sealed background
    // facades. Never leave a second static door or solid box in the passage.
    VesperHomes(*this,Tenements,WyndDoors);
    for(const auto& T:Tenements)
    {
        const auto& Plot=Plots[T.Plot];
        if(Plot.Occupied) continue;
        const V F=Plot.Face,U=F*Plot.HalfDepth,W=(Z^F)*Plot.HalfWidth;
        Plinth(*this,Plot,T.Cellar);
        Stoop(T.Sill,F,T.Scale.Y);
        Blockers.Block(Plot.Origin-Z*T.Cellar,U,W,T.Cellar+T.Scale.Z*13.6,Stone);
        Kit.Add(Family[T.Form],Plot.Origin+U,F.Rotation().Yaw,T.Scale);
        Kit.Add(Detail[T.Form],Plot.Origin+U,F.Rotation().Yaw,T.Scale);
    }
    FitCloses(*this,Tenements);
    PulleyLines(*this,Tenements);
    UE_LOG(LogTemp,Display,TEXT("VALE_PLOTS %d"),Plots.Num());
}
}
