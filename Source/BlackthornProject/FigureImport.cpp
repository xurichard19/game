#include "FigureSteps.h"
#include "Workshop.h"

#if WITH_EDITOR
#include "Animation/Skeleton.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "ReferenceSkeleton.h"
#include "Serialization/MemoryReader.h"
#include "SkeletalMeshAttributes.h"
#include "StaticToSkeletalMeshConverter.h"
#include "UObject/SavePackage.h"

namespace
{
    template<class T> T* FigureAsset(const FString& Name)
    {
        UPackage* Package=CreatePackage(*(TEXT("/Game/Figures/")+Name));
        Package->MarkAsFullyLoaded();
        return NewObject<T>(Package,*Name,RF_Public|RF_Standalone);
    }

    bool StoreFigure(UObject* Object)
    {
        auto* Package=Object->GetOutermost();
        FAssetRegistryModule::AssetCreated(Object);
        Object->MarkPackageDirty();
        FSavePackageArgs Options;
        Options.TopLevelFlags=RF_Public|RF_Standalone;
        FString Path=FPackageName::LongPackageNameToFilename(Package->GetName(),FPackageName::GetAssetPackageExtension());
        return UPackage::SavePackage(Package,Object,*Path,Options);
    }
}

bool UBlackthornForge::BakeFigure(const FString& Filename)
{
    // The static source still owns the normals, UV seams and finish codes.
    // Read weights on its unsplit point IDs, before the GPU vertices split.
    TArray<uint8> Buffer;
    if(!FFileHelper::LoadFileToArray(Buffer,*Filename)) return false;
    FMemoryReader File(Buffer);
    int32 Magic,Count,Bones,Idle,Walk,Poses;
    float Stride;
    File << Magic << Count << Bones << Idle << Walk << Poses << Stride;
    if(Magic!=0x31525442 || Count<1 || Bones<1 || Bones>96 || Idle<2 || Walk<2 || Poses<1 ||
       28LL+48LL*Bones+8LL*Count+28LL*Bones*(int64(Idle)+Walk+Poses)!=File.TotalSize()) return false;
    const FString Name=FPaths::GetBaseFilename(Filename);
    UStaticMesh* Static=LoadObject<UStaticMesh>(nullptr,*(TEXT("/Game/Workshop/")+Name+TEXT(".")+Name));
    FMeshDescription Desc;
    if(!Static || !Static->CloneMeshDescription(0,Desc) || Desc.Vertices().Num()!=Count)
    {
        UE_LOG(LogTemp,Error,TEXT("FIGURE_SOURCE %s expected %d points, got %d"),*Name,Count,Desc.Vertices().Num());
        return false;
    }
    USkeleton* Skeleton=FigureAsset<USkeleton>(Name+TEXT("_Skeleton"));
    USkeletalMesh* Body=FigureAsset<USkeletalMesh>(Name+TEXT("_Body"));
    UFigureSteps* Steps=FigureAsset<UFigureSteps>(Name+TEXT("_Steps"));
    FReferenceSkeleton Ref;
    {
        FReferenceSkeletonModifier Edit(Ref,Skeleton);
        for(int32 I=0;I<Bones;++I)
        {
            ANSICHAR Label[33]={};
            File.Serialize(Label,32);
            int32 Parent;
            float X,Y,Z;
            File << Parent << X << Y << Z;
            if(Parent>=I || (I==0 ? Parent!=-1 : Parent<0)) return false;
            FString Text(ANSI_TO_TCHAR(Label));
            Edit.Add(FMeshBoneInfo(*Text,Text,Parent),FTransform(FVector(X,Y,Z)*100.));
        }
    }
    FSkeletalMeshAttributes Attr(Desc);
    Attr.Register(true);
    auto Skin=Attr.GetVertexSkinWeights();
    for(int32 I=0;I<Count;++I)
    {
        uint8 Ids[4],Values[4];
        File.Serialize(Ids,4);
        File.Serialize(Values,4);
        UE::AnimationCore::FBoneWeight Weights[4];
        int32 Used=0;
        for(int J=0;J<4;++J)
        {
            if(Ids[J]>=Bones) return false;
            if(Values[J]) Weights[Used++]=UE::AnimationCore::FBoneWeight(Ids[J],Values[J]/255.f);
        }
        if(!Used) return false;
        Skin.Set(FVertexID(I),MakeArrayView(Weights,Used));
    }
    Steps->IdleFrames=Idle;
    Steps->WalkFrames=Walk;
    Steps->Carvings=Poses;
    Steps->Stride=Stride;
    Steps->Samples.Reserve((Idle+Walk+Poses)*Bones);
    while(File.Tell()<File.TotalSize())
    {
        float X,Y,Z,A,B,C,D;
        File << X << Y << Z << A << B << C << D;
        FTransform T(FQuat(A,B,C,D).GetNormalized(),FVector(X,Y,Z)*100.);
        if(File.IsError() || T.ContainsNaN()) return false;
        Steps->Samples.Add(T);
    }
    TArray<FSkeletalMaterial> Materials;
    for(const auto& M:Static->GetStaticMaterials())
        Materials.Emplace(M.MaterialInterface.Get(),true,false,M.MaterialSlotName,M.MaterialSlotName);
    const FMeshDescription* Source=&Desc;
    FStaticToSkeletalMeshConverter::FInitializationParams Params;
    Params.Materials=Materials;
    Params.bRecomputeNormals=true;
    Params.bRecomputeTangents=true;
    Body->SetSkeleton(Skeleton);
    Body->SetHasVertexColors(true);
    if(!FStaticToSkeletalMeshConverter::InitializeSkeletalMeshFromMeshDescriptions(
         Body,MakeArrayView(&Source,1),Ref,Params)) return false;
    if(!Skeleton->MergeAllBonesToBoneTree(Body)) return false;
    Steps->Body=Body;
    UE_LOG(LogTemp,Display,TEXT("FIGURE_SKIN %s points=%d bones=%d frames=%d"),*Name,Count,Bones,Idle+Walk+Poses);
    return StoreFigure(Skeleton) && StoreFigure(Body) && StoreFigure(Steps);
}
#endif
