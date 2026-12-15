#pragma once
#include "CoreMinimal.h"

// A camera-space disc, in units of projected radius at unit depth. Both
// the HUD and the surface query use this same state, independent of the
// motion of the first-person meshes.
struct FWyndAccuracy
{
    float Motion=0.f,Burst=0.f,Quiet=1.f;
    bool Low=false;
    FRandomStream Pattern{31983};

    void Advance(float Dt,float Speed,bool Airborne,bool Crouching)
    {
        Low=Crouching && !Airborne;
        const float Run=FMath::SmoothStep(.08f,2.65f,Speed);
        const float Moving=Airborne?.142f:.091f*Run+.025f*FMath::SmoothStep(2.65f,5.f,Speed);
        // Movement spreads the reticle immediately. Give it a short visible
        // settle on stopping, with no residual error after it closes.
        Motion=FMath::Max(Moving,Motion-Dt*1.05f);
        Quiet+=Dt;
    }

    float Bloom() const
    {
        return Burst*(1.f-FMath::SmoothStep(.12f,.38f+.11f*Burst,Quiet));
    }

    float Radius() const
    {
        return Motion+Bloom()*(Low?.024f:.036f);
    }

    FVector2D Sample()
    {
        const double Spread=Radius();
        const float Chain=Bloom();
        Burst=FMath::Min(1.f,Chain+.32f);
        Quiet=0.f;
        if(Spread==0.) return FVector2D::ZeroVector;
        // Sample area uniformly. A sustained string drifts upwards within
        // the disc, with the lateral variation driven by its own stream.
        const double Phase=Pattern.FRand()*UE_TWO_PI;
        const double Lift=.32*Chain;
        const double RadiusFraction=(1.-Lift)*FMath::Sqrt(Pattern.FRand());
        return Spread*FVector2D(RadiusFraction*FMath::Cos(Phase),Lift+RadiusFraction*FMath::Sin(Phase));
    }
};
