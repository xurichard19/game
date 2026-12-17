#pragma once
#include "CoreMinimal.h"
#include "GroundsMesh.h"
#include "Survey.h"
#include "WyndRooms.h"
#include "Misc/Crc.h"
#include "Materials/MaterialInterface.h"

namespace Masonry
{
    using V = FVector;
    const V Z=V::UpVector, X=V::ForwardVector, Y=V::RightVector;
    const FColor Stone(118,111,104), Trim(156,145,128), Iron(37,33,32), Bark(62,51,42);
    // UV codes are shared with the material.
    enum EStyle { Wall=0, Ground=3, Wood=4 };

    // Geometry is authored in metres and submitted in a handful of mesh sections.
    struct Batch
    {
        TArray<V> Pos, Normals;
        TArray<int32> Indices;
        TArray<FVector2D> UV;
        TArray<FColor> Paint;

        void Reserve(int Vertices,int Triangles)
        {
            Pos.Reserve(Vertices);
            Normals.Reserve(Vertices);
            UV.Reserve(Vertices);
            Paint.Reserve(Vertices);
            Indices.Reserve(Triangles*3);
        }
        int32 Push(V P,V N,FColor C,int Code,double K=0.)
        {
            Normals.Add(N); UV.Emplace(Code,K); Paint.Add(C);
            return Pos.Add(P*100.);
        }
        void Triangle(V A,V B,V C,FColor Tint,int Code)
        {
            V N=V::CrossProduct(B-A,C-A).GetSafeNormal();
            int32 I=Push(A,N,Tint,Code);
            Push(B,N,Tint,Code); Push(C,N,Tint,Code);
            Indices.Append({I,I+2,I+1});
        }
        void Quad(V A,V B,V C,V D,FColor Tint,int Code=Wall)
        {
            V N=V::CrossProduct(B-A,C-A).GetSafeNormal();
            int32 I=Push(A,N,Tint,Code);
            Push(B,N,Tint,Code); Push(C,N,Tint,Code); Push(D,N,Tint,Code);
            Indices.Append({I,I+2,I+1,I,I+3,I+2});
        }
        // Local forward (U) and right (W) half axes, origin at centre of base.
        void Block(V P,V U,V W,double Height,FColor C,int Type=Wall)
        {
            V A=P-U-W,B=P+U-W,D=P-U+W,E=P+U+W,H=Z*Height;
            Quad(A,B,B+H,A+H,C,Type); Quad(B,E,E+H,B+H,C,Type);
            Quad(E,D,D+H,E+H,C,Type); Quad(D,A,A+H,D+H,C,Type);
            Quad(A+H,B+H,E+H,D+H,C,Type); Quad(A,D,E,B,C,Type);
        }
        void Box(V P,double Depth,double Width,double Height,FColor C,int Type=Wall)
        {
            Block(P,X*(Depth*.5),Y*(Width*.5),Height,C,Type);
        }
        void Rod(V A,V B,double R,double Top,FColor C,int Code,int Sides=10)
        {
            V Axis=(B-A).GetSafeNormal();
            V U=V::CrossProduct(Axis,FMath::Abs(Axis.Z)>.98?Y:Z).GetSafeNormal();
            V W=V::CrossProduct(Axis,U);
            V Prev=U;
            for(int I=1;I<=Sides;I++)
            {
                double T=2.*UE_DOUBLE_PI*I/Sides;
                V Dir=FMath::Cos(T)*U+FMath::Sin(T)*W;
                if(Top<.001) Triangle(A+Prev*R,A+Dir*R,B,C,Code);
                else Quad(A+Prev*R,A+Dir*R,B+Dir*Top,B+Prev*Top,C,Code);
                Prev=Dir;
            }
        }
        void Round(V P,double R,double H,FColor C,int Code=Wall,int Sides=24)
        {
            Rod(P,P+Z*H,R,R,C,Code,Sides);
            Rod(P+Z*H,P+Z*(H+.005),R,0,C,Code,Sides);
        }
        UGroundsMesh* Submit(AActor* Owner,UMaterialInterface* Material,bool Collision,bool Shadow=true,bool Landing=false,bool Invisible=false,float MaxDistance=0.f,FName Tag=NAME_None)
        {
            if(!Pos.Num()) return nullptr;
            FString Key;
            FName MeshName=NAME_None;
            if(Collision)
            {
                Key=FString::Printf(TEXT("Dun_%08X_%08X"),FCrc::MemCrc32(Pos.GetData(),Pos.Num()*sizeof(V)),
                    FCrc::MemCrc32(Indices.GetData(),Indices.Num()*sizeof(int32)));
                MeshName=MakeUniqueObjectName(Owner,UGroundsMesh::StaticClass(),FName(*Key));
            }
            auto* Mesh=NewObject<UGroundsMesh>(Owner,MeshName);
            Mesh->GeometryKey=Key;
            if(!Tag.IsNone()) Mesh->ComponentTags.Add(Tag);
            if (Landing) Mesh->ComponentTags.Add(TEXT("OpenGround"));
            Mesh->SetupAttachment(Owner->GetRootComponent());
            Mesh->SetMobility(EComponentMobility::Movable);
            Mesh->SetCastShadow(Shadow);
            if(MaxDistance>0.f) Mesh->SetCullDistance(MaxDistance);
            Mesh->SetHiddenInGame(Invisible);
            Mesh->SetCanEverAffectNavigation(false);
            Mesh->SetGenerateOverlapEvents(false);
            Mesh->SetCollisionObjectType(ECC_WorldStatic);
            Mesh->SetCollisionEnabled(Collision?ECollisionEnabled::QueryAndPhysics:ECollisionEnabled::NoCollision);
            Mesh->SetCollisionResponseToAllChannels(Collision?ECR_Block:ECR_Ignore);
            Mesh->bUseComplexAsSimpleCollision=true;
            Mesh->CreateMeshSection(0,Pos,Indices,Normals,UV,Paint,{},Collision);
            Mesh->SetMaterial(0,Material);
            Mesh->RegisterComponent();
            *this=Batch();
            return Mesh;
        }
    };

    struct FWorkshop;
    namespace Understory
    {
        inline bool InGorge(double North,double East)
        {
            return North>207. && North<365. && East>-100. && East<60.;
        }
        bool CliffCell(double North,double East);
        double FloorAt(double North,double East,V* Normal=nullptr);
    }
    void ValeTerrain(AActor* Owner,UMaterialInterface* Surface,UMaterialInterface* Lit,FWorkshop& Kit,
                     const TArray<Survey::FTownPlot>& Plots);
    void Headwaters(AActor* Owner,UMaterialInterface* River,FWorkshop& Kit);
    void Wilds(AActor* Owner,UMaterialInterface* Surface,UMaterialInterface* Leaves,FWorkshop& Kit,
               const TArray<Survey::FTownPlot>& Plots);

    // Imported detail never participates in the physics mesh. Keep walkable
    // treads separate from blocking walls for the map's landing test.
    struct FVale
    {
        FWorkshop& Kit;
        TArray<Survey::FTownPlot>& Plots;
        TArray<FVector>& Lights;
        Batch Floor,Blockers,Trim;
        TOptional<V> GalleryLight{};
        void Pave(V A,V B,double Width,bool Steps=false,bool Border=false);
        void WallRun(V A,V B,bool High=false);
        void Streets();
        void Crossings();
        void Landmarks();
        void Houses(TArray<FWyndDoor>& Doors);
        void Waysides(TArray<Survey::FTownPlot>& GroundPlans);
        void StreetLife();
    };
}
