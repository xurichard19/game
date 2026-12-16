#pragma once

#include "CoreMinimal.h"
#include "WyndInventory.h"

class AGroundsMode;

namespace Wynd
{
    // One stereo reflection per space, in inventory order. Both the stream
    // request on approach and the equipped item use this same bank.
    inline constexpr const TCHAR* EchoCues[]={
        TEXT("EchoRifleArmory"),TEXT("EchoRifleHome"),TEXT("EchoRifleStreet"),TEXT("EchoRifleCountry"),
        TEXT("EchoCompactArmory"),TEXT("EchoCompactHome"),TEXT("EchoCompactStreet"),TEXT("EchoCompactCountry"),
        TEXT("EchoShotArmory"),TEXT("EchoShotHome"),TEXT("EchoShotStreet"),TEXT("EchoShotCountry")
    };
}

struct FWyndAcoustics
{
    float Armory=0.f,Home=0.f,Street=0.f,Country=1.f;
    static FWyndAcoustics At(const AGroundsMode& Mode,FVector ListenerMetres);
    void Approach(const FWyndAcoustics& Target,float Dt);
};
