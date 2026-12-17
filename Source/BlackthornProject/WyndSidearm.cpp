#include "WyndSidearm.h"
#include "Explorer.h"
#include "GroundsMode.h"
#include "WyndImpact.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Sound/SoundBase.h"
#include "Sound/SoundConcurrency.h"
#include "Sound/SoundAttenuation.h"

int32 ARoamController::PickupSlot() const
{
    const auto* Walker=Cast<AWalker>(GetPawn());
    if(!Walker || Room()!=EOrraRoom::Wynd) return INDEX_NONE;
    if(const auto* Held=Walker->HeldItem(); Held && !Held->CanCollect()) return INDEX_NONE;
    const auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
    return Mode->RackItemAt(Walker->Eyes()->GetComponentLocation(),GetControlRotation().Vector());
}

bool AWalker::CollectSidearm(int32 Slot)
{
    if(Sidearm) return Sidearm->Equip(this,Slot);
    auto* Item=NewObject<UWyndSidearm>(this);
    if(!Item->Equip(this,Slot)) return false;
    Sidearm=Item;
    return true;
}

UStaticMesh* UWyndSidearm::GloveFor(Wynd::EItem Type) const
{
    if(Type==Wynd::EItem::Compact) return SupportHand.Get();
    if(Type==Wynd::EItem::Rifle) return RifleHand.Get();
    return LeftHand.Get();
}

bool UWyndSidearm::Equip(AWalker* Owner,int32 Slot)
{
    auto* Mode=Owner->GetWorld()->GetAuthGameMode<AGroundsMode>();
    if(!Mode || (Walker && !CanCollect())) return false;
    const auto Type=Wynd::RackType(Slot);
    const int32 Index=int32(Type);
    auto Mesh=[](const TCHAR* Name)
    {
        return LoadObject<UStaticMesh>(nullptr,*FString::Printf(TEXT("/Game/Workshop/Vale%s.Vale%s"),Name,Name));
    };
    // Resolve the rig before reserving the wall prop. A failed load must
    // leave the bracket selectable.
    const bool Rifle=Type==Wynd::EItem::Rifle;
    UStaticMesh* ViewBody=nullptr;
    UStaticMesh* Piece=nullptr;
    if(Wynd::Primary(Type))
    {
        ViewBody=Mesh(Rifle?TEXT("LongCaseView"):TEXT("CompactView"));
        Piece=Mesh(Rifle?TEXT("LongCaseInsert"):TEXT("CompactInsert"));
        if(!ViewBody || !Piece) return false;
    }
    else if(Type==Wynd::EItem::Pistol)
    {
        Piece=Mesh(TEXT("HandInsert"));
        if(!Piece) return false;
    }
    auto Claim=[&]()
    {
        auto* Display=Mode->ClaimRackItem(Slot,Returned);
        if(Display)
        {
            Models[Index]=ViewBody?ViewBody:Display->GetStaticMesh().Get();
            Inserts[Index]=Piece;
            if(Wynd::Primary(Type))
            {
                const int32 Other=int32(Wynd::OtherPrimary(Type));
                Models[Other]=nullptr;
                Inserts[Other]=nullptr;
            }
            Bracket=Display->GetComponentTransform();
        }
        return Display;
    };
    if(Walker)
    {
        auto* Display=Claim();
        if(!Display) return false;
        Reserved=Display;
        bPickup=true;
        Select(Type,true);
        return true;
    }
    Models.SetNum(Wynd::ItemCount);
    Inserts.SetNum(Wynd::ItemCount);
    for(int32 I=0;I<Wynd::ItemCount;I++) Counts[I]=Wynd::Styles[I].Capacity;
    PistolHand=Mesh(TEXT("HandRight"));
    KnifeHand=Mesh(TEXT("HandKnife"));
    LeftHand=Mesh(TEXT("HandLeft"));
    SupportHand=Mesh(TEXT("HandSupport"));
    RifleHand=Mesh(TEXT("HandRifle"));
    auto* Support=GloveFor(Type);
    auto* VambraceL=Mesh(TEXT("VambraceLeft"));
    auto* VambraceR=Mesh(TEXT("VambraceRight"));
    if(!PistolHand || !KnifeHand || !LeftHand || !SupportHand || !RifleHand || !VambraceL || !VambraceR) return false;
    auto* Display=Claim();
    if(!Display) return false;
    UStaticMesh* Body=Models[Index];
    if(Returned.IsValid()) Returned->SetVisibility(true);
    Returned.Reset();
    Display->SetVisibility(false);
    Pending=Current=Type;
    Walker=Owner;
    auto* View=Walker->Eyes();
    // Scale the whole rig together about the eye, inside the walker's
    // capsule. This preserves their perspective when the player hugs a wall.
    View->SetEnableFirstPersonScale(true);
    View->SetFirstPersonScale(.32f);
    Finish=UMaterialInstanceDynamic::Create(Body->GetMaterial(0),Owner);
    Palm=UMaterialInstanceDynamic::Create(Support->GetMaterial(0),Owner);
    Grasp=UMaterialInstanceDynamic::Create(PistolHand->GetMaterial(0),Owner);
    auto Attach=[&](UStaticMesh* Asset,UMaterialInstanceDynamic* Glove=nullptr)
    {
        auto* Item=NewObject<UStaticMeshComponent>(Owner);
        Item->SetupAttachment(View);
        Item->SetMobility(EComponentMobility::Movable);
        Item->SetStaticMesh(Asset);
        Item->SetMaterial(0,Glove?Glove:Finish.Get());
        if(Glove) Item->SetBoundsScale(3.f); // include the open and cupped poses
        Item->SetCanEverAffectNavigation(false);
        Item->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Item->SetGenerateOverlapEvents(false);
        Item->SetFirstPersonPrimitiveType(EFirstPersonPrimitiveType::FirstPerson);
        Item->SetOnlyOwnerSee(true);
        Item->SetReceivesDecals(false);
        Item->SetCastShadow(false);
        Item->SetVisibility(false);
        Item->RegisterComponent();
        return Item;
    };
    Model=Attach(Body);
    Right=Attach(IsKnife()?KnifeHand.Get():PistolHand.Get(),Grasp);
    Left=Attach(Support,Palm);
    LeftArm=Attach(VambraceL);
    RightArm=Attach(VambraceR);
    Insert=Attach(Piece);
    auto Sound=[](const TCHAR* Name)
    {
        return LoadObject<USoundBase>(nullptr,*FString::Printf(TEXT("/Game/Audio/Wynd%s.Wynd%s"),Name,Name));
    };
    for(const TCHAR* Take:{TEXT("RifleA"),TEXT("RifleB"),TEXT("RifleC"),TEXT("RifleD"),
                            TEXT("CompactA"),TEXT("CompactB"),TEXT("CompactC"),TEXT("CompactD"),
                            TEXT("ShotA"),TEXT("ShotB"),TEXT("ShotC")}) Shots.Add(Sound(Take));
    for(const TCHAR* Take:Wynd::EchoCues) Echoes.Add(Sound(Take));
    Space=FWyndAcoustics::At(*Mode,Owner->GetActorLocation()/Survey::WorldScale);
    // The return voices have their own budget so even a long burst at
    // the edge of the street cannot evict the direct shots or footsteps.
    EchoLimit=NewObject<USoundConcurrency>(Owner);
    EchoLimit->Concurrency.MaxCount=6;
    EchoLimit->Concurrency.ResolutionRule=EMaxConcurrentResolutionRule::StopOldest;
    EchoLimit->Concurrency.VoiceStealReleaseTime=.045f;
    for(const TCHAR* Take:{TEXT("RifleReload"),TEXT("CompactReload"),TEXT("Reload")}) Reloads.Add(Sound(Take));
    for(const TCHAR* Take:{TEXT("SwishA"),TEXT("SwishB")}) Swishes.Add(Sound(Take));
    Contact=Sound(TEXT("Contact"));
    Pickup=Sound(TEXT("Pickup"));
    for(const TCHAR* Take:Wynd::ImpactCues) Impacts.Add(Sound(Take));
    Harness=Sound(TEXT("Harness"));
    Clasp=Sound(TEXT("Clasp"));
    ImpactFalloff=NewObject<USoundAttenuation>(Owner);
    auto& Falloff=ImpactFalloff->Attenuation;
    Falloff.bSpatialize=true;
    Falloff.bAttenuate=true;
    Falloff.DistanceAlgorithm=EAttenuationDistanceModel::NaturalSound;
    Falloff.AttenuationShapeExtents=FVector(3.25,0.,0.)*Survey::WorldScale;
    Falloff.FalloffDistance=42.f*Survey::WorldScale;
    Falloff.dBAttenuationAtMax=-36.f;
    PreviousLook=Walker->GetControlRotation();
    UGameplayStatics::PlaySound2D(Walker,Harness,.3f);
    return true;
}

void UWyndSidearm::Select(Wynd::EItem Type,bool Draw)
{
    if(!Owns(Type) || (bDrawn==Draw && Pending==Type)) return;
    Pending=Type;
    bDrawn=Draw;
    bRepeat=false;
    Buffer=0.f;
    bInterrupted|=Swinging() || Reloading();
    if(Reloading())
    {
        if(IsValid(ReloadVoice)) ReloadVoice->FadeOut(.08f,0.f);
        ReloadVoice=nullptr;
    }
    if(Draw) HintAge=0.f;
    UGameplayStatics::PlaySound2D(Walker,Harness,.26f,Draw?1.03f:.88f);
}

void UWyndSidearm::Exchange()
{
    Current=Pending;
    NextShot=0;
    Accuracy.ResetBurst();
    Model->SetStaticMesh(Models[int32(Current)]);
    Model->SetMaterial(0,Finish);
    Insert->SetVisibility(false);
    Insert->SetStaticMesh(Inserts[int32(Current)]);
    Insert->SetMaterial(0,Finish);
    Right->SetStaticMesh(IsKnife()?KnifeHand.Get():PistolHand.Get());
    Right->SetMaterial(0,Grasp);
    Left->SetStaticMesh(GloveFor(Current));
    Left->SetMaterial(0,Palm);
    LastCurl=FLinearColor::Black;
    LastGrasp=FLinearColor::Black;
    Finish->SetVectorParameterValue(TEXT("HandShade"),FLinearColor(0,0,0,0));
    Swing=-1.f;
    bInterrupted=false;
    HintAge=0.f;
    for(auto& Stroke:Strokes) Stroke=FStroke{};
    if(bPickup)
    {
        if(Reserved.IsValid()) Reserved->SetVisibility(false);
        if(Returned.IsValid()) Returned->SetVisibility(true);
        Returned.Reset();
        Reserved.Reset();
        bPickup=false;
        Age=0.f;
    }
}

void UWyndSidearm::BeginReload()
{
    Buffer=0.f;
    ++ReloadIndex;
    Change=0.f;
    ReloadVoice=UGameplayStatics::SpawnSound2D(Walker,Reloads[int32(Current)],.8f);
    UGameplayStatics::PlaySound2D(Walker,Harness,.28f,.94f);
}

UWyndSidearm::FFlashPose UWyndSidearm::FlashPose() const
{
    // Local centres of the three front rings in the workshop art. Uniform
    // first-person scaling about the eye leaves their projection unchanged.
    const FVector Tip=Current==Wynd::EItem::Rifle?FVector(0.,.5915,.062):
        Current==Wynd::EItem::Compact?FVector(0.,.39958,.080):FVector(0.,.208,.05849);
    const FTransform& Rig=Model->GetRelativeTransform();
    const FVector Centre=Rig.TransformPosition(Tip*Survey::WorldScale);
    if(Centre.X<=1.) return {};
    // The ring centre is hidden behind the curved side in first person.
    // Move to its leading silhouette along the projected local axis.
    const FVector Axis=Rig.GetUnitAxis(EAxis::Y);
    const FVector Leading=(Axis-Centre*(Axis.X/Centre.X)).GetSafeNormal();
    const double Rim=Current==Wynd::EItem::Pistol?.01685:.0195;
    const FVector Lip=Centre+Leading*(Rim*Survey::WorldScale);
    // Leading is the perspective derivative along the mesh axis. Use it
    // for both the streak and the flash, including mid-recovery frames.
    return {FVector2D(Lip.Y,-Lip.Z)/Lip.X,FVector2D(Leading.Y,-Leading.Z)};
}

void UWyndSidearm::UpdateAccuracy(float Dt,const ARoamController* PC)
{
    using EPace=FWyndAccuracy::EPace;
    const auto* Move=Walker->GetCharacterMovement();
    // Jump() has already been requested when input runs, but the movement
    // component won't report falling until it integrates the next step.
    const bool Jump=PC && PC->WasInputKeyJustPressed(EKeys::SpaceBar) &&
                    Move->IsMovingOnGround() && Walker->CanJump();
    const EPace Pace=Walker->IsSliding() || Move->IsFalling() || Jump ? EPace::Unsteady :
        Walker->bIsCrouched ? EPace::Crouch :
        PC && PC->IsInputKeyDown(EKeys::LeftShift) ? EPace::Sprint : EPace::Walk;
    Accuracy.Advance(Dt,Walker->GetVelocity().Size2D()/Survey::WorldScale,Pace);
}

// Shared by walking and riding. Map clicks, settings
// and animated doors never pass input through to the held item.
void UWyndSidearm::Input(ARoamController* PC)
{
    if(bPickup) return;
    if(PC->WasInputKeyJustPressed(EKeys::One))
    {
        Select(Owns(Wynd::EItem::Rifle)?Wynd::EItem::Rifle:Wynd::EItem::Compact,true);
        return;
    }
    if(PC->WasInputKeyJustPressed(EKeys::Two)) { Select(Wynd::EItem::Pistol,true); return; }
    if(PC->WasInputKeyJustPressed(EKeys::Three)) { Select(Wynd::EItem::Knife,true); return; }
    // Start from the pending draw, skip empty slots and stop at either end.
    const bool WheelDown=PC->WasInputKeyJustPressed(EKeys::MouseScrollDown);
    const bool WheelUp=PC->WasInputKeyJustPressed(EKeys::MouseScrollUp);
    if(WheelDown!=WheelUp)
    {
        const int32 Step=WheelDown?1:-1;
        for(int32 I=int32(Pending)+Step;I>=0 && I<Wynd::ItemCount;I+=Step)
            if(Owns(Wynd::EItem(I))) { Select(Wynd::EItem(I),true); return; }
    }
    if(PC->WasInputKeyJustPressed(EKeys::Q))
    {
        Select(Pending,!bDrawn);
        return;
    }
    const bool Held=PC->IsInputKeyDown(EKeys::LeftMouseButton);
    if(!Held) bRepeat=false;
    if(!bDrawn || Switching() || Reloading() || Raise<.95f) return;
    if(!IsKnife() && PC->WasInputKeyJustPressed(EKeys::R) && Remaining()<Style().Capacity)
    {
        BeginReload();
        return;
    }
    // Accept a slightly early click near recovery, but never repeat a held
    // pistol click or carry input through a door, menu or weapon change.
    const bool Click=PC->WasInputKeyJustPressed(EKeys::LeftMouseButton);
    if(IsKnife())
    {
        if(Click) Buffer=Swing>=LinkTime()?Wynd::Swipe::Settle:.10f;
        bRepeat=Click || bRepeat;
        if(!Swinging() && (Buffer>0.f || bRepeat)) BeginSwing(false);
        return;
    }
    const bool Automatic=Wynd::Primary(Current);
    if(Click) { Buffer=.058f; bRepeat=Automatic; }
    const float Interval=Style().Interval;
    if((Buffer<=0.f && !bRepeat) || SinceShot<Interval || !Remaining()) return;
    Buffer=0.f;
    --Counts[int32(Current)];
    // Retain the sub-frame remainder through a held burst, never a backlog
    // after a hitch, a fresh press or a reload.
    SinceShot=Automatic && !Click && SinceShot<2.f*Interval?SinceShot-Interval:0.f;
    UpdateAccuracy(0.f,PC);
    const float Chain=Accuracy.Bloom();
    const FVector2D Offset=Accuracy.Sample(Current);
    LastScatter=Offset.Size();
    // The view can be mid-mount or turning independently of the horse.
    // Use this frame's seat and aim even before the camera manager ticks.
    FMinimalViewInfo Aim;
    Aim.Location=Walker->Eyes()->GetComponentLocation();
    Aim.Rotation=PC->GetControlRotation();
    if(PC->Riding()) PC->RiderCamera(Aim);
    const FQuat View=Aim.Rotation.Quaternion();
    const FVector Direction=View.RotateVector(FVector(1.,Offset.X,Offset.Y).GetSafeNormal());
    // Give each stroke its own follow-through, even during a held burst.
    Strokes[2]=Strokes[1];
    Strokes[1]=Strokes[0];
    PreviousBloom=Chain;
    Strokes[0]={0.,1.+.08*Chain+.07*Accuracy.Lean,Accuracy.Lean};
    // Give the darker AR samples 4 dB more presence without raising the rest of the mix.
    const float ShotGain=Current==Wynd::EItem::Rifle?1.27f:Automatic?.80f:.93f;
    const float Pitch=Accent.FRandRange(.978f,1.022f);
    UGameplayStatics::PlaySound2D(Walker,Shots[int32(Current)*4+NextShot],ShotGain,Pitch);
    PlayEcho(ShotGain,Pitch,Chain);
    NextShot=(NextShot+(Automatic && Accent.RandRange(0,3)==0?2:1))%(Automatic?4:3);
    // Preserve one world endpoint through camera movement. Use a separate
    // clock because the automatic cadence carries a fractional frame.
    const FVector Eye=Aim.Location;
    Cue.End=Eye+Direction*(Survey::Edge*Survey::WorldScale);
    Cue.Time=Walker->GetWorld()->GetTimeSeconds();
    Cue.Brightness=1.f-.35f*Chain;
    ++Cue.Index;
    Cue.Surface=Wynd::PlaceImpact(Walker,Eye,Direction,Cue.End);
    if(Cue.Surface!=Wynd::EHitSurface::Miss) PlayImpact(Chain);
}

void UWyndSidearm::PlayImpact(float Chain)
{
    // Each mono cue has a slightly different quiet lead so the material
    // response cuts through the main sound without scheduling a timer.
    const int32 Bank=int32(Cue.Surface);
    int32& Take=LastTake[Bank];
    Take=(Take+ContactMix.RandRange(1,Wynd::Variations-1))%Wynd::Variations;
    const int32 Slot=Bank*Wynd::Variations+Take;
    // Leave space for the next attack. A nearby metallic transient used
    // to sound like a second shot, especially on the pistol.
    const float Surface=Cue.Surface==Wynd::EHitSurface::Metal?.66f:Cue.Surface==Wynd::EHitSurface::Wood?1.06f:1.f;
    const float Gain=(Current==Wynd::EItem::Compact?.44f:.59f)*Surface*(1.f-.22f*Chain);
    UGameplayStatics::PlaySoundAtLocation(Walker,Impacts[Slot],Cue.End,Gain,ContactMix.FRandRange(.983f,1.017f),0.f,ImpactFalloff);
}

void UWyndSidearm::BeginSwing(bool Linked)
{
    bLinked=Linked;
    bReverse=Linked && !bReverse;
    Swing=0.f;
    ContactAge=-1.f;
    Buffer=0.f;
    // Trim the quiet lead so the crest lands on the fast centre crossing.
    UGameplayStatics::PlaySound2D(Walker,Swishes[bReverse?1:0],.72f,Accent.FRandRange(1.26f,1.30f),.055f);
}

void UWyndSidearm::Strike()
{
    FVector Point;
    if(Wynd::PlaceSlash(Walker,Walker->Eyes()->GetComponentLocation(),Walker->GetControlRotation().Vector(),bReverse,&Point))
    {
        ContactAge=0.f;
        UGameplayStatics::PlaySoundAtLocation(Walker,Contact,Point,.55f,Accent.FRandRange(.96f,1.04f),0.f,ImpactFalloff);
        UGameplayStatics::PlaySound2D(Walker,Clasp,.19f,.89f);
    }
}

// Solve the damped oscillator directly. A long frame and multiple short
// frames have the same decay, and the velocity survives a second impulse.
static void Spring(FVector& Offset,FVector& Velocity,const FVector& Target,double Loss,double Frequency,double Dt)
{
    const FVector X=Offset-Target;
    const double Decay=FMath::Exp(-Loss*Dt);
    const double C=FMath::Cos(Frequency*Dt),S=FMath::Sin(Frequency*Dt)/Frequency;
    Offset=Target+Decay*((C+Loss*S)*X+S*Velocity);
    Velocity=Decay*((C-Loss*S)*Velocity-(Loss*Loss+Frequency*Frequency)*S*X);
}

void UWyndSidearm::Animate(float Dt,float Gait,float Phase,float Dip)
{
    const auto* PC=Cast<ARoamController>(Walker->GetController());
    const bool Playing=PC && !PC->IsMapOpen() && !PC->IsSettingsOpen();
    const bool Show=((bDrawn && !Switching()) || Age<.535f) && Playing;
    if(Age<.17f && Age+Dt>=.17f && Show) UGameplayStatics::PlaySound2D(Walker,IsKnife()?Clasp:Pickup,IsKnife()?.5f:.76f);
    Age+=Dt;
    HintAge+=Dt;
    SinceShot+=Dt;
    // Track the listener through door animations and while stowed.
    const auto* Mode=Walker->GetWorld()->GetAuthGameMode<AGroundsMode>();
    if(Mode) Space.Approach(FWyndAcoustics::At(*Mode,Walker->GetActorLocation()/Survey::WorldScale),Dt);
    if(!Playing) { bRepeat=false; Buffer=0.f; }
    const auto* Move=Walker->GetCharacterMovement();
    UpdateAccuracy(Dt,PC);
    if(Swinging())
    {
        bInterrupted|=!Playing;
        const float Link=LinkTime();
        const float Before=Swing;
        Swing+=Dt;
        // Test the interval crossed by this frame, including hitches. Only
        // the first contact in the arc can produce a mark or a recoil.
        if(ContactAge>=0.f) ContactAge+=Dt;
        else if(Show && !bInterrupted && Before<Wynd::Swipe::ContactEnd && Swing>=Wynd::Swipe::ContactStart)
        {
            Strike();
            if(ContactAge>=0.f && Before<Wynd::Swipe::ContactStart) ContactAge=Swing-Wynd::Swipe::ContactStart;
        }
        if(Show && !bInterrupted && Before<Link && Swing>=Link && (bRepeat || Buffer>0.f))
        {
            const float Remainder=Swing-Link;
            BeginSwing(true);
            Swing=Remainder;
        }
        else if(Swing>=Link+Wynd::Swipe::Settle) { Swing=-1.f; bInterrupted=false; }
    }
    Buffer=FMath::Max(0.f,Buffer-Dt);
    if(Reloading())
    {
        const float Previous=Change;
        Change+=Dt;
        const float Duration=Style().ReloadSeconds;
        const float Leave=Duration*(.53f/1.55f),Join=Duration*(1.17f/1.55f);
        if(Show && !bInterrupted && Previous<Leave && Change>=Leave)
            UGameplayStatics::PlaySound2D(Walker,Harness,.22f,1.07f);
        if(Show && !bInterrupted && Previous<Join && Change>=Join)
            UGameplayStatics::PlaySound2D(Walker,Clasp,.29f,.97f);
        if(Change>=Duration)
        {
            if(!bInterrupted) Counts[int32(Current)]=Style().Capacity;
            Change=-1.f;
            ReloadVoice=nullptr;
            bInterrupted=false;
        }
    }
    else if(Show && !IsKnife() && Raise>=.95f && !Remaining() && SinceShot>=.28f) BeginReload();

    // Ease out of the running pose even if a press arrives mid-stride.
    // Cutting the pose on the first shot would jump both elbows in one frame.
    const bool Running=Playing && !PC->Riding() && PC->IsInputKeyDown(EKeys::LeftShift) && !Walker->bIsCrouched &&
                       !Walker->IsSliding() && !Move->IsFalling() && SinceShot>.22f && Accuracy.Bloom()<.1f;
    const float Run=Running?FMath::SmoothStep(.15f,.87f,Gait):0.f;
    RunBlend=FMath::FInterpConstantTo(RunBlend,Run,Dt,Run>RunBlend?3.9f:SinceShot<.18f?7.5f:5.6f);

    const float Before=Raise;
    Raise=FMath::Clamp(Raise+Dt*(Show?(Age<.7f?1.72f:2.85f):Switching()?-5.6f:bDrawn?-6.f:-3.4f),0.f,1.f);
    if(Raise==0.f)
    {
        if(bInterrupted) { Swing=Change=-1.f; bInterrupted=false; }
        if(Switching()) Exchange();
    }
    if(Show && Before<.66f && Raise>=.66f)
        UGameplayStatics::PlaySound2D(Walker,Clasp,.24f,1.06f);

    const FRotator Look=Walker->GetControlRotation();
    const FRotator Turn=(Look-PreviousLook).GetNormalized();
    PreviousLook=Look;
    // Drive the drag with angular speed. Do not wind it up on a map cut.
    const FVector Rate=FVector(Turn.Pitch,Turn.Yaw,0.)/FMath::Max(.001f,Dt);
    const FVector Target=Show?Rate.GetClampedToMaxSize(270.)*.0095:FVector::ZeroVector;
    Spring(Lag,LagVelocity,Target,16.,11.,Dt);
    // Sample the first visible frame near its midpoint. Never consume a
    // hitch's entire duration on a newly accepted input.
    for(auto& Stroke:Strokes)
        if(Stroke.Time<.25) Stroke.Time+=Stroke.Time==0.?FMath::Min(.012,.5*Dt):Dt;
    // Two filtered velocities give a bounded start/stop response. Both
    // settle to the same value during steady travel, even at low frame rates.
    // Use movement velocity so a map jump cannot throw the arms off screen.
    const FQuat Heading=FRotator(0.,Look.Yaw,0.).Quaternion();
    const FVector Travel=Playing?Heading.UnrotateVector(Walker->GetVelocity()).GetClampedToMaxSize(1100.)*.001:FVector::ZeroVector;
    const double Tempo=Current==Wynd::EItem::Rifle?.84:IsKnife()?1.14:1.;
    Spring(Stride,StrideVelocity,Travel,23.,17.,Dt);
    Spring(Shoulders,ShoulderVelocity,Travel,10.*Tempo,8.*Tempo,Dt);
    const bool Visible=Raise>0.f || (Playing && Age==0.f && bDrawn);
    if(Model->IsVisible()!=Visible)
    {
        for(auto* Part:{Model.Get(),Right.Get(),Left.Get(),LeftArm.Get(),RightArm.Get()})
            Part->SetVisibility(Visible);
    }
    if(!Visible)
    {
        Insert->SetVisibility(false);
        return;
    }
    const auto* Home=Mode?Mode->OccupiedHome():nullptr;
    const float Lighting=Home && Home->Home==EWyndHome::Armory?2.f:1.f;
    if(ViewLighting!=Lighting)
    {
        ViewLighting=Lighting;
        Finish->SetScalarParameterValue(TEXT("ViewLighting"),Lighting);
        Palm->SetScalarParameterValue(TEXT("ViewLighting"),Lighting);
        Grasp->SetScalarParameterValue(TEXT("ViewLighting"),Lighting);
    }
    PoseHands(Gait,Phase,Dip);
}
