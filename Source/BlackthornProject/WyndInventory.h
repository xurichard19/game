#pragma once
#include "CoreMinimal.h"

// Wheel and slot order, starting with the two alternatives for slot 1.
namespace Wynd
{
    enum class EItem : uint8 { Rifle, Compact, Pistol, Knife, Count };
    struct FItemStyle
    {
        const TCHAR* Label;
        const TCHAR* Prompt;
        int32 Capacity;
        float Pace,Interval,ReloadSeconds,SpreadScale;
    };
    inline constexpr FItemStyle Styles[]={
        {TEXT("1   AR"),    TEXT("Take suppressed AR"),    30,.82f,.113f,2.12f,1.f},
        {TEXT("1   SMG"),   TEXT("Take suppressed SMG"),   24,.92f,.084f,1.82f,1.15f},
        {TEXT("2   Pistol"),TEXT("Take suppressed pistol"),12,.96f,.160f,1.55f,1.08f},
        {TEXT("3   Knife"), TEXT("Take knife"),             0,1.f,0.f,0.f,1.f}
    };
    inline constexpr int32 ItemCount=int32(EItem::Count);
    static_assert(UE_ARRAY_COUNT(Styles)==ItemCount);
    inline constexpr bool Primary(EItem Type) { return Type==EItem::Rifle || Type==EItem::Compact; }
    inline constexpr EItem OtherPrimary(EItem Type) { return Type==EItem::Rifle?EItem::Compact:EItem::Rifle; }
    inline constexpr EItem RackType(int32 Slot)
    {
        return Slot<4?EItem::Pistol:Slot<10?EItem::Knife:Slot<13?EItem::Compact:EItem::Rifle;
    }
}
