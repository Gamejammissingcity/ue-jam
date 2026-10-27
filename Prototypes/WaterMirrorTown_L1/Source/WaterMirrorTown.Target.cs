using UnrealBuildTool;
public class WaterMirrorTownTarget : TargetRules {
 public WaterMirrorTownTarget(TargetInfo Target) : base(Target) { Type=TargetType.Game; DefaultBuildSettings=BuildSettingsVersion.Latest; ExtraModuleNames.Add("WaterMirrorTown"); }
}
