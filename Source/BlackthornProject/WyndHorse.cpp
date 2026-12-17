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
    constexpr double Bottom=-10.,Top=24.,Radius=.97,Grid=.04;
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
    Bay->SetActorLocation(Bay->Street(Bay->Along,Centre(Bay->Along)-Radius)*WorldScale);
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
    // Retain only a narrow height profile of the rendered stones. The
    // continuous player collision ramp would put hooves inside the risers.
    FWyndSurface Bed;
    const bool Read=Bed.Read(Models,Base+UpStreet*6.);
    Paving.SetNum(FMath::CeilToInt((Top-Bottom+6.)/Grid)+1);
    for(int32 I=0;I<Paving.Num();++I)
    {
        const FVector P=Street(Bottom-3.+Grid*I,0.);
        Paving[I]=Read?Bed.Height(P):P.Z;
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
            const int32 A=FMath::CeilToInt((S-Half-Bottom+3.)/Grid);
            const int32 B=FMath::FloorToInt((S+Half-Bottom+3.)/Grid);
            for(int32 I=FMath::Max(A,0);I<=B && I<Paving.Num();++I)
                Paving[I]=Base.Z+D.Z;
        }
    }
}

double AWyndHorse::Stone(double S) const
{
    const double I=FMath::Clamp((S-Bottom+3.)/Grid,0.,double(Paving.Num()-1));
    const int32 A=FMath::FloorToInt(I);
    return FMath::Lerp(Paving[A],Paving[FMath::Min(A+1,Paving.Num()-1)],I-A);
}

bool AWyndHorse::Ready()
{
    if(Steps) return true;
    static const FSoftObjectPath Take(TEXT("/Game/Figures/ValeHorse_Steps.ValeHorse_Steps"));
    if(!Loading) Loading=UAssetManager::GetStreamableManager().RequestAsyncLoad(Take);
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
    const FName Toes[]={TEXT("Hoof_F_L"),TEXT("Hoof_F_R"),TEXT("Hoof_H_L"),TEXT("Hoof_H_R")};
    for(int32 I=0;I<4;++I) Feet[I]={Mesh->GetBoneIndex(Toes[I]),0.};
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
    Speed=Turn=Rest=Lost=Sense=Approach=0.;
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
    const double Dt=FMath::Min(.1,double(DeltaSeconds));
    Move(*PC,Player,Dt);
    Pose(Player,Dt);
}

void AWyndHorse::Move(const ARoamController& PC,FVector Player,double Dt)
{
    const FVector Here=GetActorLocation()/WorldScale;
    const double Distance=FVector::Dist2D(Player,Here);
    const double S=(Player-Base)|UpStreet;
    const bool Outside=PC.Room()==EOrraRoom::Outside && !PC.UsingDoor();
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
    // way out of their lane. Back along the arc with the walk cycle reversed.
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
    Speed=FMath::FInterpConstantTo(Speed,Target,Dt,Target<Speed?2.35:1.38);
    if(InPath && Distance<1.92) Speed=0.;

    const double Was=Along;
    double Step=Speed*Dt;
    const double SenseOfTravel=Backing?-1.:1.;
    if(Turn>0.)
    {
        // Two offset tracks meet on a walking half circle. Keep the neck
        // leading the shoulders and finish the bend before changing tracks.
        const double Next=FMath::Clamp(Turn+SenseOfTravel*Step/Radius,0.,UE_DOUBLE_PI);
        Along+=Direction*Radius*(FMath::Sin(Next)-FMath::Sin(Turn));
        Step=FMath::Abs(Next-Turn)*Radius;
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
    Cycle=FMath::Fmod(1.+Cycle+SenseOfTravel*FMath::Sqrt(Step*Step+Rise*Rise)/Steps->Stride,1.);
    Idle=FMath::Fmod(Idle+Dt*30.,double(Steps->IdleFrames));
}

void AWyndHorse::Pose(FVector Player,double Dt)
{
    const double Side=Centre(Along)+Direction*Radius*FMath::Cos(Turn);
    FVector P=Street(Along,Side);
    // Span the grade transitions between the front and hind feet. Individual
    // steps move the lower legs, never the whole horse.
    const double Front=Grade(Along+.72),Back=Grade(Along-.72);
    P.Z=.5*(Front+Back)+.01;
    const FVector Up=(FVector::UpVector-UpStreet*((Front-Back)/1.44)).GetSafeNormal();
    const FVector Forward=Direction*(UpStreet*FMath::Cos(Turn)-Across*FMath::Sin(Turn));
    const FQuat Aim=FRotationMatrix::MakeFromZX(Up,Forward).ToQuat();
    SetActorLocationAndRotation(P*WorldScale,Aim);

    auto& Bones=Mesh->BoneSpaceTransforms;
    const double Weight=Survey::Fade(.015,.69,Speed);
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
    if(Neck!=INDEX_NONE)
    {
        const FVector To=Aim.UnrotateVector(Player-P);
        const double Yaw=FMath::Atan2(To.Y,To.X);
        double Look=Turn>0.?-.23:0.;
        if(Following && Lost==0. && FMath::Abs(Yaw)<2.3)
            Look+=FMath::Clamp(Yaw,-.39,.39)*(1.-Weight*.72);
        Bend+=(FMath::Clamp(Look,-.40,.40)-Bend)*(1.-FMath::Exp(-3.5*Dt));
        Bones[Neck].SetRotation(FQuat(FVector::UpVector,Bend)*Bones[Neck].GetRotation());
    }
    FitHooves(Dt);
    Mesh->MarkRefreshTransformDirty();
    Mesh->RefreshBoneTransforms();
}

void AWyndHorse::FitHooves(double Dt)
{
    const auto& Ref=Steps->Body->GetRefSkeleton();
    auto& Bones=Mesh->BoneSpaceTransforms;
    const auto& World=Mesh->GetComponentTransform();
    for(auto& Foot:Feet)
    {
        if(Foot.Toe==INDEX_NONE) continue;
        // Each hoof marker is at the toe on the ground plane at contact.
        FTransform Toe=Bones[Foot.Toe];
        for(int32 I=Ref.GetParentIndex(Foot.Toe);I!=INDEX_NONE;I=Ref.GetParentIndex(I))
            Toe*=Bones[I];
        const FVector Local=Toe.GetLocation();
        const FVector Point=World.TransformPosition(Local)/WorldScale;
        const double S=(Point-Base)|UpStreet;
        const double Sole=World.TransformPosition(FVector(Local.X,Local.Y,0.)).Z/WorldScale;
        const double Target=FMath::Clamp(Stone(S)-Sole,-.09,.09);
        // Ease over the nosing and release toward the authored swing.
        const double Support=1.-Survey::Fade(2.,10.,Local.Z);
        Foot.Lift+=((Target*Support+FMath::Max(0.,Target)*(1.-Support))-Foot.Lift)*(1.-FMath::Exp(-27.*Dt));
        FVector Adjustment=World.InverseTransformVectorNoScale(FVector::UpVector)*(Foot.Lift*WorldScale);
        // Distribute the small height correction over the four leg joints.
        int32 Joint=Foot.Toe;
        for(int32 J=0;J<4;++J)
        {
            Joint=Ref.GetParentIndex(Joint);
            FQuat Parent=FQuat::Identity;
            for(int32 I=Ref.GetParentIndex(Joint);I!=INDEX_NONE;I=Ref.GetParentIndex(I))
                Parent=Bones[I].GetRotation()*Parent;
            Bones[Joint].AddToTranslation(Parent.UnrotateVector(Adjustment*.25));
        }
    }
}
