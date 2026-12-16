#include "WyndReelAudio.h"
#include "AudioDeviceHandle.h"
#include "AudioMixerBlueprintLibrary.h"
#include "AudioMixerDevice.h"
#include "AudioMixerPlatformNonRealtime.h"
#include "Engine/World.h"
#include "Misc/CoreDelegates.h"

namespace Wynd::ReelAudio
{
    // UE's offline renderer remembers the 30 Hz device startup step. For the
    // 60 Hz reels mix after each frame's cues reach the device, including cuts.
    // At 48 kHz each frame accounts for two 400-sample callbacks.
    static FAudioDeviceHandle Device;
    static Audio::FMixerPlatformNonRealtime* Renderer=nullptr;
    static FDelegateHandle Frame,Cleanup;
    static bool WasManual=false;

    static void Release()
    {
        if(!Renderer) return;
        FCoreDelegates::OnEndFrame.Remove(Frame);
        FWorldDelegates::OnWorldCleanup.Remove(Cleanup);
        Renderer->SetRenderOnRequestOnly(WasManual);
        Renderer=nullptr;
        Device.Reset();
    }

    void Start(UWorld* World,float Seconds)
    {
        Release();
        Device=World->GetAudioDevice();
        auto* Mixer=static_cast<Audio::FMixerDevice*>(Device.GetAudioDevice());
        auto* Platform=Mixer?Mixer->GetAudioMixerPlatform():nullptr;
        if(!Platform || !Platform->IsNonRealtime())
        {
            Device.Reset();
            UE_LOG(LogTemp,Error,TEXT("Wynd reel requires -DeterministicAudio"));
            return;
        }
        Renderer=static_cast<Audio::FMixerPlatformNonRealtime*>(Platform);
        WasManual=Renderer->IsRenderOnRequestOnly();
        Renderer->SetRenderOnRequestOnly(true);
        Frame=FCoreDelegates::OnEndFrame.AddLambda([]{Renderer->RenderAudio(1./60.);});
        Cleanup=FWorldDelegates::OnWorldCleanup.AddLambda([World](UWorld* Closing,bool,bool)
        {
            if(Closing==World) Release();
        });
        UAudioMixerBlueprintLibrary::StartRecordingOutput(World,Seconds);
    }

    void Stop(UWorld* World,const TCHAR* Name)
    {
        if(!Renderer) return;
        UAudioMixerBlueprintLibrary::StopRecordingOutput(World,EAudioRecordingExportType::WavFile,Name,TEXT(""));
        Release();
    }
}
