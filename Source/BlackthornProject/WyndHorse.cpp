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
#include "Math/RotationMatrix.h"

namespace
{
    using Survey::WorldScale;
    // Leave both rows of doors and the turn below the gallery open.
    constexpr double Bottom=-10.,Top=24.,TurnRadius=.97;
    constexpr int32 SideSamples=18;
    constexpr double AlongSpacing=.04,AcrossSpacing=.08;
    constexpr double Notice=10.,Lose=15.,StandOff=2.95;

    double Centre(double S)
    {
        // Keep both straight tracks at least 87 cm off the centreline.
        // A 35 cm player capsule can pass the 31 cm barrel on either side.
        return .055*Survey::Fade(-3.,2.,S)+.04*FMath::Sin(.83*S);
    }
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
    // The optional cast study already uses the full width of the landing.
    if(FParse::Param(FCommandLine::Get(),TEXT("ValeCast"))) return;
    const auto& Streets=Survey::Streets();
    const int32 I=Streets.IndexOfByPredicate([](const Survey::FStreet& S)
    {
        return S.Type==Survey::Main && S.A.Equals(FVector(-61.,-191.,40.),.01);
    });
    if(!ensure(I>0 && I+1<Streets.Num() && Streets[I-1].B==Streets[I].A && Streets[I+1].A==Streets[I].B))
        return;
    auto* Bay=World->SpawnActor<AWyndHorse>();
    if(!Bay) return;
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
    Bay->SetActorLocation(Bay->Street(Bay->Along,Centre(Bay->Along)-TurnRadius)*WorldScale);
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
    if(Saddle && (FMath::Abs(D|Across)>1.43 || (D|UpStreet)<Bottom-2. ||
        (D|UpStreet)>Top+2. || FMath::Abs(Point.Z-Grade(D|UpStreet))>1.))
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
        UE_LOG(LogTemp,Error,TEXT("BLACKTHORN_MISSING High Wynd bay or gait bank"));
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
        UE_LOG(LogTemp,Error,TEXT("BLACKTHORN_MISSING High Wynd hoof chains or riding gaits"));
        SetActorTickEnabled(false);
        return false;
    }
    Mane=UBayManeComponent::Attach(Mesh);
    if(!Mane) UE_LOG(LogTemp,Error,TEXT("BLACKTHORN_MISSING High Wynd mane"));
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
    Saddle.Reset();
    RunWeight=CanterWeight=Extension=Air=JumpPhase=ArcPitch=YawRate=0.;
    LandingAge=1.;
    RightLead=InFlight=false;
    Speed=Turn=Rest=Lost=Sense=Approach=0.;
    Bend=Weight=Drive=Lean=Compression=0.;
    Following=Waiting=Backing=false;
    Along=FMath::Clamp(Along,2.,Length-2.);
    Goal=Direction>0.?Length-1.8:1.8;
}

void AWyndHorse::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    auto* PC=Cast<ARoamController>(GetWorld()->GetFirstPlayerController());
    if(!PC || !PC->GetPawn()) return;
    const FVector Player=PC->GetPawn()->GetActorLocation()/WorldScale;
    if(Saddle)
    {
        if(PC->Riding() || FVector::DistSquared(Player,Saddle->GetLocation())<=FMath::Square(104.))
        {
            const double Dt=FMath::Clamp(double(DeltaSeconds),0.,.1);
            if(Dt>0.) RidePose(*PC,Dt);
            return;
        }
        // The unattended horse returns to the Wynd only out of sight.
        Release();
        SetActorLocation(Street(Along,Centre(Along)+TurnRadius*Direction)*WorldScale);
    }
    const double Range=FVector::DistSquared(Player,Base+UpStreet*6.);
    // Start loading before the first sightline up the steps. No skeleton
    // updates or wind simulation run at the bridge or across the valley.
    if(Range>FMath::Square(Steps || Loading?104.:82.))
    {
        Release();
        SetActorTickInterval(.25f);
        return;
    }
    SetActorTickInterval(0.f);
    if(!Ready() || DeltaSeconds<=0.f) return;
    PC->StreetHorse=this;
    const double Dt=FMath::Min(.1,double(DeltaSeconds));
    Move(*PC,Player,Dt);
    Pose(Player,Dt);
}

void AWyndHorse::Move(const ARoamController& PC,FVector Player,double Dt)
{
    const FVector Here=GetActorLocation()/WorldScale;
    const double Distance=FVector::Dist2D(Player,Here);
    const double S=(Player-Base)|UpStreet;
    const bool Outside=PC.Room()==EOrraRoom::Outside;
    Sense-=Dt;
    if(Sense<=0.)
    {
        // Sight has a short memory so walking past a post cannot repeatedly
        // start and stop a stride. Never pursue through walls or into a room.
        Sense=.16;
        const bool Seen=Outside && Distance<=(Following?Lose:Notice) &&
            FMath::Abs((Player-Base)|Across)<3.85 && FMath::Abs(Player.Z-Grade(S)-.96)<1.65 &&
            !GetWorld()->LineTraceTestByChannel((Here+FVector(0.,0.,1.82))*WorldScale,
                (Player+FVector(0.,0.,.46))*WorldScale,ECC_Visibility,
                FCollisionQueryParams(SCENE_QUERY_STAT(WyndHorseSight),false,PC.GetPawn()));
        if(Seen)
        {
            Following=true;
            Rest=0.;
            Lost=0.;
        }
        else if(Following)
        {
            Lost+=Sense;
            if(!Outside || Distance>Lose || Lost>=1.12)
            {
                Following=Waiting=false;
                Rest=Choice.FRandRange(1.3f,2.8f);
            }
        }
    }

    if(Following && Lost==0.)
    {
        const double Gap=S-Along;
        // Separate stopping and restarting distances prevent shuffling when
        // the player looks around or takes a single step along the landing.
        Waiting=FMath::Abs(Gap)<(Waiting?3.8:StandOff+.06);
        Goal=Waiting?Along:FMath::Clamp(S-FMath::Sign(Gap)*StandOff,Bottom,Top);
    }
    else if(!Following && Rest>0.)
    {
        Rest-=Dt;
        if(Rest<=0.)
        {
            Goal=Along>Length*.5?Choice.FRandRange(1.65f,4.3f):Length-Choice.FRandRange(1.65f,4.3f);
            Amble=Choice.FRandRange(.77f,.96f);
        }
    }

    const double Left=FMath::Abs(Goal-Along);
    // Remember an approaching runner through brief braking on the steps.
    // Let them pass before crossing, even from behind the horse.
    const bool Reverse=Turn==0. && Left>.08 && Direction*(Goal-Along)<0.;
    const double Closing=FMath::Sign(Along-S)*(PC.GetPawn()->GetVelocity()|UpStreet)/WorldScale;
    Approach=Closing<-.3?0.:FMath::Max(Closing,Approach-4.*Dt);
    const bool Crossing=Outside && FMath::Abs((Player-Base)|Across)<3.5 &&
        (Distance<2.6 || (Approach>.3 && FMath::Abs(S-Along)<2.5+Approach*4.8));
    const bool Stopped=Rest>0. || (Reverse && Crossing) || (Following && (Waiting || Lost>0.));
    if(!Stopped && Reverse)
        Turn=UE_DOUBLE_SMALL_NUMBER;

    // If someone rounds the corner after a turn starts, take the shorter
    // way out of their lane. Back along the arc with shorter steps.
    if(Turn>0. && Turn<UE_DOUBLE_HALF_PI && Crossing) Backing=true;
    double Target=Following?1.18:Amble;
    if(Turn>0.) Target=Crossing?1.15:.85;
    else Target=FMath::Min(Target,Left*2.4);
    if(Along<0. || Along>Length) Target*=.85;
    // Do not pause broadside in the middle of the street when the player
    // comes into range halfway around a bend. Finish clearing the lane.
    if(Stopped && Turn==0.) Target=0.;
    // Give way at the nose, but allow the horse to step clear when the
    // player approaches its flank in the middle of an existing turn.
    const bool InPath=Turn==0. || (!Backing && ((Player-Here)|GetActorForwardVector())>.35);
    if(InPath && Outside && Distance<2.5 && FMath::Abs(Here.Z+1.-Player.Z)<2.)
        Target*=Survey::Fade(1.94,2.5,Distance);
    const double Previous=Speed;
    Speed=FMath::FInterpConstantTo(Speed,Target,Dt,Target<Speed?2.35:1.38);
    if(InPath && Distance<1.92) Speed=0.;

    const double Was=Along;
    // The centre of mass slows slightly as each foreleg takes the load.
    const double Pulse=.037*FMath::Cos(4.*UE_DOUBLE_PI*Cycle-.43);
    double Step=Speed*Dt*(1.+Weight*Pulse);
    const double SenseOfTravel=Backing?-1.:1.;
    if(Turn>0.)
    {
        // Two offset tracks meet on a walking half circle. Keep the neck
        // leading the shoulders and finish the bend before changing tracks.
        const double Next=FMath::Clamp(Turn+SenseOfTravel*Step/TurnRadius,0.,UE_DOUBLE_PI);
        Along+=Direction*TurnRadius*(FMath::Sin(Next)-FMath::Sin(Turn));
        Step=FMath::Abs(Next-Turn)*TurnRadius;
        Turn=Next;
        if(Turn==0.) Backing=false;
        if(Turn>=UE_DOUBLE_PI)
        {
            Turn=0.;
            Direction=-Direction;
        }
    }
    else
    {
        if(!Stopped) Step=FMath::Min(Left,Step);
        Along+=Direction*Step;
        if(!Following && Rest<=0. && Left<.045 && Speed<.12)
            Rest=Choice.FRandRange(1.9f,4.2f);
    }
    const double Rise=Grade(Along)-Grade(Was);
    // Keep a four-beat walk at low speed. Shorten the reach on the
    // stairs and bends, then let the last feet finish as the body stops.
    const double Travel=FMath::Sqrt(Step*Step+Rise*Rise);
    const double StairFlight=Survey::Fade(-1.8,-.35,FMath::Max(-Along,Along-Length));
    Stride=FMath::Min(double(Steps->Stride),FMath::Lerp(.96+.42*Speed,1.01,StairFlight));
    if(Turn>0.) Stride=Backing?.72:.81;
    // At rest, allow a full cycle to gather a trailing foot plus the
    // final half-cycle from heel lift to its landing.
    if(Travel>0. && Still>0.)
    {
        bool Grounded=true;
        for(const auto& Foot:Feet) Grounded&=!Foot.Planned;
        if(Grounded) Cycle=0.; // push off with the right hind
    }
    Still=Travel>0.?0.:Still+Dt;
    const double Cadence=.82+.21*FMath::Max(0.,Drive);
    PhaseStep=Still<2.1?FMath::Max(Cadence*Dt,Travel/Stride):0.;
    Cycle=FMath::Fmod(Cycle+PhaseStep,1.);
    const double Blend=1.-FMath::Exp(-7.*Dt);
    Weight+=(Survey::Fade(.02,.74,Speed)-Weight)*Blend;
    Drive+=(FMath::Clamp((Speed-Previous)/Dt,-2.2,1.4)*SenseOfTravel-Drive)*Blend;
    Lean+=((Turn>0.?Speed*Speed/TurnRadius:0.)-Lean)*Blend;
    Idle=FMath::Fmod(Idle+Dt*30.,double(Steps->IdleFrames));
}

// Predict a point on the same two tracks as Move, including the straight
// beyond the turn. Ahead is distance along the ground plan in metres.
FTransform AWyndHorse::StreetFrame(double Ahead) const
{
    const double Theta=Turn>0.?FMath::Clamp(Turn+(Backing?-Ahead:Ahead)/TurnRadius,0.,UE_DOUBLE_PI):0.;
    const double Straight=Ahead-FMath::Abs(Theta-Turn)*TurnRadius;
    const double Heading=Direction*FMath::Cos(Theta);
    const double S=Along+Direction*TurnRadius*(FMath::Sin(Theta)-FMath::Sin(Turn))
        +Heading*(Backing?-Straight:Straight);
    FVector P=Street(S,Centre(S)+TurnRadius*Heading);
    // Span the grade transitions between the front and hind feet.
    const double Front=Grade(S+.72),Back=Grade(S-.72);
    P.Z=.5*(Front+Back)+.01;
    const FVector Up=(FVector::UpVector-UpStreet*((Front-Back)/1.44)).GetSafeNormal();
    const FVector Forward=Heading*UpStreet-Direction*FMath::Sin(Theta)*Across;
    return FTransform(FRotationMatrix::MakeFromZX(Up,Forward).ToQuat(),P);
}

void AWyndHorse::Pose(FVector Player,double Dt)
{
    const FTransform Frame=Saddle?Saddle.GetValue():StreetFrame(0.);
    SetActorLocationAndRotation(Frame.GetLocation()*WorldScale,Frame.GetRotation());

    auto& Bones=Mesh->BoneSpaceTransforms;
    auto Sample=[this,&Bones](int32 First,int32 Count,double Frame,int32 Index)
    {
        const int32 A=FMath::FloorToInt(Frame);
        FTransform Out;
        Out.Blend(Steps->Samples[(First+A%Count)*Bones.Num()+Index],
                  Steps->Samples[(First+(A+1)%Count)*Bones.Num()+Index],Frame-A);
        return Out;
    };
    for(int32 I=0;I<Bones.Num();++I)
    {
        const auto Stand=Sample(0,Steps->IdleFrames,Idle,I);
        const auto Walk=Sample(Steps->IdleFrames,Steps->WalkFrames,Cycle*Steps->WalkFrames,I);
        Bones[I].Blend(Stand,Walk,Weight);
    }
    if(Saddle)
    {
        BlendRide();
        CarryRider();
    }
    else
    {
        // Transfer weight to the supporting pair, sink just after each
        // contact, and let the withers lead the hips under braking. Keep
        // these small shifts in the pose so the player's lane stays clear.
        const double Beat=2.*UE_DOUBLE_PI*Cycle;
        const double Sway=-FMath::Cos(Beat-.75*UE_DOUBLE_PI)*Weight;
        const double Load=.5+.5*FMath::Cos(4.*Beat-1.15);
        const FQuat Tilt=FRotator(.75*Drive,0.,-2.6*Lean+.52*Sway).Quaternion();
        const FVector Pivot(0.,0.,1.25);
        const FVector Shift(-.009*Drive,.014*Sway-.025*Lean,-.011*Load*Weight-.006*FMath::Abs(Drive));
        Bones[0].AddToTranslation((Shift+Pivot-Tilt.RotateVector(Pivot))*WorldScale);
        Bones[0].SetRotation(Tilt*Bones[0].GetRotation());
        if(Neck!=INDEX_NONE)
        {
            const FVector To=Frame.InverseTransformPosition(Player);
            const double Yaw=FMath::Atan2(To.Y,To.X);
            double Look=Turn>0.?-.23:0.;
            if(Following && Lost==0. && FMath::Abs(Yaw)<2.3)
                Look+=FMath::Clamp(Yaw,-.39,.39)*(1.-Weight*.72);
            Bend+=(FMath::Clamp(Look,-.40,.40)-Bend)*(1.-FMath::Exp(-3.5*Dt));
            const double Nod=.85*FMath::Sin(2.*Beat-.6)*Weight+.6*Drive;
            Bones[Neck].SetRotation(FRotator(Nod,FMath::RadiansToDegrees(Bend),0.).Quaternion()*Bones[Neck].GetRotation());
        }
    }
    if(Air<1.) FitHooves(Frame,Dt);
    Mesh->MarkRefreshTransformDirty();
    Mesh->RefreshBoneTransforms();
}
