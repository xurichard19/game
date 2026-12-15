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
        Plots.Add(Plot);
        Blockers.Block(Plot.Origin-Z*6.,Face*Plot.HalfDepth,R*Plot.HalfWidth,6.+Height*13.6,Stone);
        // Maintain a level doorway even when the approach changes grade.
        const double Reach=Inn?1.45:1.08;
        const V Walk=P+Face*(Reach*.5-.03);
        if(!Inn) Kit.Add(TEXT("ValePaveB"),Walk-Z*.017,Yaw.Yaw,V((Reach+.1)/4.,Width/6.4,1.));
        Floor.Block(Walk-Z*.17,Face*(Reach*.5),R*(Width*.5),.165,Stone);
        Trim.Block(Walk-Z*2.,Face*(Reach*.5-.045),R*(Width*.5-.05),1.89,Stone,13);
        if(Inn)
        {
            for(const TCHAR* Name:{TEXT("MoonInn"),TEXT("InnDoor"),TEXT("InnRoof"),TEXT("InnGarden"),TEXT("InnStores"),TEXT("InnWalk")})
                Kit.Add(Name,P,Yaw.Yaw);
            // This facade previously shared a party wall. Close the exposed back.
            Trim.Block(Plot.Origin-Face*.08-Z*4.,Face*3.98,R*4.99,11.1,Stone,13);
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
        auto Quay=[Side](double N) {
            return V(N,Survey::Channel(N)+Side*(Survey::Radius(N)+.75),10.+(N+178.)*.042);
        };
        for(int I=0;I<11;++I)
        {
            const V A=Quay(-170.+I*11.),B=Quay(-159.+I*11.);
            const V F=-Side*(Z^(B-A).GetSafeNormal2D());
            const V M=(A+B)*.5;
            const bool Mill=Side<0. && I>=6 && I<=8;
            if(Mill) continue;
            WallRun(A,B,true);
            Pave(A-F*1.51,B-F*1.51,3.24);
            // Under a sloping doorway carry the paving back to the sill.
            // The terrain behind the modeled setts follows the same finish.
            const V Sill=A-F*3.45, Toe=B-F*3.45;
            const int32 Surface=Trim.Pos.Num();
            for(V Vtx:{A,B,Toe,Sill})
                Trim.Push(Vtx-Z*.052,Z,FColor(165,156,143),Ground,2.);
            Trim.Indices.Append({Surface,Surface+2,Surface+1,Surface,Surface+3,Surface+2});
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
            const V Porch=M-F*3.12;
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
