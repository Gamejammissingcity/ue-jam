#include "WML3FountainVisual.h"
#include "WML3Maze.h"
#include "Components/StaticMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "EngineUtils.h"

AWML3FountainVisual::AWML3FountainVisual(){
 PrimaryActorTick.bCanEverTick=true;
 PrimaryActorTick.TickGroup=TG_PostUpdateWork;
 RootComponent=CreateDefaultSubobject<USceneComponent>(TEXT("FountainVisualRoot"));
 auto Setup=[this](UStaticMeshComponent* C){
  C->SetupAttachment(RootComponent);C->SetMobility(EComponentMobility::Movable);
  C->SetCollisionEnabled(ECollisionEnabled::NoCollision);C->SetGenerateOverlapEvents(false);
  C->SetCastShadow(false);C->bAffectDistanceFieldLighting=false;C->SetCanEverAffectNavigation(false);
 };
 Jets=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Jets"));Setup(Jets);
 UpperFall=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("UpperFall"));Setup(UpperFall);
 LowerFall=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("LowerFall"));Setup(LowerFall);
 Splash=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Splash"));Setup(Splash);
 BaseWaterSurface=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("BaseWaterSurface"));Setup(BaseWaterSurface);
 UpperPool=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("UpperPool"));Setup(UpperPool);
 MiddlePool=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("MiddlePool"));Setup(MiddlePool);
 for(int32 I=0;I<3;++I){
  auto* B=CreateDefaultSubobject<UInstancedStaticMeshComponent>(*FString::Printf(TEXT("BaseRipple%d"),I));Setup(B);BaseRipples.Add(B);
  auto* M=CreateDefaultSubobject<UInstancedStaticMeshComponent>(*FString::Printf(TEXT("MiddleRipple%d"),I));Setup(M);MiddleRipples.Add(M);
 }
 SetActorEnableCollision(false);
}
void AWML3FountainVisual::BeginPlay(){
 Super::BeginPlay();
 for(TActorIterator<AWML3MazeDirector> It(GetWorld());It;++It){Director=*It;break;}
 TArray<UStaticMeshComponent*> Components;GetComponents(Components);
 for(auto* C:Components){
  if(auto* MID=C->CreateDynamicMaterialInstance(0)){
   MID->SetScalarParameterValue(TEXT("UseFixedTime"),1);Materials.Add(MID);
   if(C==LowerFall)LowerMaterial=MID;
   if(C==BaseWaterSurface)BaseWaterMaterial=MID;
  }
 }
 Synchronize(0);
}
void AWML3FountainVisual::Tick(float Dt){Super::Tick(Dt);Synchronize(Dt);}
void AWML3FountainVisual::Synchronize(float Dt){
 if(!Director||!Director->Quest)return;
 if(!BaseWaterMaterial)if(auto* Water=Director->Block("FountainWater")){
  BaseWaterMaterial=Water->Mesh->CreateDynamicMaterialInstance(0);
  if(BaseWaterMaterial){BaseWaterMaterial->SetScalarParameterValue(TEXT("UseFixedTime"),1);Materials.Add(BaseWaterMaterial);}
 }
 auto* Q=Director->Quest;
 const bool Started=Director->Has("L3_FountainStarted")||Director->Has("L3_M5Active");
 const bool Visible=Started&&Q->World==EWMWorld::Reality;
 SetActorHiddenInGame(!Visible);
 if(Visible&&!Q->bPaused&&!Q->bWon)VisualTime+=FMath::Max(0.f,Dt);
 for(auto M:Materials)M->SetScalarParameterValue(TEXT("FixedTime"),VisualTime);
 const float Rise=AWMDirector::WaterRiseHeight*Director->GetFountainProgress();
 if(BaseWaterSurface->GetStaticMesh()){
  const float Progress=Director->GetFountainProgress(),Radius=FMath::Lerp(BaseWaterRadiusLow,BaseWaterRadiusFull,Progress);
  BaseWaterSurface->SetRelativeLocation(FVector(0,0,BaseWaterLowZ+Rise));BaseWaterSurface->SetRelativeScale3D(FVector(Radius/50.f,Radius/50.f,.012f));BaseWaterSurface->SetVisibility(Progress>.12f);
 }
 if(LowerMaterial)LowerMaterial->SetScalarParameterValue(TEXT("WaterRiseCm"),Rise);
 Splash->SetRelativeLocation(FVector(0,0,Rise));
 for(auto C:BaseRipples)C->SetRelativeLocation(FVector(0,0,Rise));
}

void AWML3FountainVisual::Audit(const FString& State){
 Synchronize(0);
 if(!Director||!Director->Quest)return;
 const bool Visible=Director->Quest->World==EWMWorld::Reality&&(Director->Has("L3_FountainStarted")||Director->Has("L3_M5Active"));
 const float Rise=70*Director->GetFountainProgress();
 bool OK=IsHidden()!=Visible&&LowerMaterial&&BaseWaterMaterial&&Materials.Num()==13;
 OK&=FMath::IsNearlyEqual(LowerMaterial?LowerMaterial->K2_GetScalarParameterValue(TEXT("WaterRiseCm")):-1,Rise);
 OK&=FMath::IsNearlyEqual(Splash->GetRelativeLocation().Z,Rise);
 for(auto C:BaseRipples)OK&=C->GetInstanceCount()==8&&FMath::IsNearlyEqual(C->GetRelativeLocation().Z,Rise);
 TArray<UStaticMeshComponent*> Components;GetComponents(Components);
 for(auto* C:Components)if(C!=BaseWaterSurface||C->GetStaticMesh())OK&=C->GetStaticMesh()&&C->GetCollisionEnabled()==ECollisionEnabled::NoCollision&&!C->CastShadow;
 if(Director->Quest->bPaused){const float Before=VisualTime;Synchronize(1);OK&=VisualTime==Before;}
 Director->Verify(OK,TEXT("L3_FOUNTAIN_EFFECTS_")+State);
}
