#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WMBoatArtRoot.generated.h"

class AWMDirector;

// Optional presentation root: the collision boat still owns its original route and save state.
UCLASS()
class WATERMIRRORTOWN_API AWMBoatArtRoot : public AActor {
 GENERATED_BODY()
public:
 AWMBoatArtRoot();
 virtual void BeginPlay() override;
 virtual void Tick(float DeltaSeconds) override;

 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Water Mirror|Art")
 FVector ReleasedOffsetCm=FVector(-220,0,-180);

private:
 TWeakObjectPtr<AWMDirector> Director;
 FVector RestingOffsetCm=FVector::ZeroVector;
 bool bReleasedPoseReported=false;
};
