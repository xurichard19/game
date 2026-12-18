#include "VillageWalk.h"
#include "FigureSteps.h"
#include "Survey.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "GameFramework/PlayerController.h"
#include "UnrealClient.h"

namespace
{
    constexpr double SampleRate=30.;
    constexpr int32 FilmFrames=450, Block=180;
    constexpr int32 Groups[]={0,1,1,0,1,0,0,1};
    const FVector Bridge(Survey::StartNorth,Survey::StartEast,10.);
    const FVector Deck=Bridge+FVector(0.,-9.,.009);

    double Fade(double T)
    {
        T=FMath::Clamp(T,0.,1.);
        return T*T*(3.-2.*T);
    }
}

void AVillageWalk::Prepare()
{
    Bench=FParse::Param(FCommandLine::Get(),TEXT("VillageBench"));
    Stills=FParse::Param(FCommandLine::Get(),TEXT("VillageStills"));
    const double Start=FPlatformTime::Seconds();
    Paving=LoadObject<UFigurePaving>(nullptr,TEXT("/Game/Figures/VillageFooting.VillageFooting"));
    if(!Paving || Paving->Heights.Num()!=UFigurePaving::RoadSamples)
    {
        UE_LOG(LogTemp,Error,TEXT("BLACKTHORN_MISSING VillageFooting"));
        return;
    }
    LoadBodies();
    UE_LOG(LogTemp,Display,TEXT("VILLAGE_WALK bodies=%d load_ms=%.2f"),Bodies.Num(),1000.*(FPlatformTime::Seconds()-Start));
}

FString AVillageWalk::ClipPath(int32 Index)
{
    static const TCHAR* Names[]={TEXT("ValeIain"),TEXT("ValeDonnchadh"),TEXT("ValeMairi")};
    return FString::Printf(TEXT("/Game/Figures/%s_Steps.%s_Steps"),Names[Index],Names[Index]);
}

void AVillageWalk::LoadBodies()
{
    for(int32 I=0;I<3;++I)
    {
        const FString Path=ClipPath(I);
        auto* Set=LoadObject<UFigureSteps>(nullptr,*Path);
        if(!Set || !Set->Body || Set->WalkFrames<2 || Set->IdleFrames<2 || Set->Carvings<4 || (Set->Carvings%2)!=0 || Set->Stride<=0.)
        {
            UE_LOG(LogTemp,Error,TEXT("BLACKTHORN_MISSING %s"),*Path);
            break;
        }
        auto* Mesh=NewObject<UPoseableMeshComponent>(this);
        Mesh->SetCanEverAffectNavigation(false);
        Mesh->SetGenerateOverlapEvents(false);
        Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Mesh->SetMobility(EComponentMobility::Movable);
        Mesh->SetSkinnedAssetAndUpdate(Set->Body);
        Mesh->SetBoundsScale(1.16f);
        Mesh->SetCastContactShadow(true);
        Mesh->SetCullDistance(3800.f);
        if(Street) Mesh->SetVisibility(false);
        if(!Street) Mesh->SetWorldLocationAndRotation(Deck*Survey::WorldScale,FRotator(0.,90.,0.));
        Mesh->RegisterComponent();
        Mesh->SetComponentTickEnabled(false);
        const int32 Bones=Mesh->GetBoneSpaceTransforms().Num();
        FStance& Bind=Stances[Bodies.Num()];
        Bind.Pelvis=Mesh->GetBoneIndex(TEXT("pelvis"));
        bool Valid=Bind.Pelvis!=INDEX_NONE;
        for(int32 Side=0;Side<2;++Side)
        {
            auto Bone=[&](const TCHAR* Part)
            {
                const int32 J=Mesh->GetBoneIndex(FName(*(FString(Part)+(Side?TEXT(".R"):TEXT(".L")))));
                Valid&=J!=INDEX_NONE;
                return J;
            };
            Bind.Legs[Side]={Bone(TEXT("thigh")),Bone(TEXT("shin")),Bone(TEXT("foot")),Bone(TEXT("toe"))};
        }
        if(!Valid || !Bones || Set->Samples.Num()!=(Set->IdleFrames+Set->WalkFrames+Set->Carvings)*Bones)
        {
            UE_LOG(LogTemp,Error,TEXT("VILLAGE_WALK FAIL %s track count"),*Path);
            Mesh->DestroyComponent();
            break;
        }
        Clips.Add(Set);
        Bodies.Add(Mesh);
    }
}

void AVillageWalk::Detail(UPoseableMeshComponent& Mesh,double Distance)
{
    // Keep the beard and fringe at arm's length. Hysteresis avoids
    // changing meshes repeatedly with camera bob at a boundary.
    const int32 Current=Mesh.GetPredictedLODLevel();
    constexpr double Cutoffs[]={5.7,8.1,13.8};
    int32 Level=0;
    while(Level<3 && Distance>Cutoffs[Level]+(Current>Level?-.19:.19)) ++Level;
    if(Mesh.GetForcedLOD()!=Level+1) Mesh.SetForcedLOD(Level+1);
    Mesh.UpdateLODStatus();
}

void AVillageWalk::Pose(int32 Index,int32 First,int32 Frames,double Sample)
{
    UPoseableMeshComponent& Mesh=*Bodies[Index];
    auto& Out=Mesh.BoneSpaceTransforms;
    Clips[Index]->Loop(First,Frames,Sample,Out.Num()).Write(Out);
    FitBoots(Index,Out);
    Mesh.MarkRefreshTransformDirty();
    Mesh.RefreshBoneTransforms();
}

// Bilinear samples of the top faces. A sole bridges the narrow joints
// between the flags, so ignore the bottom of the joint within one cell.
double UFigurePaving::BridgeHeight(const FVector& Point) const
{
    constexpr int32 W=UFigurePaving::Columns,H=UFigurePaving::Rows;
    const double X=(Point.X-Bridge.X)/UFigurePaving::Spacing+.5*(W-1);
    const double Y=(Point.Y-Bridge.Y-UFigurePaving::BridgeStart)/UFigurePaving::Spacing;
    const int32 I=FMath::FloorToInt(X),J=FMath::FloorToInt(Y);
    if(I<1 || I>=W-2 || J<1 || J>=BridgeStrips*(H-1)-2) return Deck.Z;
    auto Top=[&](int32 A,int32 B)
    {
        int16 Best=-15;
        for(int32 Row=B-1;Row<=B+1;++Row)
        {
            const int32 Cell=(Row+Row/(H-1))*W+A;
            for(int32 D=-1;D<=1;++D) Best=FMath::Max(Best,Heights[Cell+D]);
        }
        return Best*.001;
    };
    return Bridge.Z+FMath::Lerp(FMath::Lerp(Top(I,J),Top(I+1,J),X-I),
                                FMath::Lerp(Top(I,J+1),Top(I+1,J+1),X-I),Y-J);
}

double AVillageWalk::Height(const FVector& Point) const
{
    return Paving->BridgeHeight(Point);
}

void AVillageWalk::FitBoots(int32 Index,TArrayView<FTransform> Bones)
{
    // Work in metres in mesh space. Keep the captured boot orientation,
    // knee plane and segment lengths. Only the ground beneath them changes.
    const FStance& Bind=Stances[Index];
    const FTransform& World=Bodies[Index]->GetComponentTransform();
    auto Local=[&](int32 J)
    {
        FTransform T=Bones[J];
        T.ScaleTranslation(1./Survey::WorldScale);
        return T;
    };
    const FTransform Pelvis=Local(Bind.Pelvis)*Local(0);
    struct FSupport
    {
        FTransform Thigh,Shin,Foot;
        double Load,Offset,Clearance,DistanceToStone;
    };
    FSupport Support[2];
    double Sum=0.,Shift=0.;
    for(int32 Side=0;Side<2;++Side)
    {
        const FLeg& Leg=Bind.Legs[Side];
        FSupport& S=Support[Side];
        S.Thigh=Local(Leg.Hip)*Pelvis;
        S.Shin=Local(Leg.Knee)*S.Thigh;
        S.Foot=Local(Leg.Ankle)*S.Shin;
        const FTransform Toe=Local(Leg.Toe)*S.Foot;
        const double Bottom=Local(Leg.Toe).GetTranslation().Z-.002;
        double Gap=1.,Lowest=1.;
        auto Probe=[&](FVector P)
        {
            const FVector Q=World.GetTranslation()/Survey::WorldScale+World.TransformVector(P);
            Gap=FMath::Min(Gap,Q.Z-Height(Q));
            Lowest=FMath::Min(Lowest,P.Z);
        };
        const double Sign=Side?1.:-1.;
        Probe(S.Foot.TransformPosition(FVector(-.066,-Sign*.009,Bottom)));
        Probe(S.Foot.TransformPosition(FVector(.03,Sign*.004,Bottom)));
        Probe(Toe.TransformPosition(FVector(.0,.0,-.002)));
        Probe(Toe.TransformPosition(FVector(.019,Sign*.003,-.0018)));
        Probe(Toe.TransformPosition(FVector(.071,Sign*.01,.010)));
        S.DistanceToStone=Gap;
        S.Clearance=Lowest;
        S.Load=1.-Fade((Lowest-.001)/.042);
        S.Offset=FMath::Clamp(Lowest-Gap-.001,-.017,.014);
        Sum+=S.Load;
        Shift+=S.Load*S.Offset;
    }
    Shift/=FMath::Max(Sum,1.);
    // Leave the swinging leg free and share the height change between
    // both hips in double support. Never hyperextend a trailing knee.
    for(const FSupport& S:Support)
    {
        if(S.Load<.001) continue;
        const FVector Upper=S.Shin.GetLocation()-S.Thigh.GetLocation();
        const FVector Lower=S.Foot.GetLocation()-S.Shin.GetLocation();
        const FVector Span=Upper+Lower;
        const double Reach=Upper.Size()+Lower.Size()-.0004;
        const double Reserve=FMath::Sqrt(FMath::Max(0.,Reach*Reach-Span.SizeSquared2D()))+Span.Z;
        Shift=FMath::Min(Shift,S.Offset+FMath::Max(0.,Reserve)/S.Load);
    }
    Bones[Bind.Pelvis].AddToTranslation(FVector::UpVector*(Shift*Survey::WorldScale));
    for(int32 Side=0;Side<2;++Side)
    {
        const FLeg& Leg=Bind.Legs[Side];
        const FSupport& S=Support[Side];
        const double Lift=(S.Offset-Shift)*S.Load;
        if(FMath::Abs(Lift)>.00001)
        {
            const FVector A=S.Shin.GetLocation()-S.Thigh.GetLocation();
            const FVector B=S.Foot.GetLocation()-S.Shin.GetLocation();
            const FVector Goal=A+B+FVector::UpVector*Lift;
            const double Distance=Goal.Size();
            const FVector Axis=Goal/Distance;
            const FVector Pole=(A-Axis*(A|Axis)).GetSafeNormal();
            const double Along=(A.SizeSquared()-B.SizeSquared()+Distance*Distance)/(2.*Distance);
            const FVector Bend=Axis*Along+Pole*FMath::Sqrt(FMath::Max(0.,A.SizeSquared()-Along*Along));
            const FQuat Thigh=FQuat::FindBetweenVectors(A,Bend)*S.Thigh.GetRotation();
            const FQuat Shin=FQuat::FindBetweenVectors(B,Goal-Bend)*S.Shin.GetRotation();
            Bones[Leg.Hip].SetRotation(Pelvis.GetRotation().Inverse()*Thigh);
            Bones[Leg.Knee].SetRotation(Thigh.Inverse()*Shin);
            Bones[Leg.Ankle].SetRotation(Shin.Inverse()*S.Foot.GetRotation());
        }
        if(!Bench && Frame>=0 && Frame<FilmFrames && S.Clearance<.001)
        {
            const FTransform Actual=Local(Leg.Ankle)*Local(Leg.Knee)*Local(Leg.Hip)*Local(Bind.Pelvis)*Local(0);
            const double Change=Actual.GetLocation().Z-S.Foot.GetLocation().Z;
            const double Gap=(S.DistanceToStone+Change)*1000.;
            WorstGap=FMath::Max(WorstGap,Gap);
            WorstDepth=FMath::Max(WorstDepth,-Gap);
        }
    }
}

bool AVillageWalk::Measure()
{
    // Repeat the same travelling shot in balanced empty/occupied blocks.
    // Exclude startup and the first 30 frames of every cut. No image readback.
    const double Now=FPlatformTime::Seconds();
    const int32 Pass=Frame/Block;
    if(Pass>=UE_ARRAY_COUNT(Groups))
    {
        for(int32 I=0;I<2;++I)
        {
            auto& Times=Costs[I];
            Times.Sort();
            double Sum=0.;
            for(double Ms:Times) Sum+=Ms;
            const int32 N=Times.Num();
            UE_LOG(LogTemp,Display,TEXT("VILLAGE_COST bodies=%d N=%d median_ms=%.3f p95_ms=%.3f fps=%.2f"),
                   (Street?1:3)*I,N,Times[N/2],Times[N*95/100],1000.*N/Sum);
        }
        FPlatformMisc::RequestExit(false);
        return false;
    }
    if(Frame>=0 && Frame%Block>=30) Costs[Groups[Pass]].Add((Now-LastClock)*1000.);
    if(Frame>=0 && Frame%Block==0)
        for(const auto& Body:Bodies) Body->SetVisibility(Groups[Pass]!=0);
    LastClock=Now;
    return true;
}

void AVillageWalk::Advance(APlayerController& Viewer,float DeltaTime,bool Review)
{
    if(Bodies.Num()!=3)
    {
        if(Review) FPlatformMisc::RequestExit(false);
        return;
    }
    ++Frame;
    if(Review && Bench && !Measure()) return;
    if(Review && !Bench && Frame>=FilmFrames)
    {
        UE_LOG(LogTemp,Display,TEXT("VILLAGE_CONTACT worst_gap_mm=%.2f worst_sink_mm=%.2f"),WorstGap,WorstDepth);
        UE_LOG(LogTemp,Display,TEXT("VILLAGE_WALK PASS %d frames"),FilmFrames);
        FPlatformMisc::RequestExit(false);
        return;
    }

    // Walk contains two different strides. Each bookend covers one stride
    // of travel and has its own solved feet, including both support phases.
    Time+=DeltaTime;
    const double WalkTime=9.+4.5*FMath::Max(0,Frame%Block)/Block;
    const double T=Review ? (Bench?WalkTime:FMath::Max(Frame,0)/SampleRate) : Time;
    const double End[3]={11.35,11.58,11.02};
    constexpr int32 Steps[]={5,7,6};
    constexpr double Lanes[]={-.88,0.,.89};
    FVector P[3];
    struct FSample { int32 First,Count; double Key; };
    FSample Samples[3];
    for(int32 I=0;I<3;++I)
    {
        const auto& Data=*Clips[I];
        const int32 Count=Data.Carvings/2;
        const int32 First=Data.IdleFrames+Data.WalkFrames;
        const double Period=Data.WalkFrames/(2.*SampleRate);
        const double Edge=(Count-1)/SampleRate;
        const double Length=(Steps[I]-2)*Period+2.*Edge;
        const double Left=End[I]-T;
        const double Elapsed=Length-Left;
        const double Stride=.5*Data.Stride;
        double Remaining=0.;
        if(Elapsed<0. || Left<=0.)
        {
            const double Wait=Elapsed<0. ? Elapsed : -Left;
            Remaining=Elapsed<0. ? Steps[I] : 0.;
            Samples[I]={0,Data.IdleFrames,FMath::Fmod(Wait*SampleRate+8.*Data.IdleFrames,double(Data.IdleFrames))};
        }
        else if(Elapsed<Edge || Left<Edge)
        {
            const bool Stop=Left<Edge;
            const double Fraction=FMath::Clamp((Stop?Left:Elapsed)/Edge,0.,1.);
            // Same integral of speed as the offline support solve.
            const double U=1.25*Fraction;
            const double Advance=U<.5 ? U*U : U-.25;
            Remaining=Stop ? Advance : Steps[I]-Advance;
            Samples[I]={First+(Stop?Count:0),Count,(Stop?1.-Fraction:Fraction)*(Count-1)};
        }
        else
        {
            Remaining=1.+(Left-Edge)/Period;
            const double Anchor=.229+.031/Stride;
            const double Phase=.5*(Steps[I]-Remaining+Anchor);
            Samples[I]={Data.IdleFrames,Data.WalkFrames,FMath::Fmod(Phase,1.)*Data.WalkFrames};
        }
        P[I]=Deck+FVector(Lanes[I],-2.73-Remaining*Stride-(I==1?.14:0.),0.);
    }

    FVector Eye=Viewer.GetPawn()->GetActorLocation()/Survey::WorldScale;
    if(Review)
    {
        // Start in a still group, track the walk then pick up the hem
        // from the side before returning to a stationary eye-level shot.
        const FVector Middle=(P[0]+P[1]+P[2])/3.;
        const bool Side=!Bench && Frame>=222 && Frame<307;
        const double Offset=Bench ? 0. : Fade((T-2.8)/4.5);
        Eye=Middle+FVector(-.43+Offset*.98,5.43-1.42*Offset,1.38-.29*Offset);
        FVector Target=Middle+FVector(0.,0.,.87);
        if(Bench) Eye=Middle+FVector(.05,2.96,1.24);
        if(Side)
        {
            Eye=Middle+FVector(3.27,1.05-.83*Fade((T-7.4)/2.83),1.02);
            Target=Middle+FVector(.14,0.,.855);
        }
        if(!Bench && Frame>=307)
        {
            Eye=Deck+FVector(.16,.03,1.21);
            Target=Deck+FVector(0.,-2.8,.91);
        }
        if(Viewer.PlayerCameraManager && (Frame==222 || Frame==307) && !Bench)
            Viewer.PlayerCameraManager->SetGameCameraCutThisFrame();
        Viewer.GetPawn()->SetActorLocation((Eye-FVector::UpVector*.77)*Survey::WorldScale,false,nullptr,ETeleportType::TeleportPhysics);
        Viewer.SetControlRotation((Target-Eye).Rotation());
    }
    for(int32 I=0;I<3;++I)
    {
        auto& Mesh=*Bodies[I];
        if(!Mesh.IsVisible()) continue;
        const double Distance=FVector::Dist(Eye,P[I]);
        const double Interval=Distance<8. ? 0. : Distance<16. ? 1./30. : 1./15.;
        if(!Review && T-LastPose[I]<Interval) continue;
        Mesh.SetWorldLocation(P[I]*Survey::WorldScale);
        if(!Review && (Distance>38. || (LastPose[I]>=0. && !Mesh.WasRecentlyRendered(.25f)))) continue;
        Detail(Mesh,Distance);
        Pose(I,Samples[I].First,Samples[I].Count,Samples[I].Key);
        LastPose[I]=T;
    }
    if(Review && !Bench && Frame>=0 && (!Stills || Frame%30==0))
    {
        UE_LOG(LogTemp,Verbose,TEXT("VILLAGE_LOD %d %d %d %d"),Frame,
               Bodies[0]->GetPredictedLODLevel(),Bodies[1]->GetPredictedLODLevel(),Bodies[2]->GetPredictedLODLevel());
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Croft%03d.png"),Frame),false,false);
    }
}
