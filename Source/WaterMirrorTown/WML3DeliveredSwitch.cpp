#include "WML3DeliveredSwitch.h"
#include "WML3Maze.h"
#include "Components/StaticMeshComponent.h"
#include "EngineUtils.h"
AWML3DeliveredSwitch::AWML3DeliveredSwitch(){
 PrimaryActorTick.bCanEverTick=true;PrimaryActorTick.TickGroup=TG_PostUpdateWork;
 RootComponent=CreateDefaultSubobject<USceneComponent>(TEXT("VisualRoot"));
 HandlePivot=CreateDefaultSubobject<USceneComponent>(TEXT("HandlePivot"));HandlePivot->SetupAttachment(RootComponent);
 SignPivot=CreateDefaultSubobject<USceneComponent>(TEXT("SignPivot"));SignPivot->SetupAttachment(RootComponent);
 Base=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Base"));Housing=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Housing"));Handle=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Handle"));Sign=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Sign"));
 for(auto* C:{Base.Get(),Housing.Get(),Handle.Get(),Sign.Get()}){C->SetupAttachment(C==Handle.Get()?HandlePivot.Get():C==Sign.Get()?SignPivot.Get():RootComponent.Get());C->SetMobility(EComponentMobility::Movable);C->SetCollisionEnabled(ECollisionEnabled::NoCollision);C->SetGenerateOverlapEvents(false);C->SetCanEverAffectNavigation(false);C->SetCastShadow(false);}
 SetActorEnableCollision(false);
}
void AWML3DeliveredSwitch::BeginPlay(){Super::BeginPlay();ConfigureSignPivot();for(TActorIterator<AWML3MazeDirector> It(GetWorld());It;++It){Director=*It;break;}Synchronize(0);}
void AWML3DeliveredSwitch::Tick(float Dt){Super::Tick(Dt);Synchronize(Dt);}
void AWML3DeliveredSwitch::Synchronize(float Dt){
 if(!Director||!Director->Quest)return;
 auto* Q=Director->Quest;SetActorHiddenInGame(Q->World!=EWMWorld::Reality);
 if(!Q->bPaused&&!Q->bWon){const float Goal=Director->Has("L3_FountainStarted")||Director->Has("L3_M5Active")?PulledAngle:0.f;CurrentAngle=Dt<=0?Goal:FMath::FInterpTo(CurrentAngle,Goal,Dt,7.f);HandlePivot->SetRelativeRotation(FRotator(0,0,CurrentAngle));SignPivot->SetRelativeRotation(FRotator(0,0,-90.f*CurrentAngle/FMath::Max(1.f,PulledAngle)));}
}
void AWML3DeliveredSwitch::Audit(const FString& State){
 Synchronize(0);if(!Director||!Director->Quest)return;
 const bool Active=Director->Has("L3_FountainStarted")||Director->Has("L3_M5Active");bool OK=IsHidden()==(Director->Quest->World!=EWMWorld::Reality)&&!GetActorEnableCollision();
 if(!Director->Quest->bPaused)OK&=FMath::IsNearlyEqual(CurrentAngle,Active?PulledAngle:0.f);
 OK&=FMath::IsNearlyEqual(SignPivot->GetRelativeRotation().Roll,-90.f*CurrentAngle/FMath::Max(1.f,PulledAngle),.01f);
 for(auto* C:{Base.Get(),Housing.Get(),Handle.Get(),Sign.Get()})OK&=C->GetStaticMesh()&&C->GetCollisionEnabled()==ECollisionEnabled::NoCollision&&!C->GetGenerateOverlapEvents();
 if(Director->Quest->bPaused){const float Before=CurrentAngle;Synchronize(1);OK&=CurrentAngle==Before;}
 Director->Verify(OK,TEXT("L3_DELIVERED_SWITCH_")+State);
}

void AWML3DeliveredSwitch::ConfigureSignPivot(){
 if(!Sign->GetStaticMesh())return;
 const FVector Pivot=Sign->GetStaticMesh()->GetBounds().Origin;
 SignPivot->SetRelativeLocation(Pivot);Sign->AttachToComponent(SignPivot,FAttachmentTransformRules::KeepRelativeTransform);Sign->SetRelativeLocation(-Pivot);
}
