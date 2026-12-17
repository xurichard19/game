#include "WyndHorse.h"
#include "BayManeComponent.h"
#include "Explorer.h"
#include "Survey.h"
#include "Components/PoseableMeshComponent.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "UnrealClient.h"

// Use the ordinary bay, streaming, sight traces, map arrival and tick path.
// Only the walker's route is scripted. Play.cmd horsecheck 900p wynd [night|film]
void ARoamController::InspectWyndHorse()
{
    auto Fail=[](const TCHAR* Reason)
    {
        UE_LOG(LogTemp,Error,TEXT("HORSE_REVIEW FAIL Wynd %s"),Reason);
        FPlatformMisc::RequestExit(false);
    };
    TActorIterator<AWyndHorse> It(GetWorld());
    if(!It) return Fail(TEXT("missing horse"));
    auto& Bay=**It;
    if(InspectionFrame==0)
    {
        bMinimap=false;
        if(!JumpToLandmark(ELandmark::Wynd)) return Fail(TEXT("landing"));
        SetLighting(FParse::Param(FCommandLine::Get(),TEXT("AuditNight")));
        ++InspectionFrame;
    }
    if(InspectionFrame>1471)
    {
        if(Bay.Steps || Bay.Mane || Bay.GetActorEnableCollision()) return Fail(TEXT("distance culling"));
        UE_LOG(LogTemp,Display,TEXT("HORSE_REVIEW PASS Wynd wander, follow, wait, pass, climb, return and release"));
        FPlatformMisc::RequestExit(false);
        return;
    }
    // Hold off the approach until streaming is finished, including on a cold cache.
    if(!Bay.Steps)
    {
        if(GetWorld()->GetTimeSeconds()>25.) return Fail(TEXT("streaming"));
        return;
    }
    const int32 I=InspectionFrame++-1;
    const double Time=double(I)/30.;
    auto Ramp=[Time](double A,double B){return FMath::Clamp((Time-A)/(B-A),0.,1.);};
    const double Pass=Ramp(11.,16.),Climb=Ramp(26.,34.);
    double S=-11.+6.8*Ramp(2.,4.)+13.*Pass+10.4*Climb;
    double Side=FMath::Lerp(.05,1.72,Survey::Fade(10.,11.,Time))-
        2.07*Survey::Fade(14.4,16.,Time);
    if(I>=1200) { S=-4.2; Side=-.18; }
    FVector P=Bay.Street(S,Side)+FVector(0.,0.,.96);
    GetPawn()->SetActorLocation(P*Survey::WorldScale,false,nullptr,ETeleportType::TeleportPhysics);
    const FVector Target=Bay.GetActorLocation()/Survey::WorldScale+FVector(0.,0.,1.39);
    SetControlRotation((Target-P-FVector(0.,0.,.77)).Rotation());
    if(I==0 || I==1200) PlayerCameraManager->SetGameCameraCutThisFrame();
    if(!Bay.Mane || !Bay.GetActorEnableCollision() || !Bay.Mesh->GetSkinnedAsset() ||
       Bay.Mesh->GetNumMaterials()!=2 || Bay.GetActorTransform().ContainsNaN())
        return Fail(TEXT("body or mane"));
    if(I%90==0 || I==295 || I==758 || I==1170 || I==1470)
        UE_LOG(LogTemp,Display,TEXT("WYND_HORSE t=%.2f player=%.2f bay=%.2f speed=%.2f dir=%.0f follow=%d wait=%d gap=%.2f mane=%.3f"),
            Time,S,Bay.Along,Bay.Speed,Bay.Direction,Bay.Following,Bay.Waiting,
            FVector::Dist2D(P,Target),Bay.Mane->ManeReach());
    if(I==58 && (Bay.Following || Bay.Along>5.9 || Bay.Speed<.65))
        return Fail(TEXT("wandering"));
    if(I==165 && (!Bay.Following || Bay.Speed<.6)) return Fail(TEXT("approach"));
    if(I==295 && (!Bay.Waiting || Bay.Speed>.06 || FMath::Abs(Bay.Along-S-2.95)>.22))
        return Fail(TEXT("personal space"));
    if(I==600 && (!Bay.Following || Bay.Direction<0. || Bay.Along<.2 || Bay.Speed<.5))
        return Fail(TEXT("turn and follow"));
    if(I==758 && (!Bay.Following || Bay.Speed>.08 || FMath::Abs(S-Bay.Along-2.95)>.25))
        return Fail(TEXT("settle"));
    if(I==1170 && (!Bay.Following || Bay.Along<15.7 || Bay.Speed>.08))
        return Fail(TEXT("upper flight"));
    if(I==1470)
    {
        if(Bay.Following || Bay.Direction>0. || Bay.Speed<.45 || Bay.Along>=16.4)
            return Fail(TEXT("return to wandering"));
        if(!JumpToLandmark(ELandmark::Grounds)) return Fail(TEXT("leave"));
    }
    const bool Film=FParse::Param(FCommandLine::Get(),TEXT("HorseFilm"));
    if((Film && I<=780) || I==60 || I==195 || I==295 || I==408 || I==510 ||
        I==605 || I==756 || I==955 || I==1140)
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("WyndBay%04d.png"),I),false,false);
}
