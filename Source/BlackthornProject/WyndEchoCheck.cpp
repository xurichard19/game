#include "Explorer.h"
#include "GroundsMode.h"
#include "WyndReelAudio.h"
#include "WyndSidearm.h"
#include "Audio.h"
#include "Engine/World.h"
#include "HAL/FileManager.h"
#include "Misc/App.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

namespace Wynd::EchoCheck
{
    // Times in 60 Hz recording frames, excluding the approach and pickup.
    constexpr int Taps[]={30,360,690,930};
    constexpr int BurstDelay=90, End=19*60;
    constexpr const TCHAR* Names[]={TEXT("armory"),TEXT("street"),TEXT("inn"),TEXT("country")};
    static FString Output() { return FPaths::ProjectSavedDir()/TEXT("BouncedWavFiles/Echo.wav"); }

    static bool CheckMix(FDateTime Previous)
    {
        // A stale bounce or the quiet background alone must not pass the test.
        const FString Path=Output();
        TArray<uint8> Bytes;
        FWaveModInfo Wave;
        if(IFileManager::Get().GetTimeStamp(*Path)==Previous ||
           !FFileHelper::LoadFileToArray(Bytes,*Path) || !Wave.ReadWaveInfo(Bytes.GetData(),Bytes.Num()) ||
           *Wave.pBitsPerSample!=16 || *Wave.pSamplesPerSec!=48000 || *Wave.pChannels!=2) return false;
        constexpr int PerFrame=48000*2/60;
        const int Frames=int(Wave.SampleDataSize/sizeof(int16))/PerFrame;
        if(FMath::Abs(Frames-End)>1) return false;
        const auto* Samples=reinterpret_cast<const int16*>(Wave.SampleDataStart);
        int Audible=0,Returns=0;
        for(int Tap:Taps)
        {
            for(int At:{Tap,Tap+BurstDelay})
            {
                int Peak=0;
                for(int I=At*PerFrame;I<(At+18)*PerFrame;++I)
                    Peak=FMath::Max(Peak,FMath::Abs(int(Samples[I])));
                if(Peak>1000) ++Audible;
            }
            // Subtract the centred direct sound and check for stereo energy
            // after the attack. The countryside return starts much later.
            double Energy=0.;
            const int Start=(Tap+10)*PerFrame,Stop=(Tap+16)*PerFrame;
            for(int I=Start;I<Stop;I+=2)
                Energy+=FMath::Square(double(Samples[I])-Samples[I+1]);
            if(Energy>16.*16.*(Stop-Start)/2) ++Returns;
        }
        UE_LOG(LogTemp,Display,TEXT("WYND_ECHO_WAV %s seconds=%.2f audible=%d/8 stereo=%d/4"),
               *Path,Frames/60.,Audible,Returns);
        return Audible==8 && Returns==4;
    }
}

void ARoamController::InspectEcho(const FWyndDoor& Door,int Tick)
{
    using namespace Wynd::EchoCheck;
    const int F=Tick-240;
    const auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>();
    const auto* Inn=Mode->WyndHomes().FindByPredicate([](const FWyndDoor& D){return D.Home==EWyndHome::Inn;});
    const auto* Walker=CastChecked<AWalker>(GetPawn());
    const auto* Item=Walker->HeldItem();
    static bool Passed;
    static int ExitBlend,EntryBlend;
    static FDateTime Previous;
    auto Check=[&](bool OK,const TCHAR* Label)
    {
        if(!OK) UE_LOG(LogTemp,Warning,TEXT("WYND_ECHO_FAIL %s frame=%d"),Label,F);
        Passed&=OK;
    };
    auto Button=[&](int At,const FKey& Key,int Hold=2)
    {
        if(F==At) Press(Key,true);
        if(F==At+Hold) Press(Key,false);
    };
    auto Porch=[&](const FWyndDoor& D)
    {
        Check(FinishTravel((D.Sill+D.Out*1.92+FVector::UpVector*.99)*Survey::WorldScale,D.View(-7.,0.)),TEXT("porch"));
    };
    if(!Tick)
    {
        Passed=true;
        ExitBlend=EntryBlend=0;
        Check(FApp::UseFixedTimeStep() && FMath::IsNearlyEqual(FApp::GetFixedDeltaTime(),1./60.,.00001),TEXT("60 Hz"));
        SetLighting(false);
        Porch(Door);
    }
    Button(-204,EKeys::E);
    Button(-166,EKeys::W,52);
    if(F==-96)
    {
        Check(Room()==EOrraRoom::Wynd && Mode->OccupiedHome()==&Door,TEXT("enter armory"));
        Check(FinishTravel(Door.Inside(3.28,-.65,.935)*Survey::WorldScale,Door.View(-5.6,27.8),true),TEXT("rack"));
    }
    if(F==-80) Check(PickupSlot()==11,TEXT("compact bracket"));
    Button(-80,EKeys::E);
    if(F<0) return;
    if(!Inn || !Item)
    {
        UE_LOG(LogTemp,Error,TEXT("WYND_ECHO FAIL missing inn or primary"));
        FPlatformMisc::RequestExit(false);
        return;
    }
    if(!F)
    {
        Previous=IFileManager::Get().GetTimeStamp(*Output());
        SetControlRotation(Door.View(-8.,60.));
        Wynd::ReelAudio::Start(GetWorld(),End/60.f+1.f);
    }

    // Let each burst decay for more than 1.3 s before moving the listener.
    if(F==219) Check(FinishTravel(Door.Inside(1.33,Door.Jamb(),.935)*Survey::WorldScale,Door.View(-8.,180.),true),TEXT("exit"));
    constexpr int Exit=234,Enter=564;
    Button(Exit,EKeys::W,86);
    if(F==Exit+60) Check(Room()==EOrraRoom::Outside,TEXT("walk into street"));
    if(F==549) Porch(*Inn);
    Button(Enter,EKeys::E);
    if(F==Enter+2) Check(Room()==EOrraRoom::Outside && Mode->OccupiedHome()==Inn,TEXT("open inn from street"));
    Button(Enter+38,EKeys::W,52);
    if(F==Enter+98) Check(Room()==EOrraRoom::Wynd && Mode->OccupiedHome()==Inn,TEXT("walk into inn"));
    if(F==879) Check(Travel(Survey::ToUV(-353.,251.)),TEXT("East Fields"));

    const auto& Mix=Item->Acoustics();
    Check(FMath::IsNearlyEqual(Mix.Armory+Mix.Street+Mix.Home+Mix.Country,1.f,.001f),TEXT("mix sum"));
    // The listener stays in the old space until physically crossing each sill.
    if(F>Exit && F<Exit+86 && Room()==EOrraRoom::Outside && Mix.Street>.2f && Mix.Armory>.2f) ++ExitBlend;
    if(F>Enter && F<Enter+108 && Room()==EOrraRoom::Wynd && Mix.Street>.2f && Mix.Home>.2f) ++EntryBlend;
    for(int Zone=0;Zone<UE_ARRAY_COUNT(Taps);++Zone)
    {
        const int At=Taps[Zone];
        if(F==At || F==At+BurstDelay)
        {
            const float Weights[]={Mix.Armory,Mix.Street,Mix.Home,Mix.Country};
            const FWyndDoor* Expected=Zone==0?&Door:Zone==2?Inn:nullptr;
            Check(Mode->OccupiedHome()==Expected &&
                  Room()==(Expected?EOrraRoom::Wynd:EOrraRoom::Outside) && Weights[Zone]>.98f,Names[Zone]);
            Check(Item->Ready() && Item->Selected()==Wynd::EItem::Compact && Item->EchoesReady(),TEXT("ready"));
            UE_LOG(LogTemp,Display,TEXT("WYND_ECHO_CUE %.2fs %s %s weight=%.3f left=%d"),
                F/60.,Names[Zone],F==At?TEXT("tap"):TEXT("burst"),Weights[Zone],Item->Remaining());
        }
        Button(At,EKeys::LeftMouseButton);
        Button(At+BurstDelay,EKeys::LeftMouseButton,16);
        if(F==At+18 || F==At+BurstDelay+24)
        {
            const int Count=4*Zone+(F==At+18?1:4);
            Check(Item->LastShot().Index==uint32(Count) && Item->Remaining()==24-Count,TEXT("cue and inventory count"));
        }
    }
    if(F==End) Wynd::ReelAudio::Stop(GetWorld(),TEXT("Echo"));
    if(F==End+36)
    {
        UE_LOG(LogTemp,Display,TEXT("WYND_ECHO_DOORS mixed frames exit=%d entry=%d"),ExitBlend,EntryBlend);
        Check(ExitBlend>=3 && EntryBlend>=3,TEXT("doorway audio crossfades"));
        Check(CheckMix(Previous),TEXT("fresh full recording"));
        UE_LOG(LogTemp,Display,TEXT("WYND_ECHO %s"),Passed?TEXT("PASS"):TEXT("FAIL"));
        FPlatformMisc::RequestExit(false);
    }
}
