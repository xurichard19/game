#include "VillageWalk.h"
#include "VillageStreet.h"
#include "FigureSteps.h"
#include "Survey.h"
#include "Engine/AssetManager.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StreamableManager.h"
#include "Components/PoseableMeshComponent.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "UnrealClient.h"

void AVillageWalk::SetStreet(const TMap<FName,TArray<FTransform>>& Models,const Masonry::Batch& PavingMesh)
{
    Street=MakeShared<FVillageStreet>();
    Street->Review=FParse::Param(FCommandLine::Get(),TEXT("WyndVillage")) &&
                   FParse::Param(FCommandLine::Get(),TEXT("DunInspect"));
    Street->Test=Street->Review && FParse::Param(FCommandLine::Get(),TEXT("VillageFeet"));
    Stills=Street->Review && FParse::Param(FCommandLine::Get(),TEXT("VillageStills"));
    Bench=Street->Review && FParse::Param(FCommandLine::Get(),TEXT("VillageBench"));
    Approach=LoadObject<UFigurePaving>(nullptr,TEXT("/Game/Figures/VillageFooting.VillageFooting"));
    Street->Failed=!Street->Read(Models,Approach,PavingMesh);
    Paving=Street->Surface.Paving();
    if(Street->Failed) UE_LOG(LogTemp,Error,TEXT("VILLAGE_WALK FAIL residential street"));
}

bool AVillageWalk::Patrol(APlayerController& Viewer,float DeltaTime,bool Inspection)
{
    const bool Review=Inspection && Street->Review;
    if(Street->Failed)
    {
        if(Review) FPlatformMisc::RequestExit(false);
        return Review;
    }
    const FVector Player=Viewer.GetPawn()->GetActorLocation()/Survey::WorldScale;
    const double Range=Street->RangeSquared(Player);
    if(!Review && Range>FMath::Square(86.))
    {
        if(Street->Ready)
            for(int I=0;I<3;++I)
                if(Bodies[I]->IsVisible())
                {
                    Bodies[I]->SetVisibility(false);
                    Street->Walks[I].LookAway();
                }
        return false;
    }
    if(!Street->Ready)
    {
        if(!Street->Loading)
        {
            Street->Started=FPlatformTime::Seconds();
            TArray<FSoftObjectPath> Packages;
            for(int I=0;I<3;++I) Packages.Emplace(ClipPath(I));
            Street->Loading=UAssetManager::GetStreamableManager().RequestAsyncLoad(MoveTemp(Packages));
            if(!Street->Loading)
            {
                UE_LOG(LogTemp,Error,TEXT("VILLAGE_WALK FAIL stream request"));
                Street->Failed=true;
            }
            return Review;
        }
        if(!Street->Loading->HasLoadCompleted()) return Review;
#if WITH_EDITOR
        for(int I=0;I<3;++I)
        {
            auto* Set=Cast<UFigureSteps>(FSoftObjectPath(ClipPath(I)).ResolveObject());
            if(Set && Set->Body && Set->Body->IsCompiling()) return Review;
        }
#endif
        const double Start=FPlatformTime::Seconds();
        LoadBodies();
        Street->Loading.Reset();
        Street->Ready=Bodies.Num()==3;
        for(int I=0;I<3 && Street->Ready;++I)
            Street->Ready=Street->Walks[I].Begin(*Street,*Clips[I],I);
        if(!Street->Ready)
        {
            Street->Failed=true;
            UE_LOG(LogTemp,Error,TEXT("VILLAGE_WALK FAIL rigs"));
            return Review;
        }
        UE_LOG(LogTemp,Display,TEXT("VILLAGE_WYND bodies=3 stream_ms=%.2f setup_ms=%.2f distance=%.1f"),
            (Start-Street->Started)*1000.,(FPlatformTime::Seconds()-Start)*1000.,FMath::Sqrt(Range));
        if(Street->Test)
        {
            const bool Good=InspectStreet();
            UE_LOG(LogTemp,Display,TEXT("VILLAGE_WALK %s street contacts"),Good?TEXT("PASS"):TEXT("FAIL"));
            FPlatformMisc::RequestExit(false);
            return true;
        }
    }
    constexpr int Last=450;
    if(Review)
    {
        ++Frame;
        if(Bench && !Measure()) return true;
        if(!Bench && Frame>=Last)
        {
            UE_LOG(LogTemp,Display,TEXT("VILLAGE_WALK PASS Wynd %d frames"),Last);
            FPlatformMisc::RequestExit(false);
            return true;
        }
    }
    const double Delta=Review?(Frame>0?1./30.:0.):FMath::Min(double(DeltaTime),.25);
    Time+=Delta;
    for(int I=0;I<3;++I)
    {
        auto& W=Street->Walks[I];
        if(Bench)
        {
            // Repeat exactly the same approach for each hidden/visible pair.
            W.Elapsed=W.Clock=FMath::Max(Frame,0)%180/60.;
            W.Locate();
        }
        else W.Advance(*Street,Delta,Review?nullptr:&Player);
    }
    FVector Eye;
    FRotator View;
    if(Review) Eye=StreetCamera(Viewer);
    else
    {
        Viewer.GetPlayerViewPoint(Eye,View);
        Eye/=Survey::WorldScale;
    }
    const bool Passing=Review?Frame>0:Viewer.GetPawn()->GetVelocity().SizeSquared2D()>FMath::Square(28.);
    int Rendered=0;
    for(int I=0;I<3;++I)
    {
        auto& Mesh=*Bodies[I];
        if(Bench && Frame>=0 && !Mesh.IsVisible()) continue;
        auto& W=Street->Walks[I];
        const FVector P=W.Root.GetLocation();
        const double Distance=FVector::Dist(Eye,P);
        if(Distance>38.)
        {
            if(Mesh.IsVisible())
            {
                Mesh.SetVisibility(false);
                W.LookAway();
            }
            continue;
        }
        ++Rendered;
        if(!Bench)
        {
            const bool Before=W.Encounter;
            const int Earlier=W.Next;
            W.Observe(*Street,Delta,Eye,Passing,[&](FVector Face)
            {
                return !GetWorld()->LineTraceTestByChannel(Face*Survey::WorldScale,Eye*Survey::WorldScale,
                    ECC_Visibility,FCollisionQueryParams(SCENE_QUERY_STAT(VillageSight),false,Viewer.GetPawn()));
            });
            if(Review && !Before && W.Encounter)
                UE_LOG(LogTemp,Display,TEXT("VILLAGE_PASS %d at %d look=%d stop=%d"),I,Frame,W.LookUntil>W.Clock,Earlier!=W.Next);
        }
        const bool Enter=!Mesh.IsVisible();
        const double Interval=Distance<8.?0.:Distance<16.?1./30.:1./15.;
        if(!Enter && !Review && Time-LastPose[I]+.0001<Interval) continue;
        Mesh.SetWorldLocationAndRotation(P*Survey::WorldScale,W.Root.GetRotation());
        LastPose[I]=Time;
        if(!Enter && !Review && !Mesh.WasRecentlyRendered(.25f)) continue;
        Detail(Mesh,Distance);
        StreetPose(I,Mesh.BoneSpaceTransforms);
        Mesh.MarkRefreshTransformDirty();
        Mesh.RefreshBoneTransforms();
        if(Enter) Mesh.SetVisibility(true);
    }
    if(Review && !Bench && Frame>=0 && (!Stills || Frame%30==0))
    {
        if(Rendered!=1) UE_LOG(LogTemp,Error,TEXT("VILLAGE_WALK FAIL range %d"),Rendered);
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("WyndFolk%03d.png"),Frame),false,false);
    }
    return Review;
}

FVector AVillageWalk::StreetCamera(APlayerController& Viewer)
{
    constexpr int Shot=150;
    const int T=FMath::Max(Frame,0);
    const int Subject=Bench?0:2-T/Shot;
    const auto& W=Street->Walks[Subject];
    const FVector P=W.Root.GetLocation();
    const FVector Forward=W.Arrival.GetRotation().GetForwardVector();
    const FVector Right=W.Arrival.GetRotation().GetRightVector();
    const double Ahead=Bench?4.35:7.8-2.0*(T%Shot)/30.;
    const double Side=Subject==0?-1.87:1.75;
    const FVector Eye=P+Forward*Ahead+Right*Side+FVector::UpVector*(1.56+(Subject==0?-.095*Ahead:.07*Ahead));
    const FVector Focus=P+FVector::UpVector*(.94+.29*FMath::Clamp((4.2-FMath::Abs(Ahead))/2.5,0.,1.));
    if(!Bench && Viewer.PlayerCameraManager && Frame>0 && Frame%Shot==0)
        Viewer.PlayerCameraManager->SetGameCameraCutThisFrame();
    Viewer.GetPawn()->SetActorLocation((Eye-FVector::UpVector*.77)*Survey::WorldScale,false,nullptr,ETeleportType::TeleportPhysics);
    Viewer.SetControlRotation((Focus-Eye).Rotation());
    return Eye;
}

// Exercise the same route selection, stairs, turn steps and resting poses
// as play. Rebuild the final ankle transforms from the submitted bones.
bool AVillageWalk::InspectStreet()
{
    bool Good=true;
    // Check starts, wander decisions and both boots over the whole path.
    const FVector Wynd=Survey::WyndSpawn()/Survey::WorldScale;
    double Clearance=DBL_MAX,WyndClearance=DBL_MAX;
    auto CheckTownSide=[&](const FVector& P)
    {
        Clearance=FMath::Min(Clearance,Survey::StartEast+UFigurePaving::BridgeStart-P.Y);
        WyndClearance=FMath::Min(WyndClearance,FVector::Dist2D(P,Wynd));
        if(Survey::OnBridge(P.X,P.Y)) Good=false;
    };
    for(const auto& Walk:Street->Walks) CheckTownSide(Walk.Arrival.GetLocation());
    // Run normal decisions together, including the periods out of sight.
    FVillageStreet::FErrand SavedWalks[]={Street->Walks[0],Street->Walks[1],Street->Walks[2]};
    auto* Crowd=Street->Walks;
    const auto Initial=Street->Walks[0].Arrival.GetLocation();
    Good&=FVector::Dist2D(Initial,Street->Walks[1].Arrival.GetLocation())>65. &&
          FVector::Dist2D(Street->Walks[1].Arrival.GetLocation(),Street->Walks[2].Arrival.GetLocation())>65.;
    double Spread=DBL_MAX,ClosestPair=DBL_MAX;
    int Breaks[3]={};
    for(int Tick=0;Tick<4*1200;++Tick)
    {
        double Span=0.;
        for(int I=0;I<3;++I)
        {
            const bool Walking=Crowd[I].Elapsed<Crowd[I].End;
            Crowd[I].Advance(*Street,.25,nullptr);
            CheckTownSide(Crowd[I].Root.GetLocation());
            if(Walking && Crowd[I].Elapsed>=Crowd[I].End) ++Breaks[I];
            for(int J=0;J<I;++J)
            {
                const double Gap=FVector::Dist2D(Crowd[I].Root.GetLocation(),Crowd[J].Root.GetLocation());
                ClosestPair=FMath::Min(ClosestPair,Gap);
                Span=FMath::Max(Span,Gap);
            }
        }
        Spread=FMath::Min(Spread,Span);
    }
    UE_LOG(LogTemp,Display,TEXT("VILLAGE_WANDER spread=%.1fm nearest=%.2fm pauses=%d,%d,%d"),Spread,ClosestPair,Breaks[0],Breaks[1],Breaks[2]);
    Good&=Spread>55. && ClosestPair>.6 && FMath::Min3(Breaks[0],Breaks[1],Breaks[2])>6;
    for(int I=0;I<3;++I)
    {
        auto& W=Street->Walks[I];
        W=MoveTemp(SavedWalks[I]);
        const FStance& Bind=Stances[I];
        auto& Bones=Bodies[I]->BoneSpaceTransforms;
        // Start one copy on the map landing approach. A stationary
        // player in its way must cause a stop and a turn, never a warp.
        auto Blocked=W;
        const double Landing=FMath::Min(FVector::Dist2D(W.Root.GetLocation(),Survey::WyndSpawn()/Survey::WorldScale),
                                       FVector::Dist2D(W.Root.GetLocation(),Survey::MarketSpawn()/Survey::WorldScale));
        const FVector Obstacle=W.Root.GetLocation()+W.Root.GetRotation().GetForwardVector()*2.12+FVector::UpVector*.9;
        double Closest=10.;
        bool Waited=false,Left=false;
        for(int Step=0;Step<60*14;++Step)
        {
            Blocked.Advance(*Street,1./60.,&Obstacle);
            Closest=FMath::Min(Closest,FVector::Dist2D(Blocked.Root.GetLocation(),Obstacle));
            Waited|=Blocked.Elapsed>Blocked.End;
            Left|=Waited && Blocked.Direction!=W.Direction && Blocked.Movement>.5;
        }
        UE_LOG(LogTemp,Display,TEXT("VILLAGE_YIELD %d landing=%.2f closest=%.2f waited=%d left=%d"),I,Landing,Closest,Waited,Left);
        Good&=Landing>1. && Closest>.52 && Waited && Left;
        // A passing walker can notice a stationary onlooker. Check both
        // non-stopping choices and that the decision isn't rerolled.
        for(int Seed:{7621,7628})
        {
            auto Walker=W;
            Walker.Attention.Initialize(Seed);
            const FVector Eye=Walker.Root.TransformPosition(FVector(4.,-1.4,1.6));
            for(int Tick=0;Tick<110;++Tick)
            {
                Walker.Advance(*Street,1./60.,&Eye);
                Walker.Observe(*Street,1./60.,Eye,false,[](FVector){return true;});
            }
            Good&=Walker.Encounter && Walker.Next==W.Next && (Walker.LookFrom>0.)==(Seed==7621);
        }
        auto Original=W;
        auto& Passer=W;
        Passer.Attention.Initialize(7657);
        const FQuat Facing=Passer.Root.GetRotation();
        bool Looked=false,Paused=false,Resumed=false;
        double Turned=0.;
        for(int Tick=0;Tick<60*12;++Tick)
        {
            const double Ahead=6.2-FMath::Max(0,Tick-72)*.035;
            const FVector Eye=Passer.Root.GetLocation()+Facing.RotateVector(FVector(Ahead,1.55,1.61));
            Passer.Advance(*Street,1./60.,&Eye);
            Passer.Observe(*Street,1./60.,Eye,Tick>=48,[Tick](FVector){return Tick>=72;});
            if(Tick<72 && Passer.Encounter) return false;
            StreetPose(I,Bones);
            const FQuat Face=Bones[Bind.Pelvis].GetRotation()*Bones[W.Spine].GetRotation()*
                             Bones[W.Chest].GetRotation()*Bones[W.Neck].GetRotation()*Bones[W.Head].GetRotation();
            if(Face.ContainsNaN() || !Face.IsNormalized()) return false;
            Turned=FMath::Max(Turned,Face.Rotator().Yaw);
            Looked|=Passer.Interest>.72 && Passer.Yaw>.22;
            Paused|=Looked && Passer.Movement<.01 && Passer.Interest>.5;
            Resumed|=Paused && Passer.Movement>.85 && Passer.Interest<.01;
        }
        UE_LOG(LogTemp,Display,TEXT("VILLAGE_LOOK %d look=%d pause=%d resume=%d head=%.1f"),I,Looked,Paused,Resumed,Turned);
        Good&=Looked && Paused && Resumed && Turned>25. && Turned<75. && FMath::Abs(Passer.Yaw)<.001;
        W=MoveTemp(Original);
        // Exercise every step in both directions even on stretches that
        // a short random walk would miss. Include rests and a reversal.
        const int End=W.Path.Num()-1;
        W.Direction=1;
        W.Plan(*Street,0,64);
        int Up=0,Down=0,Stops=0,Turns=0,Holds=0;
        double Gap=0.,Depth=0.,Slip=0.,Dz=0.,PrevZ=0.,LowAt=0.,HighAt=0.,FastAt=0.;
        FVector Last[2]={};
        bool Planted[2]={},Rest=false;
        for(int FrameNo=0;FrameNo<60*1200;++FrameNo)
        {
            if(W.Elapsed+1./60.>=W.End+W.Rest)
            {
                if(W.Next==0) break;
                const int Sign=W.Next==End?-1:W.Direction;
                const int Goal=FMath::Clamp(W.Next+Sign*64,0,End);
                W.Plan(*Street,W.Next,Goal);
            }
            W.Advance(*Street,1./60.,nullptr);
            StreetPose(I,Bones);
            for(const auto& B:Bones) if(B.ContainsNaN() || !B.IsRotationNormalized()) return false;
            auto M=[&](int J){FTransform T=Bones[J]; T.ScaleTranslation(1./Survey::WorldScale); return T;};
            const FTransform Pelvis=M(Bind.Pelvis)*M(0)*W.Root;
            const double Z=Pelvis.GetLocation().Z;
            if(FrameNo && FMath::Abs(Z-PrevZ)>Dz){Dz=FMath::Abs(Z-PrevZ);FastAt=W.Clock;}
            PrevZ=Z;
            if(W.Climb>.52) ++Up;
            if(W.Climb<-.52) ++Down;
            if(W.TurnWeight>.4) ++Turns;
            if(!Rest && W.Elapsed>W.End) ++Stops;
            Rest=W.Elapsed>W.End;
            for(int S=0;S<2;++S)
            {
                const auto& Leg=Bind.Legs[S];
                const FTransform Foot=M(Leg.Ankle)*M(Leg.Knee)*M(Leg.Hip)*Pelvis;
                const FTransform Toe=M(Leg.Toe)*Foot;
                const double H=M(Leg.Toe).GetLocation().Z-.002;
                const double Side=S?1.:-1.;
                const FVector Points[]={
                    Foot.TransformPosition(FVector(-.066,-Side*.009,H)),
                    Foot.TransformPosition(FVector(.03,Side*.004,H)),
                    Toe.TransformPosition(FVector(0.,0.,-.002)),
                    Toe.TransformPosition(FVector(.019,Side*.003,-.0018)),
                    Toe.TransformPosition(FVector(.071,Side*.01,.010))};
                double Low=1.;
                for(const FVector& P:Points)
                {
                    CheckTownSide(P);
                    Low=FMath::Min(Low,P.Z-Street->Surface.Height(P));
                }
                if(-Low>Depth){Depth=-Low;LowAt=W.Clock;}
                const int Mid=FMath::RoundToInt(W.Beat);
                const bool Flat=Rest || ((Mid&1)==S && FMath::Abs(W.Beat-Mid)<.135 && Mid>=0);
                if(Flat)
                {
                    ++Holds;
                    if(Low>Gap){Gap=Low;HighAt=W.Clock;}
                    if(Planted[S]) Slip=FMath::Max(Slip,FVector::Dist(Last[S],Points[0]));
                }
                Last[S]=Points[0];
                Planted[S]=Flat;
            }
        }
        const bool Pass=W.Next==0 && Up>250 && Down>250 && Turns>0 && Stops>=3 && Holds>1000 &&
                        Slip<.001 && Depth<.012 && Gap<.014 && Dz<.022;
        UE_LOG(LogTemp,Display,TEXT("VILLAGE_FEET %d %s up=%d down=%d turns=%d rests=%d holds=%d slip=%.2fmm gap=%.2fmm@%.2f depth=%.2fmm@%.2f dz=%.1fmm@%.2f"),
            I,Pass?TEXT("PASS"):TEXT("FAIL"),Up,Down,Turns,Stops,Holds,Slip*1000.,Gap*1000.,HighAt,Depth*1000.,LowAt,Dz*1000.,FastAt);
        Good&=Pass;
    }
    UE_LOG(LogTemp,Display,TEXT("VILLAGE_HOUSES closest to bridge=%.2fm High Wynd=%.2fm"),Clearance,WyndClearance);
    return Good && Clearance>8. && WyndClearance>40.;
}
