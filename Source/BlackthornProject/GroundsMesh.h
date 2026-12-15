#pragma once
#include "CoreMinimal.h"
#include "ProceduralMeshComponent.h"
#include "GroundsMesh.generated.h"

// The editor can cache collision between launches. Name each surface by its actual
// geometry, including elevations, so an edit cannot reuse yesterday's physics mesh.
UCLASS()
class UGroundsMesh : public UProceduralMeshComponent
{
    GENERATED_BODY()
public:
    FString GeometryKey;
    virtual void GetMeshId(FString& OutMeshId) override { OutMeshId = GeometryKey; }
};
