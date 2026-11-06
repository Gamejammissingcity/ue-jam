#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WMNPCVisual.generated.h"
class AWMNode;
class AWMDirector;
class USkeletalMeshComponent;
class UAnimSequence;
/** Presentation only: keeps the authored interaction, collision and quest state unchanged. */
UCLASS() class WATERMIRRORTOWN_API AWMNPCVisual : public AActor {
 GENERATED_BODY()
public:
 AWMNPCVisual();
 virtual void Tick(float DeltaSeconds) override;
 void Initialize(AWMNode* InNode,AWMDirector* InDirector);
 UPROPERTY(VisibleAnywhere) USkeletalMeshComponent* Mesh;
 UPROPERTY() AWMNode* Node=nullptr;
 UPROPERTY() AWMDirector* Director=nullptr;
 UPROPERTY() UAnimSequence* Idle=nullptr;
 UPROPERTY() UAnimSequence* Talk=nullptr;
 UPROPERTY() UAnimSequence* Congratulations=nullptr;
 UPROPERTY() UAnimSequence* Playing=nullptr;
 UPROPERTY() TArray<AActor*> Replaced;
 bool bWasCompleted=false;
 float CelebrationRemaining=0;
};
