#include "FigureSteps.h"
#include "Workshop.h"

#if WITH_EDITOR
#include "Animation/AnimSequence.h"
#include "Animation/AnimData/IAnimationDataController.h"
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
#include "StaticMeshAttributes.h"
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

bool UFigurePaving::AddSurface(const FString& Name,const FVector& Origin,int32 W,int32 Depth)
{
    auto* Mesh=LoadObject<UStaticMesh>(nullptr,*FString::Printf(TEXT("/Game/Workshop/%s.%s"),*Name,*Name));
    FMeshDescription Desc;
    if(!Mesh || !Mesh->CloneMeshDescription(0,Desc)) return false;
    const int32 Base=Heights.Num();
    Heights.AddUninitialized(W*Depth);
    int16* Grid=Heights.GetData()+Base;
    std::fill_n(Grid,W*Depth,MIN_int16);
    const FStaticMeshAttributes Attr(Desc);
    const auto Positions=Attr.GetVertexPositions();
    for(FTriangleID Tri:Desc.Triangles().GetElementIDs())
    {
        const auto Ids=Desc.GetTriangleVertices(Tri);
        auto At=[&](int32 I){return FVector(Positions[Ids[I]])*.01-Origin;};
        const FVector A=At(0),B=At(1),C=At(2);
        const FVector U=B-A,V=C-A;
        const double D=U.X*V.Y-U.Y*V.X;
        if(FMath::Abs(D)<1.e-10) continue;
        const FVector Lo=A.ComponentMin(B).ComponentMin(C)/Spacing;
        const FVector Hi=A.ComponentMax(B).ComponentMax(C)/Spacing;
        for(int32 Y=FMath::Max(0,FMath::CeilToInt(Lo.Y));Y<=FMath::Min(Depth-1,FMath::FloorToInt(Hi.Y));++Y)
        for(int32 X=FMath::Max(0,FMath::CeilToInt(Lo.X));X<=FMath::Min(W-1,FMath::FloorToInt(Hi.X));++X)
        {
            const double Dx=X*Spacing-A.X,Dy=Y*Spacing-A.Y;
            const double S=(Dx*V.Y-Dy*V.X)/D,T=(Dy*U.X-Dx*U.Y)/D;
            if(S<-.000001 || T<-.000001 || S+T>1.000001) continue;
            int16& H=Grid[Y*W+X];
            H=FMath::Max(H,int16(FMath::RoundToInt(1000.*(A.Z+S*U.Z+T*V.Z))));
        }
    }
    int32 Hits=0;
    for(int32 I=0;I<W*Depth;++I) Hits+=Grid[I]!=MIN_int16;
    UE_LOG(LogTemp,Display,TEXT("FIGURE_SURFACE %s samples=%d"),*Name,Hits);
    return Hits>=W*Depth*.85;
}

bool UFigurePaving::BakePaving()
{
    auto* Bed=FigureAsset<UFigurePaving>(TEXT("WyndFooting"));
    Bed->Heights.Reset();
    // Rasterise the actual top surfaces once. The render mesh is Nanite,
    // and the smooth player ramp has neither the nosings nor the ruts.
    for(const FString Name:{TEXT("ValePaveA"),TEXT("ValePaveB"),TEXT("ValeWyndSteps")})
        if(!Bed->AddSurface(Name,FVector(Name==TEXT("ValeWyndSteps")?0.:-2.,-3.25,0.))) return false;
    return StoreFigure(Bed);
}

bool UFigurePaving::BakeBridge()
{
    // From the burgh end to the player spawn, then the two individual tread patterns.
    auto* Bed=FigureAsset<UFigurePaving>(TEXT("VillageFooting"));
    Bed->Heights.Reset();
    for(int32 Strip=0;Strip<BridgeStrips;++Strip)
    {
        const FVector Origin(-.5*(Columns-1)*Spacing,BridgeStart+Strip*(Rows-1)*Spacing,0.);
        if(!Bed->AddSurface(TEXT("ValeMarketBridge"),Origin)) return false;
    }
    for(const TCHAR* Tile:{TEXT("ValeTreadA"),TEXT("ValeTreadB")})
        if(!Bed->AddSurface(Tile,FVector(-.20,-1.98,0.),TreadWidth,TreadRows)) return false;
    return StoreFigure(Bed);
}

void UBlackthornForge::FinishFigureTracks(UAnimSequence* Sequence)
{
    // NotifyPopulated copies the source sample rate to the platform target
    // before compression. The Python data controller exposes only the edits.
    if(Sequence) Sequence->GetController().NotifyPopulated();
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
    // Stationary rigs supply an idle loop. Their look and turn poses are
    // solved against the player in game and have no locomotion tracks.
    const bool IdleOnly=Walk==0 && Poses==0 && Stride==0.f;
    if(Magic!=0x31525442 || Count<1 || Bones<1 || Bones>96 || Idle<2 || (!IdleOnly && (Walk<2 || Poses<1)) ||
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
