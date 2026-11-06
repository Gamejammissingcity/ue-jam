#include "WML3Maze.h"
#include "WML3FountainVisual.h"
#include "WML3DeliveredSwitch.h"
#include "EngineUtils.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"

float AWML3MazeDirector::GetFountainProgress() const {
 if(Has("L3_M5Active"))return 1.f;
 return Quest&&Has("L3_FountainStarted")?FMath::Clamp(Quest->MechanismTime/AWMDirector::WaterRiseDuration,0.f,1.f):0.f;
}
bool AWML3MazeDirector::StartFountain() {
 if(!Quest||Quest->Locked()||Quest->World!=EWMWorld::Reality||!Block("FountainWater"))return false;
 if(Has("L3_FountainStarted")||Has("L3_M5Active")){
  Quest->Notice=Has("L3_M5Active")?TEXT("喷泉水位已恢复，M5 可通行。"):TEXT("喷泉正在注水，请等待水位恢复。");Quest->NoticeTime=3;return false;
 }
 Quest->MechanismTime=0;Set("L3_FountainStarted");Refresh();
 Quest->Notice=TEXT("喷泉水闸已开启，水位恢复后水镜可用。");Quest->NoticeTime=4;return true;
}
void AWML3MazeDirector::AdvanceFountain(float Dt) {
 if(!Quest||Quest->bPaused||Quest->bWon||Quest->MechanismTime<0||!Has("L3_FountainStarted")||Has("L3_M5Active"))return;
 Quest->MechanismTime=FMath::Min(AWMDirector::WaterRiseDuration,Quest->MechanismTime+FMath::Max(0.f,Dt));
 if(Quest->MechanismTime>=AWMDirector::WaterRiseDuration){
  Quest->MechanismTime=-1;Set("L3_M5Active");
  Quest->Notice=TEXT("喷泉水位已恢复，M5 可双向通行。");Quest->NoticeTime=3;
 }
 ApplyFountainVisual();
}
void AWML3MazeDirector::ApplyFountainVisual() {
 if(!Quest)return;
 if(auto* Water=Block("FountainWater")){
  Water->SetActorLocation(FountainHighPoint-FVector(0,0,AWMDirector::WaterRiseHeight*(1-GetFountainProgress())));
  Water->bEnabled=Quest->World==EWMWorld::Reality&&(Has("L3_FountainStarted")||Has("L3_M5Active"));
  Water->SetActorHiddenInGame(!Water->bEnabled);
  Water->SetActorEnableCollision(false);Water->Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
 }
 Quest->State()->SetState("L3_ExitReady",IsExitReady());
}
const TArray<FName>& AWML3MazeDirector::ExitRequirements() {
 static const TArray<FName> Required={"L3_M5Active","L3_RouteIntelKnown","L3_CP3","L3_M6Reached","L3_N1","L3_N2","L3_N3","L3_M7Unlocked","L3_CloudEntered","L3_CP7","L3_AnchorAActive","L3_AnchorBActive","L3_Evidence_L1","L3_Evidence_L2","L3_MapRead","L3_MapPuzzleSolved","L3_M9Active","L3_ReturnedToReality"};
 return Required;
}
bool AWML3MazeDirector::CanEnterExit() const {
 if(!IsExitReady()||!Quest->Player()||Quest->Locked()||DashLeft>0)return false;
 auto* Exit=Quest->Find("R5Exit");
 return Exit&&Exit->Kind==EWMKind::Exit&&Exit->Active(Quest)&&Exit->Contains(Quest->Player()->GetActorLocation())&&!Quest->Player()->GetCharacterMovement()->IsFalling();
}
void AWML3MazeDirector::MechanismAudit() {
 auto CheckVisual=[this](const TCHAR* State){int Count=0;for(TActorIterator<AWML3FountainVisual> I(GetWorld());I;++I){++Count;I->Audit(State);}Verify(Count==1,TEXT("L3 fountain visual coverage"));int SwitchCount=0;for(TActorIterator<AWML3DeliveredSwitch> S(GetWorld());S;++S){++SwitchCount;S->Audit(State);}Verify(SwitchCount==1,TEXT("L3 delivered switch coverage"));};
 auto* Water=Block("FountainWater");Verify(Water!=nullptr,TEXT("L3 fountain water actor exists"));
 auto* P=Quest->Player();const auto OriginalFlags=Quest->State()->Flags;const auto OriginalWorld=Quest->World;const float OriginalTime=Quest->MechanismTime;
 Quest->World=EWMWorld::Reality;Quest->MechanismTime=-1;Quest->State()->Flags.Remove("L3_FountainStarted");Quest->State()->Flags.Remove("L3_M5Active");Refresh();
 CheckVisual(TEXT("IDLE"));
 Verify(StartFountain(),TEXT("L3 fountain lever starts continuous water rise"));AdvanceFountain(1.2f);
 CheckVisual(TEXT("RISING"));
 const float Before=Quest->MechanismTime;const int32 Revision=Quest->State()->Revision;
 Verify(!StartFountain()&&Quest->MechanismTime==Before&&Quest->State()->Revision==Revision,TEXT("L3 repeated lever preserves running water and state revision"));
 Verify(FMath::IsNearlyEqual(GetFountainProgress(),.4f)&&!IsMirrorAvailable("M5")&&!Has("L3_M5Active"),TEXT("L3 rising water keeps mirror locked with continuous progress"));
 Verify(Water&&!Water->IsHidden()&&!Water->GetActorEnableCollision()&&Water->Mesh->GetCollisionEnabled()==ECollisionEnabled::NoCollision&&FMath::IsNearlyEqual(Water->GetActorLocation().Z,FountainHighPoint.Z-42),TEXT("L3 rising water position and no collision match template"));
 Quest->bPaused=true;AdvanceFountain(1);Verify(Quest->MechanismTime==Before,TEXT("L3 paused water retains exact timeline"));CheckVisual(TEXT("PAUSED"));Quest->bPaused=false;
 AdvanceFountain(1.8f);Verify(Has("L3_M5Active")&&GetFountainProgress()==1&&Quest->MechanismTime==-1&&IsMirrorAvailable("M5"),TEXT("L3 mirror unlocks only at full fountain height"));
 CheckVisual(TEXT("FULL"));
 const int32 CompletedRevision=Quest->State()->Revision;Verify(!StartFountain()&&Quest->State()->Revision==CompletedRevision,TEXT("L3 completed fountain cannot restart"));
 for(int W=0;W<2;++W){Quest->World=W==0?EWMWorld::Reality:EWMWorld::Memory;Quest->ApplyWorld();Refresh();
  for(FName Id:{FName("BrokenArch"),FName("ClosedMarket")}){
   auto* B=Block(Id);const bool On=W==0;Verify(B&&B->bEnabled==On&&B->IsHidden()!=On&&B->GetActorEnableCollision()==On,TEXT("L3 world blocker visibility and collision: ")+Id.ToString()+FString::FromInt(W));
  }
  CheckVisual(W==0?TEXT("REALITY"):TEXT("MEMORY"));
  Verify(Water->IsHidden()==(W==1)&&!Water->GetActorEnableCollision(),TEXT("L3 fountain world visibility never enables water collision"));
 }
 Quest->World=EWMWorld::Reality;for(FName Key:ExitRequirements())Set(Key);Refresh();
 Verify(IsExitReady()&&!CanEnterExit()&&!Quest->TryCompleteLevel(),TEXT("L3 ready exit rejects remote completion"));
 auto* Exit=Quest->Find("R5Exit");Verify(Exit&&Quest->SafeTeleport(Exit->GetActorLocation()),TEXT("L3 final exit has safe reachable landing"));
 P->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
 Verify(CanEnterExit(),TEXT("L3 grounded reality exit accepts complete route"));
 P->GetCharacterMovement()->SetMovementMode(MOVE_Falling);Verify(!CanEnterExit()&&!Quest->TryCompleteLevel(),TEXT("L3 airborne exit rejects completion"));P->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
 Quest->bJournal=true;Verify(!CanEnterExit()&&!Quest->TryCompleteLevel(),TEXT("L3 modal exit rejects completion"));Quest->bJournal=false;
 Quest->State()->Flags=OriginalFlags;Quest->World=OriginalWorld;Quest->MechanismTime=OriginalTime;Quest->ApplyWorld();Refresh();
}
