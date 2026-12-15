#include "Explorer.h"
#include "GroundsMode.h"
#include "Camera/CameraComponent.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "ProceduralMeshComponent.h"

// The volume follows the camera, but the droplets fall in world space.
// Wrapping across its edges also handles fast travel without a particle reset.
void AWalker::UpdateRain(int32 Rain)
{
    const int32 Count=Rain==2?1900:530;
    if (!Rain || !FApp::CanEverRender())
    {
        if (RainMesh && RainMesh->IsVisible()) RainMesh->SetVisibility(false);
        return;
    }
    if (!RainMesh)
    {
        auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
        if (!Mode || !Mode->RainMaterial()) return;
        RainMesh=NewObject<UProceduralMeshComponent>(this);
        RainMesh->SetupAttachment(GetRootComponent());
        RainMesh->SetAbsolute(true,true,true);
        RainMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        RainMesh->SetGenerateOverlapEvents(false);
        RainMesh->SetCanEverAffectNavigation(false);
        RainMesh->SetCastShadow(false);
        // The local rain volume moves with the camera. Never bake it into
        // the sky or local reflections when the player changes the light.
        RainMesh->bVisibleInReflectionCaptures=false;
        RainMesh->bVisibleInRealTimeSkyCaptures=false;
        RainMesh->SetMaterial(0,Mode->RainMaterial());
        RainMesh->RegisterComponent();
    }
    if (!RainMesh->IsVisible()) RainMesh->SetVisibility(true);
    const bool Rebuild=RainSeeds.Num()!=Count;
    if (Rebuild)
    {
        FRandomStream R(711);
        RainSeeds.Reset(Count);
        for (int I=0;I<Count;I++) RainSeeds.Emplace(R.FRandRange(-780.f,780.f),R.FRandRange(-780.f,780.f),R.FRandRange(-575.f,575.f));
        RainVertices.SetNumUninitialized(3*Count);
    }

    const FVector Eye=View->GetComponentLocation();
    RainMesh->SetWorldLocation(Eye);
    // A single probe on movement keeps nearby rain out of vaulted passages.
    // More distant drops remain visible through the opening.
    if (Rebuild || FVector::DistSquared(Eye,LastRoofProbe)>40.*40.)
    {
        bUnderCover=GetWorld()->LineTraceTestByChannel(Eye,Eye+FVector(0,0,2400),
            ECC_Visibility,FCollisionQueryParams(SCENE_QUERY_STAT(RainCover),false,this));
        LastRoofProbe=Eye;
    }
    Shelter=FMath::FInterpTo(Shelter,bUnderCover?1.f:0.f,GetWorld()->GetDeltaSeconds(),10.f);
    const double T=GetWorld()->GetTimeSeconds();
    const FVector Gust(FMath::Sin(T*.9)*33.,0.,0.);
    const double Drift=Rain==2?174.:62., Fall=Rain==2?925.:645.;
    const double Near=92.+211.*Shelter, Clear=181.+243.*Shelter;
    constexpr double Far=821.;
    auto Wrap=[](double X,double Side){ return X-Side*FMath::FloorToDouble(X/Side+.5); };
    for (int I=0;I<Count;I++)
    {
        const FVector Velocity(Drift,-73.,-(Fall+I%137));
        const FVector Q=RainSeeds[I]+Velocity*T+Gust-Eye;
        const FVector P(Wrap(Q.X,1560.),Wrap(Q.Y,1560.),Wrap(Q.Z,1150.));
        // Fully faded streaks already have zero width. Keep their original endpoints.
        const double DistSq=P.SizeSquared();
        FVector Width=FVector::ZeroVector;
        if(DistSq>Near*Near && DistSq<Far*Far)
        {
            const double Distance=FMath::Sqrt(DistSq);
            const double Fade=Survey::Fade(Near,Clear,Distance)*(1.-Survey::Fade(518.,Far,Distance));
            Width=(Velocity^P).GetSafeNormal()*(Fade*(.146+.022*(I%9)));
        }
        RainVertices[3*I]=P-Width;
        RainVertices[3*I+1]=P+Width;
        RainVertices[3*I+2]=P-Velocity*(.017+.0014*(I%8));
    }
    if (Rebuild)
    {
        TArray<int32> Indices;
        TArray<FColor> Paint;
        Indices.Reserve(Count*3);
        Paint.Reserve(Count*3);
        for (int I=0;I<Count;I++)
        {
            Indices.Append({3*I,3*I+1,3*I+2});
            const int Tone=75+(I*37)%173;
            const FColor Tint(Tone,Tone,Tone);
            Paint.Append({Tint,Tint,FColor(38,38,38)});
        }
        RainMesh->CreateMeshSection(0,RainVertices,Indices,{},{},Paint,{},false);
    }
    else RainMesh->UpdateMeshSection(0,RainVertices,{},{},{},{});
}
