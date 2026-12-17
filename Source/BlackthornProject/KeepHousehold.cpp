#include "KeepHousehold.h"
#include "VaultedRoom.h"
#include "WyndFire.h"

// Both ranges are part of the great hall. The transverse arches frame
// the serving aisle at 24.3 and a second route beside the windows at 32.5.
void BlackKeep::Household(FVaultedRoom& R)
{
    using V=FVector;
    const auto Warm=FVaultedRoom::Wax;
    const auto Day=FVaultedRoom::Pale;
    for(const TCHAR* Name:{TEXT("ValeHouseholdWest"),TEXT("ValeHouseholdEast"),
        TEXT("ValeBakeHouse"),TEXT("ValeKitchen"),TEXT("ValeButtery"),
        TEXT("ValeConstable"),TEXT("ValeCouncil"),TEXT("ValeAccounts")})
        R.Kit.Add(FName(Name),{});

    for(const double S:{-1.,1.})
    {
        auto Box=[&](double X,double Y,double W,double D,double H=7.6)
        {
            R.Block({X,S*Y,H*.5},{W,D,H});
        };
        auto Floor=[&](double A,double B,double Y,double Depth,int NX,int NY)
        {
            const double W=(B-A)/NX, D=Depth/NY;
            R.Block({(A+B)*.5,(Y+.5*Depth)*S,-.19},{B-A,Depth,.38});
            for(int I=0;I<NX;++I)
            for(int J=0;J<NY;++J)
            {
                const int Flip=(I+J)%2;
                R.Kit.Add(TEXT("ValeFeastFlags"),{A+W*(I+Flip),S*(Y+D*(J+.5))+D*(Flip-.5),0.},
                    180.*Flip,{W/6.,D/6.,1.});
            }
        };
        Floor(1.,47.2,19.2,11.8,8,2);
        Floor(4.,39.,31.,6.,6,1);
        // Leave both passages to the corner drums open at Y=31.
        Box(19.1,19.44,36.2,.48);
        Box(44.,19.44,6.4,.48);
        Box(1.24,25.1,.48,11.8);
        Box(46.96,25.1,.48,11.8);
        Box(1.3,30.76,.60,.48);
        Box(41.1,30.76,4.2,.48);
        Box(46.4,30.76,1.6,.48);
        Box(4.24,34.,.48,6.);
        Box(38.76,34.,.48,6.);
        Box(21.5,36.76,35.,.48);
        for(double X:{14.4,31.4})
        {
            Box(X,21.05,.78,3.7);
            Box(X,28.45,.78,5.5);
            Box(X,35.4,.78,3.2);
            R.Kit.Add(TEXT("ValeStairSconce"),{X+S*.48,21.48*S,2.24},90.*S);
            R.Flame({X+S*.78,21.48*S,2.45},75.f,5.7f);
        }
        for(double X:{8.8,17.6,28.2,36.})
            Box(X,27.72,.96,.96);
        // One skylight bounce per group of lancets. Let the torches read
        // separately in the deep reveals, particularly after dark.
        for(double X:{6.2,12.3,17.6,28.2,35.4})
            R.Window({X,35.96*S,4.4},{X+.6,27.*S,.42},2.f,3.2f,Day,365.f,13.8f);
        R.Window({46.1,25.5*S,4.1},{38.3,24.9*S,.65},2.4f,3.6f,Day,340.f,12.4f);
        R.Window({1.96,24.3*S,4.1},{9.,24.8*S,.7},2.4f,3.6f,Day,340.f,12.4f);
        R.Shaft({S>0.?28.2:17.6,35.91*S,5.3},{22.9,26.6*S,.6},365.f,11.f,Day);
        R.Kit.Add(TEXT("ValeStairSconce"),{41.55,19.81*S,2.25},S>0.?180.:0.);
        R.Flame({41.55,20.18*S,2.45},78.f,5.8f);
        for(double X:{9.,22.9,39.})
        {
            const double Scale=X==22.9?.89:.73;
            const double Top=7.32-3.51*Scale;
            R.Kit.Add(TEXT("ValeFeastWheel"),{X,24.3*S,Top},0.,V(Scale));
            R.Flame({X,24.3*S,Top+Scale},161.f,8.7f);
            R.Window({X,24.3*S,Top-.06},{X-.35,25.7*S,0.},2.9f,2.5f,Warm,186.f,9.1f);
        }
        for(double X:{8.8,17.6,28.2,36.})
            R.Kit.Add(TEXT("ValeSeatCrest"),{X,27.28*S,3.74},90.*S,V(.68));
    }

    // Keep the occupied footprint independent of the small dishes,
    // hanging cloth and individual chair and trestle legs.
    auto Furniture=[&](double X,double Y,double W,double D,double H)
    {
        R.Block({X,Y,.5*H},{W,D,H});
    };
    Furniture(22.9,-35.38,7.56,2.41,3.8);
    Furniture(22.9,-28.72,5.96,1.54,.95);
    Furniture(22.9,-20.44,6.13,1.15,2.74);
    Furniture(9.1,-35.32,4.27,2.32,3.58);
    Furniture(9.32,-30.36,5.11,1.18,.93);
    Furniture(8.25,-20.74,7.1,1.87,1.71);
    Furniture(34.91,-35.82,5.22,1.21,1.4);
    Furniture(34.03,-28.68,1.8,3.93,1.69);
    Furniture(35.,-20.32,3.8,.96,2.81);
    Furniture(41.32,-27.14,4.36,1.21,.95);
    Furniture(42.92,-20.42,3.82,1.14,2.71);
    Furniture(40.62,-29.75,2.55,1.2,1.28);
    auto* Fire=R.Flame({22.9,-33.92,1.53},193.f,7.4f,{1.f,.311f,.088f});
    R.Window({22.9,-34.3,1.5},{22.9,-26.5,.5},5.f,1.84f,{1.f,.36f,.1f},393.f,10.8f);
    for(int I=-1;I<=1;++I)
        Wynd::LightFire(R.Owner,{22.9+I*1.51,-36.03,.085},-90.,I?nullptr:Fire,
            {1.9,1.63,2.81},float(2.7+I*1.91),I==0);
    R.Flame({9.1,-33.99,1.3},128.f,6.8f,{1.f,.37f,.11f});
    R.Flame({25.17,-28.87,1.51},54.f,4.78f);
    R.Flame({39.85,-27.22,1.52},44.f,4.66f);
    R.Flame({34.95,-34.99,2.4},63.f,5.91f);

    Furniture(22.9,28.71,6.86,2.16,.96);
    Furniture(22.9,35.29,6.61,2.44,.24);
    Furniture(22.9,35.34,1.31,1.41,2.27);
    Furniture(22.9,20.47,5.65,1.02,1.07);
    for(double S:{-1.,1.})
    {
        Furniture(22.9+3.97*S,28.71,.7,.8,1.2);
        for(double X:{20.8,22.18,23.59,24.97})
            Furniture(X,28.71+1.47*S,.74,.65,1.2);
        R.Flame({22.9+2.63*S,28.71,1.7},52.f,5.5f);
        R.Kit.Add(TEXT("ValeSeatStandard"),{22.9+S*1.38,36.31,6.21},90.*S,{.62,.54,.69});
    }
    R.Kit.Add(TEXT("ValeSeatCrest"),{22.9,36.06,4.72},90.,V(1.28));
    R.Window({22.9,32.1,5.5},{22.9,36.4,2.8},2.15f,1.4f,Warm,285.f,7.9f);
    R.Kit.Add(TEXT("ValeSeatRunner"),{19.9,28.71,.009});
    Furniture(34.79,28.32,3.68,1.37,.98);
    Furniture(34.97,29.33,.66,.62,.6);
    Furniture(34.9,35.81,5.47,1.,3.);
    Furniture(34.92,20.52,3.64,.97,.83);
    Furniture(43.16,20.59,4.61,1.31,1.1);
    Furniture(41.21,28.95,2.96,1.15,1.);
    R.Flame({35.75,27.99,1.69},78.f,5.2f);
    R.Flame({41.16,28.98,1.64},54.f,5.22f);
    Furniture(8.98,30.35,5.68,2.17,.91);
    Furniture(9.08,35.74,5.84,.97,.83);
    Furniture(8.21,20.62,8.03,1.06,.94);
    R.Flame({7.14,30.4,1.58},60.f,5.7f);
    R.Kit.Add(TEXT("ValeSeatBrazier"),{4.85,26.79,0.},0.,V(.86));
    Furniture(4.85,26.79,.89,.89,1.38);
    auto* Coals=R.Flame({4.85,26.79,1.67},91.f,5.9f,{1.f,.41f,.162f});
    Wynd::LightFire(R.Owner,{5.36,26.79,1.069},0.,Coals,{.9,.8,1.14},1.8f,false);
}
