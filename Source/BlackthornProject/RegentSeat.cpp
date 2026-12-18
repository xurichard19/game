#include "RegentVigil.h"
#include "Masonry.h"

void URegentVigil::Station(AActor* Estate)
{
    using namespace Masonry;
    const FVector Origin=FRegentPath::Origin();
    const FRotator Orientation(0.,FRegentPath::Yaw(),0.);
    auto Place=[&](V P){return Origin+Orientation.RotateVector(P*Scale);};
    auto* StoneSkin=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materials/M_Hollows.M_Hollows"));
    FRandomStream Seeds(93371);
    Batch Seat,Shards;
    // Broken beds of limestone. One broad level surface takes the weight of
    // the seated pelvis. The strata below it are offset along the fault.
    auto Slab=[&](Batch& Rock,V Centre,double Depth,double Width,double Height,double Angle)
    {
        constexpr int Corners=13;
        V Edge[Corners];
        const FRotator Rot(0.,Angle,0.);
        const double Offset=Seeds.FRandRange(-.16f,.16f);
        for(int I=0; I<Corners; ++I)
        {
            const double T=I*UE_DOUBLE_TWO_PI/Corners+Offset+Seeds.FRandRange(-.075f,.075f);
            const double A=FMath::Cos(T),B=FMath::Sin(T);
            Edge[I]=Rot.RotateVector(V(Depth*A,Width*B,0.))*Seeds.FRandRange(.86f,1.02f)/
                FMath::Pow(FMath::Pow(A,4.)+FMath::Pow(B,4.),.25);
        }
        const double Scale[]={.81,.99,1.,.92,.71};
        const double Lift[]={0.,.18,.77,.947,1.};
        V Last[Corners],Ring[Corners];
        for(int K=0;K<5;++K)
        {
            for(int I=0;I<Corners;++I)
            {
                const double Chisel=Seeds.FRandRange(-.034f,.034f);
                Ring[I]=Place(Centre+Edge[I]*(Scale[K]+Chisel)
                    +V(-Depth*.064*Lift[K],0.,Height*(Lift[K]+Chisel)));
            }
            const FColor Flank(172+K*16,36+K*13,64-K*9);
            for(int I=0;I<Corners;++I)
            {
                const int J=(I+1)%Corners;
                if(K) Rock.Quad(Last[I],Last[J],Ring[J],Ring[I],Flank);
                if(K==4) Rock.Triangle(Ring[I],Ring[J],Place(Centre+Z*Height),Flank,0);
            }
            for(int I=0;I<Corners;++I) Last[I]=Ring[I];
        }
    };
    Slab(Seat,{-.94,.04,-.32},.53,.91,.72,4.);
    Slab(Seat,{-.92,-.03,.275},.48,.8,.205,-8.);
    Slab(Seat,{-.88,0.,.403},.49,.74,.278,6.);
    Slab(Seat,{-1.28,.65,-.31},.43,.41,.77,-25.);
    Slab(Seat,{-1.22,-.65,-.31},.48,.36,.59,14.);
    Seat.Submit(Estate,StoneSkin,true,true,false,false,5200.f,TEXT("RegentSeat"));
    // A fractured socket at the point of entry, with a clear slot between
    // the two halves. Leave the collidable floor under the chips continuous.
    const V Root(Hilt().X,Hilt().Y,0.);
    for(int S:{-1,1})
        Slab(Shards,Root+V(S*.127,.015,-.06),.119,.23,.175,S*5.);
    for(int I=0;I<52;++I)
    {
        const double R=Seeds.FRandRange(.16f,.57f), T=Seeds.FRandRange(-3.14f,3.14f);
        const double Size=Seeds.FRandRange(.024f,.123f)*(.7-R)*1.9;
        Slab(Shards,Root+V(R*FMath::Sin(T),R*FMath::Cos(T),-.04),Size,Size*.56,.045+Size*.6,T*57.);
    }
    Shards.Submit(Estate,StoneSkin,false,true,false,false,2300.f);
    auto* Vigil=NewObject<URegentVigil>(Estate);
    Vigil->RegisterComponent();
}
