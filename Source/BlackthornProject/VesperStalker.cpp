#include "VesperStalker.h"
#include "Explorer.h"
#include "FigureSteps.h"
#include "GroundsMode.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/AssetManager.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StreamableManager.h"
#include "Engine/World.h"
#include "UnrealClient.h"
#include "Algo/Reverse.h"

UVesperStalker::UVesperStalker()
{
    PrimaryComponentTick.bCanEverTick=true;
    PrimaryComponentTick.TickGroup=TG_PostUpdateWork;
    Review=FParse::Param(FCommandLine::Get(),TEXT("ValeVesperCheck"));
}

namespace
{
    using Survey::WorldScale;
    const FVector VesperUp=FVector::UpVector;
    constexpr double Spacing=.20;

    bool Blocked(ARoamController& PC,FVector From,FVector To)
    {
        FCollisionQueryParams Query(SCENE_QUERY_STAT(VesperSight),false,PC.GetPawn());
        return PC.GetWorld()->LineTraceTestByChannel(From*WorldScale,To*WorldScale,ECC_Visibility,Query);
    }

    // Only accept a dry, walkable floor with clearance for the cloak.
    bool Floor(ARoamController& PC,FVector& Point)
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

    double Ease(double T)
    {
        T=FMath::Clamp(T,0.,1.);
        return T*T*(3.-2.*T);
    }
}

FVector UVesperStalker::FRoute::At(double Metres) const
{
    const double T=FMath::Clamp(Metres,0.,Length)/Spacing;
    const int32 I=FMath::Min(FMath::FloorToInt(T),Points.Num()-2);
    return FMath::Lerp(Points[I],Points[I+1],T-I);
}

bool UVesperStalker::Covered(ARoamController& PC,FVector P) const
{
    const FVector Shoulder=(VesperUp^(Eye-P).GetSafeNormal2D())*.45;
    for(double Height:{1.72,1.09,.34})
        for(double Sign:{-1.,0.,1.})
            if(!Blocked(PC,Eye,P+VesperUp*Height+Shoulder*Sign)) return false;
    return true;
}

bool UVesperStalker::FRoute::Advance(ARoamController& PC,FVector& P,FVector Direction)
{
    FVector Next=P+Direction*Spacing;
    if(!Floor(PC,Next) || FMath::Abs(Next.Z-P.Z)>.205) return false;
    Points.Add(Next);
    P=Next;
    return true;
}

bool UVesperStalker::Ready()
{
    if(Mesh) return true;
    static const FSoftObjectPath Take(TEXT("/Game/Figures/ValeWatcher_Steps.ValeWatcher_Steps"));
    static const FSoftObjectPath Portrait(TEXT("/Game/Workshop/ValeVesperFace.ValeVesperFace"));
    if(!Loading)
        Loading=UAssetManager::GetStreamableManager().RequestAsyncLoad(TArray<FSoftObjectPath>{Take,Portrait});
    if(Loading && !Loading->HasLoadCompleted()) return false;
    Clip=Cast<UFigureSteps>(Take.ResolveObject());
    UStaticMesh* Head=Cast<UStaticMesh>(Portrait.ResolveObject());
    if(!Head || !Clip || !Clip->Body || Clip->IdleFrames<=0 || Clip->WalkFrames<=120 ||
       Clip->Body->GetRefSkeleton().GetNum()*(Clip->IdleFrames+Clip->WalkFrames+Clip->Carvings)!=Clip->Samples.Num())
    {
        UE_LOG(LogTemp,Error,TEXT("BLACKTHORN_MISSING Vesper watcher, portrait or walk samples"));
        if(Review) FPlatformMisc::RequestExit(false);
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

bool UVesperStalker::ChooseCorner(ARoamController& PC)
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
    double Best=-DBL_MAX;
    FRoute Choice;
    for(int32 I=0;I<Plots.Num();++I)
    {
        const auto& Plot=Plots[I];
        if(Plot.HalfDepth!=4.5 || FVector::DistSquared2D(Eye,Plot.Origin)>30.*30.) continue;
        for(int32 End=0;End<4;++End)
        {
            const FVector Front=Plot.Face*((End&1)?-1.:1.);
            const FVector Side=(VesperUp^Plot.Face)*((End&2)?-1.:1.);
            const FVector Corner=Plot.Origin+Front*Plot.HalfDepth+Side*Plot.HalfWidth;
            const FVector View=Eye-Corner;
            const double Range=View.Size2D();
            if(Range<5.6 || Range>22.) continue;
            const double F=View|Front,S=View|Side;
            if(F*S>=0.) continue;
            const FVector Along=F>0.?Front:Side, Clear=F>0.?Side:Front;
            const double Ratio=-(View|Along)/(View|Clear);
            if(Ratio>2.9) continue;
            const FVector Ray=Corner+VesperUp*1.67-Eye;
            const double Depth=Ray|Look;
            if(Depth<=0. || FMath::Abs(Ray|(Look^Right))>Depth*Height+.8) continue;
            const double Sideways=FMath::Abs(Ray|Right)/(Depth*Width);
            if(Sideways>1.07) continue;

            const int32 Key=I*4+End;
            // On the move, favour a corner the walker will still be able
            // to see when the lean finishes, about a second from now.
            const FVector Predicted=Eye+PC.GetPawn()->GetVelocity()/WorldScale;
            const double Ahead=FVector::Dist2D(Predicted,Corner);
            if(Ahead<4.9) continue;
            const double Score=Chance.FRandRange(0.f,.38f)-FMath::Abs(Sideways-.71)*1.7
                -.088*FMath::Abs(Ahead-9.)-(Key==Path.Corner?2.7:0.);
            if(Score<=Best) continue;
            const double Hand=((VesperUp^View)|Along)>0.?1.:-1.;
            for(double Offset:{.62,1.04,.46,1.55})
            {
                const FVector Tangent=Corner+(Clear-Along*Ratio)*Offset;
                // Allow the head to lead while keeping the far shoulder in shadow.
                const FVector Lip=Tangent-Along*(.19*FMath::Sqrt(1.+Ratio*Ratio));
                FVector P=Lip;
                if(!Floor(PC,P)) continue;
                const FVector Probe=P+VesperUp*1.69, Outside=(VesperUp^View.GetSafeNormal2D())*Hand;
                if(Blocked(PC,Eye,Probe+Outside*.30) || !Blocked(PC,Eye,P+VesperUp*1.12+Outside*.12)) continue;
                FRoute Route;
                Route.Corner=Key;
                Route.Points.Add(P);
                // Sample the entire escape first. No teleport through an
                // adjoining building, down a plinth or over a retaining wall.
                while(Route.Points.Num()<22 && Route.Advance(PC,P,-Along)) {}
                Route.Length=(Route.Points.Num()-1)*Spacing;
                if(Route.Length<1. || !Covered(PC,P)) continue;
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
    Distance=FMath::Max(0.,Path.Length-1.35);
    while(Distance>0. && !Covered(PC,Path.At(Distance))) Distance=FMath::Max(0.,Distance-Spacing);
    Feet=Path.At(Distance);
    Yaw=(Eye-Feet).Rotation().Yaw;
    Observer=Eye;
    Gait=Motion=Age=Closing=0.;
    Phase=EPhase::Peek;
    Delay=Chance.FRandRange(6.f,10.f);
    Mesh->SetWorldScale3D(FVector(1.,Lean,1.));
    Animate(0.);
    Mesh->SetVisibility(true);
    Catchlight->SetVisibility(true);
    return true;
}

void UVesperStalker::Animate(double Dt)
{
    auto& Out=Mesh->BoneSpaceTransforms;
    const int32 Count=Out.Num();
    const double Idle=FMath::Fmod(Time*24.,double(Clip->IdleFrames));
    // The watcher's measured right-left-right supports. Distance drives the
    // take, so slowing down or backing into cover also slows the footfalls.
    const double Step=Clip->IdleFrames+82.+38.*(Gait-FMath::FloorToDouble(Gait));
    auto Sample=[&](double FrameAt,int32 Joint,int32 Limit)
    {
        const int32 I=FMath::FloorToInt(FrameAt);
        FTransform Value;
        Value.Blend(Clip->Samples[I*Count+Joint],Clip->Samples[((I+1)%Limit)*Count+Joint],FrameAt-I);
        return Value;
    };
    Out[0]=FTransform::Identity;
    for(int32 I=1;I<Count;++I)
        Out[I].Blend(Sample(Idle,I,Clip->IdleFrames),Sample(Step,I,Clip->IdleFrames+Clip->WalkFrames),Motion);

    const FRotator Aim=(Eye-Feet-VesperUp*1.68).Rotation();
    const FVector Along=Path.At(Distance+.13)-Path.At(Distance-.13);
    const double Turn=FMath::FindDeltaAngleDegrees(Aim.Yaw,Along.Rotation().Yaw);
    const double Target=Aim.Yaw+FMath::Clamp(Turn,-94.,94.)*Motion;
    Yaw=FMath::FixedTurn(Yaw,Target,Dt*218.);
    auto Rotate=[&](FName Bone,FRotator Angle)
    {
        FTransform& Joint=Out[Mesh->GetBoneIndex(Bone)];
        Joint.SetRotation(Angle.Quaternion()*Joint.GetRotation());
    };
    const double Watch=FMath::Clamp(FMath::FindDeltaAngleDegrees(Yaw,Aim.Yaw),-78.,78.)*Lean;
    const double Reach=1.-Motion;
    Rotate(TEXT("Spine"),FRotator(-4.*Reach,Watch*.30,6.*Reach));
    Rotate(TEXT("Head"),FRotator(Aim.Pitch+3.,Watch*.7,-3.*Reach));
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
    Portrait*=Mesh->GetComponentTransform();
    if(!Night) Neutral->SetWorldTransform(Portrait);
    Neutral->SetVisibility(!Night);
    Face=Portrait.GetLocation()/WorldScale+VesperUp*.11;
    const FVector Forward=(Eye-Feet).GetSafeNormal2D();
    const FVector Bounce=Face+Forward*.79+(VesperUp^Forward)*(.45*Lean)+VesperUp*.34;
    Catchlight->SetWorldLocation(Bounce*WorldScale);
    Catchlight->SetLightColor(Night?FLinearColor(.57f,.72f,1.f):FLinearColor(1.f,.83f,.69f),false);
    Catchlight->SetIntensity(Night?5.2f:3.7f);
}

void UVesperStalker::Hide(double Seconds)
{
    if(Mesh) Mesh->SetVisibility(false);
    if(Neutral) Neutral->SetVisibility(false);
    if(Catchlight) Catchlight->SetVisibility(false);
    Phase=EPhase::Waiting;
    Delay=Seconds;
}

void UVesperStalker::Update(ARoamController& PC,double Dt)
{
    Time+=Dt;
    if(Phase==EPhase::Waiting)
    {
        Delay-=Dt;
        if(Delay<=0. && !ChooseCorner(PC)) Delay=Chance.FRandRange(.44f,.88f);
        return;
    }

    Age+=Dt;
    const FVector Toward=(Face-Eye).GetSafeNormal();
    const double Range=FVector::Dist2D(Feet,Eye);
    const double Alignment=Look|Toward;
    // Looking at him, even at length, is safe. Only count progress toward
    // him while facing him, so looking away and back leaves him in place.
    const double Advance=(Eye-LastEye)|Toward.GetSafeNormal2D();
    const bool Approaching=Alignment>.91 && !Blocked(PC,Eye,Face);
    Closing=Approaching?FMath::Max(0.,Closing+Advance-Dt*.18):0.;
    const bool Pursued=Closing>.28 || Range<4.2;
    if(Phase==EPhase::Peek)
    {
        // Withdraw before a sidestep exposes his torso. Once the walker
        // has moved on he can choose a different corner out of sight.
        const FVector Outside=(VesperUp^(Eye-Feet).GetSafeNormal2D())*Lean;
        const bool Exposed=!Blocked(PC,Eye,Feet+VesperUp*1.12+Outside*.10);
        const bool Passed=Age>Delay && FVector::Dist2D(Observer,Eye)>4. &&
                          (Alignment<.55 || Blocked(PC,Eye,Face));
        if(Pursued || Exposed || Passed || Range>25.)
        {
            if(Review)
            {
                Chased=Pursued && Closing>.28;
                UE_LOG(LogTemp,Display,TEXT("VESPER_RETREAT frame=%d pursuit=%d exposed=%d range=%.1f"),
                       Frame,Pursued,Exposed,Range);
            }
            Phase=EPhase::Retreat;
            Age=0.;
        }
    }
    const bool Flee=Phase==EPhase::Retreat;
    const double Goal=Flee?0.:Path.Length;
    // A small slip back into shadow at a distance, a fast retreat up close.
    const double RetreatSpeed=.80+Ease((7.-Range)/4.)*2.10;
    const double Speed=Flee?RetreatSpeed:1.35;
    const double Before=Distance;
    Distance=FMath::FInterpConstantTo(Distance,Goal,Dt,Speed);
    Feet=Path.At(Distance);
    Gait+=(Distance-Before)/1.014;
    const double Weight=Ease(FMath::Abs(Goal-Distance)/(Flee?.44:.66));
    Motion=FMath::FInterpConstantTo(Motion,Weight,Dt,Flee?RetreatSpeed*1.9:3.65);
    Animate(Dt);

    if(Flee)
    {
        const bool Behind=Alignment<.32 && Range>1.;
        const bool Safe=Covered(PC,Feet);
        // If the player flanks him and cuts off the entire return path,
        // let him vanish at its far end instead of running in place.
        if(Safe || Behind || (Distance==0. && Age>3.))
        {
            if(Review) Escaped=Safe && Chased;
            if(Review) UE_LOG(LogTemp,Display,TEXT("VESPER_LOST frame=%d cover=%d offscreen=%d"),Frame,Safe,Behind);
            Hide(Chance.FRandRange(9.f,20.f));
        }
    }
}

void UVesperStalker::TickComponent(float Dt,ELevelTick Type,FActorComponentTickFunction* Tick)
{
    Super::TickComponent(Dt,Type,Tick);
    auto* PC=Cast<ARoamController>(GetWorld()->GetFirstPlayerController());
    if(!PC || !PC->GetPawn()) return;
    LastEye=Eye;
    FRotator View;
    PC->GetPlayerViewPoint(Eye,View);
    Eye/=WorldScale;
    Look=View.Vector();
    const FVector Delta=Eye-Survey::TownPin()/WorldScale;
    const bool Away=Phase==EPhase::Away;
    if(PC->Room()!=EOrraRoom::Outside || PC->UsingDoor() || FMath::Abs(Delta.Z)>17. ||
       Delta.Size2D()>(Away?48.:55.) || (!Away && FVector::DistSquared(Eye,LastEye)>36.))
    {
        if(!Away)
        {
            Hide(0.);
            Phase=EPhase::Away;
        }
    }
    else if(!PC->IsMapOpen() && !PC->IsSettingsOpen())
    {
        if(Away)
        {
            Hide(Chance.FRandRange(1.6f,3.7f));
            LastEye=Eye;
        }
        if(Ready()) Update(*PC,FMath::Min(double(Dt),.1));
    }
    if(Review) Inspect(*PC);
}

// Drive only the first-person pawn. All decisions and visibility queries
// come from the running encounter, including the initial choice of cover.
void UVesperStalker::Inspect(ARoamController& PC)
{
    static const bool Stills=FParse::Param(FCommandLine::Get(),TEXT("FigureStills"));
    ++Frame;
    if(Frame<92 && FVector::Dist2D(Eye,Survey::TownPin()/WorldScale)<7.35)
        PC.GetPawn()->AddMovementInput(FRotator(0.,51.,0.).Vector());
    if(Phase==EPhase::Peek && Distance==Path.Length && !Reveal)
    {
        Reveal=Frame;
        WatchPoint=Feet;
        UE_LOG(LogTemp,Display,TEXT("VESPER_PEEK frame=%d key=%d range=%.2f"),Frame,Path.Corner,FVector::Dist2D(Feet,Eye));
    }
    if(Reveal)
    {
        const double N=Frame-Reveal;
        const double Aside=Ease((N-22.)/22.);
        const FRotator Aim=(Face-Eye-VesperUp*.08).Rotation();
        const double Turn=Lean*50.;
        FRotator Heading(3.,51.-Turn*Aside,0.);
        if(N>82.) Heading=FMath::Lerp(FRotator(3.,51.-Turn,0.),Aim,Ease((N-82.)/25.));
        if(Phase==EPhase::Peek || Phase==EPhase::Retreat)
            PC.SetControlRotation(Heading);
        // Use a long lens for expression checks without changing the
        // observer's position or the field of view in the gameplay reel.
        if(Stills && N==111.) PC.PlayerCameraManager->SetFOV(5.4f);
        if(Stills && N==138.) PC.PlayerCameraManager->UnlockFOV();
        if(N>=139. && N<171.) PC.GetPawn()->AddMovementInput(PC.GetControlRotation().Vector().GetSafeNormal2D());

        if(Phase==EPhase::Peek && N<=22.)
        {
            const double Alignment=Look|(Face-Eye).GetSafeNormal();
            const FVector FarShoulder=Feet+VesperUp*1.3-(VesperUp^(Eye-Feet).GetSafeNormal2D())*Lean*.22;
            Peered|=Mesh->IsVisible() && Alignment>.78 && Alignment<.98 &&
                    !Blocked(PC,Eye,Face) && Blocked(PC,Eye,FarShoulder);
        }
        if(N<=139.)
        {
            const bool Night=GetWorld()->GetAuthGameMode<AGroundsMode>()->GetSky()==Roam::ESky::Night;
            const FVector Scale=Mesh->BoneSpaceTransforms[Mesh->GetBoneIndex(TEXT("Head"))].GetScale3D();
            Expression&=Neutral->IsVisible()==!Night && Scale.Equals(Night?FVector::OneVector:FVector::ZeroVector);
            Held&=Phase==EPhase::Peek && Mesh->IsVisible() && Feet.Equals(WatchPoint,.001) &&
                  Blocked(PC,Eye,Feet+VesperUp*1.12);
            LookedAway|=(Look|(Face-Eye).GetSafeNormal())<.50;
            LookedBack|=LookedAway && (Look|(Face-Eye).GetSafeNormal())>.99 && !Blocked(PC,Eye,Face);
            if(FParse::Param(FCommandLine::Get(),TEXT("VesperCycle")))
            {
                auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
                if(N==38.) Mode->SetSky(Roam::ESky::Night);
                if(N==77.) Mode->SetSky(Roam::ESky::Overcast);
                if(N==113.) Mode->SetSky(Roam::ESky::Sunrise);
            }
        }
        if(Escaped) StayedHidden&=!Mesh->IsVisible() && !Neutral->IsVisible();
    }
    const int32 Shot=Frame-30;
    if(Shot>=0 && Shot<300 && (!Stills || Shot%15==0))
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Vesper%03d.png"),Shot),false,false);
    if(Shot==300) PC.GetPawn()->TeleportTo(Survey::MarketSpawn(),Survey::MarketView(),false,false);
    if(Shot==306)
    {
        const bool Away=Phase==EPhase::Away && Mesh && !Mesh->IsVisible();
        const bool Good=Peered && Held && LookedBack && Expression && Chased && Escaped && StayedHidden && Away;
        UE_LOG(LogTemp,Display,TEXT("VESPER_REVIEW %s peek=%d planted=%d return=%d face=%d pursuit=%d covered=%d cooldown=%d exit=%d"),
            Good?TEXT("PASS"):TEXT("FAIL"),Peered,Held,LookedBack,Expression,Chased,Escaped,StayedHidden,Away);
        FPlatformMisc::RequestExit(false);
    }
}
