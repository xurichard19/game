#pragma once
#include "CoreMinimal.h"

// The hoof strikes share the 24 kHz wind mixer. A second strike can
// sound before the first dies away, especially in the gallop.
struct FHoofSounds
{
    enum class EGround : uint8 { Paving,Bridge,Track,Turf,Water,Timber,Count };
    bool Load();
    static EGround Surface(FVector Point,bool Wet,bool Wood);
    void Strike(EGround Ground,float Strength,bool Front);
    float Next();
private:
    static constexpr int32 Takes=6,Length=5760;
    TArray<int16> Bank;
    struct FVoice
    {
        int32 Offset=0;
        float At=Length,Gain=0.f,Pitch=1.f;
    } Voices[4];
    int32 Cursor=0,Take=0;
    FRandomStream Variation{87083};
};
