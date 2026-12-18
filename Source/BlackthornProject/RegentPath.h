#pragma once
#include "CoreMinimal.h"

class UPrimitiveComponent;
class UWorld;

// Black Mere, on the dry eastern lip above the submerged shelf. Coordinates
// are feet in north, east and height metres, including the pursuit target.
struct FRegentPath
{
    static constexpr double N=230.75, E=-360.28, H=78.395;
    static constexpr double Yaw() {return -99.;}
    static FVector Origin() {return FVector(N,E,H);}
    static bool Inside(FVector Feet);
    static FVector Guard(FVector LastInsideFeet);
    UPrimitiveComponent* Self=nullptr;

    FVector Home(UWorld* World) const;
    double Floor(UWorld* World,FVector ApproxFeet) const;
    bool Clear(UWorld* World,FVector Feet,FVector TargetFeet) const;
    // Validate a direct grounded attack step or its full run-up. Only the
    // horizontal destination is requested. End is the actual cave bed.
    bool Lane(UWorld* World,FVector From,FVector Desired,FVector& End) const;
    // Local route across Black Mere to the stance behind the embedded sword.
    // Waypoints omit Start and include the grounded Goal on success.
    bool PlanRecovery(UWorld* World,FVector Start,FVector Goal,TArray<FVector>& Out) const;
    FVector RecoveryStep(UWorld* World,FVector From,FVector To,double Step) const;
    bool Leap(UWorld* World,FVector Start,FVector Desired,double ArcHeight,bool Overhead,FVector& Landing) const;
    double Crouch(FVector) const { return Duck; }
    // For a turn before the step, steer with Dt and advance with zero.
    FVector Steering(UWorld* World,FVector Feet,FVector TargetFeet,double Dt);
    FVector Advance(UWorld* World,FVector Feet,FVector TargetFeet,double StepMetres,double Dt);

private:
    FVector Aim=FVector::ZeroVector;
    FVector Destination=FVector::ZeroVector;
    double Replan=0.,Duck=0.,Recover=0.;
};
