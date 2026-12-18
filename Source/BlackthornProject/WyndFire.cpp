#include "WyndFire.h"
#include "Survey.h"
#include "Components/AudioComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInterface.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundWaveProcedural.h"

namespace Wynd::Flames
{
    struct FJet
    {
        float X, Y, Z, Height, Radius;
    };

    // Follow the two long billets and the shorter one laid across them
    // in ValeHearth.py. The outer flames have room to rise past the pot.
    constexpr FJet Jets[] = {
        {-.729f,-.351f,.143f,.266f,.056f}, {-.712f,-.277f,.156f,.369f,.063f},
        {-.689f,-.147f,.165f,.213f,.049f}, {-.675f,-.028f,.149f,.182f,.052f},
        {-.663f, .094f,.163f,.294f,.071f}, {-.646f, .167f,.173f,.384f,.065f},
        {-.655f, .266f,.152f,.232f,.052f}, {-.354f,-.309f,.145f,.263f,.052f},
        {-.375f,-.218f,.136f,.343f,.067f}, {-.394f,-.099f,.143f,.208f,.048f},
        {-.427f, .117f,.133f,.317f,.061f}, {-.449f, .259f,.142f,.279f,.056f},
        {-.471f, .336f,.136f,.163f,.039f}, {-.766f, .053f,.256f,.244f,.044f},
        {-.629f,-.038f,.251f,.148f,.051f}, {-.435f,-.159f,.247f,.125f,.046f}
    };
    constexpr int32 JetCount=UE_ARRAY_COUNT(Jets);
    constexpr int32 Wings=6, Stride=1+Wings*2, Rows=17;
    constexpr int32 Cinders=12, SparkRows=4;
    constexpr int32 Count=JetCount*Rows*Stride+Cinders*SparkRows*Stride;

    // The six radial sheets of each plume share a spine. The additive
    // falloff from its hot core to transparent edges works from any angle.
    // Draw everything in one batch. Only the vertices change after ignition.
    void Connect(TArray<int32>& Indices,int32 First,int32 Height)
    {
        for(int32 K=1;K<Height;++K)
        {
            const int32 A=First+(K-1)*Stride, B=A+Stride;
            for(int32 J=0;J<Wings;++J)
            {
                const int32 U=A+1+J*2,V=U+Stride;
                Indices.Append({A,U,B,B,U,V,U,U+1,V,V,U+1,V+1});
            }
        }
    }

    // The kettle's curved underside divides the updraft. Deflect the
    // flame fronts and sparks around the belly rather than through it.
    FVector Lift(FVector P)
    {
        if(P.Z<.32 || P.Z>.82) return P;
        const FVector D(P.X+.538,P.Y+.064,0.);
        const double Radius=.242*Survey::Fade(.32,.52,P.Z)*(1.-Survey::Fade(.7,.82,P.Z));
        const double Push=FMath::Max(0.,Radius-D.Size());
        return P+D.GetSafeNormal()*Push;
    }
}

void Wynd::LightFire(AActor* House,FVector Hearth,double Yaw,UPointLightComponent* Lamp,
                     FVector Scale,float Delay,bool Sound)
{
    if(Sound && House->GetWorld()->AllowAudioPlayback())
    {
        auto* Wave=LoadObject<USoundWave>(nullptr,TEXT("/Game/Audio/WyndFire.WyndFire"));
        if(Wave)
        {
            // Keep the recording on the room actor. Destroying the room on
            // departure also stops this loop, including during map travel.
            auto* Firebed=NewObject<UAudioComponent>(House);
            Firebed->SetAutoActivate(false);
            Firebed->bStopWhenOwnerDestroyed=true;
            Firebed->SetupAttachment(House->GetRootComponent());
            const FVector Coals=FRotator(0.,Yaw,0.).RotateVector(Scale*FVector(-.57,-.04,.24));
            Firebed->SetRelativeLocation((Hearth+Coals)*Survey::WorldScale);
            Firebed->SetSound(Wave);
            Firebed->bAllowSpatialization=true;
            Firebed->SetOverrideAttenuation(true);
            FSoundAttenuationSettings Falloff;
            Falloff.bSpatialize=true;
            Falloff.bAttenuate=true;
            Falloff.DistanceAlgorithm=EAttenuationDistanceModel::NaturalSound;
            Falloff.AttenuationShapeExtents=FVector(1.35,0.,0.)*Survey::WorldScale;
            Falloff.FalloffDistance=6.f*Survey::WorldScale;
            Falloff.dBAttenuationAtMax=-15.f;
            // The sharpest pops recede before the low rush does. Leave a
            // little of the fire audible at the stair head and far wall.
            Falloff.bAttenuateWithLPF=true;
            Falloff.LPFRadiusMin=1.5f*Survey::WorldScale;
            Falloff.LPFRadiusMax=6.5f*Survey::WorldScale;
            Falloff.LPFFrequencyAtMin=16000.f;
            Falloff.LPFFrequencyAtMax=3100.f;
            Firebed->SetAttenuationOverrides(Falloff);
            Firebed->RegisterComponent();
            // GetDuration() is indefinite for a looping wave. Duration
            // retains the actual length of the imported recording.
            FRandomStream Start(House->GetUniqueID());
            Firebed->FadeIn(.18f,.87f,Start.FRand()*FMath::Max(0.f,Wave->Duration-.1f));
        }
        else UE_LOG(LogTemp,Warning,TEXT("WYND_FIRE could not load /Game/Audio/WyndFire.WyndFire"));
    }
    if(!FApp::CanEverRender()) return;
    auto* Flame=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_WyndFlame.M_WyndFlame"));
    if(!Flame)
    {
        UE_LOG(LogTemp,Error,TEXT("BLACKTHORN_MISSING M_WyndFlame"));
        return;
    }
#if WITH_EDITOR
    Flame->EnsureIsComplete();
#endif
    auto* Fire=NewObject<UWyndFire>(House);
    Fire->SetupAttachment(House->GetRootComponent());
    Fire->SetRelativeLocationAndRotation(Hearth*Survey::WorldScale,FRotator(0.,Yaw,0.));
    Fire->SetRelativeScale3D(Scale);
    Fire->SetMaterial(0,Flame);
    Fire->RegisterComponent();
    Fire->Ignite(Lamp,Delay);
}

namespace Wynd
{
    constexpr int32 LatchRate=24000;

    // Excite the iron bar and planked door with short impacts. The hinge
    // slips in uneven bursts as the leaf accelerates, then settles again.
    static TArray<int16> MakeLatch()
    {
        TArray<float> Mix;
        Mix.SetNumZeroed(LatchRate*7/10);
        FRandomStream Grain(92815);
        auto Strike=[&](float Start,float Gain,bool Iron)
        {
            const int32 First=FMath::RoundToInt(Start*LatchRate);
            const int32 End=FMath::Min(Mix.Num(),First+LatchRate/5);
            const float Pitch=Grain.FRandRange(.965f,1.035f);
            float Low=0.f;
            for(int32 I=First;I<End;++I)
            {
                const float T=float(I-First)/LatchRate;
                const float A=T*UE_TWO_PI*Pitch;
                const float Noise=Grain.FRandRange(-1.f,1.f);
                Low+=.17f*(Noise-Low);
                const float Hit=Iron
                    ? (.34f*FMath::Sin(A*892.f)+.29f*FMath::Sin(A*1457.f)+.17f*FMath::Sin(A*3117.f))
                        *FMath::Exp(-46.f*T)+Noise*FMath::Exp(-238.f*T)
                    : (.56f*FMath::Sin(A*89.f)+.28f*FMath::Sin(A*157.f)+.18f*FMath::Sin(A*284.f))
                        *FMath::Exp(-27.f*T)+Low*1.8f*FMath::Exp(-74.f*T);
                Mix[I]+=Gain*Hit;
            }
        };
        // Start on the key press. The latch and close can ring while the
        // player takes the first step on the other side.
        Strike(.002f,.055f,false);
        Strike(.016f,.055f,true);
        Strike(.034f,.19f,true);
        Strike(.037f,.17f,false);
        Strike(.060f,.115f,true);
        Strike(.092f,.059f,true);
        constexpr float Start=.09f, Travel=.29f;
        for(float T=Start;T<Start+Travel;)
        {
            const float Sweep=FMath::Sin(UE_PI*(T-Start)/Travel);
            const float Drag=.7f+.3f*FMath::Sin(33.f*T);
            Strike(T,.062f*Sweep*Drag*Grain.FRandRange(.6f,1.25f),false);
            T+=Grain.FRandRange(.72f,1.31f)/(23.f+77.f*Sweep*Drag);
        }
        // The shaft grates in its socket. Integrate phase so the scratchy,
        // changing pitch continues through each catch in the timber.
        float Phase=0.f,Friction=0.f;
        for(int32 I=int32(LatchRate*Start);I<int32(LatchRate*(Start+Travel));++I)
        {
            const float T=float(I)/LatchRate-Start;
            const float Sweep=FMath::Sin(UE_PI*T/Travel);
            const float Grit=Grain.FRandRange(-1.f,1.f);
            Friction+=.023f*(Grit-Friction);
            const float Pitch=184.f+43.f*Sweep-38.f*T+13.f*FMath::Sin(19.f*T)
                +11.f*FMath::Sin(49.f*T)+105.f*Friction;
            Phase+=UE_TWO_PI*Pitch/LatchRate;
            const float Bite=.51f+.21f*FMath::Sin(27.f*T+1.f)+.19f*FMath::Sin(81.f*T)+1.4f*Friction;
            Mix[I]+=.044f*Sweep*Bite*(.3f*FMath::Sin(.5f*Phase)+.79f*FMath::Sin(Phase)
                +.51f*FMath::Sin(2.01f*Phase)+.39f*FMath::Sin(3.f*Phase)+.28f*FMath::Sin(6.f*Phase)+.28f*Grit);
        }
        Strike(.420f,.32f,false);
        Strike(.431f,.13f,false);
        Strike(.449f,.089f,true);
        Strike(.473f,.046f,true);

        // Short, quiet returns off the nearest wall and the joists.
        TArray<int16> PCM;
        PCM.SetNumUninitialized(Mix.Num());
        for(int32 I=0;I<Mix.Num();++I)
        {
            const float Output=Mix[I]+(I>1104?.15f*Mix[I-347]-.104f*Mix[I-612]+.073f*Mix[I-1104]:0.f);
            PCM[I]=int16(32767.f*FMath::Clamp(Output,-.92f,.92f));
        }
        return PCM;
    }
}

void Wynd::LatchSound(AActor* Walker)
{
    if(!Walker || !Walker->GetWorld()->AllowAudioPlayback()) return;
    // A fresh queue follows the listener across the cut, independent of
    // the outgoing room and of any previous door still ringing down.
    static const TArray<int16> PCM=MakeLatch();
    auto* Wave=NewObject<USoundWaveProcedural>(Walker);
    Wave->SetSampleRate(LatchRate);
    Wave->NumChannels=1;
    Wave->Duration=float(PCM.Num())/LatchRate;
    Wave->bLooping=false;
    Wave->QueueAudio(reinterpret_cast<const uint8*>(PCM.GetData()),PCM.Num()*sizeof(int16));
    if(auto* Audio=UGameplayStatics::SpawnSound2D(Walker,Wave))
        Audio->StopDelayed(Wave->Duration);
}

UWyndFire::UWyndFire(const FObjectInitializer& Init) : Super(Init)
{
    PrimaryComponentTick.bCanEverTick=true;
    PrimaryComponentTick.bStartWithTickEnabled=true;
    SetMobility(EComponentMobility::Movable);
    SetCollisionEnabled(ECollisionEnabled::NoCollision);
    SetGenerateOverlapEvents(false);
    SetCanEverAffectNavigation(false);
    SetCastShadow(false);
}

void UWyndFire::Ignite(UPointLightComponent* Lamp,float Delay)
{
    using namespace Wynd::Flames;
    PhaseOffset=Delay;
    if(PhaseOffset>0.f) SetComponentTickInterval(1.f/30.f);
    Firelight=Lamp;
    Lumens=Lamp?Lamp->Intensity:0.f;
    Positions.SetNumUninitialized(Count);
    Radiance.SetNumUninitialized(Count);
    DrawFire();
    static const TArray<int32> Indices=[] {
        TArray<int32> Result;
        Result.Reserve(Count*6);
        int32 Base=0;
        for(int32 I=0;I<JetCount;++I,Base+=Rows*Stride) Connect(Result,Base,Rows);
        for(int32 I=0;I<Cinders;++I,Base+=SparkRows*Stride) Connect(Result,Base,SparkRows);
        return Result;
    }();
    CreateMeshSection(0,Positions,Indices,{},{},Radiance,{},false);
}

void UWyndFire::TickComponent(float DeltaTime,ELevelTick TickType,FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime,TickType,ThisTickFunction);
    if(Positions.IsEmpty()) return;
    if(PhaseOffset>0.f && (GetOwner()->IsHidden() || !WasRecentlyRendered(.16f))) return;
    DrawFire();
    UpdateMeshSection(0,Positions,{},{},Radiance,{});
}

void UWyndFire::DrawFire()
{
    using namespace Wynd::Flames;
    const float Time=float(GetWorld()->GetTimeSeconds())+PhaseOffset;
    const float Draft=.51f*FMath::Sin(5.77f*Time)+.32f*FMath::Sin(9.31f*Time)
        +.17f*FMath::Sin(18.65f*Time);
    int32 Cursor=0;
    auto Vertex=[&](FVector P,FColor Tint)
    {
        Positions[Cursor]=P*Survey::WorldScale;
        Radiance[Cursor++]=Tint;
    };
    auto Ring=[&](FVector P,float Twist,float Width,float Heat,float Strength)
    {
        const uint8 Bright=uint8(255.f*FMath::Clamp(Strength,0.f,1.f));
        Vertex(P,FColor(255,uint8(41+121*Heat),uint8(3+43*Heat*Heat),Bright));
        float Cosine,Sine;
        FMath::SinCos(&Sine,&Cosine,Twist);
        FVector Ray(Cosine*Width,Sine*Width,0.);
        for(int32 J=0;J<Wings;++J)
        {
            // Flatten across the plume and twist with the rolling eddy.
            const FVector R=Ray*((J%3)==1?.61:1.);
            Vertex(P+R*.39,FColor(255,uint8(18+55*Heat),3,uint8(Bright*.5f)));
            Vertex(P+R,FColor(218,12,0,0));
            Ray=FVector(.5*Ray.X-.8660254*Ray.Y,.8660254*Ray.X+.5*Ray.Y,0.);
        }
    };

    float Flare=0.f;
    for(int32 I=0;I<JetCount;++I)
    {
        const FJet& Jet=Jets[I];
        const float Seed=I*2.399963f;
        const float Phase=Time*(11.35f+.724f*I)+Seed;
        const float Pulse=.53f*FMath::Sin(Phase)+.31f*FMath::Sin(Phase*1.866f)
                         +.16f*FMath::Sin(Phase*2.78f);
        Flare+=Pulse;
        const float Height=Jet.Height*(.91f+.36f*Pulse+.18f*Draft);
        for(int32 K=0;K<Rows;++K)
        {
            const float H=float(K)/(Rows-1), Rise=Height*H;
            // Sample the pressure pulse at an earlier time farther up.
            // The necks travel toward the tip, pinching off brief wisps.
            const float Wave=Phase-17.4f*Rise;
            const float Swirl=FMath::Sin(Wave)+.46f*FMath::Sin(2.63f*Wave+Seed);
            const float Roll=FMath::Sin(Wave*1.73f+Seed);
            const float Pinch=FMath::Clamp(1.f+.43f*Swirl+.58f*H*Roll,.036f,1.86f);
            const float Width=Jet.Radius*(1.21f-H*H*1.18f)*Pinch;
            const float Bend=Rise*(.14f+.13f*H);
            const FVector Tip(Jet.X+Bend*(.32f+.44f*Roll+.46f*FMath::Sin(Seed)),
                Jet.Y+Bend*(.54f*Swirl+.49f*Draft-Jet.Y),Jet.Z+Rise);
            const float Heat=1.f-H;
            const float Power=(.34f+.083f*Pulse)*(1.f-H*H)*FMath::Min(1.f,1.6f*Pinch);
            Ring(PhaseOffset>0.f?Tip:Lift(Tip),Seed+H*1.91f+.65f*Swirl,Width,Heat,Power);
        }
    }

    // Most slots lie dormant. A coal pops, accelerates upward, then
    // sheds its launch velocity and follows the draft into the throat.
    for(int32 I=0;I<Cinders;++I)
    {
        const float Period=2.17f+.173f*I;
        const float Clock=Time/Period+I*.618034f;
        const int32 Cycle=FMath::FloorToInt(Clock);
        FRandomStream Seed(5167+Cycle*103+I*427);
        const float Age=Period*(Clock-Cycle)-Seed.FRandRange(.05f,1.03f);
        const float Life=Seed.FRandRange(.29f,.74f);
        const FJet& Jet=Jets[Seed.RandRange(0,JetCount-1)];
        const float Kick=Seed.FRandRange(.09f,.31f);
        const float Lateral=Seed.FRandRange(-.089f,.089f);
        const float Radius=Seed.FRandRange(.002f,.005f);
        const float Bright=float(Survey::Fade(0.,.067,Age)*(1.-Survey::Fade(Life*.32,Life,Age)));
        for(int32 K=0;K<SparkRows;++K)
        {
            const float T=FMath::Clamp(Age-(SparkRows-1-K)*.006f,0.f,Life);
            const float Launch=1.f-FMath::Exp(-7.5f*T);
            const FVector P(Jet.X+T*(.137f+.064f*FMath::Sin(13.f*T+I)),
                Jet.Y+Lateral*Launch+.04f*T*FMath::Sin(26.f*T+I),Jet.Z+T*.94f+Kick*Launch);
            Ring(PhaseOffset>0.f?P:Lift(P),I+.3f*T,Radius,1.f-T/Life,K==2?Bright:K==1?.43f*Bright:0.f);
        }
    }
    check(Cursor==Count);
    // Keep the shadow map stationary while the shared draft brightens the
    // ironwork, rafters and walls in step with the visible flame fronts.
    if(Firelight.IsValid())
        Firelight->SetIntensity(Lumens*(1.f+.174f*Draft+Flare*(.48f/JetCount)));
}
