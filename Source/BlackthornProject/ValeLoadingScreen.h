#pragma once

#include "CoreMinimal.h"

class SWidget;
class UGameViewportClient;

// Owns the opening screen for the duration of StartPlay, including possession.
class FValeLoadingScreen final : FNoncopyable
{
public:
    explicit FValeLoadingScreen(UWorld& World);
    ~FValeLoadingScreen();

private:
    bool bPlaying = false;
    TWeakObjectPtr<UGameViewportClient> Viewport;
    TSharedPtr<SWidget> Overlay;
};
