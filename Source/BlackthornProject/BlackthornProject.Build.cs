using UnrealBuildTool;

public class BlackthornProject : ModuleRules
{
    public BlackthornProject(ReadOnlyTargetRules target) : base(target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new[] {
            "Core", "CoreUObject", "Engine", "InputCore", "ProceduralMeshComponent"
        });
        if (target.bBuildEditor)
            PrivateDependencyModuleNames.AddRange(new[] { "MeshDescription", "StaticMeshDescription", "AssetRegistry" });
    }
}
