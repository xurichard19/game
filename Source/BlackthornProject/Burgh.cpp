#include "Masonry.h"
#include "Workshop.h"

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
}

void FVale::Houses(TArray<FWyndDoor>& WyndDoors)
{
    FRandomStream Build(51173),Joinery(27563),Roofs(56893);
    TArray<TPair<V,int>> Fronts;
    const FName Family[]={TEXT("ValeHouseA"),TEXT("ValeHouseB"),TEXT("ValeHouseC"),TEXT("ValeHouseD"),
                          TEXT("ValeHouseE"),TEXT("ValeHouseF"),TEXT("ValeHouseG")};
    const FName Detail[]={TEXT("ValeFaceA"),TEXT("ValeFaceB"),TEXT("ValeFaceC"),TEXT("ValeFaceD"),
                          TEXT("ValeFaceE"),TEXT("ValeFaceF"),TEXT("ValeFaceG")};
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
        // Door centres match the five porch positions in ValeHouses.py.
        constexpr double Doors[]={1.06,-.52,-3.1,1.11,1.04};
        const V Jamb=R*((Inn?2.4:Doors[Style])*Scale.Y);
        if(!Fixed)
        {
            const V Sill=P+Jamb+Face*.47;
            const double Bed=Understory::FloorAt(Sill.X,Sill.Y)+.104*Survey::Path(Sill.X,Sill.Y);
            P.Z+=FMath::Clamp(Bed+.1-P.Z,-.22,.36);
            Plot.Origin.Z=P.Z;
        }
        if(Home) WyndDoors.Add({P+Jamb,Face,*Home});
        Plots.Add(Plot);
        const V U=Face*Plot.HalfDepth,W=R*Plot.HalfWidth;
        const double Drop=FootingDepth(Plot.Origin,U,W);
        const double Cellar=Drop+1.2;
        Blockers.Block(Plot.Origin-Z*Cellar,U,W,Cellar+Height*13.6,Stone);
        if(Drop>.58)
        {
            // A rubble plinth with a dressed weather course runs round all
            // three returns. Keep both below the threshold and the windows.
            Trim.Block(Plot.Origin-Z*Cellar,U+Face*.036,W+R*.036,Cellar-.36,Stone,13);
            Trim.Block(Plot.Origin-Z*.395,U+Face*.082,W+R*.082,.153,FColor(124,120,111),32);
        }
        // Maintain a level doorway even when the approach changes grade.
        const double Reach=Inn?1.45:1.08;
        const V Walk=P+Face*(Reach*.5-.03);
        if(!Inn) Kit.Add(TEXT("ValePaveB"),Walk-Z*.017,Yaw.Yaw,V((Reach+.1)/4.,Width/6.4,1.));
        const double Skirt=FMath::Max(Cellar,FootingDepth(Walk,Face*(Reach*.5),W)+.65);
        Floor.Block(Walk-Z*Skirt,Face*(Reach*.5),W,Skirt-.005,Stone);
        Trim.Block(Walk-Z*Skirt,Face*(Reach*.5-.02),W-R*.02,Skirt-(Inn?.01:.13),Stone,13);
        // Step down from a high doorway only where there is verge to spare.
        // The half-width of even the narrow closes stays clear at the bend.
        for(int I=1;I<=3;++I)
        {
            const V Step=P+Jamb+Face*(Reach-.03+.34*(I-.5))-Z*(.165*I);
            const double Level=Understory::FloorAt(Step.X,Step.Y)+.104*Survey::Path(Step.X,Step.Y);
            if(Step.Z-Level<.07) break;
            const V Wing=R*(1.09*Scale.Y);
            bool Clear=true;
            for(V Sample:{Step-Wing,Step,Step+Wing})
                if(Survey::RoadDistance(Sample.X,Sample.Y)<-.38) Clear=false;
            if(!Clear)break;
            const double H=FootingDepth(Step,Face*.17,Wing)+.4;
            Kit.Add(I%2?TEXT("ValeTreadB"):TEXT("ValeTreadA"),Step,Yaw.Yaw+180.,V(.34/.42,.545*Scale.Y,1.));
            Trim.Block(Step-Z*H,Face*.161,Wing-R*.014,H-.21,Stone,13);
            Floor.Block(Step-Z*H,Face*.17,Wing,H,Stone);
        }
        if(Inn)
        {
            for(const TCHAR* Name:{TEXT("MoonInn"),TEXT("InnDoor"),TEXT("InnRoof"),TEXT("InnStores"),TEXT("InnWalk")})
                Kit.Add(Name,P,Yaw.Yaw);
            // Fill the recess beside the jamb with a waist-high wood shelter.
            // Scale around the shelter's centre to keep the pail on the verge.
            Kit.Add(TEXT("InnGarden"),P-R*2.395,Yaw.Yaw,V(1.24,1.57,1.61));
            // Close the exposed back. The face sits 29 cm inside the stone,
            // behind the recessed shop glass and shelf in MoonInn::lights.
            Trim.Block(Plot.Origin-Face*.175-Z*Cellar,Face*3.885,R*4.99,Cellar+7.1,Stone,13);
            Lights.Add(P+Face*.84+R*.9+Z*2.49);
            for(double Y0:{-4.3,4.26})
                Kit.Add(TEXT("WyndIvy"),P+Face*.068+R*Y0+Z*3.8,Yaw.Yaw,V(1.,1.13,1.3));
            for(double Y0:{-4.26,-.1,1.43,3.36,4.21})
                Blockers.Block(P+R*Y0,Face*.83,R*.46,1.48,Stone);
            return;
        }
        Kit.Add(Family[Model],P,Yaw.Yaw,Scale);
        Kit.Add(Detail[Model],P,Yaw.Yaw,Scale);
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
        constexpr double Jetty[]={0.,.70,.36,0.,.56};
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
        if(Height>.78 && Joinery.FRand()<.16)
        {
            const V Step=P+R*((Style==0 || Style==3 ? -2.89:3.57)*Scale.Y)+Face*.635;
            Kit.Add(TEXT("ValeTrough"),Step-Z*.028,Yaw.Yaw,V(.91,Scale.Y,.94));
            Blockers.Block(Step-Z*.1,Face*.275,R*(.68*Scale.Y),.64,Stone);
        }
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
            9.61,.82+.05*I,I+1,true,I<0?EWyndHome::Brewhouse:EWyndHome::NetLoft);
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
        // Lift the cambered paving clear of the flat terrain shelf. Keep the
        // same datum for the unloading places in StreetLife.cpp.
        auto Quay=[Side](double N) {
            return V(N,Survey::Channel(N)+Side*(Survey::Radius(N)+.75),10.12+(N+178.)*.042);
        };
        V PreviousToe=V::ZeroVector;
        for(int I=0;I<11;++I)
        {
            const V A=Quay(-170.+I*11.),B=Quay(-159.+I*11.);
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
    UE_LOG(LogTemp,Display,TEXT("VALE_PLOTS %d"),Plots.Num());
}
}
