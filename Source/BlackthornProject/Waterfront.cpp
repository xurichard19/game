#include "Explorer.h"
#include "RiverWake.h"
#include "Survey.h"

bool AWalker::InWater() const { return Wave && Wave->IsWading(); }

void AWalker::ClearWater()
{
    Spray=0.f;
    if(Wave) Wave->Reset();
}

void AWalker::UpdateRiver(float Dt,int32 Rain)
{
    if(!Wave) return;
    const float Splash=Wave->Tick(*this,Dt,Rain);
    if(Splash>0.f)
    {
        ++WetFootfalls;
        Spray=FMath::Max(Spray,Splash);
    }
    const FVector P=GetActorLocation()*.01;
    const double Bank=FMath::Max(0.,Survey::RiverDistance(P.X,P.Y));
    const double Above=P.Z-Survey::Water(P.X);
    const float Near=float(1.-Survey::Fade(1.,52.,FMath::Sqrt(Bank*Bank+Above*Above)));
    Current=FMath::FInterpTo(Current,.138f*Near*Near,Dt,3.1f);
}
