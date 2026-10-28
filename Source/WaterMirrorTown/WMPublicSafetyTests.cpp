#include "WMGameplay.h"
#include "Engine/StaticMeshActor.h"
#include "Components/StaticMeshComponent.h"

// 仅 WMCoreSafety 自动测试创建临时运行时对象；不保存或修改 A 的地图。
void AWMDirector::RunPublicSafetyTests() {
 auto* P=Player();auto* S=State();if(!P||!S){TestCheck(false,TEXT("B safety prerequisites"));return;}
 const FVector OriginalPosition=P->GetActorLocation(),OriginalCheckpoint=Checkpoint;
 const bool OriginalThird=P->bThird,OriginalCheckpointThird=bCheckpointThird;
 const auto OriginalFlags=S->Flags;const auto OriginalClues=S->Clues;
 const FRotator OriginalView=P->GetController()->GetControlRotation();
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
