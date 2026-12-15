using UnrealBuildTool;

public class BlackthornProjectEditorTarget : TargetRules
{
    public BlackthornProjectEditorTarget(TargetInfo target) : base(target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.V8;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_9;
        ExtraModuleNames.Add("BlackthornProject");
    }
}
