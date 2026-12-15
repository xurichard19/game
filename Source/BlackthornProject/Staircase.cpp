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

        // Retaining faces close the underside of the bed where the adjacent
        // terrain falls away. They never participate in character movement.
        void Retain(Batch& Facing,V A,V B)
        {
            const V Drop=Z*3.25;
            Facing.Quad(A-Drop,B-Drop,B,A,Stone,13);
        }

        // Use the same world-space wet setts as the road beneath the stones.
        // Each approach gets its own triangle in the junction fan. Together
        // they carry the walker right through the turn without a vertical lip.
        void Landing(FVale& Vale,V Node,V End,V Wing)
        {
            const V L=End-Wing,R=End+Wing;
            Vale.Floor.Triangle(Node,L,R,Stone,Ground);
            const V Normal=((L-Node)^(R-Node)).GetSafeNormal();
            const int32 I=Vale.Trim.Pos.Num();
            for(V P:{Node,L,R})
                Vale.Trim.Push(P-Z*.031,Normal,FColor(165,156,143),Ground,2.);
            Vale.Trim.Indices.Append({I,I+2,I+1});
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
        for(int I=0;I<N;++I)
        {
            const V Point=A+D*((I+.5)/N);
            Kit.Slope(High?TEXT("ValeWallHigh"):TEXT("ValeWall"),Point,Turn,V(Scale,1.,1.));
        }
        // Low coping with a continuous, invisible jump guard on its inner face.
        for(double Sign:{-1.,1.})
        {
            const V P=A+Side*.28*Sign-Z*.5,Q=B+Side*.28*Sign-Z*.5;
            Blockers.Quad(P,Q,Q+Z*2.28,P+Z*2.28,Stone);
            Blockers.Quad(Q,P,P+Z*2.28,Q+Z*2.28,Stone);
        }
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
                Kit.Add(TEXT("WyndTuft"),P-Z*.07,Litter.FRandRange(-180,180),V(Litter.FRandRange(.59,1.28)));
                if(Slope<.13) Kit.Slope(TEXT("WyndLeaves"),P-Right*Side*.42+Z*.02,D.Rotation(),V(.92));
            }
        }
    }
}
