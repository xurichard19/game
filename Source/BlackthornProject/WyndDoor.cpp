#include "Explorer.h"
#include "GroundsMode.h"
#include "WyndImpact.h"
#include "VesperHatch.h"
#include "Camera/CameraTypes.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInstanceDynamic.h"

// Only the panel and its moving collision are permanent. The furnishings,
// lights and playable floor are registered behind it before it swings.
void AGroundsMode::BuildHouseDoors(AActor* Estate)
{
    auto* Finish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_Bothy.M_Bothy"));
    auto* Oak=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Workshop/ValeRoomLeaf.ValeRoomLeaf"));
    auto* Board=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Workshop/ValeCloseLeaf.ValeCloseLeaf"));
    // Each frontage owns a leaf even if neighbours share a plan.
    HouseLeaves.Reset(WyndDoors.Num());
    for(auto& Door:WyndDoors)
    {
        Door.LeafIndex=HouseLeaves.AddDefaulted();
        auto* Model=Door.Passage?Board:Oak;
        if(!Finish || !Model)
        {
            UE_LOG(LogTemp,Error,TEXT("BLACKTHORN_MISSING Wynd door %d"),int(Door.Home));
            continue;
        }
        auto* Leaf=NewObject<UStaticMeshComponent>(Estate);
        Leaf->SetupAttachment(Estate->GetRootComponent());
        Leaf->SetMobility(EComponentMobility::Movable);
        Leaf->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Leaf->SetCanEverAffectNavigation(false);
        Leaf->SetStaticMesh(Model);
        auto* Material=UMaterialInstanceDynamic::Create(Finish,Leaf);
        if(Door.InClose())
        {
            const FVector Sill=Door.Threshold();
            Material->SetVectorParameterValue(TEXT("CloseSill"),
                FLinearColor(Sill.X,Sill.Y,Sill.Z,Door.Home==EWyndHome::Ripper?2.f:
                    Door.Home==EWyndHome::Laundress?1.f:.8f));
        }
        Leaf->SetMaterial(0,Material);
        const FVector Pin=Door.Inside(.06,Door.Jamb()-.661,0.);
        Leaf->SetRelativeLocationAndRotation(Pin*Survey::WorldScale,Door.View(0.,0.));
        Leaf->SetRelativeScale3D(Door.RoomScale);
        Leaf->RegisterComponent();
        HouseLeaves[Door.LeafIndex]=Leaf;

        PanelCollision(Leaf,{-.097,.66,1.10},{.074,.655,1.07});
    }
}

UStaticMeshComponent* AGroundsMode::WyndLeaf() const
{
    return HouseDoor?HouseLeaves[HouseDoor->LeafIndex].Get():nullptr;
}

// A resident can shut the physical leaf without unloading the room. The
// return swing opens into the street, clear of a player against the door.
void AGroundsMode::ShutRipperDoor(double Travel)
{
    if(!HouseDoor || HouseDoor->Home!=EWyndHome::Ripper) return;
    WyndLeaf()->SetRelativeRotation(HouseDoor->View(0.,-96.*(1.-Travel)));
    if(Travel>=1.)
    {
        HouseSwing=0.f;
        HouseLatch=EHouseLatch::Shut;
    }
}

void AGroundsMode::OpenRipperExit()
{
    if(RipperDoorShut()) HouseLatch=EHouseLatch::Outward;
}

void AGroundsMode::ReleaseHouse()
{
    if(!HouseDoor) return;
    WyndLeaf()->SetRelativeRotation(HouseDoor->View(0.,0.));
    HouseSwing=0.f;
    HouseLatch=EHouseLatch::Free;
    bHouseClosing=false;
    DisplayItems.Reset();
    Interior->Destroy();
    Interior=nullptr;
    HouseMaterial=nullptr;
    HouseDoor=nullptr;
    Room=EOrraRoom::Outside;
}

void AGroundsMode::UpdateHouse(FVector WorldPoint,double Dt)
{
    if(!HouseDoor) return;
    const auto& Door=*HouseDoor;
    const FVector P=Door.Local(WorldPoint);
    // Walk in and back out without another keypress. Once outside, allow a
    // retreat down the street or along the facade. Turning back reopens the
    // panel well before the player reaches the space swept by the boards.
    const bool Inside=(P.X>=0. && P.X<=Door.Depth() && FMath::Abs(P.Y)<=Door.HalfWidth()
        && P.Z>=0. && P.Z<=(Door.HasGarret()?6.4:3.1)) ||
        (Door.Home==EWyndHome::Ripper && Vesper::Below(P));
    Room=Inside?EOrraRoom::Wynd:EOrraRoom::Outside;
    if(RipperDoorShut() && Inside) return;
    const double Out=(WorldPoint-Door.Sill)|Door.Out;
    const double Side=FMath::Abs(P.Y-Door.Jamb())*Door.RoomScale.Y;
    bHouseClosing=!Inside && (Out>(bHouseClosing?2.35:3.) || Side>(bHouseClosing?2.1:2.8));
    constexpr float Duration=.54f;
    if(!bHouseClosing && HouseSwing>=Duration) return;
    HouseSwing=FMath::Clamp(HouseSwing+float(bHouseClosing?-Dt:Dt),0.f,Duration);
    if(HouseSwing<=0.f && bHouseClosing) { ReleaseHouse(); return; }
    const double Swing=HouseLatch==EHouseLatch::Outward?96.:-96.;
    WyndLeaf()->SetRelativeRotation(Door.View(0.,Swing*FMath::SmoothStep(0.f,Duration,HouseSwing)));
}

void AWalker::CalcCamera(float Dt,FMinimalViewInfo& ViewInfo)
{
    Super::CalcCamera(Dt,ViewInfo);
    if(Sidearm) ViewInfo.PerspectiveNearClipPlane=2.f;
    if(const auto* PC=Cast<ARoamController>(GetController()))
    {
        // Keep the first-person rig with the camera until both feet are
        // back on the street, including the last part of the dismount.
        if(PC->RiderCamera(ViewInfo))
            View->SetWorldLocationAndRotation(ViewInfo.Location,ViewInfo.Rotation);
        else if(UppercutAge<.39f)
        {
            // Kick the view upward without writing over the player's aim.
            const double Kick=Survey::Fade(0.,.073,UppercutAge)-Survey::Fade(.073,.39,UppercutAge);
            const double Pitch=FRotator::NormalizeAxis(ViewInfo.Rotation.Pitch);
            ViewInfo.Rotation.Pitch=FMath::Min(88.,Pitch+12.5*Kick);
            View->SetWorldLocationAndRotation(ViewInfo.Location,ViewInfo.Rotation);
        }
    }
}

const FWyndDoor* ARoamController::FacingHome() const
{
    const auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
    const auto* Walker=GetCharacter();
    if(!Mode || !Walker || Mode->GetRoom()!=EOrraRoom::Outside ||
       !Walker->GetCharacterMovement()->IsMovingOnGround()) return nullptr;
    const FVector P=Walker->GetActorLocation()/Survey::WorldScale;
    const FVector Look=GetControlRotation().Vector();
    auto AtDoor=[&](FVector Sill,FVector Out)
    {
        const FVector Offset=P-Sill;
        const double Ahead=Offset|Out;
        // On the steepest approach the sill is 83 cm above the lane.
        if(Ahead<.18 || Ahead>2.27+FWyndDoor::Reveal || Offset.Z<-.21 || Offset.Z>1.67 || (Look|Out)>-.43) return false;
        const FVector Across=FVector::UpVector^Out;
        const double Side=Offset|Across;
        if(FMath::Abs(Side)>1.12 || FMath::Abs(Side-Ahead*(Look|Across)/(Look|Out))>.93) return false;
        FCollisionQueryParams Test(SCENE_QUERY_STAT(WyndHandle),false,Walker);
        return !GetWorld()->LineTraceTestByChannel((P+FVector::UpVector*.73)*Survey::WorldScale,
            (Sill+Out*.21+FVector::UpVector*1.17)*Survey::WorldScale,ECC_Visibility,Test);
    };
    for(const auto& Door:Mode->WyndHomes())
        if(&Door!=Mode->OccupiedHome() && AtDoor(Door.Threshold(),Door.Out)) return &Door;
    return nullptr;
}

bool ARoamController::CrossThreshold(const FWyndDoor& Door)
{
    auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
    if(!Mode->OpenHouse(Door)) return false;
    if(auto* Walker=Cast<AWalker>(GetPawn()); Walker && Walker->HeldItem()) Wynd::ClearImpacts(Walker);
    return true;
}
