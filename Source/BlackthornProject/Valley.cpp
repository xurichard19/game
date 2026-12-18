#include "Masonry.h"
#include "RiverSurface.h"
#include "Async/ParallelFor.h"
#include "Workshop.h"
#include "Math/RotationMatrix.h"

namespace Masonry
{
namespace
{
    // Continuous normal field across tile seams. Retain a low bed below the
    // instanced setts, including at their draw-distance transition.
    double Bed(double X0,double Y0)
    {
        return Survey::Elevation(X0,Y0)-.104*Survey::Path(X0,Y0);
    }
    // Share the two-metre bed with the vegetation and prop placement passes.
    // The outer pitch expands to 16 m at the horizon. The immutable survey
    // also lets a second PIE world reuse these samples.
    struct FReliefGrid
    {
        static constexpr int Half=410,Size=2*Half+1;
        double Axis[Size];
        TArray<float> Map;
        // On a steep cut a diagonal running down the fall line leaves a
        // long triangular tooth at every bend in the rim. Connect the two
        // closer heights instead. Ordinary ground keeps its original split.
        bool AcrossSlope(int I,int J) const
        {
            if(!Understory::InGorge(Axis[I],Axis[J])) return false;
            const float* H=Map.GetData()+I*Size+J;
            const float Drop=FMath::Abs(H[0]-H[Size+1]);
            return Drop>6.f && FMath::Abs(H[1]-H[Size])<Drop*.75f;
        }
        FReliefGrid()
        {
            for(int I=-Half;I<=Half;++I)
            {
                const double D=FMath::Max(0,FMath::Abs(I)-250);
                Axis[I+Half]=2.*I+(I<0?-1.:1.)*.045*D*D;
            }
            Map.SetNumUninitialized(Size*Size);
            ParallelFor(TEXT("ReliefSamples"),Size,8,[this](int I)
            {
                for(int J=0;J<Size;++J) Map[I*Size+J]=Bed(Axis[I],Axis[J]);
            });
        }
        static int Cell(double P)
        {
            if(FMath::Abs(P)<=500.) return Half+FMath::FloorToInt(P*.5);
            const int D=FMath::Min(Half-251,FMath::FloorToInt((FMath::Sqrt(1.+.045*(FMath::Abs(P)-500.))-1.)/.045));
            return P<0. ? Half-251-D : Half+250+D;
        }
    };

    const FReliefGrid& GroundSamples()
    {
        static const FReliefGrid Grid;
        return Grid;
    }
}

bool Understory::CliffCell(double A,double B)
{
    const auto& G=GroundSamples();
    return G.AcrossSlope(G.Cell(A),G.Cell(B));
}

double Understory::FloorAt(double A,double B,V* Normal)
{
    // Use the same diagonal and vertex heights as the collision triangles.
    const auto& G=GroundSamples();
    const int I=G.Cell(A),J=G.Cell(B);
    const double DX=G.Axis[I+1]-G.Axis[I],DY=G.Axis[J+1]-G.Axis[J];
    const double U=(A-G.Axis[I])/DX,W=(B-G.Axis[J])/DY;
    const float* H=G.Map.GetData()+I*G.Size+J;
    const bool Flip=G.AcrossSlope(I,J);
    const bool Far=Flip ? U+W>1. : U>W;
    const double H00=H[0],H11=H[G.Size+1];
    const double Rise=Far!=Flip ? H[G.Size]-H00 : H11-H[1];
    const double Run=Far ? H11-H[G.Size] : H[1]-H00;
    if(Normal) *Normal=V(-Rise/DX,-Run/DY,1.).GetSafeNormal();
    if(Flip && Far) return H11+Rise*(U-1.)+Run*(W-1.);
    return H00+Rise*U+Run*W;
}

namespace
{
    // A two-metre terrain triangle can run from the lane through a wall
    // into the room. Cut it at the inner edge of the stone foundation so
    // the lane, neighbouring plots and the original ground probes agree.
    void CutFooting(Batch& Earth,const Survey::FTownPlot& Plot)
    {
        const V F=Plot.Face,R=Z^F;
        const V Axes[]={F,-F,R,-R};
        // The flagged apron extends at least 1.05 m into the lane.
        const double Ends[]={Plot.HalfDepth+.96,Plot.HalfDepth-.08,
                             Plot.HalfWidth-.08,Plot.HalfWidth-.08};
        const V Centre=Plot.Origin*Survey::WorldScale;
        auto Distance=[&](int32 Id,int Edge)
        {
            return ((Earth.Pos[Id]-Centre)|Axes[Edge])-Ends[Edge]*Survey::WorldScale;
        };
        auto Split=[&](int32 A,int32 B,double T)
        {
            const V P=FMath::Lerp(Earth.Pos[A],Earth.Pos[B],T);
            const V N=FMath::Lerp(Earth.Normals[A],Earth.Normals[B],T).GetSafeNormal();
            const auto UV=FMath::Lerp(Earth.UV[A],Earth.UV[B],T);
            const auto Tint=Earth.Paint[T<.5?A:B];
            const int32 Id=Earth.Push(P/Survey::WorldScale,N,Tint,47);
            Earth.UV[Id]=UV;
            return Id;
        };
        using FPolygon=TArray<int32,TInlineAllocator<8>>;
        TArray<int32> Original=MoveTemp(Earth.Indices);
        Earth.Indices.Reserve(Original.Num());
        for(int32 I=0;I<Original.Num();I+=3)
        {
            const int32 A=Original[I],B=Original[I+1],C=Original[I+2];
            bool Clear=false;
            for(int Edge=0;Edge<4 && !Clear;++Edge)
                Clear=Distance(A,Edge)>=0. && Distance(B,Edge)>=0. && Distance(C,Edge)>=0.;
            if(Clear)
            {
                Earth.Indices.Append({A,B,C});
                continue;
            }
            // Emit each outside fragment once and clip the remainder
            // against the next side. Discard only what is under the floor.
            FPolygon Remaining{A,B,C};
            for(int Edge=0;Edge<4 && Remaining.Num()>=3;++Edge)
            {
                FPolygon Inside,Outside;
                int32 Prev=Remaining.Last();
                double Before=Distance(Prev,Edge);
                for(int32 Id:Remaining)
                {
                    const double After=Distance(Id,Edge);
                    if(Before*After<0.)
                    {
                        const int32 Cross=Split(Prev,Id,Before/(Before-After));
                        Inside.Add(Cross);
                        Outside.Add(Cross);
                    }
                    if(After<=0.) Inside.Add(Id);
                    if(After>=0.) Outside.Add(Id);
                    Prev=Id;
                    Before=After;
                }
                for(int K=2;K<Outside.Num();++K)
                    Earth.Indices.Append({Outside[0],Outside[K-1],Outside[K]});
                Remaining=MoveTemp(Inside);
            }
        }
    }

    void Relief(AActor* Owner,UMaterialInterface* Surface,const TArray<Survey::FTownPlot>& Plots)
    {
        constexpr int Half=FReliefGrid::Half,Size=FReliefGrid::Size;
        const auto& Ground=GroundSamples();
        const auto& Axis=Ground.Axis;
        const auto& Map=Ground.Map;
        // Alpha below 128 carries wall proximity. Above it, use the same
        // woodland survey as the pines. Sample the slowly varying canopy at
        // four metres and interpolate between stations on the two-metre bed.
        TArray<uint8> Exposure;
        Exposure.Init(128,Size*Size);
        constexpr int Radius=264;
        ParallelFor(TEXT("CanopyExposure"),Radius+1,8,[&](int Row)
        {
            const int I=Half-Radius+2*Row;
            auto* Line=Exposure.GetData()+I*Size;
            for(int J=Half-Radius;J<=Half+Radius;J+=2)
            {
                const double Crown=Survey::Canopy(V(Axis[I],Axis[J],0.));
                Line[J]+=uint8(127.*Crown*Survey::Fade(560.,500.,FMath::Max(FMath::Abs(Axis[I]),FMath::Abs(Axis[J]))));
            }
            for(int J=Half-Radius+1;J<Half+Radius;J+=2)
                Line[J]=(Line[J-1]+Line[J+1])/2;
        });
        for(int I=Half-Radius+1;I<Half+Radius;I+=2)
        for(int J=Half-Radius;J<=Half+Radius;++J)
            Exposure[I*Size+J]=(Exposure[(I-1)*Size+J]+Exposure[(I+1)*Size+J])/2;
        for(const auto& Plot:Plots)
        {
            const int N=Half+FMath::RoundToInt(.5*Plot.Origin.X);
            const int E=Half+FMath::RoundToInt(.5*Plot.Origin.Y);
            const int R=FMath::CeilToInt(.5*(Plot.HalfWidth+Plot.HalfDepth))+3;
            for(int I=N-R;I<=N+R;++I)
            for(int J=E-R;J<=E+R;++J)
            {
                const V D=V(Axis[I],Axis[J],0.)-Plot.Origin;
                const double Gap=FMath::Max(FMath::Abs(D|Plot.Face)-Plot.HalfDepth,
                    FMath::Abs(D|(Z^Plot.Face))-Plot.HalfWidth);
                auto& Value=Exposure[I*Size+J];
                if(Gap<3.36) Value=FMath::Min(Value,uint8(128.*Survey::Fade(-.6,3.36,Gap)));
            }
        }
        // The two wheel ruts need a signed lateral coordinate. Interpolating
        // the unsigned distance to a street edge flattens the centre of a
        // diagonal track between the two-metre samples. Fade at forks so a
        // change of direction cannot draw a rut across the adjoining road.
        TArray<FVector2f> Tracks;
        // A zero weight is still an earthen road at the turn. Only a
        // negative value lets the burgh paving come through underneath.
        Tracks.Init(FVector2f(0.f,-1.f),Size*Size);
        for(const auto& Street:Survey::Streets())
        {
            if(Street.Type!=Survey::Cart) continue;
            const V A=Street.A,B=Street.B;
            const V Along=(B-A).GetSafeNormal2D(),Side=Z^Along;
            const double Length=V::Dist2D(A,B);
            auto Start=[](double U,double W){return Half+FMath::FloorToInt(.5*FMath::Min(U,W))-3;};
            auto End=[](double U,double W){return Half+FMath::CeilToInt(.5*FMath::Max(U,W))+3;};
            for(int I=Start(A.X,B.X);I<=End(A.X,B.X);++I)
            for(int J=Start(A.Y,B.Y);J<=End(A.Y,B.Y);++J)
            {
                const V D=V(Axis[I],Axis[J],0.)-A;
                const double U=D|Along,Across=D|Side;
                const double EndGap=FMath::Min(U,Length-U);
                if(EndGap< -Street.Half || FMath::Abs(Across)>5.) continue;
                const double Weight=Survey::Fade(0.,5.,EndGap)*
                    Survey::Fade(5.,Street.Half,FMath::Abs(Across));
                auto& Track=Tracks[I*Size+J];
                if(Weight>Track.Y) Track=FVector2f(Across,Weight);
            }
        }
        Batch Earth;
        for(int Row=0;Row<Size-1;)
        {
            const int Rows=(Row<160 || Row>=660)?80:50;
            for(int Col=0;Col<Size-1;)
            {
                const int Cols=(Col<160 || Col>=660)?80:50;
                const bool Solid=Rows==50 && Cols==50;
                Earth.Reserve((Rows+1)*(Cols+1),2*Rows*Cols);
                for(int I=Row;I<=Row+Rows;++I)
                for(int J=Col;J<=Col+Cols;++J)
                {
                    const double N=Axis[I],E=Axis[J],H=Map[I*Size+J];
                    const int A=FMath::Max(0,I-1),B=FMath::Min(Size-1,I+1);
                    const int C=FMath::Max(0,J-1),D=FMath::Min(Size-1,J+1);
                    const V Normal((Map[A*Size+J]-Map[B*Size+J])/(Axis[B]-Axis[A]),
                        (Map[I*Size+C]-Map[I*Size+D])/(Axis[D]-Axis[C]),1.);
                    const bool Burgh=N>-249. && N<206. && FMath::Abs(E)<286.;
                    const auto& Track=Tracks[I*Size+J];
                    const double Road=Survey::Court(N,E)?2.:Survey::Path(N,E)*(Burgh && Track.Y<0.?2.:1.);
                    // Octahedral encoding on the upper hemisphere leaves
                    // blue free for the offset in metres. UV0.x still rounds
                    // to ground ID 47. Its fractional part is the rut weight.
                    const V Oct=Normal/(FMath::Abs(Normal.X)+FMath::Abs(Normal.Y)+1.);
                    const auto Pack=[](double Value){return uint8(FMath::RoundToInt((Value+1.)*127.5));};
                    const double Shore=(N< -198. && H<10. && FMath::Abs(E)<100.)?
                        (1.-Survey::Fade(.03,1.19,H-Survey::Water(N)))*(1.-Survey::Fade(1.7,9.,Survey::RiverDistance(N,E))):0.;
                    const FColor T(Pack(Oct.X),Pack(Oct.Y),Pack(Track.X*.2),Exposure[I*Size+J]);
                    const int32 Id=Earth.Push({N,E,H},Normal.GetSafeNormal(),T,47,Road-Shore);
                    Earth.UV[Id].X+=.375*FMath::Max(Track.Y,0.f);
                    // The stair under the transept clears grade before the
                    // outer wall. Leave the churchyard beyond it untouched.
                    const bool Crypt=N-1.>94. && N-1.<106. && E-1.>192. && E-1.<200.;
                    if(I>Row && J>Col && !Crypt && Survey::PortalMargin(N-1.,E-1.)<=0.)
                    {
                        const int A0=Id-Cols-2,B0=Id-Cols-1,C0=Id-1;
                        if(Ground.AcrossSlope(I-1,J-1))
                            Earth.Indices.Append({A0,B0,C0,B0,Id,C0});
                        else Earth.Indices.Append({A0,B0,Id,A0,Id,C0});
                    }
                }
                for(const auto& Plot:Plots)
                {
                    if(!Plot.Occupied) continue;
                    const double Margin=Plot.HalfDepth+Plot.HalfWidth+1.;
                    if(Plot.Origin.X<Axis[Row]-Margin || Plot.Origin.X>Axis[Row+Rows]+Margin ||
                       Plot.Origin.Y<Axis[Col]-Margin || Plot.Origin.Y>Axis[Col+Cols]+Margin) continue;
                    CutFooting(Earth,Plot);
                }
                Earth.Submit(Owner,Surface,Solid,Solid,Solid);
                Col+=Cols;
            }
            Row+=Rows;
        }
    }

    void River(AActor* Owner,UMaterialInterface* Lit,const FWorkshop& Kit)
    {
        Batch Ripples;
        constexpr int W=60,Rows=Greywater::Rows;
        constexpr double Step=Greywater::Step;
        Ripples.Reserve((Rows+1)*(W+1),2*Rows*W);
        const auto& Course=Greywater::Course();
        for(int I=0;I<=Rows;++I)
        {
            const double N=Greywater::South+Step*I;
            const auto& [Centre,Width,Transit,Heading]=Course[I];
            const double Cover=Survey::Fade(2.,11.,FMath::Abs(N-Survey::StartNorth))*.78+.22;
            for(int J=0;J<=W;++J)
            {
                const double U=2.*J/W-1., East=Centre+Width*U;
                const double Open=Greywater::OpenWater(U);
                // Keep bridge shade independent of depth. Red above 127
                // belongs to droplets, so the river uses only the low half.
                int Id=Ripples.Push(V(N,East,Greywater::RestHeight(N,East)),Z,FColor(127*Cover,255*Open,0,Heading),22);
                Ripples.UV[Id]={Transit,East-Centre};
                // Water piles up at the two cutwaters and rolls back into
                // the low pressure region behind each Market Bridge pier.
                const double Trail=Survey::StartNorth-N;
                if(Trail>-8. && Trail<22.)
                {
                    const double PierOffset=FMath::Abs(FMath::Abs(East-Survey::StartEast)-11.72);
                    const double Bow=Survey::Fade(2.8,.48,FMath::Abs(PierOffset-1.16))*Survey::Fade(8.,5.,-Trail);
                    const double Wake=Survey::Fade(22.,4.,Trail);
                    const double Taper=Survey::Fade(5.,12.,Trail);
                    const double Curl=Survey::Fade(1.64,.18,FMath::Abs(PierOffset-1.28+.84*Taper));
                    Ripples.Paint[Id].B=uint8(255.*Wake*FMath::Lerp(Bow,Curl,Taper));
                }
                // The aerated tongue narrows and breaks up as it leaves the
                // plunge pool. The normal river and footstep shader own it.
                if(N>Survey::Falls::Plunge-53. && N<=506.)
                {
                    const double Reach=Survey::Falls::Plunge-N;
                    const double Jet=FMath::Abs(East-Centre+2.6*Survey::Noise(N,East,7.));
                    const double Foam=Survey::Fade(50.,3.,Reach)*Survey::Fade(15.,4.,Jet);
                    Ripples.Paint[Id].B=uint8(255.*Foam);
                }
                if(I&&J) Ripples.Indices.Append({Id-W-2,Id-W-1,Id,Id-W-2,Id,Id-1});
            }
        }
        // Bake the whitewater mask from the same boulders that break the
        // surface. A wake narrows as it trails downstream toward the outlet.
        for(const auto& Pair:Kit.Models)
        {
            if(!Pair.Key.ToString().StartsWith(TEXT("MossRock"))) continue;
            for(const auto& M:Pair.Value)
            {
                const V P=M.GetLocation()*.01;
                const double R=M.GetScale3D().X;
                if(R<.23 || Survey::RiverDistance(P.X,P.Y)>2. || FMath::Abs(P.Z-Survey::Water(P.X))>R) continue;
                const int Row=FMath::RoundToInt((P.X-Greywater::South)/Step);
                const double Side=P.Y-Survey::Channel(P.X);
                for(int I=FMath::Max(0,Row-16);I<=FMath::Min(Row+4,Rows);++I)
                {
                    const int Start=I*(W+1);
                    const double Trail=P.X-Ripples.Pos[Start].X/Survey::WorldScale;
                    const double Along=Trail/((Trail>0.?5.6:1.2)*R+.81);
                    if(Along*Along>=1.) continue; // The entire row is outside the wake.
                    for(int K=Start;K<=Start+W;++K)
                    {
                        const double Cross=(Ripples.UV[K].Y-Side)/(R*1.29+.51);
                        const double Wet=1.-Survey::Fade(.09,1.,Cross*Cross+Along*Along);
                        Ripples.Paint[K].B=FMath::Max(Ripples.Paint[K].B,uint8(Wet*255.));
                    }
                }
            }
        }
        Ripples.Submit(Owner,Lit,false,false,false,false,0.f,TEXT("ValeRiver"));
    }

    void Banks(FWorkshop& Kit)
    {
        FRandomStream Bedload(2091);
        for(double Side:{-1.,1.})
        for(double N=-497.;N< -218.;N+=Bedload.FRandRange(.41f,1.28f))
        {
            const double Line=Survey::Channel(N)+Side*Survey::Radius(N);
            const double Bend=Survey::Channel(N+1.)-Survey::Channel(N-1.);
            const V Cross(-.5*Bend,1.,0.);
            const double Thicket=Survey::Noise(N,Side*13.,12.)+.34*Survey::Noise(53.,N,3.);
            const bool Walk=FMath::Abs(N-Survey::FordNorth)<2.3;
            for(int J=0;J<7;++J)
            {
                const double E=Line+Side*Bedload.FRandRange(.47f,J<3?3.4f:6.9f);
                const double A=N+Bedload.FRandRange(-.42f,.42f);
                const double Water=Survey::Water(A);
                V Up;
                const double H=Understory::FloorAt(A,E,&Up);
                if(Up.Z<.80 || H<Water-.13 || H>Water+1.5 || Survey::RoadDistance(A,E)<.4)continue;
                const V P(A,E,H);
                const FRotator Along=FRotationMatrix::MakeFromZX(Up,Cross).Rotator();
                if(J<2 && Up.Z>.92)
                {
                    const double Scale=Bedload.FRandRange(.58f,1.27f);
                    Kit.Slope(TEXT("ValeGravel"),P-Z*.006,Along,V(.85*Scale,Scale,Scale));
                }
                else if(!Walk && Thicket>-.09 && H<Water+.65)
                {
                    const double Scale=Bedload.FRandRange(.46f,1.26f);
                    const auto Dir=FRotator(0.,Bedload.FRandRange(0.f,360.f),0.).Vector();
                    Kit.Slope(TEXT("ValeRush"),P-Z*.019,FRotationMatrix::MakeFromZX(Up+Z,Dir).Rotator(),
                              V(Scale,Scale,Scale*(.89+.32*Thicket)));
                }
                else if(!Walk && J==3 && Up.Z>.974 && Bedload.FRand()<.14)
                    Kit.Slope(TEXT("ValeDrift"),P-Z*.024,Along,V(Bedload.FRandRange(.7f,1.1f)));
                else if(J==5 && H>Water+.15)
                {
                    const auto Dir=FRotator(0.,Bedload.FRandRange(0,360),0.).Vector();
                    Kit.Slope(TEXT("WyndTuft"),P-Z*.03,FRotationMatrix::MakeFromZX(Up,Dir).Rotator(),V(1.27));
                }
            }
        }
        // Windthrow in the fir belt, lying along the local slope.
        for(int I=0;I<750;++I)
        {
            V P(Bedload.FRandRange(-91,482),Bedload.FRandRange(-481,481),0.);
            if(Survey::RoadDistance(P.X,P.Y)<2.1 || Survey::InCastle(P.X,P.Y,14.) ||
                Survey::RiverDistance(P.X,P.Y)<13. || Survey::Canopy(P)<.42)continue;
            V Up;
            P.Z=Understory::FloorAt(P.X,P.Y,&Up)-.035;
            if(Up.Z<.936)continue;
            const auto Face=FRotator(0.,Bedload.FRandRange(-180.f,180.f),0.).Vector();
            Kit.Slope(TEXT("ValeDrift"),P,FRotationMatrix::MakeFromZX(Up,Face).Rotator(),V(Bedload.FRandRange(.68f,1.36f)));
        }
    }

    void Outcrops(FWorkshop& Kit)
    {
        FRandomStream R(278);
        const FName Cliff[]={TEXT("ValeCragA"),TEXT("ValeCragB"),TEXT("ValeCragC")};
        const FName Rock[]={TEXT("MossRockA"),TEXT("MossRockB"),TEXT("MossRockC"),TEXT("MossRockD")};
        for(double D:{-1.,1.})
        for(double N=-491.;N<500.;N+=R.FRandRange(4.1f,7.6f))
        {
            const double Waterline=Survey::Water(N);
            const double Bank=Survey::Channel(N)+D*Survey::Radius(N);
            // A few shelves of exposed cobble, separated by stretches of
            // open water. The stronger bars extend diagonally into the flow
            // with smaller, flatter stones trailing downstream. Keep the
            // centre of the river open at the mill, landings and both spans.
            const double Deposit=Survey::Noise(N,83.*D,18.)+.48*Survey::Noise(31.*D,N,6.);
            const double Bar=Survey::Fade(-.19,.31,Deposit);
            auto Cobble=[&](FName Name,V Sample,double Yaw,V Scale)
            {
                if(Bar<.12 || FMath::Abs(Sample.X-Survey::FordNorth)<6.) return;
                const double Reach=Survey::Radius(Sample.X);
                const double Inset=(Bank-Sample.Y)*D;
                const double Trail=N-Sample.X;
                const double Width=Bar*FMath::Min(Reach*.69,10.);
                const double Offset=FMath::Clamp(Width*(.51+.11*Trail)+Inset*.42,-.64,Reach*.74);
                Sample.Y=Survey::Channel(Sample.X)+D*(Reach-Offset);
                const double Wear=1.-Survey::Fade(.12,2.9,Trail);
                Scale*=.48+.46*Bar+.31*Wear;
                Scale.Z*=.63+.36*Wear;
                Sample.Z=Survey::Water(Sample.X)-Scale.Z*(.74-.39*Bar);
                Kit.Add(Name,Sample,Yaw,Scale);
            };
            for(int I=0;I<4;++I)
            {
                const double Size=R.FRandRange(.24f,1.46f);
                const double Side=Bank+D*R.FRandRange(-5.6f,1.7f);
                const bool Ford=FMath::Abs(N-Survey::FordNorth)<9.;
                const double S=Ford?Size*.14:Size;
                Cobble(Rock[R.RandRange(0,3)],V(N+R.FRandRange(-3,3),Side,0.),
                       R.FRandRange(-180,180),V(S,S*.92,S*R.FRandRange(.48f,1.07f)));
            }
            if(N< -36.) continue;
            for(double Gap=4.;Gap<36.;Gap+=R.FRandRange(5.6,9.6))
            {
                const double E=Bank+D*Gap;
                const double H=Bed(N,E);
                if(FMath::Abs(N-120.)<24. && FMath::Abs(E-10.)<36.) continue;
                if(N>154. && N<238. && E>56.) continue;
                if(Survey::RoadDistance(N,E)<7. || H-Waterline<4. || Survey::InCastle(N,E,6.))continue;
                const double Rise=H-Bed(N,E-D*7.);
                const double Sz=FMath::Clamp((Rise+3.)*.057,.24,1.68);
                Kit.Slope(Cliff[R.RandRange(0,2)],V(N,E,H-Sz*6.8),FRotator(R.FRandRange(-15.f,5.f),
                    -D*90.+R.FRandRange(-30.f,30.f),R.FRandRange(-22.f,22.f)),
                    V(R.FRandRange(.66f,1.15f),R.FRandRange(.78f,1.26f),Sz));
            }
        }
        // Fractured rock punctuates the bluffs between the burgh and the high wards.
        for(int I=0;I<750;++I)
        {
            const double N=R.FRandRange(-58,136),E=R.FRandRange(-156,152);
            const double H=Bed(N,E);
            if(Survey::RoadDistance(N,E)<8. || Survey::InCastle(N,E,7.) ||
                H<31. || (N>95.&&FMath::Abs(E-10.)<33.) || (N>76. && E>70.)) continue;
            const V Fall(Bed(N-4.,E)-Bed(N+4.,E),Bed(N,E-4.)-Bed(N,E+4.),0.);
            if(Fall.SizeSquared()<14.) continue;
            Kit.Slope(Cliff[I%3],V(N,E,H-7.4),FRotator(R.FRandRange(-17.f,7.f),
                Fall.Rotation().Yaw+R.FRandRange(-26.f,26.f),R.FRandRange(-16.f,16.f)),
                V(R.FRandRange(.64f,1.16f),R.FRandRange(.57f,1.13f),R.FRandRange(.76f,1.28f)));
        }
        // Isolated seams of basalt cut across the high pastures. Most of
        // each block is buried, with the broken top edge above the turf.
        FRandomStream Fell(257);
        for(int I=0;I<1680;++I)
        {
            const double N=Fell.FRandRange(4.,361.);
            const double E=Fell.FRandRange(211.,467.)*(I%3==0?1.:-1.);
            if(Survey::RoadDistance(N,E)<8.5 || Survey::InCastle(N,E,10.))continue;
            const V Fall(Bed(N-4.,E)-Bed(N+4.,E),Bed(N,E-4.)-Bed(N,E+4.),0.);
            if(Fall.SizeSquared()<10. || Survey::Noise(N,E,44.)<-.07)continue;
            const double S=Fell.FRandRange(.33f,.94f);
            const auto Tilt=FRotator(Fell.FRandRange(7.f,22.f),Fall.Rotation().Yaw+Fell.FRandRange(-21.f,21.f),Fell.FRandRange(-12.f,12.f));
            // Keep the grassy saddle between the western switchbacks open.
            if(FMath::Square((N-222.)/14.)+FMath::Square((E+326.)/19.)<1.) continue;
            Kit.Slope(Cliff[I%3],V(N,E,Bed(N,E)-6.41*S),Tilt,V(S*1.13,S*1.18,S*.81));
        }
        // Irregular bedrock faces rise behind the crown and the narrow east path.
        for(int I=0;I<72;++I)
        {
            const double N=R.FRandRange(133,308), E=R.FRandRange(-236,-87);
            const double H=Bed(N,E);
            if(Survey::RoadDistance(N,E)<8.||Survey::InCastle(N,E,4.)||FMath::Abs(E+115)<10.)continue;
            // The service stair and courtyard sit outside the keep footprint.
            // Reserve the entire terrace, including the rock's rotated radius.
            const float Turn=R.FRandRange(-130,180);
            if(Survey::Court(N,E) || (N>193. && N<224. && FMath::Abs(E+183.)<23.)) continue;
            Kit.Add(Cliff[I%3],V(N,E,H-6.2),Turn,V(1.3,1.25,1.1));
        }
        for(int I=0;I<10;++I)
        {
            const double N=172.+I*3.6, E=70.+R.FRandRange(-2.,2.);
            Kit.Slope(Cliff[I%3],V(N,E,69.+R.FRandRange(-4.,8.)),
                FRotator(16.,88.+R.FRandRange(-12.f,12.f),9.),V(1.44,1.39,R.FRandRange(1.61f,2.36f)));
        }
        // Keep the inside of the Fir Wood dogleg open. A bed extending
        // beyond the end of the rising pitch used to bridge the turn and
        // cut through the next path. Follow the surveyed bank instead.
        for(const auto& S:Survey::Streets())
        if(S.Type==Survey::Ledge && S.A.X==241. && S.A.Y==81.)
        {
            const V Run=(S.B-S.A).GetSafeNormal2D(),Face=Z^Run;
            for(double T:{.43,.73,.98})
            {
                const V Scale(1.13,.84,R.FRandRange(1.42f,2.08f));
                const FRotator Tilt(2.,Face.Rotation().Yaw+R.FRandRange(-4.f,4.f),R.FRandRange(-3.f,3.f));
                V P=FMath::Lerp(S.A,S.B,T)-Face*(S.Half+8.);
                P.Z=FMath::Min(P.Z+4.,Understory::FloorAt(P.X,P.Y)+Scale.Z*5.);
                Kit.Slope(Cliff[R.RandRange(0,2)],P,Tilt,Scale);
            }
        }
    }
}

void ValeTerrain(AActor* Owner,UMaterialInterface* Surface,UMaterialInterface* Lit,FWorkshop& Kit,
                 const TArray<Survey::FTownPlot>& Plots)
{
    Relief(Owner,Surface,Plots);
    Batch ShelfMesh;
    constexpr int ShelfQuads=500*6;
    ShelfMesh.Reserve(4*ShelfQuads,2*ShelfQuads);
    // A continuous submerged shelf follows the channel. The ford is ankle
    // to shin deep. The centre of the gorge is deeper, but always escapable.
    auto Shelf=[](double N,int Column)
    {
        constexpr double Spread[]={-1.37,-.86,-.46,0.,.46,.86,1.37};
        const double U=Spread[Column];
        const double Ford=1.-Survey::Fade(7.,24.,FMath::Abs(N-Survey::FordNorth));
        const double Depth=FMath::Lerp(.34+.46*(1.-U*U*.42),.30-.09*FMath::Abs(U),Ford);
        return V(N,Survey::Channel(N)+U*Survey::Radius(N),Survey::Water(N)-Depth);
    };
    // The same shelf that carries the walker is visible through the water.
    // Use the wet shingle finish from the margin, with no second floor.
    FRandomStream Shingle(3716);
    const FName Pebbles[]={TEXT("MossRockB"),TEXT("MossRockD"),TEXT("MossRockC")};
    for(double N=-500.;N<500.;N+=2.)
    for(int J=0;J<6;++J)
    {
        const V A=Shelf(N,J), B=Shelf(N+2.,J), C=Shelf(N+2.,J+1), D=Shelf(N,J+1);
        ShelfMesh.Quad(A,B,C,D,FColor(128,128,128,128),47);
        for(int K=0;K<4;++K) ShelfMesh.UV.Last(K).Y=-.84;
        if(FMath::Abs(N-Survey::FordNorth)>16.) continue;
        // Sample the two real shelf triangles. Where the shore rises through
        // them, seat stones on the local terrain triangle instead.
        for(int K=0;K<76;++K)
        {
            const double U=Shingle.FRand(), W=Shingle.FRand();
            V P=U>W ? A+(B-A)*U+(C-B)*W : A+(C-D)*U+(D-A)*W;
            V Up;
            const double H=Understory::FloorAt(P.X,P.Y,&Up);
            if(H>P.Z) P.Z=H;
            else Up=V::CrossProduct(U>W?B-A:C-A,U>W?C-A:D-A).GetSafeNormal();
            const double Bar=Survey::Noise(P.X,P.Y,2.4)+.5*Survey::Noise(P.X,P.Y,.72);
            if(Bar<-.11 || P.Z>Survey::Water(P.X)-.105) continue;
            const double S=Shingle.FRandRange(.032,.13)*(.68+Survey::Fade(-.1,.7,Bar));
            const V Dir=FRotator(0.,Shingle.FRandRange(0,360),0.).Vector();
            Kit.Slope(Pebbles[K%3],P-Up*(.1*S),FRotationMatrix::MakeFromZX(Up,Dir).Rotator(),
                      V(S,S*.79,S*.46));
        }
    }
    ShelfMesh.Submit(Owner,Surface,true,false);
    Outcrops(Kit);
    // Scoured shingle bars at the wading place. Keep a clear line through
    // the crossing with the larger outcrops upstream and downstream.
    FRandomStream Beach(6432);
    for(double D:{-1.,1.})
    for(int I=0;I<400;++I)
    {
        const double N=Survey::FordNorth+Beach.FRandRange(-36.,36.);
        const double Gap=Beach.FRandRange(-2.5,7.);
        const double E=Survey::Channel(N)+D*(Survey::Radius(N)+Gap);
        const double S=Beach.FRandRange(.034,.184)*(FMath::Abs(N-Survey::FordNorth)>6.&&I%7==0?4.8:1.);
        V Up;
        const V P(N,E,Understory::FloorAt(N,E,&Up)-S*.22);
        if(Survey::RoadDistance(N,E)>.15 && P.Z>Survey::Water(N)-S)
        {
            const auto Dir=FRotator(0.,Beach.FRandRange(0,360),0.).Vector();
            Kit.Slope(I%2?TEXT("MossRockD"):TEXT("MossRockB"),P,
                      FRotationMatrix::MakeFromZX(Up,Dir).Rotator(),V(S,S*.79,S*.59));
        }
    }
    Banks(Kit);
    River(Owner,Lit,Kit);
    Headwaters(Owner,Lit,Kit);
}
}
