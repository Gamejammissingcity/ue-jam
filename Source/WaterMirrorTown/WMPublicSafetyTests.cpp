#include "WMGameplay.h"
#include "Engine/StaticMeshActor.h"
#include "Components/StaticMeshComponent.h"

void AWMDirector::RunL2CompletionTests() {
 auto* S=State();auto* P=Player();if(!S||!P){TestCheck(false,TEXT("L2 completion prerequisites"));return;}
 const auto Original=S->Flags;const auto OriginalEvidence=S->Evidence;const auto OriginalClues=S->Clues;
 const EWMWorld OriginalWorld=World;
 for(FName Key:{FName("bL2ClueCollected"),FName("bL2Returned"),FName("bL2DoctorFinished")}){
  S->Flags.Remove(Key);
  TestCheck(!CanCompleteLevel()&&!TryCompleteLevel()&&!Has("bL2Completed"),TEXT("L2 exit rejects missing ")+Key.ToString());
  S->Flags=Original;
 }
 World=EWMWorld::Memory;
 TestCheck(!TryCompleteLevel(),TEXT("L2 exit rejects memory world with all flags"));
 auto* Node=GetWorld()->SpawnActor<AWMNode>(P->GetActorLocation(),FRotator::ZeroRotator);
 Node->Kind=EWMKind::Clue;Node->Id="__EmptyEvidence";S->Flags.Remove("bL2ClueCollected");
 UseNode(Node);
 TestCheck(!Has("bL2ClueCollected")&&S->Evidence.Num()==OriginalEvidence.Num(),TEXT("L2 empty evidence cannot unlock return or mark collection"));
 CloseDialogue(false);S->Flags=Original;World=EWMWorld::Reality;S->Flags.Remove("bL2DoctorFinished");
 Node->Kind=EWMKind::NPC;Node->Id="__OtherNPC";UseNode(Node);CloseDialogue();
 TestCheck(!Has("bL2DoctorFinished"),TEXT("L2 unrelated NPC cannot finish doctor conversation"));
 Node->Id="Doctor";UseNode(Node);
 TestCheck(!Has("bL2DoctorFinished")&&!CanCompleteLevel(),TEXT("L2 opening doctor dialogue does not open exit"));
 Escape();TestCheck(!Has("bL2DoctorFinished"),TEXT("L2 cancelling doctor dialogue keeps exit closed"));
 UseNode(Node);Interact();
 TestCheck(Has("bL2DoctorFinished")&&CanCompleteLevel(),TEXT("L2 confirming doctor dialogue opens exit"));
 const int32 Before=S->Revision;CloseDialogue();
 TestCheck(S->Revision==Before,TEXT("L2 repeated dialogue close does not broadcast again"));
 Node->Destroy();S->Flags=Original;S->Evidence=OriginalEvidence;S->Clues=OriginalClues;World=OriginalWorld;CloseDialogue(false);Notice.Empty();NoticeTime=0;
}

// 仅 WMCoreSafety 自动测试创建临时运行时对象；不保存或修改 A 的地图。
void AWMDirector::RunPublicSafetyTests() {
 auto* P=Player();auto* S=State();if(!P||!S){TestCheck(false,TEXT("B safety prerequisites"));return;}
 const FVector OriginalPosition=P->GetActorLocation(),OriginalCheckpoint=Checkpoint;
 const bool OriginalThird=P->bThird,OriginalCheckpointThird=bCheckpointThird;
 const auto OriginalFlags=S->Flags;const auto OriginalClues=S->Clues;
 const FRotator OriginalView=P->GetController()->GetControlRotation();
 // 只在已完成 L1 的隔离回归中逐项移除条件；不触发成功切关，不保存临时状态。
 if(Chapter==1){
  const EWMWorld SavedWorld=World;
  // 复现：动画未完成就进入记忆，水镜当时无法设置 reentered；完成动画后必须补记。
  S->Flags.Remove("bL1ReenteredMemory");S->Flags.Remove("bL1ReachedFarBank");S->Flags.Remove("bL1BoatMoved");
  World=EWMWorld::Memory;UpdateL1BridgeProgress();
  TestCheck(!Has("bL1ReenteredMemory"),TEXT("L1 bridge waits for boat animation completion"));
  S->Flags.Add("bL1BoatMoved",true);UpdateL1BridgeProgress();
  TestCheck(Has("bL1ReenteredMemory"),TEXT("L1 early memory entry reconciles when boat finishes"));
  const int32 ReconciledRevision=S->Revision;UpdateL1BridgeProgress();
  TestCheck(S->Revision==ReconciledRevision,TEXT("L1 bridge reconciliation is idempotent"));
  S->Flags.Remove("bL1ReenteredMemory");World=EWMWorld::Reality;UpdateL1BridgeProgress();
  TestCheck(!Has("bL1ReenteredMemory"),TEXT("L1 gate alone cannot skip memory entry"));
  S->Flags.Add("bL1ReachedFarBank",true);UpdateL1BridgeProgress();
  TestCheck(Has("bL1ReenteredMemory"),TEXT("L1 already-crossed legacy save recovers missing reentry"));
  S->Flags.Remove("bL1ReenteredMemory");S->Flags.Remove("bL1GateOpened");UpdateL1BridgeProgress();
  TestCheck(!Has("bL1ReenteredMemory"),TEXT("L1 recovery cannot bypass closed gate"));
  S->Flags=OriginalFlags;
  S->Flags.Remove("bL1Completed");World=EWMWorld::Reality;
  const int32 BeforeRevision=S->Revision;
  TestCheck(CanCompleteLevel(),TEXT("L1 exit query accepts the completed authored route before completion flag"));
  const FName Required[]={"bL1BridgeObserved","bL1ReturnedForGate","bL1GateOpened","bL1BoatMoved","bL1BridgePathOpen","bL1ReenteredMemory","bL1ReachedFarBank","bL1Returned","bL1ClueCollected"};
  for(FName Key:Required){
   const bool Previous=S->Has(Key);S->Flags.Remove(Key);
   TestCheck(!CanCompleteLevel()&&!TryCompleteLevel()&&!S->Has("bL1Completed"),TEXT("L1 exit rejects missing ")+Key.ToString());
   S->Flags.Add(Key,Previous);
  }
  World=EWMWorld::Memory;
  TestCheck(!CanCompleteLevel()&&!TryCompleteLevel(),TEXT("L1 exit rejects memory world even with all flags"));
  TestCheck(S->Revision==BeforeRevision,TEXT("L1 exit query and rejected attempts do not broadcast state changes"));
  S->Flags=OriginalFlags;World=SavedWorld;Notice.Empty();NoticeTime=0;
 }
 bWon=false;
 P->SetActorLocation(Checkpoint-FVector(0,0,600));Respawn();
 TestCheck(P->GetActorLocation().Equals(Checkpoint,2)&&S->Clues==OriginalClues,TEXT("B fall retains clues and returns to checkpoint"));
 auto* Zone1=GetWorld()->SpawnActor<AWMNode>(Checkpoint,FRotator::ZeroRotator);
 auto* Zone2=GetWorld()->SpawnActor<AWMNode>(Checkpoint,FRotator::ZeroRotator);
 Zone1->Kind=Zone2->Kind=EWMKind::JumpZone;Nodes.Add(Zone1);Nodes.Add(Zone2);
 Respawn();TestCheck(P->bThird,TEXT("B overlapping jump areas use third person"));
 Zone1->Destroy();Respawn();TestCheck(P->bThird,TEXT("B one destroyed area retains other area's camera"));
 Zone2->Destroy();Respawn();TestCheck(!P->bThird,TEXT("B final destroyed area restores first person"));
 Nodes.Remove(Zone1);Nodes.Remove(Zone2);
 auto* Block=GetWorld()->SpawnActor<AStaticMeshActor>(Checkpoint,FRotator::ZeroRotator);
 Block->GetStaticMeshComponent()->SetMobility(EComponentMobility::Movable);
 Block->GetStaticMeshComponent()->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cube.Cube")));
 Block->GetStaticMeshComponent()->SetCollisionProfileName(TEXT("BlockAll"));Block->SetActorScale3D(FVector(4));
 const FVector BeforeBlocked=P->GetActorLocation();
 TestCheck(!SafeTeleport(Checkpoint)&&P->GetActorLocation().Equals(BeforeBlocked),TEXT("B blocked destination rejected without moving player"));
 // 人工障碍会遮住 L3 原通路探针；先验收重生，销毁障碍后再检查原地图碰撞。
 bTesting=false;Respawn();bTesting=true;TestCheck(P->GetActorLocation().Equals(SpawnPoint,2)&&S->Clues==OriginalClues,TEXT("B blocked checkpoint falls back safely without losing clues"));
 Block->Destroy();ApplyWorld();Checkpoint=OriginalCheckpoint;bCheckpointThird=OriginalCheckpointThird;
 auto* Mirror=GetWorld()->SpawnActor<AWMNode>();
 PendingMirror=Mirror;Transition=0;Mirror->Destroy();
 bTesting=false;Tick(.016f);bTesting=true;
 TestCheck(Transition<0&&PendingMirror==nullptr,TEXT("B destroyed in-flight mirror cancels safely"));
 auto* NPC=GetWorld()->SpawnActor<AWMNode>(P->GetActorLocation()+FVector(100,0,0),FRotator::ZeroRotator);
 NPC->Kind=EWMKind::NPC;
 FWMDialogueTopic Allowed;Allowed.Id="Next";Allowed.Label=TEXT("查看下一步");Allowed.Text=Objective();NPC->Topics.Add(Allowed);
 FWMDialogueTopic Hidden=Allowed;Hidden.Id="Hidden";Hidden.RequiredFlag="__BMissingRequirement";NPC->Topics.Add(Hidden);
 Dialogue.Empty();UseNode(NPC);
 TestCheck(!Dialogue.IsEmpty()&&AvailableTopics().Num()==1,TEXT("B offline NPC dialogue and gated topics"));
 SelectTopic("Next");TestCheck(Dialogue==Allowed.Text,TEXT("B topic selection displays configured text"));
 SelectTopic("Hidden");TestCheck(Dialogue==Allowed.Text,TEXT("B unavailable topic is rejected"));
 NPC->Destroy();DialogueNode=nullptr;Dialogue.Empty();
 const int32 EvidenceCount=S->Evidence.Num();
 if(EvidenceCount>0){const FName Id=S->Evidence.CreateConstIterator().Key();TestCheck(!S->AddEvidence(Id,TEXT("重复证据"))&&S->Evidence.Num()==EvidenceCount,TEXT("B evidence is not awarded twice"));}
 bool FlagsMatch=OriginalFlags.Num()==S->Flags.Num();for(const auto& Pair:OriginalFlags)FlagsMatch&=S->Has(Pair.Key)==Pair.Value;
 TestCheck(FlagsMatch&&S->Clues==OriginalClues,TEXT("B recovery does not erase quest flags or clues"));
 SafeTeleport(OriginalPosition);P->GetController()->SetControlRotation(OriginalView);P->CameraMode(OriginalThird);bWon=true;Focus=nullptr;
 TestCheck(!TryCompleteLevel(),TEXT("B completion notification is not repeated"));
}
