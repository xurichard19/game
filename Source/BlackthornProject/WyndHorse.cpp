#include "WyndHorse.h"
#include "BayManeComponent.h"
#include "Explorer.h"
#include "FigureFooting.h"
#include "FigureSteps.h"
#include "Survey.h"
#include "Components/BoxComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/AssetManager.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StreamableManager.h"
#include "Engine/World.h"

namespace
{
    using Survey::WorldScale;
    // Cache the detailed tread heights only along the High Wynd stairs.
    constexpr double Bottom=-10.,Top=24.,Range=6.5;
    constexpr int32 SideSamples=18;
    constexpr double AlongSpacing=.04,AcrossSpacing=.08;
}

AWyndHorse::AWyndHorse()
{
    PrimaryActorTick.bCanEverTick=true;
    Mesh=CreateDefaultSubobject<UPoseableMeshComponent>(TEXT("Bay"));
    SetRootComponent(Mesh);
    Mesh->SetMobility(EComponentMobility::Movable);
    Mesh->SetCanEverAffectNavigation(false);
    Mesh->SetGenerateOverlapEvents(false);
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Mesh->SetCastContactShadow(true);
    Mesh->SetBoundsScale(1.2f);
    Mesh->SetCullDistance(5600.f);
    SetActorEnableCollision(false);
    auto Block=[this](FName Name,FVector At,FVector Extent)
    {
        auto* Box=CreateDefaultSubobject<UBoxComponent>(Name);
        Box->SetupAttachment(Mesh);
        Box->SetRelativeLocation(At*WorldScale);
        Box->InitBoxExtent(Extent*WorldScale);
        Box->SetCollisionResponseToAllChannels(ECR_Ignore);
        Box->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
        Box->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        Box->SetCanEverAffectNavigation(false);
        Box->SetGenerateOverlapEvents(false);
        Box->CanCharacterStepUpOn=ECB_No;
    };
    Block(TEXT("Barrel"),FVector(0.,0.,.94),FVector(.80,.31,.66));
    Block(TEXT("Breast"),FVector(1.,0.,1.55),FVector(.30,.16,.32));
}

void AWyndHorse::Place(UWorld* World,const TMap<FName,TArray<FTransform>>& Models)
{
    // The studio and walk-up previews supply their own copy of the bay.
    const TCHAR* Args=FCommandLine::Get();
    if(FParse::Param(Args,TEXT("ValeCast")) || FParse::Param(Args,TEXT("ValeHorse")) ||
        (FParse::Param(Args,TEXT("ValeHorseCheck")) && !FParse::Param(Args,TEXT("HorseWynd")) &&
         !FParse::Param(Args,TEXT("HorseRide")))) return;
    auto* Bay=World->SpawnActor<AWyndHorse>();
    if(!Bay) return;
    FVector Start=Survey::MarketSpawn()/WorldScale+FVector(1.91,1.86,-1.);
    Start.Z=Bay->RidingFloor(Start);
    Bay->SetHome(Start,-94.);
    if(auto* PC=Cast<ARoamController>(World->GetFirstPlayerController())) PC->StreetHorse=Bay;

    // The Wynd's extra tread samples are a local refinement. The bay
    // can spawn and walk on normal collision even without that street.
    const auto& Streets=Survey::Streets();
    const int32 I=Streets.IndexOfByPredicate([](const Survey::FStreet& S)
    {
        return S.Type==Survey::Main && S.A.Equals(FVector(-61.,-191.,40.),.01);
    });
    if(I<=0 || I+1>=Streets.Num() || Streets[I-1].B!=Streets[I].A || Streets[I+1].A!=Streets[I].B)
        return;
    Bay->Base=Streets[I].A;
    const FVector D=Streets[I].B-Bay->Base;
    Bay->UpStreet=D.GetSafeNormal2D();
    Bay->Across=FVector::UpVector^Bay->UpStreet;
    Bay->Length=D.Size2D();
    auto Slope=[](const Survey::FStreet& S){return (S.B.Z-S.A.Z)/FVector::Dist2D(S.A,S.B);};
    Bay->LowerGrade=Slope(Streets[I-1]);
    Bay->LandingGrade=Slope(Streets[I]);
    Bay->UpperGrade=Slope(Streets[I+1]);
    Bay->ReadStreet(Models);
}

double AWyndHorse::Grade(double S) const
{
    return Base.Z+FMath::Min(S,0.)*LowerGrade+FMath::Clamp(S,0.,Length)*LandingGrade
        +FMath::Max(0.,S-Length)*UpperGrade;
}

FVector AWyndHorse::Street(double S,double Side) const
{
    FVector P=Base+UpStreet*S+Across*Side;
    P.Z=Grade(S);
    return P;
}

void AWyndHorse::ReadStreet(const TMap<FName,TArray<FTransform>>& Models)
{
    // Sample the stones across both hoof tracks once. The continuous
    // player collision ramp would put hooves inside the risers.
    FWyndSurface Bed;
    const bool Read=Bed.Read(Models,Base+UpStreet*6.);
    const int32 Rows=FMath::CeilToInt((Top-Bottom+6.)/AlongSpacing)+1;
    Paving.SetNum(Rows*(2*SideSamples+1));
    for(int32 I=0;I<Rows;++I)
    for(int32 J=-SideSamples;J<=SideSamples;++J)
    {
        const FVector P=Street(Bottom-3.+AlongSpacing*I,AcrossSpacing*J);
        Paving[I+(J+SideSamples)*Rows]=Read?Bed.Height(P):P.Z;
    }
    // The downhill flight uses individual treads instead of seven-step panels.
    for(FName Key:{FName(TEXT("ValeTreadA")),FName(TEXT("ValeTreadB"))})
    {
        const auto* Treads=Models.Find(Key);
        if(!Treads) continue;
        for(const FTransform& T:*Treads)
        {
            const FVector D=T.GetLocation()/WorldScale-Base;
            const double S=D|UpStreet;
            if(S>0. || S<Bottom-4. || FMath::Abs(D|Across)>.5) continue;
            const double Half=.21*T.GetScale3D().X;
            const int32 A=FMath::CeilToInt((S-Half-Bottom+3.)/AlongSpacing);
            const int32 B=FMath::FloorToInt((S+Half-Bottom+3.)/AlongSpacing);
            for(int32 J=0;J<=2*SideSamples;++J)
            for(int32 I=FMath::Max(A,0);I<=B && I<Rows;++I)
                Paving[I+J*Rows]=Base.Z+D.Z;
        }
    }
}

double AWyndHorse::Stone(FVector Point) const
{
    const int32 Rows=Paving.Num()/(2*SideSamples+1);
    const FVector D=Point-Base;
    if(!Rows || FMath::Abs(D|Across)>1.43 || (D|UpStreet)<Bottom-2. ||
        (D|UpStreet)>Top+2. || FMath::Abs(Point.Z-Grade(D|UpStreet))>1.)
        return RidingFloor(Point);
    const double I=FMath::Clamp(((D|UpStreet)-Bottom+3.)/AlongSpacing,0.,double(Rows-1));
    const double J=FMath::Clamp((D|Across)/AcrossSpacing+SideSamples,0.,double(2*SideSamples));
    const int32 A=FMath::FloorToInt(I);
    const int32 B=FMath::FloorToInt(J);
    auto Sample=[&](int32 Column)
    {
        const float* Row=Paving.GetData()+Column*Rows;
        return FMath::Lerp(double(Row[A]),double(Row[FMath::Min(A+1,Rows-1)]),I-A);
    };
    return FMath::Lerp(Sample(B),Sample(FMath::Min(B+1,2*SideSamples)),J-B);
}

bool AWyndHorse::Ready()
{
    if(Steps) return true;
    static const FSoftObjectPath Take(TEXT("/Game/Figures/ValeHorse_Steps.ValeHorse_Steps"));
    if(!Loading)
    {
        const TArray<FSoftObjectPath> Bank={Take,
            FSoftObjectPath(TEXT("/Game/Figures/ValeHorse_Trot.ValeHorse_Trot")),
            FSoftObjectPath(TEXT("/Game/Figures/ValeHorse_CanterL.ValeHorse_CanterL")),
            FSoftObjectPath(TEXT("/Game/Figures/ValeHorse_CanterR.ValeHorse_CanterR"))};
        Loading=UAssetManager::GetStreamableManager().RequestAsyncLoad(Bank);
    }
    if(Loading && !Loading->HasLoadCompleted()) return false;
    Steps=Cast<UFigureSteps>(Take.ResolveObject());
    Loading.Reset();
    if(!Steps || !Steps->Body || Steps->IdleFrames<2 || Steps->WalkFrames<2 || Steps->Stride<=0.f ||
        Steps->Samples.Num()!=Steps->Body->GetRefSkeleton().GetNum()*(Steps->IdleFrames+Steps->WalkFrames+Steps->Carvings))
    {
        UE_LOG(LogTemp,Error,TEXT("BLACKTHORN_MISSING Greywater bay or gait bank"));
        SetActorTickEnabled(false);
        return false;
    }
    Mesh->SetSkinnedAssetAndUpdate(Steps->Body);
    Mesh->SetComponentTickEnabled(false);
    Neck=Mesh->GetBoneIndex(TEXT("neck"));
    Head=Mesh->GetBoneIndex(TEXT("head"));
    Barrel=Mesh->GetBoneIndex(TEXT("barrel"));
    if(Head==INDEX_NONE || Neck==INDEX_NONE || Barrel==INDEX_NONE || !BindHooves() || !ReadGaits())
    {
        UE_LOG(LogTemp,Error,TEXT("BLACKTHORN_MISSING Greywater hoof chains or riding gaits"));
        SetActorTickEnabled(false);
        return false;
    }
    Mane=UBayManeComponent::Attach(Mesh);
    if(!Mane) UE_LOG(LogTemp,Error,TEXT("BLACKTHORN_MISSING Greywater mane"));
    SetActorEnableCollision(true);
    return true;
}

void AWyndHorse::Release()
{
    Loading.Reset();
    if(!Steps) return;
    SetActorEnableCollision(false);
    if(Mane) Mane->DestroyComponent();
    Mane=nullptr;
    Mesh->EmptyOverrideMaterials();
    Mesh->SetSkinnedAssetAndUpdate(nullptr);
    Steps=nullptr;
    Trot.Empty();
    CanterL.Empty();
    CanterR.Empty();
    RunWeight=CanterWeight=Extension=Air=JumpPhase=ArcPitch=0.;
    LandingAge=1.;
    RightLead=InFlight=false;
    Bend=Weight=Drive=Lean=Compression=0.;
    for(auto& Foot:Feet) Foot.Placed=Foot.Planned=Foot.Swing=Foot.Loaded=false;
}

void AWyndHorse::SetHome(FVector Point,double Yaw)
{
    Home=Goal=Point;
    RideYaw=Yaw;
    YawRate=Speed=Sense=0.;
    Rest=3.8;
    Following=Backing=false;
    BodyFrame=FTransform(FRotator(GetActorRotation().Pitch,Yaw,0.),Point);
    SetActorLocationAndRotation(Point*WorldScale,BodyFrame.GetRotation());
}

void AWyndHorse::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    auto* PC=Cast<ARoamController>(GetWorld()->GetFirstPlayerController());
    if(!PC || !PC->GetPawn() || DeltaSeconds<=0.f) return;
    PC->StreetHorse=this;
    const FVector Player=PC->GetPawn()->GetActorLocation()/WorldScale;
    const bool Far=!PC->Riding() && FVector::DistSquared(Player,BodyFrame.GetLocation())>
        FMath::Square(Steps || Loading?104.:82.);
    // Keep wandering at four updates per second when the skin is unloaded.
    // The map and the returning player always see the same horse.
    SetActorTickInterval(Far?.25f:0.f);
    const double Dt=FMath::Min(Far?.35:.1,double(DeltaSeconds));
    const double Pace=PC->Riding()?0.:Wander(*PC,Player,Dt);
    if(Far || !Ready())
    {
        if(Far) Release();
        Speed=Pace;
        SetActorLocationAndRotation(BodyFrame.GetLocation()*WorldScale,BodyFrame.GetRotation());
        return;
    }
    RidePose(*PC,Dt,Pace);
}

// Choose short, walkable excursions around the last dismount. Check a
// prospective route only when choosing a destination, then sweep the body
// and nose as they move so a new obstacle can still stop the horse.
double AWyndHorse::Wander(const ARoamController& PC,FVector Player,double Dt)
{
    const FVector Here=BodyFrame.GetLocation();
    const FVector Up=FVector::UpVector;
    FCollisionQueryParams Query(SCENE_QUERY_STAT(BayWander),false,this);
    Query.AddIgnoredActor(PC.GetPawn());
    auto Floor=[&](FVector& At,double Rise)
    {
        FHitResult Hit;
        if(!GetWorld()->LineTraceSingleByChannel(Hit,(At+Up*(Rise+.06))*WorldScale,
                (At-Up*(Rise+.06))*WorldScale,ECC_Pawn,Query) || Hit.ImpactNormal.Z<.78) return false;
        const double Height=Hit.ImpactPoint.Z/WorldScale;
        if(FMath::Abs(Height-At.Z)>Rise) return false;
        At.Z=Height;
        return true;
    };
    auto Clear=[&](FVector From,FVector To,double Radius,double Half)
    {
        return !GetWorld()->SweepTestByChannel(From*WorldScale,To*WorldScale,FQuat::Identity,ECC_Pawn,
            FCollisionShape::MakeCapsule(Radius*WorldScale,Half*WorldScale),Query);
    };
    auto Route=[&](FVector End)
    {
        const double Distance=FVector::Dist2D(Here,End);
        if(Distance<.52 || FVector::DistSquared2D(Home,End)>Range*Range) return false;
        const int32 N=FMath::CeilToInt(Distance/.65);
        FVector Prev=Here;
        for(int32 I=1;I<=N;++I)
        {
            FVector Next=FMath::Lerp(Here,End,double(I)/N);
            Next.Z=Prev.Z;
            if(!Floor(Next,.39) || !Clear(Prev+Up*1.23,Next+Up*1.23,.52,.82)) return false;
            Prev=Next;
        }
        Goal=Prev;
        return true;
    };
    const bool Outside=PC.Room()==EOrraRoom::Outside && FMath::Abs(Here.Z+1.-Player.Z)<2.2;
    const double Distance=FVector::Dist2D(Here,Player);
    const bool Bridge=Survey::OnBridge(Home.X,Home.Y);
    // On both bridges keep to a single shoulder. Leave the deck centre
    // open to passers-by even while the horse turns to face back.
    auto Shoulder=[&](FVector P)
    {
        if(Bridge)
        {
            const double Mid=Home.X<0.?Survey::StartNorth:120.;
            const double Side=Home.X>=Mid?1.:-1.;
            P.X=Mid+Side*FMath::Clamp(FMath::Abs(Home.X-Mid),1.42,Home.X<0.?1.93:1.48);
        }
        return P;
    };
    Rest=FMath::Max(0.,Rest-Dt);
    Sense-=Dt;
    if(Rest<=0. && Sense<=0.)
    {
        Sense=.42;
        const bool Seen=Outside && Distance>(Following?3.15:5.65) && Distance<10. &&
            FVector::DistSquared2D(Player,Home)<8.4*8.4 &&
            !GetWorld()->LineTraceTestByChannel((Here+Up*1.75)*WorldScale,
                (Player+Up*.46)*WorldScale,ECC_Visibility,Query);
        if(Seen)
        {
            const FVector Approach=Player+(Here-Player).GetSafeNormal2D()*2.95;
            if(Route(Shoulder(Approach))) Following=true;
        }
        else if(Following)
        {
            Following=false;
            Goal=Here;
            Rest=1.6;
        }
        if(!Following && Rest<=0. && FVector::Dist2D(Goal,Here)<.15)
        {
            for(int32 I=0;I<9;++I)
            {
                const double Angle=I<3?RideYaw+Choice.FRandRange(-47.f,47.f):Choice.FRandRange(-180.f,180.f);
                FVector End=Here+FRotator(0.,Angle,0.).Vector()*Choice.FRandRange(2.8f,5.9f);
                if(Bridge)
                {
                    const double Sign=FMath::Abs(Here.Y-Home.Y)<1.?(GetActorForwardVector().Y>=0.?1.:-1.):
                        FMath::Sign(Home.Y-Here.Y);
                    End.Y=Home.Y+(I<5?Sign:-Sign)*Choice.FRandRange(3.6f,5.35f);
                }
                End=Shoulder(End);
                if(Outside && FVector::DistSquared2D(Player,FMath::ClosestPointOnSegment(Player,Here,End))<1.05*1.05)
                    continue;
                if(FVector::Dist2D(Here,End)>1.6 && Route(End)) break;
            }
            Amble=Choice.FRandRange(.54f,.78f);
            if(FVector::Dist2D(Goal,Here)<.15) Rest=1.8;
        }
    }

    const double Left=FVector::Dist2D(Here,Goal);
    if(Left<.12 && Rest<=0.)
    {
        Rest=Choice.FRandRange(1.9f,4.6f);
        Following=false;
        Goal=Here;
    }
    const double Delta=Rest>0.?0.:FMath::FindDeltaAngleDegrees(RideYaw,(Goal-Here).Rotation().Yaw);
    const double Desired=FMath::Clamp(Delta*2.1,-36.,36.);
    YawRate=FMath::FInterpConstantTo(YawRate,Desired,Dt,92.);
    const double Yaw=FRotator::NormalizeAxis(RideYaw+YawRate*Dt);
    const FVector Heading=FRotator(0.,Yaw,0.).Vector();
    const double BendSpeed=FMath::Lerp(1.,.56,Survey::Fade(6.,32.,FMath::Abs(YawRate)));
    const double Pace=(Following?.98:Amble)*BendSpeed*(1.-Survey::Fade(12.,71.,FMath::Abs(Delta)));
    const double Target=Rest>0.?0.:FMath::Min(Left*1.86,Pace);
    const double Walk=FMath::FInterpConstantTo(Speed,Target,Dt,Speed>Target?1.62:.91);
    if(Walk<.001 && FMath::Abs(YawRate)<.01) return 0.;
    FVector Next=Here+Heading*FMath::Min(Walk*Dt,Left);
    // The player can stand beside the saddle without being pushed into
    // a parapet. Let a departing horse walk away from that flank.
    const FVector Nearest=FMath::ClosestPointOnSegment(Player,Next-Heading*.81,Next+Heading*1.21);
    if(Outside && Distance<2.45 && FVector::Dist2D(Nearest,Player)<.97)
    {
        // Reconsider the route if the player is standing in the turn.
        // Retrying the exact same yaw every frame could pin the horse.
        Goal=Here;
        Following=false;
        Rest=1.3;
        YawRate=0.;
        return 0.;
    }
    if(!Floor(Next,.24) || FVector::DistSquared2D(Next,Home)>Range*Range ||
        !Clear(Next-Heading*.69+Up*1.1,Next+Heading*.71+Up*1.1,.41,.70) ||
        !Clear(Next+Up*1.52,Next+Heading*1.25+Up*1.52,.28,.42))
    {
        Goal=Here;
        Following=false;
        YawRate=0.;
        Rest=1.2;
        return 0.;
    }
    RideYaw=Yaw;
    const double GradeAhead=RidingFloor(Next+Heading*.68)-RidingFloor(Next-Heading*.68);
    const double Pitch=FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(GradeAhead,1.36)),-22.,22.);
    BodyFrame=FTransform(FRotator(FMath::Lerp(BodyFrame.Rotator().Pitch,Pitch,1.-FMath::Exp(-7.*Dt)),Yaw,0.),Next);
    return FVector::Dist2D(Here,Next)/Dt;
}

void AWyndHorse::Pose(double Dt)
{
    SetActorLocationAndRotation(BodyFrame.GetLocation()*WorldScale,BodyFrame.GetRotation());
    auto& Bones=Mesh->BoneSpaceTransforms;
    const auto Stand=Steps->Loop(0,Steps->IdleFrames,Idle,Bones.Num());
    const auto Walk=Steps->Loop(Steps->IdleFrames,Steps->WalkFrames,Cycle*Steps->WalkFrames,Bones.Num());
    for(int32 I=0;I<Bones.Num();++I)
        Bones[I].Blend(Stand[I],Walk[I],Weight);
    BlendRide();
    CarryRider();
    if(Air<1.) FitHooves(BodyFrame,Dt);
    Mesh->MarkRefreshTransformDirty();
    Mesh->RefreshBoneTransforms();
}
