#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WML3DeliveredSwitch.generated.h"
class AWML3MazeDirector;
class UStaticMeshComponent;
UCLASS() class WATERMIRRORTOWN_API AWML3DeliveredSwitch : public AActor {
 GENERATED_BODY()
public:
 AWML3DeliveredSwitch();
 virtual void BeginPlay() override;
 virtual void Tick(float DeltaSeconds) override;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Base;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Housing;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Handle;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Sign;
 UPROPERTY(VisibleAnywhere) TObjectPtr<USceneComponent> HandlePivot;
 UPROPERTY(VisibleAnywhere) TObjectPtr<USceneComponent> SignPivot;
 UFUNCTION(BlueprintCallable,Category="L3|Visual") void ConfigureSignPivot();
 UPROPERTY(Transient) TObjectPtr<AWML3MazeDirector> Director;
 UPROPERTY(EditAnywhere,Category="L3|Visual") float PulledAngle=55.f;
 float CurrentAngle=0;
 void Synchronize(float DeltaSeconds);
 void Audit(const FString& State);
};
