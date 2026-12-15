using UnrealBuildTool;

public class BlackthornProjectTarget : TargetRules
{
    public BlackthornProjectTarget(TargetInfo target) : base(target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.V8;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_9;
        ExtraModuleNames.Add("BlackthornProject");
    }
}
