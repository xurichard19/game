#pragma once

#include "CoreMinimal.h"

// The street and the room use the same surveyed sill at the front of the house.
enum class EWyndHome : uint8
{
    Inn, Cooper, Armory, Weaver, Chandler, Fisher, Mender, Spinner, Brewhouse, NetLoft,
    Laundress, RagLoft, Smoker, Ripper,
    Saltwife, Cobbler, Carter, Charwoman, Widow, Potter, Tallow, Trapper,
    Lodging, Sailmaker, SpinnerLoft, Count
};

struct FWyndDoor
{
    FVector Sill;
    FVector Out;
    EWyndHome Home;
    bool Passage=false;
    FVector RoomScale=FVector::OneVector;
    int32 Variant=0;
    int32 Household=0;
    int32 LeafIndex=INDEX_NONE;
    static constexpr double Reveal=.48;
    static constexpr double Opening=.634;
    const TCHAR* Prompt() const;
    double Jamb() const;
    double HalfWidth() const;
    double Depth() const;
    bool InClose() const { return Home>=EWyndHome::Laundress; }
    bool HasGarret() const
    {
        return Home==EWyndHome::Inn || Home==EWyndHome::Cooper ||
               Home==EWyndHome::Weaver || Home==EWyndHome::NetLoft || Home==EWyndHome::RagLoft ||
               Home==EWyndHome::Lodging || Home==EWyndHome::Sailmaker || Home==EWyndHome::SpinnerLoft;
    }
    FVector Threshold() const { return Sill-Out*Reveal; }
    FVector Inside(double X,double Y,double Z) const
    {
        return Sill-Out*(Reveal+X*RoomScale.X)+(FVector::UpVector^Out)*((Jamb()-Y)*RoomScale.Y)
            +FVector::UpVector*(Z*RoomScale.Z);
    }
    FVector Local(FVector WorldMetres) const
    {
        const FVector Delta=WorldMetres-Sill;
        return FVector((-(Delta|Out)-Reveal)/RoomScale.X,
            Jamb()-(Delta|(FVector::UpVector^Out))/RoomScale.Y,Delta.Z/RoomScale.Z);
    }
    FRotator View(double Pitch,double Yaw) const { return FRotator(Pitch,(-Out).Rotation().Yaw+Yaw,0.); }
};
