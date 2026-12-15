#pragma once

#include "CoreMinimal.h"

// Each home is tied to one surveyed jamb. The occupied room sits directly
// over that plot above the chart's ground probe, aligned with the real door.
enum class EWyndHome : uint8
{
    Inn, Cooper, Armory, Weaver, Chandler, Fisher, Mender, Spinner, Brewhouse, NetLoft
};

struct FWyndDoor
{
    FVector Sill;
    FVector Out;
    EWyndHome Home;
    const TCHAR* Prompt() const;
    double Jamb() const;
    bool HasGarret() const
    {
        return Home==EWyndHome::Inn || Home==EWyndHome::Cooper ||
               Home==EWyndHome::Weaver || Home==EWyndHome::NetLoft;
    }
    FVector Inside(double X,double Y,double Z) const
    {
        return FVector(Sill.X,Sill.Y,730.)-X*Out+(FVector::UpVector^Out)*(Jamb()-Y)+Z*FVector::UpVector;
    }
    FRotator View(double Pitch,double Yaw) const { return FRotator(Pitch,(-Out).Rotation().Yaw+Yaw,0.); }
};
