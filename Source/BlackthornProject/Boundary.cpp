#include "Explorer.h"
#include "GroundsMode.h"
#include "Survey.h"
#include "Async/ParallelFor.h"
#include "Engine/Canvas.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"

namespace
{
    double RadiusOnChart(FVector Point)
    {
        return FMath::Max(FMath::Abs(Point.X), FMath::Abs(Point.Y));
    }
    constexpr float ClearingTime=1.85f;
}

void ARoamController::UpdateBoundary(float Dt)
{
    const double Edge=RadiusOnChart(GetPawn()->GetActorLocation())/Survey::WorldScale;
    const float Previous=Veil;
    if(ReturnTime>0.f)
    {
        ReturnTime=FMath::Max(0.f,ReturnTime-Dt);
        Veil=float(Survey::Fade(0.,ClearingTime-.18,ReturnTime));
    }
    else
    {
        // Turn around anywhere in the bank to back out. A full frame of
        // opaque mist must separate the two landscapes, even at sprint speed.
        Veil=float(Survey::Fade(455.,494.,Edge));
        if(Edge>=496. && (Previous>=.999f || Edge>=499.)) FindReturnPath();
    }
    if(Veil!=Previous)
        if(auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>()) Mode->SetBoundaryMist(Veil);
}

void ARoamController::FindReturnPath()
{
    const FVector Here=GetPawn()->GetActorLocation()/Survey::WorldScale;
    const bool NorthSouth=FMath::Abs(Here.X)>=FMath::Abs(Here.Y);
    struct FPath { FVector Point, Direction; };
    TArray<FPath,TInlineAllocator<16>> Options;
    // Intersect actual outbound roads with an inner ring. Take the new
    // heading along the road, so even a diagonal crossing leads back inland.
    for(const auto& Road:Survey::Streets())
    {
        FVector A=Road.A,B=Road.B;
        if(RadiusOnChart(A)<RadiusOnChart(B)) Swap(A,B);
        if(RadiusOnChart(A)<430. || RadiusOnChart(B)>=430.) continue;
        const FVector P=FMath::Lerp(A,B,(RadiusOnChart(A)-430.)/(RadiusOnChart(A)-RadiusOnChart(B)));
        const FVector Dir=(B-A).GetSafeNormal2D();
        if(NorthSouth ? Here.X*P.X>0. && FMath::Abs(P.X)>=FMath::Abs(P.Y)
                      : Here.Y*P.Y>0. && FMath::Abs(P.Y)>FMath::Abs(P.X)) continue;
        if(FVector::Dist2D(P,Here)<490. || FVector::DotProduct(P.GetSafeNormal2D(),Dir)>-.16
            || RadiusOnChart(P+Dir*5.)>=RadiusOnChart(P)
            || Survey::RiverDistance(P.X,P.Y)<4.) continue;
        Options.Add({P,Dir});
    }
    bool Found=false;
    FVector Inward=FVector::ZeroVector;
    while(!Options.IsEmpty())
    {
        const int32 Index=FMath::RandHelper(Options.Num());
        const FPath Route=Options[Index];
        Options.RemoveAtSwap(Index);
        // Travel validates grade, headroom, and obstructions at the landing.
        if(!Travel(Survey::ToUV(Route.Point.X,Route.Point.Y))) continue;
        Inward=Route.Direction;
        Found=true;
        break;
    }
    if(!Found)
    {
        // A known central deck is available even during a survey edit.
        if(!JumpToLandmark(ELandmark::Grounds)) return;
        Inward=FVector::ForwardVector;
    }
    SetControlRotation(Inward.Rotation());
    auto* Move=GetCharacter()->GetCharacterMovement();
    Move->MaxWalkSpeed=Preferences.Pace(false);
    Move->Velocity=Inward*Move->MaxWalkSpeed;
    ReturnTime=ClearingTime;
    bSkipLook=true;
    UE_LOG(LogTemp,Display,TEXT("VALE_RETURN from=%s to=%s road=%d"),*Here.ToString(),
        *(GetPawn()->GetActorLocation()/Survey::WorldScale).ToString(),int(Found));
}

void ASurveyHUD::DrawMist(float Weight,Roam::ESky Sky)
{
    if(Weight<=0.f) return;
    if(!Cloud)
    {
        // A small translucent, drifting veil is composited after both maps.
        // Periodic samples keep the cloud continuous across every wrap.
        constexpr int Side=192;
        TArray<FColor> Pixels;
        Pixels.SetNumUninitialized(Side*Side);
        ParallelFor(TEXT("MistPixels"),Pixels.Num(),Side*8,[&](int Index)
        {
            const double U=double(Index%Side)/Side,V=double(Index/Side)/Side;
            double Value=.47;
            for(int Octave=0;Octave<4;++Octave)
            {
                const double K=4<<Octave;
                const FVector2D P(U*K+24.,V*K+16.);
                const auto Noise=[](FVector2D Q){return FMath::PerlinNoise2D(Q);};
                const double Top=FMath::Lerp(Noise(P),Noise(P-FVector2D(K,0)),U);
                const double Bottom=FMath::Lerp(Noise(P-FVector2D(0,K)),Noise(P-FVector2D(K,K)),U);
                Value+=FMath::Lerp(Top,Bottom,V)*(.64/(1<<Octave));
            }
            Pixels[Index]=FColor(255,255,255,uint8(FMath::Clamp(Value,0.,1.)*255.));
        });
        Cloud=UTexture2D::CreateTransient(Side,Side,PF_B8G8R8A8,NAME_None,
            TConstArrayView64<uint8>((const uint8*)Pixels.GetData(),Pixels.Num()*sizeof(FColor)));
        Cloud->AddressX=TA_Wrap;
        Cloud->AddressY=TA_Wrap;
        Cloud->UpdateResource();
    }
    const float W=Canvas->SizeX,H=Canvas->SizeY, T=GetWorld()->TimeSeconds;
    const float U=.54f*W/H;
    const bool Night=Sky==Roam::ESky::Night, Grey=Sky==Roam::ESky::Overcast;
    FLinearColor Air=Grey ? FLinearColor(.274f,.321f,.352f) :
        Night ? FLinearColor(.016f,.031f,.062f) : FLinearColor(.526f,.374f,.239f);
    Air.A=Weight*Weight;
    DrawRect(Air,0,0,W,H);
    FLinearColor Wisps=Grey ? FLinearColor(.415f,.472f,.501f) :
        Night ? FLinearColor(.047f,.077f,.139f) : FLinearColor(.704f,.552f,.391f);
    Wisps.A=.58f*Weight;
    DrawTexture(Cloud,0,0,W,H,T*.023f,T*.006f,U,.54f,Wisps);
    Wisps.A=.38f*Weight;
    DrawTexture(Cloud,0,0,W,H,.7f-T*.011f,.2f+T*.012f,U*.68f,.41f,Wisps);
}
