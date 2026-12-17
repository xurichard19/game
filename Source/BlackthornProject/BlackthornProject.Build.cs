using UnrealBuildTool;

public class BlackthornProject : ModuleRules
{
    public BlackthornProject(ReadOnlyTargetRules target) : base(target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new[] {
            "Core", "CoreUObject", "Engine", "InputCore", "ProceduralMeshComponent"
        });
        PrivateDependencyModuleNames.AddRange(new[] { "RenderCore", "RHI", "AudioMixer", "NonRealtimeAudioRenderer",
            "MoviePlayer", "Slate", "SlateCore" });
        RuntimeDependencies.Add("$(ProjectDir)/docs/design/concepts/MarketBridge.png", StagedFileType.UFS);
        RuntimeDependencies.Add("$(ProjectDir)/docs/design/characters/BayHooves.wav", StagedFileType.UFS);
        if (target.bBuildEditor)
            PrivateDependencyModuleNames.AddRange(new[] { "MeshDescription", "StaticMeshDescription", "AssetRegistry",
                "SkeletalMeshDescription", "SkeletalMeshUtilitiesCommon", "AnimationCore" });
    }
}
