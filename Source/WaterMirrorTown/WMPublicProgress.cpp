#include "WMGameplay.h"
#include "Kismet/GameplayStatics.h"
#include "EngineUtils.h"

namespace {
FName CanonicalState(FName Name) {
 const TPair<FName,FName> Aliases[] = {
  {"bEnteredMemory","bL1EnteredMemory"},{"bGateOpened","bL1GateOpened"},
  {"bBoatMoved","bL1BoatMoved"},{"bBridgePathOpen","bL1BridgePathOpen"},
  {"bReachedFarBank","bL1ReachedFarBank"},{"bDoctorTalkFinished","bL2DoctorFinished"}
 };
 for(const auto& Pair:Aliases)if(Name==Pair.Key)return Pair.Value;
 return Name;
}
}

bool UWMGameInstance::HasState(FName Name) const {return Name=="InMemory"?InMemory:Has(CanonicalState(Name));}
void UWMGameInstance::SetWorldState(bool Value) {if(InMemory==Value)return;InMemory=Value;bProgressDirty=true;OnStateChanged.Broadcast("InMemory",Value,++Revision);}
void UWMGameInstance::Set(FName Name) {SetState(Name,true);}
void UWMGameInstance::SetState(FName Name,bool Value) {
 if(Name=="InMemory"){SetWorldState(Value);return;}
 Name=CanonicalState(Name);
 if(Name.IsNone()||Has(Name)==Value)return;
 Flags.Add(Name,Value);
 bProgressDirty=true;
 OnStateChanged.Broadcast(Name,Value,++Revision);
}
void UWMGameInstance::ResetRun() {
 PlayedSeconds=0;Flags.Empty();Clues.Empty();DialogueHistory.Empty();Evidence.Empty();PendingRestore=nullptr;bSaveOnChapterArrival=false;bGameStarted=true;CurrentLevel=1;InMemory=false;
 HasCheckpoint=false;CheckpointTransform=FTransform::Identity;CheckpointThirdPerson=false;CheckpointInMemory=false;LastSaveSucceeded=false;bProgressDirty=false;
 OnStateChanged.Broadcast("ProgressReset",false,++Revision);
}
void UWMGameInstance::RecordCheckpoint(const FTransform& Transform,bool ThirdPerson,bool InMemoryWorld) {
 if(Transform.ContainsNaN())return;
 if(HasCheckpoint&&CheckpointTransform.Equals(Transform)&&CheckpointThirdPerson==ThirdPerson&&CheckpointInMemory==InMemoryWorld)return;
 HasCheckpoint=true;CheckpointTransform=Transform;CheckpointThirdPerson=ThirdPerson;CheckpointInMemory=InMemoryWorld;
 bProgressDirty=true;
 OnStateChanged.Broadcast("CheckpointRecorded",true,++Revision);
}
bool UWMGameInstance::SaveProgress(const FString& Slot) {
 LastSaveSucceeded=false;
 if(Slot.IsEmpty())return false;
 auto* Save=Cast<UWMProgressSave>(UGameplayStatics::CreateSaveGameObject(UWMProgressSave::StaticClass()));
 if(!Save)return false;
 if(UWorld* W=GetWorld())for(TActorIterator<AWMDirector> It(W);It;++It) { if(!It->CaptureSave(Save))return false;break; }
 Save->PlayedSeconds=PlayedSeconds;Save->SavedAt=FDateTime::Now().ToString(TEXT("%Y-%m-%d %H:%M"));
 Save->Evidence=Evidence;
 Save->DialogueHistory=DialogueHistory;
 Save->Flags=Flags;Save->Flags.Remove("bL2InJumpArea");Save->Clues=Clues;
 Save->CurrentLevel=CurrentLevel;Save->InMemory=InMemory;
 Save->HasCheckpoint=HasCheckpoint;Save->CheckpointTransform=CheckpointTransform;Save->CheckpointThirdPerson=CheckpointThirdPerson;Save->CheckpointInMemory=CheckpointInMemory;
 LastSaveSucceeded=UGameplayStatics::SaveGameToSlot(Save,Slot,0);
 if (LastSaveSucceeded) bProgressDirty=false;
 return LastSaveSucceeded;
}
bool UWMGameInstance::LoadProgress(const FString& Slot) {
 // 活动场景使用 Director.ContinueGame，不能只改标记却留下旧碰撞/机关位置。
 if(UWorld* W=GetWorld())for(TActorIterator<AWMDirector> It(W);It;++It)return false;
 if(Slot.IsEmpty()||!UGameplayStatics::DoesSaveGameExist(Slot,0))return false;
 auto* Save=Cast<UWMProgressSave>(UGameplayStatics::LoadGameFromSlot(Slot,0));
 if(!Save||Save->SchemaVersion!=2||Save->CurrentLevel<1||Save->CurrentLevel>3||Save->CheckpointTransform.ContainsNaN())return false;
 ApplySave(Save);
 return true;
}
void UWMGameInstance::ApplySave(const UWMProgressSave* Save) {
 PlayedSeconds=FMath::IsFinite(Save->PlayedSeconds)?FMath::Max(0.f,Save->PlayedSeconds):0.f;
 Flags=Save->Flags;Flags.Remove("bL2InJumpArea");Clues=Save->Clues;Evidence=Save->Evidence;
 DialogueHistory=Save->DialogueHistory;
 CurrentLevel=Save->CurrentLevel;InMemory=Save->InMemory;HasCheckpoint=Save->HasCheckpoint;
 CheckpointTransform=Save->CheckpointTransform;CheckpointThirdPerson=Save->CheckpointThirdPerson;CheckpointInMemory=Save->CheckpointInMemory;
 bGameStarted=true;
 bProgressDirty=false;
 OnStateChanged.Broadcast("ProgressLoaded",true,++Revision);
}
bool UWMGameInstance::AddEvidence(FName Id,const FString& Text) {
 if(Id.IsNone()||Text.IsEmpty()||Evidence.Contains(Id))return false;
 Evidence.Add(Id,Text);Clues.AddUnique(Text);
 bProgressDirty=true;
 OnStateChanged.Broadcast("EvidenceAdded",true,++Revision);
 return true;
}
