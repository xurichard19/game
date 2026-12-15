#include "Explorer.h"
#include "Survey.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Misc/CommandLine.h"
#include "UnrealClient.h"

// Real control input, fixed 60 Hz simulation. Start from a normal resting
// state and cross solid parapets. The actor is never moved during a jump.
void ARoamController::CheckRoaming(int32 Frame)
{
    AWalker* Walker=CastChecked<AWalker>(GetPawn());
    auto* Movement=Walker->GetCharacterMovement();
    static const bool Film=FParse::Param(FCommandLine::Get(),TEXT("ValeMistFilm"));
    static bool OK=true, Started=false, Wet=false;
    static double Peak=0.,Origin=0.,StartVelocity=0.,FallVelocity=0.;
    const FVector P=Walker->GetActorLocation()*.01;
    if(Frame<30) return;
    struct FJump { double North,East,Heading,Crest; int32 Delay; const TCHAR* Name; };
    static constexpr FJump Jumps[]={
        {-178.,15.,0.,-174.,29,TEXT("Market")},
        {120.,10.,0.,123.1,18,TEXT("High")},
        {90.8,166.,180.,87.,26,TEXT("Wall")},
    };
    constexpr int JumpFrames=292,End=JumpFrames*UE_ARRAY_COUNT(Jumps);
    if(Frame-30<End)
    {
        const int I=(Frame-30)/JumpFrames, Local=(Frame-30)%JumpFrames;
        const auto& J=Jumps[I];
        const int T=Local-18-J.Delay;
        if(Local==0)
        {
            bMinimap=false;
            Started=I==0?JumpToLandmark(ELandmark::Grounds):Travel(Survey::ToUV(J.North,J.East));
            SetControlRotation(FRotator(-20.,J.Heading,0.));
            Peak=0.; Wet=false;
        }
        if(Local==18) Press(EKeys::W,true);
        if(T==0) { Origin=P.Z; Press(EKeys::SpaceBar,true); }
        if(T==3) Press(EKeys::SpaceBar,false);
        if(T==6) StartVelocity=Movement->Velocity.Z;
        if(T==39) FallVelocity=Movement->Velocity.Z;
        if(T>=1 && T<=40) Peak=FMath::Max(Peak,P.Z-Origin);
        if(T==52) Press(EKeys::W,false);
        if(T>=45) Wet |= Walker->InWater();
        if(Film && I==0 && Local>=6 && Local<216 && Local%2==0)
        {
            const double Down=Survey::Fade(59.,135.,Local),Up=Survey::Fade(159.,215.,Local);
            SetControlRotation(FRotator(-12.-57.*Down+62.*Up,0.,0.));
            FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Vault%03d.png"),(Local-6)/2),false,false);
        }
        else if(T==26 || T==52)
            FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("%s%d.png"),J.Name,T),false,false);
        if(Local==JumpFrames-1)
        {
            const double Past=(P.X-J.Crest)*(J.Heading>90.?-1.:1.);
            const bool Passed=Started && Past>.7 && Peak>1.23 && StartVelocity>300. && FallVelocity< -160.
                && Movement->IsMovingOnGround() && (I==2 || Wet);
            UE_LOG(LogTemp,Display,TEXT("VALE_VAULT %s %s start=%d past=%.2f apex=%.2f vz=%.0f/%.0f wet=%d pos=%s"),
                J.Name,Passed?TEXT("PASS"):TEXT("FAIL"),int(Started),Past,Peak,StartVelocity,FallVelocity,int(Wet),*P.ToString());
            OK &= Passed;
        }
        return;
    }
    // Reverse before the opaque band. The walker must stay on this side.
    constexpr int Retreat=354;
    const int Back=Frame-30-End;
    if(Back<Retreat)
    {
        if(Back==0)
        {
            Started=Travel(Survey::ToUV(-211.,-453.));
            SetControlRotation(FRotator(0.,-95.,0.));
        }
        if(Back==12) { Press(EKeys::W,true); Press(EKeys::LeftShift,true); }
        if(Back==164)
        {
            Started &= Veil>.24f && Veil<.94f && ReturnTime==0.f;
            Press(EKeys::W,false); Press(EKeys::S,true);
        }
        if(Back==341){Press(EKeys::S,false);Press(EKeys::LeftShift,false);}
        if(Back==Retreat-1)
        {
            const bool Clear=Started && P.Y< -430. && Veil==0.f && ReturnTime==0.f;
            OK &= Clear;
            UE_LOG(LogTemp,Display,TEXT("VALE_RETREAT %s pos=%s"),Clear?TEXT("PASS"):TEXT("FAIL"),*P.ToString());
        }
        return;
    }
    // Each start lies on a different cart track or trail. Walk through
    // moving fog with the minimap on, hidden, and with the map expanded.
    struct FExit { FVector2D Road,Edge; };
    static const FExit Routes[]={
        {{-209,-430},{-215,-500}},{{450,196},{500,208}},
        {{-144,443},{-129,500}},{{-436,-166},{-500,-146}}
    };
    constexpr int Span=507;
    const int I=(Back-Retreat)/Span,T=(Back-Retreat)%Span;
    if(I>=UE_ARRAY_COUNT(Routes))
    {
        // Run along the deck, release movement, then jump from rest.
        const int Step=Back-Retreat-Span*UE_ARRAY_COUNT(Routes);
        const double Speed=Movement->Velocity.Size2D();
        if(Step==0)
        {
            OK &= JumpToLandmark(ELandmark::Grounds);
            SetControlRotation(FRotator(0.,-90.,0.));
        }
        if(Step==12) Press(EKeys::W,true);
        if(Step==30)
        {
            OK &= FMath::IsNearlyEqual(Speed,500.,1.);
            Press(EKeys::LeftShift,true);
        }
        if(Step==48)
        {
            OK &= FMath::IsNearlyEqual(Speed,1000.,1.);
            Press(EKeys::W,false);
        }
        // Injected keys enter the next PlayerTick. Sample before that tick's
        // movement handler, then verify the capsule did not move at all.
        static FVector Released;
        if(Step==49)
        {
            OK &= !IsInputKeyDown(EKeys::W);
            Released=P;
        }
        if(Step==50)
        {
            const double Drift=FVector::Dist2D(Released,P)*100.;
            OK &= Speed<1. && Drift<.1;
            UE_LOG(LogTemp,Display,TEXT("VALE_STOP speed=%.2f cm/s drift=%.2f cm"),Speed,Drift);
            Press(EKeys::LeftShift,false);
        }
        if(Step==55) { Origin=P.Z; Press(EKeys::SpaceBar,true); }
        if(Step==58) Press(EKeys::SpaceBar,false);
        if(Step==80) { Peak=P.Z-Origin; OK &= Peak>1.28 && Peak<1.34; }
        if(Step==93) OK &= Movement->IsFalling() && Movement->Velocity.Z< -600.;
        if(Step==100)
        {
            OK &= Movement->IsMovingOnGround();
            Press(EKeys::C,true);
        }
        if(Step==103) { OK &= Movement->IsCrouching(); Press(EKeys::C,false); }
        if(Step==110)
        {
            OK &= !Movement->IsCrouching();
            Press(EKeys::W,true);
            Press(EKeys::LeftShift,true);
        }
        if(Step==136) Press(EKeys::C,true);
        static FVector SlideStart;
        if(Step==139)
        {
            SlideStart=P;
            Press(EKeys::C,false);
            Press(EKeys::W,false);
            Press(EKeys::LeftShift,false);
        }
        if(Step==150) OK &= Walker->IsSliding() && Movement->IsCrouching() && Speed>500. && Speed<900.;
        if(Step==186)
        {
            const double Distance=FVector::Dist2D(P,SlideStart);
            OK &= Distance>2.5 && Distance<4. && Speed<1. && !Movement->IsCrouching() && !Walker->IsSliding();
            UE_LOG(LogTemp,Display,TEXT("VALE_SLIDE distance=%.2f m stopped=%.2f crouched=%d"),Distance,Speed,int(Movement->IsCrouching()));
            Press(EKeys::W,true);
            Press(EKeys::LeftShift,true);
        }
        if(Step==212) Press(EKeys::C,true);
        if(Step==215) Press(EKeys::C,false);
        if(Step==220) OK &= Walker->IsSliding() && Speed>750.;
        if(Step==242)
        {
            OK &= !Walker->IsSliding() && !Movement->IsCrouching() && Speed>950.;
            UE_LOG(LogTemp,Display,TEXT("VALE_RESUME speed=%.2f cm/s"),Speed);
            Press(EKeys::C,true);
        }
        if(Step==295)
        {
            OK &= !Walker->IsSliding() && Movement->IsCrouching() && Speed<225.;
            Press(EKeys::C,false);
            Press(EKeys::W,false);
            Press(EKeys::LeftShift,false);
        }
        if(Step<300) return;
        OK &= !Movement->IsCrouching() && Movement->IsMovingOnGround();
        UE_LOG(LogTemp,Display,TEXT("VALE_STRIDE rise=%.2f m landed=%d"),Peak,int(Movement->IsMovingOnGround()));
        UE_LOG(LogTemp,Display,TEXT("VALE_ROAM %s"),OK?TEXT("PASS"):TEXT("FAIL"));
        FPlatformMisc::RequestExit(false); return;
    }
    static FVector From,Arrival;
    static float Thickest;
    static bool Partial,Inland,Walking;
    static int Transfers;
    if(T==0)
    {
        const auto& R=Routes[I];
        const FVector2D Dir=(R.Edge-R.Road).GetSafeNormal();
        const FVector2D At=R.Edge-Dir*47.;
        Started=Travel(Survey::ToUV(At.X,At.Y));
        SetControlRotation(FRotator(-3.,FVector(Dir,0.).Rotation().Yaw,0.));
        SetLighting(I%2==1);
        bMinimap=I!=1;
        Partial=Inland=Walking=false;
        Transfers=0; Thickest=0.f;
    }
    if(T==18)
    {
        From=P;
        Press(EKeys::W,true); Press(EKeys::LeftShift,true);
    }
    if(T>18)
    {
        Thickest=FMath::Max(Thickest,Veil);
        Partial |= Veil>.23f && Veil<.74f;
        if(FVector::Dist2D(P,From)>100.)
        {
            ++Transfers; Arrival=P; From=P;
            Inland=Veil>.999f && ReturnTime>1.6f &&
                FVector::DotProduct(P.GetSafeNormal2D(),GetControlRotation().Vector())<0. &&
                FMath::Max(FMath::Abs(P.X),FMath::Abs(P.Y))>400.;
            Press(EKeys::LeftShift,false);
            if(!Film || I!=0) Press(EKeys::W,false);
        }
        if(Transfers==1 && FVector::Dist2D(P,Arrival)>1.2) Walking=true;
    }
    if(Film && I==0 && T==450) Press(EKeys::W,false);
    if(I==2 && (T==166 || T==202)) Press(EKeys::M,true);
    if(I==2 && (T==168 || T==204)) Press(EKeys::M,false);
    if(Film && I==0 && T>=22 && T<462 && T%2==0)
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Veil%03d.png"),(T-22)/2),false,false);
    else if(T==93 || T==181 || T==266 || T==413)
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Edge%d_%d.png"),I,T),false,false);
    if(T==Span-2)
    {
        Press(EKeys::W,false); Press(EKeys::LeftShift,false);
        const bool Passed=Started && Partial && Transfers==1 && Inland && Walking && Veil==0.f &&
            Movement->IsMovingOnGround() && !Walker->InWater();
        OK &= Passed;
        UE_LOG(LogTemp,Display,TEXT("VALE_MIST %d %s start=%d peak=%.2f hops=%d inward=%d walked=%d final=%s"),
            I,Passed?TEXT("PASS"):TEXT("FAIL"),int(Started),Thickest,Transfers,int(Inland),int(Walking),*P.ToString());
    }
}
