using UnrealBuildTool;
public class WaterMirrorTownEditorTarget : TargetRules {
 public WaterMirrorTownEditorTarget(TargetInfo Target) : base(Target) { Type=TargetType.Editor; DefaultBuildSettings=BuildSettingsVersion.Latest; ExtraModuleNames.Add("WaterMirrorTown"); }
}
