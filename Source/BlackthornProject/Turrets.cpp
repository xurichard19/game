#include "Turrets.h"
#include "VaultedRoom.h"

void BlackKeep::Turrets(FVaultedRoom& R,bool Upper)
{
    using V=FVector;
    static const FName Equipment[]={
        TEXT("ValeTowerPorter"),TEXT("ValeTowerBelfry"),TEXT("ValeTowerVigil"),TEXT("ValeTowerMews"),
        TEXT("ValeTowerLoom"),TEXT("ValeTowerOrrery"),TEXT("ValeTowerPhysic"),TEXT("ValeTowerCrown")
    };
    for(int End=0;End<2;++End)
    for(double S:{-1.,1.})
    {
        // Turn the room, preserving front-to-back joinery, glass and the
        // stagger of the outer doors beside the gatehouse.
        const int Index=(Upper?4:0)+2*End+(S>0.?1:0);
        const V Centre(End?44.4:.079,34.4*S,0.);
        const double Angle=S>0.?0.:180.;
        auto At=[S,Centre](V P){return Centre+V(P.X*S,P.Y*S,P.Z);};
        R.Kit.Add(TEXT("ValeTowerShell"),Centre,Angle);
        R.Kit.Add(End?TEXT("ValeTowerCentre"):S>0.?TEXT("ValeTowerRight"):TEXT("ValeTowerLeft"),Centre,Angle);
        R.Kit.Add(Equipment[Index],Centre,Angle);
        R.Block(At({0.,0.,-.191}),{7.76,6.88,.382});
        R.Block(At({0.,3.34,3.32}),{4.1,.49,6.84});
        const double Offset=End?0.:2.721*S;
        for(double Side:{-1.,1.})
        {
            const double Edge=Offset*Side+1.031;
            if(Edge<3.77)
                R.Block(At({Side*(3.79+Edge)*.5,-3.33,3.3}),{3.79-Edge,.31,6.8});
            R.Block(At({Side*3.773,-.98,3.3}),{.29,4.81,6.8});
            R.Block(At({Side*2.811,2.27,3.3}),{.42,2.92,6.8},FRotator(0.,45.*Side,0.));
            R.Block(At({Side*3.318,-.55,.586}),{.876,2.48,1.172});
            R.Flame(At({Side*3.16,.706,2.43}),41.f,4.9f);
        }
        R.Block(At({0.,1.57,.484}),{2.45,1.091,.968});
        const bool Low=Index==1 || Index==4;
        R.Window(At({0.,2.38,3.22}),At({-.58,-2.29,.81}),2.24,3.63,FVaultedRoom::Pale,312.f,8.7f);
        R.Window(At({-2.31,1.825,3.36}),At({1.15,-.92,.74}),1.68,2.91,FVaultedRoom::Pale,184.f,6.45f);
        if(!Low)
            R.Flame(At({-.923,1.83,1.563}),Index==7?87.f:44.f,4.f,{1.f,.431f,.162f});
        R.Kit.Add(TEXT("ValeFeastWheel"),At({0.,-.36,3.493}),Angle,V(.68));
        R.Flame(At({0.,-.36,4.03}),153.f,7.35f);
        R.Window(At({0.,-.39,3.4}),At({0.,.99,.56}),1.47,1.3,FVaultedRoom::Wax,121.f,6.6f);
    }
}
