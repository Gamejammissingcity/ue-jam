#include "WMNPCVisual.h"
#include "WMGameplay.h"
#include "Components/SkeletalMeshComponent.h"
#include "Animation/AnimSequence.h"
#include "Engine/SkeletalMesh.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
AWMNPCVisual::AWMNPCVisual(){PrimaryActorTick.bCanEverTick=true;Mesh=CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("DeliveredNPC"));SetRootComponent(Mesh);Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);Mesh->SetAnimationMode(EAnimationMode::AnimationSingleNode);}
void AWMNPCVisual::Initialize(AWMNode* InNode,AWMDirector* InDirector){
 Node=InNode;Director=InDirector;const bool Doctor=Node->Id==TEXT("Doctor");
 const FString Base=Doctor?TEXT("/Game/Art/NPC/Normalized/Doctor/"):TEXT("/Game/Art/NPC/Normalized/Innkeeper/");
 auto* Asset=LoadObject<USkeletalMesh>(nullptr,*(Base+(Doctor?TEXT("SK_Doctor"):TEXT("SK_Innkeeper"))));
 if(!Asset){UE_LOG(LogTemp,Error,TEXT("WM_NPC_MISSING %s"),*Base);Destroy();return;}
 Mesh->SetSkeletalMeshAsset(Asset);
 Idle=LoadObject<UAnimSequence>(nullptr,*(Base+(Doctor?TEXT("SK_Doctor_Anim_骨架_001_骨架_001_骨架_001_doctor_idle"):TEXT("SK_Innkeeper_Anim_骨架_骨架_骨架_idle"))));
 Talk=LoadObject<UAnimSequence>(nullptr,*(Base+(Doctor?TEXT("SK_Doctor_Anim_骨架_001_骨架_001_骨架_001_doctor_talk"):TEXT("SK_Innkeeper_Anim_骨架_骨架_骨架_talk"))));
 if(Doctor)Congratulations=LoadObject<UAnimSequence>(nullptr,*(Base+TEXT("SK_Doctor_Anim_骨架_001_骨架_001_骨架_001_doctor_congratulate")));
 // Exported models retain Blender offsets. Normalize their actual bounds, not the interaction point.
 const FBoxSphereBounds Bounds=Asset->GetBounds();const float Scale=170.f/FMath::Max(1.f,float(Bounds.BoxExtent.Z*2));SetActorScale3D(FVector(Scale));
 // Exact delivery placeholders only; do not hide nearby buildings or props.
 for(TActorIterator<AActor>I(GetWorld());I;++I){const FString Name=I->GetName();
  if(FVector::Dist2D(I->GetActorLocation(),Node->GetActorLocation())<5.f && (Doctor?(Name==TEXT("StaticMeshActor_14")||Name==TEXT("StaticMeshActor_15")):Name==TEXT("StaticMeshActor_20"))){Replaced.Add(*I);I->SetActorHiddenInGame(true);I->SetActorEnableCollision(false);}
 }
 FVector Floor=Node->GetActorLocation();Floor.Z-=90.f;
 FHitResult Hit;FCollisionQueryParams Query(SCENE_QUERY_STAT(WMNPCFloor),false,this);Query.AddIgnoredActor(Node);
 if(GetWorld()->LineTraceSingleByChannel(Hit,Floor+FVector(0,0,50),Floor-FVector(0,0,200),ECC_Visibility,Query))Floor=Hit.ImpactPoint;
 const FVector BasePoint=Bounds.Origin-FVector(0,0,Bounds.BoxExtent.Z);SetActorLocation(Floor-BasePoint*Scale);
 if(Idle){Mesh->PlayAnimation(Idle,true);Playing=Idle;}
 bWasCompleted=Director->Has(TEXT("bL2DoctorFinished"));
 UE_LOG(LogTemp,Display,TEXT("WM_NPC_READY %s height=170 idle=%d talk=%d materials=%d"),*Node->Id.ToString(),Idle!=nullptr,Talk!=nullptr,Asset->GetMaterials().Num());
}
void AWMNPCVisual::Tick(float Delta){
 Super::Tick(Delta);if(!IsValid(Node)||!IsValid(Director))return;
 const bool Visible=Node->WorldFilter<0||Node->WorldFilter==int32(Director->World);SetActorHiddenInGame(!Visible);
 for(auto* Old:Replaced)if(IsValid(Old)){Old->SetActorHiddenInGame(true);Old->SetActorEnableCollision(false);}
 const bool Completed=Director->Has(TEXT("bL2DoctorFinished"));if(Completed&&!bWasCompleted&&Congratulations)CelebrationRemaining=Congratulations->GetPlayLength();bWasCompleted=Completed;
 CelebrationRemaining=FMath::Max(0.f,CelebrationRemaining-Delta);
 UAnimSequence* Desired=CelebrationRemaining>0?Congratulations:Director->DialogueNode==Node&&!Director->Dialogue.IsEmpty()&&Talk?Talk:Idle;
 if(Desired&&Desired!=Playing){Mesh->PlayAnimation(Desired,Desired!=Congratulations);Playing=Desired;}
}
