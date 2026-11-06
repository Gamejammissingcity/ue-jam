#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WML3TargetVisual.generated.h"
class AWML3Block;
class AWML3MazeDirector;
class UStaticMeshComponent;
class UMaterialInstanceDynamic;

/** Cosmetic companion: original target remains the sole hit-test and quest authority. */
UCLASS() class WATERMIRRORTOWN_API AWML3TargetVisual : public AActor {
 GENERATED_BODY()
public:
 AWML3TargetVisual();
 virtual void BeginPlay() override;
 virtual void Tick(float DeltaSeconds) override;
 UPROPERTY(EditAnywhere,Category="L3|Visual") TObjectPtr<AWML3Block> Target;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Emblem;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Pedestal;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Cap;
 UPROPERTY(EditAnywhere,Category="L3|Visual") int32 FeedbackSlot=2;
 UPROPERTY(Transient) TObjectPtr<AWML3MazeDirector> Director;
 UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> Feedback;
 void Synchronize(float DeltaSeconds);
 void ShowHitFeedback();
 bool IsActivated() const;
 void Audit();
 float HitFlash=0;
};
