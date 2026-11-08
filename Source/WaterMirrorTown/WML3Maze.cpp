#include "WML3Maze.h"
#include "WMAuthoredCopy.h"
#include "WMLocalization.h"
#include "Engine/DirectionalLight.h"
#include "Engine/SkyLight.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "WML3TargetVisual.h"
#include "WML3PulsePilot.h"
#include "WML3CloudVisual.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"
#include "GameFramework/SpringArmComponent.h"

AWML3Block::AWML3Block(){Mesh=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("ReplaceableMesh"));RootComponent=Mesh;Mesh->SetMobility(EComponentMobility::Movable);}
AWML3MazeDirector::AWML3MazeDirector(){bMovementOnly=true;DashSpeed=2100;}
void AWML3MazeDirector::Input(float Dt){if(!bMazeTest&&!bAudit)Super::Input(Dt);}
void AWML3MazeDirector::RefreshPieces(){Super::RefreshPieces();Refresh();}
void AWML3MazeDirector::Set(FName F){FString S=F.ToString();if(S.StartsWith(TEXT("bL2")))S=TEXT("L3_")+S.Mid(3);Super::Set(FName(*S));}
AWML3Block* AWML3MazeDirector::Block(FName Id)const{for(auto* B:Blocks)if(B->Id==Id)return B;return nullptr;}
void AWML3MazeDirector::BeginPlay(){
 Super::BeginPlay();bTest=false;
 for(TActorIterator<AWML3Block>I(GetWorld());I;++I)Blocks.Add(*I);
 for(TActorIterator<AWML3Point>I(GetWorld());I;++I)Points.Add(*I);
 bMazeTest=FParse::Param(FCommandLine::Get(),TEXT("WMTestL3"))||FParse::Param(FCommandLine::Get(),TEXT("WMTest"));
 bAudit=FParse::Param(FCommandLine::Get(),TEXT("WML3Audit"));
 if(Quest&&Quest->State()&&(bMazeTest||bAudit))Quest->State()->OnLevelCompleted.AddDynamic(this,&AWML3MazeDirector::ObserveCompletion);
 if(!Quest||!Quest->State()||!Quest->State()->PendingRestore){Set("L3_Started");if(Has("bL1ClueCollected"))Set("L3_Evidence_L1");if(Has("bL2ClueCollected"))Set("L3_Evidence_L2");}
 if(auto* Water=Block("FountainWater"))FountainHighPoint=Water->GetActorLocation();
 StairAOrientation=Has("L3_StairANorth")?1:0;StairBOrientation=Has("L3_StairBAcross")?1:0;
 Refresh();
}
void AWML3MazeDirector::Refresh(){
 if(!Quest)return;SealCount=int(Has("L3_N1"))+int(Has("L3_N2"))+int(Has("L3_N3"));
 if(SealCount==3)Set("L3_M7Unlocked");
 if(Has("L3_AnchorAActive")&&Has("L3_AnchorBActive"))Set("L3_M8Available");
 for(auto* B:Blocks){
  bool On=B->WorldFilter<0||B->WorldFilter==int(Quest->World);
  On&=B->RequiresFlag.IsNone()||Has(B->RequiresFlag);
  if(B->StairGroup)On&=B->Orientation==(B->StairGroup==1?StairAOrientation:StairBOrientation);
  if(B->bTimed&&B->Expiry>=0&&Clock>B->Expiry)On=false;
  B->Mesh->SetCollisionResponseToChannel(ECC_Pawn,B->bTarget?ECR_Ignore:ECR_Block);
  B->bEnabled=On;B->SetActorHiddenInGame(!On);B->SetActorEnableCollision(On&&!B->ActorHasTag("NoCollision"));
  UpdateBlockPresentation(*B);
 }
 ApplyFountainVisual();
 for(TActorIterator<AWML3TargetVisual> It(GetWorld());It;++It)It->Synchronize(0);
 for(TActorIterator<AWML3CloudVisual> V(GetWorld());V;++V)V->Synchronize();
 UpdateSealLinks();
}
void AWML3MazeDirector::SaveCheckpoint(AWML3Point* N){
 CPIndex=N->CPIndex;CurrentCP=CPIndex;Quest->Checkpoint=N->SafePoint;Quest->CheckpointWorld=Quest->World;Quest->bCheckpointThird=N->bArrivalThird;
 Quest->State()->RecordCheckpoint(FTransform(Quest->Player()->GetControlRotation(),Quest->Checkpoint),Quest->bCheckpointThird,Quest->World==EWMWorld::Memory);
 const FName CheckpointFlag(*FString::Printf(TEXT("L3_CP%d"),CPIndex));
 const bool bFirstVisit=!Has(CheckpointFlag);
 Set(CheckpointFlag);
 if(bFirstVisit)Quest->Notify(WMTranslate(TEXT("在这里歇一歇吧。若跌落，会回到这处歇脚地。")),3);
}
bool AWML3MazeDirector::Transfer(AWML3Point* N){
 if(MirrorCooldown>0)return false;
 EWMWorld Old=Quest->World;Quest->World=N->DestinationWorld==0?EWMWorld::Reality:EWMWorld::Memory;Quest->ApplyWorld();Refresh();
 if(!Quest->SafeTeleport(N->SafePoint)){Quest->World=Old;Quest->ApplyWorld();Refresh();Quest->Notify(TEXT("落点受阻，水镜未切换。可返回安全平台重试。"),4);return false;}
 Quest->PlayMirrorWaterDrop(N->Id);
 Quest->Checkpoint=N->SafePoint;Quest->CheckpointWorld=Quest->World;Quest->bCheckpointThird=N->bArrivalThird;
 Quest->Player()->CameraMode(N->bArrivalThird);Quest->Player()->GetController()->SetControlRotation(FRotator(-5,N->ArrivalYaw,0));
 if(auto* PC=Cast<APlayerController>(Quest->Player()->GetController()))
  if(PC->PlayerCameraManager)PC->PlayerCameraManager->StartCameraFade(1.f,0.f,.35f,FLinearColor(.015f,.08f,.14f),false,false);
 Quest->State()->SetWorldState(Quest->World==EWMWorld::Memory);Quest->State()->RecordCheckpoint(FTransform(Quest->Player()->GetControlRotation(),Quest->Checkpoint),Quest->bCheckpointThird,Quest->World==EWMWorld::Memory);
 ResetAbilities();MirrorCooldown=.7f;Set(FName(*(TEXT("L3_Used_")+N->Id.ToString())));
 if(N->Id=="M6")Set("L3_M6Reached");if(N->Id=="CloudGate")Set("L3_CloudEntered");
 if(N->Id=="M6"&&Quest->World==EWMWorld::Reality)WMStoryBeat(*Quest,TEXT("bStoryL3OtherSide"),{TEXT("S39")});
 if(N->Id=="CloudGate")WMStoryBeat(*Quest,TEXT("bStoryL3Tower"),{TEXT("S36")});
 if(N->Id=="M9")WMStoryBeat(*Quest,TEXT("bStoryL3Epilogue"),{TEXT("D53"),TEXT("D54"),TEXT("D55")});
 if(N->Id=="M10")Set("L3_ReturnedToReality");
 Quest->Notify(TEXT("脚下又是稳固的路了。水记住了你走到的地方。"),2);return true;
}
bool AWML3MazeDirector::Interact(AWMNode* Base){
 auto* N=Cast<AWML3Point>(Base);if(!N)return false;
 const FName Id=N->Id;
 auto Reject=[&](const TCHAR* T){Quest->Notify(T,4);};
 if(Id=="FountainLever"){StartFountain();return true;}
 if(Id=="RouteIntel"){Set("L3_RouteIntelKnown");Quest->Dialogue=N->Text;return true;}
 if(Id=="EvidenceL1"||Id=="EvidenceL2"||Id=="ArchiveMap"){
  if(N->Text.IsEmpty()){Quest->Notify(TEXT("证据内容不可用，尚未记录"),3);return true;}
  Quest->State()->AddEvidence(FName(*(TEXT("L3.")+Id.ToString())),N->Text);
  Set(Id=="EvidenceL1"?FName("L3_Evidence_L1"):Id=="EvidenceL2"?FName("L3_Evidence_L2"):FName("L3_MapRead"));
  Quest->EvidenceTitle=N->DisplayName;Quest->DialogueNode=N;Quest->Dialogue=N->Text;return true;
 }
 if(Id.ToString().StartsWith(TEXT("Choice"))){
  Quest->Notify(ChooseArchiveRoute(Id),4);return true;
 }
 if(Id=="M5"||Id=="M5Return"){if(!Has("L3_M5Active")){Reject(TEXT("水面还没有醒来。先拉动喷泉旁的水闸吧。"));return true;}}
 if(Id=="M7"||Id=="M7Return"){if(!Has("L3_M7Unlocked")){WMStoryBeat(*Quest,TEXT("bStoryL3Bound"),{TEXT("S37")});Reject(TEXT("三束光牵住了水面。用记忆冲击解开封印：一处在街面，一处需登上高台，最后一处要从露台看过去。"));return true;}}
 if(Id=="M8"){if(!Has("L3_M8Available")){Reject(TEXT("归路还缺两枚记忆印记。让云阶带你去高处和对岸，把它们都唤醒。"));return true;}}
 if(Id=="Shortcut"||Id=="ShortcutBack"){if(!Has("L3_AnchorBActive")){Reject(TEXT("对岸的记忆印记还未醒来。点亮它，这条归路就不会再消失。"));return true;}}
 if(Id=="M9"&&!Has("L3_M9Active")){Reject(TEXT("先读完桌上的手记、便笺和地图。选出那条旧路，再用记忆冲击唤醒它的印记。"));return true;}
 if(Id=="M10"&&!Has("L3_M9Active"))return true;
 if(N->Kind==EWMKind::Mirror||N->Kind==EWMKind::Return){if(IsMirrorAvailable(Id))Transfer(N);return true;}
 Quest->Dialogue=N->Text;return true;
}
bool AWML3MazeDirector::ToggleStair(int32 Group){
 if((Group!=1&&Group!=2)||!Quest||!Quest->Player()||Quest->Locked()||Quest->World!=EWMWorld::Memory)return false;
 auto* P=Quest->Player();bool Occupied=false;
 for(auto* B:Blocks)if(B->StairGroup==Group&&B->bEnabled){FVector O,E;B->GetActorBounds(true,O,E);if(FMath::Abs(P->GetActorLocation().X-O.X)<E.X+50&&FMath::Abs(P->GetActorLocation().Y-O.Y)<E.Y+50&&P->GetActorLocation().Z>O.Z-E.Z&&P->GetActorLocation().Z<O.Z+E.Z+400)Occupied=true;}
 if(Occupied&&!Quest->SafeTeleport(Group==1?StairASafe:StairBSafe)){Quest->Notify(TEXT("安全台受阻，保留当前楼梯布局。"),3);return false;}
 if(Group==1){StairAOrientation=1-StairAOrientation;Quest->State()->SetState("L3_StairANorth",StairAOrientation==1);}else{StairBOrientation=1-StairBOrientation;Quest->State()->SetState("L3_StairBAcross",StairBOrientation==1);}
 WMStoryBeat(*Quest,TEXT("bStoryL3StairTurn"),{TEXT("S38")});ResetAbilities();Refresh();Quest->Notify(Group==1?(StairAOrientation?TEXT("齿轮转了，云阶朝向北侧。那里的青色光团，能让你在空中多停留一会儿。"):TEXT("云阶转向东侧，通往另一座会变换方向的楼梯。")):(StairBOrientation?TEXT("楼梯铺向对岸。去唤醒那里的第二枚记忆印记。"):TEXT("楼梯重新向上延伸。第一枚记忆印记，正在高处等你。")),4);return true;
}
void AWML3MazeDirector::HitTarget(AWML3Block* T){
 for(TActorIterator<AWML3TargetVisual> It(GetWorld());It;++It)if(It->Target==T)It->ShowHitFeedback();
 FName Id=T->Id;const FVector P=Quest->Player()->GetActorLocation();
 if(Id=="N1"||Id=="N2"||Id=="N3"){
  if(Quest->World!=EWMWorld::Reality)return;
  if((Id=="N2"&&P.Z<400)||(Id=="N3"&&(P.Z<950||P.X>4200))){Quest->Notify(TEXT("有些光，从低处看不真切。登上高台试试；更远的那一处，要回到现实露台才能触及。"),4);return;}
  Set(FName(*(TEXT("L3_")+Id.ToString())));WMStoryBeat(*Quest,TEXT("bStoryL3Strike"),{TEXT("S40")});
 }else if(Id=="StairA")ToggleStair(1);
 else if(Id=="StairB")ToggleStair(2);
 else if(Id=="AnchorA")Set("L3_AnchorAActive");
 else if(Id=="AnchorB")Set("L3_AnchorBActive");
 else if(Id=="FinalWest"){
  if(Has("L3_MapPuzzleSolved")){Set("L3_M9Active");WMStoryBeat(*Quest,TEXT("bStoryL3Chosen"),{TEXT("D50")});Quest->Notify(TEXT("旧路的印记亮了，水面也有了回应。穿过去，就是最后的庭院。"),4);}
  else Quest->Notify(TEXT("这条路还没有被记起。先对照桌上的旧记录，选好方向，再唤醒印记。"),4);
 }else {Quest->Notify(TEXT("这道印记没有回应。回头看看旧记录，仍可以重新选择。"),3);}
 T->LastPresentationHit=Clock;Set("L3_EchoUsed");Refresh();
}
void AWML3MazeDirector::Pulse()
{
 if (!Quest || Quest->Locked() || PulseCooldown > 0) return;
 auto* Player = Quest->Player();
 PulseCooldown = .3f;
 Player->PlayPulseAnimation();

 const auto* Camera = Player->Camera;
 const FVector ViewOrigin = Camera->GetComponentLocation();
 const FVector RayEnd = ViewOrigin + Camera->GetForwardVector() * PulseRange;
 FHitResult Hit;
 FCollisionQueryParams Query;
 Query.AddIgnoredActor(Player);
 const bool bBlocked = GetWorld()->LineTraceSingleByChannel(Hit, ViewOrigin, RayEnd, ECC_Visibility, Query);
 auto* Target = bBlocked ? Cast<AWML3Block>(Hit.GetActor()) : nullptr;
 const bool bHitTarget = Target && Target->bTarget && Target->bEnabled;

 const FVector End = bBlocked ? Hit.ImpactPoint : RayEnd;
 const FVector Muzzle = ViewOrigin + Camera->GetForwardVector() * 18.f
     + Camera->GetRightVector() * 12.f - Camera->GetUpVector() * 8.f;
 const FVector Start = FVector::DistSquared(ViewOrigin, End) > FMath::Square(24.f)
     ? Muzzle : ViewOrigin;
 const bool bEffectPlayed = AWML3PulsePilot::Play(*GetWorld(), Start, End, ViewOrigin,
     bBlocked ? Hit.ImpactNormal : FVector::ZeroVector, bHitTarget);
 if (!bEffectPlayed)
  UE_LOG(LogTemp, Warning, TEXT("L3 pulse effect could not be spawned"));
 if (bMazeTest)
  UE_LOG(LogTemp, Display, TEXT("L3_PULSE_EFFECT target=%s played=%d"),
      bHitTarget ? *Target->Id.ToString() : TEXT("None"), bEffectPlayed);

 if (bHitTarget)
  HitTarget(Target);
 else
 {
  Quest->Notify(TEXT("让准星对准发光的记忆节点，按 Q 或鼠标左键。若没有回应，靠近些，或换个高度试试。"),2);
 }
}

FString AWML3MazeDirector::Objective()const{
 if(!Has("L3_M5Active"))return Has("L3_FountainStarted")?WMTranslate(TEXT("水正在漫回泉池。等倒影清晰起来……（%d%%）")).Replace(TEXT("%d"),*FString::FromInt(FMath::RoundToInt(GetFountainProgress()*100))).Replace(TEXT("%%"),TEXT("%")):TEXT("旧街尽头传来微弱的水声。去喷泉旁拉动水闸，让水面重新记起这座小镇。");
 if(!Has("L3_RouteIntelKnown"))return TEXT("倒影里的街道还很完整。穿过巷子，读读旧路牌，寻找屋顶上的去路。");
 if(!Has("L3_M6Reached"))return TEXT("沿相连的旧屋顶前进，借二段跳、滑翔和冲刺跨过空隙。尽头的水镜通往现实露台。");
 if(!Has("L3_M7Unlocked"))return WMTranslate(TEXT("现实水渠被三束光牵住。分别从街面、高台和露台发出记忆冲击，解开封印。（%d/3）")).Replace(TEXT("%d"),*FString::FromInt(SealCount));
 if(!Has("L3_CloudEntered"))return TEXT("水渠的封印散了。穿过水镜，沿内街尽头的云阶继续往上走。");
 if(!Has("L3_M8Available"))return TEXT("用记忆冲击改变云阶方向，寻找高处与对岸的两枚印记。青色光团能补充滑翔与冲刺。");
 if(!Has("L3_Used_M8c"))return TEXT("两枚印记照亮了归路。先借水镜回到现实高台，再进入档案室的倒影。");
 if(!Has("L3_MapPuzzleSolved"))return TEXT("旧桥手记、送药便笺和地图都在这里。把零散的地名连起来，找出通往镇中心的旧路。");
 if(!Has("L3_M9Active"))return TEXT("旧记录指向西岸。对西侧印记发出记忆冲击，让庭院水镜回应你。");
 return TEXT("路终于接上了。穿过最后的庭院，借水镜回到现实，沿镇中心的出口离开。");
}
void AWML3MazeDirector::Tick(float Dt){
 if(Quest&&Quest->bNeedsRestore)return;
 Super::Tick(Dt);if(!Quest||!Quest->Player())return;auto* P=Quest->Player();auto* M=P->GetCharacterMovement();
 if(!bMazeReady){bMazeReady=true;Quest->bMainMenu=false;Quest->StartGame();if(bAudit){SafetyAudit();return;}}
 if(Quest->bPaused||Quest->bWon){if(bMazeTest)MazeTest(Dt);return;}MirrorCooldown=FMath::Max(0.f,MirrorCooldown-Dt);MazeTime+=Dt;AdvanceFountain(Dt);
 const FVector Pos=P->GetActorLocation();bool Cloud=Pos.X>CloudStartX&&Quest->World==EWMWorld::Memory;
 bool Roof=Quest->World==EWMWorld::Memory&&Pos.X<18500&&Pos.Z>250;
 P->CameraMode(Cloud||Roof);Quest->State()->SetState("L3_InJumpArea",Cloud||Roof);
 for(auto* N:Points)if(N->CPIndex>0&&N->Kind==EWMKind::Checkpoint&&N->Active(Quest)&&N->Contains(Pos)&&!Quest->Locked()&&!M->IsFalling())SaveCheckpoint(N);
 for(auto* B:Blocks)if(B->bTimed&&B->bEnabled){FVector O,E;B->GetActorBounds(true,O,E);if(FMath::Abs(Pos.X-O.X)<E.X&&FMath::Abs(Pos.Y-O.Y)<E.Y&&FMath::Abs(Pos.Z-88-O.Z-E.Z)<20&&B->Expiry<0)B->Expiry=Clock+B->Lifetime;}
 if(MazeRespawns!=Quest->RespawnCount){MazeRespawns=Quest->RespawnCount;for(auto* B:Blocks)if(B->bTimed)B->Expiry=-1;ResetAbilities();}
 if(Cloud&&Pos.Z<Quest->Checkpoint.Z-850)Quest->Respawn();
 if(Has("L3_ReturnedToReality")&&Quest->World==EWMWorld::Reality)if(auto* N=Quest->Find("R5Exit"))if(N->Contains(Pos)&&!M->IsFalling()){Quest->TryCompleteLevel();}
 Refresh();if(bMazeTest)MazeTest(Dt);
}
void AWML3MazeDirector::Verify(bool OK,const FString& Name){Quest->TestCheck(OK,Name);if(!OK){bMazeFailed=true;FPlatformMisc::RequestExitWithStatus(false,1);}}
void AWML3MazeDirector::SafetyAudit(){
 MechanismAudit();
 TargetVisualAudit();
 for(TActorIterator<AWML3CloudVisual> V(GetWorld());V;++V)V->Audit();
 Verify(SealLinksMatchState(),TEXT("L3 seal Niagara has three correctly visible chains"));
 auto* P=Quest->Player();
 auto Setup=[&](FVector At,int W){Quest->World=W==0?EWMWorld::Reality:EWMWorld::Memory;Quest->ApplyWorld();Refresh();Verify(Quest->SafeTeleport(At),TEXT("Audit fixture capsule and floor clearance"));MirrorCooldown=0;};
 Verify(!Has("L3_Evidence_L1")&&!Has("L3_Evidence_L2"),TEXT("Standalone starts without assumed L1/L2 evidence"));
 Setup(FVector(5500,8000,90),0);auto LockedStart=P->GetActorLocation();Interact(Quest->Find("M5"));Verify(P->GetActorLocation().Equals(LockedStart,1)&&!Has("L3_M5Active"),TEXT("M5 requires the fountain lever"));
 for(auto* N:Points)if(N->CPIndex){Setup(N->SafePoint,N->WorldFilter);SaveCheckpoint(N);Set("L3_AuditPersistent");Quest->World=Quest->World==EWMWorld::Memory?EWMWorld::Reality:EWMWorld::Memory;Quest->ApplyWorld();P->SetActorLocation(FVector(0,0,-500));Quest->Respawn();Verify(Quest->World==Quest->CheckpointWorld&&P->GetActorLocation().Equals(N->SafePoint,10)&&Has("L3_AuditPersistent"),FString::Printf(TEXT("CP%d wrong-world respawn is safe and retains state"),N->CPIndex));}
 Set("L3_M5Active");Set("L3_M7Unlocked");Set("L3_AnchorAActive");Set("L3_AnchorBActive");Set("L3_M9Active");Refresh();
 for(auto* N:Points)if(N->Kind==EWMKind::Mirror){Setup(N->GetActorLocation(),N->WorldFilter);Verify(Transfer(N),TEXT("Safe mirror transfer: ")+N->Id.ToString());Verify(int(Quest->World)==N->DestinationWorld,TEXT("Destination world: ")+N->Id.ToString());auto After=P->GetActorLocation();Verify(!Transfer(N)&&P->GetActorLocation().Equals(After,1),TEXT("Repeated mirror input cannot bounce or corrupt destination"));}
 Setup(StairASafe,1);
 for(int g=1;g<=2;++g)for(int state=0;state<2;++state){
  auto* First=static_cast<AWML3Block*>(nullptr);for(auto* B:Blocks)if(B->StairGroup==g&&B->bEnabled){First=B;break;}
  Verify(First!=nullptr,TEXT("Active stair layout exists"));if(!First)continue;
  FVector O,E;First->GetActorBounds(true,O,E);Setup(FVector(O.X,O.Y,O.Z+E.Z+150),1);
  Verify(ToggleStair(g),TEXT("Occupied stair switch succeeds safely"));Verify(P->GetActorLocation().Equals(g==1?StairASafe:StairBSafe,10),TEXT("Occupied player relocated to stable root before collision swap"));
  bool CollisionOK=true,PermanentOK=true;int Active=0;for(auto* B:Blocks){if(B->StairGroup==g){bool On=B->Orientation==(g==1?StairAOrientation:StairBOrientation);CollisionOK&=B->GetActorEnableCollision()==On&&B->IsHidden()!=On;if(On)++Active;}if(B->RequiresFlag=="L3_AnchorAActive"||B->RequiresFlag=="L3_AnchorBActive")PermanentOK&=B->GetActorEnableCollision();}
  Verify(CollisionOK&&Active>0,TEXT("Both stair layouts have visible colliding steps"));Verify(PermanentOK,TEXT("Permanent anchor paths survive every stair switch"));
 }
 Quest->State()->Flags.Remove("L3_M8Available");Quest->State()->Flags.Remove("L3_AnchorBActive");Refresh();Setup(FVector(38000,4800,2890),1);auto Before=P->GetActorLocation();Interact(Quest->Find("M8"));Verify(P->GetActorLocation().Equals(Before,1),TEXT("M8 rejects incomplete anchors"));Set("L3_AnchorBActive");Refresh();
 Quest->State()->Flags.Remove("L3_M7Unlocked");Setup(FVector(2500,4800,1090),0);HitTarget(Block("N3"));HitTarget(Block("N3"));Refresh();Verify(SealCount==1,TEXT("Repeated seal hit counted only once"));Verify(SealLinksMatchState(),TEXT("L3 seal Niagara hides only the released chain"));Quest->Checkpoint=P->GetActorLocation();Quest->CheckpointWorld=Quest->World;Quest->Respawn();Verify(SealCount==1&&Has("L3_N3"),TEXT("Partial seal progress survives respawn"));Setup(FVector(19200,8000,90),1);Setup(FVector(2500,4800,1090),0);Verify(SealCount==1&&!Has("L3_M7Unlocked"),TEXT("Partial seals survive world changes without early unlock"));Setup(FVector(8500,7600,190),0);HitTarget(Block("N2"));Verify(!Has("L3_N2"),TEXT("N2 rejects ground-height attack"));HitTarget(Block("N1"));Setup(FVector(8000,8200,440),0);HitTarget(Block("N2"));Verify(SealCount==3&&Has("L3_M7Unlocked"),TEXT("Three unique seals permanently unlock M7"));Verify(SealLinksMatchState(),TEXT("L3 seal Niagara removes all chains after permanent unlock"));
 Quest->State()->Flags.Remove("L3_M9Active");Quest->State()->Flags.Remove("L3_MapPuzzleSolved");Setup(FVector(22000,4200,2290),1);
 Interact(Quest->Find("ChoiceWest"));Verify(!Has("L3_MapPuzzleSolved"),TEXT("Missing evidence does not silently solve archive"));
 for(FName Id:{FName("EvidenceL1"),FName("EvidenceL2"),FName("ArchiveMap")}){Interact(Quest->Find(Id));const int32 Count=Quest->State()->Evidence.Num();Quest->CloseDialogue(false);Interact(Quest->Find(Id));Quest->CloseDialogue(false);Verify(Quest->State()->Evidence.Num()==Count,TEXT("L3 evidence uses stable IDs without duplicate cards"));}
 Interact(Quest->Find("ChoiceEast"));Interact(Quest->Find("ChoiceMarket"));Verify(!Has("L3_MapPuzzleSolved"),TEXT("Both wrong spatial choices remain retryable"));Interact(Quest->Find("ArchiveMap"));Verify(Quest->AvailableTopics().Num()==3,TEXT("L3 archive UI exposes three authored route choices"));Quest->SelectTopic("ChoiceEast");Verify(!Has("L3_MapPuzzleSolved")&&!Quest->Dialogue.IsEmpty(),TEXT("L3 archive UI wrong choice explains retry"));Quest->SelectTopic("ChoiceWest");Verify(Has("L3_MapPuzzleSolved"),TEXT("L3 archive UI correct choice updates shared route state"));Quest->CloseDialogue(false);Interact(Quest->Find("ChoiceWest"));Verify(Has("L3_MapPuzzleSolved")&&!Has("L3_M9Active"),TEXT("Correct route selection alone does not open M9"));HitTarget(Block("FinalWest"));Verify(Has("L3_M9Active"),TEXT("Correct route plus corresponding echo anchor opens M9"));Quest->Checkpoint=FVector(22000,4200,2290);Quest->CheckpointWorld=EWMWorld::Memory;Quest->Respawn();Verify(Has("L3_M9Active")&&Has("L3_AnchorBActive"),TEXT("Archive respawn retains puzzle and permanent shortcut"));
 for(auto* B:Blocks)if(B->bTimed){B->Expiry=Clock+B->Lifetime*.5f;Refresh();Verify(FMath::IsNearlyEqual(GetCloudTimerSeconds(),B->Lifetime*.5f)&&FMath::IsNearlyEqual(GetCloudTimerFraction(),.5f),TEXT("L3 cloud HUD countdown shares collision expiry clock"));B->Expiry=0;Clock=FMath::Max(Clock,.1f);Refresh();Verify(!B->GetActorEnableCollision()&&B->IsHidden(),TEXT("Expired timed cloud disables visibility and collision"));B->Expiry=-1;Refresh();Verify(B->GetActorEnableCollision(),TEXT("Timed cloud can reset for another attempt"));}
 const auto OriginalFlags=Quest->State()->Flags;const EWMWorld OriginalWorld=Quest->World;
 const auto& Required=ExitRequirements();
 Quest->World=EWMWorld::Reality;for(FName Key:Required)Set(Key);
 Verify(IsExitReady()&&Quest->CanCompleteLevel(),TEXT("L3 unified exit query accepts complete authored conditions"));
 for(FName Key:Required){Quest->State()->Flags.Remove(Key);Verify(!Quest->TryCompleteLevel()&&!Has("bL3Completed"),TEXT("L3 exit rejects missing ")+Key.ToString());Quest->State()->Flags.Add(Key,true);}
 Quest->World=EWMWorld::Memory;Verify(!Quest->CanCompleteLevel(),TEXT("L3 exit rejects memory world"));
 Verify(!ToggleStair(3),TEXT("L3 public stair interface rejects invalid group"));
 Quest->State()->Flags=OriginalFlags;Quest->World=OriginalWorld;Refresh();
 Verify(!bMazeFailed,TEXT("L3_SOFTLOCK_AUDIT_COMPLETE"));FPlatformMisc::RequestExitWithStatus(false,bMazeFailed?1:0);
}
void AWML3MazeDirector::MazeTest(float Dt){
 if(bMazeFailed)return;auto* P=Quest->Player();auto* M=P->GetCharacterMovement();auto* PC=Cast<APlayerController>(P->GetController());
 if(Quest->bWon){if(MazePhase!=99){Verify(CompletionNotifications==1&&CompletionNext==0,TEXT("L3 completion delegate broadcasts once with final next level zero"));const int32 Before=Quest->State()->Revision;Verify(!Quest->TryCompleteLevel()&&Before==Quest->State()->Revision,TEXT("L3 repeated completion is rejected without state broadcast"));Verify(Has("L3_Completed")&&Has("L3_M9Active")&&SealCount==3&&Has("L3_AnchorAActive")&&Has("L3_AnchorBActive"),TEXT("L3_FULL_ROUTE_COMPLETE"));Verify(DoubleCount>0&&DashCount>0&&GlideSeconds>0&&RechargeCount>0,TEXT("L3 all movement abilities and moving recharge used"));if(Has("bL1Completed")&&Has("bL2Completed")&&Has("bL3Completed"))Verify(true,TEXT("MAIN_MENU_TO_END_COMPLETE"));for(int i=1;i<=8;++i)Verify(Has(FName(*FString::Printf(TEXT("L3_CP%d"),i))),FString::Printf(TEXT("CP%d visited"),i));FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/TEXT("WaterMirrorBuild/L3_Complete.png"),true,false);MazePhase=99;MazeStepTime=0;}MazeStepTime+=Dt;if(MazeStepTime>2)FPlatformMisc::RequestExitWithStatus(false,0);return;}
 if(FParse::Param(FCommandLine::Get(),TEXT("WML3FountainResume"))&&FParse::Param(FCommandLine::Get(),TEXT("WMSaveResumeWrite"))&&Quest->MechanismTime>.8f&&Quest->MechanismTime<2.f&&!M->IsFalling()){
  Verify(Quest->State()->SaveProgress(Quest->ProgressSlot()),TEXT("L3_FOUNTAIN_SNAPSHOT_WRITTEN"));FPlatformMisc::RequestExitWithStatus(false,0);return;
 }
 int32 ResumeChapter=2;FParse::Value(FCommandLine::Get(),TEXT("WMResumeChapter="),ResumeChapter);
 if(!FParse::Param(FCommandLine::Get(),TEXT("WML3FountainResume"))&&ResumeChapter==3&&FParse::Param(FCommandLine::Get(),TEXT("WMSaveResumeWrite"))&&Has("L3_AnchorAActive")&&StairBOrientation==1&&!Has("L3_AnchorBActive")&&MazePhase==0&&!Quest->Locked()&&!M->IsFalling()){Verify(Quest->State()->SaveProgress(Quest->ProgressSlot()),TEXT("B_RESUME_SNAPSHOT_WRITTEN"));FPlatformMisc::RequestExitWithStatus(false,0);return;}
 if(MazeStep>=Route.Num()){Verify(false,TEXT("Route ended without R5 completion"));return;}
 if(Quest->Locked()){if(!Quest->Dialogue.IsEmpty())Quest->Interact();return;}
 MazeStepTime+=Dt;if(MazeStepTime>60){Verify(false,FString::Printf(TEXT("L3 step %d timeout at %s target %s action %s"),MazeStep,*P->GetActorLocation().ToString(),*Route[MazeStep].Position.ToString(),*Route[MazeStep].Action));return;}
 const auto& S=Route[MazeStep];FVector Delta=S.Position-P->GetActorLocation(),Flat(Delta.X,Delta.Y,0);
 auto Next=[&](){Verify(true,FString::Printf(TEXT("L3 physical step %d %s %s"),MazeStep,*S.Action,*S.Target.ToString()));++MazeStep;MazePhase=0;MazeStepTime=MazeAirTime=0;bJump1=bJump2=bDashSent=false;bHoldGlide=false;P->StopJumping();};
 if(S.Action==TEXT("assert")){Verify(Has(S.Target),S.Target.ToString());Next();return;}
 if(S.Action==TEXT("fall")){
  if(MazePhase==0){PreFallFlags=Quest->State()->Flags;PreFallWorld=Quest->CheckpointWorld;TestRespawnStart=Quest->RespawnCount;MazePhase=1;}
  if(Quest->RespawnCount==TestRespawnStart){P->AddMovementInput(FVector(0,1,0),1);return;}
  bool Preserved=true;for(auto& Pair:PreFallFlags)if(Pair.Value&&!Has(Pair.Key))Preserved=false;
  Verify(Preserved&&Quest->World==PreFallWorld&&FVector::Dist(P->GetActorLocation(),Quest->Checkpoint)<60,TEXT("Physical fall preserves flags and restores matching world checkpoint"));Next();return;
 }
 const bool Jump=S.Action==TEXT("jump")||S.Action==TEXT("dash")||S.Action==TEXT("glide");
 if(Jump&&!bJump1){UE_LOG(LogTemp,Display,TEXT("L3_JUMP_START step=%d pos=%s speed=%.1f jump=%.1f count=%d falling=%d"),MazeStep,*P->GetActorLocation().ToString(),M->MaxWalkSpeed,M->JumpZVelocity,P->JumpCurrentCount,M->IsFalling());JumpPressed();bJump1=true;MazeAirTime=0;}
 if(Jump){MazeAirTime+=Dt;bHoldGlide=true;if(MazeAirTime>=S.SecondJump&&!bJump2&&M->IsFalling()&&P->JumpCurrentCount>0&&P->CanJump()){UE_LOG(LogTemp,Display,TEXT("L3_JUMP_SECOND step=%d pos=%s velocity=%s count=%d dt=%.3f"),MazeStep,*P->GetActorLocation().ToString(),*M->Velocity.ToString(),P->JumpCurrentCount,Dt);P->StopJumping();JumpPressed();bJump2=true;}if(S.Action==TEXT("dash")&&MazeAirTime>S.DashAt&&!bDashSent){Dash();bDashSent=true;}}
 if(Flat.Size()>25){PC->SetControlRotation(Flat.Rotation());P->AddMovementInput(Flat.GetSafeNormal(),FMath::Min(1.f,Flat.Size()/100));return;}
 if(M->IsFalling())return;M->StopMovementImmediately();if(FMath::Abs(Delta.Z)>80){Verify(false,FString::Printf(TEXT("L3 wrong landing step %d at %s"),MazeStep,*P->GetActorLocation().ToString()));return;}
 if(S.Action==TEXT("use")||S.Action==TEXT("reject")){
  auto* N=Cast<AWML3Point>(Quest->Find(S.Target));if(!N){Verify(false,TEXT("Missing L3 interaction"));return;}
  PC->SetControlRotation((N->GetActorLocation()-P->Camera->GetComponentLocation()).Rotation());if(MazePhase++<15||MirrorCooldown>0)return;
  if((N->Id=="M5"||N->Id=="M5Return")&&Has("L3_FountainStarted")&&!Has("L3_M5Active"))return;
  Verify(Quest->Focus==N,TEXT("Interaction focus: ")+S.Target.ToString());FVector Before=P->GetActorLocation();Quest->Interact();
  if(S.Action==TEXT("reject"))Verify(Before.Equals(P->GetActorLocation(),1)&&!Has("L3_M9Active"),TEXT("Premature mirror or wrong choice safely rejected"));
  else if(N->Kind==EWMKind::Mirror)Verify(P->GetActorLocation().Equals(N->SafePoint,10)&&int(Quest->World)==N->DestinationWorld,TEXT("Mirror arrival/world safe: ")+S.Target.ToString());
 }
 if(S.Action==TEXT("pulse")){
  auto* B=Block(S.Target);if(!B){Verify(false,TEXT("Missing echo target"));return;}
  PC->SetControlRotation((B->GetActorLocation()-P->Arm->GetComponentLocation()).Rotation());if(MazePhase++<15||PulseCooldown>0)return;
  FHitResult H;FCollisionQueryParams Q;Q.AddIgnoredActor(P);GetWorld()->LineTraceSingleByChannel(H,P->Camera->GetComponentLocation(),P->Camera->GetComponentLocation()+P->Camera->GetForwardVector()*PulseRange,ECC_Visibility,Q);
  Verify(H.GetActor()==B,TEXT("Actual echo ray reaches ")+S.Target.ToString());Pulse();
 }
 Next();
}

void AWML3MazeDirector::ObserveCompletion(int32 CompletedLevel,int32 NextLevel){if(CompletedLevel==3){++CompletionNotifications;CompletionNext=NextLevel;Verify(!Has("L3_ExitReady")&&!IsExitReady(),TEXT("L3 completion callback observes final exit readiness cleared"));}}

void AWML3MazeDirector::ApplyLightingLook(){
 if(!Quest)return;
 const bool Memory=Quest->World==EWMWorld::Memory;
 for(TActorIterator<ADirectionalLight> It(GetWorld());It;++It){
  if(auto* C=Cast<UDirectionalLightComponent>(It->GetLightComponent())){
   C->SetUseTemperature(true);C->SetTemperature(Memory?MemorySunTemperature:RealitySunTemperature);
  }
 }
 for(TActorIterator<ASkyLight> It(GetWorld());It;++It){
  if(auto* C=It->GetLightComponent())C->SetIntensity(Memory?MemorySkyIntensity:RealitySkyIntensity);
 }
}
