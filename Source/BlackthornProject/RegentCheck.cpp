#include "RegentVigil.h"
#include "Explorer.h"
#include "Hollows.h"
#include "AudioMixerBlueprintLibrary.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Misc/CommandLine.h"
#include "Survey.h"
#include "WyndHorse.h"
#include "UnrealClient.h"

namespace
{
    // Only the player moves between stations. The knight must find his
    // own way round the cave, through the door and back into Black Mere.
    int Trail()
    {
        static const int Exit=[]{
            int Index=-1;
            FParse::Value(FCommandLine::Get(),TEXT("RegentTrail="),Index);
            return FMath::Clamp(Index,-1,2);
        }();
        return Exit;
    }
    enum class ETrail { Pool, Gap, Runway, Reverse, Tunnel, Sill, Away, Near, Leave, Home };
    ETrail Leg=ETrail::Pool;
    bool BoxingReview()
    {
        static const bool Enabled=FParse::Param(FCommandLine::Get(),TEXT("RegentFists"));
        return Enabled;
    }
    FVector RingView,RingFocus;
    FVector Opponent;
    bool SideView=false,Dodging=false,FollowGuard=false,LeaveWall=false;
    FVector Retreat,Behind,Focus;
    FVector TrailPoint(int Exit)
    {
        const FVector Tunnel[]={{223.,-392.,83.},{280.,-409.,91.},{237.,-331.,91.}};
        const FVector Sill[]={{196.,-410.,98.7},{305.,-369.,113.},{180.,-306.,97.}};
        const FVector Near[]={{196.,-403.,99.},{305.,-359.,113.},{173.,-313.,97.}};
        if(Leg==ETrail::Gap) return Retreat;
        if(Leg==ETrail::Runway) return {230.35,-361.85,78.4};
        if(Leg==ETrail::Reverse) return Behind;
        if(Leg==ETrail::Tunnel) return Tunnel[Exit];
        if(Leg==ETrail::Sill) return Sill[Exit];
        if(Leg==ETrail::Near) return Near[Exit];
        FVector P=Near[Exit]+(Exit==2?FVector(-10.,-9.,0.):FVector(0.,11.5,0.));
        P.Z=Survey::Elevation(P.X,P.Y);
        return P;
    }

    // Probe the cooked bed and both character sizes, including diagonals
    // between the surveyed approaches. Leave both combatants out of these
    // sweeps so that only persistent obstructions affect the results.
    bool CheckMereFloor(UWorld* World,const FRegentPath& Route,AWalker* Walker,FVector Centre)
    {
        const auto* Body=Walker->GetCapsuleComponent();
        const double Half=Body->GetScaledCapsuleHalfHeight();
        const auto Capsule=FCollisionShape::MakeCapsule(Body->GetScaledCapsuleRadius(),Half);
        const FVector Lift=FVector::UpVector*(Half+4.);
        FCollisionQueryParams Query(SCENE_QUERY_STAT(RegentFloor),false,Walker);
        Query.AddIgnoredComponent(Route.Self);
        auto Walk=[&](FVector A,FVector B)
        {
            return !World->SweepTestByChannel(A*Survey::WorldScale+Lift,B*Survey::WorldScale+Lift,
                FQuat::Identity,ECC_Pawn,Capsule,Query);
        };
        constexpr int Rays=48,Steps=21;
        constexpr double Spacing=.5;
        Centre.Z=Route.Floor(World,Centre);
        double Bottom=Centre.Z,Top=Centre.Z,Longest=0.;
        int Clear=0,Escapes=0,Arcs=0;
        for(int I=0;I<Rays;++I)
        {
            const double Bearing=360.*I/Rays;
            const FVector Axis=FRotator(0.,Bearing,0.).Vector();
            const FVector NextAxis=FRotator(0.,Bearing+360./Rays,0.).Vector();
            FVector P=Centre;
            // Continue out to the actual room edge. At least 10.5 m must
            // be free to move in all directions, including around the seat.
            for(int J=1;J<=44;++J)
            {
                FVector End;
                if(!Route.Lane(World,P,Centre+Axis*(Spacing*J),End) ||
                    !Hollows::InBlackMere(End) || !Walk(P,End) || !Walk(End,P))
                {
                    if(J<=Steps) UE_LOG(LogTemp,Display,TEXT("REGENT_FLOOR blocked yaw=%.1f after=%s"),Bearing,*P.ToString());
                    break;
                }
                P=End;
                if(Spacing*J<=8.) { Bottom=FMath::Min(Bottom,P.Z); Top=FMath::Max(Top,P.Z); }
                if(J==Steps) ++Clear;
                if(J==10 || J==Steps)
                {
                    FVector Edge;
                    if(Route.Lane(World,P,Centre+NextAxis*(Spacing*J),Edge) && Walk(P,Edge) && Walk(Edge,P))
                        ++Arcs;
                    else UE_LOG(LogTemp,Display,TEXT("REGENT_FLOOR sidestep blocked from=%s"),*P.ToString());
                }
            }
            // Use normal sprint steering to escape the bank. An isolated
            // stance that can be reached but not left is a failed route.
            const FVector Start=P;
            Longest=FMath::Max(Longest,FVector::Dist2D(P,Centre));
            FRegentPath Runner;
            Runner.Self=Route.Self;
            for(int Tick=0;Tick<150 && FVector::Dist2D(P,Centre)>1.;++Tick)
                P=Runner.Advance(World,P,Centre,6.4/30.,1./30.);
            if(FVector::Dist2D(P,Centre)<=1.) ++Escapes;
            else UE_LOG(LogTemp,Display,TEXT("REGENT_FLOOR trapped from=%s last=%s"),*Start.ToString(),*P.ToString());
        }
        const bool OK=Clear==Rays && Arcs==2*Rays && Escapes==Rays && Top-Bottom<.9;
        UE_LOG(LogTemp,Display,TEXT("REGENT_FLOOR %s radius=%.1f lanes=%d/%d arcs=%d/%d exits=%d/%d outer=%.1f relief8=%.3f"),
            OK?TEXT("PASS"):TEXT("FAIL"),Steps*Spacing,Clear,Rays,Arcs,2*Rays,Escapes,Rays,Longest,Top-Bottom);
        return OK;
    }
}

// Exercise the real camera and player on the submerged shelf. The controller
// does not set the knight's timer, advance its animation or place the blade.
void ARoamController::InspectRegent()
{
    static const bool FirstPerson=FParse::Param(FCommandLine::Get(),TEXT("RegentEyes")) && BoxingReview();
    static double Time=0.;
    const double Old=Time;
    Time+=GetWorld()->GetDeltaSeconds();
    if(InspectionFrame++==0)
    {
        bMinimap=false;
        SetLighting(FParse::Param(FCommandLine::Get(),TEXT("AuditNight")));
        FinishTravel(FVector(229.49,-368.25,79.35)*Survey::WorldScale,FRotator(1.,108.,0.));
    }
    if(Old<1.5 && Time>=1.5)
        FinishTravel(FVector(230.05,-364.81,79.46)*Survey::WorldScale,FRotator(-3.,81.,0.));
    if(FParse::Param(FCommandLine::Get(),TEXT("RegentPortrait")))
    {
        if(Trail()>=0 && FApp::CanEverRender())
        {
            // Keep the viewer on the approach road, at human eye level.
            // The character stays in the pool to load the test subject.
            if(GetViewTarget()==GetPawn())
            {
                const FVector Road=TrailPoint(Trail());
                const FVector Threshold=FRegentPath::Guard(Road);
                const FVector View=Threshold+(Road-Threshold).GetSafeNormal2D()*5.95+FVector::UpVector*1.54;
                const FRotator Look=(Threshold+FVector::UpVector*1.58-View).Rotation();
                auto* Camera=GetWorld()->SpawnActor<ACameraActor>(View*Survey::WorldScale,Look);
                Camera->GetCameraComponent()->SetFieldOfView(65.f);
                Camera->GetCameraComponent()->bConstrainAspectRatio=false;
                SetViewTarget(Camera);
            }
            return;
        }
        SetControlRotation(FRotator(6.,81.,0.));
        return;
    }
    if(Old<3.7 && Time>=3.7)
    {
        const FVector Side(227.36,-361.2,80.86);
        if(!FinishTravel(Side*Survey::WorldScale,FRotator(-18.,13.,0.)))
            UE_LOG(LogTemp,Warning,TEXT("REGENT profile camera obstructed"));
    }
    if(Old<4.86 && Time>=4.86)
        FinishTravel(FVector(230.05,-364.81,79.46)*Survey::WorldScale,FRotator(-3.,81.,0.));
    if(Time>=4.65 && Time<5.66) SetControlRotation(FRotator(-6.,165.,0.));
    else if(Time>=5.66 && Leg==ETrail::Pool)
    {
        // Back into the water as the sword breaks free. He must leave his
        // initial target and catch the real moving character on the shelf.
        const double Awake=Time-(5.66+URegentVigil::WatchTime);
        const double Drawn=Awake-URegentVigil::RiseTime-URegentVigil::DrawTime;
        const bool Evade=FParse::Param(FCommandLine::Get(),TEXT("RegentEvade"));
        if(Drawn>=-2.12 && Drawn<(Evade?.12:BoxingReview()?-.65:.32))
            GetCharacter()->AddMovementInput(-FRotator(0.,81.,0.).Vector(),.66f);
        const double Tilt=-3.+11.*Survey::Fade(.48,1.64,Awake)+7.*Survey::Fade(.49,1.59,Drawn);
        const double Bearing=FollowGuard?(Focus-GetPawn()->GetActorLocation()/Survey::WorldScale).Rotation().Yaw:81.;
        if(FirstPerson && Drawn>.56)
        {
            // Only steer the review player's gaze. Leave the camera on the
            // pawn so the launch, landing and uppercut pitch are visible.
            const FRotator Aim=(Opponent-GetPawn()->GetPawnViewLocation()/Survey::WorldScale).Rotation();
            SetControlRotation(FMath::RInterpTo(GetControlRotation(),Aim,Time-Old,11.));
        }
        else SetControlRotation(FRotator(Tilt,Bearing,0.));
    }
    static ETrail Prev=ETrail::Pool;
    if(SideView && FApp::CanEverRender() && !(FirstPerson && Leg==ETrail::Pool))
    {
        // Pan across the shelf on the long sprint. The knight keeps
        // targeting the player's real capsule throughout the review.
        const bool Across=Leg==ETrail::Runway || Leg==ETrail::Reverse;
        const FVector View=BoxingReview()?RingView:Across?FVector(224.35,-366.35,81.72):FVector(236.68,-370.88,80.04);
        const FRotator Look=((BoxingReview()?RingFocus:Focus)-View).Rotation();
        if(GetViewTarget()==GetPawn())
        {
            auto* Camera=GetWorld()->SpawnActor<ACameraActor>(View*Survey::WorldScale,Look);
            Camera->GetCameraComponent()->SetFieldOfView(82.f);
            Camera->GetCameraComponent()->bConstrainAspectRatio=false;
            SetViewTarget(Camera);
        }
        else if(auto* Camera=Cast<ACameraActor>(GetViewTarget()))
        {
            if(BoxingReview() || (Leg==ETrail::Runway && Prev!=Leg))
                Camera->SetActorLocationAndRotation(View*Survey::WorldScale,Look);
            else Camera->SetActorRotation(FMath::RInterpTo(Camera->GetActorRotation(),Look,Time-Old,8.5));
        }
    }
    if(Leg!=Prev && Leg!=ETrail::Home)
    {
        const FVector P=TrailPoint(FMath::Max(0,Trail()));
        if(!FinishTravel((P+FVector(0.,0.,1.24))*Survey::WorldScale,
            (FRegentPath::Guard(P)-P+FVector::UpVector*.5).Rotation()))
            UE_LOG(LogTemp,Error,TEXT("REGENT_CHECK FAIL landing=%s"),*P.ToString());
        Prev=Leg;
    }
    if(Dodging) GetCharacter()->AddMovementInput(FVector(1.,0.,0.));
    if(LeaveWall) GetCharacter()->AddMovementInput(FVector(.96,.28,0.));
    if(Time>(Trail()>=0?245.:43.))
    {
        UE_LOG(LogTemp,Error,TEXT("REGENT_CHECK FAIL encounter timed out"));
        FPlatformMisc::RequestExit(false);
    }
}

// Isolate each attack on the same footing. Measure the actual moving
// edge or knuckles, independent of the timing curves that drive the rig.
void URegentVigil::StudyDynamics()
{
    static bool Done=false;
    if(Done) return;
    Done=true;
    bool OK=true;
    struct FSample { EAttack Kind; int Hand; bool Rising; const TCHAR* Name; };
    const FSample Samples[]={
        {EAttack::Sweep,1,false,TEXT("forehand")},{EAttack::Sweep,-1,false,TEXT("return")},
        {EAttack::Hip,1,false,TEXT("hip")},{EAttack::Slam,1,false,TEXT("slam")},
        {EAttack::Thrust,1,false,TEXT("thrust")},{EAttack::Hook,1,false,TEXT("hookR")},
        {EAttack::Hook,-1,false,TEXT("hookL")},{EAttack::Hook,1,true,TEXT("upperR")},
        {EAttack::Hook,-1,true,TEXT("upperL")}};
    for(const auto& Test:Samples)
    {
        Feet=Base;
        Facing=Route.Yaw();
        Side=Test.Hand;
        Armed=Test.Kind!=EAttack::Hook;
        Boxing=Armed?0.:1.;
        Hooks=Test.Rising?2:0;
        FootClock=GroundDrop=SupportLift=0.;
        Replant=-1;
        BeginAttack(Test.Kind);
        FVector Last;
        constexpr int Count=180;
        const double Dt=CutTime/Count;
        double Load=0.,Drive=0.,Catch=0.,Reset=0.,AtPeak=0.;
        double Slow=0.,LongestSlow=0.;
        const bool Overhead=Test.Kind==EAttack::Slam;
        const bool Point=Test.Kind==EAttack::Thrust;
        const double Loaded=Overhead?.51:Point?.366:Armed?.30:Test.Rising?.29:.26;
        const double Braking=Overhead?.728:Point?.66:Armed?.65:.582;
        for(int I=0;I<=Count;++I)
        {
            Age=Dt*I;
            Clock+=Dt;
            Animate();
            const FTransform Hand=Armour->GetBoneTransform(Limb[Side>0.?0:1].Hand);
            const FVector End=Armed?Blade->GetComponentLocation()/Survey::WorldScale-Blade->GetUpVector()*(1.65*Scale):
                Hand.TransformPosition({1.2,Side*1.8,-17.})/Survey::WorldScale;
            const double Velocity=I?FVector::Dist(End,Last)/Dt:0.;
            Last=End;
            const double Time=Age/CutTime;
            // A brief reversal is intentional. Catch an extended hold
            // in the windup even when the subsequent peak is correct.
            Slow=Time>.12 && Time<Loaded+.07 && Velocity<1. ? Slow+Dt : 0.;
            LongestSlow=FMath::Max(LongestSlow,Slow);
            if(FMath::Abs(Time-Loaded)<.012) Load=FMath::Max(Load,Velocity);
            if(Time>Loaded && Time<Braking && Velocity>Drive) { Drive=Velocity; AtPeak=Time; }
            if(FMath::Abs(Time-Braking)<.012) Catch=FMath::Max(Catch,Velocity);
            if(Time>Braking+.03) Reset=FMath::Max(Reset,Velocity);
            OK&=!End.ContainsNaN() && FMath::IsFinite(Velocity);
            if(I%3==0 && FParse::Param(FCommandLine::Get(),TEXT("RegentSamples")))
                UE_LOG(LogTemp,Display,TEXT("REGENT_SAMPLE %s %.4f %.2f"),Test.Name,Time,Velocity);
        }
        // Recovering a thrust swings the whole blade from horizontal to
        // vertical. Only compare return speeds on like-for-like arcs.
        const bool Pass=Drive>8. && Drive>Load*2. && Drive>Catch*2. && (Point || Reset<Drive*.85) &&
            LongestSlow<.06;
        OK&=Pass;
        UE_LOG(LogTemp,Display,TEXT("REGENT_SPEED %s %s load=%.2f peak=%.2f catch=%.2f recovery=%.2f at=%.3f slow=%.3fs"),
            Pass?TEXT("PASS"):TEXT("FAIL"),Test.Name,Load,Drive,Catch,Reset,AtPeak,LongestSlow);
    }
    UE_LOG(LogTemp,Display,TEXT("REGENT_CHECK %s dynamics"),OK?TEXT("PASS"):TEXT("FAIL"));
    FPlatformMisc::RequestExit(false);
}

// A pose sheet with identical camera and ground for the two idle poses.
// Separate from the encounter tests which never force the knight's state.
void URegentVigil::StudyPosture(double Dt)
{
    auto Sample=[&](double T,const TCHAR* Name)
    {
        if(FApp::CanEverRender() && Clock>=T && Clock-Dt<T)
            FScreenshotRequest::RequestScreenshot(FString(Name)+TEXT(".png"),false,false);
    };
    if(Trail()>=0)
    {
        // Come to a stop from a run, turn through both shoulders and
        // relax. Test the actual transformed soles against the cave bed.
        const FVector Road=TrailPoint(Trail());
        Post=FRegentPath::Guard(Road);
        const FVector Forward=(Road-Post).GetSafeNormal2D();
        const FVector Previous=Feet;
        Feet=Post-Forward*(2.26*Survey::Fade(.98,.21,Clock));
        Feet.Z=Route.Floor(GetWorld(),Feet);
        Act=Clock<.98?EAct::Intercept:EAct::Guard;
        if(Clock<.98) Facing=Forward.Rotation().Yaw;
        const double Aim=Clock<2.45?0.:Clock<4.45?56.:Clock<6.91?-42.:0.;
        Face(Forward.Rotation().Yaw+Aim,96.,Dt);
        Speed=Clock<.21 || Clock>=.98?0.:FVector::Dist2D(Previous,Feet)/Dt;
        Footfalls(Clock<.21?Feet:Previous,Dt);
        Armed=Clock>=8.41;
        Boxing=Armed?0.:1.;
        Blade->SetVisibility(Armed);
        Animate();
        Sample(2.24,TEXT("StandFree"));
        Sample(4.22,TEXT("StandShift"));
        Sample(6.68,TEXT("StandTurn"));
        Sample(8.28,TEXT("StandRelaxed"));
        Sample(9.33,TEXT("StandArmed"));
        static int Idle=0,Failed=0,Pivots=0;
        static double Slide=0.,Spin=0.,LowGap=1.,HighGap=-1.,MinShift=1.,MaxShift=-1.;
        static FTransform Last[2];
        static bool Held[2]{};
        const bool Settled=(Clock>=1.75 && Clock<2.45) || (Clock>=3.87 && Clock<4.45) ||
            (Clock>=6.35 && Clock<6.91) || Clock>=8.16;
        if(Settled)
        {
            ++Idle;
            const FVector Waist=Armour->GetBoneTransform(Pelvis).GetLocation()/Survey::WorldScale-Feet;
            const double Shift=FRotator(0.,Facing,0.).UnrotateVector(Waist).Y;
            MinShift=FMath::Min(MinShift,Shift);
            MaxShift=FMath::Max(MaxShift,Shift);
        }
        for(int I=0;I<2;++I)
        {
            const FTransform Boot=Armour->GetBoneTransform(Limb[I].Foot);
            if(Clock>1.1 && Planted[I] && Held[I])
            {
                Slide=FMath::Max(Slide,FVector::Dist(Boot.GetLocation(),Last[I].GetLocation())/Survey::WorldScale);
                Spin=FMath::Max(Spin,FMath::RadiansToDegrees(Boot.GetRotation().AngularDistance(Last[I].GetRotation())));
                if(FMath::Abs(YawSpeed)>20.) ++Pivots;
            }
            Last[I]=Boot;
            Held[I]=Planted[I];
            if(!Settled) continue;
            if(!Planted[I] || Boot.ContainsNaN()) ++Failed;
            const double S=I?-1.:1.;
            double Gap=1.;
            for(const FVector& Spot:{FVector(0.,0.,-16.2),FVector(-9.6,0.,-16.2),FVector(34.1,7.4*S,-15.5),
                FVector(17.1,13.7*S,-16.2),FVector(17.1,-3.4*S,-16.2)})
            {
                const FVector Sole=Boot.TransformPosition(Spot)/Survey::WorldScale;
                const double Floor=Route.Floor(GetWorld(),FVector(Sole.X,Sole.Y,Feet.Z));
                Gap=FMath::Min(Gap,Sole.Z-Floor);
            }
            LowGap=FMath::Min(LowGap,Gap);
            HighGap=FMath::Max(HighGap,Gap);
        }
        if(Clock>=9.76)
        {
            const bool OK=Idle>15 && !Failed && Pivots>4 && Slide<.005 && Spin<.25 &&
                LowGap>-.006 && HighGap<.015 && MaxShift-MinShift>.10;
            UE_LOG(LogTemp,Display,TEXT("REGENT_STANCE %s exit=%d idle=%d off=%d pivot=%d gap=%.4f..%.4f slide=%.5f spin=%.4f shift=%.3f"),
                OK?TEXT("PASS"):TEXT("FAIL"),Trail(),Idle,Failed,Pivots,LowGap,HighGap,Slide,Spin,MaxShift-MinShift);
            UE_LOG(LogTemp,Display,TEXT("REGENT_CHECK %s stance"),OK?TEXT("PASS"):TEXT("FAIL"));
            FPlatformMisc::RequestExit(false);
        }
        return;
    }
    Act=EAct::Guard;
    Facing=Route.Yaw();
    Armed=Clock>=4.6;
    Boxing=Armed?0.:1.;
    Blade->SetVisibility(Armed);
    Animate();
    Sample(2.,TEXT("StandFree"));
    Sample(4.45,TEXT("StandShift"));
    Sample(6.,TEXT("StandArmed"));
    if(Clock>6.6) FPlatformMisc::RequestExit(false);
}

// Cast across the real chamber in a range of directions. Verify the route
// from the opposite bank, including the short steps between path nodes.
void URegentVigil::StudyBasin()
{
    static bool Done=false;
    if(Done) return;
    Done=true;
    auto* Hero=Cast<AWalker>(GetWorld()->GetFirstPlayerController()->GetPawn());
    int Shots=0,Walls=0,Paths=0,OnLine=0;
    double MaxPitch=0.,WorstPlan=0.,MinHeight=DBL_MAX,MinOver=DBL_MAX;
    const FVector Middle(228.,-372.,78.);
    const bool FloorOK=CheckMereFloor(GetWorld(),Route,Hero,Middle);
    for(const FVector& Origin:{Middle,Middle+FVector(-4.,3.,0.),Middle+FVector(4.,-3.,0.)})
    for(int I=0;I<48;++I)
    {
        Facing=7.5*I;
        Feet=Origin;
        Feet.Z=Route.Floor(GetWorld(),Feet);
        const FVector Axis=FRotator(0.,Facing,0.).Vector();
        FirstAim=Feet+Axis*6.5;
        FirstAim.Z=Route.Floor(GetWorld(),FirstAim);
        if(!Hollows::InBlackMere(FirstAim) || FMath::Abs(FirstAim.Z-Feet.Z)>1.65 ||
            !Route.Clear(GetWorld(),Feet,FirstAim)) continue;
        Act=EAct::Hurl;
        Armed=true;
        // Start each bearing on its own footing. Reusing a planted toe
        // from the previous bank would pull the entire pelvis down.
        FootClock=GroundDrop=SupportLift=0.;
        Replant=-1;
        for(int J=0;J<2;++J)
        {
            Planted[J]=false;
            LiftTime[J]=0.;
        }
        for(int Frame=0;Frame<=16;++Frame)
        {
            Age=.51*HurlTime*Frame/16.;
            Clock+=.51*HurlTime/16.;
            Animate();
        }
        ThrowSword(FirstAim);
        const double Height=BladeGrip.Z-Feet.Z;
        const double Above=BladeGrip.Z-Armour->GetBoneTransform(Limb[0].Arm).GetLocation().Z/Survey::WorldScale;
        MinHeight=FMath::Min(MinHeight,Height);
        MinOver=FMath::Min(MinOver,Above);
        const double Pitch=SwordVelocity.Rotation().Pitch;
        MaxPitch=FMath::Max(MaxPitch,FMath::Abs(Pitch));
        // Verify that the high release still passes through a standing
        // player before it reaches a wall. Include the tip width as in combat.
        const double Radius=Hero->GetCapsuleComponent()->GetScaledCapsuleRadius()/Survey::WorldScale;
        const double Tall=Hero->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()*2./Survey::WorldScale;
        bool InLine=false;
        for(int Tick=0;Tick<90 && FlyingSword;++Tick)
        {
            const FVector Start=BladeTip;
            FlySword(Hero,1./60.);
            FVector Closest,Body;
            FMath::SegmentDistToSegmentSafe(Start,BladeTip,FirstAim+FVector::UpVector*Radius,
                FirstAim+FVector::UpVector*(Tall-Radius),Closest,Body);
            InLine|=FVector::DistSquared(Closest,Body)<=FMath::Square(Radius+.058);
        }
        if(InLine) ++OnLine;
        else UE_LOG(LogTemp,Display,TEXT("REGENT_AIM miss from=%s yaw=%.1f pitch=%.2f"),*Origin.ToString(),Facing,Pitch);
        ++Shots;
        const bool Wall=!FlyingSword && FMath::Abs(EmbedNormal.Z)<.72;
        if(Wall) ++Walls;
        FVector P=Feet;
        const double Begin=FPlatformTime::Seconds();
        bool Pass=!FlyingSword && PlanPickup();
        WorstPlan=FMath::Max(WorstPlan,(FPlatformTime::Seconds()-Begin)*1000.);
        // Sample the same bank at different steps per frame. A shortcut
        // that misses a small lip at 30 Hz can still snag at 60 Hz.
        for(double StrideStep:{.173,.089,.36})
        {
            if(!Pass) break;
            P=Feet;
            for(const FVector& End:FetchPath)
            {
                for(int N=0;N<640 && FVector::Dist2D(P,End)>.001;++N)
                {
                    const FVector Next=Route.RecoveryStep(GetWorld(),P,End,FMath::Min(StrideStep,FVector::Dist2D(P,End)));
                    if(Next.Equals(P,.0001)) break;
                    P=Next;
                }
                if(FVector::Dist(P,End)>.05) { Pass=false;break; }
            }
        }
        if(Pass) ++Paths;
        if(!Wall || !Pass)
            UE_LOG(LogTemp,Display,TEXT("REGENT_BANK wall=%d route=%d from=%s yaw=%.0f pitch=%.2f normal=%.2f at=%s grip=%s last=%s"),
                Wall,Pass,*Origin.ToString(),Facing,Pitch,EmbedNormal.Z,*BladeTip.ToString(),*BladeGrip.ToString(),*P.ToString());
    }
    const bool OK=FloorOK && Shots>=48 && Shots==Paths && Shots==Walls && Shots==OnLine && MinHeight>2.35 && MinOver>.04 && MaxPitch<16.5;
    UE_LOG(LogTemp,Display,TEXT("REGENT_OVERARM targets=%d minHeight=%.3f minAboveShoulder=%.3f"),OnLine,MinHeight,MinOver);
    UE_LOG(LogTemp,Display,TEXT("REGENT_BASIN %s shots=%d walls=%d paths=%d maxPitch=%.2f worstPlan=%.2fms"),OK?TEXT("PASS"):TEXT("FAIL"),Shots,Walls,Paths,MaxPitch,WorstPlan);
    UE_LOG(LogTemp,Display,TEXT("REGENT_CHECK %s basin"),OK?TEXT("PASS"):TEXT("FAIL"));
    FPlatformMisc::RequestExit(false);
}

// Sidestep behind him in Black Mere, then retreat down the quarry walk.
// Only the latter should make him fetch the sword. Only move the player.
void URegentVigil::StudyBoxing(double Dt)
{
    Opponent=Feet+FVector::UpVector*1.91;
    static const bool Film=FParse::Param(FCommandLine::Get(),TEXT("RegentFilm"));
    static const bool PitchStudy=FParse::Param(FCommandLine::Get(),TEXT("RegentPitch"));
    static const bool DodgeKick=FParse::Param(FCommandLine::Get(),TEXT("RegentDodgeKick"));
    static const bool Evade=FParse::Param(FCommandLine::Get(),TEXT("RegentEvade"));
    static int Frame=0,Hits=0,Gloves=0,Completed=0;
    static double Done=-1.,Release=-1.,Pinned=-1.,ThrowPush=0.,HookPush=0.,Peak=0.,LastStrike=0.;
    static FVector Previous=PrevTarget,StrikeStart,Pin,WallAt,Normal,HurlAt,FirstStep;
    static double GripError=0.,RunThrough=0.,Impact=-1.;
    static double ReverseAt=-1.,InRoom=0.,HipLoad=0.,HipDrive=0.;
    static double Apex=0.,LookUp=0.,LookEnd=0.,LiftPush=0.,LiftAt=-1.;
    static double KickAt=-1.,KickPush=0.,KickLift=0.,KickPhase=0.;
    static int Kicks=0;
    static FVector KickTarget;
    static FVector LiftOrigin,LastPalm;
    static double DrawBackSpeed=0.,ChamberSpeed=0.,SendSpeed=0.,ReleaseSpeed=0.;
    static double ReleaseZ=0.,OverShoulder=0.;
    static bool Premature=false,LeftRoom=false,Retrieved=false;
    static bool Mark=false,OnWall=false,Reclaimed=false,Left=false,Right=false;
    auto Cross=[&](double T){return Age>=T && Age-Dt<T;};
    auto Still=[&](const TCHAR* Name)
    {
        if(!Film && !PitchStudy && FApp::CanEverRender()) FScreenshotRequest::RequestScreenshot(FString(Name)+TEXT(".png"),false,false);
    };
    if(Done>=0.)
    {
        if(Clock>Done+.8) FPlatformMisc::RequestExit(false);
        return;
    }
    if(Act==EAct::Rise && Age>.625*RiseTime)
    {
        RingView=FVector(234.52,-364.37,80.37);
        RingFocus=Feet+FVector(.26,-.14,1.66);
        SideView=true;
        if(Cross(.78*RiseTime)) Still(TEXT("Stand"));
        if(Cross(.91*RiseTime)) Still(TEXT("Turn"));
    }
    if(Act==EAct::Draw)
    {
        if(Age<Dt) Still(TEXT("Join"));
        if(Cross(.19*DrawTime)) Still(TEXT("ReachHilt"));
        if(Cross(.37*DrawTime)) Still(TEXT("Grasp"));
        if(Cross(.55*DrawTime)) Still(TEXT("Haul"));
        if(Cross(.76*DrawTime)) Still(TEXT("Clear"));
        const double U=Survey::Fade(.42,.98,Age/DrawTime);
        RingView=FMath::Lerp(FVector(234.52,-364.37,80.37),FVector(235.31,-364.23,81.45),U);
        RingFocus=Feet+FMath::Lerp(FVector(.26,-.14,1.66),FVector(-.16,-.78,2.),U);
    }
    if(Act==EAct::Hurl)
    {
        if(Evade && Age>.40*HurlTime) Dodging=true;
        if(Cross(.11)) Still(TEXT("Set"));
        if(Cross(.28)) Still(TEXT("Chamber"));
        if(Cross(.44)) Still(TEXT("Wind"));
        if(Cross(.47*HurlTime)) Still(TEXT("Drive"));
        if(Cross(.51*HurlTime)) Still(TEXT("Cast"));
        if(Cross(.58*HurlTime)) Still(TEXT("Roll"));
        if(Cross(.67)) Still(TEXT("Release"));
    }
    if(Act==EAct::Hurl && Release<0.)
    {
        const FTransform Hand=Armour->GetBoneTransform(Limb[0].Hand);
        const FVector Palm=Hand.TransformPosition(FVector(1.2,-6.,-14.5));
        GripError=FMath::Max(GripError,FVector::Distance(Palm,Blade->GetComponentLocation())/Survey::WorldScale);
        const double HandSpeed=FVector::Dist(Palm,LastPalm)/(Dt*Survey::WorldScale);
        LastPalm=Palm;
        if(Cross(.167*HurlTime)) DrawBackSpeed=HandSpeed;
        if(Cross(.283*HurlTime)) ChamberSpeed=HandSpeed;
        if(Cross(.384*HurlTime)) SendSpeed=HandSpeed;
        if(Age>=.44*HurlTime) ReleaseSpeed=FMath::Max(ReleaseSpeed,HandSpeed);
    }
    if(FlyingSword && Release<0.)
    {
        Release=Clock;
        ReleaseZ=BladeGrip.Z-Feet.Z;
        OverShoulder=BladeGrip.Z-Armour->GetBoneTransform(Limb[0].Arm).GetLocation().Z/Survey::WorldScale;
        if(Evade)
        {
            // Sidestep as his arm comes forward. The point must miss and
            // stay in the test wall just behind the player's original mark.
            HurlAt=PrevTarget;
            Normal=SwordVelocity.GetSafeNormal2D();
            WallAt=HurlAt+Normal*1.44;
            auto* Wall=NewObject<UBoxComponent>(GetOwner());
            Wall->InitBoxExtent({9.,160.,165.});
            Wall->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
            Wall->SetCollisionResponseToAllChannels(ECR_Ignore);
            Wall->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
            Wall->SetGenerateOverlapEvents(false);
            Wall->SetWorldLocationAndRotation((WallAt+Normal*.09)*Survey::WorldScale,Normal.Rotation());
            Wall->RegisterComponent();
            Dodging=true;
        }
    }
    if(Evade && Release>0. && Clock-Release>.41)
    {
        const double Depth=(BladeTip-WallAt)|Normal;
        const double Walked=FVector::Dist2D(PrevTarget,HurlAt);
        const bool OK=Mark && !ThrowHit && !Hits && Walked>.7 && Depth>.15 && Depth<.22 && Scars.Num()==1;
        UE_LOG(LogTemp,Display,TEXT("REGENT_EVADE %s walked=%.2f hits=%d depth=%.3f scars=%d"),
            OK?TEXT("PASS"):TEXT("FAIL"),Walked,Hits,Depth,Scars.Num());
        UE_LOG(LogTemp,Display,TEXT("REGENT_CHECK %s evasion"),OK?TEXT("PASS"):TEXT("FAIL"));
        FPlatformMisc::RequestExit(false);
        return;
    }
    if(!Armed && !FlyingSword && !Mark)
    {
        Mark=true;
        Pinned=Clock;
        Pin=BladeTip;
        OnWall=FMath::Abs(EmbedNormal.Z)<.72;
        UE_LOG(LogTemp,Display,TEXT("REGENT_PIN %s normal=%.3f skim=%d"),OnWall?TEXT("PASS"):TEXT("FAIL"),EmbedNormal.Z,Skimmed);
        const FVector At=BladeTip+(BladeGrip-BladeTip).GetSafeNormal()*.21;
        const FVector Inward=EmbedNormal.GetSafeNormal2D();
        RingView=At+(Inward^FVector::UpVector)*2.1+Inward*.94+FVector::UpVector*1.08;
        RingFocus=FMath::Lerp(At,BladeGrip,.40);
    }
    // The western bank is farther from the thrower than the old spur.
    // Time the close-up from impact and keep both cameras inside the wall.
    if(Pinned>0. && Clock-Pinned>=.17 && Clock-Dt-Pinned<.17) Still(TEXT("Pin"));
    if(Release>0. && Clock-Release>1.12)
    {
        const FVector At=Feet+FVector::UpVector*1.64;
        if(Act==EAct::Retrieve || Act==EAct::Recover || Reclaimed)
        {
            const FVector Inward=EmbedNormal.GetSafeNormal2D();
            RingView=Pin+(Inward^FVector::UpVector)*4.42+Inward*1.32+FVector::UpVector*1.45;
            RingFocus=FMath::Lerp(At,BladeGrip,.39);
            if(Act==EAct::Recover)
            {
                if(Cross(.35)) Still(TEXT("Reach"));
                if(Cross(.59)) Still(TEXT("Catch"));
                if(Cross(.79)) Still(TEXT("Pull"));
                Reclaimed|=Armed;
            }
        }
        else
        {
            if(KickAt<0. || Clock-KickAt<.65) RingView=FVector(232.18,-375.9,80.35);
            else if(Completed<2) RingView=FVector(232.32,-380.66,80.78);
            else RingView=FVector(234.05,-380.18,80.36);
            RingFocus=At+FRotator(0.,Facing,0.).Vector()*.48;
            if(Completed>=2) RingFocus.Z+=.2;
        }
    }
    if(Act==EAct::Run && !Armed)
    {
        Peak=FMath::Max(Peak,Speed);
        if(!Completed && Cross(.82)) Still(TEXT("Press"));
    }
    if(Recoils>Hits)
    {
        Hits=Recoils;
        LastStrike=Clock;
        StrikeStart=Previous;
        if(Gloves==0 && Impact<0.) Impact=FlightAge;
        if(Act==EAct::Cut && AttackKind==EAttack::Teep)
        {
            ++Kicks;
            KickPhase=Age/CutTime;
            KickAt=Clock;
        }
        if(Act==EAct::Cut && AttackKind==EAttack::Hook)
        {
            ++Gloves;
            if(Uppercut) { LiftAt=Clock; LiftOrigin=Previous; }
            Left|=Side<0.;
            Right|=Side>0.;
        }
    }
    if(LiftAt>0. && Clock-LiftAt<.45)
    {
        auto* PC=GetWorld()->GetFirstPlayerController();
        FMinimalViewInfo POV;
        PC->GetPawn()->CalcCamera(0.f,POV);
        const double Tilt=FRotator::NormalizeAxis(POV.Rotation.Pitch-PC->GetControlRotation().Pitch);
        LookUp=FMath::Max(LookUp,Tilt);
        LookEnd=FMath::Abs(Tilt);
        Apex=FMath::Max(Apex,PrevTarget.Z-LiftOrigin.Z);
        LiftPush=FMath::Max(LiftPush,FVector::Dist2D(PrevTarget,LiftOrigin));
    }
    if(LastStrike>0. && ReverseAt<0.)
    {
        const double D=FVector::Dist2D(StrikeStart,PrevTarget);
        if(Kicks && Gloves==0)
        {
            KickPush=FMath::Max(KickPush,D);
            KickLift=FMath::Max(KickLift,PrevTarget.Z-StrikeStart.Z);
        }
        else if(Gloves==0) ThrowPush=FMath::Max(ThrowPush,D);
        else HookPush=FMath::Max(HookPush,D);
    }
    Previous=PrevTarget;
    // The full running kick sends the player back against the spur.
    // Step along the bank after landing to take the punches on open ground.
    LeaveWall=KickAt>0. && Clock-KickAt>.80 && Clock-KickAt<1.22 && Gloves==0;
    if(Act==EAct::Cut && AttackKind==EAttack::Teep)
    {
        if(Age<=Dt) KickTarget=PrevTarget;
        if(Cross(.13*CutTime)) Still(TEXT("SetFoot"));
        if(Cross(.30*CutTime)) Still(TEXT("Knee"));
        if(Cross(.416*CutTime)) Still(TEXT("DriveHeel"));
        if(Cross(.508*CutTime)) Still(TEXT("Teep"));
        if(Cross(.692*CutTime)) Still(TEXT("Recoil"));
        if(Cross(.85*CutTime)) Still(TEXT("StepDown"));
        if(DodgeKick)
        {
            Dodging=Age>.06;
            if(Age>.84*CutTime)
            {
                const double Walked=FVector::Dist2D(PrevTarget,KickTarget);
                const bool Miss=Walked>1. && Kicks==0 && Recoils==1 && !Connected;
                UE_LOG(LogTemp,Display,TEXT("REGENT_CHECK %s dodge kick walked=%.2f hits=%d"),Miss?TEXT("PASS"):TEXT("FAIL"),Walked,Kicks);
                FPlatformMisc::RequestExit(false);
            }
        }
    }
    if(Act==EAct::Cut && AttackKind==EAttack::Hook)
    {
        const double Hip=Side*FMath::UnwindDegrees(Armour->GetBoneTransform(Pelvis).Rotator().Yaw-Facing);
        if(Age<.25*CutTime) HipLoad=FMath::Max(HipLoad,Hip);
        if(Age<.55*CutTime) HipDrive=FMath::Min(HipDrive,Hip);
        if(Completed==0)
        {
            if(Age<=Dt) FirstStep=Feet;
            if(Age<.5*CutTime) RunThrough=FVector::Dist2D(FirstStep,Feet);
        }
        if(Completed<2)
        {
            if(Cross(.19*CutTime)) Still(Side>0.?TEXT("LoadR"):TEXT("LoadL"));
            if(Cross(.34*CutTime)) Still(Side>0.?TEXT("OpenR"):TEXT("OpenL"));
            if(Cross(.48*CutTime)) Still(Side>0.?TEXT("HitR"):TEXT("HitL"));
            if(Cross(.61*CutTime)) Still(Side>0.?TEXT("EndR"):TEXT("EndL"));
            if(Cross(.85*CutTime)) Still(Side>0.?TEXT("SlipR"):TEXT("SlipL"));
        }
        else if(Completed<4)
        {
            if(Uppercut && Cross(.29*CutTime)) Still(TEXT("Dip"));
            if(Uppercut && Cross(.69*CutTime)) Still(TEXT("LiftOff"));
            if(Cross(.17*CutTime)) Still(Side>0.?TEXT("CoilR"):TEXT("CoilL"));
            if(Cross(.42*CutTime)) Still(Side>0.?TEXT("HookR"):TEXT("HookL"));
            if(Cross(.56*CutTime)) Still(Side>0.?TEXT("FoldR"):TEXT("FoldL"));
        }
        if(Cross(.89*CutTime) && ++Completed==4)
        {
            ReverseAt=Clock;
            Behind=Feet-FRotator(0.,Facing,0.).Vector()*6.;
            Behind.Z=Route.Floor(GetWorld(),Behind);
            Leg=ETrail::Reverse;
        }
    }
    if(ReverseAt>0. && Leg==ETrail::Reverse)
    {
        if(!Armed && Act==EAct::Run && Hollows::InBlackMere(PrevTarget)) InRoom+=Dt;
        if(Clock-ReverseAt>.43) Leg=ETrail::Tunnel;
    }
    if(Leg==ETrail::Tunnel && !Hollows::InBlackMere(PrevTarget)) LeftRoom=true;
    Premature|=!LeftRoom && (Act==EAct::Retrieve || Act==EAct::Recover);
    Retrieved|=LeftRoom && Act==EAct::Retrieve;
    if((Reclaimed && Act==EAct::Run && Age>.36) || Clock>33.)
    {
        const bool Fetch=InRoom>.21 && !Premature && Retrieved && Reclaimed && Armed;
        UE_LOG(LogTemp,Display,TEXT("REGENT_FETCH %s behind=%.3f early=%d left=%d retrieved=%d hip=%.1f/%.1f"),
            Fetch?TEXT("PASS"):TEXT("FAIL"),InRoom,Premature,LeftRoom,Retrieved,HipLoad,HipDrive);
        const bool Lifted=Apex>.16 && Apex<.45 && LookUp>10. && LookEnd<.5 && FMath::Abs(LiftPush-.85)<.065;
        UE_LOG(LogTemp,Display,TEXT("REGENT_UPPERCUT %s height=%.3f push=%.3f pitch=%.2f return=%.2f"),
            Lifted?TEXT("PASS"):TEXT("FAIL"),Apex,LiftPush,LookUp,LookEnd);
        UE_LOG(LogTemp,Display,TEXT("REGENT_HAND release=%.3fm aboveShoulder=%.3fm"),ReleaseZ,OverShoulder);
        const bool Accelerated=ReleaseZ>2.35 && OverShoulder>.04 &&
            ChamberSpeed>.08 && ChamberSpeed<DrawBackSpeed && SendSpeed>ChamberSpeed &&
            ReleaseSpeed>1.45*SendSpeed;
        UE_LOG(LogTemp,Display,TEXT("REGENT_HURL %s gripError=%.4f flight=%.3f runningHook=%.3f handSpeed=%.2f/%.2f/%.2f/%.2f"),
            Accelerated?TEXT("PASS"):TEXT("FAIL"),GripError,Impact,RunThrough,DrawBackSpeed,ChamberSpeed,SendSpeed,ReleaseSpeed);
        const bool Kicked=Kicks==1 && KickPhase>=.355 && KickPhase<.62 && KickLift>.48 && KickPush>4.3;
        UE_LOG(LogTemp,Display,TEXT("REGENT_TEEP %s count=%d phase=%.3f lift=%.3f push=%.3f speed=%.2f"),
            Kicked?TEXT("PASS"):TEXT("FAIL"),Kicks,KickPhase,KickLift,KickPush,KickSpeed);
        const bool OK=Kicked && !DodgeKick && Mark && OnWall && ThrowHit && Scars.Num()>0 && ThrowPush>2.6 && HookPush>.72 && HookPush<.95 &&
            GripError<.01 && Impact>0. && Impact<.2 && RunThrough>.45 && RunThrough<1.85 &&
            Peak>10.5 && Left && Right && Fetch && HipLoad>16. && HipDrive< -29. && BladeTip.Equals(Pin,.002)
            && Lifted && Accelerated;
        UE_LOG(LogTemp,Display,TEXT("REGENT_BOX %s thrown=%.3f hooks=%d recoil=%.3f sprint=%.2f scars=%d regained=%d"),
            OK?TEXT("PASS"):TEXT("FAIL"),ThrowPush,Gloves,HookPush,Peak,Scars.Num(),Reclaimed);
        UE_LOG(LogTemp,Display,TEXT("REGENT_CHECK %s boxing frames=%d"),OK?TEXT("PASS"):TEXT("FAIL"),Frame);
        if(Film) UAudioMixerBlueprintLibrary::StopRecordingOutput(GetWorld(),EAudioRecordingExportType::WavFile,
            TEXT("BlackMere"),TEXT(""));
        Done=Clock;
        return;
    }
    // Hold a single broadside camera from the late draw through the
    // recovery. Capture real subframes at 120 Hz for quarter-speed review.
    if(PitchStudy && !Film && Clock>5.62+5.+RiseTime+.68*DrawTime &&
        (Release<0. || Clock-Release<.74))
    {
        RingView=FVector(234.89,-364.23,80.96);
        RingFocus=Base+FVector(-.16,-.84,1.84);
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Mere%04d.png"),Frame++),false,false);
    }
    if(Film && Clock>5.62)
    {
        if(!Frame) UAudioMixerBlueprintLibrary::StartRecordingOutput(GetWorld(),36.f);
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Mere%04d.png"),Frame++),false,false);
    }
}

void URegentVigil::Study(double Dt,bool Looking)
{
    // Measure the final solved pose, including limb constraints and floor contact.
    static const bool TraceMotion=FParse::Param(FCommandLine::Get(),TEXT("RegentMotion"));
    if(TraceMotion && Act!=EAct::Weep)
    {
        const auto Point=[&](int Index){return Armour->GetBoneTransform(Index).GetLocation()/Survey::WorldScale;};
        const FVector Tip=Blade->GetComponentTransform().TransformPosition(FVector(0,0,-165))/Survey::WorldScale;
        UE_LOG(LogTemp,Display,TEXT("REGENT_MOTION %.5f %d %d %.4f %.3f %.3f %.3f %.3f %s %s %s %s %s %s %s %s"),
            Clock,int(Act),int(AttackKind),Age,Side,Facing,Speed,Pace,*Feet.ToString(),*Point(Pelvis).ToString(),
            *Point(Chest).ToString(),*Point(Limb[0].Hand).ToString(),*Point(Limb[1].Hand).ToString(),
            *Point(Limb[0].Foot).ToString(),*Point(Limb[1].Foot).ToString(),*Tip.ToString());
    }
    if(BoxingReview()) return StudyBoxing(Dt);
    static const bool Film=FParse::Param(FCommandLine::Get(),TEXT("RegentFilm"));
    static bool Failed=false,Interrupted=false,Started=false,Unstuck=false;
    static int Cuts=0,Frame=0;
    static double Continuous=0.,Peak=0.,GripError=0.;
    static double Finished=-1.;
    // Compare the animated bones in world space, independently of the IK
    // targets. A planted toe must not spin in place as the root turns.
    static bool Supported[2]{};
    static FTransform Sole[2];
    static double PrevYaw=Facing,Slide=0.,Spin=0.;
    static double BeforePivot=Facing;
    static int TurningFrames=0;
    static int PivotFrames=0;
    const bool Turning=FMath::Abs(FMath::UnwindDegrees(Facing-PrevYaw))>.04;
    for(int I=0;I<2;++I)
    {
        const FTransform Foot=Armour->GetBoneTransform(Limb[I].Foot);
        if(Planted[I] && Supported[I])
        {
            Slide=FMath::Max(Slide,FVector::Distance(Foot.GetLocation(),Sole[I].GetLocation())*.01);
            Spin=FMath::Max(Spin,FMath::RadiansToDegrees(Foot.GetRotation().AngularDistance(Sole[I].GetRotation())));
            if(Turning) ++TurningFrames;
            if(Turning && Leg==ETrail::Reverse) ++PivotFrames;
        }
        Supported[I]=Planted[I];
        Sole[I]=Foot;
    }
    PrevYaw=Facing;
    auto Cross=[&](double At){return Age>=At && Age-Dt<At;};
    auto Snapshot=[&](const TCHAR* Name)
    {
        if(!Film && FApp::CanEverRender()) FScreenshotRequest::RequestScreenshot(FString(Name)+TEXT(".png"),false,false);
    };
    if(Finished>=0.)
    {
        if(Trail()<0)
        {
            if(Clock>Finished+.7) FPlatformMisc::RequestExit(false);
            return;
        }
        static double Far=-1.;
        if(int(Clock/5.)!=int((Clock-Dt)/5.))
            UE_LOG(LogTemp,Display,TEXT("REGENT_TRAIL %d leg=%d time=%.2f at %s"),Trail(),int(Leg),Clock,*Feet.ToString());
        if(Leg==ETrail::Reverse && Act==EAct::Cut && Cross(.83*CutTime))
        {
            const bool Pivot=PivotFrames>=3 && Spin<.25 && Slide<.005 &&
                FMath::Abs(FMath::UnwindDegrees(Facing-BeforePivot))>145.;
            UE_LOG(LogTemp,Display,TEXT("REGENT_PIVOT %s moving=%d drift=%.5fm spin=%.4fdeg"),
                Pivot?TEXT("PASS"):TEXT("FAIL"),PivotFrames,Slide,Spin);
            Failed|=!Pivot;
            Leg=ETrail::Tunnel;
        }
        else if(Leg==ETrail::Tunnel && Act==EAct::Cut && Cross(.83*CutTime))
        {
            Failed|=Outside || FVector::Dist2D(Feet,Base)<26.;
            Leg=ETrail::Sill;
        }
        else if(Leg==ETrail::Sill && Act==EAct::Cut && Cross(.83*CutTime))
        {
            Failed|=Outside || FVector::Dist2D(Feet,TrailPoint(Trail()))>Reach+.05;
            Leg=ETrail::Away;
        }
        else if(Leg==ETrail::Away && Act==EAct::Guard && Away>3.)
        {
            Snapshot(TEXT("Entrance"));
            Failed|=!Outside || FVector::Dist2D(Feet,FRegentPath::Guard(TrailPoint(Trail())))>.27;
            Leg=ETrail::Near;
        }
        else if(Leg==ETrail::Near && Act==EAct::Cut && Cross(.52*CutTime))
        {
            Failed|=!Outside || Away>0. || FVector::Dist2D(Feet,Post)>2.9;
            Leg=ETrail::Leave;
        }
        else if(Leg==ETrail::Leave && Act==EAct::Guard && Away>0. && Far<0.) Far=Clock-Dt;
        else if(Leg==ETrail::Leave && Act==EAct::Return)
        {
            Failed|=Far<0. || FMath::Abs(Clock-Far-DepartTime)>Dt+.001;
            UE_LOG(LogTemp,Display,TEXT("REGENT_GUARD %s wait=%.3f"),Failed?TEXT("FAIL"):TEXT("PASS"),Clock-Far);
            Leg=ETrail::Home;
        }
        else if(Act==EAct::Weep)
        {
            const bool Anchored=TurningFrames>12 && Slide<.005 && Spin<.25;
            UE_LOG(LogTemp,Display,TEXT("REGENT_PLANT %s moving=%d drift=%.5fm spin=%.4fdeg"),
                Anchored?TEXT("PASS"):TEXT("FAIL"),TurningFrames,Slide,Spin);
            Failed|=!Anchored;
            const FVector Target=Base+FRotator(0.,Route.Yaw(),0.).RotateVector(Hilt()*Scale);
            const bool Reset=!Failed && Leg==ETrail::Home && FVector::Dist(Feet,Base)<.005 &&
                FVector::Dist(Blade->GetComponentLocation()/Survey::WorldScale,Target)<.002;
            UE_LOG(LogTemp,Display,TEXT("REGENT_RETURN %s"),Reset?TEXT("PASS"):TEXT("FAIL"));
            FPlatformMisc::RequestExit(false);
        }
        return;
    }
    static FVector Last=Feet;
    Focus=Feet+FVector(0.,0.,2.13);
    if(Act==EAct::Rush) Focus+=(RushEnd-Feet).GetClampedToMaxSize(.75);
    if(Leg==ETrail::Gap || (Leg==ETrail::Pool && Leaping()))
        Focus=FVector(229.,-374.7,81.02);
    auto Test=[&](bool Value,const TCHAR* Label)
    {
        if(!Value && !Failed)
            UE_LOG(LogTemp,Error,TEXT("REGENT_CHECK FAIL %s time=%.3f"),Label,Clock);
        Failed|=!Value;
    };
    if(Looking) Continuous+=Dt;
    else
    {
        if(Continuous>2. && Clock<6.) Interrupted=true;
        Continuous=0.;
    }
    if(Clock>.7 && Clock<1.42) Test(Looking,TEXT("off-centre view across the pool"));
    if(Clock>5.1 && Clock<5.6) Test(!Looking,TEXT("looking away"));
    if(Act==EAct::Weep && Cross(1.))
    {
        // The ward passage is open along its length. Its natural sidewall
        // must still stop a thrust or charge across the passage.
        FVector Along(198.,-299.,96.3);
        Along.Z=Route.Floor(GetWorld(),Along);
        FVector End;
        Test(Route.Lane(GetWorld(),Along,{192.,-299.,96.3},End),TEXT("blocked ward passage"));
        const FVector Across=Along+FVector(0.,10.,0.);
        Test(!Route.Leap(GetWorld(),Along,Across,.45,false,End),TEXT("leap through stone"));
        Test(!Route.Lane(GetWorld(),Along,Across,End),TEXT("charge through stone"));

        // Find a real low shelf that lets the armour through while
        // blocking an overhead cut. Do not tie the test to a prop.
        bool LowRoof=false;
        FCollisionQueryParams Query(SCENE_QUERY_STAT(RegentRoof),false,GetWorld()->GetFirstPlayerController()->GetPawn());
        Query.AddIgnoredComponent(Route.Self);
        for(const auto& Line:Survey::Hollows())
        {
            for(FVector P:Line)
            {
                if(!Hollows::UnderHill(P)) continue;
                P.Z=Route.Floor(GetWorld(),P);
                FHitResult Hit;
                if(!GetWorld()->LineTraceSingleByChannel(Hit,(P+FVector::UpVector*3.5)*Survey::WorldScale,
                    (P+FVector::UpVector*5.25)*Survey::WorldScale,ECC_Pawn,Query) ||
                    !Hit.GetComponent() || !Hit.GetComponent()->ComponentHasTag(TEXT("HollowRock")) ||
                    !Route.Lane(GetWorld(),P,P,End)) continue;
                LowRoof=true;
                Test(!Route.Leap(GetWorld(),P,P,0.,true,End),TEXT("raised blade through rock"));
                break;
            }
            if(LowRoof) break;
        }
        Test(LowRoof,TEXT("missing low ceiling test site"));
    }
    const FVector Grip=Blade->GetComponentLocation()/Survey::WorldScale;
    const FVector Point=Grip-Blade->GetUpVector()*(1.65*Scale);
    if(Act==EAct::Weep || Act==EAct::Rise)
    {
        Test(FVector::Distance(Grip,Base+FRotator(0.,Route.Yaw(),0.).RotateVector(Hilt()*Scale))<.002,TEXT("blade moved before reaching"));
        Test(FVector::Dist(Feet,Base)<.005,TEXT("seated feet drifted"));
    }
    if(Act==EAct::Weep && Cross(1.18)) Snapshot(TEXT("Across"));
    if(Act==EAct::Weep && Cross(3.35)) Snapshot(TEXT("Vigil"));
    if(Act==EAct::Weep && Cross(4.52)) Snapshot(TEXT("Profile"));
    if(Act==EAct::Rise)
    {
        if(!Started)
        {
            Started=true;
            Test(Interrupted && Continuous>=WatchTime-.0001 && Continuous<WatchTime+Dt+.001,
                TEXT("uninterrupted gaze"));
        }
        if(Cross(.233*RiseTime)) Snapshot(TEXT("Lift"));
        if(Cross(.508*RiseTime)) Snapshot(TEXT("Brace"));
        if(Cross(.744*RiseTime)) Snapshot(TEXT("Rise"));
    }
    if(Act==EAct::Draw)
    {
        if(Cross(.37*DrawTime)) Snapshot(TEXT("Hilt"));
        if(Cross(.587*DrawTime)) Snapshot(TEXT("Loose"));
        if(Cross(.817*DrawTime)) Snapshot(TEXT("Arm"));
        Unstuck|=Point.Z>Base.Z+.2;
    }
    if(Act==EAct::Run || Act==EAct::Circle || Act==EAct::Rush || Act==EAct::Cut || (Act==EAct::Draw && Age>.34*DrawTime))
    {
        for(int I=0;I<2;++I)
        {
            if(I && Act==EAct::Draw && Age<.95*DrawTime) continue;
            const FTransform Hand=Armour->GetBoneTransform(Limb[I].Hand);
            const FVector Centre=Hand.TransformPosition(FVector(1.2,I?6.:-6.,-14.5))*.01;
            const FVector Target=Grip+Blade->GetUpVector()*(I?.17*Scale:0.);
            GripError=FMath::Max(GripError,FVector::Dist(Centre,Target));
        }
    }
    static double TopRush=0.,SideStep=0.,Upright=0.,Bias=0.,Push=0.,LastHit=-1.;
    static int BeforeRush=-1,Supports[2]{};
    static FVector StartDodge;
    static TWeakObjectPtr<UBoxComponent> Backstop;
    static int Hits=0;
    static FVector AtHit,Prior=PrevTarget;
    if(Recoils>Hits)
    {
        Test(Act==EAct::Cut && Recoils==Hits+1 && Recoils<=Cuts+1,TEXT("unearned contact"));
        Hits=Recoils;
        AtHit=Prior;
        LastHit=Clock;
    }
    if(LastHit>0. && Clock-LastHit>=.235)
    {
        const double Distance=FVector::Dist2D(AtHit,PrevTarget);
        if(Distance<1.) Push=FMath::Max(Push,Distance);
        LastHit=-1.;
    }
    Prior=PrevTarget;
    if(Act==EAct::Circle)
    {
        SideStep+=FVector::Dist2D(Feet,Last);
        Bias=FMath::Max(Bias,FMath::Abs(GuardBias));
        Upright=FMath::Max(Upright,-Blade->GetUpVector().Z);
        if(Openings==1 && Cross(CircleTime*.52)) Snapshot(TEXT("Feint"));
    }
    if(Act==EAct::Rush)
    {
        for(int I=0;I<2;++I) Supports[I]+=Planted[I] && Speed>6.;
        if(Cross(.215))
        {
            BeforeRush=Hits;
            StartDodge=PrevTarget;
            // The Cart Door route also deliberately steps off the committed
            // line. Use ordinary player movement so a miss tests both bodies.
            Dodging=Trail()==0;
            // In the Cleft test give the capsule only 12 cm of room behind
            // it. Isolate the collision check from the slope of the shelf.
            if(Trail()==1)
            {
                const FVector Axis=(RushEnd-Launch).GetSafeNormal2D();
                const auto* Pawn=GetWorld()->GetFirstPlayerController()->GetCharacter();
                const double RadiusCm=Pawn->GetCapsuleComponent()->GetScaledCapsuleRadius();
                auto* Wall=NewObject<UBoxComponent>(GetOwner());
                Wall->InitBoxExtent({8.,130.,130.});
                Wall->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
                Wall->SetCollisionResponseToAllChannels(ECR_Ignore);
                Wall->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
                Wall->SetGenerateOverlapEvents(false);
                Wall->SetWorldLocationAndRotation(Pawn->GetActorLocation()+Axis*(RadiusCm+20.),Axis.Rotation());
                Wall->RegisterComponent();
                Backstop=Wall;
            }
        }
        TopRush=FMath::Max(TopRush,FVector::Dist2D(Feet,Last)/Dt);
        if(Cross(.23)) Snapshot(TEXT("Accelerate"));
        if(Cross(.69)) Snapshot(TEXT("Rush"));
        if(Cross(.97)) Snapshot(TEXT("Dash"));
    }
    if(Act==EAct::Cut && AttackKind==EAttack::Hip)
    {
        Dodging=false;
        if(Cross(.18*CutTime)) Snapshot(TEXT("BraceHip"));
        if(Cross(.43*CutTime)) Snapshot(TEXT("Hip"));
        if(Cross(.68*CutTime)) Snapshot(TEXT("Follow"));
    }
    if(Act==EAct::Run)
    {
        Test(Unstuck,TEXT("ran before drawing"));
        Peak=FMath::Max(Peak,FVector::Dist2D(Last,Feet)/Dt);
        if(Cross(.33)) Snapshot(TEXT("Pursuit"));
        if(Cross(.61)) Snapshot(TEXT("Closing"));
    }
    Last=Feet;
    static int Swept=0,Chopped=0,Thrust=0,Hips=0;
    static double HighJump=0.,LongJump=0.;
    if(Leaping())
    {
        if(InAir()) Test(!Planted[0] && !Planted[1],TEXT("foot pinned during flight"));
        if(Cross(.82*CutTime))
        {
            Test(Feet.Equals(Landing,.001) && FMath::Abs(Feet.Z-Route.Floor(GetWorld(),Feet))<.01,TEXT("leap landing"));
            double& Distance=AttackKind==EAttack::Slam?HighJump:LongJump;
            Distance=FMath::Max(Distance,FVector::Dist2D(Launch,Landing));
        }
        if(AttackKind==EAttack::Slam)
        {
            if(Cross(.22*CutTime)) Snapshot(TEXT("Load"));
            if(Cross(.46*CutTime)) Snapshot(TEXT("Flight"));
            if(Cross(.62*CutTime)) Snapshot(TEXT("Drop"));
            if(Cross(.715*CutTime)) Snapshot(TEXT("Slam"));
            if(Cross(.85*CutTime)) Snapshot(TEXT("Recover"));
        }
    }
    if(Act==EAct::Cut && Cuts==0 && Cross(.27*CutTime)) Snapshot(TEXT("Windup"));
    if(Act==EAct::Cut && Cuts==0 && Cross(.39*CutTime)) Snapshot(TEXT("Start"));
    if(Act==EAct::Cut && Cuts==0 && Cross(.47*CutTime)) Snapshot(TEXT("Swing"));
    if(Act==EAct::Cut && Cuts==0 && Cross(.55*CutTime)) Snapshot(TEXT("End"));
    if(Act==EAct::Cut && Cuts==0 && Cross(.63*CutTime)) Snapshot(TEXT("Cross"));
    if(Act==EAct::Cut && Cuts==3 && Cross(.03*CutTime)) Snapshot(TEXT("Guard"));
    if(Act==EAct::Cut && Cross(.92*CutTime))
    {
        ++Cuts;
        if(AttackKind==EAttack::Sweep) ++Swept;
        if(AttackKind==EAttack::Slam) ++Chopped;
        if(AttackKind==EAttack::Thrust) ++Thrust;
        if(AttackKind==EAttack::Hip)
        {
            ++Hips;
            if(Trail()==0)
            {
                const double Moved=FVector::Dist2D(StartDodge,PrevTarget);
                const bool Miss=Moved>2. && BeforeRush==Hits && RecoilVelocity.IsZero();
                UE_LOG(LogTemp,Display,TEXT("REGENT_DODGE %s walked=%.2f hits=%d"),Miss?TEXT("PASS"):TEXT("FAIL"),
                    Moved,Hits-BeforeRush);
                Test(Miss,TEXT("knockback on a miss"));
                Test(Tracked>.4 && Tracked<1.6,TEXT("charge correction"));
            }
            else
            {
                Test(Hits==BeforeRush+1,TEXT("hip cut missed centre"));
                if(Trail()==1)
                {
                    const double Moved=FVector::Dist2D(StartDodge,PrevTarget);
                    const bool Blocked=Backstop.IsValid() && Moved>.03 && Moved<.16 && RecoilVelocity.IsZero();
                    UE_LOG(LogTemp,Display,TEXT("REGENT_WALL %s stopped=%.3f"),Blocked?TEXT("PASS"):TEXT("FAIL"),Moved);
                    Test(Blocked,TEXT("recoil crossed backstop"));
                    if(Backstop.IsValid()) Backstop->DestroyComponent();
                }
            }
        }
        if(Cuts==2) FollowGuard=true;
        if(Cuts==3) SideView=true;
        if(Cuts==4)
        {
            Retreat=Feet+(FVector(228.,-381.,78.)-Feet).GetSafeNormal2D()*9.55;
            Retreat.Z=Route.Floor(GetWorld(),Retreat);
            Leg=ETrail::Gap;
        }
        if(Cuts==6) Leg=ETrail::Runway;
        if(Cuts==7)
        {
            BeforePivot=Facing;
            Behind=Feet-FRotator(0.,Facing,0.).Vector()*2.2;
            Behind.Z=Route.Floor(GetWorld(),Behind);
            if(Film) Leg=ETrail::Reverse;
        }
        if(Cuts==(Film?10:7))
        {
            if(Film) Test(PivotFrames>=3 && Spin<.25 && Slide<.005,TEXT("planted turn"));
            UE_LOG(LogTemp,Display,TEXT("REGENT_FOOTWORK rush=%.3f hip=%d orbit=%.2f bias=%.2f upright=%.3f hits=%d push=%.3f"),
                TopRush,Hips,SideStep,Bias,Upright,Hits,Push);
            UE_LOG(LogTemp,Display,TEXT("REGENT_STRIDES left=%d right=%d correction=%.3f"),Supports[1],Supports[0],Tracked);
            Test(Supports[0]>0 && Supports[1]>0,TEXT("missed sprint supports"));
            Test(Swept>=2 && Chopped>=1 && Thrust>=1 && LongJump>7.34 && HighJump>5.53,TEXT("long jumps"));
            Test(Hips>=1 && FMath::IsNearlyEqual(TopRush,AWyndHorse::SprintSpeed,.05),TEXT("sprint and hip cut"));
            Test(SideStep>.85 && Bias>.6 && Upright>.92,TEXT("circle and guard"));
            Test(Hits>0 && Push>.18 && Push<.65,TEXT("blade knockback"));
            Test(Started && GripError<.01,TEXT("pursuit or weapon alignment"));
            UE_LOG(LogTemp,Display,TEXT("REGENT_CHECK %s peak=%.2f gripError=%.3f sweeps=%d slam=%d thrust=%d slamJump=%.2f thrustJump=%.2f frames=%d"),
                Failed?TEXT("FAIL"):TEXT("PASS"),Peak,GripError,Swept,Chopped,Thrust,HighJump,LongJump,Frame);
            if(Film)
            {
                UAudioMixerBlueprintLibrary::StopRecordingOutput(GetWorld(),EAudioRecordingExportType::WavFile,
                    TEXT("BlackMere"),TEXT(""));
            }
            Finished=Clock;
            if(Trail()>=0) Leg=ETrail::Reverse;
            return;
        }
    }
    if(Film && Clock>5.62)
    {
        if(!Frame) UAudioMixerBlueprintLibrary::StartRecordingOutput(GetWorld(),36.f);
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Mere%04d.png"),Frame++),false,false);
    }
}
