#include "WML3TargetVisual.h"
#include "WML3Maze.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "EngineUtils.h"

AWML3TargetVisual::AWML3TargetVisual(){
 PrimaryActorTick.bCanEverTick=true;
 PrimaryActorTick.TickGroup=TG_PostUpdateWork;
 RootComponent=CreateDefaultSubobject<USceneComponent>(TEXT("VisualRoot"));
 Emblem=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Emblem"));
 Pedestal=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Pedestal"));
 Cap=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Cap"));
 for(auto* C:{Emblem.Get(),Pedestal.Get(),Cap.Get()}){
  C->SetupAttachment(RootComponent);C->SetMobility(EComponentMobility::Movable);
  C->SetCollisionEnabled(ECollisionEnabled::NoCollision);C->SetGenerateOverlapEvents(false);
  C->SetCanEverAffectNavigation(false);
 }
 SetActorEnableCollision(false);
}
void AWML3TargetVisual::BeginPlay(){
 Super::BeginPlay();
 for(TActorIterator<AWML3MazeDirector> It(GetWorld());It;++It){Director=*It;break;}
 Feedback=Emblem->CreateDynamicMaterialInstance(FeedbackSlot);
 Synchronize(0);
}
void AWML3TargetVisual::Tick(float Dt){Super::Tick(Dt);Synchronize(Dt);}
bool AWML3TargetVisual::IsActivated()const{
 if(!Director||!Target)return false;
 const FName Id=Target->Id;
 if(Id=="StairA")return Director->StairAOrientation==1;
 if(Id=="StairB")return Director->StairBOrientation==1;
 if(Id=="AnchorA")return Director->Has("L3_AnchorAActive");
 if(Id=="AnchorB")return Director->Has("L3_AnchorBActive");
 return Director->Has(FName(*(TEXT("L3_")+Id.ToString())));
}
void AWML3TargetVisual::ShowHitFeedback(){HitFlash=.4f;Synchronize(0);}
void AWML3TargetVisual::Synchronize(float Dt){
 if(!Director||!Director->Quest||!Target){SetActorHiddenInGame(true);return;}
 SetActorHiddenInGame(!Target->bEnabled||Target->IsHidden());
 if(!Director->Quest->bPaused&&!Director->Quest->bWon)HitFlash=FMath::Max(0.f,HitFlash-FMath::Max(0.f,Dt));
 if(Feedback){
  const float Flash=HitFlash/.4f;
  const FLinearColor State=IsActivated()?FLinearColor(.12f,.9f,.65f):FLinearColor(.55f,.16f,.85f);
  Feedback->SetVectorParameterValue(TEXT("FeedbackColor"),FMath::Lerp(State,FLinearColor(.65f,1.f,1.f),Flash));
  Feedback->SetScalarParameterValue(TEXT("FeedbackStrength"),4096.f+8192.f*Flash);
 }
}
void AWML3TargetVisual::Audit(){
 if(!Director||!Director->Quest||!Target)return;
 auto* Q=Director->Quest;auto* S=Q->State();const auto Flags=S->Flags;const auto World=Q->World;
 const bool Paused=Q->bPaused;const int A=Director->StairAOrientation,B=Director->StairBOrientation;
 const FName Id=Target->Id;
 const FName Key=Id=="AnchorA"?FName("L3_AnchorAActive"):Id=="AnchorB"?FName("L3_AnchorBActive"):FName(*(TEXT("L3_")+Id.ToString()));
 Q->World=Target->WorldFilter==0?EWMWorld::Reality:EWMWorld::Memory;Q->bPaused=false;
 S->Flags.Remove(Key);Director->StairAOrientation=0;Director->StairBOrientation=0;HitFlash=0;Director->Refresh();
 Director->Verify(Feedback&&!IsActivated()&&!IsHidden(),TEXT("L3 target visual idle: ")+Id.ToString());
 FHitResult Hit;FCollisionQueryParams Params;Params.AddIgnoredActor(Q->Player());
 const FVector Center=Target->GetActorLocation();GetWorld()->LineTraceSingleByChannel(Hit,Center-FVector(0,200,0),Center,ECC_Visibility,Params);
 Director->Verify(Hit.GetActor()==Target&&!Target->Mesh->IsVisible(),TEXT("L3 original hidden target receives ray: ")+Id.ToString());
 ShowHitFeedback();const float Flash=HitFlash;Q->bPaused=true;Synchronize(.2f);
 Director->Verify(HitFlash==Flash&&Feedback&&Feedback->K2_GetScalarParameterValue(TEXT("FeedbackStrength"))>4096,TEXT("L3 target hit flash pauses: ")+Id.ToString());
 Q->bPaused=false;Synchronize(.5f);Director->Verify(HitFlash==0,TEXT("L3 target hit flash decays: ")+Id.ToString());
 S->Flags.Add(Key,true);Director->StairAOrientation=1;Director->StairBOrientation=1;Director->Refresh();
 const FLinearColor Color=Feedback?Feedback->K2_GetVectorParameterValue(TEXT("FeedbackColor")):FLinearColor::Black;
 Director->Verify(IsActivated()&&Color.G>Color.R,TEXT("L3 target active/orientation feedback: ")+Id.ToString());
 Q->World=Q->World==EWMWorld::Reality?EWMWorld::Memory:EWMWorld::Reality;Director->Refresh();
 Director->Verify(IsHidden()&&!GetActorEnableCollision(),TEXT("L3 target visual world hiding: ")+Id.ToString());
 bool NoCollision=true;for(auto* C:{Emblem.Get(),Pedestal.Get(),Cap.Get()})NoCollision&=C->GetStaticMesh()&&C->GetCollisionEnabled()==ECollisionEnabled::NoCollision&&!C->GetGenerateOverlapEvents();
 Director->Verify(NoCollision,TEXT("L3 target cosmetics never intercept interaction: ")+Id.ToString());
 S->Flags=Flags;Q->World=World;Q->bPaused=Paused;Director->StairAOrientation=A;Director->StairBOrientation=B;HitFlash=0;Director->Refresh();S->Flags=Flags;
}
void AWML3MazeDirector::TargetVisualAudit(){
 int Count=0;TSet<AWML3Block*> Covered;
 for(TActorIterator<AWML3TargetVisual> It(GetWorld());It;++It){++Count;Covered.Add(It->Target);It->Audit();}
 Verify(Count==7&&Covered.Num()==7,TEXT("L3 seven unique target visuals covered"));
}
