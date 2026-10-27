using UnrealBuildTool;
public class JamAuthoring : ModuleRules
{
    public JamAuthoring(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new [] { "Core", "CoreUObject", "Engine" });
        PrivateDependencyModuleNames.AddRange(new [] { "UnrealEd", "BlueprintGraph", "Kismet", "KismetCompiler", "Json", "InputCore", "UMG", "EditorScriptingUtilities" });
    }
}
