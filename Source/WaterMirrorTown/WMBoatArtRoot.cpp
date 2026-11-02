#include "WMBoatArtRoot.h"
#include "WMGameplay.h"
#include "Components/SceneComponent.h"
#include "EngineUtils.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

AWMBoatArtRoot::AWMBoatArtRoot() {
 SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("ArtRoot")));
 SetActorEnableCollision(false);
 PrimaryActorTick.bCanEverTick=true;
 PrimaryActorTick.TickGroup=TG_PostPhysics;
}

void AWMBoatArtRoot::BeginPlay() {
 Super::BeginPlay();
 const AActor* Parent=GetAttachParentActor();
 if(!Parent) {
  SetActorTickEnabled(false);
  return;
 }
 RestingOffsetCm=GetActorLocation()-Parent->GetActorLocation();
 for(TActorIterator<AWMDirector> It(GetWorld());It;++It) {
  if(It->Chapter==1) { Director=*It; break; }
 }
}

void AWMBoatArtRoot::Tick(float DeltaSeconds) {
 Super::Tick(DeltaSeconds);
 const AActor* Parent=GetAttachParentActor();
 if(!Parent||!Director.IsValid())return;
 const float Progress=Director->GetMechanismProgress();
 // Read-only progress also restores the pose after loading a mid-release or completed save.
 SetActorLocation(Parent->GetActorLocation()+RestingOffsetCm+ReleasedOffsetCm*Progress);
 if(Progress>=1&&!bReleasedPoseReported&&FParse::Param(FCommandLine::Get(),TEXT("WMVerifyStructureArt"))) {
  bReleasedPoseReported=true;
  UE_LOG(LogTemp,Display,TEXT("WM_BOAT_ART_RELEASED Pos=%s Parent=%s"),*GetActorLocation().ToString(),*Parent->GetActorLocation().ToString());
 }
}
