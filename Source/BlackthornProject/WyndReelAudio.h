#pragma once

#include "CoreTypes.h"

class UWorld;

namespace Wynd::ReelAudio
{
    void Start(UWorld* World,float Seconds);
    void Stop(UWorld* World,const TCHAR* Name);
}
