#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WML3FountainVisual.generated.h"
class AWML3MazeDirector;
class UStaticMeshComponent;
class UInstancedStaticMeshComponent;
class UMaterialInstanceDynamic;

/** Presentation only: reads the existing L3 mechanism, never advances quest progress. */
UCLASS() class WATERMIRRORTOWN_API AWML3FountainVisual : public AActor {
 GENERATED_BODY()
public:
 AWML3FountainVisual();
 virtual void BeginPlay() override;
 virtual void Tick(float DeltaSeconds) override;
 void Synchronize(float DeltaSeconds);
 void Audit(const FString& State);
 UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Jets;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> UpperFall;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> LowerFall;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Splash;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> BaseWaterSurface;
 UPROPERTY(EditAnywhere,Category="L3|Visual") float BaseWaterLowZ=22.5f;
 UPROPERTY(EditAnywhere,Category="L3|Visual") float BaseWaterRadiusLow=180.f;
 UPROPERTY(EditAnywhere,Category="L3|Visual") float BaseWaterRadiusFull=350.f;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> UpperPool;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> MiddlePool;
 UPROPERTY(VisibleAnywhere) TArray<TObjectPtr<UInstancedStaticMeshComponent>> BaseRipples;
 UPROPERTY(VisibleAnywhere) TArray<TObjectPtr<UInstancedStaticMeshComponent>> MiddleRipples;
 UPROPERTY(Transient) TObjectPtr<AWML3MazeDirector> Director;
 UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> Materials;
 UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> LowerMaterial;
 UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> BaseWaterMaterial;
 float VisualTime=0;
};
