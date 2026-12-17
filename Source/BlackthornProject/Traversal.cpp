#include "Explorer.h"
#include "Survey.h"
#include "Algo/Reverse.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

// One controller owns one run. Survey positions, distances and tolerances below
// are in metres at the walker's feet. The fixed-step smoke run uses 60 Hz.
struct FValeWalk
{
    struct FLeg
    {
        FVector A,B;
        int32 Group,Street;
    };
    struct FStats
    {
        int32 Legs=0,Failed=0;
        double PassedMetres=0.,WorstHeight=0.;

        void Record(bool Passed,double Length,double Height)
        {
            ++Legs;
            if(Passed) PassedMetres+=Length;
            else ++Failed;
            WorstHeight=FMath::Max(WorstHeight,Height);
        }
    };
    TArray<FLeg> Legs;
    TArray<const TCHAR*> Groups;
    FStats GroupStats,Total;
    int32 Goal=0,Loop=0,Stair=0,LastProgress=0,Started=0;
    double BestDistance=UE_DOUBLE_BIG_NUMBER;
    const bool Reverse=FParse::Param(FCommandLine::Get(),TEXT("ValeReverse"));
    bool Starting=false;

    // Clip the station along its surveyed slope. Clamping one axis alone
    // can shift the start of a diagonal trail off its narrow tread.
    static FVector InBounds(FVector P,FVector Other)
    {
        constexpr double Limit=Survey::Edge-3.;
        double T=0.;
        if(FMath::Abs(P.X)>Limit)
            T=(FMath::Clamp(P.X,-Limit,Limit)-P.X)/(Other.X-P.X);
        if(FMath::Abs(P.Y)>Limit)
            T=FMath::Max(T,(FMath::Clamp(P.Y,-Limit,Limit)-P.Y)/(Other.Y-P.Y));
        return FMath::Lerp(P,Other,T);
    }

    FValeWalk()
    {
        FVector Market=Survey::MarketSpawn()/Survey::WorldScale;
        Market.Z=10.;
        const auto& Roads=Survey::Streets();
        int32 Group=Groups.Add(TEXT("CIRCUIT"));
        FVector Prev=Market;
        for(int32 I=0;I<Roads.Num();++I)
        {
            const auto& Road=Roads[I];
            if(Road.Type!=Survey::Main) continue;
            // The bridges are separate meshes. Keep both banks in the walk.
            if(!Prev.Equals(Road.A,.001)) Legs.Add({Prev,Road.A,Group,INDEX_NONE});
            Legs.Add({Road.A,Road.B,Group,I});
            Prev=Road.B;
        }
        if(!Prev.Equals(Market,.001)) Legs.Add({Prev,Market,Group,INDEX_NONE});
        Loop=Legs.Num();
        // Restart the spur at its junction with the main walk. Round the
        // projecting end of the stair parapet before heading north.
        Group=Groups.Add(TEXT("CROWN"));
        const FVector Crown[]={{201.,-120.,130.},{200.1,-118.,130.},{200.1,-115.,130.},
            {201.,-115.,130.},{294.,-115.,Survey::CrownHeight},{298.,-115.,Survey::CrownHeight}};
        for(int32 I=1;I<UE_ARRAY_COUNT(Crown);++I)
            Legs.Add({Crown[I-1],Crown[I],Group,INDEX_NONE});
        Stair=Legs.Num()-Loop;

        // Keep survey order within each road class, including every link
        // of the cliff route. Each original street gets exactly one test.
        const TCHAR* Names[]={TEXT("MAIN"),TEXT("LANEWAY"),TEXT("CART"),TEXT("CLOSE"),TEXT("TRAIL"),TEXT("LEDGE")};
        static_assert(UE_ARRAY_COUNT(Names)==Survey::Ledge+1);
        for(int32 Type=Survey::LaneWay;Type<=Survey::Ledge;++Type)
        {
            Group=Groups.Add(Names[Type]);
            for(int32 I=0;I<Roads.Num();++I)
            {
                const auto& S=Roads[I];
                if(S.Type==Type)
                    Legs.Add({InBounds(S.A,S.B),InBounds(S.B,S.A),Group,I});
            }
        }

        // Reverse each group as a whole so junctions and breaks are mirrored
        // exactly. The closed circuit still starts on Market Bridge, and the
        // Crown restart now validates the top deck before the descent.
        if(Reverse)
        {
            for(int32 Begin=0;Begin<Legs.Num();)
            {
                int32 End=Begin+1;
                while(End<Legs.Num() && Legs[End].Group==Legs[Begin].Group) ++End;
                Algo::Reverse(Legs.GetData()+Begin,End-Begin);
                for(int32 I=Begin;I<End;++I) Swap(Legs[I].A,Legs[I].B);
                Begin=End;
            }
        }
    }

    bool Continuous(int32 I) const
    {
        return I>0 && I<Legs.Num() && Legs[I].Group==Legs[I-1].Group &&
            Legs[I-1].B.Equals(Legs[I].A,.001);
    }

    void Record(bool Passed,double Height=0.)
    {
        const auto& Leg=Legs[Goal];
        const double Length=FVector::Dist2D(Leg.A,Leg.B);
        Total.Record(Passed,Length,Height);
        GroupStats.Record(Passed,Length,Height);
        if(Goal+1==Legs.Num() || Legs[Goal+1].Group!=Leg.Group)
        {
            UE_LOG(LogTemp,Display,TEXT("VALE_%s %s %d/%d legs failures=%d passed_metres=%.1f max_dz=%.2f"),
                Groups[Leg.Group],GroupStats.Failed?TEXT("FAIL"):TEXT("PASS"),
                GroupStats.Legs-GroupStats.Failed,GroupStats.Legs,GroupStats.Failed,
                GroupStats.PassedMetres,GroupStats.WorstHeight);
            GroupStats={};
        }
    }

    // Terrain is one-sided. If a surveyed station is below the surface,
    // TeleportTo alone can succeed underneath it and send the pawn falling.
    bool Restart(ACharacter* Walker,double HalfHeight)
    {
        const auto& Leg=Legs[Goal];
        const FVector At=Leg.A*Survey::WorldScale,Range=FVector::UpVector*(Survey::WorldScale*2.);
        FHitResult Hit;
        FCollisionQueryParams Query(SCENE_QUERY_STAT(ValeRestart),false,Walker);
        auto* Movement=Walker->GetCharacterMovement();
        Movement->StopMovementImmediately();
        if(Walker->GetWorld()->LineTraceSingleByChannel(Hit,At+Range,At-Range,ECC_Pawn,Query)
            && Hit.GetComponent() && Hit.GetComponent()->ComponentHasTag(TEXT("OpenGround"))
            && Movement->IsWalkable(Hit))
        {
            const FVector Landing=Hit.ImpactPoint+FVector::UpVector*(HalfHeight+24.);
            if(Walker->TeleportTo(Landing,Walker->GetActorRotation(),false,false))
            {
                Starting=true;
                return true;
            }
        }
        UE_LOG(LogTemp,Warning,TEXT("VALE_LEG FAIL %d restart from=%s to=%s group=%s street=%d component=%s floor=%s"),
            Goal+1,*Leg.A.ToString(),*Leg.B.ToString(),Groups[Leg.Group],Leg.Street,
            *GetNameSafe(Hit.GetComponent()),*(Hit.ImpactPoint/Survey::WorldScale).ToString());
        return false;
    }

    void Diagnose(ACharacter* Walker,FVector Feet,const FVector& Forward) const
    {
        FCollisionQueryParams Query(SCENE_QUERY_STAT(ValeObstruction),false,Walker);
        Query.bReturnFaceIndex=true;
        Feet*=Survey::WorldScale;
        for(double Height:{42.,100.,151.})
        {
            const FVector Start=Feet+FVector::UpVector*Height;
            FHitResult Hit;
            if(Walker->GetWorld()->SweepSingleByChannel(Hit,Start,Start+Forward*135.,
                FQuat::Identity,ECC_Pawn,FCollisionShape::MakeSphere(32.f),Query))
            {
                const auto* Part=Cast<UStaticMeshComponent>(Hit.GetComponent());
                UE_LOG(LogTemp,Warning,TEXT("VALE_OBSTACLE component=%s mesh=%s instance=%d face=%d at=%s normal=%s"),
                    *GetNameSafe(Hit.GetComponent()),*GetNameSafe(Part?Part->GetStaticMesh():nullptr),Hit.Item,Hit.FaceIndex,
                    *(Hit.ImpactPoint/Survey::WorldScale).ToString(),*Hit.ImpactNormal.ToString());
            }
        }
        const FHitResult& Ground=Walker->GetCharacterMovement()->CurrentFloor.HitResult;
        UE_LOG(LogTemp,Warning,TEXT("VALE_UNDERFOOT component=%s at=%s normal=%s"),
            *GetNameSafe(Ground.GetComponent()),*(Ground.ImpactPoint/Survey::WorldScale).ToString(),
            *Ground.ImpactNormal.ToString());
    }
};

bool ARoamController::CheckWalk(int32 Frame)
{
    auto* Walker=GetCharacter();
    if(!Walker) return true;
    auto* Movement=Walker->GetCharacterMovement();
    const double HalfHeight=Walker->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    if(!WalkCheck)
    {
        WalkCheck=MakeShared<FValeWalk>();
        if(WalkCheck->Loop<3 || FVector::Dist(Walker->GetActorLocation(),Survey::MarketSpawn())>100.)
        {
            UE_LOG(LogTemp,Warning,TEXT("VALE_WALK FAIL missing route or invalid Market Bridge start at %s"),
                *(Walker->GetActorLocation()/Survey::WorldScale).ToString());
            FPlatformMisc::RequestExit(false);
            return true;
        }
        WalkCheck->Started=WalkCheck->LastProgress=Frame;
        UE_LOG(LogTemp,Display,TEXT("VALE_WALK start loop=%d stair=%d secondary=%d streets=%d direction=%s"),
            WalkCheck->Loop,WalkCheck->Stair,WalkCheck->Legs.Num()-WalkCheck->Loop-WalkCheck->Stair,
            Survey::Streets().Num(),WalkCheck->Reverse?TEXT("reverse"):TEXT("forward"));
    }

    FValeWalk& Run=*WalkCheck;
    if(Run.Goal>=Run.Legs.Num()) return true;
    const auto& Leg=Run.Legs[Run.Goal];
    const FVector Feet=(Walker->GetActorLocation()-FVector::UpVector*HalfHeight)/Survey::WorldScale;
    const FVector A=Leg.A,B=Leg.B,Direction=(B-Feet).GetSafeNormal2D();
    const double Left=FVector::Dist2D(Feet,B);
    const double Length=FVector::Dist2D(A,B);
    // A restart must settle on the intended station before we accept input.
    // A teleport adjusted across an obstruction must never pass a leg.
    if(Run.Starting && !Movement->IsMovingOnGround() && Frame-Run.LastProgress<=90) return true;
    const bool BadStart=Run.Starting && (!Movement->IsMovingOnGround() ||
        FVector::Dist2D(A,Feet)>.5 || FMath::Abs(A.Z-Feet.Z)>2.);
    Run.Starting=false;
    if(Left+.18<Run.BestDistance)
    {
        Run.BestDistance=Left;
        Run.LastProgress=Frame;
    }
    const double Bend=Run.Continuous(Run.Goal+1)
        ? 1.-((B-A).GetSafeNormal2D()|(Run.Legs[Run.Goal+1].B-B).GetSafeNormal2D()) : 0.;
    const double Tolerance=FMath::Min(.32+.31*Bend,Length*.28);
    const bool Reached=Left<=Tolerance && Movement->IsMovingOnGround();
    const bool Blocked=Frame-Run.LastProgress>90;
    if(!Reached && !Blocked && !BadStart)
    {
        // Brake into tight corners so the ordinary character movement does
        // not coast past a stair landing or cut across a wall.
        Movement->MaxWalkSpeed=static_cast<float>(FMath::Clamp(Left*410.,215.,800.));
        SetControlRotation(Direction.Rotation());
        Walker->AddMovementInput(Direction);
        return true;
    }

    const double Error=FMath::Abs(Feet.Z-(BadStart?A.Z:B.Z));
    bool Recover=BadStart || !Reached || Error>2.;
    if(Recover)
    {
        UE_LOG(LogTemp,Warning,TEXT("VALE_LEG FAIL %d %s from=%s to=%s feet=%s left=%.2f dz=%.2f group=%s street=%d"),
            Run.Goal+1,BadStart?TEXT("start"):Reached?TEXT("height"):TEXT("blocked"),*A.ToString(),*B.ToString(),
            *Feet.ToString(),Left,Error,Run.Groups[Leg.Group],Leg.Street);
        Run.Diagnose(Walker,Feet,Direction);
    }
    else
    {
        UE_LOG(LogTemp,Display,TEXT("VALE_LEG PASS %d feet=%s dz=%.2f group=%s street=%d"),
            Run.Goal+1,*Feet.ToString(),Error,Run.Groups[Leg.Group],Leg.Street);
    }
    Run.Record(!Recover,Reached||BadStart?Error:0.);

    // Walk every connected run without relocating. Report unreachable starts
    // as failures and resume at the first reachable station after them.
    while(++Run.Goal<Run.Legs.Num())
    {
        Run.BestDistance=UE_DOUBLE_BIG_NUMBER;
        Run.LastProgress=Frame;
        if(!Recover && Run.Continuous(Run.Goal)) return true;
        if(Run.Restart(Walker,HalfHeight)) return true;
        Run.Record(false);
        Recover=true;
    }

    const auto& Total=Run.Total;
    UE_LOG(LogTemp,Display,TEXT("VALE_WALK %s %d/%d legs failed=%d passed_metres=%.1f max_dz=%.2f frames=%d direction=%s"),
        Total.Failed?TEXT("FAIL"):TEXT("PASS"),Total.Legs-Total.Failed,Total.Legs,Total.Failed,
        Total.PassedMetres,Total.WorstHeight,Frame-Run.Started,Run.Reverse?TEXT("reverse"):TEXT("forward"));
    FPlatformMisc::RequestExit(false);
    return true;
}
