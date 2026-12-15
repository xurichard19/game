#pragma once

#include "CoreMinimal.h"

namespace Roam
{
    enum class EOverlay : uint8 { None, Map, Settings };
    enum class ESky : uint8 { Sunrise, Night, Overcast };
    enum class EItem : int32 { Sensitivity, Speed, Lighting, Weather, Resume, Reset, Quit, Count, None };

    struct FSlider
    {
        int32 Min, Max, Step, Value;

        float Fraction() const { return float(Value - Min) / float(Max - Min); }
        void Set(int32 NewValue) { Value = FMath::Clamp(NewValue, Min, Max); }
        void Drag(float T) { Set(Min + Step * FMath::RoundToInt(FMath::Clamp(T, 0.f, 1.f) * (Max - Min) / Step)); }
    };

    struct FControls
    {
        FSlider Sensitivity{10, 300, 5, 100};  // Percentage of the default 0.09 degrees per count.
        FSlider Speed{200, 800, 10, 500};      // Centimetres per second.
        ESky Sky = ESky::Sunrise;
        int32 Rain = 0;
        float DegreesPerCount() const { return Sensitivity.Value * .0009f; }
        float Pace(bool bSprinting) const { return Speed.Value * (bSprinting ? 2.f : 1.f); }
    };

    // Both drawing and hit testing use this same layout in viewport pixels.
    struct FPanel
    {
        static constexpr float Width = 490, Height = 505;
        static constexpr float Inset = 39, Rail = Width - Inset * 2;
        static constexpr float Segment = 96, SwitchLeft = Width - Inset - Segment * 3;
        static constexpr float SwitchTop = 266, SwitchHeight = 40;
        static constexpr float WeatherTop = 325, WeatherSegment = 96, WeatherLeft = Width - Inset - WeatherSegment * 3;
        static constexpr float ButtonsTop = 395, ButtonsHeight = 44;
        static constexpr float Gap = 12, ButtonWidth = (Rail - Gap * 2) / 3;
        const float Scale, Left, Top;

        FPanel(float W, float H)
            : Scale(FMath::Min(3.5f, FMath::Min(W / 660.f, H / 674.f))),
              Left(W >= H * 1.6f ? W * .055f : (W - Width * Scale) * .5f),
              Top((H - Height * Scale) * .5f) {}

        static float TrackY(EItem Item) { return Item == EItem::Sensitivity ? 123.f : 200.f; }
        static float ButtonX(EItem Item)
        {
            return Inset + (ButtonWidth + Gap) * (int32(Item) - int32(EItem::Resume));
        }
        EItem Hit(float X, float Y) const
        {
            if (X < Inset - 10 || X > Width - Inset + 10) return EItem::None;
            for (EItem Row : { EItem::Sensitivity, EItem::Speed })
                if (Y >= TrackY(Row) - 42 && Y <= TrackY(Row) + 18) return Row;
            if (Y >= SwitchTop && Y <= SwitchTop + SwitchHeight && X >= SwitchLeft && X <= Width - Inset)
                return EItem::Lighting;
            if (Y >= WeatherTop && Y <= WeatherTop + SwitchHeight && X >= WeatherLeft && X <= Width - Inset)
                return EItem::Weather;
            if (Y >= ButtonsTop && Y <= ButtonsTop + ButtonsHeight)
                for (EItem Row : { EItem::Resume, EItem::Reset, EItem::Quit })
                    if (X >= ButtonX(Row) && X <= ButtonX(Row) + ButtonWidth) return Row;
            return EItem::None;
        }
    };
}
