#include "WMGameplay.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"

// 在已通过的 L1 内临时实例化同一蓝图，不改写 A 的地图或交互点。
void AWMDirector::RunMirrorPrefabTests() {
 auto* P=Player();auto* S=State();if(!P||!S)return;
 auto* Class=LoadClass<AWMNode>(nullptr,TEXT("/Game/WaterMirrorTown/Core/BP_WaterMirror.BP_WaterMirror_C"));
 TestCheck(Class!=nullptr,TEXT("B03 reusable mirror Blueprint is cooked and loadable"));if(!Class)return;
 const FVector Original=P->GetActorLocation(),OldCheckpoint=Checkpoint;
 const FRotator OldView=P->GetController()->GetControlRotation();
 const FTransform SavedCheckpoint=S->CheckpointTransform;
 const bool OldHasCheckpoint=S->HasCheckpoint,OldCheckpointThird=bCheckpointThird,OldSavedThird=S->CheckpointThirdPerson,OldWon=bWon;
 const bool OldThird=P->bThird;const auto OldClues=S->Clues;const int32 OldRevision=S->Revision;
 const EWMWorld OldWorld=World;
 bWon=false;
 auto* A=GetWorld()->SpawnActor<AWMNode>(Class,Original+FVector(100,0,0),FRotator::ZeroRotator);
 auto* B=GetWorld()->SpawnActor<AWMNode>(Class,SpawnPoint+FVector(100,0,0),FRotator::ZeroRotator);
 TestCheck(A&&B&&A->GetClass()==B->GetClass(),TEXT("B03 two instances share the same mirror Blueprint"));
 if(!A||!B){if(A)A->Destroy();if(B)B->Destroy();bWon=OldWon;return;}
 A->Id="__BMirrorA";B->Id="__BMirrorB";A->SafePoint=SpawnPoint;B->SafePoint=Original;
 A->bUseDestinationRotation=B->bUseDestinationRotation=true;
 A->DestinationRotation=FRotator(0,90,0);B->DestinationRotation=OldView;
 A->bEnabled=false;UseNode(A);TestCheck(Transition<0,TEXT("B03 disabled mirror rejects interaction"));A->bEnabled=true;
 auto Cross=[this](AWMNode* Mirror){UseNode(Mirror);bTesting=false;Tick(.65f);Tick(.6f);bTesting=true;};
 Cross(A);
 TestCheck(World==EWMWorld::Memory&&P->GetActorLocation().Equals(SpawnPoint,2)&&FMath::Abs(FMath::FindDeltaAngleDegrees(P->GetController()->GetControlRotation().Yaw,90))<1,TEXT("B03 first Blueprint instance crosses to its configured position and rotation"));
 Cross(B);
 TestCheck(World==OldWorld&&P->GetActorLocation().Equals(Original,2)&&S->Clues==OldClues,TEXT("B03 second Blueprint instance returns independently without losing evidence"));
 A->Destroy();B->Destroy();PendingMirror=nullptr;Transition=-1;
 World=OldWorld;ApplyWorld();SafeTeleport(Original);P->GetController()->SetControlRotation(OldView);P->CameraMode(OldThird);
 Checkpoint=OldCheckpoint;bCheckpointThird=OldCheckpointThird;S->HasCheckpoint=OldHasCheckpoint;S->CheckpointTransform=SavedCheckpoint;S->CheckpointThirdPerson=OldSavedThird;S->InMemory=World==EWMWorld::Memory;S->Revision=OldRevision;
 bWon=OldWon;Focus=nullptr;Notice.Empty();
}
