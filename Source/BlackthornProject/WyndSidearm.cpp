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
#include "Sound/SoundAttenuation.h"

int32 ARoamController::PickupSlot() const
{
    const auto* Walker=Cast<AWalker>(GetPawn());
    if(!Walker || Room()!=EOrraRoom::Wynd || UsingDoor()) return INDEX_NONE;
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

bool UWyndSidearm::Equip(AWalker* Owner,int32 Slot)
{
    auto* Mode=Owner->GetWorld()->GetAuthGameMode<AGroundsMode>();
    if(!Mode || (Walker && !CanCollect())) return false;
    const bool Knife=Mode->IsKnifeSlot(Slot);
    if(Walker)
    {
        auto* Display=Mode->ClaimRackItem(Slot);
        if(!Display) return false;
        (Knife?KnifeMesh:PistolMesh)=Display->GetStaticMesh();
        Reserved=Display;
        Bracket=Display->GetComponentTransform();
        bPickup=true;
        Select(Knife,true);
        return true;
    }
    auto Mesh=[](const TCHAR* Name)
    {
        return LoadObject<UStaticMesh>(nullptr,*FString::Printf(TEXT("/Game/Workshop/Vale%s.Vale%s"),Name,Name));
    };
    auto* Grip=Mesh(TEXT("HandRight"));
    auto* Support=Mesh(TEXT("HandLeft"));
    auto* VambraceL=Mesh(TEXT("VambraceLeft"));
    auto* VambraceR=Mesh(TEXT("VambraceRight"));
    auto* Piece=Mesh(TEXT("HandInsert"));
    if(!Grip || !Support || !VambraceL || !VambraceR || !Piece) return false;
    auto* Display=Mode->ClaimRackItem(Slot);
    if(!Display) return false;
    UStaticMesh* Body=Display->GetStaticMesh();
    (Knife?KnifeMesh:PistolMesh)=Body;
    Bracket=Display->GetComponentTransform();
    Display->DestroyComponent();
    bWantKnife=bKnife=Knife;
    Walker=Owner;
    auto* View=Walker->Eyes();
    // Scale the whole rig together about the eye, inside the walker's
    // capsule. This preserves their perspective when the player hugs a wall.
    View->SetEnableFirstPersonScale(true);
    View->SetFirstPersonScale(.32f);
    Finish=UMaterialInstanceDynamic::Create(Body->GetMaterial(0),Owner);
    Palm=UMaterialInstanceDynamic::Create(Support->GetMaterial(0),Owner);
    auto Attach=[&](UStaticMesh* Asset)
    {
        auto* Item=NewObject<UStaticMeshComponent>(Owner);
        Item->SetupAttachment(View);
        Item->SetMobility(EComponentMobility::Movable);
        Item->SetStaticMesh(Asset);
        Item->SetMaterial(0,Asset==Support?Palm:Finish);
        if(Asset==Support) Item->SetBoundsScale(3.f); // include the open and cupped poses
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
    Right=Attach(Grip);
    Left=Attach(Support);
    LeftArm=Attach(VambraceL);
    RightArm=Attach(VambraceR);
    Insert=Attach(Piece);
    auto Sound=[](const TCHAR* Name)
    {
        return LoadObject<USoundBase>(nullptr,*FString::Printf(TEXT("/Game/Audio/Wynd%s.Wynd%s"),Name,Name));
    };
    for(const TCHAR* Take:{TEXT("ShotA"),TEXT("ShotB"),TEXT("ShotC")}) Shots.Add(Sound(Take));
    for(const TCHAR* Take:{TEXT("SwishA"),TEXT("SwishB")}) Swishes.Add(Sound(Take));
    Contact=Sound(TEXT("Contact"));
    Pickup=Sound(TEXT("Pickup"));
    Impact=Sound(TEXT("Impact"));
    Reload=Sound(TEXT("Reload"));
    Harness=Sound(TEXT("Harness"));
    Clasp=Sound(TEXT("Clasp"));
    ImpactFalloff=NewObject<USoundAttenuation>(Owner);
    auto& Falloff=ImpactFalloff->Attenuation;
    Falloff.bSpatialize=true;
    Falloff.bAttenuate=true;
    Falloff.DistanceAlgorithm=EAttenuationDistanceModel::NaturalSound;
    Falloff.AttenuationShapeExtents=FVector(2.,0.,0.)*Survey::WorldScale;
    Falloff.FalloffDistance=23.f*Survey::WorldScale;
    Falloff.dBAttenuationAtMax=-36.f;
    PreviousLook=Walker->GetControlRotation();
    UGameplayStatics::PlaySound2D(Walker,Harness,.3f);
    return true;
}

void UWyndSidearm::Select(bool Knife,bool Draw)
{
    if(!(Knife?KnifeMesh:PistolMesh) || (bDrawn==Draw && bWantKnife==Knife)) return;
    bWantKnife=Knife;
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
    bKnife=bWantKnife;
    Model->SetStaticMesh(bKnife?KnifeMesh.Get():PistolMesh.Get());
    Model->SetMaterial(0,Finish);
    Swing=-1.f;
    bInterrupted=false;
    HintAge=0.f;
    Impulse=ImpulseVelocity=FVector::ZeroVector;
    if(bPickup)
    {
        if(Reserved.IsValid()) Reserved->DestroyComponent();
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
    ReloadVoice=UGameplayStatics::SpawnSound2D(Walker,Reload,.8f);
    UGameplayStatics::PlaySound2D(Walker,Harness,.28f,.94f);
}

// Called only from the walking branch of PlayerTick. Map clicks, settings
// and animated doors never pass input through to the held item.
void UWyndSidearm::Input(ARoamController* PC)
{
    if(bPickup) return;
    if(PC->WasInputKeyJustPressed(EKeys::Two) || PC->WasInputKeyJustPressed(EKeys::Three))
    {
        Select(PC->WasInputKeyJustPressed(EKeys::Three),true);
        return;
    }
    if(HasBoth() && (PC->WasInputKeyJustPressed(EKeys::MouseScrollDown) || PC->WasInputKeyJustPressed(EKeys::MouseScrollUp)))
    {
        Select(!bWantKnife,true);
        return;
    }
    if(PC->WasInputKeyJustPressed(EKeys::Q))
    {
        Select(bWantKnife,!bDrawn);
        return;
    }
    if(!bDrawn || Switching() || Reloading() || Raise<.95f) return;
    if(!bKnife && PC->WasInputKeyJustPressed(EKeys::R) && Count<Capacity)
    {
        BeginReload();
        return;
    }
    // Accept a slightly early click near recovery, but never repeat a held
    // pistol click or carry input through a door, menu or weapon change.
    const bool Click=PC->WasInputKeyJustPressed(EKeys::LeftMouseButton);
    if(Click) Buffer=bKnife?.095f:.058f;
    if(bKnife)
    {
        bRepeat=Click || (bRepeat && PC->IsInputKeyDown(EKeys::LeftMouseButton));
        if(!Swinging() && (Buffer>0.f || bRepeat))
        {
            Buffer=0.f;
            Swing=0.f;
            bReverse=!bReverse;
            UGameplayStatics::PlaySound2D(Walker,Swishes[bReverse?1:0],.68f,Accent.FRandRange(.97f,1.03f));
        }
        return;
    }
    if(Buffer<=0.f || SinceShot<.16f || !Count) return;
    Buffer=0.f;
    --Count;
    SinceShot=0.f;
    const float Chain=Accuracy.Bloom();
    const FVector2D Offset=Accuracy.Sample();
    LastScatter=Offset.Size();
    const FQuat View=PC->GetControlRotation().Quaternion();
    const FVector Direction=View.RotateVector(FVector(1.,Offset.X,Offset.Y).GetSafeNormal());
    // Each impulse adds to any residual motion from the previous one.
    ImpulseVelocity+=FVector(Accent.FRandRange(206,246)+64*Chain,Accent.FRandRange(-30,35)+190.*Offset.X,Accent.FRandRange(22,56));
    UGameplayStatics::PlaySound2D(Walker,Shots[NextShot],.93f,Accent.FRandRange(.978f,1.022f));
    NextShot=(NextShot+1)%Shots.Num();
    FVector Point;
    if(Wynd::PlaceImpact(Walker,Walker->Eyes()->GetComponentLocation(),Direction,&Point))
        UGameplayStatics::PlaySoundAtLocation(Walker,Impact,Point,.19f,1.f+.027f*(NextShot-1),0.f,ImpactFalloff);
}

void UWyndSidearm::Strike()
{
    FVector Point;
    if(Wynd::PlaceSlash(Walker,Walker->Eyes()->GetComponentLocation(),Walker->GetControlRotation().Vector(),bReverse,&Point))
    {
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
    const bool Playing=PC && !PC->UsingDoor() && !PC->IsMapOpen() && !PC->IsSettingsOpen();
    const bool Show=((bDrawn && !Switching()) || Age<.535f) && Playing;
    if(Age<.17f && Age+Dt>=.17f && Show) UGameplayStatics::PlaySound2D(Walker,bKnife?Clasp:Pickup,bKnife?.5f:.76f);
    Age+=Dt;
    HintAge+=Dt;
    SinceShot+=Dt;
    Buffer=Playing?FMath::Max(0.f,Buffer-Dt):0.f;
    if(!Playing) bRepeat=false;
    const auto* Move=Walker->GetCharacterMovement();
    Accuracy.Advance(Dt,Walker->GetVelocity().Size2D()/Survey::WorldScale,Move->IsFalling(),Walker->bIsCrouched);
    if(Swinging())
    {
        bInterrupted|=!Playing;
        if(Show && !bInterrupted && Swing<.20f && Swing+Dt>=.20f) Strike();
        Swing+=Dt;
        if(Swing>=SwingDuration) { Swing=-1.f; bInterrupted=false; }
    }
    if(Reloading())
    {
        const float Previous=Change;
        Change+=Dt;
        if(Show && !bInterrupted && Previous<.53f && Change>=.53f)
            UGameplayStatics::PlaySound2D(Walker,Harness,.22f,1.07f);
        if(Show && !bInterrupted && Previous<1.17f && Change>=1.17f)
            UGameplayStatics::PlaySound2D(Walker,Clasp,.29f,.97f);
        if(Change>=1.55f)
        {
            if(!bInterrupted) Count=Capacity;
            Change=-1.f;
            ReloadVoice=nullptr;
            bInterrupted=false;
        }
    }
    else if(Show && !bKnife && Raise>=.95f && !Count && SinceShot>=.28f) BeginReload();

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
    Spring(Impulse,ImpulseVelocity,FVector::ZeroVector,15.,19.,Dt);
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
    const auto* Mode=Walker->GetWorld()->GetAuthGameMode<AGroundsMode>();
    const auto* Home=Mode?Mode->OccupiedHome():nullptr;
    const float Lighting=Home && Home->Home==EWyndHome::Armory?2.f:1.f;
    if(ViewLighting!=Lighting)
    {
        ViewLighting=Lighting;
        Finish->SetScalarParameterValue(TEXT("ViewLighting"),Lighting);
        Palm->SetScalarParameterValue(TEXT("ViewLighting"),Lighting);
    }
    PoseHands(Gait,Phase,Dip);
}
