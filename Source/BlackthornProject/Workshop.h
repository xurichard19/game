#pragma once
#include "CoreMinimal.h"
#include "UObject/Object.h"
#include "Workshop.generated.h"

class UMaterialInstanceDynamic;
class UAnimSequence;
struct FStreamableHandle;

namespace Masonry
{
    // Local transforms use the same metre units as the architectural survey.
    struct FWorkshop
    {
        TMap<FName,TArray<FTransform>> Models;
        TMap<FName,FTransform> Cast;
        void Add(FName Name, FVector Location, double Yaw=0., FVector Scale=FVector::OneVector)
        {
            Models.FindOrAdd(Name).Emplace(FRotator(0.,Yaw,0.).Quaternion(),Location*100.,Scale);
        }
        void Slope(FName Name,FVector Centre,FRotator Rotation,FVector Scale)
        {
            Models.FindOrAdd(Name).Emplace(Rotation.Quaternion(),Centre*100.,Scale);
        }
        void Prepare();
        void Submit(AActor* Owner, UMaterialInstanceDynamic* StoneMaterial, bool VisibleThisFrame=false);
    private:
        TSharedPtr<FStreamableHandle> TownAssets;
    };
}

// Called from the editor Python commandlet only. Runtime loads standard UStaticMesh packages.
UCLASS()
class UBlackthornForge : public UObject
{
    GENERATED_BODY()
public:
#if WITH_EDITOR
    UFUNCTION(BlueprintCallable, Category="Blackthorn")
    static bool BakeModel(const FString& Filename);
    UFUNCTION(BlueprintCallable, Category="Blackthorn")
    static bool BakeFigure(const FString& Filename);
    UFUNCTION(BlueprintCallable, Category="Blackthorn")
    static void FinishFigureTracks(UAnimSequence* Sequence);
#endif
};
