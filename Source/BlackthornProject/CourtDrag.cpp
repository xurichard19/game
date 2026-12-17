#include "CourtWatch.h"
#include "Components/AudioComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/App.h"
#include "RHITypes.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundWaveProcedural.h"
#include <atomic>

namespace
{
    constexpr int32 ScrapeRate=48000;

    // A damped mode of the wood or metal. No continuous tone when the
    // contact stops exciting the material.
    struct FModeBand
    {
        float A,B,G,U=0.f,V=0.f;
        FModeBand(float Hz,float Q)
        {
            const float W=UE_TWO_PI*Hz/ScrapeRate;
            const float Alpha=FMath::Sin(W)/(2.f*Q);
            A=2.f*FMath::Cos(W)/(1.f+Alpha);
            B=(1.f-Alpha)/(1.f+Alpha);
            G=Alpha/(1.f+Alpha);
        }
        float Filter(float X)
        {
            const float Y=G*X+U;
            U=A*Y+V;
            V=-G*X-B*Y;
            return Y;
        }
    };
}

// The mixer owns the filter histories. Only the speed and seam impulses
// cross from the game thread, never the actor or its bone transforms.
struct FCourtScrape
{
    std::atomic<float> Speed{0.f},Seam{0.f};
    std::atomic<int32> Rendered{0};
    FRandomStream Grain{397107};
    FModeBand Board{156.f,3.6f},Box{407.f,4.8f},Burr{951.f,7.f};
    FModeBand Bright{2392.f,19.f},Ring{3737.f,36.f};
    float Motion=0.f,UntilKnot=0.f,Bite=0.f,Tap=0.f,Soft=0.f;

    void Render(USoundWaveProcedural* Stream,int32 Count)
    {
        const float Target=Speed.load();
        Tap+=Seam.exchange(0.f);
        TArray<int16,TInlineAllocator<1024>> PCM;
        PCM.SetNumUninitialized(Count);
        for(int16& Sample:PCM)
        {
            Motion+=(Target-Motion)*(Target>Motion?.0024f:.0011f);
            // Grains pass under the corner by distance, not by frame.
            // The larger, lower knocks occur at the actual plank joints.
            UntilKnot-=Motion/ScrapeRate;
            if(UntilKnot<=0.f)
            {
                UntilKnot=Grain.FRandRange(.09f,1.36f);
                Bite=Grain.FRandRange(.19f,1.31f);
            }
            const float Noise=Grain.FRandRange(-1.f,1.f);
            const float Pace=FMath::Min(1.f,Motion/194.f);
            Soft+=(Noise-Soft)*(.17f+.38f*Pace);
            const float Rub=FMath::Sqrt(Pace)*(.48f+Bite);
            const float Wood=Soft*(Rub+2.32f*Tap);
            const float Iron=Noise*(Rub*(.47f+.66f*Pace)+.88f*Tap);
            const float Mix=2.43f*Board.Filter(Wood)+1.41f*Box.Filter(Wood)
                +.89f*Burr.Filter(Wood)+.72f*Bright.Filter(Iron)
                +.47f*Ring.Filter(Iron)+.094f*Wood+.022f*Iron;
            Sample=int16(27500.f*Mix/(1.f+FMath::Abs(Mix)));
            Bite*=.994f;
            Tap*=.9965f;
        }
        Stream->QueueAudio(reinterpret_cast<const uint8*>(PCM.GetData()),Count*sizeof(int16));
        Rendered.fetch_add(Count);
    }
};

void UCourtWatch::StopScrape()
{
    if(!Rasp) return;
    Rasp->Speed.store(0.f);
    Scrape->Stop();
    Scrape->SetSound(nullptr);
    Rasp.Reset();
}

void UCourtWatch::ContactEffects(const FVector& Point,const FVector& Listener,double Dt)
{
    const FVector Previous=HasPoint?LastPoint:Point;
    LastPoint=Point;
    HasPoint=true;
    const float Speed=float(FVector::Dist2D(Point,Previous)/FMath::Max(.001,Dt));
    // Reject breathing, teleports and any pose that leaves the boards.
    const bool Sliding=Speed>8.f && Speed<500.f && FMath::Abs(Point.Z)<.2 && FMath::Abs(Previous.Z)<.2;
    if(Sliding && FApp::CanEverRender())
        ScoreDeck(FVector2D(Previous),FVector2D(Point),FMath::SmoothStep(8.f,104.f,Speed));

    if(!GetWorld()->AllowAudioPlayback() || FMath::Abs(Listener.Z)>450. ||
       FVector::DistSquared(Listener,Point)>FMath::Square(1050.))
    {
        StopScrape();
        return;
    }
    Quiet=Sliding?0.:Quiet+Dt;
    if(Quiet>.28) { StopScrape(); return; }
    if(!Rasp && !Sliding) return;
    if(!Scrape)
    {
        Scrape=NewObject<UAudioComponent>(GetOwner());
        Scrape->SetAutoActivate(false);
        Scrape->SetVolumeMultiplier(1.78f);
        Scrape->bStopWhenOwnerDestroyed=true;
        Scrape->SetupAttachment(Body);
        Scrape->bAllowSpatialization=true;
        Scrape->SetOverrideAttenuation(true);
        FSoundAttenuationSettings Falloff;
        Falloff.bSpatialize=true;
        Falloff.bAttenuate=true;
        Falloff.DistanceAlgorithm=EAttenuationDistanceModel::NaturalSound;
        Falloff.AttenuationShapeExtents=FVector(120.,0.,0.);
        Falloff.FalloffDistance=930.f;
        Falloff.dBAttenuationAtMax=-26.f;
        Falloff.bAttenuateWithLPF=true;
        Falloff.LPFRadiusMin=235.f;
        Falloff.LPFRadiusMax=940.f;
        Falloff.LPFFrequencyAtMin=15000.f;
        Falloff.LPFFrequencyAtMax=1700.f;
        Scrape->SetAttenuationOverrides(Falloff);
        Scrape->RegisterComponent();
    }
    Scrape->SetRelativeLocation(Point/Stature);
    if(!Rasp)
    {
        Rasp=MakeShared<FCourtScrape,ESPMode::ThreadSafe>();
        auto* Wave=NewObject<USoundWaveProcedural>(Scrape);
        Wave->SetSampleRate(ScrapeRate);
        Wave->NumChannels=1;
        Wave->Duration=INDEFINITELY_LOOPING_DURATION;
        Wave->bLooping=false;
        Wave->OnSoundWaveProceduralUnderflow.BindLambda([Tone=Rasp](USoundWaveProcedural* Stream,int32 Count)
        {
            Tone->Render(Stream,Count);
        });
        Scrape->SetSound(Wave);
    }
    Rasp->Speed.store(Sliding?Speed:0.f);
    // ValeYardCourt.stage has 22 boards across 4.92 m, with the watchman
    // standing 62 cm to the left of centre. All inputs are local cm.
    auto Board=[](double X){ return FMath::FloorToInt((X+184.)*22./492.); };
    const bool JointHit=Sliding && Board(Previous.X)!=Board(Point.X);
    if(JointHit) Rasp->Seam.store(FMath::Min(.92f,Speed/172.f));
    if(!Scrape->IsPlaying()) Scrape->Play();
    if(Review && (JointHit || int(Time*10.)!=int((Time-Dt)*10.)))
        UE_LOG(LogTemp,Display,TEXT("KEEP_SCRAPE time=%.2f speed=%.2f seam=%d samples=%d"),
            Time,Speed,int(JointHit),Rasp->Rendered.load());
}

void UCourtWatch::ScoreDeck(FVector2D A,FVector2D B,float Strength)
{
    // A single, fixed-size 2.56 m patch. Upload just the bounding box of
    // each new score. Repeated strokes can deepen it but never add geometry.
    constexpr int32 Side=1024;
    if(!Wear)
    {
        Marks.SetNumZeroed(Side*Side);
        Wear=UTexture2D::CreateTransient(Side,Side,PF_G8,NAME_None,
            TConstArrayView64<uint8>(Marks.GetData(),Marks.Num()));
        if(!Wear) return;
        Wear->SRGB=false;
        Wear->NeverStream=true;
        Wear->UpdateResource();
        Floor->SetTextureParameterValue(TEXT("DragWear"),Wear);
    }
    if(!Wear->GetResource()) return;
    const FVector2D Centre((Side-1)*.5,(Side-1)*.5);
    A=A*4.+Centre;
    B=B*4.+Centre;
    const int32 X0=FMath::Max(0,FMath::FloorToInt(FMath::Min(A.X,B.X))-3);
    const int32 Y0=FMath::Max(0,FMath::FloorToInt(FMath::Min(A.Y,B.Y))-3);
    const int32 X1=FMath::Min(Side-1,FMath::CeilToInt(FMath::Max(A.X,B.X))+3);
    const int32 Y1=FMath::Min(Side-1,FMath::CeilToInt(FMath::Max(A.Y,B.Y))+3);
    if(X1<X0 || Y1<Y0) return;
    const int32 W=X1-X0+1,H=Y1-Y0+1;
    const FVector2D Line=B-A;
    const double Length2=FMath::Max(1.e-8,Line.SizeSquared());
    bool Changed=false;
    for(int32 Y=Y0;Y<=Y1;++Y)
    for(int32 X=X0;X<=X1;++X)
    {
        const FVector2D Offset=FVector2D(X,Y)-A;
        const double T=FMath::Clamp(FVector2D::DotProduct(Offset,Line)/Length2,0.,1.);
        const double D2=(Offset-Line*T).SizeSquared();
        const uint8 Value=uint8((56.+122.*Strength)*(1.-FMath::SmoothStep(.09,4.4,D2)));
        uint8& Pixel=Marks[Y*Side+X];
        if(Value>Pixel) { Pixel=Value; Changed=true; }
    }
    if(!Changed) return;
    struct FPatch { FUpdateTextureRegion2D Region; TArray<uint8> Bytes; };
    auto Patch=MakeShared<FPatch,ESPMode::ThreadSafe>();
    Patch->Region=FUpdateTextureRegion2D(X0,Y0,0,0,W,H);
    Patch->Bytes.SetNumUninitialized(W*H);
    for(int32 Row=0;Row<H;++Row)
        FMemory::Memcpy(Patch->Bytes.GetData()+Row*W,Marks.GetData()+(Y0+Row)*Side+X0,W);
    // Retain the snapshot through the render thread's deferred copy.
    Wear->UpdateTextureRegions(0,1,&Patch->Region,W,1,Patch->Bytes.GetData(),
        [Patch](uint8*,const FUpdateTextureRegion2D*){});
}
