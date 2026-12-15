#include "Masonry.h"
#include "Workshop.h"

namespace Masonry
{
    namespace
    {
        bool OnLedge(const Survey::FStreet& S)
        {
            return S.Type==Survey::Ledge && S.A.X<=241. && S.A.Y<=126.;
        }

        bool HasPaving(const Survey::FStreet& S)
        {
            return S.Type==Survey::Main || S.Type==Survey::LaneWay ||
                (S.Type==Survey::Close && FMath::Abs(S.A.Y)<266.) || OnLedge(S);
        }

        // Trim the rectangular stone courses to the bisector of the sharpest
        // adjoining turn. A fixed gap lets the next flight hang over the one
        // below it on a switchback. The leading edges stay on the survey grade.
        double Setback(const Survey::FStreet& Street,V Node,V Out)
        {
            double Cut=.65;
            for(const auto& Other:Survey::Streets())
            {
                if(&Street==&Other || !HasPaving(Other)) continue;
                V Exit;
                if(Node.Equals(Other.A,.01)) Exit=Other.B;
                else if(Node.Equals(Other.B,.01)) Exit=Other.A;
                else continue;
                const double Cos=FMath::Clamp(Out|(Exit-Node).GetSafeNormal2D(),-1.,.98);
                Cut=FMath::Max(Cut,Street.Half*FMath::Sqrt((1.+Cos)/(1.-Cos))+.08);
            }
            return Cut;
        }

        // Follow the actual triangles at the edge of each bed. On tight bends
        // the outer corner can lie several metres above the next road cut.
        void Retain(Batch& Facing,V A,V B)
        {
            const int N=FMath::Max(1,FMath::CeilToInt(V::Dist2D(A,B)));
            double Depth=.42;
            for(int I=0;I<=N;++I)
            {
                const V P=FMath::Lerp(A,B,double(I)/N);
                Depth=FMath::Max(Depth,P.Z-Understory::FloorAt(P.X,P.Y)+.52);
            }
            const V Drop=Z*Depth;
            Facing.Quad(A-Drop,B-Drop,B,A,Stone,13);
        }

        // Use the same world-space wet setts as the road beneath the stones.
        // Each approach gets its own triangle in the junction fan. Together
        // they carry the walker right through the turn without a vertical lip.
        void StoneFan(FVale& Vale,V Node,V L,V R)
        {
            Vale.Floor.Triangle(Node,L,R,Stone,Ground);
            const V Normal=((L-Node)^(R-Node)).GetSafeNormal();
            const int32 I=Vale.Trim.Pos.Num();
            for(V P:{Node,L,R})
                Vale.Trim.Push(P-Z*.031,Normal,FColor(165,156,143),Ground,2.);
            Vale.Trim.Indices.Append({I,I+2,I+1});
        }

        void Landing(FVale& Vale,V Node,V End,V Wing)
        {
            const V L=End-Wing,R=End+Wing;
            StoneFan(Vale,Node,L,R);
            const V Bed=Z*.031;
            Retain(Vale.Trim,Node-Bed,L-Bed);
            Retain(Vale.Trim,R-Bed,Node-Bed);
            // Seal the last half-rise under the high end of a flight.
            if(End.Z<Node.Z) Retain(Vale.Trim,L-Bed,R-Bed);
        }
    }

    void FVale::WallRun(V A,V B,bool High)
    {
        const V D=B-A,Side=(Z^D).GetSafeNormal();
        const int N=FMath::Max(1,FMath::RoundToInt(D.Size()/4.));
        const FRotator Turn=D.Rotation();
        const double Scale=D.Size()/(4.*N);
        // A pitched 14 m curtain would project its foot several metres
        // beyond the end of a flight. Use a short cap over a plumb footing.
        const bool Curtain=High && FMath::Abs(D.Z)<.02;
        for(int I=0;I<N;++I)
        {
            const V Point=A+D*((I+.5)/N);
            Kit.Slope(Curtain?TEXT("ValeWallHigh"):TEXT("ValeWall"),Point,Turn,V(Scale,1.,1.));
        }
        double Depth=1.65;
        for(int I=0;I<=4*N;++I)
        for(double Offset:{-.55,.55})
        {
            const V P=A+D*(double(I)/(4*N))+Side*Offset;
            Depth=FMath::Max(Depth,P.Z-Understory::FloorAt(P.X,P.Y)+1.2);
        }
        const V Base=(A+B)*.5-Z*Depth;
        if(!Curtain || Depth>13.6)
            Trim.Block(Base,D*.5,Side*.225,Depth-1.08,Stone,13);
        // Match the .92 m dressed coping (measured normal to the grade).
        // Close the ends and top so the player can also land on it.
        const double Crest=.92*D.Size()/D.Size2D();
        Blockers.Block(Base,D*.5,Side*.275,Depth+Crest,Stone);
    }

    void FVale::Pave(V A,V B,double Width,bool Steps,bool Border)
    {
        if(A.Z>B.Z) Swap(A,B);
        const V D=B-A,Forward=D.GetSafeNormal2D(),Side=Z^Forward;
        const V W=Side*(Width*.5);
        const double Length=D.Size2D();
        if(Length<.01) return;
        const FRotator Grade=D.Rotation();
        const bool Flight=Steps && D.Z>.24;
        const int N=Flight?FMath::Max(2,FMath::RoundToInt(D.Z/.161)):FMath::Max(1,FMath::RoundToInt(D.Size()/4.));
        // Keep a single seamless collision plane under a whole flight. Its
        // visible treads overlap vertically at the risers but never in plan.
        Floor.Quad(A-W,B-W,B+W,A+W,Stone);
        if(Flight)
        {
            for(int I=0;I<N;++I)
            {
                V P=A+D*((I+.5)/N);
                Kit.Add((I*43%17)<8?TEXT("ValeTreadA"):TEXT("ValeTreadB"),P,Grade.Yaw,
                    V(Length/(N*.42),Width/4.,1.));
            }
        }
        else for(int I=0;I<N;++I)
        {
            const V P=A+D*((I+.5)/N);
            const FRotator Face=(I%3==1)?(-D).Rotation():Grade;
            Kit.Slope((I*7%11)<5?TEXT("ValePaveA"):TEXT("ValePaveB"),P,Face,
                V(D.Size()/(N*4.),Width/6.4,1.));
        }
        if(Border)
        {
            WallRun(A-W,B-W,true);
            WallRun(A+W,B+W,true);
        }
    }

    void FVale::Streets()
    {
        struct FApproach { V Left,Right; double Angle; };
        TMap<V,TArray<FApproach>> Junctions;
        FRandomStream Litter(37741);
        for(const auto& Street:Survey::Streets())
        {
            const V A=Street.A,B=Street.B,D=B-A;
            const double Length=D.Size2D(), Slope=FMath::Abs(D.Z)/Length;
            const V Right=(Z^D).GetSafeNormal();
            if(!HasPaving(Street)) continue;
            const V Out=D.GetSafeNormal2D();
            const double Start=Setback(Street,A,Out),Finish=Setback(Street,B,-Out);
            // Short links between consecutive corners use a narrower run so
            // opposing landings can never fold back across the same steps.
            const double WidthScale=FMath::Min(1.,Length*.86/(Start+Finish));
            const V W=Right*Street.Half*WidthScale;
            const V First=A+D*(Start*WidthScale/Length);
            const V Last=B-D*(Finish*WidthScale/Length);
            Junctions.FindOrAdd(A).Add({First-W,First+W,D.Rotation().Yaw});
            Junctions.FindOrAdd(B).Add({Last+W,Last-W,(-D).Rotation().Yaw});
            Landing(*this,A,First,W);
            Pave(First,Last,2.*Street.Half*WidthScale,Slope>.193);
            Landing(*this,B,Last,-W);
            const V Soffit=Z*.126;
            Retain(Trim,First-W-Soffit,Last-W-Soffit);
            Retain(Trim,Last+W-Soffit,First+W-Soffit);
            if(OnLedge(Street))
            {
                WallRun(A+Right*1.55,B+Right*1.55,true);
                for(int I=0;I<4;++I)
                    Kit.Add(TEXT("WyndIvy"),A+D*(.16+.2*I)+Right*1.87+Z*.85,Right.Rotation().Yaw,V(.9,1.55,1.33));
            }
            if(Street.Type==Survey::Main || Street.Type==Survey::LaneWay)
            for(double Along=3.;Along<Length-2.;Along+=Litter.FRandRange(1.8f,4.9f))
            {
                const double Side=Litter.FRand()>.5?1.:-1.;
                const V P=A+D*(Along/Length)+Right*Side*(Street.Half+Litter.FRandRange(-.15f,.38f));
                const V Root(P.X,P.Y,Understory::FloorAt(P.X,P.Y)-.045);
                Kit.Add(TEXT("WyndTuft"),Root,Litter.FRandRange(-180,180),V(Litter.FRandRange(.59,1.28)));
                if(Slope<.13) Kit.Slope(TEXT("WyndLeaves"),P-Right*Side*.42+Z*.02,D.Rotation(),V(.92));
            }
        }
        // Join neighbouring kerbs on the same grade. Never span back over
        // an open bend or across the drop between two switchbacks.
        for(auto& Pair:Junctions)
        {
            auto& Arms=Pair.Value;
            if(Arms.Num()<2) continue;
            Arms.Sort([](const FApproach& A,const FApproach& B){return A.Angle<B.Angle;});
            const V Node=Pair.Key;
            for(int I=0;I<Arms.Num();++I)
            {
                const V L=Arms[I].Right,R=Arms[(I+1)%Arms.Num()].Left;
                const V Face=(L-Node)^(R-Node);
                if(Face.Z<.02 || Face.GetSafeNormal().Z<.82 || V::Dist2D(L,R)>10.) continue;
                StoneFan(*this,Node,L,R);
                Retain(Trim,L-Z*.031,R-Z*.031);
            }
        }
    }
}
