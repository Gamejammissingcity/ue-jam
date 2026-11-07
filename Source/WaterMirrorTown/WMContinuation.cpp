#include "WMGameplay.h"
#include "WML2Cloud.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "EngineUtils.h"
#include "Misc/CommandLine.h"
#include "Misc/PackageName.h"

FName AWMDirector::LevelMap(int32 Level) {
 static const FName Maps[]={TEXT("/Game/WaterMirrorTown/Levels/L1/L1_BrokenBridge"),TEXT("/Game/WaterMirrorTown/Levels/L2/L2_Apothecary"),TEXT("/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze")};
 return Level>=1&&Level<=3?Maps[Level-1]:NAME_None;
}

FName AWMDirector::ResolveSceneMap(int32 Level,FName SavedMap) {
 const FName Formal=LevelMap(Level);
 if(Formal.IsNone())return NAME_None;
 if(SavedMap.IsNone()||SavedMap==Formal)return Formal;
 static const FName ArtTest=TEXT("/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration");
 return Level==1&&SavedMap==ArtTest?ArtTest:NAME_None;
}
FName AWMDirector::CurrentSceneMap() const {
 if(!GetWorld())return NAME_None;
 // Keep the full asset path while dropping the editor's PIE instance prefix.
 const FString Package=GetWorld()->GetOutermost()->GetName();
 const FString Map=FPackageName::GetLongPackagePath(Package)/UGameplayStatics::GetCurrentLevelName(this,true);
 return ResolveSceneMap(Chapter,FName(*Map));
}
FName AWMDirector::ResolveRestartMap(int32 Level,FName CurrentMap) {
 const FName Scene=ResolveSceneMap(Level,CurrentMap);
 return !Scene.IsNone()&&Scene!=LevelMap(Level)?Scene:LevelMap(1);
}

FString AWMDirector::ProgressSlot() const {
 FString Slot=TEXT("MissingWaterCityProgress");
 if(bTesting) {
  Slot=TEXT("__WMRuntimeTest");
  FParse::Value(FCommandLine::Get(),TEXT("WMSaveSlot="),Slot);
 }
 return Slot;
}
bool AWMDirector::CaptureSave(UWMProgressSave* Save) const {
 const auto* P=Player();
 if(!Save||!P||Transition>=0||P->GetCharacterMovement()->IsFalling())return false;
 const FName Scene=CurrentSceneMap();if(Scene.IsNone())return false;
 Save->SceneMap=Scene;
 Save->HasSceneSnapshot=true;Save->PlayerTransform=P->GetActorTransform();
 Save->ViewRotation=P->GetController()?P->GetController()->GetControlRotation():P->GetActorRotation();
 Save->MechanismTime=MechanismTime;Save->ValidationRouteIndex=bTesting?TestIndex:0;
 for(TActorIterator<AActor> It(GetWorld());It;++It)
  if(It->ActorHasTag("Boat")||It->ActorHasTag("Gate")||It->ActorHasTag("WaterLevel")||It->ActorHasTag("Wheel"))
   Save->MechanismTransforms.Add(It->GetFName(),It->GetActorTransform());
 if(auto* Cloud=AWML2CloudDirector::Get(this))if(!Cloud->CaptureSave(Save))return false;
 return true;
}
bool AWMDirector::SaveGame() {
 const bool OK=State()&&!bMainMenu&&State()->SaveProgress(ProgressSlot());
 bHasContinueSave=OK||UGameplayStatics::DoesSaveGameExist(ProgressSlot(),0);
 Notice=OK?TEXT("进度已保存"):TEXT("保存失败：请站稳，并等待水镜切换结束后重试");NoticeTime=5;
 return OK;
}
bool AWMDirector::ContinueGame() {
 auto* S=State();if(!S||Transition>=0)return false;
 auto* Save=Cast<UWMProgressSave>(UGameplayStatics::LoadGameFromSlot(ProgressSlot(),0));
 if(!Save||Save->SchemaVersion!=2||LevelMap(Save->CurrentLevel).IsNone()||!Save->HasSceneSnapshot||
    Save->PlayerTransform.ContainsNaN()||Save->ViewRotation.ContainsNaN()||
    Save->CheckpointTransform.ContainsNaN()||!FMath::IsFinite(Save->MechanismTime)||
    Save->MechanismTime < -1.f||Save->MechanismTime>3.5f) {
  Notice=TEXT("存档不存在或不兼容；原存档未删除");NoticeTime=8;return false;
 }
 for(const auto& Pair:Save->MechanismTransforms)if(Pair.Value.ContainsNaN())return false;
 if(Save->HasSceneSnapshot&&ResolveSceneMap(Save->CurrentLevel,Save->SceneMap).IsNone()){
  Notice=TEXT("存档地图与章节不兼容，原存档保留");NoticeTime=8;return false;
 }
 // 兼容旧版在已完成章节出口保存的记录，继续时进入下一章，避免卡在已完成出口。
 if(!bStandalonePreview&&Save->CurrentLevel<3&&Save->Flags.FindRef(FName(*FString::Printf(TEXT("bL%dCompleted"),Save->CurrentLevel)))) {
  ++Save->CurrentLevel;Save->InMemory=false;Save->HasCheckpoint=false;Save->HasSceneSnapshot=false;
 }
 if(Save->CurrentLevel==2&&Save->HasSceneSnapshot&&Save->Cloud.Version!=1){Notice=TEXT("此 L2 存档来自旧地图，请从新游戏进入新版 L2；原存档保留");NoticeTime=8;return false;}
 const FName Map=Save->HasSceneSnapshot?ResolveSceneMap(Save->CurrentLevel,Save->SceneMap):LevelMap(Save->CurrentLevel);
 if(Map.IsNone()||!FPackageName::DoesPackageExist(Map.ToString())){Notice=TEXT("存档对应地图不可用，原存档保留");NoticeTime=8;return false;}
 S->PendingRestore=Save;
 UGameplayStatics::SetGamePaused(this,false);
 UGameplayStatics::OpenLevel(this,Map);
 return true;
}
bool AWMDirector::RestoreSavedScene() {
 auto* S=State();auto* P=Player();auto* Save=S?S->PendingRestore:nullptr;
 if(!Save||!P||ResolveSceneMap(Save->CurrentLevel,Save->SceneMap)!=CurrentSceneMap())return false;
 TMap<FName,AActor*> Live;
 for(TActorIterator<AActor> It(GetWorld());It;++It)
  if(It->ActorHasTag("Boat")||It->ActorHasTag("Gate")||It->ActorHasTag("WaterLevel")||It->ActorHasTag("Wheel"))Live.Add(It->GetFName(),*It);
 // 灰盒升级导致机关变更时拒绝静默丢失状态。
 if(Live.Num()!=Save->MechanismTransforms.Num())return false;
 for(const auto& Pair:Save->MechanismTransforms)if(!Live.Contains(Pair.Key))return false;
 MechanismTime=Save->MechanismTime;World=Save->InMemory?EWMWorld::Memory:EWMWorld::Reality;
 auto MechanismTransforms=Save->MechanismTransforms;
 for(auto& Pair:MechanismTransforms){
  AActor* Actor=Live[Pair.Key];
  if(Chapter==2&&Actor->ActorHasTag("WaterLevel")){
   if(const FVector* Initial=InitialLocations.Find(Actor)){
    // Recompute the water height from progress so saves made with the old rise still resume correctly.
    FVector Location=Pair.Value.GetLocation();
    Location.Z=Initial->Z+WaterLevelOffset(GetMechanismProgress()).Z;
    Pair.Value.SetLocation(Location);
   }
  }
  Actor->SetActorTransform(Pair.Value);
 }
 if(auto* Cloud=AWML2CloudDirector::Get(this))if(!Cloud->RestoreSave(Save))return false;
 ApplyWorld();
 Checkpoint=Save->HasCheckpoint?Save->CheckpointTransform.GetLocation():SpawnPoint;
 CheckpointWorld=Save->Cloud.Version==1?(Save->CheckpointInMemory?EWMWorld::Memory:EWMWorld::Reality):World;
 bCheckpointThird=Save->CheckpointThirdPerson;
 bool Placed=SafeTeleport(Save->PlayerTransform.GetLocation());
 bool Exact=Placed;
 if(!Placed)Placed=SafeTeleport(Checkpoint);
 if(!Placed){World=EWMWorld::Reality;ApplyWorld();Placed=SafeTeleport(SpawnPoint);}
 if(!Placed)return false;
 if(auto* PC=Cast<AWMController>(P->GetController())){
  FRotator Rotation=Exact?Save->ViewRotation:Save->CheckpointTransform.Rotator();Rotation.Roll=0;
  PC->SetControlRotation(Rotation);PC->bInputModeInitialized=false;
 }
 bool Third=false;for(auto* N:Nodes)if(IsValid(N)&&N->Kind==EWMKind::JumpZone&&N->Active(this)&&N->Contains(P->GetActorLocation()))Third=true;
 if(AWML2CloudDirector::Get(this))Third=World==EWMWorld::Memory&&(P->GetActorLocation().Z>900||P->GetActorLocation().X>2600);
 P->CameraMode(Third);S->InMemory=World==EWMWorld::Memory;
 UpdateMemoryLook(0,true);
 bMainMenu=false;bPaused=false;bWon=(bStandalonePreview&&Has(FName(*FString::Printf(TEXT("bL%dCompleted"),Chapter))))||(Chapter==3&&Has("bL3Completed"));
 Dialogue.Empty();DialogueNode=nullptr;bPendingDoctorCompletion=false;bJournal=false;Focus=nullptr;PendingMirror=nullptr;Transition=-1;
 Notice=Exact?TEXT("已恢复进度、机关与所在世界"):TEXT("存档位置受阻，已恢复到安全位置；任务进度保留");NoticeTime=6;
 if(bTesting){
  TestIndex=Save->ValidationRouteIndex;bControlProbeDone=true;TestWarmup=1;
  bool TransformsMatch=true;for(const auto& Pair:MechanismTransforms)TransformsMatch&=Live[Pair.Key]->GetActorTransform().Equals(Pair.Value,.01f);
  TestCheck(Exact&&TransformsMatch&&S->InMemory==Save->InMemory&&P->GetActorLocation().Equals(Save->PlayerTransform.GetLocation(),1),TEXT("B_RESUME_WORLD_PLAYER_MECHANISMS"));
 }
 S->PendingRestore=nullptr;
 return true;
}
float AWMDirector::GetMechanismProgress() const {
 if(MechanismTime>=0)return FMath::Clamp(MechanismTime/3.f,0.f,1.f);
 const FName Complete=Chapter==1?FName("bL1BoatMoved"):Chapter==2?FName("bL2MirrorActive"):Chapter==3?FName("bL3Mirror1Active"):NAME_None;
 return Has(Complete)?1.f:0.f;
}
bool AWMDirector::TryCompleteLevel() {
 const FName Key(*FString::Printf(TEXT("bL%dCompleted"),Chapter));
 if(Has(Key))return false;
 if(!CanCompleteLevel()){
  Notice=World==EWMWorld::Memory?TEXT("出口未开放：请先通过水镜返回现实"):TEXT("出口未开放：")+Objective();
  NoticeTime=3;
  return false;
 }
 FinishLevel();return Has(Key);
}
TArray<FWMDialogueTopic> AWMDirector::AvailableTopics() const {
 TArray<FWMDialogueTopic> Result;
 if(!IsValid(DialogueNode)||Dialogue.IsEmpty())return Result;
 for(const auto& Topic:DialogueNode->Topics)
  if(!Topic.Id.IsNone()&&!Topic.Label.IsEmpty()&&(Topic.RequiredFlag.IsNone()||Has(Topic.RequiredFlag)))Result.Add(Topic);
 // 没有正式配置时展示现有任务与线索，不另写剧情；E/D 交付后由节点 Topics 替换。
 if(DialogueNode->Topics.IsEmpty()) {
  FWMDialogueTopic ObjectiveTopic;ObjectiveTopic.Id="CurrentObjective";ObjectiveTopic.Label=TEXT("查看当前目标");ObjectiveTopic.Text=Objective();Result.Add(ObjectiveTopic);
  if(State()&&!State()->Clues.IsEmpty()){FWMDialogueTopic CluesTopic;CluesTopic.Id="CollectedEvidence";CluesTopic.Label=TEXT("查看已获得线索");CluesTopic.Text=FString::Join(State()->Clues,TEXT("\n\n"));Result.Add(CluesTopic);}
 }
 return Result;
}
void AWMDirector::SelectTopic(FName Id) {
 for(const auto& Topic:AvailableTopics())if(Topic.Id==Id){Dialogue=Topic.Text;return;}
}
void AWMDirector::CloseDialogue(bool Confirmed) {
 const bool FinishDoctor=Confirmed&&!Dialogue.IsEmpty()&&bPendingDoctorCompletion&&
  Chapter==2&&IsValid(DialogueNode)&&DialogueNode->Id=="Doctor"&&
  World==EWMWorld::Reality&&Has("bL2ClueCollected")&&Has("bL2Returned");
 bPendingDoctorCompletion=false;Dialogue.Empty();DialogueNode=nullptr;EvidenceTitle.Empty();
 if(FinishDoctor){
  Flag("bL2DoctorFinished");Notice=TEXT("医生对话已完成，旧街出口已开放");NoticeTime=5;
  if(bTesting)TestCheck(Has("bL2DoctorFinished")&&CanCompleteLevel(),TEXT("L2 doctor confirmation unlocks exit after dialogue closes"));
 }
}
