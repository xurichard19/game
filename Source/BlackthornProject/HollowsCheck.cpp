#include "Explorer.h"
#include "Survey.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Engine/World.h"
#include "Misc/CommandLine.h"
#include "UnrealClient.h"

// In a review session only, drive the real character controller through both
// directions of each branch. No teleportation between corners of a passage.
void ARoamController::InspectHollows()
{
    static const bool Patrol=FParse::Param(FCommandLine::Get(),TEXT("HollowsWalk"));
    static const bool Night=FParse::Param(FCommandLine::Get(),TEXT("AuditNight"));
    static const bool Timing=FParse::Param(FCommandLine::Get(),TEXT("HollowsTiming"));
    struct FFrame { const TCHAR* Name; double E,S,H,Pitch,Yaw; bool Time=false; };
    static const FFrame Views[]={
        {TEXT("Approach"),108,301,101.3,9,-98},
        {TEXT("Mouth"),97,304,99,Survey::HollowView().Pitch,Survey::HollowView().Yaw,true},
        {TEXT("Descent"),85,309,97,-10,-59},
        {TEXT("Arch"),68,294,91.5,19,120},
        {TEXT("Hewers"),74,274,90,0,-93},
        {TEXT("Dry"),66,239,91,5,74},
        {TEXT("Vault"),96,219,91,11,-63,true},
        {TEXT("Belfry"),96,226,91,14,-45},
        {TEXT("Casting"),81,225,91,17,22},
        {TEXT("Windlass"),86,179,106,-4,-23},
        {TEXT("Cleft"),141,195,113,2,-90},
        {TEXT("Passage"),121,207,93,-1,133},
        {TEXT("Tally"),171,262,91,-9,34},
        {TEXT("Grille"),201,311,96.5,2,0},
        {TEXT("Ward"),187,327,97,4,41},
        {TEXT("LowRoad"),108,277,83,-10,54},
        {TEXT("Mere"),116,271,78.42,2,84,true},
        {TEXT("Shore"),128,272,78,4,77},
        {TEXT("Lantern"),136.1,270,78.4,-6,80},
        {TEXT("Climb"),126,252,82,6,-82},
        {TEXT("Chapel"),185,213,94,-4,0}
    };
    static int Pass=0,Leg=0,Age=0,Count=0,Faults=0,Wades=0;
    static double LastTime=0;
    static TArray<double> Times;
    auto* Move=GetCharacter()->GetCharacterMovement();
    const FVector P=GetPawn()->GetActorLocation()*.01;
    if(InspectionFrame++==0)
    {
        bMinimap=false;
        SetLighting(Night);
        if(!JumpToLandmark(ELandmark::Hollows)) ++Faults;
        return;
    }
    if(InspectionFrame<14) return;
    const auto& Routes=Survey::Hollows();
    if(InspectionFrame==14 && Patrol)
    {
        FCollisionQueryParams Q(SCENE_QUERY_STAT(HollowTest),false,GetPawn());
        int Probes=0;
        // Rays pierce both sides of each underground chamber.
        auto Blocked=[&](FVector A,FVector B)
        {
            ++Probes;
            FHitResult Hit;
            if(!GetWorld()->LineTraceSingleByChannel(Hit,A*100.,B*100.,ECC_Pawn,Q))
            {
                UE_LOG(LogTemp,Warning,TEXT("HOLLOW_OPEN %s -> %s"),*A.ToString(),*B.ToString());
                ++Faults;
            }
        };
        // The former gate is an open rock passage in both directions.
        ++Probes;
        if(GetWorld()->LineTraceTestByChannel({19200.,-29900.,9730.},{19800.,-29900.,9730.},ECC_Pawn,Q))
        {
            UE_LOG(LogTemp,Warning,TEXT("HOLLOW_BLOCK Ward passage"));
            ++Faults;
        }
        // Walk the irregular transition from the two-metre terrain grid
        // to the much finer rock skin. Include both sides of each seam.
        for(double N=173.; N<=317.; N+=.25)
        for(double E=-451.; E<=-291.; E+=.25)
        {
            const double Edge=Survey::PortalMargin(N,E);
            if(Edge<-.8 || Edge>.8) continue;
            const double H=Survey::Elevation(N,E);
            Blocked({N,E,H+4.},{N,E,H-31.});
        }
        for(const auto& Route:Routes)
        for(auto Foot:Route)
        {
            if(Survey::PortalMargin(Foot.X,Foot.Y)>-3. || Survey::Elevation(Foot.X,Foot.Y)-Foot.Z<5.) continue;
            const auto Eye=Foot+FVector(0,0,1.25);
            Blocked(Eye,Eye+FVector(0,0,29));
            Blocked(Eye,Eye-FVector(0,0,4));
            for(int J=0;J<8;++J)
            {
                const double A=UE_DOUBLE_PI*.25*J;
                Blocked(Eye,Eye+FVector(50.*FMath::Cos(A),50.*FMath::Sin(A),0.));
            }
        }
        UE_LOG(LogTemp,Display,TEXT("HOLLOW_PROBES %d failures=%d"),Probes,Faults);
    }
    if(Pass>=(Patrol?Routes.Num()*2:int(UE_ARRAY_COUNT(Views))))
    {
        if(Patrol)
        {
            const int Splashes=CastChecked<AWalker>(GetPawn())->WetFootfalls;
            if(Wades!=6 || Splashes<6) ++Faults;
            UE_LOG(LogTemp,Display,TEXT("HOLLOW_WATER crossings=%d splashes=%d"),Wades,Splashes);
        }
        UE_LOG(LogTemp,Display,TEXT("HOLLOWS_CHECK %s count=%d failures=%d"),Faults?TEXT("FAIL"):TEXT("PASS"),Count,Faults);
        FPlatformMisc::RequestExit(false);
        return;
    }
    if(Patrol)
    {
        const auto& Line=Routes[Pass/2];
        const auto At=[&](int I){return Line[Pass%2?Line.Num()-1-I:I];};
        if(!Leg)
        {
            if(Age==0 && !FinishTravel((At(0)+FVector(0.,0.,1.19))*100.,(At(1)-At(0)).Rotation()))
            {
                UE_LOG(LogTemp,Warning,TEXT("HOLLOW_START failed pass %d"),Pass);
                ++Faults;
            }
            if(++Age>=18) { Age=0; Leg=1; }
            return;
        }
        const auto Diff=At(Leg)-P;
        static bool Wading=false;
        if(CastChecked<AWalker>(GetPawn())->InWater()) Wading=true;
        if(Diff.Size2D()>.16 && ++Age<390)
        {
            SetControlRotation(Diff.GetSafeNormal2D().Rotation());
            if(Age==1) Press(EKeys::W,true);
            return;
        }
        Press(EKeys::W,false);
        Move->StopMovementImmediately();
        if(Age>=390 || FMath::Abs(Diff.Z+.90)>.56 || !Move->IsMovingOnGround())
        {
            UE_LOG(LogTemp,Warning,TEXT("HOLLOW_BLOCK pass=%d leg=%d tick=%d position=%s target=%s"),Pass,Leg,Age,*P.ToString(),*At(Leg).ToString());
            ++Faults;
            if(Age>=390) Leg=Line.Num()-1;
        }
        ++Count;
        Age=0;
        if(++Leg==Line.Num())
        {
            // Only the three low branches enter the mere. The loop past
            // the upper pool is high enough to leave the player's feet dry.
            const bool LowRoute=Pass/2>=6 && Pass/2<=8;
            if(Wading!=LowRoute)
            {
                UE_LOG(LogTemp,Warning,TEXT("HOLLOW_SHORE pass=%d wet=%d"),Pass,int(Wading));
                ++Faults;
            }
            if(Wading) ++Wades;
            Wading=false;
            ++Pass;
            Leg=0;
        }
        return;
    }
    const auto& Stop=Views[Pass];
    if(!Age)
    {
        const FVector Point(500.-Stop.S,Stop.E-500.,Stop.H+1.09);
        if(!FinishTravel(Point*100.,{Stop.Pitch,Stop.Yaw,0.})) ++Faults;
    }
    if(Age==38)
    {
        FScreenshotRequest::RequestScreenshot(FString(Stop.Name)+TEXT(".png"),false,false);
        UE_LOG(LogTemp,Display,TEXT("HOLLOW_VIEW %s %s"),Stop.Name,*P.ToString());
        ++Count;
    }
    if(++Age<45) return;
    if(Timing && Stop.Time)
    {
        const double Now=FPlatformTime::Seconds();
        if(Age==45) Times.Reset();
        else Times.Add((Now-LastTime)*1000.);
        LastTime=Now;
        SetControlRotation({Stop.Pitch,Stop.Yaw+Age-45.,0.});
        if(Age<405) return;
        Times.Sort();
        double Sum=0.;
        for(auto Ms:Times) Sum+=Ms;
        UE_LOG(LogTemp,Display,TEXT("HOLLOW_TIME %s mean=%.2fms p95=%.2fms"),Stop.Name,Sum/Times.Num(),Times[341]);
    }
    ++Pass;
    Age=0;
}
