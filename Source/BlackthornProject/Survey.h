#pragma once
#include "CoreMinimal.h"

// Metres. X points north and Y east. Height zero is the southern river outlet.
namespace Survey
{
    constexpr double Edge=500., WorldScale=100.;
    constexpr double StartNorth=-178., StartEast=15., CrownHeight=179.;
    constexpr double FordNorth=-328.;
    // All elevations measured from the same datum as the west road.
    inline FVector KeepGate(){return {226.,-167.,130.};}
    constexpr double GateDepth=10.60, KeepRise=9.;
    inline FVector KeepHall(){return KeepGate()+FVector(GateDepth,0.,0.);}
    // The postern is on the left as seen from the south gate. The stage
    // faces west. Its masonry and the bone shelf share this datum.
    inline FVector Postern(){return KeepHall()+FVector(21.,-38.6,-KeepRise);}
    struct FTownPlot
    {
        FVector Origin, Face;
        double HalfWidth, HalfDepth;
        bool Occupied=false;
    };
    enum EWay : uint8 { Main, LaneWay, Cart, Close, Trail, Ledge };
    struct FStreet
    {
        FVector A,B;
        EWay Type;
        double Half;
    };
    const TArray<FStreet>& Streets();
    // The passages have independent grades under the roads. Stations are
    // shared by the rock surface, the lamps and the bidirectional walk.
    const TArray<TArray<FVector>>& Hollows();
    inline FVector HollowSpawn(){return FVector(196.,-403.,100.)*WorldScale;}
    inline FRotator HollowView(){return FRotator(3.,-91.,0.);}
    inline double PortalMargin(double N,double E)
    {
        if(E> -276. || E< -466. || N<158. || N>332.) return -100.;
        // Edges coincide with the two-metre ground triangles.
        return FMath::Max3(FMath::Min(22.-FMath::Abs(N-196.),22.-FMath::Abs(E+428.)),
            FMath::Min(10.-FMath::Abs(N-306.),10.-FMath::Abs(E+370.)),
            FMath::Min(10.-FMath::Abs(N-184.),12.-FMath::Abs(E+304.)));
    }
    // The western loop passes above the castle. Only the upper section
    // of the older path approaching from Fir Wood is paved.
    inline bool UpperWalk(const FStreet& S) { return S.Type==Ledge && S.A.Y<50.; }
    inline bool OnLedge(const FStreet& S)
    {
        return UpperWalk(S) || (S.Type==Ledge && S.A.X<=241. && S.A.Y<=126.);
    }
    inline bool HasPaving(const FStreet& S)
    {
        return S.Type==Main || S.Type==LaneWay || (S.Type==Close && FMath::Abs(S.A.Y)<266.) || OnLedge(S);
    }
    double Canopy(FVector P);
    double Elevation(double X,double Y);
    double RoadDistance(double X,double Y);
    double RiverDistance(double X,double Y);
    double Channel(double North);
    double Radius(double North);
    double Water(double North);
    // Quay paving and goods sit 12 cm above the loading stages.
    FVector Quay(double North,double Bank,double Datum=10.12);
    // The two spillways lie on the outfield grid, beyond the walkable bed.
    namespace Falls
    {
        constexpr double LowerLip=511.125, UpperLip=536.82, Spring=685.;
        constexpr double Plunge=493.;
        double Axis(double North);
        double Width(double North);
        double Level(double North);
    }
    inline double Fade(double From, double To, double X)
    {
        const double T=FMath::Clamp((X-From)/(To-From),0.,1.);
        return T*T*(3.-2.*T);
    }
    inline double Noise(double X,double Y,double Size)
    {
        return FMath::PerlinNoise2D(FVector2D(X/Size+12.8,Y/Size+18.1));
    }
    inline FVector2D ToUV(double X,double Y){return {.5+Y/1000.,.5-X/1000.};}
    inline FVector2D FromUV(FVector2D UV){return {(.5-UV.Y)*1000.,(UV.X-.5)*1000.};}
    inline bool InCastle(double X,double Y,double Margin=0.)
    {
        // The ground grid continues below the rock outcrop and the
        // scree shelf. Neither is a valid chart landing or building plot.
        return (FMath::Abs(X-Postern().X)<=12.+Margin && FMath::Abs(Y-Postern().Y+15.)<=16.+Margin)
            || (FMath::Abs(X-258.)<=32.+Margin && FMath::Abs(Y+167.)<=44.+Margin)
            || (FMath::Abs(X-123.)<=31.+Margin && FMath::Abs(Y-186.)<=47.+Margin);
    }
    inline bool OnBridge(double X,double Y)
    {
        return (FMath::Abs(X+178.)<3.6 && FMath::Abs(Y-15.)<=37.) ||
               (FMath::Abs(X-120.)<2.8 && FMath::Abs(Y-10.)<=37.);
    }
    inline bool Court(double X,double Y)
    {
        return (FMath::Abs(X-Postern().X)<16 && FMath::Abs(Y-Postern().Y+10.)<18)
            || (FMath::Abs(X-248.)<39 && FMath::Abs(Y+167.)<53) ||
            (FMath::Abs(X-123.)<37 && FMath::Abs(Y-181.)<63);
    }
    inline double Path(double X,double Y){return 1.-Fade(-.9,1.,RoadDistance(X,Y));}
    inline FVector MarketSpawn(){return FVector(StartNorth,StartEast,11.01)*WorldScale;}
    inline FRotator MarketView(){return FRotator(13.5,-1.,0.);}
    inline FVector WyndSpawn(){return FVector(-65.2,-191.5,39.86)*WorldScale;}
    inline FRotator WyndView(){return FRotator(15.,-4.3,0.);}
    inline FVector CrownSpawn(){return FVector(294.3,-114.55,CrownHeight+1.)*WorldScale;}
    inline FRotator CrownView(){return FRotator(-22.5,166.,0.);}
    inline FVector OverlookSpawn(){return FVector(243.96,17.,152.53)*WorldScale;}
    inline FRotator OverlookView(){return FRotator(1.,115.,0.);}
    inline FVector ForestPin(){return FVector(289.,160.,100.)*WorldScale;}
    inline FVector FordPin(){return FVector(FordNorth,-55.,3.)*WorldScale;}
    inline FVector TownPin(){return FVector(-82.,154.,24.)*WorldScale;}
    inline FVector ArchSpawn(){return FVector(120.,-21.,77.)*WorldScale;}
}
