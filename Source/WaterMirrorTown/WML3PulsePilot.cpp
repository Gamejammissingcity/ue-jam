#include "WML3PulsePilot.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace
{
constexpr float BeamSeconds = .15f;
constexpr float RingSeconds = .54f;
constexpr float LaunchSeconds = .15f;
}

AWML3PulsePilot::AWML3PulsePilot()
{
 PrimaryActorTick.bCanEverTick = true;
 RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("PulseRoot"));
 Beam = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Beam"));
 Ring = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("ImpactRing"));
 LaunchRing = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("LaunchRing"));
 for (auto* Mesh : {Beam.Get(), Ring.Get(), LaunchRing.Get()})
 {
  Mesh->SetupAttachment(RootComponent);
  Mesh->SetMobility(EComponentMobility::Movable);
  Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
  Mesh->SetGenerateOverlapEvents(false);
  Mesh->SetCanEverAffectNavigation(false);
  Mesh->SetCastShadow(false);
  Mesh->SetVisibility(false);
 }
 SetActorEnableCollision(false);
}

bool AWML3PulsePilot::Play(UWorld& World, const FVector& Start, const FVector& End,
                         const FVector& ViewOrigin, const FVector& ImpactNormal, bool bHitTarget)
{
 auto* Plane = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"));
 auto* Material = LoadObject<UMaterialInterface>(nullptr,
     TEXT("/Game/Art/L3/PulsePilot/M_L3PulsePilot.M_L3PulsePilot"));
 if (!Plane || !Material) return false;

 FActorSpawnParameters Params;
 Params.ObjectFlags |= RF_Transient;
 auto* Effect = World.SpawnActor<AWML3PulsePilot>(Start, FRotator::ZeroRotator, Params);
 if (!Effect) return false;

 const FVector Axis = End - Start;
 if (Axis.SizeSquared() > 1.f)
 {
  const FVector Mid = (Start + End) * .5f;
  FVector Side = FVector::CrossProduct(ViewOrigin - Mid, Axis).GetSafeNormal();
  if (Side.IsNearlyZero()) Side = FRotationMatrix::MakeFromX(Axis).GetScaledAxis(EAxis::Y);
  Effect->Beam->SetStaticMesh(Plane);
  Effect->Beam->SetWorldTransform(FTransform(FRotationMatrix::MakeFromXY(Axis, Side).ToQuat(),
      Mid, FVector(Axis.Size() / 100.f, .055f, 1.f)));
  Effect->BeamMaterial = Effect->Beam->CreateDynamicMaterialInstance(0, Material);
  Effect->BeamMaterial->SetVectorParameterValue(TEXT("Tint"),
      bHitTarget ? FLinearColor(.35f,.88f,1.f) : FLinearColor(.60f,.42f,.77f));
  Effect->Beam->SetVisibility(true);

  const FVector LaunchCenter = Start + Axis.GetSafeNormal() * FMath::Min(48.f, Axis.Size() * .25f);
  Effect->LaunchRing->SetStaticMesh(Plane);
  Effect->LaunchRing->SetWorldTransform(FTransform(FRotationMatrix::MakeFromZ(Axis).ToQuat(),
      LaunchCenter, FVector(.40f, .40f, 1.f)));
  Effect->LaunchMaterial = Effect->LaunchRing->CreateDynamicMaterialInstance(0, Material);
  Effect->LaunchMaterial->SetScalarParameterValue(TEXT("Ring"), 2.f);
  Effect->LaunchRing->SetVisibility(true);
 }

 if (!ImpactNormal.IsNearlyZero())
 {
  Effect->Ring->SetStaticMesh(Plane);
  Effect->Ring->SetWorldTransform(FTransform(FRotationMatrix::MakeFromZ(ImpactNormal).ToQuat(),
      End + ImpactNormal * 1.5f, FVector(1.14f,1.14f,1.f)));
  Effect->RingMaterial = Effect->Ring->CreateDynamicMaterialInstance(0, Material);
  Effect->RingMaterial->SetScalarParameterValue(TEXT("Ring"), 1.f);
  Effect->Ring->SetVisibility(true);
 }
 Effect->SetLifeSpan(Effect->RingMaterial ? RingSeconds : BeamSeconds);
 UE_LOG(LogTemp, Verbose, TEXT("L3_PULSE_EFFECT beam=%d launch=%d ring=%d length=%.1f"),
     Effect->Beam->IsVisible(), Effect->LaunchRing->IsVisible(), Effect->Ring->IsVisible(), Axis.Size());
 return true;
}

void AWML3PulsePilot::Tick(float DeltaSeconds)
{
 Super::Tick(DeltaSeconds);
 Age += DeltaSeconds;
 if (BeamMaterial)
 {
  BeamMaterial->SetScalarParameterValue(TEXT("Progress"), FMath::Clamp(Age / BeamSeconds, 0.f, 1.f));
  if (Age >= BeamSeconds) Beam->SetVisibility(false);
 }
 if (LaunchMaterial)
 {
  LaunchMaterial->SetScalarParameterValue(TEXT("Progress"), FMath::Clamp(Age / LaunchSeconds, 0.f, 1.f));
  if (Age >= LaunchSeconds) LaunchRing->SetVisibility(false);
 }
 if (RingMaterial)
  RingMaterial->SetScalarParameterValue(TEXT("Progress"), FMath::Clamp(Age / RingSeconds, 0.f, 1.f));
}
