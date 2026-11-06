#include "WML3TownBaseVisual.h"
#include "Components/StaticMeshComponent.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
AWML3TownBaseVisual::AWML3TownBaseVisual(){
 PrimaryActorTick.bCanEverTick=false;
 RootComponent=CreateDefaultSubobject<USceneComponent>(TEXT("VisualRoot"));RootComponent->SetMobility(EComponentMobility::Static);
 Core=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Core"));Core->SetupAttachment(RootComponent);
 Rocks1=CreateDefaultSubobject<UHierarchicalInstancedStaticMeshComponent>(TEXT("Rocks1"));
 Rocks2=CreateDefaultSubobject<UHierarchicalInstancedStaticMeshComponent>(TEXT("Rocks2"));
 Rocks3=CreateDefaultSubobject<UHierarchicalInstancedStaticMeshComponent>(TEXT("Rocks3"));
 for(auto* C:{Rocks1.Get(),Rocks2.Get(),Rocks3.Get()})C->SetupAttachment(RootComponent);
 for(UStaticMeshComponent* C:{Core.Get(),static_cast<UStaticMeshComponent*>(Rocks1.Get()),static_cast<UStaticMeshComponent*>(Rocks2.Get()),static_cast<UStaticMeshComponent*>(Rocks3.Get())}){
  C->SetMobility(EComponentMobility::Static);C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
  C->SetGenerateOverlapEvents(false);C->SetCanEverAffectNavigation(false);C->SetCastShadow(false);
 }
 SetActorEnableCollision(false);
}
