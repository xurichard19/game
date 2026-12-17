#include "HoofSounds.h"
#include "Survey.h"
#include "Audio.h"
#include "Misc/FileHelper.h"

FHoofSounds::EGround FHoofSounds::Surface(FVector P,bool Wet,bool Wood)
{
    if(Wet) return EGround::Water;
    if(Wood) return EGround::Timber;
    if(Survey::OnBridge(P.X,P.Y)) return EGround::Bridge;
    if(Survey::Court(P.X,P.Y)) return EGround::Paving;
    if(Survey::RoadDistance(P.X,P.Y)>.45) return EGround::Turf;
    // Use the nearest surveyed grade so a dirt track beneath an elevated
    // walk does not inherit the sound of the stone overhead.
    double Nearest=1.e6;
    EGround Found=EGround::Turf;
    for(const auto& Road:Survey::Streets())
    {
        const FVector Delta=P-FMath::ClosestPointOnSegment(P,Road.A,Road.B);
        if(FMath::Abs(Delta.Z)>1.25 || Delta.Size2D()>Road.Half+.35) continue;
        const double Dist=Delta.SizeSquared();
        if(Dist<Nearest)
        {
            Nearest=Dist;
            Found=Survey::HasPaving(Road)?EGround::Paving:EGround::Track;
        }
    }
    return Found;
}

// Read once, before the first ride. The bank contains short mono takes
// from Tools/BayHooves.py. Mixing them in the walker's existing stream
// avoids creating sound components or opening files at each footfall.
bool FHoofSounds::Load()
{
    TArray<uint8> Bytes;
    FWaveModInfo Wave;
    constexpr int32 Count=int32(EGround::Count)*Takes*Length;
    const FString File=FPaths::ProjectDir()/TEXT("docs/design/characters/BayHooves.wav");
    if(!FFileHelper::LoadFileToArray(Bytes,*File) || !Wave.ReadWaveInfo(Bytes.GetData(),Bytes.Num()) ||
       *Wave.pBitsPerSample!=16 || *Wave.pSamplesPerSec!=24000 || *Wave.pChannels!=1 ||
       Wave.SampleDataSize!=Count*sizeof(int16)) return false;
    Bank.SetNumUninitialized(Count);
    FMemory::Memcpy(Bank.GetData(),Wave.SampleDataStart,Wave.SampleDataSize);
    return true;
}

void FHoofSounds::Strike(EGround Ground,float Strength,bool Front)
{
    if(Bank.IsEmpty()) return;
    auto& Voice=Voices[Cursor];
    Cursor=(Cursor+1)%UE_ARRAY_COUNT(Voices);
    Take=(Take+Variation.RandRange(1,Takes-1))%Takes;
    Voice.Offset=(int32(Ground)*Takes+Take)*Length;
    Voice.At=0.f;
    Voice.Gain=Strength*Variation.FRandRange(.89f,1.01f)/32768.f;
    Voice.Pitch=(Front?1.03f:.94f)*Variation.FRandRange(.95f,1.05f);
}

float FHoofSounds::Next()
{
    float Out=0.f;
    for(auto& Voice:Voices)
    {
        if(Voice.At>=Length-1) continue;
        const int32 I=int32(Voice.At);
        const auto* Sample=Bank.GetData()+Voice.Offset+I;
        Out+=Voice.Gain*FMath::Lerp(float(Sample[0]),float(Sample[1]),Voice.At-I);
        Voice.At+=Voice.Pitch;
    }
    return Out;
}
