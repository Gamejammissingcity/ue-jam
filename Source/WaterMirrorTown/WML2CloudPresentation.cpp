#include "WML2Cloud.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"

void AWML2CloudPiece::SetPresentationState(float State,float Progress,const FLinearColor& Color)
{
 if (!Mesh) return;
 if (!IsValid(StateMaterial)) StateMaterial = Mesh->CreateDynamicMaterialInstance(0);
 if (!StateMaterial) return;
 // M_FlatCol's authored colour parameter. Scalar parameters let final art
 // materials use the same state without adding another gameplay timer.
 StateMaterial->SetVectorParameterValue(TEXT("Base Color"), Color);
 StateMaterial->SetScalarParameterValue(TEXT("State"), State);
 StateMaterial->SetScalarParameterValue(TEXT("Progress"), FMath::Clamp(Progress,0.f,1.f));
}

void AWML2CloudDirector::UpdatePiecePresentation(AWML2CloudPiece& Piece)
{
 if (Piece.Kind == EL2CloudKind::Timed)
 {
  const float* Started = Activated.Find(Piece.RequiresFlag);
  const float Remaining = Started ? *Started + Piece.Delay + Piece.Duration - Clock : 0.f;
  const float Fraction = Piece.bEnabled ? FMath::Clamp(Remaining / FMath::Max(Piece.Duration,.01f),0.f,1.f) : 0.f;
  const FLinearColor Color = FMath::Lerp(FLinearColor(1.f,.25f,.04f),FLinearColor(.57f,.82f,1.f),Fraction);
  Piece.SetPresentationState(Piece.bEnabled?1.f:0.f,Fraction,Color);
 }
 else if (Piece.Kind == EL2CloudKind::Target)
 {
  const bool bUnlocked = Piece.Index > 0 ? Has("bL2PuzzleSolved") : Has(Piece.SetsFlag);
  const bool bJustHit = Clock - Piece.LastTouch < .3f;
  const FLinearColor RuneColors[] = {FLinearColor(.7f,.16f,.95f),FLinearColor(1.f,.45f,.08f),FLinearColor(.2f,.4f,1.f),FLinearColor(.05f,.9f,.7f)};
  FLinearColor Color = RuneColors[FMath::Clamp(Piece.Index,0,3)];
  if (bUnlocked) Color = FLinearColor(.35f,1.f,.65f);
  if (bJustHit) Color = FLinearColor::White;
  Piece.SetPresentationState(bUnlocked?2.f:(bJustHit?1.f:0.f),bUnlocked?1.f:0.f,Color);
 }
}

float AWML2CloudDirector::GetCloudTimerSeconds() const
{
 float Remaining = TNumericLimits<float>::Max();
 for (const auto* Piece : Pieces)
 {
  if (!IsValid(Piece) || !Piece->bEnabled || Piece->Kind != EL2CloudKind::Timed) continue;
  if (const float* Started = Activated.Find(Piece->RequiresFlag))
   Remaining = FMath::Min(Remaining,FMath::Max(0.f,*Started+Piece->Delay+Piece->Duration-Clock));
 }
 return Remaining == TNumericLimits<float>::Max() ? 0.f : Remaining;
}

float AWML2CloudDirector::GetCloudTimerFraction() const
{
 float Remaining = TNumericLimits<float>::Max();
 float Duration = 1.f;
 for (const auto* Piece : Pieces)
 {
  if (!IsValid(Piece) || !Piece->bEnabled || Piece->Kind != EL2CloudKind::Timed) continue;
  const float* Started = Activated.Find(Piece->RequiresFlag);
  if (!Started) continue;
  const float TimeLeft = FMath::Max(0.f,*Started+Piece->Delay+Piece->Duration-Clock);
  if (TimeLeft < Remaining) { Remaining=TimeLeft; Duration=FMath::Max(.01f,Piece->Duration); }
 }
 return Remaining == TNumericLimits<float>::Max() ? 0.f : FMath::Clamp(Remaining/Duration,0.f,1.f);
}
