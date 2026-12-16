#include "WyndAcoustics.h"
#include "WyndSidearm.h"
#include "Explorer.h"
#include "GroundsMode.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "Sound/SoundConcurrency.h"

FWyndAcoustics FWyndAcoustics::At(const AGroundsMode& Mode,FVector ListenerMetres)
{
    // The interiors share their street coordinates with the exterior.
    if(Mode.GetRoom()!=EOrraRoom::Outside)
    {
        const auto* Door=Mode.OccupiedHome();
        if(Door && Door->Home==EWyndHome::Armory) return {1.f,0.f,0.f,0.f};
        return {0.f,1.f,0.f,0.f};
    }

    // Follow the row of houses as it bends uphill. The two ends of the
    // lane open gradually into the valley instead of switching at a line.
    double NearestSquared=19.*19.;
    for(const auto& Door:Mode.WyndHomes())
        NearestSquared=FMath::Min(NearestSquared,FVector::DistSquared2D(ListenerMetres,Door.Sill));
    const float Open=Survey::Fade(10.,19.,FMath::Sqrt(NearestSquared));
    return {0.f,0.f,1.f-Open,Open};
}

void FWyndAcoustics::Approach(const FWyndAcoustics& Target,float Dt)
{
    const float Blend=1.f-FMath::Exp(-Dt/.16f);
    Armory=FMath::Lerp(Armory,Target.Armory,Blend);
    Home=FMath::Lerp(Home,Target.Home,Blend);
    Street=FMath::Lerp(Street,Target.Street,Blend);
    Country=FMath::Lerp(Country,Target.Country,Blend);
}

bool UWyndSidearm::EchoesReady() const
{
    return Echoes.Num()==UE_ARRAY_COUNT(Wynd::EchoCues) &&
        !Echoes.ContainsByPredicate([](const auto& Sound){return !IsValid(Sound.Get());});
}

void UWyndSidearm::PlayEcho(float Gain,float Pitch,float Chain)
{
    const float Weights[]={Space.Armory,Space.Home,Space.Street,Space.Country};
    constexpr int32 Count=UE_ARRAY_COUNT(Weights);
    static_assert(UE_ARRAY_COUNT(Wynd::EchoCues)==Count*int32(Wynd::EItem::Knife));
    // Existing returns decay in the space they came from. Only the new
    // reflection is reduced as the burst builds. Keep the dry attack intact.
    const float Level=Gain*FMath::InvSqrt(1.f+3.f*Chain);
    for(int32 I=0;I<Count;++I)
    {
        if(Weights[I]<.008f) continue;
        if(auto* Return=Echoes[int32(Current)*Count+I].Get())
            UGameplayStatics::PlaySound2D(Walker,Return,Level*FMath::Sqrt(Weights[I]),Pitch,0.f,EchoLimit,Walker);
    }
}
