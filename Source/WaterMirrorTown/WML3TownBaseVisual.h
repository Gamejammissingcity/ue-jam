#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WML3TownBaseVisual.generated.h"
class UStaticMeshComponent;
class UHierarchicalInstancedStaticMeshComponent;
/** Static cosmetic terrain shell; the original town base retains its collision configuration. */
UCLASS() class WATERMIRRORTOWN_API AWML3TownBaseVisual : public AActor {
 GENERATED_BODY()
public:
 AWML3TownBaseVisual();
 UPROPERTY(EditAnywhere,Category="L3|Visual") TObjectPtr<AActor> Source;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Core;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UHierarchicalInstancedStaticMeshComponent> Rocks1;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UHierarchicalInstancedStaticMeshComponent> Rocks2;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UHierarchicalInstancedStaticMeshComponent> Rocks3;
};
