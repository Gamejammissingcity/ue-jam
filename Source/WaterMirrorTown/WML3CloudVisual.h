#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WML3CloudVisual.generated.h"
class UStaticMeshComponent;
class AWML3MazeDirector;
/** Presentation only. Source actor owns every collider, timer, movement and recharge event. */
UCLASS() class WATERMIRRORTOWN_API AWML3CloudVisual : public AActor {
 GENERATED_BODY()
public:
 AWML3CloudVisual();
 virtual void BeginPlay() override;
 virtual void Tick(float DeltaSeconds) override;
 UPROPERTY(EditAnywhere,Category="L3|Visual") TObjectPtr<AActor> Source;
 UPROPERTY(EditAnywhere,Category="L3|Visual") FVector Offset=FVector::ZeroVector;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Display;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Accent;
 UPROPERTY(Transient) TObjectPtr<AWML3MazeDirector> Director;
 void Synchronize();
 void Audit();
 bool bVisualReady=false;
 FVector RestScale=FVector::OneVector;
};
