#include "Turnpike.h"
#include "VaultedRoom.h"
#include "Masonry.h"

void BlackKeep::Turnpike::Build(FVaultedRoom& R)
{
    using namespace Masonry;
    Batch Stonework;
    for(double Side:{-1.,1.})
    {
        const V C=Centre(Side);
        R.Kit.Add(TEXT("ValeTurnpike"),C);
        Stonework.Round(C-Z*.4,.698,13.3,Stone,Wall,32);
        // A continuous helicoid instead of step boxes, with radial
        // subdivisions so the capsule sees the correct pitch at each radius.
        for(int J=-10;J<2*(Treads+5);++J)
        {
            const double A=J*.5,B=A+.5;
            for(int K=0;K<8;++K)
            {
                const double U=.58+.25*K,W=U+.25;
                const V P=At(Side,A,U),Q=At(Side,A,W),S=At(Side,B,W),T=At(Side,B,U);
                Stonework.Quad(P,Q,S,T,Stone);
                const V H=Z*.323;
                Stonework.Quad(T-H,S-H,Q-H,P-H,Stone);
            }
        }
        // The only breaks in the stone drum are the pair of opposed
        // jambs at each level. Close the intervening turn above the lintel.
        for(int I=0;I<48;++I)
        {
            const double A=UE_DOUBLE_PI+.385+I*(2.*UE_DOUBLE_PI-.77)/48.;
            const double B=UE_DOUBLE_PI+.385+(I+1)*(2.*UE_DOUBLE_PI-.77)/48.;
            auto WallPoint=[C](double T){return C+V(Drum*FMath::Cos(T),Drum*FMath::Sin(T),-.37);};
            const V P=WallPoint(A),Q=WallPoint(B),H=Z*13.18;
            Stonework.Quad(Q,P,P+H,Q+H,Stone);
        }
        R.Block(C+V(-2.53,0.,5.78),{.36,2.09,6.44});
        for(double H:{0.,double(Survey::KeepRise)})
        {
            R.Block(C+V(-3.,0.,H-.189),{1.96,2.02,.378});
            for(double S:{-1.,1.})
                R.Block(C+V(-3.,S*1.047,H+1.41),{1.98,.31,3.12});
            R.Block(C+V(-3.,0.,H+3.11),{1.96,2.02,.92});
            const double A=H>0.?Start:Start-5.*Turn;
            const double Top=H>0.?1.25:4.11;
            R.Block(C+V(1.54*FMath::Cos(A),1.54*FMath::Sin(A),H+Top*.5-.03),
                    {2.09,.197,Top+.06},{0.,FMath::RadiansToDegrees(A),0.});
            R.Window(C+V(-2.04,0.,H+2.24),C+V(-3.41,0.,H+.23),
                     1.15f,1.19f,FVaultedRoom::Wax,46.f,4.3f);
        }
        for(int I:{5,17,28,40,51})
        {
            const V P=At(Side,I,1.971)+Z*2.131;
            R.Flame(P,Side>0.?36.f:29.f,3.95f,{1.f,.478f,.217f});
            const auto Fill=Side>0.?FLinearColor(.87f,.777f,.69f):FLinearColor(.53f,.65f,.80f);
            R.Window(P-Z*.19,At(Side,I+2,1.45),.95f,1.04f,Fill,27.f,3.7f);
        }
        R.Window(C+V(-1.32,.52,11.91),C+V(-1.,1.44,8.34),1.86f,1.42f,
                 FVaultedRoom::Pale,94.f,6.7f);
    }
    Stonework.Submit(R.Owner,nullptr,true,false,false,true,0.f,TEXT("Turnpike"));
}
