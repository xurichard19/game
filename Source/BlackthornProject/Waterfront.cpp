#include "Explorer.h"
#include "RiverWake.h"
#include "Survey.h"

bool AWalker::InWater() const { return Wave && Wave->IsWading(); }

void AWalker::StirPool(FVector Point,FVector Velocity)
{
    if(Wave) Wave->PoolFootfall(Point,Velocity,GetWorld()->GetTimeSeconds());
}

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
    // The falling water carries further up the walls than a quiet bank.
    const FVector Pool(Survey::Falls::Plunge,Survey::Falls::Axis(Survey::Falls::LowerLip),Survey::Water(Survey::Falls::Plunge));
    const float Torrent=P.X>296. ? float(Survey::Fade(195.,25.,FVector::Distance(P,Pool))) : 0.f;
    Current=FMath::FInterpTo(Current,.138f*Near*Near+.37f*Torrent*Torrent,Dt,3.1f);
}
