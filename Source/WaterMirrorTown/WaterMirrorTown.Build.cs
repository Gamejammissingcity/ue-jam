using UnrealBuildTool;
public class WaterMirrorTown : ModuleRules {
 public WaterMirrorTown(ReadOnlyTargetRules Target) : base(Target) {
  PCHUsage=PCHUsageMode.UseExplicitOrSharedPCHs;
  PublicDependencyModuleNames.AddRange(new string[]{"Core","CoreUObject","Engine","InputCore","EnhancedInput","Slate","SlateCore","UMG","Niagara"});
  PrivateDependencyModuleNames.Add("EngineSettings");
  if (Target.bBuildEditor) PrivateDependencyModuleNames.AddRange(new string[]{"NiagaraEditor","UnrealEd"});
 }
}
