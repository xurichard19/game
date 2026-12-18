#include "Orra.h"
#include "WyndFire.h"
#include "VesperHatch.h"
#include "FigureMovement.h"
#include "Explorer.h"
#include "GroundsMode.h"
#include "VaultedRoom.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/World.h"
#include "Engine/AssetManager.h"
#include "Engine/StreamableManager.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace
{
    struct FChurch : FVaultedRoom
    {
        using FVaultedRoom::FVaultedRoom;
        inline static const Colour Verdigris{.235f,.61f,.57f};

        void Paving(int Bays)
        {
            Block({4.*Bays,0.,-.19},{8.*Bays,30.,.38});
            for(int I=0;I<Bays;++I)
            for(int J=0;J<5;++J)
            {
                const bool Flip=(I+J)%2!=0;
                Kit.Add(TEXT("ValeOrraFlags"),{8.*(I+Flip),6.*(J+Flip)-15.,0.},Flip?180.:0.);
            }
        }

        void Nave()
        {
            Block({40.,0.,-.19},{80.,38.,.38});
            for(int I=0;I<8;++I)
            {
                const double X=10.*I;
                for(int J=0;J<4;++J)
                {
                    const bool Flip=(I+J)%2!=0;
                    Kit.Add(TEXT("ValeOrraMarble"),{X+10.*Flip,9.5*(J+Flip)-19.,0.},Flip?180.:0.);
                }
                if(I<=5) Kit.Add(TEXT("ValeOrraIntarsia"),{X,0.,0.});
                if(I==4) Kit.Add(TEXT("ValeOrraDome"),{X,0.,0.});
                else if(I!=5) Kit.Add(TEXT("ValeOrraVault"),{X,0.,0.});
            }
            for(double X:{5.,25.,45.}) Kit.Add(TEXT("ValeOrraOpus"),{X,0.,0.});
            Kit.Add(TEXT("ValeOrraCompass"),{55.,0.,.003});
            Kit.Add(TEXT("ValeOrraEast"),V::ZeroVector);
            Kit.Add(TEXT("ValeOrraNarthex"),V::ZeroVector);
            Kit.Add(TEXT("ValeOrraCryptDoor"),V::ZeroVector);
            Block({80.,0.,7.},{1.9,38.,15.});
            for(double S:{-1.,1.})
            {
                Block({.02,10.32*S,7.},{1.52,17.36,15.});
                if(S<0.) Block({40.,-19.,7.},{80.,1.6,15.});
                else
                {
                    Block({26.945,19.,7.},{53.89,1.6,15.});
                    Block({68.055,19.,7.},{23.89,1.6,15.});
                    Block({55.,19.,3.6},{2.22,1.6,2.});
                }
                for(int I=0;I<=8;++I)
                {
                    const double X=10.*I;
                    Kit.Add(TEXT("ValeOrraPier"),{X,9.5*S,0.});
                    Block({X,9.5*S,5.},{2.86,3.22,10.});
                    if(I==8) continue;
                    const V Foot(X+(S<0.?10.:0.),0.,0.);
                    Kit.Add(TEXT("ValeOrraArcade"),Foot,S<0.?180.:0.);
                    Kit.Add(S>0. && I==5?TEXT("ValeOrraAisleDoor"):TEXT("ValeOrraAisle"),Foot,S<0.?180.:0.);
                    if(I) Block({X,18.45*S,4.},{1.55,1.13,8.});
                }

                // Keep both cross aisles and the crossing beneath the dome open.
                FRandomStream Wear(S>0.?534:812);
                for(double X:{10.,11.65,13.3,16.7,18.35,20.,21.65,23.3,26.7,28.35,30.,31.65,33.3,36.7,38.35})
                {
                    const V Seat(X+Wear.FRandRange(-.08f,.08f),6.08*S+Wear.FRandRange(-.09f,.09f),0.);
                    const double Angle=Wear.FRandRange(-1.52f,1.52f);
                    Kit.Add(TEXT("ValeOrraPew"),Seat,Angle);
                    if(Wear.FRand()<.19f) Kit.Add(TEXT("ValeOrraMissal"),Seat,Angle);
                    Block(Seat+V(0.,0.,.6),{.81,2.55,1.2},FRotator(0.,Angle,0.));
                }
                for(double X:{7.7,15.,25.,35.,41.6,50.,60.})
                {
                    Kit.Add(TEXT("ValeOrraVotive"),{X,5.67*S,0.});
                    Block({X,5.67*S,.48},{.73,.73,.96});
                    Flame({X,5.67*S,1.14},54.f,4.4f);
                }
                for(double X:{64.68,71.32})
                {
                    Block({X,4.08*S,4.},{1.62,1.62,8.});
                    Flame({X-1.16,3.31*S,2.23},110.f,6.f);
                }
                for(double X:{62.,67.})
                {
                    Kit.Add(TEXT("ValeOrraPricket"),{X,3.25*S,0.});
                    Block({X,3.25*S,1.1},{.57,.57,2.2});
                    Flame({X,3.25*S,2.51},116.f,6.f);
                }
                Flame({67.88,1.67*S,1.94},68.f,5.f);
                Flame({73.21,2.3*S,2.35},88.f,5.5f);
            }
            Kit.Add(TEXT("ValeOrraBaldachin"),{68.,0.,0.});
            Kit.Add(TEXT("ValeOrraAltar"),{68.,0.,0.});
            Kit.Add(TEXT("ValeOrraReredos"),{74.,0.,0.});
            Block({68.,0.,.62},{1.55,5.38,1.24});
            Block({74.,0.,4.},{1.37,10.4,8.});
            Flame({72.67,0.,3.55},112.f,7.f);
            Flame({55.,17.28,2.32},107.f,6.35f,Verdigris);

            // Broad side light gives the limestone relief. Smaller beams
            // pick out the crossing and the gilded work above the altar.
            Window({3.3,0.,5.4},{0.,0.,1.6},2.9f,4.6f,Wax,99.f,7.f);
            for(double X:{5.,25.,45.,65.})
            {
                Window({X,17.98,7.8},{X,7.,1.},2.6f,5.f,Pale,350.f,17.f);
                Window({X+10.,-17.98,7.8},{X+10.,-7.,1.},2.6f,5.f,Pale,466.f,17.f);
                Window({X,8.47,19.9},{X,-6.,9.},4.f,6.f,Pale,1180.f,28.f);
                Window({X+10.,-8.47,19.9},{X+10.,6.,9.},4.f,6.f,Pale,1950.f,28.f);
            }
            for(double X:{11.,31.,69.})
                Window({X,0.,20.8},{X,0.,33.},6.f,7.f,Pale,1490.f,22.f);
            Window({50.,0.,33.5},{50.,0.,46.},9.f,9.f,Pale,2240.f,21.f);
            Window({50.,0.,33.35},{50.,0.,0.},10.f,10.f,Pale,5340.f,46.f);
            Window({78.,0.,18.},{58.,0.,2.},9.f,10.f,Pale,3060.f,39.f);
            Window({2.,0.,12.},{18.,0.,1.},5.f,6.f,Pale,1130.f,20.f);
            for(double X:{15.,35.}) Shaft({X+1.2,-8.,21.3},{X+2.75,6.,0.},925.f,8.f,Pale);
            Shaft({50.,-7.85,36.},{54.,3.,0.},2020.f,7.f,Pale);
            Shaft({59.,-5.3,19.3},{68.,0.,4.4},915.f,19.f,{1.f,.8f,.55f});
            Window({64.,-2.,15.2},{68.,0.,10.},4.f,3.f,Wax,453.f,14.f);
        }

        void Tomb()
        {
            Paving(5);
            for(auto* Name:{TEXT("ValeOrraCrypt"),TEXT("ValeOrraCryptStair"),TEXT("ValeOrraShrine"),TEXT("ValeOrraVotives")})
                Kit.Add(Name,V::ZeroVector);
            // Both flights turn within the hill. Offset each continuous
            // ramp along its normal so all four landings are flush.
            const V Run(FMath::Sqrt(405.),5.,.5);
            Block(V(-13.,6.5,13.5)-V(-.5,0.,1.).GetSafeNormal()*.25,Run,{26.565051,0.,0.});
            Block(V(-11.,0.,4.5)-V(.5,0.,1.).GetSafeNormal()*.25,Run,{-26.565051,0.,0.});
            Block({-2.,6.5,17.8},{4.,5.,.4});
            Block({-24.,3.25,8.8},{4.,11.5,.4});
            Block({-21.,0.,8.8},{2.,5.,.4});
            Block({-1.,0.,-.2},{2.,5.,.4});
            Block({-26.,3.25,10.},{.5,11.5,4.});
            Block({-13.,-2.6,6.},{26.,1.1,13.});
            Block({-13.,9.1,14.},{26.,1.1,12.});
            Block({-11.,3.25,10.},{22.,2.4,22.});
            Block({39.6,0.,4.},{2.3,28.,10.});
            Block({26.,0.,3.9},{6.23,4.53,8.});
            Kit.Add(TEXT("ValeOrraCompass"),{26.,0.,0.},0.,{1.65,1.65,1.});
            for(double S:{-1.,1.})
            {
                Block({-.2,6.5+S*1.73,20.},{.4,1.54,6.});
                Block({-.12,S*8.,5.},{.85,12.,12.});
                Block({20.,S*13.,6.},{40.,2.54,14.});
                for(double X:{8.,16.,24.,32.}) Block({X,7.*S,4.},{1.71,1.71,8.});
                for(double X:{-2.5,-8.,-14.,-20.})
                    Flame({X,6.5+1.91*S,Orra::Stair(X,6.5)+1.7},47.f,5.25f);
                for(double X:{-16.,-10.,-4.})
                    Flame({X,1.91*S,Orra::Stair(X)+1.7},47.f,5.25f);
                for(double X:{4.,12.,20.,28.,36.})
                    Kit.Add(TEXT("ValeOrraSpalls"),{X,S*11.39,0.},S>0.?180.:0.);
                for(double X:{4.,20.,36.}) Flame({X,11.52*S,1.67},93.f,6.3f);
                for(double X:{12.,28.})
                    Window({X,8.9*S,4.45},{X,13.7*S,1.9},1.8f,2.3f,{.56f,.61f,.65f},93.f,8.f);
                for(double X:{23.55,28.45}) Flame({X,1.8*S,1.51},75.f,5.f);
                Flame({38.47,S*2.3,1.62},73.f,4.6f);
            }
            Window({-2.,6.5,20.3},{0.,6.5,19.},2.f,2.f,Wax,41.f,5.8f);
            Window({-24.,3.25,12.},{-24.,3.25,9.},2.f,2.f,Pale,123.f,8.f);
            for(double X:{-18.,-6.})
                Window({X,0.,Orra::Stair(X)+3.9},{X-2.,0.,Orra::Stair(X)+.7},2.4f,2.f,Pale,86.f,8.7f);
            Shaft({24.,-.9,13.6},{26.,0.,1.6},495.f,17.f,{.44f,.62f,.70f});
            Window({38.5,0.,8.45},{18.,0.,.82},4.f,5.f,Verdigris,639.f,31.f);
            Window({2.,0.,8.},{20.,0.,0.},3.f,4.f,Pale,372.f,22.f);
            Window({19.,-9.,6.8},{19.,4.,1.},4.f,6.f,Pale,581.f,24.f);
            Window({11.,10.,7.},{14.,-3.,2.},4.f,6.f,Pale,442.f,23.f);
            Flame({26.,0.,2.3},56.f,6.f,Verdigris);
        }
    };
}

void AGroundsMode::SetRoom(EOrraRoom Next)
{
    if(Next==Room && !(Next==EOrraRoom::Outside && (Nave || HouseDoor))) return;
    const double Began=FPlatformTime::Seconds();
    if(Room==EOrraRoom::Keep)
    {
        SwingGate(0.f);
        ReleaseKeep();
        Haze->SetVolumetricFogDistance(26400.f);
        SetSky(CurrentSky);
    }
    if(HouseDoor) ReleaseHouse();
    if(Nave) ReleaseChurch();
    Room=Next;
    if(PosternView) PosternView->SetActorHiddenInGame(Next==EOrraRoom::Keep);
    if(Next==EOrraRoom::Keep)
    {
        BuildKeep();
        UE_LOG(LogTemp,Display,TEXT("KEEP_LOAD %.1f ms"),1000.*(FPlatformTime::Seconds()-Began));
    }
    // Direct review starts can begin below the nave, without a walk in.
    if(Next==EOrraRoom::Nave || Next==EOrraRoom::Tomb)
    {
        OpenChurch(false);
        SwingChurch(false,WestSwing=Orra::OpenSeconds);
        if(Next==EOrraRoom::Tomb)
        {
            OpenChurch(true);
            SwingChurch(true,CryptSwing=Orra::OpenSeconds);
        }
    }
}

void AGroundsMode::OpenChurch(bool Crypt)
{
    if(ChurchOpen(Crypt)) return;
    const double Began=FPlatformTime::Seconds();
    const EOrraRoom Zone=Crypt?EOrraRoom::Tomb:EOrraRoom::Nave;
    const FVector Base=Orra::Origin(Zone);
    auto* Group=SpawnStaticGroup(Base,{0.,Orra::Yaw(Zone),0.},Crypt?FVector::OneVector:Orra::NaveScale());
    auto* Material=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_Orra.M_Orra"));
    auto* Finish=UMaterialInstanceDynamic::Create(Material,Group);
    Finish->SetVectorParameterValue(TEXT("Origin"),FLinearColor(Base.X,Base.Y,Base.Z,Crypt?1.f:0.f));
    FChurch Church(Group);
    if(Crypt)
    {
        Tomb=Group;
        Church.Tomb();
        UFigureMovement::InCrypt(Group);
    }
    else
    {
        Nave=Group;
        ChurchMaterial=Finish;
        Church.Nave();
        BuildCryptDoor();
        ChurchShell->SetActorHiddenInGame(true);
        LightChurch();
    }
    Church.Kit.Submit(Group,Finish,/*VisibleThisFrame=*/true);
#if WITH_EDITOR
    if(!Material->IsComplete()) Material->EnsureIsComplete();
#endif
    // Load the carved figures during the walk down the aisle.
    if(!Crypt && !CryptAssets && FApp::CanEverRender())
    {
        CryptAssets=UAssetManager::GetStreamableManager().RequestAsyncLoad({
            FSoftObjectPath(TEXT("/Game/Figures/ValeBenediction_Steps.ValeBenediction_Steps")),
            FSoftObjectPath(TEXT("/Game/Figures/ValeLament_Steps.ValeLament_Steps"))
        });
    }
    UE_LOG(LogTemp,Display,TEXT("ORRA_LOAD %s %.1f ms"),Crypt?TEXT("tomb"):TEXT("nave"),
           1000.*(FPlatformTime::Seconds()-Began));
}

void AGroundsMode::ReleaseChurch()
{
    SwingChurch(false,0.f);
    bClosingWest=false;
    WestSwing=CryptSwing=0.f;
    CryptLeaves.Reset();
    if(Tomb) Tomb->Destroy();
    Tomb=nullptr;
    CryptAssets.Reset();
    ChurchMaterial=nullptr;
    Nave->Destroy();
    Nave=nullptr;
    ChurchShell->SetActorHiddenInGame(false);
    if(ChurchDepth!=0.f)
    {
        ChurchDepth=0.f;
        bBelowChurch=false;
        Sun->SetVisibility(true);
        SkyLight->SetVisibility(true);
        Haze->SetVolumetricFogDistance(26400.f);
        SetSky(CurrentSky);
    }
}

void AGroundsMode::UpdateChurch(FVector Point,double Dt)
{
    // Only crossing a sill changes the acoustic and weather zone. Keep both
    // floors and both sets of leaves live through a stop or reversal.
    const FVector P=Point-Orra::West();
    const bool Inside=P.Y>=0. && (P.Y>=Orra::VestibuleDepth || FMath::Abs(P.X)<3.4);
    const bool Down=Inside && Tomb && (Point.X<Orra::Origin(EOrraRoom::Tomb).X ||
                                     Point.Z<Orra::Origin(EOrraRoom::Nave).Z-.25);
    Room=Down?EOrraRoom::Tomb:Inside?EOrraRoom::Nave:EOrraRoom::Outside;
    // After the turn the upper church is completely occluded by the rock.
    // Keep collision live and wake its shadow lights before the ascent.
    const bool BehindTurn=Down && Point.Z<Orra::Origin(EOrraRoom::Tomb).Z+8.;
    if(Nave->IsHidden()!=BehindTurn)
    {
        Nave->SetActorHiddenInGame(BehindTurn);
        TInlineComponentArray<ULightComponent*> Lights(Nave);
        for(auto* Light:Lights) Light->SetVisibility(!BehindTurn);
    }
    bClosingWest=P.Y<(bClosingWest?-4.5:-5.7) ||
                 (!Inside && FMath::Abs(P.X)>(bClosingWest?3.1:4.2));
    // Fade direct light under the porch. At the inner arch the vault
    // blocks the sun completely and its shadow pass can drop out.
    const float Depth=Inside?FMath::SmoothStep(1.,Orra::VestibuleDepth,P.Y):0.f;
    if(Depth!=ChurchDepth || Down!=bBelowChurch)
    {
        ChurchDepth=Depth;
        bBelowChurch=Down;
        const bool Grey=CurrentSky==Roam::ESky::Overcast,Night=CurrentSky==Roam::ESky::Night;
        const float OpenSky=Grey?1.12f:Night?3.04f:2.26f;
        Sun->SetVisibility(Depth<1.f);
        SkyLight->SetVisibility(Depth<1.f);
        Sun->SetIntensity((Grey?1.12f:Night?.96f:4.35f)*(1.f-Depth));
        SkyLight->SetIntensity(OpenSky*(1.f-Depth));
        const double Ceiling=Orra::Origin(Down?EOrraRoom::Tomb:EOrraRoom::Nave).Z;
        Haze->SetRelativeLocation(FVector(0.,0.,FMath::Lerp(7400.,Ceiling*Survey::WorldScale,double(Depth))));
        Haze->SetVolumetricFogDistance(FMath::Lerp(26400.f,8400.f,Depth));
        Haze->SetFogHeightFalloff(FMath::Lerp(.024f,.18f,Depth));
        Haze->SetFogDensity(FMath::Lerp(Grey?.036f:Night?.020f:.0265f,Down?.117f:.087f,Depth));
        Haze->SetStartDistance(700.f*(1.f-Depth));
        const auto Air=Grey?FLinearColor(.176f,.218f,.241f):Night?FLinearColor(.016f,.029f,.046f):FLinearColor(.187f,.169f,.141f);
        Haze->SetFogInscatteringColor(FMath::Lerp(Air,Down?FLinearColor(.012f,.021f,.025f):FLinearColor(.026f,.043f,.071f),Depth));
    }
    if(bClosingWest || WestSwing<Orra::OpenSeconds)
    {
        WestSwing=FMath::Clamp(WestSwing+(bClosingWest?-Dt:Dt),0.f,Orra::OpenSeconds);
        if(WestSwing<=0.f && bClosingWest) { SetRoom(EOrraRoom::Outside); return; }
        SwingChurch(false,WestSwing);
    }
    if(Tomb && CryptSwing<Orra::OpenSeconds)
    {
        CryptSwing=FMath::Min(CryptSwing+float(Dt),Orra::OpenSeconds);
        SwingChurch(true,CryptSwing);
    }
}

void AGroundsMode::LightChurch()
{
    const float Day=CurrentSky==Roam::ESky::Night?0.f:CurrentSky==Roam::ESky::Overcast?.52f:1.f;
    ChurchMaterial->SetScalarParameterValue(TEXT("Daylight"),Day);
    TInlineComponentArray<ULightComponent*> Lights(Nave);
    for(auto* L:Lights)
    {
        if(!L->ComponentHasTag(TEXT("Daylight"))) continue;
        const auto Moon=FLinearColor(.048f,.077f,.124f),Sunrise=FLinearColor(.268f,.253f,.226f);
        L->SetLightColor(FMath::Lerp(Moon,Sunrise,Day),true);
    }
}

EOrraRoom ARoamController::Room() const
{
    const auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
    return Mode?Mode->GetRoom():EOrraRoom::Outside;
}

const TCHAR* ARoamController::DoorPrompt() const
{
    if(!GetCharacter() || !GetCharacter()->GetCharacterMovement()->IsMovingOnGround()) return nullptr;
    const auto Here=Room();
    const auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
    if(Here==EOrraRoom::Wynd && Mode->OccupiedHome() && Mode->OccupiedHome()->Home==EWyndHome::Ripper)
    {
        const auto* Hatch=Mode->WyndInterior()->FindComponentByClass<UVesperHatch>();
        const auto& Door=*Mode->OccupiedHome();
        const FVector P=Door.Local(GetPawn()->GetActorLocation()/Survey::WorldScale);
        const FVector Look=Door.View(0.,0.).UnrotateVector(GetControlRotation().Vector());
        if(Mode->RipperDoorShut() && P.Z>.35 && P.X<2.25 && Look.X<-.43 &&
           FMath::Abs(P.Y-Door.Jamb())<1.45 && FMath::Abs(P.Y-Door.Jamb()-P.X*Look.Y/Look.X)<.98)
            return TEXT("Open the front door");
        if(Hatch && Hatch->CanOpen(P,Look))
            return TEXT("Open the cellar hatch");
    }
    if(Here==EOrraRoom::Outside)
    {
        if(const auto* Door=FacingHome()) return Door->Prompt();
        if(FacingGate() || (!Mode->ChurchOpen() && FacingWestDoor())) return TEXT("to open");
    }
    if(Here==EOrraRoom::Nave && !Mode->ChurchOpen(true))
    {
        const FVector P=Orra::ToLocal(Here,GetPawn()->GetActorLocation()/Survey::WorldScale);
        const FVector Look=GetControlRotation().Vector();
        if(P.Y>15.52 && FMath::Abs(P.X-55.)<1.63 && Look.X<-.56) return TEXT("Open crypt door");
    }
    return nullptr;
}

bool ARoamController::TakeDoor()
{
    if(!DoorPrompt()) return false;
    auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
    if(Room()==EOrraRoom::Wynd && Mode->RipperDoorShut())
    {
        Mode->OpenRipperExit();
        Wynd::LatchSound(GetPawn());
        return true;
    }
    if(Room()==EOrraRoom::Wynd && Mode->WyndInterior())
        if(auto* Hatch=Mode->WyndInterior()->FindComponentByClass<UVesperHatch>())
            return Hatch->Open(GetPawn());
    if(const auto* Door=FacingHome())
    {
        if(!CrossThreshold(*Door)) return false;
        Wynd::LatchSound(GetPawn());
        return true;
    }
    auto* Walker=CastChecked<AWalker>(GetPawn());
    if(FacingGate())
    {
        // The keep shares its floor with the forecourt. The moving oak
        // leaves provide the only obstruction and never take over input.
        bGateClosing=false;
        GateReturn=Orra::OpenSeconds;
        Mode->SetRoom(EOrraRoom::Keep);
        Walker->StartGateSound();
        return true;
    }
    const bool Crypt=Room()==EOrraRoom::Nave;
    Mode->OpenChurch(Crypt);
    if(Crypt) Wynd::LatchSound(Walker);
    else Walker->StartGateSound();
    return true;
}
