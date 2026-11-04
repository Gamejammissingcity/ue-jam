#include "WML2Cloud.h"
#include "GameFramework/CharacterMovementComponent.h"

bool AWML2CloudDirector::CaptureSave(UWMProgressSave* Save) const {
 if(!Save||!bInitialised||DashLeft>0)return false;
 auto& Data=Save->Cloud;Data.Version=1;Data.Clock=Clock;Data.Activated=Activated;
 Data.Checkpoint=CurrentCP;Data.PuzzleProgress=PuzzleProgress;Data.RouteIndex=bTest?TestIndex:0;
 Data.DoubleCount=DoubleCount;Data.DashCount=DashCount;Data.RechargeCount=RechargeCount;Data.SpringCount=SpringCount;
 Data.GlideSeconds=GlideSeconds;Data.RunSeconds=RunSeconds;
 for(auto* Piece:Pieces)if(IsValid(Piece))Data.LastTouches.Add(Piece->Id,Piece->LastTouch);
 return true;
}
bool AWML2CloudDirector::RestoreSave(const UWMProgressSave* Save) {
 if(!Save||!Quest||!Quest->Player())return false;
 const auto& Data=Save->Cloud;
 if(Data.Version!=1||Data.Checkpoint<0||Data.Checkpoint>MaximumCheckpoint()||Data.PuzzleProgress<0||Data.PuzzleProgress>6||
    !FMath::IsFinite(Data.Clock)||Data.Clock<0||Data.RouteIndex<0||(bTest&&Data.RouteIndex>=Route.Num()))return false;
 for(const auto& Pair:Data.Activated)if(!FMath::IsFinite(Pair.Value)||Pair.Value>Data.Clock)return false;
 for(const auto& Pair:Data.LastTouches)if(!FMath::IsFinite(Pair.Value))return false;
 if(Data.LastTouches.Num()!=Pieces.Num())return false;
 for(auto* Piece:Pieces)if(!IsValid(Piece)||!Data.LastTouches.Contains(Piece->Id))return false;
 Clock=Data.Clock;Activated=Data.Activated;CurrentCP=Data.Checkpoint;PuzzleProgress=Data.PuzzleProgress;
 DoubleCount=Data.DoubleCount;DashCount=Data.DashCount;RechargeCount=Data.RechargeCount;SpringCount=Data.SpringCount;
 GlideSeconds=Data.GlideSeconds;RunSeconds=Data.RunSeconds;
 for(auto* Piece:Pieces)if(IsValid(Piece)){
  Piece->LastTouch=Data.LastTouches.FindRef(Piece->Id);
  if(Piece->Kind==EL2CloudKind::Recharge)Piece->SetActorLocation(Piece->Origin+Piece->Motion*FMath::Sin(Clock*2*PI/FMath::Max(.1f,Piece->Period)));
 }
 if(bTest){TestIndex=Data.RouteIndex;TestTime=0;TestPhase=0;TestJump1=TestJump2=TestDash=false;AirTime=0;}
 auto* Player=Quest->Player();Player->JumpMaxCount=2;
 Player->GetCharacterMovement()->MaxWalkSpeed=WalkSpeed;Player->GetCharacterMovement()->AirControl=.8f;
 bInitialised=true;ResetAbilities();LastWorld=Quest->World;LastRespawn=Quest->RespawnCount;RefreshPieces();
 return true;
}
