#include "WML3Maze.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"

void AWML3Block::SetPresentationState(float State,float Progress,const FLinearColor& Color)
{
 if (!Mesh) return;
 if (!IsValid(StateMaterial)) StateMaterial=Mesh->CreateDynamicMaterialInstance(0);
 if (!StateMaterial) return;
 // 与 L2 使用同一个 M_FlatCol 父材质及状态参数约定。
 StateMaterial->SetVectorParameterValue(TEXT("Base Color"),Color);
 StateMaterial->SetScalarParameterValue(TEXT("State"),State);
 StateMaterial->SetScalarParameterValue(TEXT("Progress"),FMath::Clamp(Progress,0.f,1.f));
}

void AWML3MazeDirector::UpdateBlockPresentation(AWML3Block& Piece)
{
 if (Piece.bTimed)
 {
  const float Fraction=Piece.Expiry<0?1.f:
   FMath::Clamp((Piece.Expiry-Clock)/FMath::Max(Piece.Lifetime,.01f),0.f,1.f);
  Piece.SetPresentationState(Piece.bEnabled?1.f:0.f,Fraction,
   FMath::Lerp(FLinearColor(1.f,.25f,.04f),FLinearColor(.57f,.82f,1.f),Fraction));
 }
 else if (Piece.bTarget)
 {
  bool bUnlocked=false;
  if (Piece.Id=="N1"||Piece.Id=="N2"||Piece.Id=="N3")
   bUnlocked=Has(FName(*(TEXT("L3_")+Piece.Id.ToString())));
  else if (Piece.Id=="AnchorA") bUnlocked=Has("L3_AnchorAActive");
  else if (Piece.Id=="AnchorB") bUnlocked=Has("L3_AnchorBActive");
  else if (Piece.Id=="FinalWest") bUnlocked=Has("L3_M9Active");
  else if (Piece.Id=="StairA") bUnlocked=StairAOrientation==1;
  else if (Piece.Id=="StairB") bUnlocked=StairBOrientation==1;
  const bool bJustHit=Clock-Piece.LastPresentationHit<.3f;
  FLinearColor Color=bUnlocked?FLinearColor(.35f,1.f,.65f):FLinearColor(.7f,.16f,.95f);
  if (bJustHit) Color=FLinearColor::White;
  Piece.SetPresentationState(bUnlocked?2.f:(bJustHit?1.f:0.f),bUnlocked?1.f:0.f,Color);
 }
}
