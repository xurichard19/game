#include "Explorer.h"
#include "GroundsMode.h"
#include "WyndImpact.h"
#include "WyndSidearm.h"
#include "WyndReelAudio.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Misc/App.h"
#include "UnrealClient.h"

// Only landings and the camera are staged. Every exchange uses the displayed
// bracket and the same input path as the player, including the two revisits.
void ARoamController::InspectPrimary(const FWyndDoor& Door,int Tick)
{
    using Wynd::EItem;
    static const bool Film=FParse::Param(FCommandLine::Get(),TEXT("ValeReel"));
    static const bool Steady=FParse::Param(FCommandLine::Get(),TEXT("ValeSteady"));
    const int Rate=Film?2:FApp::UseFixedTimeStep()?FMath::Max(1,FMath::RoundToInt(1./(30.*FApp::GetFixedDeltaTime()))):1;
    const int Sample=Tick-100*Rate;
    const int F=Tick/Rate-100;
    const double Time=double(Sample)/Rate;
    constexpr int End=650;
    const auto InTake=[](int T){return (T>=0 && T<330) || (T>=350 && T<434) || (T>=562 && T<650);};
    if(Film && InTake(F))
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Primary%04d.png"),Sample),false,false);
    if(F>=-15 && F<330)
    {
        const double Pan=FMath::SmoothStep(26.,Steady?43.:58.,Time);
        const double Next=FMath::SmoothStep(142.,176.,Time);
        const double Return=FMath::SmoothStep(Steady?190.:201.,Steady?209.:235.,Time);
        SetControlRotation(Door.View(-5.6-3.*Pan+3.*Next-2.5*Return,
            27.8+32.*Pan-92.4*Next-65.*Return+(Steady?0.:2.3*FMath::Sin(.118*Time)*Return)));
    }
    if(Steady && ((F>=52 && F<86) || (F>=219 && F<255)))
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Steady%04d.png"),Sample),false,false);
    static bool Passed;
    static double MinRoll,MaxRoll;
    auto* Walker=CastChecked<AWalker>(GetPawn());
    const auto* Item=Walker->HeldItem();
    const auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
    auto Check=[&](bool OK,const TCHAR* Label)
    {
        Passed&=OK;
        UE_LOG(LogTemp,Display,TEXT("WYND_PRIMARY_CHECK %s %s frame=%d slot=%d left=%d bracket=%d"),
               OK?TEXT("PASS"):TEXT("FAIL"),Label,F,Item?int(Item->Selected()):-1,
               Item?Item->Remaining():-1,PickupSlot());
    };
    auto Button=[&](int Start,int Stop,const FKey& Key)
    {
        if(F==Start) Press(Key,true);
        if(F==Stop) Press(Key,false);
    };
    auto Tap=[&](int At,const FKey& Key){ Button(At,At+2,Key); };
    auto Ready=[&](EItem Type){ return Item && Item->Ready() && Item->Selected()==Type; };
    auto Carry=[&](EItem Type)
    {
        return Ready(Type) && Item->Owns(Type) && !Item->Owns(Wynd::OtherPrimary(Type));
    };
    auto Wall=[&](const TCHAR* Asset)
    {
        int N=0;
        if(const auto* House=Mode->WyndInterior())
        {
            TInlineComponentArray<UStaticMeshComponent*> Parts(House);
            for(auto* Part:Parts)
                if(Part->IsVisible() && Part->GetStaticMesh() && Part->GetStaticMesh()->GetFName()==Asset) ++N;
        }
        return N;
    };
    // The mesh points along local +Y. Its camera-relative X decreases as
    // it kicks back. Shot times retain the actual subframe timing at 60 Hz.
    auto CheckBurst=[&](int Start,int Stop,FName Prop,double Interval)
    {
        if(Sample<Start*Rate || Sample>Stop*Rate) return;
        static FVector LastPosition,RestContact;
        static FQuat RestHand;
        static double MaxTravel,MaxSlip,MaxFlex,MaxSlide,MaxCuffRoll,MaxBend;
        static double Rest,Previous,Peak,Drop,RestX,MaxBack,FirstTime,MaxDrift;
        static uint32 Before,AlignedFrames;
        static bool FacingForward;
        UStaticMeshComponent *Body=nullptr,*Hand=nullptr,*Cuff=nullptr;
        TInlineComponentArray<UStaticMeshComponent*> Parts(Walker);
        for(auto* Part:Parts)
        {
            if(!Part->IsVisible() || !Part->GetStaticMesh()) continue;
            const FName Asset=Part->GetStaticMesh()->GetFName();
            if(Asset==Prop) Body=Part;
            if(Asset==TEXT("ValeHandSupport") || Asset==TEXT("ValeHandRifle")) Hand=Part;
            if(Asset==TEXT("ValeVambraceLeft")) Cuff=Part;
        }
        if(!Item || !Body || !Hand || !Cuff) { Check(false,TEXT("visible primary and glove during burst")); return; }
        const auto Pose=Body->GetRelativeTransform();
        // The centre of the cupped fingers in ValeHands.support stays on
        // the prop even as the wrist moves. Test it separately from roll.
        const auto Glove=Hand->GetRelativeTransform().GetRelativeTransform(Pose);
        const FVector Contact=Glove.TransformPosition(FVector(0.,-.138,-.042)*Survey::WorldScale);
        const double Pitch=Pose.GetRotation().GetAxisY().Rotation().Pitch;
        const auto& Cue=Item->LastShot();
        if(Sample==Start*Rate)
        {
            LastPosition=Pose.GetLocation();
            RestContact=Contact;
            RestHand=Glove.GetRotation();
            MaxFlex=MaxSlide=MaxCuffRoll=MaxBend=0.;
            MaxTravel=MaxSlip=0.;
            Rest=Previous=Pitch;
            RestX=Pose.GetLocation().X;
            Peak=Drop=MaxBack=MaxDrift=0.;
            Before=Cue.Index;
            AlignedFrames=0;
            FacingForward=true;
            FirstTime=-1.;
        }
        MaxTravel=FMath::Max(MaxTravel,FVector::Distance(LastPosition,Pose.GetLocation()));
        MaxFlex=FMath::Max(MaxFlex,FMath::RadiansToDegrees(RestHand.AngularDistance(Glove.GetRotation())));
        MaxSlide=FMath::Max(MaxSlide,FVector::Distance(RestContact,Contact));
        // Check the crease as well as the contact. A fixed palm can still
        // hide a twisted sleeve or a sharp bend through the wrist band.
        const FQuat Sleeve=Cuff->GetRelativeTransform().GetRotation();
        const FVector Arm=Sleeve.GetAxisY();
        const FVector Neutral=FQuat::FindBetweenNormals(FVector::ForwardVector,Arm).RotateVector(-FVector::RightVector);
        const FVector Band=Hand->GetRelativeTransform().TransformVectorNoScale(FVector(-.50,.61,.62).GetSafeNormal());
        MaxCuffRoll=FMath::Max(MaxCuffRoll,FMath::RadiansToDegrees(FMath::Acos(Neutral|Sleeve.GetAxisX())));
        MaxBend=FMath::Max(MaxBend,FMath::RadiansToDegrees(FMath::Acos(Arm|Band)));
        LastPosition=Pose.GetLocation();
        Peak=FMath::Max(Peak,Pitch-Rest);
        MaxBack=FMath::Max(MaxBack,RestX-Pose.GetLocation().X);
        Drop=FMath::Max(Drop,Previous-Pitch);
        Previous=Pitch;
        // Sample two points on the actual mesh centreline independently
        // of the HUD. Measure the projected lip and the end of the longest
        // visible streak in pixels at a 1000 px focal length.
        if(Cue.Index>Before && GetWorld()->GetTimeSeconds()-Cue.Time<.046)
        {
            const double Height=Item->Selected()==EItem::Rifle?.062:.080;
            auto Project=[&](double Y)
            {
                const FVector Point=Pose.TransformPosition(FVector(0.,Y,Height)*Survey::WorldScale);
                return FVector2D(Point.Y,-Point.Z)/Point.X;
            };
            const FVector2D Base=Project(.24);
            const FVector2D Axis=(Project(.38)-Base).GetSafeNormal();
            const auto Flash=Item->FlashPose();
            for(double Offset:{0.,.104})
            {
                const FVector2D Ray=Flash.Lip+Flash.Forward*Offset-Base;
                MaxSlip=FMath::Max(MaxSlip,1000.*FMath::Abs(FVector2D::CrossProduct(Axis,Ray)));
            }
            ++AlignedFrames;
            FacingForward&=FVector2D::DotProduct(Flash.Forward,Axis)>.9999;
        }
        const uint32 Count=Cue.Index-Before;
        if(Count==1) FirstTime=Cue.Time;
        if(Count>1) MaxDrift=FMath::Max(MaxDrift,FMath::Abs(Cue.Time-FirstTime-(Count-1)*Interval));
        if(F==Stop)
        {
            UE_LOG(LogTemp,Display,TEXT("WYND_BURST %s hz=%d shots=%u drift=%.4fs rise=%.2fdeg dip=%.2fdeg back=%.2fcm step=%.2fcm slip=%.4fpx"),
                   *Prop.ToString(),30*Rate,Count,MaxDrift,Peak,Drop,MaxBack,MaxTravel,MaxSlip);
            Check(AlignedFrames>=Count && FacingForward && MaxSlip<.1,TEXT("streak follows projected mesh axis"));
            UE_LOG(LogTemp,Display,TEXT("WYND_WRIST %s flex=%.2fdeg slide=%.4fcm roll=%.2fdeg bend=%.2fdeg"),
                   *Prop.ToString(),MaxFlex,MaxSlide,MaxCuffRoll,MaxBend);
            Check(MaxFlex>2. && MaxFlex<6. && MaxSlide<.05,TEXT("wrist flex with fixed palm contact"));
            Check(MaxCuffRoll<35. && MaxBend<22.,TEXT("support cuff follows wrist band"));
            Check(Count==7 && MaxDrift<=1./(30.*Rate)+.0001,TEXT("burst cadence within one tick"));
            Check(MaxBack>=3.,TEXT("visible backward kick"));
            Check(MaxTravel<=(Rate==1?4.2:2.6),TEXT("continuous kick and recovery"));
            Check(Peak>.6 && Peak<4. && Drop>.18,TEXT("limited rise and rebound"));
        }
    };
    CheckBurst(55,85,TEXT("ValeCompactView"),.113);
    CheckBurst(222,254,TEXT("ValeLongCaseView"),.150);
    if(Tick%Rate) return;
    if(Steady && F==255)
    {
        UE_LOG(LogTemp,Display,TEXT("WYND_PRIMARY %s steady"),Passed?TEXT("PASS"):TEXT("FAIL"));
        FPlatformMisc::RequestExit(false);
        return;
    }
    // Sample the wrist joint on the cuff, not the shifting morph origin.
    // Work in prop space so the camera pan and shoulder sway cancel out.
    auto CheckReturn=[&](int Before,int Start,int EndFrame,FName Prop,FName Glove)
    {
        if(F!=Before && (F<Start || F>EndFrame)) return;
        static FVector Rest,Last;
        static FQuat RestTurn,LastTurn;
        static double MaxStep,MaxTurn,LowAngle,HighAngle,LastAngle,MaxSwing;
        UStaticMeshComponent *Body=nullptr,*Hand=nullptr,*Cuff=nullptr;
        TInlineComponentArray<UStaticMeshComponent*> Parts(Walker);
        for(auto* Part:Parts)
        {
            if(!Part->IsVisible() || !Part->GetStaticMesh()) continue;
            const FName Asset=Part->GetStaticMesh()->GetFName();
            if(Asset==Prop) Body=Part;
            if(Asset==Glove) Hand=Part;
            if(Asset==TEXT("ValeVambraceLeft")) Cuff=Part;
        }
        if(!Body || !Hand || !Cuff) { Check(false,TEXT("matching support pose")); return; }
        const auto Rig=Body->GetRelativeTransform();
        const FVector Wrist=Rig.InverseTransformPosition(Cuff->GetRelativeLocation());
        const FQuat Turn=Rig.InverseTransformRotation(Hand->GetRelativeTransform().GetRotation());
        // Project the cuff centreline in camera space. Roll around the
        // forearm alone must not count as a change in elbow direction.
        const FVector Joint=Cuff->GetRelativeLocation();
        const FVector Sleeve=Cuff->GetRelativeTransform().GetUnitAxis(EAxis::Y);
        const FVector Line=Sleeve*Joint.X-Joint*Sleeve.X;
        const double Angle=FMath::RadiansToDegrees(FMath::Atan2(Line.Z,Line.Y));
        if(F==Before)
        {
            Rest=Wrist; RestTurn=Turn;
            MaxStep=MaxTurn=MaxSwing=0.;
            LowAngle=HighAngle=Angle;
            const double Depth=FMath::Max(Joint.X,1.);
            const FVector2D Screen(Joint.Y/Depth,-Joint.Z/Depth);
            UE_LOG(LogTemp,Display,TEXT("WYND_FRAME %s wrist=(%.3f,%.3f) sleeve=%.1fdeg"),
                   *Glove.ToString(),Screen.X,Screen.Y,Angle);
            Check(Joint.X>1. && Screen.X>.10 && Screen.X<.25 && Screen.Y>.24 && Screen.Y<.41,
                  TEXT("glove framed below and right of centre"));
            return;
        }
        LowAngle=FMath::Min(LowAngle,Angle);
        HighAngle=FMath::Max(HighAngle,Angle);
        if(F>Start)
        {
            MaxSwing=FMath::Max(MaxSwing,FMath::Abs(FMath::FindDeltaAngleDegrees(LastAngle,Angle)));
            MaxStep=FMath::Max(MaxStep,FVector::Distance(Last,Wrist));
            MaxTurn=FMath::Max(MaxTurn,FMath::RadiansToDegrees(Turn.AngularDistance(LastTurn)));
        }
        Last=Wrist; LastTurn=Turn; LastAngle=Angle;
        if(F==EndFrame)
        {
            const double Error=FVector::Distance(Rest,Wrist);
            UE_LOG(LogTemp,Display,TEXT("WYND_GRIP %s step=%.2fcm turn=%.2fdeg settled=%.3fcm"),
                   *Glove.ToString(),MaxStep,MaxTurn,Error);
            UE_LOG(LogTemp,Display,TEXT("WYND_ELBOW %s sleeve=%.1f..%.1fdeg step=%.1fdeg"),
                   *Glove.ToString(),LowAngle,HighAngle,MaxSwing);
            Check(HighAngle-LowAngle>20. && MaxSwing<22.,TEXT("elbow sweeps smoothly on return"));
            Check(MaxStep>.5 && MaxStep<9. && MaxTurn>1. && MaxTurn<28. &&
                  Error<.05 && Turn.AngularDistance(RestTurn)<.005,TEXT("smooth return to grip"));
        }
    };
    // Take the neutral reference before the burst, while the cuff is unloaded.
    CheckReturn(52,118,145,TEXT("ValeCompactView"),TEXT("ValeHandSupport"));
    CheckReturn(219,292,325,TEXT("ValeLongCaseView"),TEXT("ValeHandRifle"));
    if(Tick==0) { bMinimap=false; SetLighting(false); Passed=true; }
    if(Tick==0 || F==440 || F==659)
        Passed&=FinishTravel((Door.Sill+Door.Out*1.92+FVector::UpVector*.99)*Survey::WorldScale,Door.View(-7.,0.));
    for(int At:{-79,447,665})
    {
        Tap(At,EKeys::E);
        Button(At+19,At+45,EKeys::W);
    }
    if(F==-15 || F==504 || F==723)
    {
        Check(Room()==EOrraRoom::Wynd && Mode->OccupiedHome()==&Door,TEXT("entered"));
        Passed&=FinishTravel(Door.Inside(3.28,-.65,.935)*Survey::WorldScale,Door.View(-5.6,27.8),true);
    }
    if(F==0)
    {
        Check(PickupSlot()==11,TEXT("compact bracket"));
        if(Film) Wynd::ReelAudio::Start(GetWorld(),End/30.f+1.f);
    }
    Tap(8,EKeys::E);
    if(F==34) Check(Carry(EItem::Compact) && Item->Remaining()==24 && Wall(TEXT("ValeCompact"))==2,TEXT("compact pickup"));
    // End between shots on both the 30 Hz and 60 Hz input grids.
    Button(55,77,EKeys::LeftMouseButton);
    if(!Film && !Steady && (F==55 || F==56 || F==223 || F==224))
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Review%03d.png"),F),false,false);
    if(F==82) Check(Carry(EItem::Compact) && Item->Remaining()==17 && Wynd::CountImpacts(Walker)>0,TEXT("compact burst"));
    Tap(86,EKeys::R);
    if(F==137) Check(Item && Item->Reloading(),TEXT("compact reload active"));
    if(F==145) Check(Carry(EItem::Compact) && Item->Remaining()==24,TEXT("compact reload settled"));
    if(F==180) Check(PickupSlot()==14,TEXT("rifle bracket"));
    Tap(182,EKeys::E);
    if(F==184) Check(Wall(TEXT("ValeCompact"))==2 && Wall(TEXT("ValeLongCase"))==3,TEXT("brackets wait for lowering"));
    if(F==212) Check(Carry(EItem::Rifle) && Wall(TEXT("ValeCompact"))==3 && Wall(TEXT("ValeLongCase"))==2,TEXT("rifle replaces compact"));
    Button(222,251,EKeys::LeftMouseButton);
    if(F==252) Check(Carry(EItem::Rifle) && Item->Remaining()==23,TEXT("rifle burst"));
    if(F==252) Check(Item && Item->LastShot().Surface==Wynd::EHitSurface::Metal,TEXT("locker metal impact"));
    Tap(255,EKeys::R);
    if(F==315) Check(Item && Item->Reloading(),TEXT("rifle reload active"));
    if(F==325) Check(Carry(EItem::Rifle) && Item->Remaining()==30,TEXT("rifle reload settled"));

    // Both sprints follow the clear centre line of Market Bridge.
    for(int Start:{336,548})
    {
        const int Age=F-Start;
        const EItem Type=Start==336?EItem::Rifle:EItem::Compact;
        if(Age==0)
        {
            Passed&=FinishTravel(Survey::MarketSpawn(),FRotator(-7.,-90.,0.));
            MinRoll=180.; MaxRoll=-180.;
        }
        Button(Start+19,Start+83,EKeys::W);
        Button(Start+25,Start+74,EKeys::LeftShift);
        if(Age>=35 && Age<=69)
        {
            TInlineComponentArray<UStaticMeshComponent*> Parts(Walker);
            for(auto* Part:Parts)
            {
                if(!Part->GetStaticMesh() || !Part->IsVisible()) continue;
                const FName Asset=Part->GetStaticMesh()->GetFName();
                if(Asset!=TEXT("ValeCompactView") && Asset!=TEXT("ValeLongCaseView")) continue;
                const auto Pose=Part->GetRelativeRotation().Quaternion()*FRotator(0.,90.,0.).Quaternion();
                MinRoll=FMath::Min(MinRoll,Pose.Rotator().Roll);
                MaxRoll=FMath::Max(MaxRoll,Pose.Rotator().Roll);
            }
        }
        if(Age==69)
        {
            const float Scale=Type==EItem::Rifle?.82f:.92f;
            const auto* Move=Walker->GetCharacterMovement();
            UE_LOG(LogTemp,Display,TEXT("WYND_RUN speed=%.1f roll=%.2f..%.2f"),Walker->GetVelocity().Size2D(),MinRoll,MaxRoll);
            Check(Carry(Type) && FMath::IsNearlyEqual(Move->MaxWalkSpeed,Scale*Preferences.Pace(true),.1f) &&
                  FMath::IsNearlyEqual(Move->MaxWalkSpeedCrouched,Scale*220.f,.1f) &&
                  Walker->GetVelocity().Size2D()>700 && MaxRoll-MinRoll>7.,TEXT("sprint weight and stride"));
        }
    }
    if(F==511) Check(Carry(EItem::Rifle) && PickupSlot()==11 && Wall(TEXT("ValeLongCase"))==2,TEXT("rifle retained"));
    Tap(514,EKeys::E);
    if(F==544) Check(Carry(EItem::Compact) && Wall(TEXT("ValeCompact"))==2 && Wall(TEXT("ValeLongCase"))==3,TEXT("compact replaces rifle after travel"));
    if(Film && F==End)
        Wynd::ReelAudio::Stop(GetWorld(),TEXT("Primary"));
    if(!Film && !Steady && ((F>=8 && F<=328 && F%3==0) || (F>=118 && F<=141) || (F>=292 && F<=319) ||
                 (F>=366 && F<=408 && F%4==0) ||
                 (F>=580 && F<=620 && F%4==0)))
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Review%03d.png"),F),false,false);

    if(F==730)
    {
        Check(Carry(EItem::Compact) && PickupSlot()==INDEX_NONE && Wall(TEXT("ValeCompact"))==2,TEXT("no duplicate"));
        Passed&=FinishTravel(Door.Inside(3.61,.96,.935)*Survey::WorldScale,Door.View(15.2,12.9),true);
    }
    Tap(736,EKeys::E);
    if(F==763) { Check(Ready(EItem::Knife),TEXT("knife collected")); SetControlRotation(Door.View(-13.,12.)); }
    Tap(770,EKeys::E);
    if(F==799) Check(Ready(EItem::Pistol),TEXT("pistol collected"));
    Tap(802,EKeys::One);
    if(F==822) Check(Carry(EItem::Compact),TEXT("1 selects primary"));
    Tap(823,EKeys::MouseScrollUp);
    if(F==829) Check(Carry(EItem::Compact),TEXT("wheel ceiling"));
    Button(832,917,EKeys::LeftMouseButton);
    if(F==927) Check(Item && Item->Reloading() && Item->Remaining()==0,TEXT("automatic refill started"));
    if(F==987) Check(Carry(EItem::Compact) && Item->Remaining()==24,TEXT("automatic refill complete"));
    Tap(989,EKeys::LeftMouseButton);
    Tap(998,EKeys::R);
    Tap(1005,EKeys::Three);
    if(F==1026) Check(Ready(EItem::Knife) && Item->Remaining(EItem::Compact)==23,TEXT("3 interrupts reload"));
    Tap(1028,EKeys::Two);
    if(F==1050) Check(Ready(EItem::Pistol) && Item->Remaining()==12,TEXT("2 independent count"));
    Tap(1053,EKeys::MouseScrollUp);
    if(F==1076) Check(Carry(EItem::Compact) && Item->Remaining()==23,TEXT("primary restored"));
    Tap(1078,EKeys::MouseScrollDown);
    Tap(1082,EKeys::MouseScrollDown);
    Tap(1086,EKeys::MouseScrollDown);
    if(F==1108)
    {
        Check(Ready(EItem::Knife),TEXT("wheel floor"));
        SetControlRotation(Door.View(-8.,-68.));
    }
    // Swap the primary directly from a different active slot and check the
    // count of each item after returning the original to the same bracket.
    if(F==1112) Passed&=FinishTravel(Door.Inside(3.28,-.65,.935)*Survey::WorldScale,Door.View(-5.6,-32.6),true);
    Tap(1116,EKeys::E);
    if(F==1146) Check(Carry(EItem::Rifle) && Item->Owns(EItem::Knife) && Item->Owns(EItem::Pistol),TEXT("primary swap from knife"));
    Button(1150,1284,EKeys::LeftMouseButton);
    if(F==1280) Check(Carry(EItem::Rifle) && Item->Remaining()==1,TEXT("rifle cadence before last round"));
    if(F==1295) Check(Item && Item->Reloading() && Item->Remaining()==0,TEXT("rifle empty"));
    if(F==1359)
    {
        Check(Carry(EItem::Rifle) && Item->Remaining()==30,TEXT("automatic rifle refill"));
        SetControlRotation(Door.View(-5.6,27.8));
    }
    Tap(1362,EKeys::E);
    if(F==1392) Check(Carry(EItem::Compact) && Item->Remaining()==23,TEXT("compact count survived return"));
    if(F==1395) Passed&=FinishTravel(Survey::MarketSpawn(),FRotator(-7.,-90.,0.));
    if(F==1415 || F==1445)
        FScreenshotRequest::RequestScreenshot(F==1415?TEXT("PrimaryDay.png"):TEXT("PrimaryNight.png"),false,false);
    if(F==1417) SetLighting(true);
    // Continue down Market Bridge after the last capture. Sample the HUD
    // radius with no burst active and confirm each pose from the capsule.
    constexpr int Bridge=1448;
    if(F<Bridge) return;
    Button(Bridge,Bridge+60,EKeys::W);
    Button(Bridge+16,Bridge+34,EKeys::C);
    Button(Bridge+39,Bridge+60,EKeys::LeftShift);
    Tap(Bridge+57,EKeys::C);
    Tap(Bridge+95,EKeys::SpaceBar);
    Tap(Bridge+137,EKeys::LeftMouseButton);
    Button(Bridge+147,Bridge+188,EKeys::C);
    Button(Bridge+162,Bridge+179,EKeys::LeftMouseButton);
    if(F==Bridge+137 || F==Bridge+138)
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("CompactFlashNight%d.png"),F-Bridge-137),false,false);
    const auto* Move=Walker->GetCharacterMovement();
    const double Speed=Walker->GetVelocity().Size2D();
    const float Radius=Item?Item->ReticleRadius():-1.f;
    const bool Upright=Move->IsMovingOnGround() && !Move->IsCrouching() && !Walker->IsSliding();
    auto CheckReticle=[&](bool OK,const TCHAR* Label)
    {
        UE_LOG(LogTemp,Display,TEXT("WYND_RETICLE %s speed=%.1f radius=%.4f crouch=%d slide=%d air=%d"),
               Label,Speed,Radius,int(Move->IsCrouching()),int(Walker->IsSliding()),int(Move->IsFalling()));
        Check(Carry(EItem::Compact) && OK,Label);
    };
    static float WalkRadius,SprintRadius;
    switch(F-Bridge)
    {
    case 0:
        CheckReticle(Upright && Speed<1. && Radius==0.f,TEXT("stationary centre"));
        break;
    case 14:
        WalkRadius=Radius;
        CheckReticle(Upright && Speed>350. && Speed<600. && Radius>.08f && Radius<.12f,TEXT("walking spread"));
        break;
    case 31:
        CheckReticle(Move->IsMovingOnGround() && Move->IsCrouching() && !Walker->IsSliding() &&
                     Speed>150. && Speed<230. && Radius>.016f && Radius<.026f,TEXT("crouched walk spread"));
        break;
    case 54:
        SprintRadius=Radius;
        CheckReticle(Upright && Speed>700. && Radius>.12f && Radius<.16f && Radius>WalkRadius+.009f,
                     TEXT("sprint wider than walk"));
        break;
    case 68:
        // A coasting slide still crouches the capsule after releasing all keys.
        CheckReticle(Walker->IsSliding() && Move->IsCrouching() && Speed>700. &&
                     Radius>SprintRadius+.009f && Radius>.155f && Radius<.21f,TEXT("slide wider than sprint"));
        break;
    case 93:
        CheckReticle(Upright && Speed<1. && Radius==0.f,TEXT("slide recovery"));
        break;
    case 107:
        // Jump from rest to isolate the airborne contribution from horizontal pace.
        CheckReticle(Move->IsFalling() && Speed<1. && Radius>SprintRadius+.009f &&
                     Radius>.155f && Radius<.21f,TEXT("jump wider than sprint"));
        break;
    case 136:
        CheckReticle(Upright && Speed<1. && Radius==0.f,TEXT("landing recovery"));
        break;
    case 141:
        Check(Carry(EItem::Compact) && Item->Remaining()==22 && Item->LastError()==0.f,
              TEXT("centred first shot after landing"));
        Check(Item && Item->LastShot().Surface==Wynd::EHitSurface::Stone,TEXT("bridge stone impact"));
        break;
    case 161:
        CheckReticle(Move->IsCrouching() && Speed<1. && Radius==0.f,TEXT("centred crouched opener"));
        break;
    case 178:
        CheckReticle(Move->IsCrouching() && Item && Item->LastError()>.01f &&
                     Radius>.024f && Radius<.031f,TEXT("crouched burst still climbs"));
        break;
    }
    if(F>=Bridge+193)
    {
        UE_LOG(LogTemp,Display,TEXT("WYND_PRIMARY %s"),Passed?TEXT("PASS"):TEXT("FAIL"));
        FPlatformMisc::RequestExit(false);
    }
}
