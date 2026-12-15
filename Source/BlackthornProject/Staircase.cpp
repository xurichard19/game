#include "Masonry.h"
#include "Workshop.h"

namespace Masonry
{
    namespace
    {
        // The western loop runs counterclockwise around the rock above the
        // castle turn. The older, lower path approaches from Fir Wood.
        bool UpperWalk(const Survey::FStreet& S)
        {
            return S.Type==Survey::Ledge && S.A.Y<50.;
        }

        bool OnLedge(const Survey::FStreet& S)
        {
            return UpperWalk(S) || (S.Type==Survey::Ledge && S.A.X<=241. && S.A.Y<=126.);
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
            double Cut=0.;
            for(const auto& Other:Survey::Streets())
            {
                if(&Street==&Other || !HasPaving(Other)) continue;
                V Exit;
                if(Node.Equals(Other.A,.01)) Exit=Other.B;
                else if(Node.Equals(Other.B,.01)) Exit=Other.A;
                else continue;
                const double Cos=FMath::Clamp(Out|(Exit-Node).GetSafeNormal2D(),-1.,.98);
                const double Offset=Street.Half*FMath::Sqrt((1.+Cos)/(1.-Cos));
                // Carry the same stonework through a change of grade. At
                // shallow turns a full landing left a broad strip of bare bed.
                const bool Straight=Street.Type==Survey::Main && Other.Type==Street.Type && Cos<-.997;
                Cut=FMath::Max(Cut,Straight?Offset+.026:FMath::Max(.65,Offset+.08));
            }
            return Cut>0.?Cut:.65;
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
            if(Node.Z>140.)
            {
                const V Bed=Z*.031;
                Vale.Trim.Triangle(Node-Bed,L-Bed,R-Bed,FColor(70,70,68),32);
                return;
            }
            const V Normal=((L-Node)^(R-Node)).GetSafeNormal();
            const int32 I=Vale.Trim.Pos.Num();
            for(V P:{Node,L,R})
                Vale.Trim.Push(P-Z*.031,Normal,FColor(165,156,143),Ground,2.);
            Vale.Trim.Indices.Append({I,I+2,I+1});
        }

        // Cut a tapered row into each side of the turn. Adjacent rows
        // share the bisector so that even their outside corners meet.
        void CutFlags(Batch& Facing,V Node,V Wing,V L,V R)
        {
            V A=Node-Wing,B=L;
            for(int I=1;I<=6;++I)
            {
                const double T=I/6.;
                const V C=FMath::Lerp(L,R,T),D=Node+Wing*(2.*T-1.);
                const V Mid=(A+B+C+D)*.25;
                const V Corners[]={A,B,C,D};
                V Top[4];
                for(int J=0;J<4;++J)
                    Top[J]=FMath::Lerp(Corners[J],Mid,.057)-Z*.006;
                const uint8 Tone=119+(I*11%16);
                Facing.Quad(Top[0],Top[1],Top[2],Top[3],FColor(Tone,Tone,Tone+2),26);
                for(int J=0;J<4;++J)
                {
                    const int K=(J+1)%4;
                    Facing.Quad(Corners[J]-Z*.04,Corners[K]-Z*.04,Top[K],Top[J],Stone,32);
                }
                A=D; B=C;
            }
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

        // A few broad flagstones span the narrow shelf. Their mortared
        // undersides touch, independent of the flat collision above them.
        void Flags(FVale& Vale,V A,V B,V W)
        {
            const V D=B-A;
            const int N=FMath::Max(1,FMath::RoundToInt(D.Size()/.68));
            Vale.Floor.Quad(A-W,B-W,B+W,A+W,Stone);
            const V Scale(D.Size()/(N*.42),W.Size()*.5,.73);
            const FRotator Forward=D.Rotation(),Reverse=(-D).Rotation();
            for(int I=0;I<N;++I)
                Vale.Kit.Slope((I*7%17)<9?TEXT("ValeTreadA"):TEXT("ValeTreadB"),
                    A+D*((I+.5)/N),I%3?Forward:Reverse,Scale);
        }

        // Turn the basalt's exposed face downward. The thicker rear
        // beds key into the hillside, the thinner lips shadow the path.
        void Overhang(FWorkshop& Kit,V A,V Along,V Out)
        {
            auto Bed=[&](const TCHAR* Rock,double Run,double In,double Lift,
                         double Dip,double Skew,V Scale)
            {
                const V At=A+Along*Run-Out*In+Z*Lift;
                Kit.Slope(Rock,At,FRotator(Dip,Out.Rotation().Yaw+Skew,0.),Scale);
            };
            Bed(TEXT("ValeCragC"),7.1,4.7,8.6,-36.,-8.,{.88,1.35,.87});
            Bed(TEXT("ValeCragA"),12.,4.4,9.3,-25.,9.,{.95,1.11,.81});
            Bed(TEXT("ValeCragB"),16.8,1.16,5.,-67.,-3.,{.49,.75,.64});
            Bed(TEXT("ValeCragA"),18.5,2.,5.55,-66.,7.,{.62,.7,.49});
            Bed(TEXT("ValeCragC"),18.8,3.81,6.7,-46.,16.,{.71,.91,.49});
            Bed(TEXT("ValeCragB"),15.7,2.57,2.03,-16.,4.,{.34,.57,.36});

            // A splinter of the spur remains on the river side of the
            // notch. Build it into the bank from the waterline upward.
            Kit.Slope(TEXT("ValeCragA"),{217.,24.,74.},{7.,79.,-13.},{2.4,1.76,4.53});
            Kit.Slope(TEXT("ValeCragC"),{221.,20.,115.},{12.,92.,7.},{1.74,1.59,3.68});
            Kit.Slope(TEXT("ValeCragB"),{222.,21.7,153.},{8.,113.,-8.},{1.22,1.23,2.67});
            Kit.Slope(TEXT("ValeCragA"),{223.,17.,157.},{-11.,162.,5.},{1.66,1.11,2.42});
            Kit.Slope(TEXT("ValeCragB"),{227.,12.,128.},{-9.,206.,13.},{1.44,1.76,2.75});
            Kit.Slope(TEXT("ValeCragC"),{212.,13.,103.},{8.,147.,7.},{2.1,1.87,3.68});
            Kit.Slope(TEXT("ValeCragA"),{211.,10.,61.},{19.,160.,13.},{2.2,2.3,3.9});
        }

        void CliffWalk(FVale& Vale,const Survey::FStreet& S,V Out,FRandomStream& Wear)
        {
            const V A=S.A,D=S.B-A;
            if(A.Y< -69.) return; // Open approach across the saddle.
            const double Length=D.Size2D();
            const V Along=D/Length;
            const double Face=Out.Rotation().Yaw;
            // Mitre the parapets on outside turns, including the hairpin at
            // the north end. Leave the first and last metres open at the fork.
            auto Parapet=[&](V End,double Sign)
            {
                if(End.Y== -69.) return End+Out*1.5-Along*(Sign*2.8);
                for(const auto& Other:Survey::Streets())
                {
                    if(!UpperWalk(Other) || !(Sign>0.?Other.A:Other.B).Equals(End,.01)) continue;
                    const V Next=(Z^(Other.B-Other.A)).GetSafeNormal();
                    return End+(Next+Out)*(1.5/(1.+(Out|Next)));
                }
                return End+Out*1.5;
            };
            const V Start=Parapet(A,-1.),Run=Parapet(S.B,1.)-Start;
            const int N=FMath::Max(1,FMath::RoundToInt(Run.Size()/2.25));
            const FRotator Tilt=Run.Rotation();
            const V Side=(Z^Run).GetSafeNormal();
            const V Half=Run*(.5/N);
            const double Scale=Half.Size()*.5;
            for(int I=0;I<N;++I)
            {
                const V P=Start+Half*(2*I+1)+Side*Wear.FRandRange(-.052f,.035f);
                const bool Lost=Wear.FRand()<.19f;
                const double Height=Lost?.30:Wear.FRandRange(.58f,.87f);
                Vale.Kit.Slope(TEXT("ValeWall"),P,Tilt,V(Scale,1.,Height));
                Vale.Blockers.Block(P-Z*1.4,Half,Side*.263,1.4+.92*Height,Stone);
                if(Lost)
                    Vale.Kit.Add(TEXT("MossRockB"),P-Half*.37+Z*.167,Face+8.,V(.38,.77,.31));
                if(Wear.FRand()<.52f)
                    Vale.Kit.Add(TEXT("WyndIvy"),P+Side*.223+Z*(Height*.89),Face,V(.74,.69,1.12));
                else
                    Vale.Kit.Slope(TEXT("ValeGravel"),P+Z*(Height*.92-.011),Tilt,V(.74,.29,.54));
                Vale.Kit.Slope(TEXT("ValeGravel"),P-Side*.427-Z*.014,Tilt,V(.83,.31,.59));
            }
            // Keep the projecting ends of each bed clear of the next bend.
            // At the fork the two paths converge much more sharply.
            const double Begin=A.Y== -69.?11.5:4.2;
            const double End=Length-(S.B.Y== -69.?11.5:4.2);
            const V Centre=A+Along*((Begin+End)*.5)-Out*2.4-Z*.41;
            Vale.Blockers.Block(Centre,Along*((End-Begin)*.5+3.75),Out*1.05,4.5,Stone);
            const FName Rock[]={TEXT("ValeCragA"),TEXT("ValeCragB"),TEXT("ValeCragC")};
            const int Gaps=FMath::Max(1,FMath::CeilToInt((End-Begin)/5.6));
            const FRotator Grade=D.Rotation();
            for(int I=0;I<=Gaps;++I)
            {
                const V P=A+Along*FMath::Lerp(Begin,End,double(I)/Gaps);
                const double Skew=Wear.FRandRange(-7.f,7.f);
                const double Rise=Wear.FRandRange(.52f,1.13f);
                Vale.Kit.Slope(Rock[Wear.RandRange(0,2)],P-Out*3.39+Z*2.79,
                    FRotator(-14.,Face+Skew,0.),V(.53,.62,Rise));
                // Take the outer face into the gorge where it is exposed.
                // Buried beds need no second course on the uphill return.
                const V Toe=P+Out*6.;
                const double Fall=P.Z-Understory::FloorAt(Toe.X,Toe.Y);
                if(Fall>1.)
                {
                    Vale.Kit.Slope(Rock[Wear.RandRange(0,2)],P-Out*1.97-Z*13.4,
                        FRotator(1.,Face-Skew,0.),V(1.28,.92,1.25));
                    if(Fall>9.)
                        Vale.Kit.Slope(Rock[I%3],Toe-Z*(Fall*.65+8.),
                            FRotator(14.,Face+Skew*2.,Skew),V(1.53,.95,.75+Fall*.062));
                }
                Vale.Kit.Slope(TEXT("ValeGravel"),P-Out*1.15-Z*.012,Grade,V(1.13,.37,.68));
                Vale.Kit.Add(TEXT("FernD"),P-Out*1.12-Z*.043,Face+I*37.,V(.88));
            }
            if(A.Y==6.) Overhang(Vale.Kit,A,Along,Out);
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
        const bool Wynd=Width>6. && A.X>=-86. && A.X< -47. && FMath::Abs(A.Y+191.)<2.;
        if(Flight && Wynd)
        {
            // Alternate stone lengths within each seven-course section. The
            // upper face of the last flag tucks just under the next landing.
            const int Sections=FMath::Max(1,FMath::RoundToInt(N/7.));
            const V Scale(Length/(4.*Sections),Width/6.5,D.Z/(1.12*Sections));
            for(int I=0;I<Sections;++I)
                Kit.Add(TEXT("ValeWyndSteps"),A+D*(double(I)/Sections)+Z*.016,Grade.Yaw,Scale);
        }
        else if(Flight)
        {
            for(int I=0;I<N;++I)
            {
                const V P=A+D*((I+.5)/N);
                Kit.Add((I*43%17)<8?TEXT("ValeTreadA"):TEXT("ValeTreadB"),P,Grade.Yaw,
                    V(Length/(N*.42),Width/4.,1.));
            }
        }
        else
        {
            // Oversail the two narrow seams where the Wynd meets the stairs.
            const V Lip=Wynd?D.GetSafeNormal()*.079:V::ZeroVector;
            const V Unit=(D+Lip*2.)/N;
            const V Scale(Unit.Size()*.25,Width/6.4,1.);
            const FRotator Reverse=(-D).Rotation();
            for(int I=0;I<N;++I)
                Kit.Slope((I*7%11)<5?TEXT("ValePaveA"):TEXT("ValePaveB"),A-Lip+Unit*(I+.5),
                    I%3==1?Reverse:Grade,Scale);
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
        FRandomStream Wash(2201);
        FRandomStream Wear(7631);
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
            const bool Terrace=UpperWalk(Street) && A.X==304.;
            const V First=Terrace?A:A+D*(Start*WidthScale/Length);
            const V Last=B-D*(Finish*WidthScale/Length);
            Junctions.FindOrAdd(A).Add({First-W,First+W,D.Rotation().Yaw});
            Junctions.FindOrAdd(B).Add({Last+W,Last-W,(-D).Rotation().Yaw});
            if(!Terrace) Landing(*this,A,First,W);
            if(UpperWalk(Street) && Slope<=.193) Flags(*this,First,Last,W);
            else Pave(First,Last,2.*Street.Half*WidthScale,Slope>.193);
            Landing(*this,B,Last,-W);
            // The gutter meshes sit on the *paving* grade. The underlying
            // terrain is recessed to clear the stones and would bury the leaves.
            if((Street.Type==Survey::Main || Street.Type==Survey::LaneWay) && Slope<=.193)
            {
                const bool Wynd=A.X== -61. && A.Y== -191.;
                const V Run=Last-First;
                const double Span=Run.Size();
                const double Width=W.Size();
                const V Along=Run/Span;
                for(double Side:{-1.,1.})
                {
                    // The inn's stone forecourt reaches deeper into the lane.
                    const double Kerb=Wynd?(Side<0.?1.98:2.30):Width*.81;
                    const FRotator Facing=(Side*Run).Rotation();
                    const V Base=First+Right*(Side*Kerb)-Z*(Wynd?.021:.033);
                    for(double U=Wynd?(Side<0.?1.5:2.62):Wash.FRandRange(1.8f,9.7f);
                        U<Span-1.5; U+=Wynd?3.91:Wash.FRandRange(6.2f,14.7f))
                    {
                        const double Stretch=Wash.FRandRange(.65f,1.05f);
                        Kit.Slope(Wash.FRand()<.5?TEXT("ValeGutterA"):TEXT("ValeGutterB"),
                            Base+Along*U,Facing,V(Stretch,Width/3.25,Wash.FRandRange(.84f,1.4f)));
                    }
                }
            }
            const V Soffit=Z*.126;
            Retain(Trim,First-W-Soffit,Last-W-Soffit);
            Retain(Trim,Last+W-Soffit,First+W-Soffit);
            if(UpperWalk(Street)) CliffWalk(*this,Street,Right,Wear);
            else if(OnLedge(Street))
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
            if(Node.Z>140. && Arms.Num()==2)
            {
                const V Wing=(Arms[0].Right-Arms[0].Left-Arms[1].Right+Arms[1].Left)*.25;
                CutFlags(Trim,Node,Wing,Arms[0].Left,Arms[0].Right);
                CutFlags(Trim,Node,-Wing,Arms[1].Left,Arms[1].Right);
            }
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
