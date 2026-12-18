#include "RegentVigil.h"
#include "Explorer.h"
#include "Hollows.h"
#include "WyndHorse.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/CapsuleComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/LocalPlayer.h"
#include "SceneView.h"
#include "ConvexVolume.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"

URegentVigil::URegentVigil()
{
    PrimaryComponentTick.bCanEverTick=true;
    // Read the finished player camera, including crouch, camera bob and look.
    PrimaryComponentTick.TickGroup=TG_PostUpdateWork;
}

bool URegentVigil::Load()
{
    auto* Mail=LoadObject<USkeletalMesh>(nullptr,TEXT("/Game/Figures/ValeRegent_Body.ValeRegent_Body"));
    auto* Sword=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Workshop/ValeRegentBlade.ValeRegentBlade"));
    if(!Mail || !Sword) return false;
    auto& Ref=Mail->GetRefSkeleton();
    bool Valid=true;
    auto Bone=[&](const TCHAR* Stem,const TCHAR* End=TEXT(""))
    {
        const FName Key(*(FString(Stem)+End));
        const int Id=Ref.FindBoneIndex(Key);
        if(Id==INDEX_NONE)
        {
            UE_LOG(LogTemp,Error,TEXT("REGENT missing joint %s"),*Key.ToString());
            Valid=false;
        }
        return Id;
    };
    Pelvis=Bone(TEXT("Pelvis")); Spine=Bone(TEXT("Spine")); Chest=Bone(TEXT("Chest"));
    Head=Bone(TEXT("Head")); Cape=Bone(TEXT("Cape")); Train=Bone(TEXT("Train"));
    for(int I=0;I<2;++I)
    {
        const TCHAR* S=I?TEXT(".L"):TEXT(".R");
        Limb[I]={Bone(TEXT("Arm"),S), Bone(TEXT("Elbow"),S), Bone(TEXT("Hand"),S), Bone(TEXT("Fingers"),S),
            Bone(TEXT("Thigh"),S), Bone(TEXT("Shin"),S), Bone(TEXT("Foot"),S),
            Bone(TEXT("Couter"),S), Bone(TEXT("Poleyn"),S), Bone(TEXT("Tasset"),S)};
    }
    if(!Valid) return false;
    Armour=NewObject<UPoseableMeshComponent>(GetOwner());
    Blade=NewObject<UStaticMeshComponent>(GetOwner());
    Armour->SetSkinnedAssetAndUpdate(Mail);
    Armour->SetBoundsScale(1.7f);
    Blade->SetStaticMesh(Sword);
    for(UPrimitiveComponent* Part: {static_cast<UPrimitiveComponent*>(Armour.Get()),static_cast<UPrimitiveComponent*>(Blade.Get())})
    {
        Part->SetupAttachment(GetOwner()->GetRootComponent());
        Part->SetRelativeScale3D(FVector(Scale));
        Part->SetMobility(EComponentMobility::Movable);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetGenerateOverlapEvents(false);
        Part->SetCanEverAffectNavigation(false);
        Part->SetCastContactShadow(true);
        Part->RegisterComponent();
        Part->SetComponentTickEnabled(false);
    }
    Blocker=NewObject<UCapsuleComponent>(GetOwner());
    Blocker->SetupAttachment(GetOwner()->GetRootComponent());
    Blocker->SetMobility(EComponentMobility::Movable);
    Blocker->InitCapsuleSize(50.f,109.f);
    Blocker->SetCollisionObjectType(ECC_WorldDynamic);
    Blocker->SetCollisionResponseToAllChannels(ECR_Ignore);
    Blocker->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
    Blocker->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    Blocker->SetGenerateOverlapEvents(false);
    Blocker->SetCanEverAffectNavigation(false);
    Blocker->CanCharacterStepUpOn=ECB_No;
    Blocker->RegisterComponent();
    Route.Self=Blocker;
    Base=Route.Home(GetWorld());
    for(const TCHAR* Name:{TEXT("Harness"),TEXT("Clasp"),TEXT("ImpactStoneB"),TEXT("ImpactMetalB"),
                           TEXT("SwishA"),TEXT("SwishB"),TEXT("Contact")})
        Sounds.Add(LoadObject<USoundBase>(nullptr,*FString::Printf(TEXT("/Game/Audio/Wynd%s.Wynd%s"),Name,Name)));
    Falloff=NewObject<USoundAttenuation>(this);
    Falloff->Attenuation.bSpatialize=true;
    Falloff->Attenuation.bAttenuate=true;
    Falloff->Attenuation.AttenuationShapeExtents=FVector(220.,0.,0.);
    Falloff->Attenuation.FalloffDistance=1720.f;
    Review=FParse::Param(FCommandLine::Get(),TEXT("RegentCheck"));
    if(Review) Tactics.Initialize(FParse::Param(FCommandLine::Get(),TEXT("RegentFists"))?585:110);
    else Tactics.GenerateNewSeed();
    UE_LOG(LogTemp,Display,TEXT("REGENT loaded %d joints at %s"),Ref.GetNum(),*Base.ToString());
    return true;
}

void URegentVigil::Play(ECue Cue,float Gain,float Pitch)
{
    if(auto* Take=Sounds[int(Cue)].Get())
    {
        FVector Source=Feet;
        Source.Z+=Cue==ECue::Step?.14:1.44;
        UGameplayStatics::PlaySoundAtLocation(this,Take,Source*Survey::WorldScale,Gain,Pitch,0.f,Falloff);
    }
}

void URegentVigil::Change(EAct Next)
{
    if(Review)
    {
        static const TCHAR* Names[]={TEXT("weep"),TEXT("rise"),TEXT("draw"),TEXT("run"),
            TEXT("cut"),TEXT("intercept"),TEXT("guard"),TEXT("return"),TEXT("plant"),TEXT("sit"),
            TEXT("circle"),TEXT("rush"),TEXT("hurl"),TEXT("retrieve"),TEXT("recover")};
        UE_LOG(LogTemp,Display,TEXT("REGENT %s time=%.3f previous=%.3f gaze=%.3f at %s"),
            Names[int(Next)],Clock,Age,Gaze,*Feet.ToString());
    }
    Age=Gaze=0.;
    Act=Next;
    if(Next!=EAct::Run) RunningIn=false;
    if(Act==EAct::Return) OnShelf=false;
    if(Act==EAct::Weep)
    {
        Feet=Base;
        Facing=Route.Yaw();
        Pace=Stride=Speed=Turn=YawSpeed=Away=0.;
        Sweeps=Chain=Openings=Recoils=Hooks=0;
        Boxing=IdleAmount=AimYaw=0.;
        FetchOnExit=FetchDue=false;
        NextTeep=KickSpeed=0.;
        LastBlow=-1.;
        Armed=true;
        FlyingSword=ThrowHit=ReturningSword=false;
        RecoilVelocity=FVector::ZeroVector;
        CircleSide=-1.;
        RushBlend=GuardBias=0.;
        PointNext=false;
        ArcHeight=NextGap=0.;
        Outside=false;
        LastInside=Base;
        Side=1.;
    }
    if(Act==EAct::Rise) Play(ECue::Mail,.38f,.73f);
}

bool URegentVigil::Watching(ARoamController* Player,const FVector& Walker) const
{
    if(Player->IsMapOpen() || Player->IsSettingsOpen() || Player->GetViewTarget()!=Player->GetPawn() ||
        !Hollows::InBlackMere(Walker)) return false;
    auto* Local=Player->GetLocalPlayer();
    FSceneViewProjectionData Data;
    FConvexVolume Frustum;
    const bool Projected=FApp::CanEverRender() && Local && Local->ViewportClient && Local->ViewportClient->Viewport &&
        Local->GetProjectionData(Local->ViewportClient->Viewport,Data);
    FRotator View=FRotator::ZeroRotator;
    double Width=0.;
    if(Projected) GetViewFrustumBounds(Frustum,Data.ComputeViewProjectionMatrix(),true);
    else
    {
        // The automated traversal uses a 16:9 camera with no viewport.
        if(!Review || FApp::CanEverRender() || !Player->PlayerCameraManager) return false;
        Player->GetPlayerViewPoint(Data.ViewOrigin,View);
        Width=FMath::Tan(FMath::DegreesToRadians(.5*Player->PlayerCameraManager->GetFOVAngle()));
    }
    // Test the seated helmet, chest and knees against the real viewport,
    // then trace to the visible part. The separate sword cannot wake him.
    FCollisionQueryParams Q(SCENE_QUERY_STAT(RegentGaze),false,Player->GetPawn());
    Q.AddIgnoredComponent(Blocker.Get());
    const FRotator Seat(0.,Route.Yaw(),0.);
    for(const FVector& At:{FVector(.12,0.,1.86),FVector(-.24,0.,1.39),
        FVector(.19,.34,.87),FVector(.19,-.34,.87)})
    {
        const FVector Spot=(Base+Seat.RotateVector(At))*Survey::WorldScale;
        if(Projected)
        {
            if(!Frustum.IntersectBox(Spot,FVector(21.,21.,23.))) continue;
        }
        else
        {
            const FVector D=View.UnrotateVector(Spot-Data.ViewOrigin);
            if(D.X<0. || FMath::Abs(D.Y)>Width*D.X+21. || FMath::Abs(D.Z)>Width*D.X*.5625+23.) continue;
        }
        if(!GetWorld()->LineTraceTestByChannel(Data.ViewOrigin,Spot,ECC_Visibility,Q)) return true;
    }
    return false;
}

void URegentVigil::Face(double Angle,double Rate,double Dt)
{
    // Brake into the new bearing instead of snapping from full turn to rest.
    const double Offset=FMath::UnwindDegrees(Angle-Facing);
    const double Brake=Rate*7.5;
    const double Desired=FMath::Sign(Offset)*FMath::Min(Rate,FMath::Sqrt(2.*Brake*FMath::Abs(Offset)));
    YawSpeed=FMath::FInterpConstantTo(YawSpeed,Desired,Dt,Brake);
    const double Delta=FMath::Clamp(YawSpeed*Dt,FMath::Min(0.,Offset),FMath::Max(0.,Offset));
    if(FMath::IsNearlyEqual(Delta,Offset)) YawSpeed=0.;
    Facing+=Delta;
    Turn=FMath::Lerp(Turn,FMath::Clamp(Delta/(Dt*135.),-1.,1.),1.-FMath::Exp(-11.*Dt));
    if(Act!=EAct::Cut && Act!=EAct::Circle)
        Stride+=FMath::Abs(Delta)/90.*(1.-Survey::Fade(.05,.28,Pace));
}

bool URegentVigil::CanReach(FVector Target) const
{
    // Start winding up on the final running stride. A stationary knight
    // still has to get within arm's length to throw a hook.
    const bool Advancing=Act==EAct::Run || (Act==EAct::Cut && AttackKind==EAttack::Hook && Connected);
    const double StepIn=Advancing && !Outside?FMath::Min(1.27,.125*Speed):0.;
    return FVector::DistSquared2D(Feet,Target)<=FMath::Square(Armed?Reach:HookReach+StepIn) && FMath::Abs(Feet.Z-Target.Z)<1.8
        && Route.Clear(GetWorld(),Feet,Target);
}

bool URegentVigil::PlanPickup()
{
    FetchLeg=0;
    FetchPath.Reset();
    PlanAgain=Clock+.45;
    // A footing may be isolated on the far side of a rib of limestone.
    // Test the route to the hilt as well as the clearance at the hilt.
    for(int I=0;I<8 && PickupSpot(Pickup,I);++I)
    {
        if(Route.PlanRecovery(GetWorld(),Feet,Pickup,FetchPath)) return true;
    }
    return false;
}

bool URegentVigil::GoForSword(bool Returning)
{
    if(Armed || FlyingSword) return false;
    FetchPath.Reset();
    if(Returning)
    {
        if(!PickupSpot(Pickup)) return false;
        PlanAgain=0.;
    }
    else if(!PlanPickup()) return false;
    ReturningSword=Returning;
    Change(EAct::Retrieve);
    return true;
}

void URegentVigil::RetrieveSword(FVector Target,double Dt)
{
    // Finish the trip even if the player doubles back. Allow a detour
    // round the pool, with a fallback for an obstructed ledge.
    const double Gap=FVector::Dist2D(Feet,Pickup);
    if(Age>(ReturningSword?85.:12.) ||
        (ReturningSword && (!Outside || FVector::Dist2D(Feet,Target)<Challenge)))
    {
        Change(ReturningSword && Outside?EAct::Return:EAct::Run);
        return;
    }
    const bool Near=Gap<.075 && FMath::Abs(Feet.Z-Pickup.Z)<.38;
    if(!Near && FetchPath.IsEmpty() && Gap<32. && Clock>=PlanAgain) PlanPickup();
    while(FetchLeg+1<FetchPath.Num() && FVector::Dist(Feet,FetchPath[FetchLeg])<.055) ++FetchLeg;
    const bool Planned=FetchPath.IsValidIndex(FetchLeg);
    const FVector Aim=Near?BladeGrip:Planned?FetchPath[FetchLeg]:Route.Steering(GetWorld(),Feet,Pickup,Dt);
    const double Angle=(Aim-Feet).Rotation().Yaw;
    Face(Angle,232.,Dt);
    const double Error=FMath::Abs(FMath::UnwindDegrees(Angle-Facing));
    if(Near)
    {
        Speed=0.;
        Pace*=FMath::Exp(-13.*Dt);
        if(Error<3.) Change(EAct::Recover);
        return;
    }
    const double Leg=FVector::Dist2D(Feet,Aim);
    const double Brake=Planned && FetchLeg+1<FetchPath.Num()?FMath::Min(Gap,Leg+.3):Gap;
    const double Want=FMath::Min(AWyndHorse::SprintSpeed,FMath::Sqrt(Brake*39.))*Survey::Fade(82.,19.,Error);
    Speed=FMath::FInterpConstantTo(Speed,Want,Dt,23.);
    const FVector Start=Feet;
    if(Error<80. && Speed>0.)
    {
        Feet=Planned?Route.RecoveryStep(GetWorld(),Feet,Aim,FMath::Min(Leg,Speed*Dt)):
            Route.Advance(GetWorld(),Feet,Pickup,FMath::Min(Gap,Speed*Dt),0.);
        if(Planned && Feet.Equals(Start,.0001) && Clock>=PlanAgain) PlanPickup();
    }
    Footfalls(Start,Dt);
}

void URegentVigil::Follow(FVector Target,double Dt)
{
    const bool Home=Act==EAct::Return, ToDoor=Act==EAct::Intercept, Hunting=Act==EAct::Run;
    const double Distance=FVector::Dist2D(Feet,Target);
    if(Hunting && Armed && !Outside && Distance>12.31) RunningIn=true;
    if(Distance<4.3) RunningIn=false;
    const bool Close=Hunting && CanReach(Target);
    // He may step across the sill for a cut, but cannot be drawn down the road.
    // Return on the same clear line he charged down. Cutting diagonally
    // from the Ward branch can put the lamp between him and his seat.
    const FVector Shelf=Survey::Hollows()[6].Last();
    if(Home && FVector::DistSquared2D(Feet,Shelf)<1.) OnShelf=true;
    FVector Goal=Home?(OnShelf?Base:Shelf):ToDoor?Post:Target;
    if(Hunting && Outside)
        Goal=Post+(Target-Post).GetClampedToMaxSize(Armed?2.72:3.92);
    const double Range=FVector::Dist2D(Feet,Goal);
    const bool Arrived=!Hunting && (!Home || OnShelf) && Range<(Home?.032:.21);
    const FVector Aim=(Arrived || Close)?Target:Route.Steering(GetWorld(),Feet,Goal,Dt);
    const double Yaw=Home && Arrived?Route.Yaw():(Aim-Feet).Rotation().Yaw;
    Face(Yaw,Home?122.:Hunting?245.:195.,Dt);
    const double Error=FMath::Abs(FMath::UnwindDegrees(Yaw-Facing));
    if(Arrived && Home && Error<2.)
    {
        Facing=Route.Yaw();
        Feet=Base;
        Side=1.;
        Speed=0.;
        // An inaccessible blade (e.g. a shaft) resets only after the
        // entire encounter has ended and he is back at the seat.
        if(!Armed) { Armed=true; Boxing=0.; }
        Change(EAct::Plant);
        return;
    }
    if(Arrived && ToDoor)
    {
        Speed=0.;
        Change(EAct::Guard);
        return;
    }
    if(Hunting && !Outside && !Close && TryGap(Target)) return;
    // A running kick needs a clear approach and a full planting step.
    // Commit to the line here. A late sidestep should beat the boot.
    if(Hunting && !Armed && !FlyingSword && !Outside && !FetchDue && Clock>=NextTeep &&
        Speed>=7.2 && Distance<=3.18 && Distance>=2.35 && FMath::Abs(Feet.Z-Target.Z)<.6 &&
        FMath::Abs(FMath::UnwindDegrees((Target-Feet).Rotation().Yaw-Facing))<9. &&
        Route.Crouch(Feet)<.1 && Route.Clear(GetWorld(),Feet,Target))
    {
        const FVector Line=FRotator(0.,Facing,0.).Vector();
        FVector End;
        if(Route.Lane(GetWorld(),Feet,Feet+Line*(Distance-1.84),End))
        {
            Side=1.;
            KickSpeed=Speed;
            NextTeep=Clock+3.7;
            Landing=End;
            BeginAttack(EAttack::Teep);
            return;
        }
    }
    if(Close && Error<19.)
    {
        CloseAttack(Target);
        return;
    }

    // Accelerate into the charge. Brake before the sword's reach, planting
    // the leading foot for the cut rather than sliding through the target.
    const double Left=FMath::Max(0.,Range-(Hunting && !Outside && !Close && Distance>(Armed?Reach:HookReach)?
        (Armed?1.92:1.12):0.));
    const bool Fast=!Home && (!Armed || Distance>12.3 || (Speed>Sprint && Distance>7.));
    const double MaxSpeed=Home?2.35:Fast?AWyndHorse::SprintSpeed:Sprint;
    const double Desired=FMath::Min(MaxSpeed,FMath::Sqrt((Home?10.:Fast?53.:26.)*Left))*Survey::Fade(88.,22.,Error);
    Speed=FMath::FInterpConstantTo(Speed,Desired,Dt,(Speed>Desired?28.:Home?5.8:Fast?24.:15.));
    const double Travel=Close || Arrived || Error>86. ? 0. : FMath::Min(Left,Speed*Dt);
    const FVector Start=Feet;
    if(Travel>0.) Feet=Route.Advance(GetWorld(),Feet,Goal,Travel,0.);
    Footfalls(Start,Dt);
}

double URegentVigil::StrideLength() const
{
    return FMath::Lerp(2.64,4.82,Survey::Fade(.30,.95,Pace))
        +1.2*Survey::Fade(Sprint,AWyndHorse::SprintSpeed,Speed);
}

void URegentVigil::Footfalls(FVector Start,double Dt)
{
    const double Step=FVector::Dist2D(Start,Feet);
    const double Old=Stride;
    Pace=FMath::Lerp(Pace,FMath::Clamp(Step/(Sprint*Dt),0.,1.),1.-FMath::Exp(-12.*Dt));
    Stride+=Step/StrideLength();
    if(int(2.*Stride)!=int(2.*Old))
    {
        const bool LeftFoot=int(Stride*2.)%2!=0;
        Play(ECue::Step,Act==EAct::Rush?.94f:.27f+.41f*Pace,LeftFoot?.69f:.62f);
        if(auto* Player=Cast<AWalker>(GetWorld()->GetFirstPlayerController()->GetPawn()))
        {
            FVector Foot=Feet+FRotator(0.,Facing,0.).RotateVector({Act==EAct::Return?.3:.56,LeftFoot?-.22:.22,0.});
            Foot.Z=Route.Floor(GetWorld(),Foot);
            Player->StirPool(Foot,(Feet-Start)/Dt);
        }
    }
}

void URegentVigil::TickComponent(float Delta,ELevelTick Kind,FActorComponentTickFunction* Tick)
{
    Super::TickComponent(Delta,Kind,Tick);
    auto* Player=Cast<ARoamController>(GetWorld()->GetFirstPlayerController());
    if(!Player || !Player->GetCharacter() || Delta<=0.) return;
    auto* Walker=Player->GetCharacter();
    const FVector Target=(Walker->GetActorLocation()-FVector::UpVector*Walker->GetCapsuleComponent()->GetScaledCapsuleHalfHeight())/Survey::WorldScale;
    const double Range=FVector::Distance(Target,Route.Origin());
    // The proximity gate only applies to a sleeping knight. Once awake,
    // his route persists through the entire cave and the open-air portals.
    if(Act==EAct::Weep && (Range>55. || !Hollows::UnderHill(Target)))
    {
        if(Visible)
        {
            Visible=false;
            Armour->SetVisibility(false);
            Blade->SetVisibility(false);
            Blocker->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Change(EAct::Weep);
        }
        return;
    }
    if(!Visible)
    {
        if(!Armour && !Load())
        {
            UE_LOG(LogTemp,Error,TEXT("BLACKTHORN_MISSING ValeRegent"));
            SetComponentTickEnabled(false);
            return;
        }
        Visible=true;
        Armour->SetVisibility(true);
        Blade->SetVisibility(true);
        Blocker->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        Change(EAct::Weep);
    }
    const double Dt=FMath::Min(double(Delta),.125);
    Clock+=Dt;
    Age+=Dt;
    if(Review)
    {
        static const bool Basin=FParse::Param(FCommandLine::Get(),TEXT("RegentBasin"));
        static const bool Portrait=FParse::Param(FCommandLine::Get(),TEXT("RegentPortrait"));
        static const bool Dynamics=FParse::Param(FCommandLine::Get(),TEXT("RegentDynamics"));
        if(Dynamics) { if(Clock>.5) StudyDynamics(); return; }
        if(Basin) { if(Clock>.5) StudyBasin(); return; }
        if(Portrait) { StudyPosture(Dt); return; }
    }
    const bool Looking=Act==EAct::Weep && Watching(Player,Target);
    auto Crossed=[&](double T){return Age>=T && Age-Dt<T;};
    if(Act!=EAct::Weep && Walker->GetCharacterMovement()->IsMovingOnGround())
    {
        const bool Left=!FRegentPath::Inside(Target);
        if(!Left) LastInside=Target;
        if(Left && !Outside)
        {
            Post=FRegentPath::Guard(LastInside);
            Post.Z=Route.Floor(GetWorld(),Post);
        }
        if(Left!=Outside) Away=0.;
        Outside=Left;
    }
    const double FromPost=FVector::Dist(Post,Target);
    const bool Threat=!Outside || FromPost<=Challenge;
    if(Act!=EAct::Run && Act!=EAct::Return && Act!=EAct::Intercept && Act!=EAct::Rush &&
        !(Act==EAct::Cut && (AttackKind==EAttack::Hook || AttackKind==EAttack::Teep)) &&
        Act!=EAct::Circle && Act!=EAct::Retrieve)
    {
        Pace*=FMath::Exp(-8.*Dt);
        Turn*=FMath::Exp(-9.*Dt);
        YawSpeed*=FMath::Exp(-12.*Dt);
    }
    // Leaving Black Mere takes precedence over both pursuit and the
    // outer door post. Finish an outgoing hook or throw before turning.
    if(FetchOnExit && !Hollows::InBlackMere(Target)) FetchDue=true;
    if(FetchDue && !Armed && !FlyingSword && Act==EAct::Run)
    {
        FetchOnExit=FetchDue=false;
        GoForSword(false);
    }
    if((Act==EAct::Run || Act==EAct::Circle || Act==EAct::Rush) && Outside && FromPost>Challenge+.16)
        Change(EAct::Intercept);
    else if((Act==EAct::Intercept || Act==EAct::Guard || Act==EAct::Return) &&
            Threat && (Act!=EAct::Return || !Outside || FVector::Dist(Feet,Target)<9.))
    {
        Away=0.;
        Change(EAct::Run);
    }
    bool Release=false;
    // Follow selects an attack before it spends this tick on travel.
    // Give that time to the incoming stride, including at low frame rates.
    if(Act==EAct::Run)
    {
        Follow(Target,Dt);
        if(Act==EAct::Cut || Act==EAct::Hurl || Act==EAct::Rush) Age=Dt;
    }
    switch(Act)
    {
    case EAct::Weep:
        if(Review && !Looking && Gaze>.05)
            UE_LOG(LogTemp,Display,TEXT("REGENT gaze broken %.3f"),Gaze);
        Gaze=Looking?Gaze+Delta:0.;
        if(Gaze>=WatchTime-1.e-6) Change(EAct::Rise);
        break;
    case EAct::Rise:
        if(Crossed(.564*RiseTime)) Play(ECue::Mail,.54f,.58f);
        if(Age>=RiseTime)
        {
            const double Carry=Age-RiseTime;
            Change(EAct::Draw);
            Age=Carry;
        }
        break;
    case EAct::Draw:
        if(Crossed(.32*DrawTime)) Play(ECue::Catch,.47f,.66f);
        if(Crossed(.447*DrawTime)) Play(ECue::Stone,.42f,.58f);
        if(Crossed(.545*DrawTime)) Play(ECue::Steel,.37f,.78f);
        if(Age>.84*DrawTime && !Outside)
            ResumePursuit(Target,FMath::Min(Dt,Age-.84*DrawTime));
        if(Age>=DrawTime) Change(EAct::Run);
        break;
    case EAct::Run:
        break;
    case EAct::Intercept:
    case EAct::Return:
        Follow(Target,Dt);
        break;
    case EAct::Cut:
        Strike(Target,Dt);
        break;
    case EAct::Circle:
        Orbit(Target,Dt);
        break;
    case EAct::Rush:
        Charge(Target,Dt);
        break;
    case EAct::Hurl:
        if(Armed)
        {
            // Brake on the incoming line while the lead boot is coming
            // forward. Set the foot before the hip and shoulder unwind.
            if(Speed>0.)
            {
                const double Brake=25.;
                const double NextSpeed=FMath::Max(0.,Speed-Brake*Dt);
                const double Travel=(Speed*Speed-NextSpeed*NextSpeed)/(2.*Brake);
                const FVector To=Feet+(FirstAim-Launch).GetSafeNormal2D()*Travel;
                FVector Step;
                if(Route.Lane(GetWorld(),Feet,To,Step))
                {
                    Feet=Step;
                    Speed=NextSpeed;
                }
                else Speed=0.;
            }
            Face((Target-Feet).Rotation().Yaw,112.,Dt);
            Release=Crossed(.51*HurlTime);
        }
        else if(Age>.77*HurlTime && !FetchDue)
            ResumePursuit(Target,FMath::Min(Dt,Age-.77*HurlTime));
        if(Age>=HurlTime) Change(EAct::Run);
        break;
    case EAct::Retrieve:
        RetrieveSword(Target,Dt);
        break;
    case EAct::Recover:
        if(!Armed && Age>=.55*RecoverTime)
        {
            Armed=true;
            Play(ECue::Steel,.88f,.61f);
            Play(ECue::Stone,.64f,.94f);
        }
        if(Age>.88*RecoverTime && Threat)
            ResumePursuit(Target,FMath::Min(Dt,Age-.88*RecoverTime));
        if(Age>=RecoverTime)
        {
            NextGap=Clock+.46;
            Change(Threat?EAct::Run:ReturningSword?EAct::Return:EAct::Intercept);
        }
        break;
    case EAct::Guard:
        Face((Target-Feet).Rotation().Yaw,96.,Dt);
        Away=FromPost>WatchRadius?Away+Dt:0.;
        if(Away>=DepartTime-1.e-6 && !GoForSword(true)) Change(EAct::Return);
        break;
    case EAct::Plant:
        if(Crossed(.523*DrawTime)) Play(ECue::Stone,.39f,.56f);
        if(Age>=DrawTime) Change(EAct::Sit);
        break;
    case EAct::Sit:
        if(Age>=RiseTime) Change(EAct::Weep);
        break;
    }
    const bool Gathering=Act==EAct::Retrieve || Act==EAct::Recover;
    const bool Relax=Act==EAct::Return || Act==EAct::Plant || Act==EAct::Sit || Act==EAct::Weep;
    const FVector GazeAt=Gathering?BladeGrip:Walker->GetPawnViewLocation()/Survey::WorldScale;
    const FRotator Sight=(GazeAt-Feet-FVector::UpVector*((2.44-.18*Boxing)*Scale)).Rotation();
    const double Angle=Relax?0.:FMath::Clamp(-Sight.Pitch-6.,-22.,36.);
    double Offset=FMath::UnwindDegrees(Sight.Yaw-Facing);
    if(FMath::Abs(Offset)>164. && FMath::Abs(AimYaw)>10.) Offset=FMath::Sign(AimYaw)*164.;
    AimYaw=FMath::FInterpConstantTo(AimYaw,Relax?0.:FMath::Clamp(Offset,-59.,59.),Dt,259.);
    AimPitch=FMath::Lerp(AimPitch,Angle,1.-FMath::Exp(-8.*Dt));
    Boxing=FMath::FInterpConstantTo(Boxing,Armed?0.:1.,Dt,3.85);
    const double Watch=Act==EAct::Circle?CircleSide*Survey::Fade(0.,.35,Age/CircleTime)*
            Survey::Fade(1.,.65,Age/CircleTime):
        Act==EAct::Guard?.64*FMath::Sin(1.92*Clock):
        Act==EAct::Run?.32*FMath::Sin(2.6*Clock+.45):0.;
    GuardBias=FMath::Lerp(GuardBias,Watch,1.-FMath::Exp(-14.*Dt));
    if(Act!=EAct::Rush && !(Act==EAct::Cut && AttackKind==EAttack::Hip))
        RushBlend=FMath::Max(0.,RushBlend-Dt*4.);
    Animate();
    if(Release) ThrowSword(Target);
    const bool MovingBlade=FlyingSword;
    auto* Hero=Cast<AWalker>(Walker);
    if(MovingBlade && Hero && !Release) FlySword(Hero,Dt);
    CheckContact(Hero,Dt,MovingBlade && !Release);
    // A player can run under the jump. Do not push them out of the way
    // on landing if they are still inside the knight's capsule.
    if(InAir()) Blocker->SetCollisionResponseToChannel(ECC_Pawn,ECR_Ignore);
    else if(FVector::DistSquared2D(Feet,Target)>1. && Blocker->GetCollisionResponseToChannel(ECC_Pawn)==ECR_Ignore)
        Blocker->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
    if(Review) Study(Dt,Looking);
}
