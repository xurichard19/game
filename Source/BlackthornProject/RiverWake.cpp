#include "RiverWake.h"
#include "RiverSurface.h"
#include "Survey.h"
#include "Hollows.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Character.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "ProceduralMeshComponent.h"

namespace Greywater
{
    constexpr int32 MaxDrops = 136;
    constexpr int32 Sides=8, Rings=3, Stride=Sides*Rings+2;
    // All droplets share these angles, even as their axes and lengths change.
    struct FDropProfile
    {
        FVector2D Around[Sides],Arc[Rings];
        FDropProfile()
        {
            for(int32 J=0;J<Sides;++J)
            {
                const double Angle=J*(UE_DOUBLE_TWO_PI/Sides);
                Around[J]=FVector2D(FMath::Cos(Angle),FMath::Sin(Angle));
            }
            for(int32 K=0;K<Rings;++K)
            {
                const double Latitude=(K+1)*UE_DOUBLE_PI/(Rings+1);
                Arc[K]=FVector2D(FMath::Cos(Latitude),FMath::Sin(Latitude));
            }
        }
    };
    const FName WakeNames[] = {TEXT("Wake0"),TEXT("Wake1"),TEXT("Wake2"),
                               TEXT("Wake3"),TEXT("Wake4"),TEXT("Wake5")};

    double Level(const FVector& P,double Time)
    {
        const double Pool=Hollows::PoolLevel(P);
        if(Pool>0.) return Pool;
        return SurfaceHeight(P.X,P.Y,Time);
    }
}

void FRiverWake::Bind(ACharacter& Walker)
{
    for (TActorIterator<AActor> It(Walker.GetWorld()); It; ++It)
    {
        for (UActorComponent* Component : It->GetComponents())
        {
            if (!Component) continue;
            const bool Pool=Component->ComponentHasTag(TEXT("HollowPool"));
            if (!Pool && !Component->ComponentHasTag(TEXT("ValeRiver"))) continue;
            auto* Mesh = Cast<UProceduralMeshComponent>(Component);
            if (!Mesh) continue;
            if(Pool)
            {
                if(Pools.IsValid()) Mesh->SetMaterial(0,Pools.Get());
                else Pools=Mesh->CreateDynamicMaterialInstance(0);
            }
            else
            {
                Surface=Mesh->CreateDynamicMaterialInstance(0);
                LastRain=-1;
            }
        }
    }
}

void FRiverWake::Reset()
{
    Drops.Reset();
    if (Spray.IsValid()) Spray->SetVisibility(false);
    for(auto* Sheet:{Surface.Get(),Pools.Get()})
        if(Sheet)
            for (FName Name : Greywater::WakeNames)
                Sheet->SetVectorParameterValue(Name,FLinearColor::Transparent);
    bTracking = bWet = false;
    StepDistance = PreviousVz = 0.;
    LastImpact = -1.;
}

float FRiverWake::Tick(ACharacter& Walker, float Dt, int32 Rain)
{
    if (Dt <= 0.f) return 0.f;
    const double Time = Walker.GetWorld()->GetTimeSeconds();
    if (!Surface.IsValid() && Time >= NextBind && FApp::CanEverRender())
    {
        Bind(Walker);
        NextBind = Time + 2.;
    }
    if (Surface.IsValid() && LastRain != Rain)
    {
        LastRain = Rain;
        Surface->SetScalarParameterValue(TEXT("RainStrength"),Rain==2 ? 1.f : Rain==1 ? .37f : 0.f);
    }

    FVector Foot = Walker.GetActorLocation();
    Foot.Z -= Walker.GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    Foot /= Survey::WorldScale;
    const FVector Movement = Foot - PreviousFoot;
    const FVector Velocity = Walker.GetVelocity() / Survey::WorldScale;
    const double Distance = Movement.Size2D();
    // Travel can move the pawn while input is paused. Never draw a trail between landings.
    if (bTracking && (Dt > .4f || Distance > .65 + 18.*Dt ||
        FMath::Abs(Movement.Z) > .9 + Dt*FMath::Max(7.,FMath::Abs(PreviousVz)))) Reset();

    const double Depth = Greywater::Level(Foot,Time) - Foot.Z;
    // Check actual foot height so crossings stay dry and water beneath them remains usable.
    const bool Contact = Depth > (bWet ? -.018 : .024) && Depth < 1.05 &&
        (Hollows::PoolLevel(Foot)>0. ||
         Survey::RiverDistance(Foot.X,Foot.Y) < Greywater::Apron);
    float Strength = 0.f;
    if (bTracking && Contact)
    {
        const double Speed = Velocity.Size2D();
        const double Fall = FMath::Max(-PreviousVz,-Movement.Z/Dt);
        const double StrideLength = FMath::Max(.76,.67+Speed*.173);
        // A jump in the deeper stream can land without either foot ever
        // clearing the surface. Treat that as one muted displacement.
        const bool DeepLanding = bWet && Depth > .44 && PreviousVz < -1.85 &&
                                 Velocity.Z > -.45 && Time - LastImpact > .29;
        if (FMath::Abs(Velocity.Z) < .8) StepDistance += Distance;
        if (DeepLanding)
            Strength = FMath::Clamp(float(.1 + .085*Fall),.25f,.73f);
        else if (!bWet && Time - LastImpact > .12)
            Strength = FMath::Clamp(float(.19+.041*Speed+.16*Fall),.19f,1.f);
        else if (StepDistance >= StrideLength && Time - LastImpact > .15 && Speed > .12 &&
                 FMath::Abs(Velocity.Z) < .8)
            Strength = FMath::Clamp(float(.12+.052*Speed),.15f,.79f);
        if (Strength > 0.f)
        {
            StepDistance = (bWet && !DeepLanding) ? FMath::Min(StrideLength,StepDistance-StrideLength) : 0.;
            LastImpact = Time;
            if (Surface.IsValid())
            {
                FVector Direction = Velocity.GetSafeNormal2D();
                if (Direction.IsNearlyZero()) Direction = Walker.GetActorForwardVector().GetSafeNormal2D();
                FVector Point = Foot + Direction * .225 +
                    (FVector::UpVector ^ Direction) * (bLeft ? -.135 : .135);
                Point.Z = Greywater::Level(Point,Time);
                Strike(Point,Velocity,Time,Strength);
                bLeft = !bLeft;
            }
        }
    }
    if (!Contact) StepDistance = 0.;
    bWet = Contact;
    PreviousFoot = Foot;
    PreviousVz = Velocity.Z;
    bTracking = true;
    if (Drops.Num()) Draw(Walker,Time);
    return Strength;
}

// Share the pool's small ring buffer and spray budget with a wading NPC.
// The walker's contact state and stride accumulator stay independent.
void FRiverWake::PoolFootfall(FVector Point,FVector Velocity,double Time)
{
    if(!Pools.IsValid() || !Surface.IsValid()) return;
    const double Level=Hollows::PoolLevel(Point);
    if(Level<0. || Point.Z>=Level-.015) return;
    Point.Z=Level;
    Strike(Point,Velocity,Time,FMath::Clamp(float(.22+.063*Velocity.Size2D()),.22f,.65f));
}

void FRiverWake::Strike(FVector Point, FVector Velocity, double Time, float Strength)
{
    using namespace Greywater;
    auto* Sheet=Point.Z>70. && Pools.IsValid()?Pools.Get():Surface.Get();
    Sheet->SetVectorParameterValue(WakeNames[NextWave],
        FLinearColor(float(Point.X),float(Point.Y),float(Time),Strength));
    NextWave = (NextWave+1) % UE_ARRAY_COUNT(WakeNames);
    Velocity.Z = 0.;
    Drops.Reserve(MaxDrops);
    const int32 Count = FMath::Min(MaxDrops - Drops.Num(), FMath::RoundToInt(13.f+65.f*Strength));
    for (int32 I = 0; I < Count; ++I)
    {
        const double Angle = Random.FRand()*UE_TWO_PI;
        const FVector Radial(FMath::Cos(Angle),FMath::Sin(Angle),0.);
        FVector Speed = Velocity*Random.FRandRange(.28f,.92f) +
                        Radial * Random.FRandRange(.42f,1.24f) * (1.+1.45*Strength);
        Speed.Z = Random.FRandRange(.32f,1.f) * (1.45+3.11*Strength);
        Drops.Add(FDrop{Point+Radial*.082,Speed,Time,Random.FRandRange(.003f,.014f)});
    }
}

void FRiverWake::Draw(ACharacter& Walker, double Time)
{
    using namespace Greywater;
    // One indexed section serves every impact. Integrate from launch time so
    // low and high frame rates yield the same trajectories and re-entry times.
    const double Gravity = -Walker.GetWorld()->GetGravityZ() / Survey::WorldScale;
    if (!Surface.IsValid()) { Reset(); return; }
    const bool bCreate = !Spray.IsValid();
    if (bCreate)
    {
        auto* Mesh = NewObject<UProceduralMeshComponent>(&Walker);
        Mesh->SetupAttachment(Walker.GetRootComponent());
        Mesh->SetAbsolute(true,true,true);
        Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Mesh->SetGenerateOverlapEvents(false);
        Mesh->SetCanEverAffectNavigation(false);
        Mesh->SetCastShadow(false);
        Mesh->SetMaterial(0, Surface.Get());
        Mesh->RegisterComponent();
        Spray = Mesh;
        Vertices.SetNumUninitialized(MaxDrops*Stride);
        Colors.Init(FColor::White,MaxDrops*Stride);
    }

    static const FDropProfile Profile;
    int32 Used = 0;
    auto Vertex = [this,&Used](FVector P, FVector Normal)
    {
        Vertices[Used] = P * Survey::WorldScale;
        // The river's red is at most 127. The upper half identifies spray and
        // carries a smooth world-space normal for individual specular glints.
        Colors[Used++] = FColor(uint8(192+63*Normal.X),uint8(128+127*Normal.Y),
                               uint8(128+127*Normal.Z));
    };
    for (int32 I=Drops.Num()-1; I>=0; --I)
    {
        const FDrop& D = Drops[I];
        const double Age = Time - D.Born;
        FVector P = D.Start + D.Velocity*Age;
        P.Z += .017 - .5*Gravity*Age*Age;
        if (Age > 1.2 || (Age > .02 && P.Z < Greywater::Level(P,Time)-.04))
        {
            Drops.RemoveAtSwap(I,1,EAllowShrinking::No);
            continue;
        }
        const FVector V = D.Velocity-FVector::UpVector*(Gravity*Age);
        const FVector Axis = V.GetSafeNormal();
        const FVector U = (Axis ^ (FMath::Abs(Axis.Z)>.93 ? FVector::ForwardVector :
                                                          FVector::UpVector)).GetSafeNormal();
        const FVector W = Axis ^ U;
        const double Length = D.Radius*(1.04+FMath::Min(.21*V.Size(),1.32));
        Vertex(P+Axis*Length,Axis);
        Vertex(P-Axis*Length,-Axis);
        // A small prolate spheroid. The inverse scale on the polar normal
        // keeps its highlight continuous when the drop stretches in flight.
        const double Aspect=D.Radius/Length;
        for(const auto& Side:Profile.Around)
        {
            const FVector Radial=U*Side.X+W*Side.Y;
            for(const auto& Ring:Profile.Arc)
            {
                const FVector Z=Axis*Ring.X, R=Radial*Ring.Y;
                Vertex(P+R*D.Radius+Z*Length,(R+Z*Aspect).GetSafeNormal());
            }
        }
    }
    if (!Used)
    {
        Spray->SetVisibility(false);
        return;
    }
    // Unused triangles collapse inside the current splash, keeping bounds local.
    for (int32 I=Used; I<Vertices.Num(); ++I) Vertices[I] = Vertices[0];
    if (bCreate)
    {
        TArray<int32> Indices;
        Indices.Reserve(MaxDrops*6*Sides*Rings);
        for (int32 I=0; I<Vertices.Num(); I+=Stride)
            for (int32 J=0; J<Sides; ++J)
            {
                const int32 A=I+2+J*Rings, B=I+2+((J+1)%Sides)*Rings;
                Indices.Append({I,B,A,I+1,A+Rings-1,B+Rings-1});
                for(int32 K=0;K<Rings-1;++K)
                    Indices.Append({A+K,B+K,A+K+1,A+K+1,B+K,B+K+1});
            }
        Spray->CreateMeshSection(0,Vertices,Indices,{},{},Colors,{},false);
    }
    else Spray->UpdateMeshSection(0,Vertices,{},{},Colors,{});
    if (!Spray->IsVisible()) Spray->SetVisibility(true);
}
