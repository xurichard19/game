#include "VesperStalker.h"
#include "Explorer.h"
#include "VesperHatch.h"
#include "FigureSteps.h"
#include "GroundsMode.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/AssetManager.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StreamableManager.h"
#include "Engine/World.h"
#include "Engine/GameViewportClient.h"
#include "Engine/LocalPlayer.h"
#include "SceneView.h"
#include "ConvexVolume.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundWaveProcedural.h"
#include "Algo/Reverse.h"

UVesperStreet* UVesperStalker::Watch(AActor* Estate)
{
    const auto* Mode=Estate->GetWorld()->GetAuthGameMode<AGroundsMode>();
    if(!Mode) return nullptr;
    for(const auto& Door:Mode->WyndHomes())
        if(Door.Home==EWyndHome::Ripper)
        {
            auto* Street=NewObject<UVesperStreet>(Estate);
            Street->Sill=Door.Sill;
            Street->RegisterComponent();
            return Street;
        }
    return nullptr;
}

UVesperStreet::UVesperStreet()
{
    PrimaryComponentTick.bCanEverTick=true;
    PrimaryComponentTick.TickGroup=TG_PostUpdateWork;
}

namespace
{
    using Survey::WorldScale;
    const FVector VesperUp=FVector::UpVector;
    constexpr double VesperSpacing=.20;
    constexpr double WatchRadius=6.5;
    // The eyes lean roughly 42 cm past the feet. Keep the shoulder tucked
    // in, with a few centimetres of travel to follow a sideways glance.
    constexpr double PeekInset=.29,PeekTravel=.07;

    // At walking pace use the actual range. Above it, sweep only the
    // extra ground a runner or rider can cover while he ducks inside.
    bool ClosingOnCorner(FVector Eye,FVector Velocity,FVector Target)
    {
        const double Speed=Velocity.Size2D();
        FVector Delta=Target-Eye;
        Delta.Z=0.;
        if(Speed>5.)
        {
            const FVector Heading=Velocity.GetSafeNormal2D();
            Delta-=Heading*FMath::Clamp(Delta|Heading,0.,(Speed-5.)*.42);
        }
        return Delta.SizeSquared2D()<=WatchRadius*WatchRadius;
    }

    bool VesperBlocked(ARoamController& PC,FVector From,FVector To)
    {
        FCollisionQueryParams Query(SCENE_QUERY_STAT(VesperSight),false,PC.GetPawn());
        return PC.GetWorld()->LineTraceTestByChannel(From*WorldScale,To*WorldScale,ECC_Visibility,Query);
    }

    // Only accept a dry, walkable floor with clearance for the cloak.
    bool VesperFloorAt(ARoamController& PC,FVector& Point)
    {
        FHitResult Hit;
        FCollisionQueryParams Query(SCENE_QUERY_STAT(VesperFloor),false,PC.GetPawn());
        UWorld* World=PC.GetWorld();
        if(!World->LineTraceSingleByChannel(Hit,(Point+VesperUp*2.)*WorldScale,(Point-VesperUp*4.)*WorldScale,
                                            ECC_Visibility,Query) || Hit.ImpactNormal.Z<.76 ||
           !Hit.GetComponent() || !Hit.GetComponent()->ComponentHasTag(TEXT("OpenGround"))) return false;
        Point.Z=Hit.ImpactPoint.Z/WorldScale;
        return !World->OverlapBlockingTestByChannel((Point+VesperUp*1.05)*WorldScale,FQuat::Identity,ECC_Pawn,
                                                     FCollisionShape::MakeCapsule(31,84),Query);
    }

    double VesperEase(double T)
    {
        T=FMath::Clamp(T,0.,1.);
        return T*T*(3.-2.*T);
    }

    // Aim in head space. The parent handles the mirrored lean at left-hand
    // corners, including the different heights of the two eye sockets.
    void LookAtPlayer(TObjectPtr<UStaticMeshComponent> (&Eyes)[2],FRotator& Sight,
                      const FTransform& Head,const FVector (&Centres)[2],FVector Camera,bool Smile,double Dt)
    {
        const FVector Target=Head.InverseTransformPosition(Camera);
        const FRotator Aim=(Target-(Centres[0]+Centres[1])*.5).Rotation();
        if(Dt>0.)
        {
            const double Rate=1.-FMath::Exp(-21.*Dt);
            const double Yaw=FMath::Abs(Aim.Yaw)>158.?Sight.Yaw:FMath::Clamp(Aim.Yaw,-26.,26.);
            Sight.Yaw=FMath::Lerp(Sight.Yaw,Yaw,Rate);
            Sight.Pitch=FMath::Lerp(Sight.Pitch,FMath::Clamp(Aim.Pitch,Smile?-19.:-13.,12.),Rate);
        }
        for(int I=0;I<2;++I)
        {
            const FRotator Offset=Dt>0.?((Target-Centres[I]).Rotation()-Aim).GetNormalized():FRotator::ZeroRotator;
            const FRotator Gaze(Sight.Pitch+FMath::Clamp(Offset.Pitch,-3.,3.),
                                Sight.Yaw+FMath::Clamp(Offset.Yaw,-3.,3.),0.);
            Eyes[I]->SetRelativeTransform(FTransform(Gaze,Centres[I],FVector(Smile?1.14:1.))*Head);
        }
    }
}

FVector UVesperStreet::FRoute::At(double Metres) const
{
    const double T=FMath::Clamp(Metres,0.,Length)/VesperSpacing;
    const int32 I=FMath::Min(FMath::FloorToInt(T),Points.Num()-2);
    return FMath::Lerp(Points[I],Points[I+1],T-I);
}

// Keep the chest just behind the silhouette as the observer moves
// sideways. A change of viewing angle is not a reason to break pursuit.
double UVesperStreet::FRoute::LipFrom(FVector From,double Hand) const
{
    const FVector Out=(VesperUp^(From-Edge).GetSafeNormal2D())*Hand;
    const FVector Along=(Points.Last()-Points[0]).GetSafeNormal2D();
    const double Exposure=((Points.Last()-Edge)|Out)+PeekInset;
    return FMath::Clamp(Length-Exposure/FMath::Max(.10,Out|Along),0.,Length);
}

bool UVesperStreet::Covered(ARoamController& PC,FVector P) const
{
    const FVector Shoulder=(VesperUp^(Eye-P).GetSafeNormal2D())*.45;
    for(double Height:{1.91,1.68,1.09,.34})
        for(double Sign:{-1.,0.,1.})
            if(!VesperBlocked(PC,Eye,P+VesperUp*Height+Shoulder*Sign)) return false;
    return true;
}

bool UVesperStreet::FRoute::Advance(ARoamController& PC,FVector& P,FVector Direction)
{
    FVector Next=P+Direction*VesperSpacing;
    if(!VesperFloorAt(PC,Next) || FMath::Abs(Next.Z-P.Z)>.205) return false;
    Points.Add(Next);
    P=Next;
    return true;
}

FVector UVesperStreet::WatchPoint() const
{
    return Face*WorldScale;
}

bool UVesperStreet::Ready()
{
    if(Mesh) return true;
    static const FSoftObjectPath Take(TEXT("/Game/Figures/ValeWatcher_Steps.ValeWatcher_Steps"));
    static const FSoftObjectPath Portrait(TEXT("/Game/Workshop/ValeVesperCalm.ValeVesperCalm"));
    static const FSoftObjectPath Cornea(TEXT("/Game/Workshop/ValeVesperEye.ValeVesperEye"));
    if(!Loading)
        Loading=UAssetManager::GetStreamableManager().RequestAsyncLoad(TArray<FSoftObjectPath>{Take,Portrait,Cornea});
    if(Loading && !Loading->HasLoadCompleted()) return false;
    Clip=Cast<UFigureSteps>(Take.ResolveObject());
    UStaticMesh* Head=Cast<UStaticMesh>(Portrait.ResolveObject());
    UStaticMesh* Globe=Cast<UStaticMesh>(Cornea.ResolveObject());
    if(!Head || !Globe || !Clip || !Clip->Body || Clip->IdleFrames<=0 || Clip->WalkFrames<=120 ||
       Clip->Body->GetRefSkeleton().GetNum()*(Clip->IdleFrames+Clip->WalkFrames+Clip->Carvings)!=Clip->Samples.Num())
    {
        UE_LOG(LogTemp,Error,TEXT("BLACKTHORN_MISSING Vesper watcher, portrait, eyes or walk samples"));
        SetComponentTickEnabled(false);
        return false;
    }
    Loading.Reset();
    Neutral=NewObject<UStaticMeshComponent>(GetOwner());
    Neutral->SetCanEverAffectNavigation(false);
    Neutral->SetGenerateOverlapEvents(false);
    Neutral->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Neutral->SetMobility(EComponentMobility::Movable);
    Neutral->SetStaticMesh(Head);
    Neutral->SetCastContactShadow(true);
    Neutral->SetLightingChannels(true,true,false);
    Neutral->SetVisibility(false);
    Neutral->RegisterComponent();

    Mesh=NewObject<UPoseableMeshComponent>(GetOwner());
    Mesh->SetCanEverAffectNavigation(false);
    Mesh->SetGenerateOverlapEvents(false);
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Mesh->SetMobility(EComponentMobility::Movable);
    Mesh->SetSkinnedAssetAndUpdate(Clip->Body);
    Mesh->SetBoundsScale(1.23f);
    Mesh->SetCastContactShadow(true);
    Mesh->SetLightingChannels(true,true,false);
    Mesh->SetVisibility(false);
    Mesh->RegisterComponent();
    Mesh->SetComponentTickEnabled(false);

    for(auto& Iris:Eyes)
    {
        Iris=NewObject<UStaticMeshComponent>(GetOwner());
        Iris->SetupAttachment(Mesh);
        Iris->SetMobility(EComponentMobility::Movable);
        Iris->SetCanEverAffectNavigation(false);
        Iris->SetGenerateOverlapEvents(false);
        Iris->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Iris->SetStaticMesh(Globe);
        Iris->SetCastShadow(false);
        Iris->SetLightingChannels(true,true,false);
        Iris->bUseAttachParentBound=true;
        Iris->SetVisibility(false);
        Iris->RegisterComponent();
    }

    // A little reflected light on the face under deep overhangs. Channel
    // one keeps it off the lane, the wall and the fog around the corner.
    Catchlight=NewObject<UPointLightComponent>(GetOwner());
    Catchlight->SetMobility(EComponentMobility::Movable);
    Catchlight->SetLightingChannels(false,true,false);
    Catchlight->SetCastShadows(false);
    Catchlight->SetVolumetricScatteringIntensity(0.f);
    Catchlight->SetIndirectLightingIntensity(0.f);
    Catchlight->SetIntensityUnits(ELightUnits::Lumens);
    Catchlight->SetSourceRadius(14.f);
    Catchlight->SetAttenuationRadius(160.f);
    Catchlight->SetVisibility(false);
    Catchlight->RegisterComponent();
    return true;
}

bool UVesperStreet::ChooseCorner(ARoamController& PC)
{
    // At a silhouette corner exactly one wall faces the viewer. Along runs
    // out of hiding parallel to the other wall. Intersect that path with
    // the ray through the corner to find the first sliver of exposure.
    const auto& Plots=GetWorld()->GetAuthGameMode<AGroundsMode>()->TownPlots();
    const FVector Right=(VesperUp^Look).GetSafeNormal();
    const double Half=FMath::DegreesToRadians(PC.PlayerCameraManager->GetFOVAngle()*.5);
    const double Width=FMath::Tan(Half);
    int32 X=0,Y=0;
    PC.GetViewportSize(X,Y);
    const double Height=Width*(X>0?double(Y)/X:.5625);
    const FVector Velocity=PC.GetPawn()->GetVelocity()/WorldScale;
    const FVector Predicted=Eye+Velocity*.56;
    double Best=-DBL_MAX;
    FRoute Choice;
    for(int32 I=0;I<Plots.Num();++I)
    {
        const auto& Plot=Plots[I];
        if(Plot.HalfDepth!=4.5 || FVector::DistSquared2D(Eye,Plot.Origin)>34.*34.) continue;
        for(int32 End=0;End<4;++End)
        {
            const FVector Front=Plot.Face*((End&1)?-1.:1.);
            const FVector Side=(VesperUp^Plot.Face)*((End&2)?-1.:1.);
            // The boxes mark the structural wall. Front quoins, casements
            // and timber posts stand proud of it, especially at grazing angles.
            const FVector Corner=Plot.Origin+Front*(Plot.HalfDepth+((End&1)?.04:.24))
                +Side*(Plot.HalfWidth+.035);
            const FVector View=Eye-Corner;
            const double Range=View.Size2D();
            if(Range<WatchRadius+1.5 || Range>26.) continue;
            const double F=View|Front,S=View|Side;
            if(F*S>=0.) continue;
            const FVector Along=F>0.?Front:Side, Clear=F>0.?Side:Front;
            const double Ratio=-(View|Along)/(View|Clear);
            if(Ratio>2.9) continue;
            const FVector Ray=Corner+VesperUp*1.67-Eye;
            // Also consider the view after a half turn. Use a level view
            // behind the player, independent of where they're looking up/down.
            const bool Rear=(Ray|Look.GetSafeNormal2D())<0.;
            const FVector Direction=Rear?-Look.GetSafeNormal2D():Look;
            const double Depth=Ray|Direction;
            if(Depth<=0. || FMath::Abs(Ray|(Direction^Right))>Depth*Height+.8) continue;
            const double Sideways=FMath::Abs(Ray|Right)/(Depth*Width);
            if(Sideways>.98) continue;

            const int32 Key=I*4+End;
            // Choose a sightline that survives the lean out, even at a gallop.
            const double Ahead=FVector::Dist2D(Predicted,Corner);
            if(Rear && Ahead>21.) continue;
            if(ClosingOnCorner(Predicted,Velocity,Corner) || ((Predicted-Corner)|Clear)>-.65) continue;
            const double Score=(Rear==PreferRear?3.:0.)+Chance.FRandRange(0.f,.38f)-FMath::Abs(Sideways-.38)*1.65
                -.105*FMath::Abs(Ahead-10.5)-(Key==Path.Corner?3.1:0.);
            if(Score<=Best) continue;
            const double Hand=((VesperUp^View)|Along)>0.?1.:-1.;
            for(double Offset:{.62,1.04,.46,1.55})
            {
                const FVector Tangent=Corner+(Clear-Along*Ratio)*Offset;
                const FVector Inward=Along*FMath::Sqrt(1.+Ratio*Ratio);
                const FVector Lip=Tangent-Inward*PeekInset;
                FVector P=Lip+Inward*PeekTravel;
                if(ClosingOnCorner(Predicted,Velocity,P) || !VesperFloorAt(PC,P)) continue;
                // Test the inner eye and torso at the resting pose, not
                // the end of the path reserved for following the observer.
                const FVector Rest(Lip.X,Lip.Y,P.Z),Outside=(VesperUp^View.GetSafeNormal2D())*Hand;
                if(VesperBlocked(PC,Eye,Rest+VesperUp*1.69+Outside*.39) ||
                   !VesperBlocked(PC,Eye,Rest+VesperUp*1.12-Outside*.04)) continue;
                FRoute Route;
                Route.Corner=Key;
                Route.Edge=Corner;
                Route.Behind=Rear;
                Route.Points.Add(P);
                // Sample the entire escape first. No teleport through an
                // adjoining building, down a plinth or over a retaining wall.
                while(Route.Points.Num()<22 && Route.Advance(PC,P,-Along)) {}
                Route.Length=(Route.Points.Num()-1)*VesperSpacing;
                if(Route.Length<1.2 || !Covered(PC,P)) continue;
                // The last sample is still behind the corner. Turning the
                // camera away can never give him a route into the street.
                Algo::Reverse(Route.Points);
                Best=Score;
                Choice=MoveTemp(Route);
                Lean=Hand;
                break;
            }
        }
    }
    if(Choice.Points.IsEmpty()) return false;
    Path=MoveTemp(Choice);
    Distance=Path.Length-.84;
    while(Distance>0. && !Covered(PC,Path.At(Distance))) Distance=FMath::Max(0.,Distance-VesperSpacing);
    Feet=Path.At(Distance);
    Yaw=(Eye-Feet).Rotation().Yaw;
    Observer=Eye;
    Gait=Motion=Unseen=0.;
    TurnTime=0.;
    Sight=FRotator::ZeroRotator;
    Settled=false;
    Phase=EPhase::Peek;
    Mesh->SetWorldScale3D(FVector(1.,Lean,1.));
    Animate(0.);
    Mesh->SetVisibility(true);
    for(auto& Iris:Eyes) Iris->SetVisibility(true);
    Catchlight->SetVisibility(true);
    return true;
}

void UVesperStreet::Animate(double Dt)
{
    auto& Out=Mesh->BoneSpaceTransforms;
    const int32 Count=Out.Num();
    const double Idle=FMath::Fmod(Time*24.,double(Clip->IdleFrames));
    // The watcher's measured right-left-right supports. Distance drives the
    // take, so slowing down or backing into cover also slows the footfalls.
    const double Step=Clip->IdleFrames+82.+38.*(Gait-FMath::FloorToDouble(Gait));
    const auto Stand=Clip->Loop(0,Clip->IdleFrames,Idle,Count);
    const auto Walk=Clip->Loop(0,Clip->IdleFrames+Clip->WalkFrames,Step,Count);
    Out[0]=FTransform::Identity;
    for(int32 I=1;I<Count;++I)
        Out[I].Blend(Stand[I],Walk[I],Motion);

    const FRotator Aim=(Eye-Feet-VesperUp*1.68).Rotation();
    const FVector Along=Path.At(Distance+.13)-Path.At(Distance-.13);
    const double Turn=FMath::FindDeltaAngleDegrees(Aim.Yaw,Along.Rotation().Yaw);
    const double Offset=FMath::FindDeltaAngleDegrees(Yaw,Aim.Yaw);
    const double Target=Settled?Aim.Yaw-FMath::Clamp(Offset,-16.,16.):Aim.Yaw+FMath::Clamp(Turn,-94.,94.)*Motion;
    Yaw=FMath::FixedTurn(Yaw,Target,Dt*(Settled?88.:218.));
    auto Rotate=[&](FName Bone,FRotator Angle)
    {
        FTransform& Joint=Out[Mesh->GetBoneIndex(Bone)];
        Joint.SetRotation(Angle.Quaternion()*Joint.GetRotation());
    };
    const double Watch=FMath::Clamp(FMath::FindDeltaAngleDegrees(Yaw,Aim.Yaw),-78.,78.)*Lean;
    const double Reach=1.-Motion;
    Rotate(TEXT("Spine"),FRotator(-4.*Reach,Watch*(Settled?.14:.30),6.*Reach));
    Rotate(TEXT("Head"),FRotator(Aim.Pitch*(Settled?.48:1.)+3.,Watch*(Settled?.34:.7),-3.*Reach));
    // The original grin is rigidly bound to Head. During the day use
    // the neutral sculpt on the same joint, keeping the pose and coat.
    const bool Night=GetWorld()->GetAuthGameMode<AGroundsMode>()->GetSky()==Roam::ESky::Night;
    const int32 Head=Mesh->GetBoneIndex(TEXT("Head"));
    if(!Night) Out[Head].SetScale3D(FVector::ZeroVector);
    Mesh->SetWorldLocationAndRotation(Feet*WorldScale,FRotator(0.,Yaw,0.));
    Mesh->MarkRefreshTransformDirty();
    Mesh->RefreshBoneTransforms();
    FTransform Portrait=Mesh->GetComponentSpaceTransforms()[Head];
    Portrait.SetScale3D(FVector::OneVector);
    const FTransform& Body=Mesh->GetComponentTransform();
    if(!Night) Neutral->SetWorldTransform(Portrait*Body);
    Neutral->SetVisibility(!Night);
    // Measured on ValeVesperCalm and the leaning ValeWatcher grin, in
    // head-local centimetres. The upright indoor face has different sockets.
    const FVector Calm[]={{13.459,5.025,15.724},{12.844,11.410,14.289}};
    const FVector Grinning[]={{13.556,5.023,15.672},{12.941,11.408,14.237}};
    const auto& Sockets=Night?Grinning:Calm;
    LookAtPlayer(Eyes,Sight,Portrait,Sockets,Body.InverseTransformPosition(Eye*WorldScale),Night,Dt);
    Face=Body.TransformPosition(Portrait.TransformPosition((Sockets[0]+Sockets[1])*.5))/WorldScale;
    const FVector Forward=(Eye-Feet).GetSafeNormal2D();
    const FVector Bounce=Face+Forward*.79+(VesperUp^Forward)*(.45*Lean)+VesperUp*.34;
    Catchlight->SetWorldLocation(Bounce*WorldScale);
    Catchlight->SetLightColor(Night?FLinearColor(.57f,.72f,1.f):FLinearColor(1.f,.83f,.69f),false);
    Catchlight->SetIntensity(Night?5.2f:3.7f);
}

void UVesperStreet::Hide(double Seconds)
{
    // Choose once per search, never once per frame. Favor the other
    // direction after a rear sighting and break long runs of frontal peeks.
    PreferRear=ForwardPeeks>=2 || (ForwardPeeks==1 && Chance.FRand()<.68f);
    if(Mesh) Mesh->SetVisibility(false);
    if(Neutral) Neutral->SetVisibility(false);
    for(auto& Iris:Eyes) if(Iris) Iris->SetVisibility(false);
    if(Catchlight) Catchlight->SetVisibility(false);
    Phase=EPhase::Waiting;
    Delay=Seconds;
}

void UVesperStreet::Update(ARoamController& PC,double Dt)
{
    Time+=Dt;
    if(Phase==EPhase::Waiting)
    {
        Delay-=Dt;
        if(Delay<=0. && !ChooseCorner(PC)) Delay=Chance.FRandRange(.23f,.41f);
        return;
    }

    if(Phase==EPhase::Peek)
    {
        const FVector Velocity=PC.GetPawn()->GetVelocity()/WorldScale;
        if(Returning || ClosingOnCorner(Eye,Velocity,Path.Edge) || ClosingOnCorner(Eye,Velocity,Feet))
        {
            Phase=EPhase::Retreat;
        }
        else
        {
            // A stare, a glance away or a few cautious steps cannot move
            // him on. Once passed, let him get ahead of the player again.
            const bool Passed=FVector::DistSquared2D(Observer,Eye)>16.;
            // Give a player moving away time to hear the steps, stop and
            // turn around. Once spotted, ordinary pursuit resumes immediately.
            const double Ahead=(Face-Eye)|Look;
            if(Ahead>0.) TurnTime=0.;
            else TurnTime=FMath::Max(0.,TurnTime-Dt);
            const bool Lost=Passed && ((Ahead< -1. && TurnTime<=0. && Settled) || Covered(PC,Feet));
            Unseen=Lost?Unseen+Dt:0.;
            if(Unseen>.66)
            {
                Hide(Chance.FRandRange(1.f,1.7f));
                return;
            }
        }
    }
    const bool Flee=Phase==EPhase::Retreat;
    const double Goal=Flee?0.:Path.LipFrom(Eye,Lean);
    // Pull the head and shoulder in first. Do not turn his back or
    // play a backwards walk in the sliver still visible from the street.
    const double Speed=Flee?5.8:Settled?3.8:1.78;
    const double Before=Distance;
    Distance=FMath::FInterpConstantTo(Distance,Goal,Dt,Speed);
    Feet=Path.At(Distance);
    Gait+=(Distance-Before)/1.014;
    if(Flee && (Covered(PC,Feet) || ((Feet-Eye)|Look)<-1.))
    {
        Hide(Chance.FRandRange(2.2f,3.8f));
        return;
    }
    if(!Flee && !Settled && Distance==Goal)
    {
        Settled=true;
        ForwardPeeks=Path.Behind?0:FMath::Min(2,ForwardPeeks+1);
        if(((Feet-Eye)|Look)<0.) TurnTime=3.6;
        WatchingSteps();
    }
    const double Weight=Flee || Settled?0.:VesperEase(FMath::Abs(Goal-Distance)/.62);
    Motion=FMath::FInterpConstantTo(Motion,Weight,Dt,5.5);
    Animate(Dt);
}

void UVesperStreet::TickComponent(float Dt,ELevelTick Type,FActorComponentTickFunction* Tick)
{
    Super::TickComponent(Dt,Type,Tick);
    auto* PC=Cast<ARoamController>(GetWorld()->GetFirstPlayerController());
    if(!PC || !PC->GetPawn() || !PC->PlayerCameraManager) return;
    LastEye=Eye;
    FRotator View;
    PC->GetPlayerViewPoint(Eye,View);
    Eye/=WorldScale;
    Look=View.Vector();
    const auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
    if(!Mode) return;
    // Let him back into cover well before reaching the lantern. Keep the
    // street quiet until the player has cleared the outermost houses again.
    const auto* Door=Mode->OccupiedHome();
    const bool Inside=Door && Door->Home==EWyndHome::Ripper;
    const double DistanceHome=FVector::Dist2D(Eye,Sill);
    Returning=Inside || DistanceHome<(Returning?23.:18.);
    const bool Active=Phase==EPhase::Peek || Phase==EPhase::Retreat;
    const FVector Delta=Eye-Survey::TownPin()/WorldScale;
    if(Returning && (Inside || !Active || DistanceHome<7.))
    {
        if(Phase!=EPhase::Home)
        {
            Hide(0.);
            Phase=EPhase::Home;
        }
        return;
    }

    const bool Away=Phase==EPhase::Away || Phase==EPhase::Home;
    if(PC->Room()!=EOrraRoom::Outside || FMath::Abs(Delta.Z)>17. ||
       (!Returning && Delta.Size2D()>(Away?54.:62.)) || (!Away && FVector::DistSquared(Eye,LastEye)>36.))
    {
        if(Phase!=EPhase::Away)
        {
            Hide(0.);
            Phase=EPhase::Away;
        }
    }
    else if(!PC->IsMapOpen() && !PC->IsSettingsOpen())
    {
        if(Away)
        {
            Hide(Chance.FRandRange(.38f,.91f));
            LastEye=Eye;
        }
        if(Ready()) Update(*PC,FMath::Min(double(Dt),.1));
    }
}

UVesperStalker::UVesperStalker(const FObjectInitializer& Init) : Super(Init)
{
    PrimaryComponentTick.bCanEverTick=true;
    PrimaryComponentTick.bStartWithTickEnabled=true;
    PrimaryComponentTick.TickGroup=TG_PostUpdateWork;
}

UVesperStalker* UVesperStalker::Station(AActor* Interior,FVector Feet,double Yaw)
{
    auto* Body=LoadObject<USkeletalMesh>(nullptr,TEXT("/Game/Figures/ValeWatchman_Body.ValeWatchman_Body"));
    auto* Portrait=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Workshop/ValeVesperFace.ValeVesperFace"));
    auto* Eye=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Workshop/ValeVesperEye.ValeVesperEye"));
    if(!Body || !Portrait || !Eye)
    {
        UE_LOG(LogTemp,Error,TEXT("BLACKTHORN_MISSING Vesper resident or portrait"));
        return nullptr;
    }

    auto* Resident=NewObject<UVesperStalker>(Interior);
    bool Valid=true;
    auto Bone=[&](const TCHAR* Name)
    {
        const int32 Index=Body->GetRefSkeleton().FindBoneIndex(Name);
        if(Index==INDEX_NONE)
        {
            UE_LOG(LogTemp,Error,TEXT("BLACKTHORN_MISSING Vesper joint %s"),Name);
            Valid=false;
        }
        return Index;
    };
    Resident->Head=Bone(TEXT("Head"));
    Resident->Spine=Bone(TEXT("Spine"));
    Resident->Pelvis=Bone(TEXT("Pelvis"));
    Resident->Arms[0]=Bone(TEXT("Arm.L"));
    Resident->Arms[1]=Bone(TEXT("Arm.R"));
    Resident->Elbows[0]=Bone(TEXT("Elbow.L"));
    Resident->Elbows[1]=Bone(TEXT("Elbow.R"));
    Resident->Legs[0]={Bone(TEXT("Thigh.L")),Bone(TEXT("Shin.L")),Bone(TEXT("Foot.L")),Bone(TEXT("Hem.L"))};
    Resident->Legs[1]={Bone(TEXT("Thigh.R")),Bone(TEXT("Shin.R")),Bone(TEXT("Foot.R")),Bone(TEXT("Hem.R"))};
    if(!Valid) return nullptr;
    Resident->SetupAttachment(Interior->GetRootComponent());
    Resident->SetMobility(EComponentMobility::Movable);
    Resident->SetRelativeLocationAndRotation(Feet*Survey::WorldScale,FRotator(0.,Yaw,0.));
    Resident->SetCanEverAffectNavigation(false);
    Resident->SetGenerateOverlapEvents(false);
    Resident->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Resident->SetSkinnedAssetAndUpdate(Body);
    Resident->SetCastContactShadow(true);
    Resident->SetLightingChannels(true,true,false);
    Resident->RegisterComponent();
    Resident->SetComponentTickEnabled(true);
    Resident->BoneSpaceTransforms=Body->GetRefSkeleton().GetRefBonePose();
    Resident->MarkRefreshTransformDirty();
    Resident->RefreshBoneTransforms();

    // Attach to the body, independent of the hidden neutral head's scale.
    auto Detail=[&](UStaticMesh* Model)
    {
        auto* Part=NewObject<UStaticMeshComponent>(Interior);
        Part->SetupAttachment(Resident);
        Part->SetMobility(EComponentMobility::Movable);
        Part->SetCanEverAffectNavigation(false);
        Part->SetGenerateOverlapEvents(false);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetStaticMesh(Model);
        Part->SetLightingChannels(true,true,false);
        Part->RegisterComponent();
        return Part;
    };
    Resident->Grin=Detail(Portrait);
    Resident->Grin->SetCastContactShadow(true);
    for(auto& Globe:Resident->Eyes)
    {
        Globe=Detail(Eye);
        Globe->SetCastShadow(false);
        Globe->bUseAttachParentBound=true;
    }

    // A small reflection in the eyes, kept off the smoke and walls.
    auto* Bounce=NewObject<UPointLightComponent>(Interior);
    Resident->Catchlight=Bounce;
    Bounce->SetupAttachment(Resident);
    Bounce->SetMobility(EComponentMobility::Movable);
    Bounce->SetRelativeLocation(FVector(.82,.67,2.045)*Survey::WorldScale);
    Bounce->SetLightingChannels(false,true,false);
    Bounce->SetCastShadows(false);
    Bounce->SetVolumetricScatteringIntensity(0.f);
    Bounce->SetIndirectLightingIntensity(0.f);
    Bounce->SetIntensityUnits(ELightUnits::Lumens);
    Bounce->SetSourceRadius(17.f);
    Bounce->SetAttenuationRadius(164.f);
    Bounce->SetIntensity(0.f);
    Bounce->RegisterComponent();

    // Centre on the planted boots. Only movement is blocked, as for the doctor.
    auto* Solid=NewObject<UCapsuleComponent>(Interior);
    Solid->SetupAttachment(Resident);
    Solid->SetMobility(EComponentMobility::Movable);
    Solid->SetRelativeLocation(FVector(0.,0.,.95)*Survey::WorldScale);
    Solid->InitCapsuleSize(34.f,95.f);
    Solid->SetCanEverAffectNavigation(false);
    Solid->SetGenerateOverlapEvents(false);
    Solid->SetCollisionResponseToAllChannels(ECR_Ignore);
    Solid->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
    Solid->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    Solid->CanCharacterStepUpOn=ECB_No;
    Solid->RegisterComponent();
    Resident->SetNight(false);
    return Resident;
}

void UVesperStalker::SetNight(bool Night)
{
    Dark=Night;
    const bool Smile=Dark || Arrived;
    BoneSpaceTransforms[Head].SetScale3D(Smile?FVector::ZeroVector:FVector::OneVector);
    MarkRefreshTransformDirty();
    RefreshBoneTransforms();
    Grin->SetVisibility(Smile);
    Catchlight->SetLightColor(Night?FLinearColor(.59f,.73f,1.f):FLinearColor(1.f,.81f,.65f),false);
    Catchlight->SetIntensity(Night?9.f:7.5f);
    Follow(FVector::ZeroVector,0.);
}

bool UVesperStalker::HasExpression(bool Smiling) const
{
    return IsVisible() && Grin && Grin->IsVisible()==Smiling &&
        BoneSpaceTransforms.IsValidIndex(Head) &&
        BoneSpaceTransforms[Head].GetScale3D().Equals(Smiling?FVector::ZeroVector:FVector::OneVector);
}

void UVesperStalker::Follow(FVector Camera,double Dt)
{
    FTransform Portrait=GetComponentSpaceTransforms()[Head];
    Portrait.SetScale3D(FVector::OneVector);
    const bool Smile=Grin->IsVisible();
    if(Smile) Grin->SetRelativeTransform(Portrait);

    // Socket measurements from the upright and smiling sculpts, in bone cm.
    // Each cornea just encloses its baked pupil. The lids do the masking.
    const FVector Centres[]={{13.22,-3.17,15.34},{13.19,3.40,15.74}};
    LookAtPlayer(Eyes,Sight,Portrait,Centres,GetComponentTransform().InverseTransformPosition(Camera),Smile,Dt);
}

// Two short steps. Each boot remains planted in room space while the
// other swings. Bend the knees to take up the lift and transfer weight.
void UVesperStalker::Pivot(double T)
{
    const double Body=VesperEase(T);
    const double Side=TurnBy>0.?1.:-1.;
    const double Shift=FMath::Sin(T*UE_DOUBLE_PI);
    SetRelativeRotation(FRotator(0.,StartYaw+TurnBy*Body,0.));
    auto& Pose=BoneSpaceTransforms;
    Pose=GetSkinnedAsset()->GetRefSkeleton().GetRefBonePose();
    if(T<1.)
    {
        Pose[Spine].SetRotation(FRotator(-1.6*Shift,TurnBy*.125*Shift,0.).Quaternion());
        Pose[Head].SetRotation(FRotator(-1.1*Shift,TurnBy*.12*Shift,0.).Quaternion());
        const FVector Transfer(0.,-Side*2.15*FMath::Sin(T*2.*UE_DOUBLE_PI),-1.95*Shift);
        Pose[Pelvis].AddToTranslation(Transfer);
        for(int I=0;I<2;++I)
        {
            const auto& L=Legs[I];
            const bool Leads=(I==1)==(TurnBy>0.);
            const double U=FMath::Clamp((T-(Leads?.06:.51))/.39,0.,1.);
            const double Arc=FMath::Square(FMath::Sin(U*UE_DOUBLE_PI));
            const double Yaw=TurnBy*(VesperEase(U)-Body);
            const FQuat Shoe=FRotator(0.,Yaw,0.).Quaternion();
            const FVector Hip=Pose[L.Thigh].GetLocation()+Pose[Pelvis].GetLocation();
            const FVector A=Pose[L.Shin].GetLocation();
            const FVector B=Pose[L.Foot].GetLocation();
            FVector Target=Shoe.RotateVector(Hip-Transfer+A+B);
            Target.Z+=Arc*(Leads?4.2:3.4);
            const FVector D=Target-Hip;
            const FVector Axis=D.GetSafeNormal();
            const FVector Forward=FMath::Lerp(FVector::ForwardVector,Shoe.GetForwardVector(),.4);
            const FVector Pole=(Forward-Axis*(Forward|Axis)).GetSafeNormal();
            const double Reach=FMath::Min(A.Size()+B.Size()-.001,D.Size());
            const double Along=(A.SizeSquared()-B.SizeSquared()+Reach*Reach)/(2.*Reach);
            const FVector Upper=Axis*Along+Pole*FMath::Sqrt(FMath::Max(0.,A.SizeSquared()-Along*Along));
            const FQuat Thigh=FQuat::FindBetweenVectors(A,Upper);
            const FQuat Shin=FQuat::FindBetweenVectors(B,Axis*Reach-Upper);
            Pose[L.Thigh].SetRotation(Thigh);
            Pose[L.Shin].SetRotation((Thigh.Inverse()*Shin).GetNormalized());
            Pose[L.Foot].SetRotation((Shin.Inverse()*Shoe).GetNormalized());
            Pose[L.Hem].SetRotation(FQuat::Slerp(FQuat::Identity,Thigh,.67));
        }
    }
    if(Arrived)
    {
        Pose[Spine].SetRotation(FRotator(-1.6*Shift,Shoulders,0.).Quaternion());
        Pose[Head].SetRotation(FRotator(LookPitch,LookYaw,0.).Quaternion());
    }
    if(Grin->IsVisible()) Pose[Head].SetScale3D(FVector::ZeroVector);
    MarkRefreshTransformDirty();
    RefreshBoneTransforms();
    if(Progress<.43 && T>=.43) Step(TurnBy>0.);
    if(Progress<.88 && T>=.88) Step(TurnBy<0.);
    Progress=T;
    if(T>=1.) TurnBy=0.;
}

namespace
{
    constexpr int32 VesperRate=24000;

    TArray<int16> VesperFootstep(bool Right,int32 Take=-1)
    {
        // The stacked heel lands first. The broader leather sole snaps
        // down a little later, with less separation at a run.
        FRandomStream Noise((Right?8372:2517)+1217*(Take+1));
        const bool Running=Take>=0;
        const float Roll=Running?.032f+.006f*Take:(Right?.064f:.073f);
        TArray<int16> PCM;
        PCM.SetNumUninitialized(VesperRate*4/10);
        float Low=0.f,High=0.f,Leather=0.f;
        const float Pitch=Right?1.04f:.93f;
        for(int I=0;I<PCM.Num();++I)
        {
            const float T=float(I)/VesperRate;
            const float Grain=Noise.FRandRange(-1.f,1.f);
            Low+=.043f*(Grain-Low);
            High+=.51f*(Grain-High);
            Leather+=.19f*(High-Leather);
            const float Heel=FMath::SmoothStep(0.f,.011f,T)*FMath::Exp(-25.f*T);
            const float Age=FMath::Max(0.f,T-Roll);
            const float Toe=FMath::SmoothStep(0.f,.014f,Age)*FMath::Exp(-25.f*Age);
            const float Note=T*2.f*UE_PI*Pitch;
            const float Ring=.17f*FMath::Sin(Note*(99.f-73.f*T))+.079f*FMath::Sin(Note*169.f);
            const float Rub=FMath::Square(FMath::Sin(FMath::Min(1.f,T*(Right?4.3f:5.1f))*UE_PI));
            // A short, bright impact over a lower knock. Only the initial
            // few milliseconds carry the sharp edge of the heel.
            auto Clack=[&](float U,float Tone)
            {
                if(U<=0.f || U>.085f) return 0.f;
                const float A=UE_TWO_PI*U*Pitch*Tone;
                const float Knock=.158f*FMath::Sin(711.f*A)+.12f*FMath::Sin(1379.f*A)+.18f*Leather;
                const float Edge=.17f*FMath::Sin(2300.f*A)+.14f*FMath::Sin(3092.f*A)+.082f*FMath::Sin(4210.f*A)
                    +.54f*(High-Leather)+.25f*(Grain-High);
                return FMath::SmoothStep(0.f,.00052f,U)*(Knock*FMath::Exp(-83.f*U)+Edge*FMath::Exp(-224.f*U));
            };
            const float Weight=(Ring+Low*1.34f+Leather*.27f)*Heel+(.36f*Ring+Leather*.59f)*Toe*(Running?.56f:1.f);
            const float Scuff=Rub*(.118f*(Leather-Low)+.027f*(High-Leather));
            const float Mix=Clack(T,1.f)+(Running?.48f:.68f)*Clack(Age,.80f)
                +Weight*(Running?.96f:.72f)+Scuff*(Running?.16f:.38f);
            PCM[I]=int16(18500.f*FMath::Clamp(Mix,-1.f,1.f));
        }
        return PCM;
    }

    // Two stages of damping through the boards and joists. Preserve the
    // heel's low impact, but let very little of the dry sole reach the cellar.
    TArray<int16> VesperRun(bool Right,int32 Take)
    {
        auto Dry=VesperFootstep(Right,Take);
        TArray<int16> Out;
        Out.SetNumZeroed(VesperRate/2);
        float Bass=0.f,Mid=0.f;
        for(int I=0;I<Out.Num();++I)
        {
            const float T=float(I)/VesperRate;
            const float Source=Dry.IsValidIndex(I)?Dry[I]:0.f;
            Mid+=.152f*(Source-Mid);
            Bass+=.057f*(Mid-Bass);
            const float Envelope=FMath::SmoothStep(0.f,.009f,T)*FMath::Exp(-(19.f+2.f*Take)*T);
            const float Thud=FMath::Sin(((Right?518.f:473.f)+19.f*(Take-1))*T-47.f*T*T);
            float Mix=.48f*Mid+1.15f*Bass+4250.f*Envelope*Thud;
            if(I>868) Mix+=.21f*Out[I-869];
            if(I>1482) Mix-=.14f*Out[I-1483];
            Out[I]=int16(FMath::Clamp(Mix,-32000.f,32000.f));
        }
        return Out;
    }

    // A loaded plank slips against its nails in short bursts. The slips
    // crowd together as the board bends and separate again as it settles.
    TArray<int16> VesperBoard(int32 Take)
    {
        FRandomStream Grain(4567+2017*Take);
        TArray<int16> Out;
        Out.SetNumZeroed(VesperRate/3);
        const float Span=.166f+.045f*Take;
        for(float T=0.f;T<Span;)
        {
            const float U=T/Span;
            const float Load=(.25f+.75f*FMath::Sin(UE_PI*U))*(.65f+.35f*FMath::Sin(21.f*U+.8f*Take));
            const float Strength=946.f*Load*Grain.FRandRange(.37f,1.25f);
            const float Pitch=(1.f+.135f*(Take-1))*Grain.FRandRange(.955f,1.045f);
            const int32 Start=int32((.037f+T)*VesperRate);
            if(Grain.FRand()>.06f)
            {
                for(int32 I=0;I<.028f*VesperRate && Start+I<Out.Num();++I)
                {
                    const float Age=float(I)/VesperRate;
                    const float A=UE_TWO_PI*Age*Pitch;
                    const float Wood=.42f*FMath::Sin(A*320.f)+FMath::Sin(A*561.f)
                        +.68f*FMath::Sin(A*873.f)+.18f*FMath::Sin(A*1450.f);
                    Out[Start+I]+=int16(Strength*Wood*FMath::Exp(-157.f*Age));
                }
            }
            const float Interval=.0019f+.014f*FMath::Pow(1.f-U,4.f)+.019f*FMath::Pow(U,7.f);
            T+=Interval*Grain.FRandRange(.84f,1.17f);
        }
        return Out;
    }

    TArray<int16> VesperShutter(bool Right)
    {
        FRandomStream Noise(Right?885:272);
        TArray<int16> PCM;
        PCM.SetNumUninitialized(VesperRate*9/10);
        float Low=0.f,Mid=0.f,Phase=0.f;
        const float Pitch=Right?.93f:1.086f;
        for(int I=0;I<PCM.Num();++I)
        {
            const float T=float(I)/VesperRate;
            const float Grain=Noise.FRandRange(-1.f,1.f);
            Low+=.066f*(Grain-Low);
            Mid+=.39f*(Grain-Mid);
            const float Swing=FMath::Sin(UE_PI*FMath::Min(1.f,T/.465f));
            Phase+=2.f*UE_PI*Pitch*(168.f+69.f*Swing+16.f*FMath::Sin(T*53.f)+64.f*Mid)/VesperRate;
            const float Hinge=FMath::Sin(Phase)+.44f*FMath::Sin(2.03f*Phase);
            float Mix=Swing*Swing*(.064f*Hinge+.13f*Mid+.25f*Low);
            auto Knock=[&](float Contact,float Strength)
            {
                const float U=T-Contact;
                if(U<0.f) return;
                const float A=2.f*UE_PI*Pitch*U;
                const float Wood=.32f*FMath::Sin(132.f*A)+.18f*FMath::Sin(241.f*A);
                const float Ring=FMath::Sin(716.f*A)+.41f*FMath::Sin(1173.f*A);
                Mix+=Strength*FMath::SmoothStep(0.f,.003f,U)*
                    ((Wood+1.26f*Low)*FMath::Exp(-24.f*U)+.68f*Mid*FMath::Exp(-56.f*U)
                     +.053f*Ring*FMath::Exp(-15.f*U));
            };
            Knock(.477f,1.f);
            Knock(.523f,.33f);
            Knock(.595f,Right?.40f:.15f);
            PCM[I]=int16(22400.f*FMath::Clamp(Mix,-1.f,1.f));
        }
        return PCM;
    }

    const TArray<int16>& VesperShoe(bool Right)
    {
        static const TArray<int16> Shoes[]={VesperFootstep(false),VesperFootstep(true)};
        return Shoes[Right];
    }

    void VesperSound(AActor* Owner,const TArray<int16>& PCM,FVector At,bool Overhead,float Pitch=1.f,
                     float Gain=1.f,float Falloff=0.f)
    {
        auto* Audio=NewObject<UAudioComponent>(Owner);
        Audio->SetAutoActivate(false);
        Audio->bAutoDestroy=true;
        Audio->bStopWhenOwnerDestroyed=true;
        Audio->bAllowSpatialization=true;
        Audio->SetOverrideAttenuation(true);
        FSoundAttenuationSettings Room;
        Room.bSpatialize=true;
        Room.bAttenuate=true;
        Room.AttenuationShapeExtents=FVector(Overhead?250.:176.,0.,0.);
        Room.FalloffDistance=Falloff>0.f?Falloff:(Overhead?1120.f:845.f);
        Audio->SetAttenuationOverrides(Room);
        Audio->SetWorldLocation(At);
        auto* Wave=NewObject<USoundWaveProcedural>(Audio);
        Wave->SetSampleRate(VesperRate);
        Wave->NumChannels=1;
        Wave->bLooping=false;
        Wave->Duration=float(PCM.Num())/VesperRate;
        Wave->QueueAudio(reinterpret_cast<const uint8*>(PCM.GetData()),PCM.Num()*sizeof(int16));
        Audio->SetSound(Wave);
        Audio->RegisterComponent();
        Audio->SetPitchMultiplier(Pitch);
        Audio->SetVolumeMultiplier(Gain);
        Audio->Play();
        Audio->StopDelayed(Wave->Duration/Pitch);
    }
}

void UVesperStreet::WatchingSteps()
{
    if(!GetWorld()->AllowAudioPlayback()) return;
    // A lighter approach and a planted foot. Keep both contacts on one
    // spatial voice so the spacing holds even if a frame takes too long.
    auto Pair=[](bool Right)
    {
        TArray<int16> Steps=VesperShoe(!Right);
        for(int16& Sample:Steps) Sample=int16(Sample*.91f);
        Steps.SetNumZeroed(VesperRate*44/100);
        Steps.Append(VesperShoe(Right));
        // Short reflections from the facing stone walls. Work backwards
        // so only the dry signal contributes to each reflection.
        for(int32 I=Steps.Num()-1;I>=277;--I)
        {
            float Sample=Steps[I]+.24f*Steps[I-277];
            if(I>=526) Sample-=.16f*Steps[I-526];
            if(I>=907) Sample+=.105f*Steps[I-907];
            Steps[I]=int16(FMath::Clamp(Sample,-32767.f,32767.f));
        }
        return Steps;
    };
    static const TArray<int16> Pairs[]={Pair(false),Pair(true)};
    const float Pitch=.93f+.025f*(Path.Corner%6);
    VesperSound(GetOwner(),Pairs[Lean>0.],Feet*WorldScale,false,Pitch,.75f,3750.f);
}

void UVesperStalker::Step(bool Right,bool Running)
{
    if(!GetWorld()->AllowAudioPlayback()) return;
    const FVector Boot=GetComponentSpaceTransforms()[Legs[Right?1:0].Foot].GetLocation();
    const FVector At=GetComponentTransform().TransformPosition(Boot);
    if(Running)
    {
        static const TArray<int16> Takes[][2]={
            {VesperRun(false,0),VesperRun(true,0)},
            {VesperRun(false,1),VesperRun(true,1)},
            {VesperRun(false,2),VesperRun(true,2)}};
        const auto& Contact=Contacts[Footfalls];
        VesperSound(GetOwner(),Takes[Contact.Take][Right],At,true,Contact.Pitch,Contact.Gain);
        // Only the two loose boards on the way to the window flex audibly.
        // Keep each creak at the contact point after the boot has moved on.
        if(Footfalls==1 || Footfalls==3)
        {
            static const TArray<int16> Boards[]={VesperBoard(0),VesperBoard(1),VesperBoard(2)};
            VesperSound(GetOwner(),Boards[Contact.Take],At,true,Contact.Pitch,Contact.Gain);
        }
    }
    else VesperSound(GetOwner(),VesperShoe(Right),At,false);
}

void UVesperStalker::DoorThud()
{
    if(!GetWorld()->AllowAudioPlayback()) return;
    // A heavy frame resonance, then the shorter rattle of the iron catch.
    static const TArray<int16> Slam=[]()
    {
        TArray<int16> PCM;
        PCM.SetNumUninitialized(VesperRate*7/10);
        FRandomStream Noise(7945);
        float Wood=0.f,Floor=0.f;
        for(int I=0;I<PCM.Num();++I)
        {
            const float T=float(I)/VesperRate;
            Wood+=.115f*(Noise.FRandRange(-1.f,1.f)-Wood);
            const float A=T*UE_TWO_PI;
            const float Frame=(.51f*FMath::Sin(67.f*A)+.23f*FMath::Sin(127.f*A))*FMath::Exp(-13.f*T);
            float Sound=FMath::SmoothStep(0.f,.005f,T)*(Frame+(Wood*1.56f+.19f*FMath::Sin(243.f*A))*FMath::Exp(-31.f*T));
            for(float Delay:{.057f,.093f})
            {
                const float U=T-Delay;
                if(U>0.f) Sound+=FMath::Exp(-54.f*U)*(Wood+.12f*FMath::Sin(UE_TWO_PI*690.f*U));
            }
            if(I>1344) Sound+=.17f*PCM[I-1345]/24000.f;
            Floor+=.14f*(Sound-Floor);
            PCM[I]=int16(21100.f*FMath::Clamp(Floor,-1.f,1.f));
        }
        return PCM;
    }();
    const auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
    const auto* Door=Mode->OccupiedHome();
    if(Door) VesperSound(GetOwner(),Slam,Door->Inside(.06,Door->Jamb(),1.05)*WorldScale,true);
}

void UVesperStalker::ShutterSound(bool Right)
{
    if(!GetWorld()->AllowAudioPlayback()) return;
    static const TArray<int16> Takes[]={VesperShutter(false),VesperShutter(true)};
    const FVector At=FVector(.16,Right?2.056:.724,1.6)*WorldScale;
    VesperSound(GetOwner(),Takes[Right?1:0],GetOwner()->GetActorTransform().TransformPosition(At),true);
}

// The basement visit ends the freeze rule. As with CourtWatch, eyes and
// shoulders lead a planted pair of steps. Re-evaluate after both feet land.
void UVesperStalker::WatchStairs(FVector Camera,double Dt,bool Track)
{
    const FVector Target=GetOwner()->GetActorTransform().InverseTransformPosition(Camera)-Landing;
    const FRotator Sightline=(Target-VesperUp*179.).Rotation();
    const double Goal=Track?Sightline.Yaw:10.;
    const double Gap=FMath::FindDeltaAngleDegrees(GetRelativeRotation().Yaw,Goal);
    if(TurnBy==0.)
    {
        Waiting=FMath::Abs(Gap)>39.?Waiting+Dt:0.;
        if(Waiting>(FMath::Abs(Gap)>165.?.18:.08))
        {
            StartYaw=GetRelativeRotation().Yaw;
            TurnBy=FMath::Clamp(Gap,-76.,76.);
            Progress=Waiting=0.;
        }
    }
    const double Turn=FMath::Abs(Gap)>158. && FMath::Abs(LookYaw)>8.?FMath::Sign(LookYaw)*FMath::Abs(Gap):Gap;
    auto Ease=[Dt](double Now,double Want,double Rate,double Limit)
    {
        return Now+FMath::Clamp((Want-Now)*(1.-FMath::Exp(-Rate*Dt)),-Limit*Dt,Limit*Dt);
    };
    Shoulders=Ease(Shoulders,FMath::Clamp(.42*Turn,-24.,24.),5.2,85.);
    LookYaw=Ease(LookYaw,FMath::Clamp(.85*(Turn-Shoulders),-46.,46.),7.5,155.);
    LookPitch=Ease(LookPitch,Track?FMath::Clamp(.71*Sightline.Pitch,-29.,14.):-12.,6.5,95.);
    if(TurnBy==0.)
    {
        StartYaw=GetRelativeRotation().Yaw;
        Progress=1.;
    }
    Pivot(FMath::Min(1.,Progress+Dt/(.49+.0025*FMath::Abs(TurnBy))));
}

void UVesperStalker::TickComponent(float Dt,ELevelTick Type,FActorComponentTickFunction* Tick)
{
    Super::TickComponent(Dt,Type,Tick);
    auto* PC=Cast<ARoamController>(GetWorld()->GetFirstPlayerController());
    auto* Walker=PC?PC->GetCharacter():nullptr;
    if(!Walker || !Grin || Dt<=0.f || PC->IsMapOpen() || PC->IsSettingsOpen()) return;

    const double Delta=FMath::Min(double(Dt),.085);
    const FTransform Room=GetOwner()->GetActorTransform();
    const FVector Feet=Walker->GetActorLocation()-VesperUp*Walker->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    const bool Inside=PC->Room()==EOrraRoom::Wynd;
    const FVector P=Room.InverseTransformPosition(Feet)/WorldScale;
    const bool Below=Inside && P.Z< -2.46;
    FVector Camera;
    FRotator View;
    PC->GetPlayerViewPoint(Camera,View);
    if(Arrived)
    {
        const bool OnStairs=P.X>=Vesper::Head && P.X<=Vesper::Foot && P.Y>=Vesper::Left && P.Y<=Vesper::Right;
        WatchStairs(Camera,Delta,Inside && (!Below || OnStairs));
        Follow(Camera,Delta);
        return;
    }
    if(RunTime>=0.)
    {
        // A sprint back can beat the full run. Finish out of sight as
        // the player rounds the stone cheek, before the hatch is visible.
        const bool Returning=P.X>Vesper::Foot-.45 && P.Y>Vesper::Left+.18;
        RunToWindow(Delta,Returning);
        Follow(Camera,Delta);
        return;
    }
    const double FaceYaw=Room.InverseTransformVectorNoScale(Camera-GetComponentLocation()).Rotation().Yaw;
    const double Angle=FMath::FindDeltaAngleDegrees(GetRelativeRotation().Yaw,FaceYaw);

    // Only request projection and occlusion tests when a change is possible.
    const bool CanTurn=Inside && P.Z>-.1 && TurnBy==0. && FMath::Abs(Angle)>24.;
    const bool InWorkshop=Inside && Vesper::InWorkshop(P);
    if(InWorkshop || CanTurn)
    {
        auto* Local=PC->GetLocalPlayer();
        FSceneViewProjectionData Data;
        if(Local && Local->ViewportClient && Local->ViewportClient->Viewport &&
           Local->GetProjectionData(Local->ViewportClient->Viewport,Data))
        {
            FConvexVolume Field;
            GetViewFrustumBounds(Field,Data.ComputeViewProjectionMatrix(),true);
            auto Seen=[&](FVector Base)
            {
                if(!Field.IntersectBox(Base+VesperUp*98.,FVector(43.,43.,102.))) return false;
                const FVector Side=(VesperUp^(Camera-Base).GetSafeNormal2D())*27.;
                for(double H:{177.,119.,54.,13.})
                    for(double S:{0.,-1.,1.})
                    {
                        const FVector Point=Base+VesperUp*H+Side*S;
                        if(Field.IntersectSphere(Point,27.) && !VesperBlocked(*PC,Camera/WorldScale,Point/WorldScale))
                            return true;
                    }
                return false;
            };
            const bool Hidden=!Seen(GetComponentLocation());
            Unseen=Hidden?Unseen+Delta:0.;
            if(Unseen>.105)
            {
                Unseen=0.;
                if(InWorkshop)
                {
                    TurnBy=0.;
                    StartYaw=GetRelativeRotation().Yaw;
                    Departure=GetRelativeLocation();
                    PlanFootfalls();
                    RunTime=0.;
                }
                else
                {
                    StartYaw=GetRelativeRotation().Yaw;
                    TurnBy=FMath::Clamp(Angle,-76.,76.);
                    Progress=0.;
                }
            }
        }
        else Unseen=0.;
    }
    else Unseen=0.;

    // A quick glance can catch the tail of a turn before the cellar visit.
    if(TurnBy!=0.)
        Pivot(FMath::Min(1.,Progress+Delta/(.49+.0025*FMath::Abs(TurnBy))));
    Follow(Camera,Delta);
}
