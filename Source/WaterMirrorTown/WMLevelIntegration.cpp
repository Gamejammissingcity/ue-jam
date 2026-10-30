#include "WMGameplay.h"
#include "WML2Cloud.h"
#include "WML3Maze.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"

bool AWMDirector::HasInteractionLineOfSight(const AWMNode* Node) const {
 auto* P=Player();if(!P||!IsValid(Node))return false;
 FCollisionQueryParams Query;Query.AddIgnoredActor(P);Query.AddIgnoredActor(Node);
 FHitResult Hit;
 return !GetWorld()->LineTraceSingleByChannel(Hit,P->Camera->GetComponentLocation(),Node->GetActorLocation(),ECC_Visibility,Query);
}

// Isolated runtime fixtures: never save or change authored map assets.
void AWMDirector::RunLevelIntegrationTests() {
 bool Passed=true;
 auto Check=[&](bool OK,const TCHAR* Label){TestCheck(OK,Label);Passed&=OK;};
 auto* P=Player();auto* S=State();if(!P||!S){Check(false,TEXT("Integration prerequisites"));FPlatformMisc::RequestExitWithStatus(false,1);return;}
 const auto Flags=S->Flags;const EWMWorld OldWorld=World;const FVector Original=P->GetActorLocation();
 const FVector Base(1000000,1000000,10000);
 TArray<AActor*> Fixtures;
 auto Mesh=[&](FVector At,FVector Scale){
  auto* A=GetWorld()->SpawnActor<AStaticMeshActor>(At,FRotator::ZeroRotator);Fixtures.Add(A);
  auto* C=A->GetStaticMeshComponent();C->SetMobility(EComponentMobility::Movable);
  C->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cube.Cube")));
  C->SetCollisionProfileName(TEXT("BlockAll"));A->SetActorScale3D(Scale);return A;
 };
 Mesh(Base-FVector(0,0,50),FVector(6,6,1));
 Check(SafeTeleport(Base+FVector(0,0,90)),TEXT("Integration pawn-blocking floor accepts safe landing"));
 auto* Ghost=Mesh(Base+FVector(1000,0,-50),FVector(6,6,1));Ghost->GetStaticMeshComponent()->SetCollisionResponseToChannel(ECC_Pawn,ECR_Ignore);
 const FVector Before=P->GetActorLocation();
 Check(!SafeTeleport(Base+FVector(1000,0,90))&&P->GetActorLocation().Equals(Before,1),TEXT("Integration visible non-supporting floor rejects landing without moving player"));
 auto* Node=GetWorld()->SpawnActor<AWMNode>(P->Camera->GetComponentLocation()+FVector(180,0,0),FRotator::ZeroRotator);Fixtures.Add(Node);
 Node->Id="__IntegrationReadable";Node->Kind=EWMKind::Readable;Node->Text=TEXT("integration fixture");
 auto* Wall=Mesh(Node->GetActorLocation()-FVector(40,0,0),FVector(.2,2,2));
 Focus=Node;Interact();Check(Dialogue.IsEmpty()&&!HasInteractionLineOfSight(Node),TEXT("Integration stale focus and direct interaction reject a wall close to target"));
 UseNode(Node);Check(Dialogue.IsEmpty(),TEXT("Integration direct interaction cannot bypass obstruction"));
 Wall->Tags.Add("NoCollision");ApplyWorld();UseNode(Node);
 Check(Dialogue==Node->Text,TEXT("Integration decorative no-collision geometry does not block interaction"));CloseDialogue(false);
 Node->WorldFilter=1;World=EWMWorld::Reality;UseNode(Node);Check(Dialogue.IsEmpty(),TEXT("Integration opposite-world node rejects interaction"));Node->WorldFilter=-1;
 bJournal=true;const int32 Revision=S->Revision;UseNode(Node);
 Check(Dialogue.IsEmpty()&&!TryCompleteLevel()&&S->Revision==Revision,TEXT("Integration modal UI blocks interaction and exit without state changes"));bJournal=false;
 auto* Tagged=Mesh(Base+FVector(3000,0,0),FVector(1));Tagged->Tags.Add("Reality");Tagged->Tags.Add("NoCollision");
 World=EWMWorld::Reality;ApplyWorld();Check(!Tagged->IsHidden()&&!Tagged->GetActorEnableCollision(),TEXT("Integration visible decoration remains non-colliding"));
 World=EWMWorld::Memory;ApplyWorld();Check(Tagged->IsHidden()&&!Tagged->GetActorEnableCollision(),TEXT("Integration opposite-world decoration hides without collision"));
 World=EWMWorld::Reality;
 if(Chapter==1){Tagged->Tags.Remove("NoCollision");Tagged->Tags.Add("Boat");S->Flags.Add("bL1BoatMoved",true);ApplyWorld();Check(!Tagged->GetActorEnableCollision(),TEXT("Integration completed boat cannot regain blocking from world tags"));}
 if(Chapter==2){Tagged->Tags.Remove("NoCollision");Tagged->Tags.Add("L2Mirror");S->Flags.Remove("bL2MirrorActive");ApplyWorld();Check(Tagged->IsHidden()&&!Tagged->GetActorEnableCollision(),TEXT("Integration locked mirror cannot regain visibility or collision from world tags"));}
 if(auto* Cloud=AWML2CloudDirector::Get(this)){
  if(auto* Maze=Cast<AWML3MazeDirector>(Cloud)){
   auto* Native=GetWorld()->SpawnActor<AWML3Block>();Fixtures.Add(Native);Native->WorldFilter=0;Native->RequiresFlag="__IntegrationMissing";Native->Tags.Add("Reality");Maze->Blocks.Add(Native);ApplyWorld();
   Check(Native->IsHidden()&&!Native->GetActorEnableCollision(),TEXT("Integration maze mechanism owns its state over generic world tags"));
   Native->RequiresFlag=NAME_None;Native->Tags.Add("NoCollision");Maze->Refresh();Check(!Native->IsHidden()&&!Native->GetActorEnableCollision(),TEXT("Integration maze refresh preserves explicit no-collision rendering"));Maze->Blocks.Remove(Native);
  }else{
   auto* Native=GetWorld()->SpawnActor<AWML2CloudPiece>();Fixtures.Add(Native);Native->WorldFilter=0;Native->RequiresFlag="__IntegrationMissing";Native->Tags.Add("Reality");Cloud->Pieces.Add(Native);ApplyWorld();
   Check(Native->IsHidden()&&!Native->GetActorEnableCollision(),TEXT("Integration cloud mechanism owns its state over generic world tags"));
   Native->RequiresFlag=NAME_None;Native->Tags.Add("NoCollision");Cloud->RefreshPieces();Check(!Native->IsHidden()&&!Native->GetActorEnableCollision(),TEXT("Integration cloud refresh preserves explicit no-collision rendering"));Cloud->Pieces.Remove(Native);
  }
 }
 for(auto* A:Fixtures)A->Destroy();Focus=nullptr;S->Flags=Flags;World=OldWorld;ApplyWorld();SafeTeleport(Original);
 Check(Passed,TEXT("LEVEL_INTEGRATION_AUDIT_COMPLETE"));FPlatformMisc::RequestExitWithStatus(false,Passed?0:1);
}