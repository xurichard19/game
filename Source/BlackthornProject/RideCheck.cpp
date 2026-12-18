#include "Explorer.h"
#include "WyndHorse.h"
#include "BayManeComponent.h"
#include "WyndSidearm.h"
#include "WyndReelAudio.h"
#include "GroundsMode.h"
#include "Audio.h"
#include "Misc/FileHelper.h"
#include "Survey.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/CapsuleComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "UnrealClient.h"

namespace
{
    // Compare surfaces without wind, weapons or ambience. Three gallop
    // strides per surface in the order declared by FHoofSounds::EGround.
    bool HoofPreview()
    {
        TArray<int16> Samples;
        FHoofSounds Mix;
        if(!Mix.Load()) return false;
        for(int32 I=0;I<int32(FHoofSounds::EGround::Count);++I)
        {
            double Energy=0.;
            for(int32 Frame=0;Frame<40000;++Frame)
            {
                const int32 Beat=Frame%11400;
                if(Frame<34200 && (Beat==0 || Beat==1915 || Beat==3785 || Beat==5700))
                    Mix.Strike(FHoofSounds::EGround(I),Beat<3700?.76f:.88f,Beat>=3700);
                const float Sound=Mix.Next();
                if(!FMath::IsFinite(Sound) || FMath::Abs(Sound)>1.25f) return false;
                Energy+=Sound*Sound;
                Samples.Add(int16(23750.f*Sound));
            }
            if(Energy<1.) return false;
            UE_LOG(LogTemp,Display,TEXT("HORSE_SOUND surface=%d energy=%.2f"),I,Energy);
        }
        TArray<uint8> Wave;
        SerializeWaveFile(Wave,reinterpret_cast<const uint8*>(Samples.GetData()),Samples.Num()*sizeof(int16),1,24000);
        return FFileHelper::SaveArrayToFile(Wave,*(FPaths::ProjectSavedDir()/TEXT("Hoofbeats.wav")));
    }
}

// Stage the bay at the historic Wynd test start. Production and the
// unattended horse test both start at Market Bridge.
void ARoamController::InspectRide()
{
    auto Fail=[](const TCHAR* Why)
    {
        UE_LOG(LogTemp,Error,TEXT("HORSE_REVIEW FAIL ride %s"),Why);
        FPlatformMisc::RequestExit(false);
    };
    auto* Walker=GetCharacter();
    auto* Move=Walker->GetCharacterMovement();
    if(!InspectionFrame)
    {
        if(FParse::Param(FCommandLine::Get(),TEXT("HorseSound")) && !HoofPreview())
            return Fail(TEXT("hoof audio"));
        bMinimap=false;
        SetLighting(FParse::Param(FCommandLine::Get(),TEXT("AuditNight")));
        if(!JumpToLandmark(ELandmark::Wynd)) return Fail(TEXT("arrival"));
        auto* Start=StreetHorse.Get();
        if(!Start) return Fail(TEXT("missing bay"));
        Start->SetHome(Start->Street(6.8,-.97),(-Start->UpStreet).Rotation().Yaw);
        ++InspectionFrame;
        return;
    }
    auto* Bay=StreetHorse.Get();
    if(!Bay || (InspectionFrame==1 && !Bay->Steps))
    {
        if(GetWorld()->GetTimeSeconds()>25.) return Fail(TEXT("streaming"));
        return;
    }
    const int32 Samples=FMath::Max(1,FMath::RoundToInt(1./(30.*GetWorld()->GetDeltaSeconds())));
    const int32 TickIndex=InspectionFrame++-1;
    const int32 I=TickIndex/Samples;
    const bool Stride=FParse::Param(FCommandLine::Get(),TEXT("HorseStride"));
    const int32 Rack=FParse::Param(FCommandLine::Get(),TEXT("HorseRifle"))?13:
        FParse::Param(FCommandLine::Get(),TEXT("HorseCompact"))?10:0;
    const bool Armed=Rack || FParse::Param(FCommandLine::Get(),TEXT("HorseArms"));
    if(I>=21 && FParse::Param(FCommandLine::Get(),TEXT("HorseRoads")))
    {
        if(!Riding()) return Fail(TEXT("road rider"));
        return InspectRideRoads(*Bay);
    }
    static int32 ContactFrames;
    static double Slip,PeakPoll,Reach,TopSpeedTime;
    static FVector LastPoll;
    static double MaxSpeed,Peak,WalkSpeed,Heading,Before,MinEye,MaxEye,StillZ,JumpHeight;
    static bool Jumped,Grounded;
    static float OriginalStep,OriginalSlope;
    if(!TickIndex)
    {
        MaxSpeed=Peak=WalkSpeed=JumpHeight=0.;
        MinEye=10.;
        MaxEye=0.;
        Jumped=Grounded=false;
        if(Armed)
        {
            auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
            const auto* Shop=Mode->WyndHomes().FindByPredicate([](const FWyndDoor& Door)
                {return Door.Home==EWyndHome::Armory;});
            if(!Shop || !Mode->OpenHouse(*Shop) ||
               !CastChecked<AWalker>(Walker)->CollectSidearm(Rack)) return Fail(TEXT("armory pickup"));
            Mode->SetRoom(EOrraRoom::Outside);
        }
        ContactFrames=0;
        Slip=PeakPoll=Reach=TopSpeedTime=0.;
        const FVector Near=Bay->GetActorLocation()+Bay->Across*155.+FVector::UpVector*98.;
        if(!FinishTravel(Near,(-Bay->Across).Rotation())) return Fail(TEXT("approach"));
        Heading=Bay->GetActorRotation().Yaw;
        Before=Walker->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
        OriginalStep=Move->MaxStepHeight;
        OriginalSlope=Move->GetWalkableFloorAngle();
    }
    // Aim across the lane for the second shot, independently of the reins.
    if(Armed && !Stride && I>=69 && I<=107)
    {
        const double Time=double(TickIndex)/Samples;
        const double Across=Survey::Fade(69.,85.,Time)*(1.-Survey::Fade(91.,107.,Time));
        SetControlRotation(FRotator(-7.,Heading+41.*Across,0.));
    }
    const double Speed=Walker->GetVelocity().Size2D()/Survey::WorldScale;
    MaxSpeed=FMath::Max(MaxSpeed,Speed);
    if(Riding() && I>=33 && (Stride || I<=236))
    {
        const double Dt=GetWorld()->GetDeltaSeconds();
        const auto Poll=Bay->Mesh->GetBoneTransform(Bay->Head);
        const FVector Local=Bay->GetActorTransform().InverseTransformPosition(Poll.GetLocation())/Survey::WorldScale;
        if(Local.ContainsNaN()) return Fail(TEXT("head motion"));
        if(I>33) PeakPoll=FMath::Max(PeakPoll,FVector::Dist(Local,LastPoll)/Dt);
        if(PeakPoll>4.) return Fail(TEXT("abrupt head motion"));
        LastPoll=Local;
        if(Speed>10.5 && !Move->IsFalling()) TopSpeedTime+=Dt;
        for(const auto& Foot:Bay->Feet)
        {
            if(!Foot.Loaded) continue;
            const auto Toe=Bay->Mesh->GetBoneTransform(Foot.Toe);
            if(Toe.ContainsNaN()) return Fail(TEXT("invalid riding toe"));
            const double Error=FVector::Dist(Toe.GetLocation()/Survey::WorldScale,Foot.Plant.GetLocation());
            Slip=FMath::Max(Slip,Error);
            Reach=FMath::Max(Reach,Foot.ReleaseOffset.Size());
            ++ContactFrames;
        }
    }
    if(I>=42 && I<93 && Riding())
    {
        FMinimalViewInfo Eye;
        Walker->CalcCamera(GetWorld()->GetDeltaSeconds(),Eye);
        const double Height=(Eye.Location.Z-Walker->GetActorLocation().Z)/Survey::WorldScale;
        MinEye=FMath::Min(MinEye,Height);
        MaxEye=FMath::Max(MaxEye,Height);
        if(Eye.Location.ContainsNaN() || FMath::Abs(Eye.Rotation.Roll)>.01) return Fail(TEXT("saddle camera"));
    }
    if(I>106 && I<193)
    {
        if(Move->IsFalling()) Jumped=true;
        if(Jumped && Move->IsMovingOnGround()) Grounded=true;
        Peak=FMath::Max(Peak,Walker->GetVelocity().Z/Survey::WorldScale);
    }
    if(I>280 && I<=312)
        JumpHeight=FMath::Max(JumpHeight,(Walker->GetActorLocation().Z-StillZ)/Survey::WorldScale);
    if(TickIndex%Samples) return;
    if(I>=256 && FParse::Param(FCommandLine::Get(),TEXT("HorseStay")))
    {
        static double Furthest;
        if(I==256) Furthest=0.;
        FVector Point;
        if(Riding() || !HorsePosition(Point) || FVector::Dist2D(Point,Bay->Home)>6.51)
            return Fail(TEXT("wandering after dismount"));
        Furthest=FMath::Max(Furthest,FVector::Dist2D(Point,Bay->Home));
        SetControlRotation((Point*Survey::WorldScale+FVector::UpVector*130.-PlayerCameraManager->GetCameraLocation()).Rotation());
        if(I%90==0)
            UE_LOG(LogTemp,Display,TEXT("BAY_STAY t=%d point=%s speed=%.2f"),I,*Point.ToString(),Bay->Speed);
        if(I==976)
        {
            if(Furthest<1.) return Fail(TEXT("no movement after dismount"));
            UE_LOG(LogTemp,Display,TEXT("HORSE_REVIEW PASS dismount wander=%.2fm"),Furthest);
            FPlatformMisc::RequestExit(false);
        }
        return;
    }
    // The existing offline audio renderer mixes in 1/60 s blocks. Capture
    // every second image, including shots and reloads, for a 30 fps film.
    if(FParse::Param(FCommandLine::Get(),TEXT("HorseMix")))
    {
        if(Samples!=2) return Fail(TEXT("use 60 Hz for HorseMix"));
        if(I==5) Wynd::ReelAudio::Start(GetWorld(),9.f);
        if(I==256) Wynd::ReelAudio::Stop(GetWorld(),TEXT("Saddle"));
    }
    auto Hold=[&](const FKey& Key,int32 Start,int32 End)
    {
        if(I==Start) Press(Key,true);
        if(I==End) Press(Key,false);
    };
    if(I==11 && !CanMount()) return Fail(TEXT("mount prompt"));
    Hold(EKeys::E,12,14);
    if(Armed && !Stride)
    {
        auto* Rider=CastChecked<AWalker>(Walker);
        auto* Weapon=Rider->HeldItem();
        if(!Weapon) return Fail(TEXT("equipped weapon"));
        static FVector ShotEye,ShotDirection;
        if(I==88)
        {
            FMinimalViewInfo Aim;
            Aim.Rotation=GetControlRotation();
            RiderCamera(Aim);
            ShotEye=Aim.Location;
            ShotDirection=Aim.Rotation.Vector();
        }
        if(I==90 && ((ShotDirection|(Weapon->LastShot().End-ShotEye).GetSafeNormal())<.99 ||
           FMath::Abs(FMath::FindDeltaAngleDegrees(Heading,Bay->RideYaw))>1.))
            return Fail(TEXT("aim independent of steering"));
        Hold(EKeys::LeftMouseButton,44,46);
        Hold(EKeys::LeftMouseButton,88,90);
        Hold(EKeys::LeftMouseButton,115,117);
        Hold(EKeys::R,141,143);
        Hold(EKeys::Q,208,210);
        Hold(Rack?EKeys::One:EKeys::Two,222,224);
        if(I>=38 && I<=191 && !Weapon->Drawn()) return Fail(TEXT("lost drawn item"));
        if(I==70 || I==103 || I==140)
        {
            const int32 Shots=I==70?1:I==103?2:3;
            if(Weapon->LastShot().Index!=uint32(Shots) || Weapon->Remaining()!=Weapon->Style().Capacity-Shots ||
               !Weapon->Ready()) return Fail(TEXT("mounted shot"));
            FMinimalViewInfo Eye;
            Rider->CalcCamera(GetWorld()->GetDeltaSeconds(),Eye);
            if(FVector::Dist(Rider->Eyes()->GetComponentLocation(),Eye.Location)>.01)
                return Fail(TEXT("hand camera"));
        }
        if(I==207 && (Weapon->Reloading() || Weapon->Remaining()!=Weapon->Style().Capacity)) return Fail(TEXT("mounted reload"));
        if(I==219 && Weapon->Drawn()) return Fail(TEXT("mounted holster"));
        if(I==242 && FVector::Dist(Rider->Eyes()->GetComponentLocation(),PlayerCameraManager->GetCameraLocation())>.5)
            return Fail(TEXT("dismount hand camera"));
        if(I==255 && !Weapon->Ready()) return Fail(TEXT("dismounted weapon"));
        if((I==45 || I==89 || I==116 || I==177) && !FParse::Param(FCommandLine::Get(),TEXT("HorseFilm")))
            FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Arms%04d.png"),I),false,false);
    }
    // A longer flat run on Market Bridge isolates stride changes from
    // the Wynd grade. Stage only the start, then drive the normal controls.
    if(Stride)
    {
        if(I>=18 && !Riding()) return Fail(TEXT("stride rider"));
        if(I==173 && (!Bay->Mane || Bay->Mane->StreamStrength()<.62)) return Fail(TEXT("sprint mane"));
        if(I==27)
        {
            const FVector Start(-178.,-14.,0.);
            const FVector At=Start+FVector(0.,0.,Bay->RidingFloor(Start+FVector(0.,0.,10.))+1.4);
            Walker->SetActorLocation(At*Survey::WorldScale,false,nullptr,ETeleportType::TeleportPhysics);
            Move->bForceNextFloorCheck=true;
            Bay->RideYaw=90.;
            SetControlRotation(FRotator(-7.,90.,0.));
        }
        Hold(EKeys::W,40,235);
        Hold(EKeys::LeftShift,100,235);
        Hold(EKeys::Right,106,111);
        Hold(EKeys::Left,111,116);
        static double Right,Left,Slow,Fast;
        if(I==31) Right=Left=Slow=Fast=0.;
        if(Armed)
        {
            Hold(EKeys::Right,164,170);
            Hold(EKeys::Left,170,176);
            if(I==170) Right=Bay->YawRate;
            if(I==176) Left=Bay->YawRate;
            FVector Motion=FVector::ZeroVector;
            FRotator Tilt=FRotator::ZeroRotator;
            ReinMotion(Motion,Tilt);
            if(I>=65 && I<=96) Slow=FMath::Max(Slow,Motion.Size());
            if(I>=160 && I<=186) Fast=FMath::Max(Fast,Motion.Size());
        }
        if(I==158 && !Bay->RightLead) return Fail(TEXT("right canter lead"));
        Hold(EKeys::SpaceBar,187,189);
        if(I%15==0) UE_LOG(LogTemp,Display,TEXT("STRIDE t=%d v=%.2f pos=%s slip=%.3fmm"),
            I,Speed,*(Walker->GetActorLocation()/Survey::WorldScale).ToString(),Slip*1000.);
        if(I==300)
        {
            if(Armed)
            {
                UE_LOG(LogTemp,Display,TEXT("RIDE_REINS right=%.2f left=%.2f walk=%.2fmm sprint=%.2fmm"),
                    Right,Left,Slow*1000.,Fast*1000.);
                if(Right<42. || Left>-38. || Slow<.001 || Slow>.004 || Fast<.013 || Fast>.032 ||
                   !CastChecked<AWalker>(Walker)->HeldItem()->Ready())
                    return Fail(TEXT("arrows or rein motion"));
            }
            UE_LOG(LogTemp,Display,TEXT("RIDE_CONTACT frames=%d slip=%.3fmm correction=%.3fm max_poll_speed=%.2f"),
                ContactFrames,Slip*1000.,Reach,PeakPoll);
            if(TopSpeedTime<1.2 || !Move->IsMovingOnGround() || Speed>.05 || ContactFrames<70 ||
               Slip>.002 || !Jumped) return Fail(TEXT("sustained gallop, jump or planted toe"));
            UE_LOG(LogTemp,Display,TEXT("HORSE_REVIEW PASS stride sprint=%.2f gallop=%.2fs"),MaxSpeed,TopSpeedTime);
            FPlatformMisc::RequestExit(false);
        }
        if(I>=188 && Move->IsFalling()) Jumped=true;
        if(I>=31 && I<=293 && (FParse::Param(FCommandLine::Get(),TEXT("HorseFilm")) ||
            I%15==0 || (I>=150 && I<=222 && I%3==0)))
            FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Ride%04d.png"),I),false,false);
        return;
    }
    Hold(EKeys::W,35,147);
    Hold(EKeys::LeftShift,57,129);
    Hold(EKeys::SpaceBar,106,108);
    Hold(EKeys::SpaceBar,114,116);
    Hold(EKeys::E,118,120);
    Hold(EKeys::D,199,214);
    Hold(EKeys::E,236,238);
    if(I%15==0)
        UE_LOG(LogTemp,Display,TEXT("RIDE t=%d mounted=%d speed=%.2f vz=%.2f pos=%s yaw=%.1f"),
            I,Riding(),Speed,Walker->GetVelocity().Z/Survey::WorldScale,
            *(Walker->GetActorLocation()/Survey::WorldScale).ToString(),Bay->RideYaw);
    if(I>=18 && I<=236 && !Riding()) return Fail(TEXT("lost rider"));
    if(I==53) WalkSpeed=Speed;
    if(I==95 && Bay->RightLead) return Fail(TEXT("left canter lead"));
    if(I==195 && (!Jumped || !Grounded || Peak<4. || WalkSpeed<1.3 || WalkSpeed>1.85 || MaxSpeed<9.))
        return Fail(TEXT("walk sprint jump landing"));
    if(I==230 && (FMath::Abs(FMath::FindDeltaAngleDegrees(Bay->RideYaw,Heading))<20. || Speed>.05))
        return Fail(TEXT("steering or stop"));
    if(I==255)
    {
        if(FVector::Dist2D(Bay->Home,Bay->GetActorLocation()/Survey::WorldScale)>.18)
            return Fail(TEXT("dismount home"));
        if(Riding() || !Bay->GetActorEnableCollision() || !Move->IsMovingOnGround() ||
            Move->MaxStepHeight!=OriginalStep || !FMath::IsNearlyEqual(Move->GetWalkableFloorAngle(),OriginalSlope) ||
            FMath::Abs(Walker->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()-Before)>.01)
            return Fail(TEXT("dismount"));
        SetControlRotation((Bay->GetActorLocation()-Walker->GetActorLocation()).GetSafeNormal2D().Rotation());
    }
    Hold(EKeys::E,260,262);
    if(I==280) StillZ=Walker->GetActorLocation().Z;
    Hold(EKeys::SpaceBar,280,282);
    Hold(EKeys::SpaceBar,289,291);
    if(I==312 && (!Riding() || !Move->IsMovingOnGround() || JumpHeight<.95 || JumpHeight>1.25))
        return Fail(TEXT("single standing jump"));
    Hold(EKeys::S,315,334);
    Hold(EKeys::A,315,329);
    if(I==330 && ((Walker->GetVelocity()|Bay->GetActorForwardVector())>-75. ||
        FMath::Abs(FMath::FindDeltaAngleDegrees(Bay->RideYaw,Heading))>19.)) return Fail(TEXT("turn and back"));
    Hold(EKeys::M,342,344);
    if(I==349 && (!IsMapOpen() || !Riding() || Speed>.02)) return Fail(TEXT("map pause"));
    if(I==352)
    {
        if(!Riding() || !JumpToLandmark(ELandmark::Grounds) || Riding()) return Fail(TEXT("remount and travel"));
    }
    Hold(EKeys::SpaceBar,367,369);
    if(I==373 && !Move->IsFalling()) return Fail(TEXT("on-foot jump"));
    if(I==409)
    {
        UE_LOG(LogTemp,Display,TEXT("RIDE_CONTACT frames=%d slip=%.3fmm correction=%.3fm max_poll_speed=%.2f"),
            ContactFrames,Slip*1000.,Reach,PeakPoll);
        if(ContactFrames<30 || Slip>.002) return Fail(TEXT("ridden hoof contact"));
        FVector Marker;
        if(Bay->Steps || !Move->IsMovingOnGround() || !HorsePosition(Marker) ||
           FVector::Dist2D(Marker,Bay->Home)>6.51 || FVector::Dist2D(Marker,Bay->Base)>55.)
            return Fail(TEXT("release or horse marker"));
        if(MaxEye-MinEye<.008 || MaxEye-MinEye>.09) return Fail(TEXT("vertical camera travel"));
        UE_LOG(LogTemp,Display,TEXT("HORSE_REVIEW PASS ride walk=%.2f sprint=%.2f takeoff=%.2f camera_span=%.3fm jump=%.2fm"),
            WalkSpeed,MaxSpeed,Peak,MaxEye-MinEye,JumpHeight);
        FPlatformMisc::RequestExit(false);
    }
    if((FParse::Param(FCommandLine::Get(),TEXT("HorseFilm")) && I<=255) ||
        I==10 || I==37 || I==66 || I==100 || I==121 || I==142 || I==193 || I==230 || I==253)
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Ride%04d.png"),I),false,false);
}

// Drive each surveyed road in both directions, including the joints with
// steeper approaches. Stage each start separately so one snag can't hide
// failures on later roads. All translation after the start uses RideInput.
void ARoamController::InspectRideRoads(AWyndHorse& Bay)
{
    struct FSurveyRun
    {
        int32 Index=0,Failed=0,Airborne=0;
        bool Start=true;
        double Best=0.,Stuck=0.;
    };
    static FSurveyRun Run;
    const auto& Streets=Survey::Streets();
    if(Run.Index>=2*Streets.Num())
    {
        UE_LOG(LogTemp,Display,TEXT("HORSE_REVIEW %s roads legs=%d failed=%d airborne=%d"),
            Run.Failed?TEXT("FAIL"):TEXT("PASS"),Run.Index,Run.Failed,Run.Airborne);
        Run=FSurveyRun();
        FPlatformMisc::RequestExit(false);
        return;
    }
    const auto& Road=Streets[Run.Index/2];
    // The last few metres trigger the mist return. Clip along the road,
    // preserving its grade, before the separate boundary test takes over.
    auto Station=[](FVector P,FVector To)
    {
        double T=0.;
        for(int32 Axis=0;Axis<2;++Axis)
            if(FMath::Abs(P[Axis])>492. && To[Axis]!=P[Axis])
                T=FMath::Max(T,(FMath::Clamp(P[Axis],-492.,492.)-P[Axis])/(To[Axis]-P[Axis]));
        return FMath::Lerp(P,To,FMath::Clamp(T,0.,1.));
    };
    FVector A=Station(Road.A,Road.B),B=Station(Road.B,Road.A);
    if(Run.Index%2) Swap(A,B);
    auto* Walker=GetCharacter();
    auto* Move=Walker->GetCharacterMovement();
    auto Advance=[&](const TCHAR* Why)
    {
        if(Why)
        {
            ++Run.Failed;
            UE_LOG(LogTemp,Display,TEXT("HORSE_ROAD %s id=%d reverse=%d at=%s goal=%s"),
                Why,Run.Index/2,Run.Index%2,*(Walker->GetActorLocation()/Survey::WorldScale).ToString(),*B.ToString());
        }
        ++Run.Index;
        Run.Start=true;
    };
    if(Run.Start)
    {
        FHitResult Floor;
        const FVector Top=A*Survey::WorldScale,Up=FVector::UpVector*175.;
        FCollisionQueryParams Query(SCENE_QUERY_STAT(RideRoad),false,Walker);
        if(!GetWorld()->LineTraceSingleByChannel(Floor,Top+Up,Top-Up,ECC_Pawn,Query) ||
           !Move->IsWalkable(Floor)) return Advance(TEXT("station"));
        Move->StopMovementImmediately();
        const FVector At=Floor.ImpactPoint+FVector::UpVector*(Walker->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()+4.);
        if(!Walker->TeleportTo(At,(B-A).GetSafeNormal2D().Rotation())) return Advance(TEXT("clearance"));
        Move->SetMovementMode(MOVE_Walking);
        Move->bForceNextFloorCheck=true;
        Bay.YawRate=0.;
        if(!Run.Index) { Press(EKeys::W,true); Press(EKeys::LeftShift,true); }
        Run.Best=FVector::Dist2D(A,B);
        Run.Stuck=0.;
        Run.Start=false;
    }
    const FVector Here=Walker->GetActorLocation()/Survey::WorldScale;
    const double Left=FVector::Dist2D(Here,B);
    if(Left<.65 && FMath::Abs(Here.Z-1.37-B.Z)<1.45) return Advance(nullptr);
    if(Left+.12<Run.Best) { Run.Best=Left; Run.Stuck=0.; }
    else Run.Stuck+=GetWorld()->GetDeltaSeconds();
    if(Run.Stuck>1.35) return Advance(TEXT("stuck"));
    if(Move->IsFalling()) ++Run.Airborne;
    Bay.RideYaw=(B-Here).Rotation().Yaw;
    SetControlRotation(FRotator(-7.,Bay.RideYaw,0.));
}
