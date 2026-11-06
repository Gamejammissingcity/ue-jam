#include "WML3CloudVisual.h"
#include "WML3Maze.h"
#include "Components/StaticMeshComponent.h"
#include "EngineUtils.h"
AWML3CloudVisual::AWML3CloudVisual(){
 PrimaryActorTick.bCanEverTick=true;PrimaryActorTick.bStartWithTickEnabled=false;PrimaryActorTick.TickGroup=TG_PostUpdateWork;
 RootComponent=CreateDefaultSubobject<USceneComponent>(TEXT("VisualRoot"));
 Display=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Display"));Accent=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Accent"));
 for(auto* C:{Display.Get(),Accent.Get()}){C->SetupAttachment(RootComponent);C->SetMobility(EComponentMobility::Movable);C->SetCollisionEnabled(ECollisionEnabled::NoCollision);C->SetGenerateOverlapEvents(false);C->SetCanEverAffectNavigation(false);C->SetCastShadow(false);}
 SetActorEnableCollision(false);
}
void AWML3CloudVisual::BeginPlay(){
 Super::BeginPlay();for(TActorIterator<AWML3MazeDirector> It(GetWorld());It;++It){Director=*It;break;}
 RestScale=Display->GetRelativeScale3D();bVisualReady=true;SetActorTickEnabled(Cast<AWML2CloudPiece>(Source)!=nullptr);Synchronize();
}
void AWML3CloudVisual::Tick(float Dt){Super::Tick(Dt);Synchronize();}
void AWML3CloudVisual::Synchronize(){
 if(!IsValid(Source)){SetActorHiddenInGame(true);return;}
 bool Enabled=!Source->IsHidden();
 if(auto* B=Cast<AWML3Block>(Source))Enabled&=B->bEnabled;
 if(auto* P=Cast<AWML2CloudPiece>(Source)){
  Enabled&=P->bEnabled;
  const float Age=Director?Director->Clock-P->LastTouch:100.f;
  const float Pulse=Age>=0&&Age<.65f?1.f+.12f*FMath::Sin(Age/.65f*PI):1.f;
  if(bVisualReady)Display->SetRelativeScale3D(RestScale*Pulse);
 }
 const FVector Position=Source->GetActorLocation()+Offset;
 if(!GetActorLocation().Equals(Position,.001f))SetActorLocation(Position);
 if(IsHidden()==Enabled)SetActorHiddenInGame(!Enabled);
}
void AWML3CloudVisual::Audit(){
 if(!Director||!Source)return;
 const bool SourceHidden=Source->IsHidden();const FVector P=Source->GetActorLocation();
 Source->SetActorHiddenInGame(true);Synchronize();Director->Verify(IsHidden(),TEXT("L3 replacement hides with original: ")+Source->GetName());
 Source->SetActorHiddenInGame(SourceHidden);Synchronize();
 Director->Verify(GetActorLocation().Equals(P+Offset,.01f)&&!GetActorEnableCollision()&&Display->GetCollisionEnabled()==ECollisionEnabled::NoCollision&&Accent->GetCollisionEnabled()==ECollisionEnabled::NoCollision,TEXT("L3 cosmetic follows source without collision: ")+Source->GetName());
 if(auto* R=Cast<AWML2CloudPiece>(Source)){
  const float Touch=R->LastTouch;R->LastTouch=Director->Clock-.325f;Synchronize();Director->Verify(Display->GetRelativeScale3D().X>RestScale.X,TEXT("L3 recharge activation feedback: ")+Source->GetName());R->LastTouch=Touch;Synchronize();
 }
}
