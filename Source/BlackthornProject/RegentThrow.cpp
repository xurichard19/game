#include "RegentVigil.h"
#include "Explorer.h"
#include "Hollows.h"
#include "Masonry.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"

namespace
{
    using V=FVector;
    using Survey::WorldScale;
    constexpr double CastSpeed=52.;
    constexpr double Drop=2.4;
    constexpr double Bite=.21;

    // Use the same arm reach, floor, line of sight and armour clearance
    // to assess a potential impact and to plan the actual retrieval.
    bool FindPickup(UWorld* World,const FCollisionQueryParams& Q,const FRegentPath& Route,
        V Grip,V Along,V& Stand,int Skip=0)
    {
        // Try a different side of the hilt before reaching farther forward.
        // A high bank can put a viable foothold sideways or even just beyond it.
        for(double Span:{.72,.51,.92})
        for(double Angle:{0.,36.,-36.,68.,-68.,92.,-92.,117.,-117.})
        {
            const V Behind=Grip-Along.RotateAngleAxis(Angle,V::UpVector)*Span;
            FHitResult Hit;
            if(!World->LineTraceSingleByChannel(Hit,Behind*WorldScale,
                (Behind-V::UpVector*2.86)*WorldScale,ECC_Pawn,Q)) continue;
            const V Floor=Hit.ImpactPoint/WorldScale;
            const double Height=Grip.Z-Floor.Z;
            V Candidate;
            if(Height<.65 || Height>2.72 || (Span>.8 && (Height<1.05 || Height>2.4)) ||
                !Route.Lane(World,Floor,Floor,Candidate)) continue;
            if(World->LineTraceTestByChannel((Candidate+V::UpVector*1.65)*WorldScale,
                Grip*WorldScale,ECC_Pawn,Q)) continue;
            if(Skip>0) { --Skip; continue; }
            Stand=Candidate;
            return true;
        }
        return false;
    }

    // A preview and a live flight use the same short ballistic chords.
    // The small chord error matters at grazing incidence, when a few mm
    // can put a skip on the other side of a seam in the flooded shelf.
    bool CastArc(UWorld* World,const FCollisionQueryParams& Query,V& P,V& Velocity,double Time,FHitResult& Hit)
    {
        const V Gravity=-V::UpVector*Drop;
        const double Duration=Time;
        while(Time>0.)
        {
            const double Dt=FMath::Min(1./30.,Time);
            const V End=P+(Velocity+Gravity*(.5*Dt))*Dt;
            if(World->LineTraceSingleByChannel(Hit,P*WorldScale,End*WorldScale,ECC_Pawn,Query))
            {
                P=Hit.ImpactPoint/WorldScale;
                Velocity+=Gravity*(Dt*Hit.Time);
                Hit.Time=float((Duration-Time+Dt*Hit.Time)/Duration);
                return true;
            }
            P=End;
            Velocity+=Gravity*Dt;
            Time-=Dt;
        }
        return false;
    }

    // At a glancing impact the point bites toward the surface normal.
    // Allow the grip to kick up on a shelf or fall a little off a high
    // strike. Keep the point fixed to the actual contact either way.
    struct FBladeSeat
    {
        V Axis;
        double Cost;
    };
    FBladeSeat Seat(UWorld* World,const FCollisionQueryParams& Query,const FHitResult& Hit,V Velocity,double Length)
    {
        const V P=Hit.ImpactPoint/WorldScale,N=Hit.ImpactNormal;
        const V Line=Velocity.GetSafeNormal();
        const V Axis=(Line-N*FMath::Max(0.,.66+(N|Line))).GetSafeNormal();
        FBladeSeat Best{Axis,2.};
        const V Below=P-Axis*(Length-Bite)-Axis.GetSafeNormal2D()*.72;
        const V Across=V::UpVector^Axis.GetSafeNormal2D();
        for(double Side:{0.,.57,-.57})
        {
            const V Stand=Below+Across*Side;
            FHitResult Floor;
            if(!World->LineTraceSingleByChannel(Floor,(Stand+V::UpVector*1.06)*WorldScale,
                (Stand-V::UpVector*3.7)*WorldScale,ECC_Pawn,Query) || Floor.ImpactNormal.Z<.7) continue;
            const double Height=Below.Z-Floor.ImpactPoint.Z/WorldScale;
            const double Kick=FMath::Clamp(Height-FMath::Clamp(Height,1.04,2.19),-.98,.63);
            const V Candidate=(Axis+V::UpVector*(Kick/(Length-Bite))).GetSafeNormal();
            if((Candidate|N)>-.32) continue;
            const double Reach=P.Z-Candidate.Z*(Length-Bite)-Floor.ImpactPoint.Z/WorldScale;
            const double Cost=(Reach<.7 || Reach>2.68?1.7:0.)+.16*FMath::Abs(Reach-1.57)+.24*FMath::Abs(Kick);
            if(Cost<Best.Cost) Best={Candidate,Cost};
            if(Best.Cost<.16) break;
        }
        return Best;
    }

    // A high overarm cast can glance once off a stone shelf. Its flat
    // sheds speed on impact. Never bounce off water or steer in mid-air.
    double Skim(UWorld* World,const FCollisionQueryParams& Query,const FRegentPath& Route,
        const FHitResult& Bank,V& P,V& Velocity,double Length)
    {
        const V N=Bank.ImpactNormal;
        const double Into=-(N|Velocity.GetSafeNormal());
        if(N.Z<.72 || Into<=0. || Into>.66) return -1.;
        V Best=V::ZeroVector;
        double Cost=DBL_MAX;
        // Prefer a straight skip. On a shallow shelf the flat of the
        // blade can also catch on either bevel, shedding some tangential
        // speed and deflecting once at contact. This matters across the
        // long axis of the mere where the bank rises into a tunnel.
        for(double Slip:{0.,10.,-10.,18.,-18.})
        {
            const double Penalty=.027*FMath::Abs(Slip);
            if(Cost<Penalty) break;
            const V Tangent=V::VectorPlaneProject(Velocity,N).RotateAngleAxis(Slip,N)*(1.-.25*Penalty);
            for(double Restitution:{.66,.39,.89,.15})
            {
                const V Bounce=(Tangent-N*(Restitution*(N|Velocity)))*.81;
                V From=P+N*.012,Travel=Bounce;
                FHitResult Stop;
                if(!CastArc(World,Query,From,Travel,.56,Stop) || FMath::Abs(Stop.ImpactNormal.Z)>=.72 ||
                    V::DistSquared(From,P)<.36) continue;
                const FBladeSeat Candidate=Seat(World,Query,Stop,Travel,Length);
                const V Grip=From-Candidate.Axis*(Length-Bite);
                const V Along=Candidate.Axis.GetSafeNormal2D();
                V Stand;
                if(Candidate.Cost+Penalty>=Cost || !FindPickup(World,Query,Route,Grip,Along,Stand)) continue;
                // A skip can send the hilt behind a rib of calcite. Prefer
                // one he can pull straight back, with space to step away.
                const double Approach=(Grip-Stand).GetSafeNormal2D()|Along;
                const double Score=Candidate.Cost+Penalty+FMath::Max(0.,.67-Approach);
                if(Score>=Cost) continue;
                Cost=Score;
                Best=Bounce;
                if(Cost<.14) break;
            }
        }
        if(Best.IsZero()) return -1.;
        P+=N*.012;
        Velocity=Best;
        return Cost;
    }

    // Cracks have a separate dark core and a chipped edge. Project the
    // centreline back onto the actual struck face at each change in direction.
    // Stop a split at an edge instead of painting across the space beyond.
    UGroundsMesh* BreakStone(AActor* Owner,const FHitResult& Hit,V Axis,const FCollisionQueryParams& Query)
    {
        const V P=Hit.ImpactPoint/WorldScale,N=Hit.ImpactNormal;
        const auto* Face=Hit.GetComponent();
        const bool Cave=Face && Face->ComponentHasTag(TEXT("HollowRock"));
        auto Sample=[&](V Point,V& Out)
        {
            FHitResult H;
            if(!Owner->GetWorld()->LineTraceSingleByChannel(H,(Point+N*.18)*WorldScale,
                (Point-N*.18)*WorldScale,ECC_Pawn,Query) || (N|H.ImpactNormal)<.53) return false;
            if(H.GetComponent()!=Face && !(Cave && H.GetComponent() &&
                H.GetComponent()->ComponentHasTag(TEXT("HollowRock")))) return false;
            Out=H.ImpactPoint/WorldScale+H.ImpactNormal*.003;
            return true;
        };
        Masonry::Batch Mesh;
        Mesh.Reserve(1600,530);
        // Tiny slivers still need a unit normal. Compute in centimetres.
        auto Chip=[&](V A,V B,V C,FColor Tint)
        {
            const V Normal=(((B-A)*WorldScale)^((C-A)*WorldScale)).GetSafeNormal();
            if(Normal.IsZero()) return;
            const int I=Mesh.Push(A,Normal,Tint,8);
            Mesh.Push(B,Normal,Tint,8);
            Mesh.Push(C,Normal,Tint,8);
            Mesh.Indices.Append({I,I+2,I+1});
        };
        const FColor Depth(11,10,10),Shadow(34,32,32),Fresh(155,146,133),Rock(95,90,84);
        FRandomStream Rand(GetTypeHash(FIntVector(FMath::RoundToInt(P.X*10.),
            FMath::RoundToInt(P.Y*10.),FMath::RoundToInt(P.Z*10.))));
        V U=V::VectorPlaneProject(Axis,N).GetSafeNormal();
        if(U.IsZero()) U=(N^(FMath::Abs(N.Z)<.9?V::UpVector:V::RightVector)).GetSafeNormal();
        const V W=N^U;
        const V Core=P+N*.004;
        // A narrow blade socket with coarse, raised wedges around its rim.
        V Rim[15],Lip[15];
        for(int I=0;I<15;++I)
        {
            const double T=I*(UE_DOUBLE_TWO_PI/15.);
            const V Offset=(U*(.099*FMath::Cos(T))+W*(.043*FMath::Sin(T)))*Rand.FRandRange(.66f,1.3f);
            if(!Sample(P+Offset,Rim[I])) Rim[I]=Core+Offset*.47;
            Lip[I]=Rim[I]+Offset*Rand.FRandRange(.21f,.67f)+N*Rand.FRandRange(.003f,.019f);
        }
        for(int I=0;I<15;++I)
        {
            const int J=(I+1)%15;
            Chip(Core,Rim[I],Rim[J],Depth);
            Chip(Rim[I],Lip[I],Rim[J],Shadow);
            Chip(Rim[J],Lip[I],Lip[J],I%3?Rock:Fresh);
            const V Corner=Core+(Lip[I]-Core)*1.32-N*.05;
            Chip(Lip[I],Corner,Lip[J],Rock);
        }
        auto Split=[&](V Start,V Dir,int Count,double Width,bool Main)
        {
            V Here=Start;
            V Edge=(N^Dir)*Width;
            for(int I=0;I<Count;++I)
            {
                const double Step=Rand.FRandRange(.028f,.074f);
                const V NextDir=Dir.RotateAngleAxis(Rand.FRandRange(-33.f,33.f),N);
                V Next;
                if(!Sample(Here+NextDir*Step,Next) || V::Dist(Next,Here)>Step*1.55) break;
                const V Tip=(N^NextDir)*(Width*(Count-I-1)/Count*Rand.FRandRange(.55f,1.28f));
                Chip(Here-Edge,Next-Tip,Here+Edge,Depth);
                Chip(Here+Edge,Next-Tip,Next+Tip,Depth);
                const V Flake=Here+Edge*1.63+N*(Edge.Size()*.34);
                Chip(Here+Edge,Next+Tip,Flake,I%3?Rock:Fresh);
                Chip(Here-Edge*1.53,Next-Tip,Here-Edge,Shadow);
                if(Main && I>0 && I<Count-2 && Rand.FRand()<.42f)
                {
                    const V Spur=NextDir.RotateAngleAxis(Rand.FRandRange(34.f,73.f)*(I%2?1.:-1.),N);
                    V End;
                    if(Sample(Next+Spur*.095,End) && V::Dist(Next,End)<.13)
                    {
                        const V Half=(N^Spur)*.004;
                        Chip(Next-Half,End,Next+Half,Shadow);
                    }
                }
                Here=Next;
                Edge=Tip;
            }
        };
        for(int I=0;I<7;++I)
        {
            const V Dir=U.RotateAngleAxis(I*51.+Rand.FRandRange(-19.f,19.f),N);
            const bool Main=I==0 || I==3 || I==5;
            Split(Core,Dir,Main?Rand.RandRange(10,14):Rand.RandRange(4,8),Main?.014:.007,Main);
        }
        auto* Stone=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_Moor.M_Moor"));
        return Mesh.Submit(Owner,Stone,false,false,false,false,4200.f,TEXT("RegentFracture"));
    }
}

void URegentVigil::ThrowSword(FVector Target)
{
    BladeGrip=Blade->GetComponentLocation()/WorldScale;
    BladeTip=BladeGrip-Blade->GetUpVector()*(1.65*Scale);
    const auto* Player=Cast<AWalker>(GetWorld()->GetFirstPlayerController()->GetPawn());
    const double Height=Player?2.*Player->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()/WorldScale:1.76;
    const V Across=V::UpVector^(Target-BladeTip).GetSafeNormal2D();
    // Commit once at release. Predict a fraction of a lateral step, so
    // changing direction or ducking under the blade can still beat him.
    const double T=V::Dist2D(BladeTip,Target)/CastSpeed;
    const double Lead=Player?FMath::Clamp((Player->GetVelocity()|Across)/WorldScale*T*.37,-.52,.52):0.;
    const V ChestAt=Target+Across*Lead+V::UpVector*(FMath::Min(1.55,.88*Height)+.5*Drop*T*T);
    const V Pointing=-Blade->GetUpVector();
    FCollisionQueryParams Query(SCENE_QUERY_STAT(RegentSight),false,Player);
    Query.AddIgnoredComponent(Blocker.Get());
    // Sight along the raised sword through the top of the real capsule.
    // A direct line can reach the far wall on a short throw. On a long
    // one, keep the same release and favour a viable skip over a low stab.
    double Best=DBL_MAX;
    const double Radius=Player?Player->GetCapsuleComponent()->GetScaledCapsuleRadius()/WorldScale:.35;
    const double Level=FMath::Clamp(BladeTip.Z-ChestAt.Z,-.52,.14);
    for(FVector2D Offset:{FVector2D(0.,Level),FVector2D(0.,.164),FVector2D(.135,.14),FVector2D(-.135,.14),
        FVector2D(0.,0.),FVector2D(.24,.078),FVector2D(-.24,.078),FVector2D(.31,-.17),
        FVector2D(-.31,-.17),FVector2D(0.,-.26),FVector2D(.29,.045),FVector2D(-.29,.045),
        FVector2D(.21,Level),FVector2D(-.21,Level)})
    {
        // The rock beyond the player may favour one edge of the target.
        // Never use that to add further lead to a deliberate sidestep.
        if(FMath::Abs(Lead)>.02 && Lead*Offset.X>0.) continue;
        V Aim=ChestAt+Across*Offset.X+V::UpVector*Offset.Y-BladeTip;
        // The near bank drops away beneath the seat. A short downhill
        // throw needs a slightly steeper line than one across level water.
        Aim.Z=FMath::Clamp(Aim.Z,-Aim.Size2D()*.292,Aim.Size2D()*.12);
        // No turn through his hands if the player runs past his shoulder.
        const V Desired=Aim.GetSafeNormal();
        const double Cos=FMath::Clamp(Pointing|Desired,-1.,1.);
        const double Correction=Cos>.35?FMath::Min(1.,.30/FMath::Max(.001,FMath::Acos(Cos))):0.;
        const V Line=FQuat::Slerp(FQuat::Identity,FQuat::FindBetweenNormals(Pointing,Desired),Correction).RotateVector(Pointing);
        V P=BladeTip,Velocity=Line*CastSpeed;
        FHitResult H;
        // Penalize a miss when several shoulder lines clamp to the same
        // pitch. Test against the predicted body, never its later position.
        const double Travel=T/FMath::Max(.8,Line.Size2D());
        const V Relative=BladeTip+Velocity*Travel-V::UpVector*(.5*Drop*Travel*Travel)-Target-Across*Lead;
        const double DZ=Relative.Z-FMath::Clamp(Relative.Z,Radius,Height-Radius);
        const bool OnBody=Relative.SizeSquared2D()+DZ*DZ<=FMath::Square(Radius+.025);
        const double Bias=(OnBody?0.:3.)+Offset.Size()*.35+1.7*FMath::Abs(Line.Z)+.92*V::Dist(Pointing,Line);
        if(Bias>=Best) continue;
        double Rank=4.;
        if(CastArc(GetWorld(),Query,P,Velocity,.8,H) && V::Dist2D(P,BladeTip)>T*CastSpeed-.3)
        {
            const double Slope=FMath::Abs(H.ImpactNormal.Z);
            if(Slope<.72)
            {
                const FBladeSeat LandingSeat=Seat(GetWorld(),Query,H,Velocity,1.65*Scale);
                Rank=Slope*.58+LandingSeat.Cost;
                if(Rank+Bias>=Best) continue;
                V Stand;
                const V Grip=P-LandingSeat.Axis*(1.65*Scale-Bite);
                if(!FindPickup(GetWorld(),Query,Route,Grip,LandingSeat.Axis.GetSafeNormal2D(),Stand))
                    Rank+=1.63;
            }
            else
            {
                const double Cost=Skim(GetWorld(),Query,Route,H,P,Velocity,1.65*Scale);
                Rank=Cost>=0.?.71+Cost:2.2+Slope;
            }
        }
        Rank+=Bias;
        if(Rank<Best)
        {
            Best=Rank;
            SwordVelocity=Line*CastSpeed;
        }
        if(Best<.14) break;
    }
    FlightAge=0.;
    Armed=false;
    FlyingSword=true;
    Skimmed=false;
    EmbedNormal=V::ZeroVector;
    Play(ECue::Right,1.2f,1.18f);
    if(Review) UE_LOG(LogTemp,Display,TEXT("REGENT_RELEASE tip=%s speed=%.2f pitch=%.2f target=%s"),
        *BladeTip.ToString(),SwordVelocity.Size(),SwordVelocity.Rotation().Pitch,*Target.ToString());
}

void URegentVigil::FlySword(AWalker* Walker,double Dt)
{
    if(!FlyingSword || Dt<=0.) return;
    FCollisionQueryParams Query(SCENE_QUERY_STAT(RegentPoint),false,Walker);
    // The cave shell shares the knight's owner. Exclude only the combatants.
    Query.AddIgnoredComponent(Blocker.Get());
    const V Old=BladeTip;
    FHitResult Hit;
    // Test the held blade separately when winding up beside a rock.
    const bool Blocked=FlightAge==0. && GetWorld()->LineTraceSingleByChannel(Hit,
        BladeGrip*WorldScale,Old*WorldScale,ECC_Pawn,Query);
    bool Struck=Blocked || CastArc(GetWorld(),Query,BladeTip,SwordVelocity,Dt,Hit);
    if(Struck && !Blocked && !Skimmed && Skim(GetWorld(),Query,Route,Hit,BladeTip,SwordVelocity,1.65*Scale)>=0.)
    {
        Skimmed=true;
        if(auto* Sound=Sounds[int(ECue::Steel)].Get())
            UGameplayStatics::PlaySoundAtLocation(this,Sound,Hit.ImpactPoint,.61f,1.48f,0.f,Falloff);
        // Sweep the remaining fraction of this frame along the new line.
        const double Left=Dt*(1.-Hit.Time);
        Struck=CastArc(GetWorld(),Query,BladeTip,SwordVelocity,Left,Hit);
    }
    FlightAge+=Dt;
    V Direction=SwordVelocity.GetSafeNormal();
    if(Skimmed && !Struck)
    {
        // The point turns first. Keep the trailing grip above the bank
        // until the whole sword has cleared the point of contact.
        FHitResult Ground;
        if(GetWorld()->LineTraceSingleByChannel(Ground,BladeTip*WorldScale,
            (BladeTip-Direction*(1.94*Scale))*WorldScale,ECC_Pawn,Query))
            Direction=(V::VectorPlaneProject(Direction,Ground.ImpactNormal)-Ground.ImpactNormal*.07).GetSafeNormal();
    }
    if(Struck)
    {
        const V At=Hit.ImpactPoint/WorldScale;
        EmbedNormal=Hit.ImpactNormal;
        Direction=Seat(GetWorld(),Query,Hit,SwordVelocity,1.65*Scale).Axis;
        BladeTip=At+Direction*Bite;
        FlyingSword=false;
        SwordVelocity=V::ZeroVector;
        if(auto* Scar=BreakStone(GetOwner(),Hit,Blade->GetRightVector(),Query))
        {
            if(Scars.Num()>=6)
            {
                if(Scars[0].IsValid()) Scars[0]->DestroyComponent();
                Scars.RemoveAt(0);
            }
            Scars.Add(Scar);
        }
        for(auto Cue:{ECue::Stone,ECue::Steel})
            if(auto* Sound=Sounds[int(Cue)].Get())
                UGameplayStatics::PlaySoundAtLocation(this,Sound,Hit.ImpactPoint,1.23f,
                    Cue==ECue::Stone?.65f:.91f,0.f,Falloff);
    }
    if(Walker)
    {
        const double Water=Hollows::PoolLevel(BladeTip);
        if(Water>0. && Old.Z>Water && BladeTip.Z<=Water)
            Walker->StirPool(FMath::Lerp(Old,BladeTip,(Old.Z-Water)/(Old.Z-BladeTip.Z)),Direction*15.);
    }
    BladeGrip=BladeTip-Direction*(1.65*Scale);
    const auto Twist=FQuat::FindBetweenNormals(-Blade->GetUpVector(),Direction);
    Blade->SetWorldLocationAndRotation(BladeGrip*WorldScale,Twist*Blade->GetComponentQuat());
    if(Struck) EmbeddedSteel=Blade->GetComponentQuat();
    if(Review && Struck)
    {
        FVector Stand=V::ZeroVector;
        const bool Reachable=PickupSpot(Stand);
        UE_LOG(LogTemp,Display,TEXT("REGENT_EMBED time=%.3f point=%s normal=%s grip=%s reachable=%d stand=%s scars=%d skim=%d"),
            FlightAge,*(Hit.ImpactPoint/WorldScale).ToString(),*Hit.ImpactNormal.ToString(),
            *BladeGrip.ToString(),Reachable,*Stand.ToString(),Scars.Num(),Skimmed);
    }
}

bool URegentVigil::PickupSpot(FVector& Stand,int Skip) const
{
    if(FlyingSword || Armed) return false;
    V Along=(BladeTip-BladeGrip).GetSafeNormal2D();
    if(Along.IsZero()) Along=(BladeGrip-Feet).GetSafeNormal2D();
    FCollisionQueryParams Q(SCENE_QUERY_STAT(RegentReach),false,GetWorld()->GetFirstPlayerController()->GetPawn());
    Q.AddIgnoredComponent(Blocker.Get());
    return FindPickup(GetWorld(),Q,Route,BladeGrip,Along,Stand,Skip);
}
