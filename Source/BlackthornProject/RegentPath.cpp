#include "RegentPath.h"
#include "Hollows.h"
#include "Survey.h"
#include "Components/PrimitiveComponent.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Misc/CommandLine.h"

namespace
{
    using Survey::WorldScale;

    // The three thresholds coincide with the cuts in the outdoor terrain.
    // The post is a pace inside, on the axis of each final surveyed leg.
    const FVector Cart(196.,-407.25,99.), Cleft(305.,-361.25,113.), Ward(175.25,-311.03,97.);

    // The junctions of the cave are shared by its surveyed polylines.
    // Subdivide long legs for steering at corners without inventing links
    // between physically close but unconnected tunnels.
    struct FPassages
    {
        struct FKnot
        {
            FVector Point;
            TArray<int,TInlineAllocator<4>> Adjacent;
        };
        TArray<FKnot> Map;
        FPassages()
        {
            for(const auto& Path:Survey::Hollows())
            {
                int Prev=INDEX_NONE;
                for(int I=0;I<Path.Num();++I)
                {
                    const FVector A=I?Path[I-1]:Path[I],B=Path[I];
                    const int Count=FMath::Max(1,FMath::CeilToInt(FVector::Distance(A,B)/3.));
                    for(int J=1;J<=Count;++J)
                    {
                        const FVector P=J==Count?B:FMath::Lerp(A,B,double(J)/Count);
                        int Id=Map.IndexOfByPredicate([&](const FKnot& K){return K.Point.Equals(P,.001);});
                        if(Id==INDEX_NONE)
                        {
                            Id=Map.AddDefaulted();
                            Map[Id].Point=P;
                        }
                        if(Prev!=INDEX_NONE)
                        {
                            Map[Prev].Adjacent.Add(Id);
                            Map[Id].Adjacent.Add(Prev);
                        }
                        Prev=Id;
                    }
                }
            }
        }

        int Nearest(FVector P) const
        {
            int Id=0;
            for(int I=1;I<Map.Num();++I)
                if(FVector::DistSquared(Map[I].Point,P)<FVector::DistSquared(Map[Id].Point,P)) Id=I;
            return Id;
        }

        // Dijkstra from the moving target, so the parent of each knot is
        // the next step towards it. No scene queries on the long route.
        using FChain=TArray<FVector,TInlineAllocator<8>>;
        FChain Corners(FVector Feet,FVector Target) const
        {
            struct FChoice
            {
                double Cost;
                int Id;
                bool operator<(const FChoice& B) const {return Cost<B.Cost;}
            };
            const int Start=Nearest(Feet),Goal=Nearest(Target);
            TArray<int,TInlineAllocator<384>> Next;
            TArray<double,TInlineAllocator<384>> Cost;
            TArray<FChoice,TInlineAllocator<16>> Pending;
            Next.Init(INDEX_NONE,Map.Num());
            Cost.Init(1.e8,Map.Num());
            Cost[Goal]=0.;
            Pending.HeapPush(FChoice{0.,Goal});
            while(!Pending.IsEmpty())
            {
                FChoice Pick;
                Pending.HeapPop(Pick,EAllowShrinking::No);
                if(Pick.Id==Start) break;
                if(Pick.Cost>Cost[Pick.Id]) continue;
                const auto& Knot=Map[Pick.Id];
                for(int Id:Knot.Adjacent)
                {
                    const double Total=Pick.Cost+FVector::Distance(Knot.Point,Map[Id].Point);
                    if(Total>=Cost[Id]) continue;
                    Next[Id]=Pick.Id;
                    Cost[Id]=Total;
                    Pending.HeapPush(FChoice{Total,Id});
                }
            }
            FChain Path;
            for(int Id=Start;Id!=INDEX_NONE && Cost[Start]-Cost[Id]<11.;Id=Next[Id])
                Path.Add(Map[Id].Point);
            return Path;
        }
    };

    enum class EFooting { Walk, Lane, Landing };

    // World-static includes the cave shell, seat and calcite formations.
    // It excludes the walker and the pool surface.
    struct FRegentProbe
    {
        UWorld* World;
        FCollisionQueryParams Query;
        const FCollisionObjectQueryParams Objects{ECC_WorldStatic};

        FRegentProbe(UWorld* InWorld,UPrimitiveComponent* Self)
            :World(InWorld),Query(SCENE_QUERY_STAT(RegentWalk),false)
        {
            if(Self) Query.AddIgnoredComponent(Self);
        }

        bool Ground(FVector& Point,EFooting Use=EFooting::Walk) const
        {
            FHitResult Hit;
            static const FName Bed(TEXT("HollowRock"));
            static const FName Road(TEXT("OpenGround"));
            // The shelf has a cross-slope on the eastern approach. A runner
            // can cross it, but landing both feet needs a flatter surface.
            const double MinUp=Use==EFooting::Landing?.83:Use==EFooting::Lane?.76:.69;
            const double Above=Use==EFooting::Landing?1.95:1.1, Below=Use==EFooting::Landing?2.25:1.6;
            if(!World->LineTraceSingleByObjectType(Hit,(Point+FVector::UpVector*Above)*WorldScale,
                (Point-FVector::UpVector*Below)*WorldScale,Objects,Query) || Hit.ImpactNormal.Z<MinUp ||
                !Hit.GetComponent()) return false;
            if(!Hit.GetComponent()->ComponentHasTag(Bed) &&
               (Use!=EFooting::Walk || !Hit.GetComponent()->ComponentHasTag(Road) ||
                FVector::DistSquared(Point,FRegentPath::Guard(Point))>16.)) return false;
            Point.Z=Hit.ImpactPoint.Z/WorldScale;
            return true;
        }

        bool Open(FVector From,FVector To,double Radius,double Half) const
        {
            return !World->SweepTestByObjectType(From*WorldScale,To*WorldScale,FQuat::Identity,Objects,
                FCollisionShape::MakeCapsule(Radius*WorldScale,Half*WorldScale),Query);
        }

        void IgnoreTarget()
        {
            // Ignore the two combatants only. The knight's owner also owns
            // cave geometry, so only Self was excluded in the constructor.
            if(const auto* Controller=World->GetFirstPlayerController())
                Query.AddIgnoredActor(Controller->GetPawn());
        }

        bool Fits(FVector A,FVector B,double Top,double Padding=0.) const
        {
            // The boots pass close to the seat while the pauldrons need
            // more room. Sweep both against the same solid stone as the pawn.
            auto Blocked=[&](double Low,double High,double Radius)
            {
                const FVector Centre=FVector::UpVector*((Low+High)*.5);
                const auto Shape=FCollisionShape::MakeCapsule((Radius+Padding)*WorldScale,
                    ((High-Low)*.5+Padding)*WorldScale);
                if(A.Equals(B,.0001))
                    return World->OverlapBlockingTestByChannel((A+Centre)*WorldScale,FQuat::Identity,ECC_Pawn,Shape,Query);
                return World->SweepTestByChannel((A+Centre)*WorldScale,(B+Centre)*WorldScale,
                    FQuat::Identity,ECC_Pawn,Shape,Query);
            };
            return !Blocked(.17,1.86,.44) && !Blocked(1.04,Top,.63);
        }

        bool Step(FVector From,FVector& To) const
        {
            To.Z=From.Z;
            if(!Ground(To)) return false;
            // The two-metre turf and finer cave surface meet at a low
            // stone sill. Allow that step even at short frame intervals.
            const double Sill=FMath::Abs(Survey::PortalMargin(To.X,To.Y))<.42?.11:.035;
            if(FMath::Abs(To.Z-From.Z)>.72*FVector::Dist2D(From,To)+Sill) return false;
            const FVector Lift(0.,0.,1.59);
            return Open(From+Lift,To+Lift,.44,1.26);
        }

        bool Traverse(FVector From,FVector To) const
        {
            // Follow the bowl of the mere instead of sweeping a chord
            // through its banks or across the tops of submerged obstacles.
            const int Count=FMath::Max(1,FMath::CeilToInt(FVector::Dist2D(From,To)/.28));
            FVector Prev=From;
            for(int I=1;I<=Count;++I)
            {
                FVector Next=FMath::Lerp(From,To,double(I)/Count);
                if(!Step(Prev,Next)) return false;
                Prev=Next;
            }
            return FMath::Abs(Prev.Z-To.Z)<2.6;
        }

        // Stride boundaries vary with speed. Give a planned line room for
        // the small vertical differences between chords of the cave bed.
        // Every actual stride still sweeps both full armour capsules.
        bool RecoveryLeg(FVector From,FVector To,FVector& End,bool Planning=false) const
        {
            const double D=FVector::Dist2D(From,To);
            const int Count=FMath::Max(1,FMath::CeilToInt(D/.12));
            const double Rise=.72*D/Count+(Planning?.015:.023);
            FVector P=From;
            for(int I=1;I<=Count;++I)
            {
                FVector Next=FMath::Lerp(From,To,double(I)/Count);
                Next.Z=P.Z;
                if(!Ground(Next))
                {
                    // A single ray can land on a steep sliver between
                    // walkable triangles. Both ends of a short strip under
                    // the sole must be supported and agree on the grade.
                    const FVector Offset=(To-From).GetSafeNormal2D()*.047;
                    FVector Behind=Next-Offset,Ahead=Next+Offset;
                    if(!Ground(Behind) || !Ground(Ahead) || FMath::Abs(Ahead.Z-Behind.Z)>.074) return false;
                    Next.Z=(Ahead.Z+Behind.Z)*.5;
                }
                if(FMath::Abs(Next.Z-P.Z)>Rise || !Fits(P,Next,3.28,Planning?.019:0.)) return false;
                P=Next;
            }
            End=P;
            return true;
        }

        FVector Seek(FVector From,FVector Target,bool Recover) const
        {
            // Both dry shelves are part of the chamber. Do not send him
            // back to the nearest tunnel just because he left the water.
            if(!Recover && (FVector::DistSquared2D(From,Target)<8.*8. ||
                (Hollows::InBlackMere(From) && Hollows::InBlackMere(Target))) &&
                Traverse(From,Target)) return Target;

            static const FPassages Passages;
            const auto Way=Passages.Corners(From,Target);
            // Round the actual bend instead of weaving from knot to knot.
            // At the final knot a blocked goal needs a local detour.
            // Returning to that knot would undo the first sidestep.
            for(int K=0;Way.Num()>1 && K<Way.Num();++K)
            {
                const int I=Recover?K:Way.Num()-1-K;
                if(FVector::DistSquared2D(From,Way[I])<.25) continue;
                // Stay on the graded walking strip around tight hairpins.
                // A longer chord may fit between rocks at shoulder height
                // but graze a sharp rise or loose stones on the bank.
                bool Bend=false;
                for(int J=1;J<I;++J)
                    if(FMath::PointDistToSegment(Way[J],From,Way[I])>.76) {Bend=true;break;}
                if(Bend) continue;
                if(Traverse(From,Way[I])) return Way[I];
            }
            if(Way.Num()>2) Target=Way[2];

            // The cave is generated at runtime without a navigation mesh.
            // Search a short stretch of the actual bed around a blocked
            // corner. Bound the work even if the player has left the cave.
            struct FNode { FVector P; FIntPoint Cell; int Parent; double Cost; };
            struct FChoice
            {
                double Rank;
                int Index;
                bool operator<(const FChoice& B) const {return Rank<B.Rank;}
            };
            TArray<FNode> Nodes;
            TArray<FChoice> OpenSet;
            TMap<FIntPoint,int32> Reached;
            Nodes.Add({From,FIntPoint::ZeroValue,INDEX_NONE,0.});
            Reached.Add(FIntPoint::ZeroValue,0);
            OpenSet.HeapPush(FChoice{0.,0});
            int Best=0;
            double Remaining=FVector::Dist2D(From,Target);
            constexpr double Spacing=.87;
            for(int Search=0;Search<80 && !OpenSet.IsEmpty();++Search)
            {
                FChoice Pick;
                OpenSet.HeapPop(Pick,EAllowShrinking::No);
                const FNode Here=Nodes[Pick.Index];
                if(Reached.FindChecked(Here.Cell)!=Pick.Index) continue;
                const double Distance=FVector::Dist2D(Here.P,Target);
                if(Distance<Remaining)
                {
                    Remaining=Distance;
                    Best=Pick.Index;
                    if(Remaining<Spacing || FVector::DistSquared2D(Here.P,From)>64.) break;
                }
                for(int X=-1;X<=1;++X)
                for(int Y=-1;Y<=1;++Y)
                {
                    if(!X && !Y) continue;
                    const FIntPoint Cell=Here.Cell+FIntPoint(X,Y);
                    const double Cost=Here.Cost+Spacing*(X && Y?1.41421356:1.);
                    if(auto* Other=Reached.Find(Cell); Other && Nodes[*Other].Cost<=Cost+.001) continue;
                    FVector Next=From+FVector(Cell.X*Spacing,Cell.Y*Spacing,0.);
                    if(!Step(Here.P,Next)) continue;
                    const int Index=Nodes.Add({Next,Cell,Pick.Index,Cost});
                    Reached.Add(Cell,Index);
                    OpenSet.HeapPush(FChoice{Cost+FVector::Dist2D(Next,Target),Index});
                }
            }
            // Skip intermediate points only when the entire shortcut fits.
            // This keeps the run straight across clear stretches of water.
            while(Best && !Traverse(From,Nodes[Best].P)) Best=Nodes[Best].Parent;
            return Nodes[Best].P;
        }
    };
}

bool FRegentPath::Inside(FVector Feet)
{
    // The road above a tunnel is outside. Near the portals the actual
    // descent can be open to the sky, including a jump over the sill.
    if(Hollows::UnderHill(Feet)) return true;
    if(Survey::PortalMargin(Feet.X,Feet.Y)<0.) return false;
    const FVector Post=Guard(Feet);
    if(FMath::Abs(Post.Z-Feet.Z)>4.) return false;
    if(Post==Ward) return FMath::Abs(Feet.X-486.-Feet.Y)<4. && Feet.X<184.;
    if(Post==Cleft) return FMath::Abs(Feet.X-305.)<4.35;
    return FMath::Abs(Feet.X-196.)<5. && Feet.Y> -417.;
}

FVector FRegentPath::Guard(FVector P)
{
    const FVector Closest=FVector::DistSquared(P,Cart)<FVector::DistSquared(P,Cleft)?Cart:Cleft;
    return FVector::DistSquared(P,Closest)<FVector::DistSquared(P,Ward)?Closest:Ward;
}

FVector FRegentPath::Home(UWorld* World) const
{
    FVector P=Origin();
    P.Z=Floor(World,P);
    return P;
}

double FRegentPath::Floor(UWorld* World,FVector ApproxFeet) const
{
    FRegentProbe(World,Self).Ground(ApproxFeet);
    return ApproxFeet.Z;
}

bool FRegentPath::Clear(UWorld* World,FVector Feet,FVector TargetFeet) const
{
    return FRegentProbe(World,Self).Open(Feet+FVector::UpVector*1.45,
        TargetFeet+FVector::UpVector*1.1,.23,.6);
}

bool FRegentPath::Lane(UWorld* World,FVector From,FVector Desired,FVector& End) const
{
    // Follow the submerged stone shelf, including its banks. Never divert
    // around an obstacle during a committed charge or sidestep.
    FRegentProbe Probe(World,Self);
    Probe.IgnoreTarget();
    const double Distance=FVector::Dist2D(From,Desired);
    const int Count=FMath::Max(1,FMath::CeilToInt(Distance/.35));
    const double RiseLimit=.67*Distance/Count+.015;
    FVector P=From;
    for(int I=1;I<=Count;++I)
    {
        FVector Next=FMath::Lerp(From,Desired,double(I)/Count);
        Next.Z=P.Z;
        if(!Probe.Ground(Next,EFooting::Lane) || FMath::Abs(Next.Z-P.Z)>RiseLimit ||
            !Probe.Fits(P,Next,3.45)) return false;
        P=Next;
    }
    if(!Inside(P)) return false;
    End=P;
    return true;
}

FVector FRegentPath::RecoveryStep(UWorld* World,FVector From,FVector To,double Step) const
{
    if(Step<=0. || !FMath::IsFinite(Step)) return From;
    FRegentProbe Probe(World,Self);
    Probe.IgnoreTarget();
    FVector Next;
    const FVector Goal=From+(To-From).GetClampedToMaxSize2D(Step);
    return Probe.RecoveryLeg(From,Goal,Next)?Next:From;
}

bool FRegentPath::PlanRecovery(UWorld* World,FVector Start,FVector Goal,TArray<FVector>& Out) const
{
    Out.Reset();
    const double Span=FVector::Dist2D(Start,Goal);
    if(!FMath::IsFinite(Span) || Span>48.) return false;
    FRegentProbe Probe(World,Self);
    Probe.IgnoreTarget();
    if(!Probe.Ground(Goal) || !Probe.Fits(Goal,Goal,3.28)) return false;
    auto Joins=[&](FVector From,FVector To)
    {
        FVector End;
        return Probe.RecoveryLeg(From,To,End,true) && FMath::Abs(End.Z-To.Z)<.035;
    };
    if(Joins(Start,Goal))
    {
        Out.Add(Goal);
        return true;
    }

    // Search out from the constrained end at the wall. An isolated ledge
    // fails quickly rather than exploring the whole open floor for every
    // possible stance. Never send him to the end of a partial route.
    struct FNode { FVector P; int Parent; };
    struct FChoice
    {
        FIntPoint Cell;
        int Parent;
        double Cost,Rank;
        bool operator<(const FChoice& B) const {return Rank<B.Rank;}
    };
    constexpr double Spacing=.59;
    constexpr int MaxEdges=512;
    TArray<FNode> Nodes;
    TArray<FChoice> Pending;
    TSet<FIntPoint> Reached;
    Nodes.Reserve(128);
    Nodes.Add({Goal,INDEX_NONE});
    Reached.Add(FIntPoint::ZeroValue);
    const FVector Ahead=(Start-Goal).GetSafeNormal2D();
    const FVector Across=FVector::UpVector^Ahead;
    auto Position=[&](FIntPoint Cell){return Goal+Spacing*(Ahead*Cell.X+Across*Cell.Y);};
    auto Expand=[&](FIntPoint Here,int Parent,double Travelled)
    {
        for(int X=-1;X<=1;++X)
        for(int Y=-1;Y<=1;++Y)
        {
            if(!X && !Y) continue;
            const FIntPoint Cell=Here+FIntPoint(X,Y);
            if(Reached.Contains(Cell)) continue;
            const double Cost=Travelled+Spacing*(X && Y?1.41421356:1.);
            Pending.HeapPush(FChoice{Cell,Parent,Cost,Cost+1.2*FVector::Dist2D(Position(Cell),Start)});
        }
    };
    // Queue edges by horizontal cost. Only trace terrain and sweep the
    // armour when an edge reaches the front of the queue. A blocked edge
    // leaves the cell open to approaches from another direction.
    Expand(FIntPoint::ZeroValue,0,0.);
    int Last=INDEX_NONE;
    for(int Tested=0;Tested<MaxEdges && !Pending.IsEmpty();)
    {
        FChoice Pick;
        Pending.HeapPop(Pick,EAllowShrinking::No);
        if(Reached.Contains(Pick.Cell)) continue;
        ++Tested;
        FVector Next;
        if(!Probe.RecoveryLeg(Nodes[Pick.Parent].P,Position(Pick.Cell),Next,true)) continue;
        const int Index=Nodes.Add({Next,Pick.Parent});
        Reached.Add(Pick.Cell);
        if(FVector::DistSquared2D(Next,Start)<3.*3. && Joins(Start,Next))
        {
            Last=Index;
            break;
        }
        Expand(Pick.Cell,Index,Pick.Cost);
    }
    if(Last==INDEX_NONE) return false;

    // Compress the chain only along checked legs. Exponential lookahead
    // keeps a long clear stretch from being swept once per grid cell.
    TArray<FVector,TInlineAllocator<64>> Chain;
    for(int I=Last;I!=INDEX_NONE;I=Nodes[I].Parent) Chain.Add(Nodes[I].P);
    for(int I=-1;I+1<Chain.Num();)
    {
        const FVector From=Out.IsEmpty()?Start:Out.Last();
        int Best=I+1;
        for(int Skip=2;Best+1<Chain.Num();Skip*=2)
        {
            const int Test=FMath::Min(Chain.Num()-1,I+Skip);
            if(!Joins(From,Chain[Test])) break;
            Best=Test;
        }
        Out.Add(Chain[Best]);
        I=Best;
    }
    return true;
}

bool FRegentPath::Leap(UWorld* World,FVector Start,FVector Desired,double ArcHeight,bool Overhead,FVector& Landing) const
{
    if(ArcHeight<0. || !FMath::IsFinite(ArcHeight)) return false;
    FRegentProbe Probe(World,Self);
    const FVector Up=FVector::UpVector;
    const bool Standing=ArcHeight==0. && Desired.Equals(Start,.001);
    FVector End=Desired;
    if(!Standing)
    {
        // The target can be in the air or on a different grade. Find the
        // real bed under the proposed landing, including the flooded shelf.
        if(!Probe.Ground(End,EFooting::Landing) || !Inside(End)) return false;
        const double Span=FVector::Dist2D(Start,End);
        if(FMath::Abs(End.Z-Start.Z)>.38*Span+.12) return false;
        const FVector Ahead=(End-Start).GetSafeNormal2D();
        const FVector Side=Up^Ahead;
        for(double S:{-1.,1.})
        for(double X:{-.24,.53})
        {
            FVector Sole=End+Ahead*X+Side*(S*.36);
            if(!Probe.Ground(Sole,EFooting::Landing) || FMath::Abs(Sole.Z-End.Z)>.32) return false;
        }
    }

    Probe.IgnoreTarget();
    const int Count=FMath::Max(1,FMath::CeilToInt(FMath::Sqrt(ArcHeight/.012)));
    // A chord falls below the parabola by at most H / Count². Include
    // that margin above the raised sword even between sample points.
    const double Top=(Overhead?5.45:3.45)+ArcHeight/(Count*Count);
    FVector P=Start;
    for(int I=1;I<=Count;++I)
    {
        const double T=double(I)/Count;
        const FVector Q=FMath::Lerp(Start,End,T)+Up*(4.*ArcHeight*T*(1.-T));
        if(!Probe.Fits(P,Q,Top)) return false;
        P=Q;
    }
    Landing=End;
    return true;
}

FVector FRegentPath::Steering(UWorld* World,FVector Feet,FVector TargetFeet,double Dt)
{
    const FRegentProbe Probe(World,Self);
    Replan-=Dt;
    Recover-=Dt;
    if(Replan<=0. || FVector::DistSquared2D(TargetFeet,Destination)>.64)
    {
        Destination=TargetFeet;
        Aim=Probe.Seek(Feet,Destination,Recover>0.);
        Replan=.21;
        if(Aim.Equals(Feet,.001) && FParse::Param(FCommandLine::Get(),TEXT("RegentCheck")))
            UE_LOG(LogTemp,Display,TEXT("REGENT no route at %s to %s"),*Feet.ToString(),*Destination.ToString());
    }
    // Look one sprint stride ahead for rock between the visor and
    // the upright sword tip. Lower the guard before reaching it.
    const FVector Crown=Feet+FVector::UpVector*3.43;
    const FVector Ahead=Crown+(Aim-Feet).GetClampedToMaxSize(2.9);
    const bool Low=!Probe.Open(Crown,Ahead,.26,.63);
    Duck=FMath::FInterpConstantTo(Duck,Low?1.:0.,Dt,Low?3.8:2.);
    return Aim;
}

FVector FRegentPath::Advance(UWorld* World,FVector Feet,FVector TargetFeet,double StepMetres,double Dt)
{
    if(Dt>0.) Steering(World,Feet,TargetFeet,Dt);
    const FRegentProbe Probe(World,Self);
    const double Travel=FVector::Dist2D(Feet,Aim);
    if(Travel<.001 || StepMetres<=0.) return Feet;
    const FVector Forward=(Aim-Feet).GetSafeNormal2D();
    for(double Left=FMath::Min(Travel,StepMetres); Left>0.; Left-=.3)
    {
        FVector Next=Feet+Forward*FMath::Min(.3,Left);
        if(!Probe.Step(Feet,Next))
        {
            // A short frame can land on a single steep triangle between
            // steering probes. Find a traversable tangent from this exact
            // footfall, and hold it long enough to clear the edge.
            for(double Angle:{24.,-24.,48.,-48.,72.,-72.,89.,-89.,112.,-112.})
            {
                const FVector Along=Forward.RotateAngleAxis(Angle,FVector::UpVector);
                FVector Step=Feet+Along*FMath::Min(.3,Left);
                if(!Probe.Step(Feet,Step)) continue;
                FVector Ahead=Step+Along*.2;
                if(!Probe.Step(Step,Ahead)) continue;
                FVector Beyond=Ahead+Along*.25;
                if(!Probe.Step(Ahead,Beyond)) continue;
                Aim=Beyond;
                Replan=.26;
                return Step;
            }
            if(Recover<=0. && FParse::Param(FCommandLine::Get(),TEXT("RegentCheck")))
                UE_LOG(LogTemp,Display,TEXT("REGENT missed step at %s toward %s next %s"),
                    *Feet.ToString(),*Aim.ToString(),*Next.ToString());
            Replan=0.;
            Recover=.38;
            return Feet;
        }
        Feet=Next;
    }
    if(Travel<=StepMetres+.01) Replan=0.;
    return Feet;
}
