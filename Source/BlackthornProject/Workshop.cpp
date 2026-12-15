#include "Workshop.h"
#include "FigureMovement.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "GameFramework/Actor.h"
#include "Engine/AssetManager.h"
#include "Engine/StreamableManager.h"

namespace
{
    FString ModelPath(const FString& Name)
    {
        return FString::Printf(TEXT("/Game/Workshop/%s.%s"),*Name,*Name);
    }
}

void Masonry::FWorkshop::Prepare()
{
    // Resolve the packages together so static mesh compilation can overlap
    // terrain and planting. Delaying the request until Submit stalls on each mesh.
    TArray<FSoftObjectPath> Paths;
    Paths.Reserve(Models.Num());
    for(const auto& Group:Models) Paths.Emplace(ModelPath(Group.Key.ToString()));
    TownAssets=UAssetManager::GetStreamableManager().RequestSyncLoad(MoveTemp(Paths));
}

void Masonry::FWorkshop::Submit(AActor* Owner,UMaterialInstanceDynamic* StoneMaterial)
{
    if(!Cast.IsEmpty()) UFigureMovement::OnWynd(Owner,Cast);
    int Count=0,Missing=0;
    for(auto& Group:Models)
    {
        const FString Name=Group.Key.ToString();
        auto* Mesh=LoadObject<UStaticMesh>(nullptr,*ModelPath(Name));
        if(!Mesh)
        {
            UE_LOG(LogTemp,Error,TEXT("BLACKTHORN_MISSING %s"),*Name);
            Missing++;
            continue;
        }
        auto* Parts=NewObject<UHierarchicalInstancedStaticMeshComponent>(Owner);
        Parts->SetupAttachment(Owner->GetRootComponent());
        Parts->SetMobility(EComponentMobility::Static);
        Parts->SetCanEverAffectNavigation(false);
        Parts->SetGenerateOverlapEvents(false);
        Parts->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Parts->SetStaticMesh(Mesh);
        // One instance shares the weather state across the whole town.
        for(int32 Slot=0; Slot<Mesh->GetStaticMaterials().Num(); ++Slot)
            if(Mesh->GetMaterial(Slot)==StoneMaterial->Parent)
                Parts->SetMaterial(Slot,StoneMaterial);
        const auto* Surface=Mesh->GetMaterial(0);
        const FName Material=Surface ? Surface->GetFName() : NAME_None;
        const auto Is=[&Name](std::initializer_list<const TCHAR*> Names)
        {
            for(const TCHAR* Candidate:Names) if(Name==Candidate) return true;
            return false;
        };
        const bool Pine=Name.StartsWith(TEXT("Pine"));
        const bool Fern=Name.StartsWith(TEXT("Fern")) || Name.StartsWith(TEXT("Sedge"));
        const bool Rock=Name.StartsWith(TEXT("MossRock"));
        const bool Gutter=Name.StartsWith(TEXT("ValeGutter"));
        const bool Tuft=Is({TEXT("WyndTuft"),TEXT("WyndLeaves")});
        const bool Underwood=Is({TEXT("ValeBent"),TEXT("ValeBracken"),TEXT("ValeHeather"),
            TEXT("ValeRoots"),TEXT("ValeDuff"),TEXT("ValeSward"),TEXT("ValeBogMyrtle")});
        const bool Small=Gutter || Tuft || Underwood || Name==TEXT("ValeGravel");

        // Simplify repeated geometry earlier without moving the outer draw limits.
        if(Pine || Fern || Rock || Underwood) Parts->SetLODDistanceScale(.55f);
        else if(Name.StartsWith(TEXT("ValeHouse")) || Name.StartsWith(TEXT("ValeCrag")) ||
                Name.StartsWith(TEXT("ValeWall")) || Name==TEXT("ValeTurret"))
            Parts->SetLODDistanceScale(.65f);

        if(Material==TEXT("M_Stores")) Parts->InstancingRandomSeed=97513;
        if(Pine || Is({TEXT("ValeFaceDyeLine"),TEXT("ValeFaceHouseLine")}))
        {
            // Keep shadows cached while the nearest needles and loose cloth move.
            Parts->SetWorldPositionOffsetDisableDistance(7500);
            Parts->ShadowCacheInvalidationBehavior=EShadowCacheInvalidationBehavior::Rigid;
        }
        if(Name.StartsWith(TEXT("Vale")) || Name.StartsWith(TEXT("Inn")) || Is({TEXT("Supper"),TEXT("MoonInn")}))
            Parts->SetCastContactShadow(false);
        if(Small) Parts->SetCastShadow(false);
        if(Small || Fern) Parts->SetAffectDistanceFieldLighting(false);

        if(Underwood) Parts->SetCullDistances(4400,6400);
        else if(Fern) Parts->SetCullDistances(6500,9800);
        else if(Rock) Parts->SetCullDistances(26000,42500);
        else if(Tuft) Parts->SetCullDistances(3300,5200);
        else if(Gutter || Is({TEXT("ValeShingle"),TEXT("ValeGravel")})) Parts->SetCullDistances(2700,4500);
        else if(Name.StartsWith(TEXT("ValeFace"))) Parts->SetCullDistances(8100,10800);
        else if(Name.StartsWith(TEXT("ValePave"))) Parts->SetCullDistances(10100,13900);
        else if(Name==TEXT("ValeRush")) Parts->SetCullDistances(6900,11100);
        else if(Is({TEXT("ValeCart"),TEXT("ValeStall"),TEXT("ValeWell"),TEXT("ValeSkiff"),TEXT("ValeLanding"),TEXT("ValeDavit")}))
            Parts->SetCullDistances(16700,22000);
        else if(Is({TEXT("ValeWoodpile"),TEXT("ValeCooper"),TEXT("ValeTrough")}))
            Parts->SetCullDistances(8200,11800);
        else if(Is({TEXT("ValeDrift"),TEXT("ValeSnag"),TEXT("ValeNurseLog")}))
            Parts->SetCullDistances(9600,14800);
        else if(Is({TEXT("WyndIvy"),TEXT("WyndUrn"),TEXT("Supper"),TEXT("InnGarden"),TEXT("InnStores")}))
            Parts->SetCullDistances(8500,10900);
        else if(Is({TEXT("WyndLantern"),TEXT("WyndPost"),TEXT("WyndRail")}))
            Parts->SetCullDistances(12000,16800);
        else if(Material==TEXT("M_Figures")) Parts->SetCullDistances(3600,4400);
        else if(Material==TEXT("M_Stores") || Material==TEXT("M_Bothy") || Material==TEXT("M_Armory"))
            Parts->SetCullDistances(1100,1500);
        Parts->AddInstances(Group.Value,false,false,false);
        Parts->RegisterComponent();
        Count+=Group.Value.Num();
    }
    TownAssets.Reset();
    UE_LOG(LogTemp,Display,TEXT("BLACKTHORN_KIT %d types, %d instances, %d missing"),Models.Num(),Count,Missing);
}

#if WITH_EDITOR
#include "AssetRegistry/AssetRegistryModule.h"
#include "MeshDescription.h"
#include "StaticMeshAttributes.h"
#include "StaticMeshOperations.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "Serialization/MemoryReader.h"
#include "UObject/SavePackage.h"
#include "StaticMeshCompiler.h"

bool UBlackthornForge::BakeModel(const FString& Filename)
{
    // The intermediate stream stores metre positions in UE order, UVs per corner,
    // and one material index and vertex tint per face. Generated by Workshop.py.
    TArray<uint8> Buffer;
    if(!FFileHelper::LoadFileToArray(Buffer,*Filename)) return false;
    FMemoryReader File(Buffer);
    uint32 Magic=0,Points=0,Faces=0,Slots=0;
    File << Magic << Points << Faces << Slots;
    // BTK2 stores visibility per point. BTK3 adds a finish byte per face so
    // a whole facade can share one slot without losing its full colour tint.
    const bool HasFinish=Magic==0x334b5442;
    const bool HasLight=HasFinish || Magic==0x324b5442;
    if((Magic!=0x314b5442 && !HasLight) || !Points || !Faces || !Slots || Slots>32 ||
        16LL+Slots*32LL+Points*(HasLight?13LL:12LL)+Faces*(HasFinish?41LL:40LL)!=Buffer.Num()) return false;
    FString Name=FPaths::GetBaseFilename(Filename);
    // Corresponding points in the three authored poses share the same
    // vertex indices before the engine splits seams and builds its LODs.
    // Pack the deltas once at import so the runtime needs a single hand.
    const bool Gauntlet=Name==TEXT("ValeHandLeft");
    TArray<FVector3f> Open,Carry;
    if(Gauntlet)
    {
        auto Target=[&](const TCHAR* Pose,TArray<FVector3f>& Positions)
        {
            TArray<uint8> Bytes;
            if(!FFileHelper::LoadFileToArray(Bytes,*(FPaths::GetPath(Filename)/Pose))) return false;
            FMemoryReader TargetFile(Bytes);
            uint32 Format=0,Count=0,Tris=0,Materials=0;
            TargetFile << Format << Count << Tris << Materials;
            if(Format!=0x334b5442 || Count!=Points || !Materials || Materials>32 ||
                16LL+Materials*32LL+Count*13LL+Tris*41LL!=Bytes.Num()) return false;
            TargetFile.Seek(16+32*Materials);
            Positions.Reserve(Count);
            for(uint32 I=0;I<Count;++I)
            {
                float X,Y,Z;
                TargetFile << X << Y << Z;
                Positions.Emplace(X*100.f,Y*100.f,Z*100.f);
            }
            return !TargetFile.IsError();
        };
        if(!Target(TEXT("ValeHandOpen.btk"),Open) || !Target(TEXT("ValeHandChange.btk"),Carry))
        {
            UE_LOG(LogTemp,Error,TEXT("Re-export the three matching left gauntlet poses together."));
            return false;
        }
    }
    FString PackageName=TEXT("/Game/Workshop/")+Name;
    UPackage* Package=CreatePackage(*PackageName);
    Package->FullyLoad();
    auto* Mesh=FindObject<UStaticMesh>(Package,*Name);
    const bool New=!Mesh;
    if(New) Mesh=NewObject<UStaticMesh>(Package,*Name,RF_Public|RF_Standalone);
    else
    {
        FStaticMeshCompilingManager::Get().FinishCompilation({Mesh});
        Mesh->PreEditChange(nullptr);
        Mesh->GetStaticMaterials().Reset();
        Mesh->SetNumSourceModels(0);
    }
    Mesh->SetLightMapCoordinateIndex(0);
    Mesh->SetAutoComputeLODScreenSize(false);
    FMeshDescription Desc;
    FStaticMeshAttributes Attr(Desc);
    Attr.Register();
    auto Positions=Attr.GetVertexPositions();
    auto UVs=Attr.GetVertexInstanceUVs();
    UVs.SetNumChannels(Gauntlet?5:HasFinish?2:1);
    auto Colors=Attr.GetVertexInstanceColors();
    auto SlotLabels=Attr.GetPolygonGroupMaterialSlotNames();
    TArray<FPolygonGroupID> Groups;
    for(uint32 Slot=0;Slot<Slots;Slot++)
    {
        ANSICHAR Label[33]={};
        File.Serialize(Label,32);
        FString MName=TEXT("M_")+FString(ANSI_TO_TCHAR(Label));
        FString Path=FString::Printf(TEXT("/Game/Materials/%s.%s"),*MName,*MName);
        auto* Material=LoadObject<UMaterialInterface>(nullptr,*Path);
        if(!Material) return false;
        FName SlotName(*MName);
        Mesh->GetStaticMaterials().Emplace(Material,SlotName,SlotName);
        const auto Group=Desc.CreatePolygonGroup();
        Groups.Add(Group);
        SlotLabels[Group]=SlotName;
    }
    Desc.ReserveNewVertices(Points);
    Desc.ReserveNewVertexInstances(Faces*3);
    Desc.ReserveNewTriangles(Faces);
    for(uint32 I=0;I<Points;I++)
    {
        float X,Y,Z;
        File << X << Y << Z;
        Positions[Desc.CreateVertex()]=FVector3f(X*100.f,Y*100.f,Z*100.f);
    }
    const uint8* Light=HasLight ? Buffer.GetData()+File.Tell() : nullptr;
    if(HasLight) File.Seek(File.Tell()+Points);
    for(uint32 I=0;I<Faces;I++)
    {
        uint8 Slot,R,G,Blue;
        File << Slot << R << G << Blue;
        uint8 Finish=0;
        if(HasFinish) File << Finish;
        if(Slot>=Slots) return false;
        FVertexInstanceID Instances[3];
        for(int C=0;C<3;C++)
        {
            uint32 Index;
            float U,V;
            File << Index << U << V;
            if(Index>=Points) return false;
            auto Id=Desc.CreateVertexInstance(FVertexID(Index));
            Instances[C]=Id;
            // The mesh builder encodes RGB as sRGB. Invert that step here
            // for BTK2's three data bytes, keeping old BTK1 tints unchanged.
            if(HasFinish)
            {
                const FLinearColor Tint=FLinearColor::FromSRGBColor(FColor(R,G,Blue));
                Colors[Id]=FVector4f(Tint.R,Tint.G,Tint.B,1.f);
                UVs.Set(Id,1,FVector2f(Finish,Light[Index]/255.f));
                if(Gauntlet)
                {
                    const FVector3f Origin=Positions[FVertexID(Index)];
                    const FVector3f A=Open[Index]-Origin,B=Carry[Index]-Origin;
                    UVs.Set(Id,2,FVector2f(A.X,A.Y));
                    UVs.Set(Id,3,FVector2f(A.Z,B.X));
                    UVs.Set(Id,4,FVector2f(B.Y,B.Z));
                }
            }
            else if (HasLight)
            {
                const FLinearColor Data=FLinearColor::FromSRGBColor(FColor(R,G,Light[Index]));
                Colors[Id]=FVector4f(Data.R,Data.G,Data.B,1.f);
            }
            else Colors[Id]=FVector4f(R/255.f,G/255.f,Blue/255.f,1.f);
            UVs.Set(Id,0,FVector2f(U,V));
        }
        Desc.CreateTriangle(Groups[Slot],MakeArrayView(Instances));
    }
    const FName FinishName=Mesh->GetStaticMaterials()[0].MaterialSlotName;
    const bool Stores=FinishName==TEXT("M_Stores") || Gauntlet;
    const bool Figure=FinishName==TEXT("M_Figures");
    const bool Home=FinishName==TEXT("M_Bothy") || FinishName==TEXT("M_Armory") || Stores;
    if(HasFinish && (Home || Figure || Name.StartsWith(TEXT("ValeHouse")) || Name.StartsWith(TEXT("ValeFace")) ||
                    Name.StartsWith(TEXT("ValeOrra")) || FinishName==TEXT("M_Keep") ||
                    Name==TEXT("ValeGallery") || Name==TEXT("MoonInn")))
    {
        // Keep weighted normals continuous over bevels, but split deep jambs
        // and folded lead where one face's tangent can become the next normal.
        FStaticMeshOperations::ComputeTriangleTangentsAndNormals(Desc);
        const auto Normals=Attr.GetTriangleNormals();
        auto Hard=Attr.GetEdgeHardnesses();
        const float Limit=FMath::Cos(FMath::DegreesToRadians(75.f));
        for(FEdgeID Edge:Desc.Edges().GetElementIDs())
        {
            const auto Tris=Desc.GetEdgeConnectedTriangleIDs(Edge);
            if(Tris.Num()==2 && (Normals[Tris[0]]|Normals[Tris[1]])<Limit)
                Hard[Edge]=true;
        }
    }
    const bool Pine=Name.StartsWith(TEXT("Pine"));
    // The cartway is assembled from hundreds of individually chipped stones.
    // Keep their finish IDs discrete when collapsing clusters at a distance.
    auto& Cluster=Mesh->GetNaniteSettings();
    Cluster.bEnabled=Name.StartsWith(TEXT("ValePave")) || Name==TEXT("ValeWyndSteps");
    if(Cluster.bEnabled)
    {
        Cluster.bLerpUVs=false;
        Cluster.bExplicitTangents=true;
    }
    const bool Small=Name.StartsWith(TEXT("Fern")) || Name.StartsWith(TEXT("Sedge"));
    const int Lods=Pine?4:(Faces>500?3:1);
    Mesh->SetNumSourceModels(Lods);
    for(int I=0;I<Lods;I++)
    {
        auto& Src=Mesh->GetSourceModel(I);
        Src.BuildSettings.bRecomputeNormals=true;
        Src.BuildSettings.bRecomputeTangents=true;
        Src.BuildSettings.bUseMikkTSpace=HasLight;
        Src.BuildSettings.bComputeWeightedNormals=HasFinish;
        Src.BuildSettings.bGenerateLightmapUVs=false;
        Src.BuildSettings.bRemoveDegenerates=true;
        Src.BuildSettings.bUseFullPrecisionUVs=true;
        Src.ReductionSettings.BaseLODModel=0;
        Src.ReductionSettings.PercentTriangles=I==0?1.f:(I==1?.48f:(I==2?(Pine?.17f:.19f):.057f));
        Src.ScreenSize.Default=I==0?1.f:(I==1?(Pine?.36f:(Small?.065f:.18f)):(I==2?(Pine?.155f:.035f):.055f));
        if(HasFinish && I>0)
        {
            Src.ScreenSize.Default=Home?(I==1?.098f:.036f):(I==1?.46f:.16f);
            if(Stores) Src.ScreenSize.Default=I==1?.063f:.022f;
            if(Figure) Src.ScreenSize.Default=I==1?.165f:.071f;
            // Keep the pierced silhouettes and turned lips of the close
            // fittings until they are actually small on screen.
            if(FinishName==TEXT("M_Keep") && (Name.StartsWith(TEXT("ValeSeat")) ||
               Name==TEXT("ValeStairSconce") || Name==TEXT("ValeFeastWheel") ||
               Name==TEXT("ValeFeastBoard") || Name==TEXT("ValeFeastSupper") ||
               Name==TEXT("ValeGaolWatch") || Name==TEXT("ValeGaolLamp")))
                Src.ScreenSize.Default=I==1?.215f:.084f;
            if(Name.StartsWith(TEXT("ValeHouse")) || Name.StartsWith(TEXT("ValePave")))
                Src.ReductionSettings.PercentTriangles=I==1?.32f:.085f;
        }
    }
    Mesh->CreateMeshDescription(0,MoveTemp(Desc));
    Mesh->CommitMeshDescription(0);
    Mesh->Build(true);
    FStaticMeshCompilingManager::Get().FinishCompilation({Mesh});
    if(New) FAssetRegistryModule::AssetCreated(Mesh);
    Mesh->MarkPackageDirty();
    FSavePackageArgs Save;
    Save.TopLevelFlags=RF_Public|RF_Standalone;
    Save.SaveFlags=SAVE_NoError;
    const FString Path=FPackageName::LongPackageNameToFilename(PackageName,FPackageName::GetAssetPackageExtension());
    bool Saved=UPackage::SavePackage(Package,Mesh,*Path,Save);
    UE_LOG(LogTemp,Display,TEXT("BLACKTHORN_BAKE %s %u faces %d levels saved %d"),*Name,Faces,Lods,int(Saved));
    return Saved;
}
#endif
