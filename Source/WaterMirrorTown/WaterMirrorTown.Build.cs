using UnrealBuildTool;
public class WaterMirrorTown : ModuleRules {
 public WaterMirrorTown(ReadOnlyTargetRules Target) : base(Target) {
  PCHUsage=PCHUsageMode.UseExplicitOrSharedPCHs;
  PublicDependencyModuleNames.AddRange(new string[]{"Core","CoreUObject","Engine","InputCore","EnhancedInput","Slate","SlateCore","UMG"});
  PrivateDependencyModuleNames.Add("EngineSettings");
 }
}
