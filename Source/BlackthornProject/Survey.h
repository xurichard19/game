#pragma once
#include "CoreMinimal.h"

// All design dimensions use metres. Unreal's +X axis is north, +Y east.
namespace Survey
{
    constexpr double Edge = 500.;
    constexpr double WorldScale = 100.;
    constexpr double StartNorth = -116.;
    constexpr double StartEast = -1.5;
    constexpr double StairLength = 230.4, StairHeight = 134.4;
    constexpr double CrownNorth = 162., CrownEast = 13.85, CrownHeight = 179.4;
    struct FTownPlot
    {
        FVector Origin, Face;
        double HalfWidth, HalfDepth;
    };
    inline FVector OverlookSpawn(){ return FVector(150.,105.,StairHeight+1.07)*WorldScale; }
    inline FRotator OverlookView(){ return FRotator(-24.,-104.,0.); }
    inline FVector CrownSpawn(){ return FVector(CrownNorth,CrownEast,CrownHeight+1.07)*WorldScale; }
    inline FRotator CrownView(){ return FRotator(-18.,-141.,0.); }
    inline bool InCitadel(double X,double Y){return X>=148.48 && X<=226. && Y>=-125.4 && Y<=115.;}
    inline bool InBurgh(double X,double Y){return X>-458. && X<430. && Y>-715. && Y<-150.;}
    double Highland(double A,double B);
    inline double CanalCentre(double D){return 18.-(D-177.)*.32 + 24.*FMath::Sin((D-177.)*.019);}
    inline FVector ForestPin(){ return FVector(-380.,321.,0.)*WorldScale; }
    // Merchant terrace above the western bank. Shared street axes in metres.
    inline const FVector WyndBase(-224.,-285.,40.);
    constexpr double WyndYaw=18.2;
    inline const FVector WyndForward=FRotator(0.,WyndYaw,0.).Vector(), WyndRight=FVector::UpVector^WyndForward;
    inline FVector WyndSpawn(){ return (WyndBase-WyndForward*.61+FVector(0,0,1.08))*WorldScale; }
    inline FRotator WyndView(){ return FRotator(4.35,WyndYaw,0.); }
    inline bool InWynd(FVector P)
    {
        FVector Delta=P-WyndBase;
        double U=Delta|WyndForward, V=Delta|WyndRight;
        return U>-22. && U<61. && V>-24. && V<29.;
    }
    // One grade drives the terrain, paving and doors of Vesper Close.
    inline const FVector Uphill=FRotator(0.,77.,0.).Vector(), Across=FVector::UpVector^Uphill;
    inline const FVector CloseOrigin(CanalCentre(264.)-53.,-264.,0.);
    inline FVector TownPin(){ return (CloseOrigin-Uphill*5.56+Across*.61)*WorldScale; }
    inline double Grade(double Along){ return -9.+.052*Along; }
    inline bool InCanal(double X,double Y){return Y<=-172. && Y>=-548. && FMath::Abs(X-CanalCentre(-Y))<12.5;}

    inline double Fade(double From, double To, double X)
    {
        double T = FMath::Clamp((X-From)/(To-From),0.,1.);
        return T*T*(3.-2.*T);
    }
    inline double Noise(double X, double Y, double Size)
    {
        return FMath::PerlinNoise2D(FVector2D(X/Size+12.8,Y/Size+18.1));
    }
    inline double Elevation(double X, double Y)
    {
        double R = FMath::Sqrt(FMath::Square(X-12.)+FMath::Square(Y*1.18));
        double Roll = 34.*Noise(X,Y,270.)+10.*Noise(X,Y,85.)+2.*Noise(X,Y,31.);
        double EastRise = FMath::Exp(-(FMath::Square((X+152.)/114.)+FMath::Square((Y-136.)/92.)));
        double Backdrop = (139.+190.*Noise(X,Y,310.)+72.*Noise(X,Y,98.))*(.58+.42*Fade(40.,340.,FMath::Abs(Y+X*.62)));
        double Moor = Fade(100.,260.,R)*(-9.+Roll);
        double Result=FMath::Lerp(Moor,22.,Fade(103.,214.,R)*EastRise) + Fade(580.,1200.,R)*Backdrop;
        Result*=Fade(9.,34.,FMath::Sqrt(FMath::Square(X-150.)+FMath::Square(Y+125.4)));
        const double D=-Y;
        const double BankX=CanalCentre(D);
        const double Blend=Fade(147.,172.,D)*(1.-Fade(548.,575.,D))*(1.-Fade(12.5,41.,FMath::Abs(X-BankX)));
        Result=FMath::Lerp(Result,-20.,Blend);
        if (D>193. && D<335. && FMath::Abs(X-CloseOrigin.X)<42.)
        {
            const FVector Delta=FVector(X,Y,0.)-CloseOrigin;
            double Along=Delta|Uphill;
            double Weight=(1.-Fade(47.,65.,FMath::Abs(Along)))*(1.-Fade(13.,26.,FMath::Abs(Delta|Across)));
            Result=FMath::Lerp(Result,Grade(Along),Weight);
        }
        if (X>-325. && X< -120. && Y>-370. && Y< -185.)
        {
            const FVector Delta=FVector(X,Y,0.)-WyndBase;
            const double U=Delta|WyndForward, V=Delta|WyndRight;
            const double Ridge=(1.-Fade(32.,78.,FMath::Abs(U-17.)))*(1.-Fade(10.,55.,FMath::Abs(V+9.)));
            Result=FMath::Lerp(Result,WyndBase.Z-.32,Ridge);
        }
        return Result;
    }
    inline double Path(double X, double Y)
    {
        double R = FMath::Sqrt(FMath::Square(X-12.)+FMath::Square(Y));
        double Main = Y - Fade(130.,360.,-X)*(52.*FMath::Sin(X*.021)+18.);
        double D = X<40. ? FMath::Abs(Main)-4. : 80.;
        D = FMath::Min(D, FMath::Abs(R-145.)-2.6);
        if (FMath::Abs(Y)<152.) D=FMath::Min(D,FMath::Abs(X+48.)-2.7);
        if (X>75.) D=FMath::Min(D,FMath::Abs(Y-13.*FMath::Sin((X-80.)*.021))-2.4);
        if (X>=-104. && X<=-8.) D=FMath::Min(D,FMath::Abs(FMath::Abs(Y)-46.)-2.);
        return 1.-Fade(-.9,1.4,D);
    }
    inline bool Court(double X,double Y) { return X>=-8 && X<=52 && FMath::Abs(Y)<48; }
    inline FVector2D ToUV(double X, double Y)
    {
        return FVector2D(.5+Y/(2*Edge), .5-X/(2*Edge));
    }
    inline FVector2D FromUV(FVector2D UV)
    {
        return FVector2D((.5-UV.Y)*2*Edge,(UV.X-.5)*2*Edge);
    }
    inline FVector SpawnAt(double X,double Y)
    {
        return WorldScale*FVector(X,Y,Elevation(X,Y)+1.05);
    }
    // Shared by the survey chart and geometry builder.
    struct FFootprint
    {
        double X, Y, Depth, Width, Height;
    };
    constexpr FFootprint Halls[] = {
        {62,0,34,91,24}, {87,0,19,32,42},
        {30,-55,73,17,16}, {30,55,73,17,16},
        {84,31,38,17,18}, {110,31,19,18,28}
    };
    constexpr FFootprint Towers[] = {
        {45,-43,8,8,32}, {45,43,8,8,32},
        {-5,-55,6.3,6.3,22}, {-5,55,6.3,6.3,22},
        {79,-44,7,7,30}, {79,44,7,7,30},
        {96,-14,5,5,43}, {96,14,5,5,43}
    };
    inline bool InCastle(double X,double Y,double Margin=0.)
    {
        if(X>=35.-Margin && X<=45.+Margin && FMath::Abs(Y)<10.6+Margin) return true;
        for(auto H:Halls)
            if (FMath::Abs(X-H.X)<H.Depth*.5+Margin && FMath::Abs(Y-H.Y)<H.Width*.5+Margin) return true;
        for(auto T:Towers)
            if (FMath::Square(X-T.X)+FMath::Square(Y-T.Y)<FMath::Square(T.Depth+Margin)) return true;
        return false;
    }
}
