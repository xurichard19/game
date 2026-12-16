#pragma once
#include "CoreMinimal.h"
#include "WyndInventory.h"

// A camera-space disc, in units of projected radius at unit depth. Both
// the HUD and the surface query use this same state, independent of the
// motion of the first-person meshes.
struct FWyndAccuracy
{
    enum class EPace : uint8 { Walk, Sprint, Crouch, Unsteady };
    float Motion=0.f,Burst=0.f,Quiet=1.f;
    bool Low=false;
    int32 Beat=0;
    double Lean=0.;
    FRandomStream Movement{31983};

    void Advance(float Dt,float Speed,EPace Pace)
    {
        // Reach each gait's full penalty even with the lower indoor speed cap.
        // A jump from rest and a coasting slide share the outermost band.
        Low=Pace==EPace::Crouch;
        const float Run=FMath::SmoothStep(.05f,1.45f,Speed);
        const float Moving=Pace==EPace::Unsteady?.16f:Run*(Low?.018f:Pace==EPace::Sprint?.126f:.091f);
        // Movement spreads the reticle immediately. Give it a short visible
        // settle on stopping, with no residual error after it closes.
        Motion=FMath::Max(Moving,Motion-Dt*1.35f);
        Quiet+=Dt;
    }

    float Bloom() const
    {
        return Burst*(1.f-FMath::SmoothStep(.12f,.38f+.11f*Burst,Quiet));
    }

    float RadiusAt(float Scale,float RepeatBloom) const
    {
        const float Repeat=Low?.024f:.036f-.018f*FMath::SmoothStep(0.f,.16f,Motion);
        return Scale*(Motion+RepeatBloom*Repeat);
    }

    float Radius(float Scale) const { return RadiusAt(Scale,Bloom()); }

    // Authored screen-space curves. Each entry steers the next point left
    // or right of vertical within the disc. A shared radial envelope keeps
    // the relative accuracy of the three styles independent of their shape.
    static FVector2D Pattern(Wynd::EItem Type,int32 Index)
    {
        using Wynd::EItem;
        static constexpr int8 Rifle[]={-6,4,10,18,27,33,28,17,7,-6,-21,-34,-39,-33,-25,-18,
                                        -9,4,15,28,38,42,34,21,8,-4,-17,-29,-34};
        static constexpr int8 Compact[]={9,-8,-23,-38,-50,-39,-20,4,27,44,52,35,13,-9,-28,
                                         -45,-37,-20,1,22,39,31,11};
        static constexpr int8 Pistol[]={5,-12,8,17,-6,-19,-10,14,22,4,-11};
        static constexpr float Reach[]={.54f,.62f,.68f,.76f,.69f,.81f,.66f,.58f,.74f,.63f,.72f,.61f};
        const auto Turn=[Index](const auto& Path){ return Path[Index%UE_ARRAY_COUNT(Path)]; };
        const int Angle=Type==EItem::Rifle?Turn(Rifle):Type==EItem::Compact?Turn(Compact):Turn(Pistol);
        const double T=FMath::DegreesToRadians(double(Angle));
        return FVector2D(FMath::Sin(T),FMath::Cos(T))*Turn(Reach);
    }

    void ResetBurst()
    {
        Beat=0;
        Lean=0.;
        Burst=0.f;
        Quiet=1.f;
    }

    FVector2D Sample(Wynd::EItem Type)
    {
        const float Scale=Wynd::Styles[int32(Type)].SpreadScale;
        const double Spread=Radius(Scale);
        const float Chain=Bloom();
        if(Chain==0.f) Beat=0;
        const int32 Step=Beat++;
        Burst=FMath::Min(1.f,Chain+.32f);
        Quiet=0.f;
        // Apply movement only to its share of the radius. At rest even
        // a later burst reproduces the same points after full recovery.
        const double RandomRadius=Scale*Motion;
        const FVector2D Point=Step ? Pattern(Type,Step-1) : FVector2D::ZeroVector;
        Lean=Point.X;
        FVector2D Offset=Point*(Spread-RandomRadius);
        if(RandomRadius>0.)
        {
            const double Phase=Movement.FRand()*UE_TWO_PI;
            Offset+=FVector2D(FMath::Cos(Phase),FMath::Sin(Phase))*(RandomRadius*FMath::Sqrt(Movement.FRand()));
        }
        return Offset;
    }
};
