#include "WyndSidearm.h"
#include "Explorer.h"
#include "GroundsMode.h"
#include "WyndImpact.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Sound/SoundBase.h"
#include "Sound/SoundAttenuation.h"

int32 ARoamController::PickupSlot() const
{
    const auto* Walker=Cast<AWalker>(GetPawn());
    if(!Walker || Walker->HeldItem() || Room()!=EOrraRoom::Wynd || UsingDoor()) return INDEX_NONE;
    const auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
    return Mode->SidearmAt(Walker->Eyes()->GetComponentLocation(),GetControlRotation().Vector());
}

bool AWalker::CollectSidearm(int32 Slot)
{
    if(Sidearm) return false;
    auto* Item=NewObject<UWyndSidearm>(this);
    if(!Item->Equip(this,Slot)) return false;
    Sidearm=Item;
    return true;
}

bool UWyndSidearm::Equip(AWalker* Owner,int32 Slot)
{
    auto Mesh=[](const TCHAR* Name)
    {
        return LoadObject<UStaticMesh>(nullptr,*FString::Printf(TEXT("/Game/Workshop/Vale%s.Vale%s"),Name,Name));
    };
    auto* Body=Mesh(TEXT("Sidearm"));
    auto* Grip=Mesh(TEXT("HandRight"));
    auto* Support=Mesh(TEXT("HandLeft"));
    auto* VambraceL=Mesh(TEXT("VambraceLeft"));
    auto* VambraceR=Mesh(TEXT("VambraceRight"));
    auto* Piece=Mesh(TEXT("HandInsert"));
    if(!Body || !Grip || !Support || !VambraceL || !VambraceR || !Piece) return false;
    auto* Mode=Owner->GetWorld()->GetAuthGameMode<AGroundsMode>();
    if(!Mode || !Mode->ClaimSidearm(Slot,Bracket)) return false;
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

void UWyndSidearm::BeginReload()
{
    ++ReloadIndex;
    Change=0.f;
    UGameplayStatics::PlaySound2D(Walker,Reload,.8f);
    UGameplayStatics::PlaySound2D(Walker,Harness,.28f,.94f);
}

// Called only from the walking branch of PlayerTick. Map clicks, settings
// and animated doors never pass input through to the held item.
void UWyndSidearm::Input(ARoamController* PC)
{
    if(PC->WasInputKeyJustPressed(EKeys::Q))
    {
        bDrawn=!bDrawn;
        UGameplayStatics::PlaySound2D(Walker,Harness,.26f,bDrawn?1.03f:.88f);
        return;
    }
    if(!Ready()) return;
    if(PC->WasInputKeyJustPressed(EKeys::R) && Count<Capacity)
    {
        BeginReload();
        return;
    }
    if(!PC->WasInputKeyJustPressed(EKeys::LeftMouseButton) || SinceShot<.16f || !Count) return;
    --Count;
    SinceShot=0.f;
    // Each impulse adds to any residual motion from the previous one.
    ImpulseVelocity+=FVector(Accent.FRandRange(273,330),Accent.FRandRange(-35,42),Accent.FRandRange(25,70));
    UGameplayStatics::PlaySound2D(Walker,Shots[NextShot],.93f);
    NextShot=(NextShot+1)%Shots.Num();
    FVector Point;
    if(Wynd::PlaceImpact(Walker,Walker->Eyes()->GetComponentLocation(),PC->GetControlRotation().Vector(),&Point))
        UGameplayStatics::PlaySoundAtLocation(Walker,Impact,Point,.31f,1.f+.027f*(NextShot-1),0.f,ImpactFalloff);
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
    const bool Show=(bDrawn || Age<.535f) && PC && !PC->UsingDoor() && !PC->IsMapOpen() && !PC->IsSettingsOpen();
    if(Age<.17f && Age+Dt>=.17f && Show) UGameplayStatics::PlaySound2D(Walker,Pickup,.76f);
    Age+=Dt;
    SinceShot+=Dt;
    if(Reloading())
    {
        const float Previous=Change;
        Change+=Dt;
        if(Show && Previous<.53f && Change>=.53f)
            UGameplayStatics::PlaySound2D(Walker,Harness,.22f,1.07f);
        if(Show && Previous<1.17f && Change>=1.17f)
            UGameplayStatics::PlaySound2D(Walker,Clasp,.29f,.97f);
        if(Change>=1.55f) { Count=Capacity; Change=-1.f; }
    }
    else if(Show && !Count && SinceShot>=.28f) BeginReload();

    const float Before=Raise;
    Raise=FMath::Clamp(Raise+Dt*(Show?(Age<.7f?1.72f:2.14f):bDrawn?-6.f:-2.8f),0.f,1.f);
    if(Show && Before<.66f && Raise>=.66f)
        UGameplayStatics::PlaySound2D(Walker,Clasp,.24f,1.06f);

    const FRotator Look=Walker->GetControlRotation();
    const FRotator Turn=(Look-PreviousLook).GetNormalized();
    PreviousLook=Look;
    // Drive the drag with angular speed. Do not wind it up on a map cut.
    const FVector Rate=FVector(Turn.Pitch,Turn.Yaw,0.)/FMath::Max(.001f,Dt);
    const FVector Target=Show?Rate.GetClampedToMaxSize(270.)*.0095:FVector::ZeroVector;
    Spring(Lag,LagVelocity,Target,16.,11.,Dt);
    Spring(Impulse,ImpulseVelocity,FVector::ZeroVector,19.,22.,Dt);
    const bool Visible=Raise>0.f;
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
