#include "Undercroft.h"
#include "VaultedRoom.h"

// The inner threshold of each range is 19.2 m from the prison centre.
// Keep the procession through (33,-24) and (21,-24) clear of the desks.
void BlackKeep::Undercroft(FVaultedRoom& R)
{
    using V=FVector;
    const FLinearColor Glass(.26f,.446f,.58f),Amber(1.f,.416f,.137f);
    auto BayWall=[&](V At,double Degrees,double Width,bool Door,bool Grille)
    {
        const FRotator Face(0.,Degrees,0.);
        R.Kit.Add(Door?TEXT("ValeCellarArch"):Grille?TEXT("ValeCellarLight"):TEXT("ValeCellarWall"),
                  At,Degrees,{1.,Width/6.,1.});
        if(Door)
        {
            for(double S:{-1.,1.})
                R.Block(At+Face.RotateVector({0.,2.403*S,3.43}),{.58,1.194,6.86},Face);
        }
        else R.Block(At+V(0.,0.,3.43),{.466,Width,6.86},Face);
        if(Grille)
        {
            const V In=Face.Vector();
            R.Window(At+In*.31+V(0.,0.,4.27),At+In*7.+V(0.,0.,.46),
                     1.21f,1.82f,Glass,313.f,14.2f);
        }
    };
    for(double S:{-1.,1.})
    {
        R.Block({24.,28.1*S,-.18},{46.,17.8,.36});
        const double Rows[]={19.2,25.6,31.2,37.};
        for(int J=0;J<3;++J)
        {
            const double Length=Rows[J+1]-Rows[J];
            const double Y=S*(Rows[J]+Length*.5);
            BayWall({1.36,Y,0.},0.,Length,false,J==1);
            BayWall({46.64,Y,0.},180.,Length,false,J==1);
            for(int I=0;I<8;++I)
            {
                const double X=I==0?3.5:I==7?44.5:3.+6.*I;
                const double Width=(I==0 || I==7)?5.:6.;
                R.Kit.Add(TEXT("ValeCellarBay"),{X,Y,0.},0.,{Width/6.,Length/6.,1.});
                if(J==0) BayWall({X,S*19.56,0.},90.*S,Width,X==(S<0.?33.:27.),false);
                if(J==2) BayWall({X,S*36.64,0.},-90.*S,Width,S<0. && X==21.,I==1 || I==4 || I==6);
            }
        }
        // The same piers carry the groins and the internal crosswalls.
        // Alternate the sconces, picking out the turns at the doors.
        for(int I=1;I<=7;++I)
        for(int J=0;J<2;++J)
        {
            const V Foot(6.*I,S*Rows[1+J],0.);
            const double Face=(J?1.:-1.)*S;
            // Turn the brackets on the four dividing walls into the lobby
            // or the processional aisle, away from the new masonry.
            const double Angle=I==4?90.*S:I==(S<0.?3:5)?-90.*S:Face<0.?180.:0.;
            R.Kit.Add(TEXT("ValeGaolPier"),Foot,Angle);
            R.Block(Foot+V(0.,0.,1.7),{1.54,1.54,3.4});
            if((I+J)%2==0)
            {
                R.Kit.Add(TEXT("ValeGaolLamp"),Foot,Angle);
                const FRotator Facing(0.,Angle,0.);
                R.Flame(Foot+Facing.RotateVector({0.,-1.25,2.17}),109.f,6.38f,Amber);
                R.Block(Foot+Facing.RotateVector({0.,-.988,1.713}),{.382,.568,.433},Facing);
            }
        }
        for(double X:{8.,21.,37.})
            R.Window({X,S*27.,5.532},{X,S*28.,.34},6.f,5.8f,Glass,303.f,15.f);
    }

    // Each partition is a complete double-faced wall between the centres
    // of adjacent piers. Only the arch is traversable. The counter includes
    // its own sill and bars and can be approached from either room.
    enum class EBayFill { Stone, Counter, Arch };
    auto Partition=[&](double X,double Y,double Degrees,double Span,EBayFill Fill)
    {
        const V At(X,Y,0.);
        const FRotator Face(0.,Degrees,0.);
        const double Scale=Span/6.;
        const bool Arch=Fill==EBayFill::Arch,Counter=Fill==EBayFill::Counter;
        R.Kit.Add(Arch?TEXT("ValeCellarDoor"):Counter?TEXT("ValeCellarScreen"):TEXT("ValeCellarCross"),
                  At,Degrees,{1.,Scale,1.});
        auto Bed=[&](double Offset,double Width,double Depth,double Base,double Height)
        {
            R.Block(At+Face.RotateVector({0.,Offset*Scale,Base+.5*Height}),
                    {Depth,Width*Scale,Height},Face);
        };
        if(Arch)
        {
            for(double S:{-1.,1.}) Bed(S*2.519,.962,.812,0.,6.69);
            // Step the hidden lintel up with the crown so a jump in the
            // middle clears the opening and the sides meet the dressed ring.
            for(double S:{-1.,1.}) Bed(S*1.769,.54,.734,2.79,1.83);
            Bed(0.,4.08,.724,4.06,2.63);
        }
        else
        {
            Bed(0.,6.,.708,0.,6.69);
            if(Counter) Bed(0.,3.12,1.138,.786,.245);
        }
    };
    auto Divide=[&](double X,double S,EBayFill Inner,EBayFill Middle,EBayFill Outer)
    {
        Partition(X,S*22.58,0.,6.04,Inner);
        Partition(X,S*28.40,0.,5.60,Middle);
        Partition(X,S*33.92,0.,5.44,Outer);
    };
    constexpr EBayFill Solid=EBayFill::Stone, Hatch=EBayFill::Counter, Through=EBayFill::Arch;
    // A delivery lobby separates the tuns from the weighed goods. A sled
    // can turn west through the broad central arch or east into the stores.
    Divide(24.,1.,Solid,Through,Solid);
    Divide(30.,1.,Through,Hatch,Solid);
    // The straight path to the cliff is one bay wide. Only the two returns
    // at its head meet the office and the registry. Beyond them the property
    // counter is the last opening before the postern.
    Divide(18.,-1.,Through,Hatch,Solid);
    Divide(24.,-1.,Through,Solid,Solid);
    // The office backs onto a locked record room. In the other range the
    // same clerks can issue property at the counter off the entrance lobby.
    Partition(3.68,-31.2,90.,4.64,Solid);
    Partition(9.,-31.2,90.,6.,Hatch);
    Partition(15.,-31.2,90.,6.,Through);
    Partition(27.,-25.6,90.,6.,Solid);
    Partition(33.,-25.6,90.,6.,Through);
    Partition(39.,-25.6,90.,6.,Hatch);
    Partition(44.32,-25.6,90.,4.64,Solid);

    // A short stone throat takes the last vault directly into the postern.
    R.Kit.Add(TEXT("ValeCellarBridge"),{21.,-37.84,0.});
    R.Block({21.,-37.845,-.18},{3.81,1.75,.36});
    for(double S:{-1.,1.}) R.Block({21.+S*2.04,-37.86,2.67},{.442,1.79,5.34});
    R.Window({21.,-37.26,3.88},{21.,-28.9,1.12},2.8f,2.2f,Glass,341.f,13.8f);

    auto Furniture=[&](const TCHAR* Model,double X,double Y,double Degrees,V Size)
    {
        R.Kit.Add(FName(Model),{X,Y,0.},Degrees);
        R.Block({X,Y,Size.Z*.5},Size,{0.,Degrees,0.});
    };
    auto Wine=[&](double X,double Y,double Degrees)
    {
        Furniture(TEXT("ValeCellarCasks"),X,Y,Degrees,{3.47,1.42,2.28});
    };
    auto Stock=[&](double X,double Y,double Degrees)
    {
        Furniture(TEXT("ValeCellarStores"),X,Y,Degrees,{3.4,1.5,1.61});
    };
    auto Records=[&](double X,double Y,double Degrees)
    {
        Furniture(TEXT("ValeCellarSeizure"),X,Y,Degrees,{3.53,.79,2.62});
    };
    auto Clerk=[&](const TCHAR* Name,double X,double Y,double Degrees)
    {
        Furniture(Name,X,Y,Degrees,{3.,1.245,1.046});
        const auto Turn=FRotator(0.,Degrees,0.);
        const V P(X,Y,0.);
        R.Flame(P+Turn.RotateVector({-1.205,.285,1.406}),36.f,3.86f,FVaultedRoom::Wax);
        R.Window(P+Turn.RotateVector({.5,-.42,3.377}),P+V(0.,0.,1.),
                 2.1f,1.42f,FLinearColor(.729f,.548f,.372f),84.f,5.05f);
    };

    // West of the delivery lane the vintner draws samples straight from
    // the tuns. Sealed bales and a weighing desk occupy the opposite side.
    for(double X:{9.,15.,21.})
    {
        Wine(X,20.8,180.+(X==9.?-2.:1.));
        Wine(X,35.4,X==15.?3.:-2.);
    }
    for(double Y:{22.4,28.4,34.1}) Wine(2.74,Y,90.);
    Wine(9.,25.6,179.);
    Wine(15.,31.2,2.);
    Wine(21.,25.6,-1.);
    Clerk(TEXT("ValeCellarVintner"),15.,25.6,179.);
    Stock(27.,35.45,1.);
    for(double X:{33.,39.})
    {
        Stock(X,20.85,178.);
        Stock(X,35.37,-3.);
    }
    for(double Y:{22.4,28.4,34.1}) Stock(45.31,Y,-90.);
    Stock(39.,25.6,181.);
    Stock(39.,31.2,1.);
    Clerk(TEXT("ValeCellarTithe"),33.,31.2,0.);

    // The folios in the east range precede the narrower way to the
    // cliff. Keys, property and the stamped warrant stay on the west side.
    for(double X:{9.,15.,27.,39.}) Records(X,-20.21,0.);
    for(double X:{9.,15.,33.,39.}) Records(X,-35.97,180.);
    for(double Y:{-22.4,-34.1})
    {
        Records(2.02,Y,90.);
        Records(45.95,Y,-90.);
    }
    Stock(3.11,-28.4,90.);
    Stock(45.21,-28.4,-90.);
    Stock(9.,-25.6,181.);
    Records(27.,-26.43,0.);
    Records(27.,-35.97,180.);
    Clerk(TEXT("ValeCellarDocket"),15.,-25.6,178.);
    Clerk(TEXT("ValeCellarDocket"),33.,-31.2,-1.);
    R.Flame({21.6,-21.63,2.833},58.f,5.65f,Glass);
    R.Flame({33.23,-22.8,2.967},71.f,5.6f,Glass);
    R.Flame({26.82,22.116,2.82},79.f,5.56f,Glass);
    // The outer shelves fall behind the pier line. Catch the inventory
    // tags and stave edges in reflected lamplight, leaving the backs dark.
    const FLinearColor Bounce(.93f,.57f,.31f);
    // The new crosswalls cut off the light from the end windows. Bring
    // the reflected colour around the jambs at the two changes of direction.
    R.Window({27.7,23.7,3.64},{30.36,22.6,1.33},2.11f,1.6f,Bounce,142.f,6.4f);
    R.Window({34.1,24.44,3.24},{32.84,20.72,1.18},2.24f,1.34f,Glass,118.f,6.3f);
    R.Window({26.58,-22.21,3.17},{24.05,-23.14,1.3},2.24f,1.55f,Bounce,151.f,6.2f);
    R.Window({21.13,-28.19,2.81},{18.,-28.4,1.34},1.92f,1.36f,Bounce,128.f,5.3f);
    R.Window({27.44,27.34,2.79},{30.,28.4,1.34},1.93f,1.46f,Bounce,103.f,5.3f);
    R.Window({11.63,-29.27,3.26},{9.,-31.2,1.37},2.11f,1.39f,Glass,117.f,6.3f);
    R.Window({37.37,-22.41,3.06},{39.,-25.6,1.36},2.29f,1.67f,Bounce,92.f,5.7f);
    R.Window({37.47,-23.32,3.1},{39.,-20.52,1.12},2.35f,1.4f,Bounce,76.f,5.7f);
    R.Window({40.12,22.01,3.15},{38.77,25.32,.94},2.57f,1.41f,Bounce,72.f,5.8f);
    R.Window({18.94,32.02,3.22},{21.,35.02,1.19},1.91f,1.36f,Bounce,78.f,5.91f);
}
