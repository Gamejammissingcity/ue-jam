#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WML3PulsePilot.generated.h"

class UMaterialInstanceDynamic;
class UStaticMeshComponent;

UCLASS()
class AWML3PulsePilot : public AActor
{
 GENERATED_BODY()
public:
 AWML3PulsePilot();
 static bool Play(UWorld& World, const FVector& Start, const FVector& End,
                  const FVector& ViewOrigin, const FVector& ImpactNormal, bool bHitTarget);
 virtual void Tick(float DeltaSeconds) override;

private:
 UPROPERTY() TObjectPtr<UStaticMeshComponent> Beam;
 UPROPERTY() TObjectPtr<UStaticMeshComponent> Ring;
 UPROPERTY() TObjectPtr<UStaticMeshComponent> LaunchRing;
 UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> BeamMaterial;
 UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> RingMaterial;
 UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> LaunchMaterial;
 float Age = 0.f;
};
