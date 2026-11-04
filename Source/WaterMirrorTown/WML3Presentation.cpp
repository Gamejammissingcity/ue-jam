#include "WML3Maze.h"
#include "NiagaraComponent.h"
#include "NiagaraFunctionLibrary.h"
#include "NiagaraSystem.h"
#include "Misc/App.h"
#include "NiagaraSystemInstanceController.h"
#include "NiagaraSystemInstance.h"
#include "NiagaraEmitterInstance.h"
#include "NiagaraEmitterHandle.h"
#include "NiagaraSceneProxy.h"
#include "NiagaraSystemRenderData.h"
#include "NiagaraDataSet.h"
#include "NiagaraRibbonRendererProperties.h"
#include "NiagaraSpriteRendererProperties.h"
#include "Materials/MaterialInterface.h"

#if WITH_EDITOR
#include "NiagaraEmitter.h"
#include "NiagaraEditorUtilities.h"
#include "NiagaraGraph.h"
#include "NiagaraNodeFunctionCall.h"
#include "NiagaraParameterMapHistory.h"
#include "NiagaraScript.h"
#include "NiagaraCommon.h"
#include "NiagaraRibbonRendererProperties.h"
#include "Materials/MaterialInterface.h"
#include "NiagaraScriptSource.h"
#include "NiagaraSystemFactoryNew.h"
#include "ViewModels/Stack/NiagaraParameterHandle.h"
#include "ViewModels/Stack/NiagaraStackGraphUtilities.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "HAL/FileManager.h"
#include "UObject/SavePackage.h"
#endif

namespace
{
constexpr TCHAR SealSystemPath[] = TEXT("/Game/WaterMirrorTown/Effects/NS_SealChain.NS_SealChain");
}

void AWML3MazeDirector::UpdateSealLinks()
{
 if (!Quest) return;
 auto* Mirror = Quest->Find("M7");
 if (!Mirror) return;
 if (SealLinks.Num() != 3) SealLinks.SetNum(3);
 if (SealLinks.Contains(nullptr))
 {
  auto* System = LoadObject<UNiagaraSystem>(nullptr, SealSystemPath);
  if (!System) return;
  for (int32 Index = 1; Index <= 3; ++Index)
  {
   if (SealLinks[Index - 1]) continue;
   auto* Node = Block(FName(*FString::Printf(TEXT("N%d"), Index)));
   if (!Node) continue;
   auto* Link = NewObject<UNiagaraComponent>(this);
   AddInstanceComponent(Link);
   Link->SetAutoActivate(false);
   Link->SetAutoDestroy(false);
   Link->SetAsset(System);
   Link->RegisterComponent();
   Link->SetVariableVec3(TEXT("User.ChainStart"), Node->GetActorLocation());
   // StaticBeam interprets Beam End as an offset from Beam Start.
   Link->SetVariableVec3(TEXT("User.ChainEnd"), Mirror->GetActorLocation()-Node->GetActorLocation());
   FBox Bounds(ForceInit);
   Bounds += Node->GetActorLocation();
   Bounds += Mirror->GetActorLocation();
   Link->SetSystemFixedBounds(Bounds.ExpandBy(150));
   SealLinks[Index - 1] = Link;
  }
 }
 for (int32 Index = 0; Index < SealLinks.Num(); ++Index)
 {
  auto* Link = SealLinks[Index].Get();
  if (!Link) continue;
  const FName Flag(*FString::Printf(TEXT("L3_N%d"), Index + 1));
  const bool bVisible = Quest->World == EWMWorld::Reality && !Has(Flag) && !Has("L3_M7Unlocked");
  if (bVisible && !Link->IsActive()) Link->Activate(true);
  else if (!bVisible && Link->IsActive()) Link->DeactivateImmediate();
  Link->SetVisibility(bVisible);
 }
}

float AWML3MazeDirector::GetCloudTimerSeconds() const
{
 float Remaining = TNumericLimits<float>::Max();
 for (const auto* Piece : Blocks)
  if (IsValid(Piece) && Piece->bTimed && Piece->bEnabled && Piece->Expiry > Clock)
   Remaining = FMath::Min(Remaining, Piece->Expiry - Clock);
 return Remaining == TNumericLimits<float>::Max() ? 0.f : Remaining;
}

float AWML3MazeDirector::GetCloudTimerFraction() const
{
 float Remaining = TNumericLimits<float>::Max();
 float Duration = 1.f;
 for (const auto* Piece : Blocks)
 {
  if (!IsValid(Piece) || !Piece->bTimed || !Piece->bEnabled || Piece->Expiry <= Clock) continue;
  const float TimeLeft = Piece->Expiry - Clock;
  if (TimeLeft < Remaining) { Remaining = TimeLeft; Duration = Piece->Lifetime; }
 }
 return Remaining == TNumericLimits<float>::Max() ? 0.f : FMath::Clamp(Remaining / FMath::Max(.01f, Duration), 0.f, 1.f);
}

bool AWML3MazeDirector::SealLinksMatchState() const
{
 if (!Quest || SealLinks.Num() != 3) return false;
 for (int32 Index = 0; Index < SealLinks.Num(); ++Index)
 {
  const auto* Link = SealLinks[Index].Get();
  const FName Flag(*FString::Printf(TEXT("L3_N%d"), Index + 1));
  const bool bExpected = Quest->World == EWMWorld::Reality && !Has(Flag) && !Has("L3_M7Unlocked");
  if (!IsValid(Link) || !Link->GetAsset() || !Link->GetAsset()->IsValid() ||
      Link->IsVisible() != bExpected || Link->IsActive() != bExpected) return false;
 }
 return true;
}

bool AWML3MazeDirector::ValidateSealRendering()
{
 bool Valid=SealLinksMatchState();
 for(const auto& Link:SealLinks)
 {
  auto* C=Link.Get();
  if(!C||!C->IsActive())continue;
  UE_LOG(LogTemp,Display,TEXT("SEAL_RENDER %s registered=%d state=%d proxy=%p rendering=%d shouldRender=%d ownerHidden=%d"),
   *C->GetName(),C->IsRegistered(),C->IsRenderStateCreated(),C->GetSceneProxy(),C->GetRenderingEnabled(),C->ShouldRender(),IsHidden());
  Valid&=C->GetSceneProxy()!=nullptr&&C->GetRenderingEnabled()&&C->ShouldRender();
  if(auto* Proxy=static_cast<FNiagaraSceneProxy*>(C->GetSceneProxy()))if(auto* RenderData=Proxy->GetSystemRenderData())
   UE_LOG(LogTemp,Display,TEXT("SEAL_RENDERDATA enabled=%d renderers=%d"),RenderData->IsRenderingEnabled_GT(),RenderData->GetNumRenderers());
  auto Controller=C->GetSystemInstanceController();
  if(!Controller.IsValid()){Valid=false;continue;}
  Controller->WaitForConcurrentTickAndFinalize(true);
  auto* Instance=Controller->GetSystemInstance_Unsafe();
  if(!Instance){Valid=false;continue;}
  for(const auto& E:Instance->GetEmitters())
  {
   const auto* Buffer=E->GetParticleData().GetCurrentData();
   const int32 Count=Buffer?Buffer->GetNumInstances():0;
   UE_LOG(LogTemp,Display,TEXT("SEAL_EMITTER %s waitPSO=%d particles=%d dataInitialized=%d"),
    *E->GetEmitterHandle().GetName().ToString(),E->IsWaitingForPSOCaching(),Count,E->GetParticleData().IsInitialized());
   Valid&=!E->IsWaitingForPSOCaching()&&Count>=2&&E->GetRenderer(0)!=nullptr;
   for(int32 I=0;const auto* Properties=E->GetRenderer(I);++I)if(const auto* R=Cast<UNiagaraRibbonRendererProperties>(Properties))
   {
    int32 Enabled=-1;
    const auto& Binding=R->RendererEnabledBinding.GetParamMapBindableVariable();
    if(Binding.IsValid())if(const uint8* Value=E->GetRendererBoundVariables().GetParameterData(Binding))
     Enabled=reinterpret_cast<const FNiagaraBool*>(Value)->GetValue()?1:0;
    UE_LOG(LogTemp,Display,TEXT("SEAL_RIBBON enabled=%d active=%d enabledBinding=%s value=%d position=%d orderFloat=%d orderInt=%d width=%d material=%s"),
     R->GetIsEnabled(),R->GetIsActive(),*Binding.GetName().ToString(),Enabled,R->PositionDataSetAccessor.IsValid(),
     R->RibbonLinkOrderFloatAccessor.IsValid(),R->RibbonLinkOrderInt32Accessor.IsValid(),R->SizeDataSetAccessor.IsValid(),*GetPathNameSafe(R->Material));
    Valid&=R->GetIsActive()&&Enabled!=0&&R->PositionDataSetAccessor.IsValid()&&
     (R->RibbonLinkOrderFloatAccessor.IsValid()||R->RibbonLinkOrderInt32Accessor.IsValid())&&R->SizeDataSetAccessor.IsValid()&&R->Material;
   }
  }
 }
 return Valid;
}

bool AWML3MazeDirector::BuildSealEffectAsset()
{
#if WITH_EDITOR
 auto* System = LoadObject<UNiagaraSystem>(nullptr, SealSystemPath);
 const bool bNew = !System;
 const FString PackageName = TEXT("/Game/WaterMirrorTown/Effects/NS_SealChain");
 auto* Package = bNew ? CreatePackage(*PackageName) : System->GetOutermost();
 if (bNew)
 {
  auto* Template = LoadObject<UNiagaraEmitter>(nullptr,
   TEXT("/Niagara/DefaultAssets/Templates/Emitters/StaticBeam.StaticBeam"));
  if (!Template) { UE_LOG(LogTemp,Error,TEXT("L3_SEAL_BUILD template missing")); return false; }
  System = NewObject<UNiagaraSystem>(Package, TEXT("NS_SealChain"), RF_Public | RF_Standalone);
  UNiagaraSystemFactoryNew::InitializeSystem(System, true);
  FNiagaraEditorUtilities::AddEmitterToSystem(*System, *Template, Template->GetExposedVersion().VersionGuid);
 }
 int32 BoundInputs = 0;
 int32 SpawnInputs = 0;
 for (auto& Handle : System->GetEmitterHandles())
 {
  auto* Data = Handle.GetEmitterData();
  auto* Source = Data ? Cast<UNiagaraScriptSource>(Data->GraphSource) : nullptr;
  if (!Source || !Source->NodeGraph) { UE_LOG(LogTemp,Error,TEXT("L3_SEAL_BUILD emitter graph missing")); return false; }
  Data->bLocalSpace = false;
  // Remove the temporary sprite diagnostic renderer; the seal is a ribbon.
  const auto Renderers = Data->GetRenderers();
  for (auto* Renderer : Renderers)
   if (Cast<UNiagaraSpriteRendererProperties>(Renderer))
    Handle.GetInstance().Emitter->RemoveRenderer(Renderer, Handle.GetInstance().Version);
  for (auto* Renderer : Data->GetRenderers())
   if (auto* Ribbon=Cast<UNiagaraRibbonRendererProperties>(Renderer))
   {
    Ribbon->SetIsEnabled(true);
    Ribbon->FacingMode=ENiagaraRibbonFacingMode::Screen;
    Ribbon->bUseGPUInit=false;
    Ribbon->Material=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/WaterMirrorTown/Effects/M_SealChain.M_SealChain"));
    Ribbon->MaterialUserParamBinding.Parameter.SetName(NAME_None);
    if(!Ribbon->Material){UE_LOG(LogTemp,Error,TEXT("L3_SEAL_BUILD chain material missing"));return false;}
   }
  TArray<UNiagaraNodeFunctionCall*> Modules;
  Source->NodeGraph->GetNodesOfClass(Modules);
  for (auto* Module : Modules)
  {
   UE_LOG(LogTemp,Display,TEXT("L3_SEAL_BUILD module %s"),*Module->GetFunctionName());
   const FString FunctionName=Module->GetFunctionName();
   const bool bBeam=FunctionName.Contains(TEXT("BeamEmitterSetup"));
   const bool bSpawn=FunctionName.Contains(TEXT("SpawnBurst_Instantaneous"));
   const bool bInitialize=FunctionName.Contains(TEXT("InitializeParticle"));
   const bool bWidth=FunctionName==TEXT("BeamWidth");
   const bool bParticleState=FunctionName==TEXT("ParticleState");
   if(bSpawn||bParticleState)
   {
    TArray<UEdGraphPin*> Switches;TSet<UEdGraphPin*> Hidden;
    FCompileConstantResolver Resolver(Handle.GetInstance(),FNiagaraStackGraphUtilities::GetOutputNodeUsage(*Module));
    FNiagaraStackGraphUtilities::GetStackFunctionStaticSwitchPins(*Module,Switches,Hidden,Resolver);
    for(auto* Switch : Switches)
    {
     FString Name=Switch->PinName.ToString();Name.ReplaceInline(TEXT(" "),TEXT(""));
     if(Name.EndsWith(TEXT("KillParticlesWhenLifetimeHasElapsed")))Switch->DefaultValue=TEXT("false");
     else if(Name.EndsWith(TEXT("UseLoopCountLimit")))Switch->DefaultValue=TEXT("true");
     else continue;
     Module->PinDefaultValueChanged(Switch);
     UE_LOG(LogTemp,Display,TEXT("L3_SEAL_BUILD switch %s=%s"),*Name,*Switch->DefaultValue);
    }
   }
   if (!bBeam&&!bSpawn&&!bInitialize&&!bWidth) continue;
   TArray<FNiagaraVariable> Inputs;
   FNiagaraStackGraphUtilities::GetStackFunctionInputs(*Module, Inputs,
    FCompileConstantResolver(Handle.GetInstance(), ENiagaraScriptUsage::EmitterSpawnScript),
    FNiagaraStackGraphUtilities::ENiagaraGetStackFunctionInputPinsOptions::ModuleInputsOnly);
   for (const auto& Input : Inputs)
   {
    const FString Name = FNiagaraParameterHandle(Input.GetName()).GetName().ToString();
    UE_LOG(LogTemp,Display,TEXT("L3_SEAL_BUILD input %s (%s)"),*Name,*Input.GetType().GetName());
    FString CompactName=Name;CompactName.ReplaceInline(TEXT(" "),TEXT(""));
    const bool bEndpoint=bBeam&&(Name==TEXT("Beam Start")||Name==TEXT("Beam End"));
    const bool bSpawnCount=bSpawn&&CompactName==TEXT("SpawnCount");
    const bool bLifetime=bInitialize&&CompactName==TEXT("Lifetime");
    const bool bLoopLimit=bSpawn&&CompactName==TEXT("LoopCountLimit");
    const bool bBeamWidth=bWidth&&CompactName==TEXT("BeamWidth");
    if (!bEndpoint&&!bSpawnCount&&!bLifetime&&!bLoopLimit&&!bBeamWidth) continue;
    const FName UserName=bEndpoint?(Name==TEXT("Beam Start")?TEXT("User.ChainStart"):TEXT("User.ChainEnd")):
     bSpawnCount?TEXT("User.ChainParticles"):bLoopLimit?TEXT("User.ChainLoopLimit"):
     bBeamWidth?TEXT("User.ChainWidth"):TEXT("User.ChainLifetime");
    const FNiagaraVariable UserParameter(Input.GetType(), UserName);
    System->GetExposedParameters().AddParameter(UserParameter);
    if (bSpawnCount) System->GetExposedParameters().SetParameterValue<int32>(64,UserParameter);
    if (bLifetime) System->GetExposedParameters().SetParameterValue<float>(5.f,UserParameter);
    if (bLoopLimit) System->GetExposedParameters().SetParameterValue<int32>(1,UserParameter);
    if (bBeamWidth) System->GetExposedParameters().SetParameterValue<float>(20.f,UserParameter);
    const auto Aliased = FNiagaraParameterHandle::CreateAliasedModuleParameterHandle(
     FNiagaraParameterHandle(Input.GetName()), Module);
    // Match Niagara's editor when changing a constant input to a user binding:
    // the template's rapid-iteration value must not survive as an override.
    const auto Usage = FNiagaraStackGraphUtilities::GetOutputNodeUsage(*Module);
    const FString EmitterName = Handle.GetInstance().Emitter->GetUniqueEmitterName();
    const FNiagaraVariable RapidInput(Input.GetType(), FName(*FNiagaraUtilities::CreateRapidIterationConstantName(
     Aliased.GetParameterHandleString(), *EmitterName, Usage)));
    TArray<UNiagaraScript*> Scripts;
    Data->GetScripts(Scripts, false);
    Scripts.AddUnique(System->GetSystemSpawnScript());
    Scripts.AddUnique(System->GetSystemUpdateScript());
    for (auto* Script : Scripts)
     if (Script && Script->RapidIterationParameters.RemoveParameter(RapidInput))
      Script->MarkScriptAndSourceDesynchronized(TEXT("L3 seal endpoint user binding"), FGuid());
    auto& Pin = FNiagaraStackGraphUtilities::GetOrCreateStackFunctionInputOverridePin(
     *Module, Aliased, Input.GetType(), FGuid(), FGuid());
    Pin.BreakAllPinLinks();
    FNiagaraStackGraphUtilities::SetLinkedParameterValueForFunctionInput(Pin, UserParameter, {});
    if(bEndpoint) ++BoundInputs;
    if(bSpawnCount) ++SpawnInputs;
   }
  }
 }
 if (BoundInputs != 2) { UE_LOG(LogTemp,Error,TEXT("L3_SEAL_BUILD expected 2 beam endpoints, bound %d"),BoundInputs); return false; }
 if (SpawnInputs != 1) { UE_LOG(LogTemp,Error,TEXT("L3_SEAL_BUILD expected one explicit particle count, bound %d"),SpawnInputs); return false; }
 System->RequestCompile(true);
 System->WaitForCompilationComplete(false, false);
 // NullRHI commandlets cannot render, so their IsReadyToRun() is always false.
 // Compilation must still succeed before saving; rendered validation also checks readiness.
 if (!System->IsValid() || System->HasOutstandingCompilationRequests() ||
     (FApp::CanEverRender() && !System->IsReadyToRun()))
 { UE_LOG(LogTemp,Error,TEXT("L3_SEAL_BUILD compiled system is invalid or not ready")); return false; }
 if (bNew) FAssetRegistryModule::AssetCreated(System);
 Package->MarkPackageDirty();
 const FString Filename = FPackageName::LongPackageNameToFilename(PackageName, FPackageName::GetAssetPackageExtension());
 IFileManager::Get().MakeDirectory(*FPaths::GetPath(Filename), true);
 FSavePackageArgs SaveArgs;
 SaveArgs.TopLevelFlags = RF_Public | RF_Standalone;
 SaveArgs.SaveFlags = SAVE_NoError;
 return UPackage::SavePackage(Package, System, *Filename, SaveArgs);
#else
 return false;
#endif
}
