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
}

void FVale::Houses()
{
    FRandomStream Build(51173),Joinery(27563);
    TArray<TPair<V,int>> Fronts;
    const FName Family[]={TEXT("ValeHouseA"),TEXT("ValeHouseB"),TEXT("ValeHouseC"),TEXT("ValeHouseD"),TEXT("ValeHouseE")};
    const FName Detail[]={TEXT("ValeFaceA"),TEXT("ValeFaceB"),TEXT("ValeFaceC"),TEXT("ValeFaceD"),TEXT("ValeFaceE")};
    auto House=[&](V P,V Face,double Width,double Height,int Style,bool Fixed=false)
    {
        const V R=Z^Face;
        const bool Inn=Style<0;
        const double Depth=Inn?8.:9.;
        Survey::FTownPlot Plot{P-Face*(Depth*.5),Face,Width*.5,Depth*.5};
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
        const V Scale(1.,Width*.1,Height);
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
            for(const TCHAR* Name:{TEXT("MoonInn"),TEXT("InnDoor"),TEXT("InnRoof"),TEXT("InnGarden"),TEXT("InnStores"),TEXT("InnWalk")})
                Kit.Add(Name,P,Yaw.Yaw);
            // This facade previously shared a party wall. Close the exposed back.
            Trim.Block(Plot.Origin-Face*.08-Z*Cellar,Face*3.98,R*4.99,Cellar+7.1,Stone,13);
            Lights.Add(P+Face*.84+R*.9+Z*2.49);
            for(double Y0:{-4.3,4.26})
                Kit.Add(TEXT("WyndIvy"),P+Face*.068+R*Y0+Z*3.8,Yaw.Yaw,V(1.,1.13,1.3));
            for(double Y0:{-4.26,-.1,1.43,3.36,4.21})
                Blockers.Block(P+R*Y0,Face*.83,R*.46,1.48,Stone);
            return;
        }
        Kit.Add(Family[Style],P,Yaw.Yaw,Scale);
        Kit.Add(Detail[Style],P,Yaw.Yaw,Scale);
        if(Style!=3) Lights.Add(P+Face*.96+R*2.5*Scale.Y+Z*2.43*Height);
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
        const bool Tradesman=P.Z<55. && Height>.84 && (Joinery.FRand()<.195 || Fronts.Num()==1);
        if(Tradesman)
        {
            const double Size=Joinery.FRandRange(.78f,1.03f);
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
    House(Street(5.9,-3.55,.16),R,10.,1.,-1,true);
    House(Street(5.95,3.56,.15),-R,10.,.92,0,true);
    for(double Side:{-1.,1.})
    {
        House(Street(-4.68,Side*3.87,-1.02),-Side*R,10.,1.,Side<0?3:1,true);
        House(Street(16.05,Side*3.46,1.08),-Side*R,9.9,.95,Side<0?1:2,true);
        House(Street(26.42,Side*3.65,4.11),-Side*R,10.6,.96,Side<0?0:4,true);
    }
    // At the turn, the houses across the wynd close the lower sightline.
    // The keep still clears the roofs and the passage below stays open.
    for(int I=-1;I<=1;++I)
        House(V(-18.-I*1.66,-188.+I*9.6,47.-I*.36),V(-.9864,-.1644,0.).GetSafeNormal(),
            9.61,.82+.05*I,I+1,true);
    const V Passage=Street(17.,0.,5.65);
    Kit.Add(TEXT("ValeGallery"),Passage,R.Rotation().Yaw,V(1.12,1.,1.));
    Blockers.Block(Passage,R*3.62,D*1.53,4.46,Stone);
    Lights.Add(Passage-Z*1.9);
    // Winding residential terraces and tightly built riverfronts. Set short
    // facades on narrow lots and reject plots that would cover a path or quay.
    // Set the quay walls in short tangents along the river. The wall foot
    // runs below water and roofs loosely follow the climb of the quay.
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
            const bool Mill=Side<0. && I>=6 && I<=8;
            if(Mill){PreviousToe=V::ZeroVector;continue;}
            WallRun(A,B,true);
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
            const bool StartPier=I==0 || (Side<0. && I==9);
            const bool EndPier=I==10 || (Side<0. && I==5);
            if(StartPier || EndPier)
            {
                const V End=EndPier?B:A;
                const V Outer=End-F*.09,Inner=End-F*3.41;
                const bool Flip=EndPier?Side<0.:Side>0.;
                const V L=(Flip?Inner:Outer)-Z*.094,H=(Flip?Outer:Inner)-Z*.094;
                const V Drop=Z*(End.Z-Survey::Water(End.X)+.55);
                Trim.Quad(L-Drop,H-Drop,H,L,Stone,13);
                Blockers.Quad(L-Drop,H-Drop,H,L,Stone);
            }
            if(I%4!=2)
            {
                V Tie=FMath::Lerp(A,B,(I%3==2?.68:.23))+F*.70;
                const double Bed=Survey::Water(Tie.X);
                const double Reach=(Tie.Z-Bed)*.234;
                Tie.Z=Bed-.35;
                Kit.Add(TEXT("ValeMooring"),Tie,F.Rotation().Yaw,V(1.12,1.12,Reach));
            }
            // Lanterns alternate along the two banks.
            if((I+(Side<0.?1:0))%2==0)
            {
                const V Point=M+Z*.90;
                Kit.Add(TEXT("WyndLantern"),Point,F.Rotation().Yaw,V(1.54));
                Lights.Add(Point+Z*.53+F*.24);
            }
            const V Porch=M-F*3.12+Z*.14;
            // The west goods lane sits close to the first three back walls.
            const double Width=FMath::Min(10.9,(B-A).Size2D()-.3);
            const int Form=(I*3+(Side<0.?3:0))%5;
            const bool Wharf=Side>0. ? I<10 : (I>=1 && I<6);
            House(Porch,F,Width-.52,Build.FRandRange(.8,1.12),Form,Wharf);
            if(I%3!=2)
            {
                Kit.Add(TEXT("WyndIvy"),A+(B-A)*.31+F*.29+Z*.94,F.Rotation().Yaw,V(1.38,1.93,1.37));
                Kit.Add(TEXT("WyndIvy"),A+(B-A)*.44+F*.29+Z*.91,F.Rotation().Yaw,V(.84,1.63,2.19));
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
