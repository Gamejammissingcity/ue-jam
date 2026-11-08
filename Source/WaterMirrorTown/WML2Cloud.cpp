#include "WML2Cloud.h"
#include "WMAuthoredCopy.h"
#include "WML3PulsePilot.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "Engine/World.h"
#include "Engine/Engine.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"

AWML2CloudPiece::AWML2CloudPiece(){Mesh=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("ReplaceableMesh"));RootComponent=Mesh;Mesh->SetMobility(EComponentMobility::Movable);}
AWML2CloudDirector::AWML2CloudDirector(){PrimaryActorTick.bCanEverTick=true;PrimaryActorTick.TickGroup=TG_PostPhysics;}
AWML2CloudDirector* AWML2CloudDirector::Get(const UObject* C){if(C&&C->GetWorld())for(TActorIterator<AWML2CloudDirector>I(C->GetWorld());I;++I)return *I;return nullptr;}
bool AWML2CloudDirector::Has(FName F)const{return Quest&&Quest->Has(F);}
void AWML2CloudDirector::Set(FName F){if(Quest&&!Has(F))Quest->Flag(F);}
AWML2CloudPiece* AWML2CloudDirector::Find(FName Id)const{for(auto* P:Pieces)if(P->Id==Id)return P;return nullptr;}
void AWML2CloudDirector::BeginPlay(){Super::BeginPlay();for(TActorIterator<AWMDirector>I(GetWorld());I;++I)Quest=*I;for(TActorIterator<AWML2CloudPiece>I(GetWorld());I;++I){Pieces.Add(*I);I->Origin=I->GetActorLocation();}bTest=FParse::Param(FCommandLine::Get(),TEXT("WMTestL2"))||FParse::Param(FCommandLine::Get(),TEXT("WMTest"))||FParse::Param(FCommandLine::Get(),TEXT("WMCloudProbeDash"));if(Quest&&FParse::Param(FCommandLine::Get(),TEXT("WMCloudChain")))Quest->bStandalonePreview=false;RefreshPieces();}
void AWML2CloudDirector::ResetAbilities(){GlideEnergy=GlideCapacity;bDashReady=true;DashLeft=0;bGliding=false;bHoldGlide=false;JumpHeldTime=0;if(Quest&&Quest->Player()){auto* P=Quest->Player();P->ResetJumpState();P->GetCharacterMovement()->GravityScale=1.3f;}}
void AWML2CloudDirector::JumpPressed(){if(!Quest||Quest->Locked())return;auto* P=Quest->Player();if(!P)return;bool Air=P->GetCharacterMovement()->IsFalling();if(P->CanJump()){
 // Let a deliberate second jump interrupt the dash instead of erasing its upward impulse.
 if(Air){
  auto* Movement=P->GetCharacterMovement();
  if(DashLeft>0){
   // Cancelling the dash must also release its horizontal speed, otherwise the
   // second jump carries dash momentum far beyond the intended landing cloud.
   const FVector Horizontal=FVector(Movement->Velocity.X,Movement->Velocity.Y,0).GetClampedToMaxSize(WalkSpeed);
   Movement->Velocity.X=Horizontal.X;Movement->Velocity.Y=Horizontal.Y;
  }
  DashLeft=0;bGliding=false;Movement->GravityScale=1.3f;
 }
 P->StopJumping();P->Jump();if(Air){++DoubleCount;Set("bL2DoubleJumpUsed");}}JumpHeldTime=0;}
void AWML2CloudDirector::Dash(){if(!Quest||Quest->Locked())return;auto* P=Quest->Player();if(!P||!P->GetCharacterMovement()->IsFalling()||!bDashReady)return;DashDirection=P->GetLastMovementInputVector().GetSafeNormal2D();if(DashDirection.IsNearlyZero())DashDirection=FRotator(0,P->GetController()->GetControlRotation().Yaw,0).Vector();DashLeft=DashDuration;bDashReady=false;++DashCount;Set("bL2DashUsed");P->LaunchCharacter(DashDirection*DashSpeed,true,true);}
void AWML2CloudDirector::Input(float Dt){if(!Quest||Quest->Locked()||bTest)return;auto* PC=Cast<APlayerController>(Quest->Player()->GetController());if(PC->WasInputKeyJustPressed(EKeys::SpaceBar))JumpPressed();if(PC->WasInputKeyJustReleased(EKeys::SpaceBar))Quest->Player()->StopJumping();bHoldGlide=PC->IsInputKeyDown(EKeys::SpaceBar);if(PC->WasInputKeyJustPressed(EKeys::LeftShift))Dash();if(PC->WasInputKeyJustPressed(EKeys::Q)||PC->WasInputKeyJustPressed(EKeys::LeftMouseButton))Pulse();}
void AWML2CloudDirector::Pulse(){
 if(!Quest||Quest->Locked()||PulseCooldown>0)return;auto* P=Quest->Player();PulseCooldown=.3f;P->PlayPulseAnimation();
 FVector A=P->Camera->GetComponentLocation(),B=A+P->Camera->GetForwardVector()*PulseRange;FHitResult H;FCollisionQueryParams Q;Q.AddIgnoredActor(P);
 bool Hit=GetWorld()->LineTraceSingleByChannel(H,A,B,ECC_Visibility,Q);auto* T=Hit?Cast<AWML2CloudPiece>(H.GetActor()):nullptr;
 const bool bHitTarget=T&&T->Kind==EL2CloudKind::Target&&T->bEnabled;
 const FVector End=Hit?H.ImpactPoint:B;
 // Keep nearby impacts clear of the camera while leaving their gameplay response intact.
 constexpr float MinimumEffectDistance=75.f;
 if(FVector::DistSquared(A,End)>FMath::Square(MinimumEffectDistance)){
  const FVector Start=A+P->Camera->GetForwardVector()*18.f
      +P->Camera->GetRightVector()*12.f-P->Camera->GetUpVector()*8.f;
  AWML3PulsePilot::Play(*GetWorld(),Start,End,A,bHitTarget?H.ImpactNormal:FVector::ZeroVector,bHitTarget);
 }
 if(!bHitTarget){UE_LOG(LogTemp,Display,TEXT("CLOUD_PULSE_MISS step=%d hit=%s origin=%s end=%s"),TestIndex,Hit&&H.GetActor()?*H.GetActor()->GetName():TEXT("none"),*A.ToString(),*B.ToString());Quest->Notify(TEXT("记忆冲击：瞄准记忆晶体 [Q / 鼠标左键]"),2);return;}
 FString Message;
 if(T->Index>0){
  if(!Has("bL2ReenteredMemory")||!Has("bL2RealitySeal")){Quest->Notify(TEXT("先通过水镜回现实，查看符文并解除井边封印"),4);return;}
  const int32 Order[]={2,1,3,2,1,3};
  if(Has("bL2PuzzleSolved")){Quest->Notify(TEXT("符文桥已恢复"),2);return;}
  if(T->Index==Order[PuzzleProgress]){++PuzzleProgress;Message=FString::Printf(TEXT("符文共鸣 %d/6：月(2) → 花(1) → 水(3)，重复一遍"),PuzzleProgress);}else{PuzzleProgress=0;Message=TEXT("顺序不符，已重置。月(2) → 花(1) → 水(3)，重复两遍");}
  if(PuzzleProgress==6){Set("bL2PuzzleSolved");Message=TEXT("记忆桥已展开，前往金色阁楼方向");}
 }else{Set(T->SetsFlag);Activated.Add(T->SetsFlag,Clock);Message=TEXT("命中！记忆束缚已解除 / 平台已激活");}
 T->LastTouch=Clock;Quest->Notify(Message,3);Set("bL2EchoUsed");RefreshPieces();
}
void AWML2CloudDirector::RefreshPieces(){
 if(!Quest)return;for(auto* A:Pieces){bool On=A->WorldFilter<0||A->WorldFilter==(int32)Quest->World;bool Flag=A->RequiresFlag.IsNone()||Has(A->RequiresFlag);
 if(A->Kind==EL2CloudKind::Barrier)Flag=!Has(A->RequiresFlag);
 if(A->Kind==EL2CloudKind::Timed){const float* Start=Activated.Find(A->RequiresFlag);float Age=Start?Clock-*Start:-1;Flag=Start&&Age>=A->Delay&&Age<A->Delay+A->Duration;}
 // Springs remain visible while bound, but only launch after a successful pulse.
 if(A->Kind==EL2CloudKind::Spring)Flag=true;
 On&=Flag;A->bEnabled=On;A->SetActorHiddenInGame(!On);bool Collide=On&&!A->ActorHasTag("NoCollision")&&A->Kind!=EL2CloudKind::Recharge&&A->Kind!=EL2CloudKind::Decoration;A->SetActorEnableCollision(Collide);if(A->Kind==EL2CloudKind::Target)A->Mesh->SetCollisionResponseToChannel(ECC_Pawn,ECR_Ignore);
 UpdatePiecePresentation(*A);
 }
}
bool AWML2CloudDirector::Interact(AWMNode* N){
 if(N->Id=="CloudEntry"){
  if(Quest->World!=EWMWorld::Memory)return true;
  if(Quest->SafeTeleport(N->SafePoint)){Quest->Player()->GetController()->SetControlRotation(FRotator(-10,0,0));Set("bL2CloudSectionEntered");WMStoryBeat(*Quest,TEXT("bStoryL2Stairs"),{TEXT("S17")});ResetAbilities();Quest->Checkpoint=N->SafePoint;Quest->CheckpointWorld=EWMWorld::Memory;Quest->bCheckpointThird=true;if(Quest->State())Quest->State()->RecordCheckpoint(FTransform(Quest->Player()->GetControlRotation(),Quest->Checkpoint),true,Quest->World==EWMWorld::Memory);Quest->Notify(TEXT("Space 二段跳 / 按住滑翔；Shift 空中冲刺；Q 记忆冲击"),7);}return true;
 }
 if(N->Id=="RealitySeal"){
  if(Quest->World==EWMWorld::Reality&&Has("bL2ReturnedToRealityMidway")){Set("bL2RealitySeal");Quest->Dialogue=TEXT("井边碑文：月(2) → 花(1) → 水(3)，重复两遍。\n\n封印已解除。使用旁边蓝色水镜返回云端，从同样顺序击中三色晶体。");}return true;
 }
 if(N->Id=="CloudFold"){
  if(!Has("bL2PuzzleSolved"))return true;
  if(Quest->SafeTeleport(N->SafePoint)){Quest->PlayMirrorWaterDrop(N->Id);Quest->Player()->GetController()->SetControlRotation(FRotator(-15,180,0));Quest->Checkpoint=N->SafePoint;Quest->CheckpointWorld=EWMWorld::Memory;Quest->bCheckpointThird=true;if(Quest->State())Quest->State()->RecordCheckpoint(FTransform(Quest->Player()->GetControlRotation(),Quest->Checkpoint),true,Quest->World==EWMWorld::Memory);ResetAbilities();Quest->Notify(TEXT("药铺阁楼就在前方：激活浅蓝云阶，沿金色方向下行"),5);}return true;
 }
 if(N->Kind==EWMKind::Clue&&!Has("bL2CP6"))return true;
 return false;
}
void AWML2CloudDirector::AfterMirror(AWMNode* N){
 ResetAbilities();if(Quest->World==EWMWorld::Memory)Set("bL2EnteredMemory");
 if(N->Id=="CloudMidReturn")Quest->Player()->GetController()->SetControlRotation(FRotator(0,-90,0));
 if(N->Id=="CloudMidReenter")Quest->Player()->GetController()->SetControlRotation(FRotator(0,90,0));
 if(N->Id=="ReturnL2")Quest->Player()->GetController()->SetControlRotation(FRotator(0,110,0));
 if(N->Id=="CloudMidReturn"&&Quest->World==EWMWorld::Reality)Set("bL2ReturnedToRealityMidway");
 if(N->Id=="CloudMidReenter"&&Quest->World==EWMWorld::Memory)Set("bL2ReenteredMemory");
 RefreshPieces();
}
FString AWML2CloudDirector::Objective()const{
 if(!Has("bL2Started"))return TEXT("L2 云端花药铺：与现实庭院的医生交谈");
 if(!Has("bL2MirrorActive"))return TEXT("打开旧井黄色拉杆，升高井水并激活 M3");
 if(!Has("bL2CloudSectionEntered"))return Quest->World==EWMWorld::Reality?TEXT("使用旧井 M3 进入记忆庭院"):TEXT("庭院南侧蓝色裂隙：进入云端");
 if(Has("bL2ClueCollected"))return !Has("bL2Returned")?TEXT("阁楼蓝色返回点：回现实交付医生"):!Has("bL2DoctorFinished")?TEXT("把旧投递记录交给现实庭院医生"):TEXT("走进西南紫色出口，完成 L2");
 if(!Has("bL2CP2"))return TEXT("CP1 → CP2：Space 二段跳，按住滑翔，Shift 越过两处长间隙");
 if(!Has("bL2CP3"))return TEXT("CP2 → CP3：Q 激活浅蓝云台，消失前连续跳过");
 if(!Has("bL2CP4"))return TEXT("CP3 → CP4：滑翔穿过四个移动青色光团，补充能量与冲刺");
 if(!Has("bL2CP5"))return TEXT("CP4 → CP5：Q 击中记忆晶体，站上绿色平台弹射，共四次");
 if(!Has("bL2ReturnedToRealityMidway"))return TEXT("云端封印未解：使用蓝色水镜回现实读取碑文");
 if(!Has("bL2RealitySeal"))return TEXT("现实井边黄色碑文：解除封印并记住顺序");
 if(!Has("bL2ReenteredMemory"))return TEXT("使用碑文旁蓝色水镜 返回云端");
 if(!Has("bL2PuzzleSolved"))return FString::Printf(TEXT("Q 击中符文：月(2) → 花(1) → 水(3)，重复两遍 [%d/6]"),PuzzleProgress);
 return TEXT("前往金色阁楼：通过折叠水镜，再沿限时云阶取得投递记录");
}
FString AWML2CloudDirector::AbilityText()const{return FString::Printf(TEXT("滑翔 %.1f / %.1f 秒   冲刺：%s   CP%d\nSpace 二段跳 / 按住滑翔 · Shift 冲刺 · Q / 左键 记忆冲击"),GlideEnergy,GlideCapacity,bDashReady?TEXT("就绪"):TEXT("落地或青色光团恢复"),CurrentCP);}
void AWML2CloudDirector::Tick(float Dt){
 Super::Tick(Dt);if(!Quest||!Quest->Player())return;auto* P=Quest->Player();auto* M=P->GetCharacterMovement();
 if(!bInitialised){bInitialised=true;P->JumpMaxCount=2;M->MaxWalkSpeed=WalkSpeed;M->MaxFlySpeed=WalkSpeed;M->AirControl=.8f;ResetAbilities();}
 if(Quest->Chapter==2&&FParse::Param(FCommandLine::Get(),TEXT("WMTestL3Chain"))&&!Has("L3_ChainFixture")){
  Quest->StartGame();Quest->bStandalonePreview=false;Quest->World=EWMWorld::Reality;
  Set("bL2ClueCollected");Set("bL2Returned");Set("bL2DoctorFinished");Set("L3_ChainFixture");
  if(auto* Clue=Quest->Find("Clue"))Quest->State()->AddEvidence("L2.Clue",Clue->Text);
  Quest->ApplyWorld();if(auto* Exit=Quest->Find("ExitL2"))Quest->TestCheck(Quest->SafeTeleport(Exit->GetActorLocation()),TEXT("L2 exit fixture uses actual exit"));
 }
 if(Quest->bPaused||Quest->bMainMenu||Quest->bWon){if(bTest)TestTick(Dt);return;}
 Clock+=Dt;RunSeconds+=Dt;PulseCooldown=FMath::Max(0.f,PulseCooldown-Dt);
 if(LastRespawn!=Quest->RespawnCount){LastRespawn=Quest->RespawnCount;ResetAbilities();Activated.Remove("CloudTimerA");Activated.Remove("CloudTimerB");}
 if(Quest->World!=LastWorld){LastWorld=Quest->World;RefreshPieces();}
 const FVector Pos=P->GetActorLocation();bool InCloud=(Pos.Z>900||Pos.X>2600)&&Quest->World==EWMWorld::Memory;
 if(!bMovementOnly){P->CameraMode(InCloud);if(Quest->State())Quest->State()->SetState("bL2InJumpArea",InCloud);}
 if(Quest->Locked()){M->GravityScale=1.3f;bGliding=false;if(bTest)TestTick(Dt);return;}
 if(!M->IsFalling()){GlideEnergy=GlideCapacity;bDashReady=true;bGliding=false;DashLeft=0;M->GravityScale=1.3f;}
 else if(DashLeft>0){DashLeft-=Dt;M->GravityScale=0;M->Velocity=DashDirection*(DashLeft>0?DashSpeed:WalkSpeed);bGliding=false;}
 else{
  JumpHeldTime+=Dt;bGliding=bHoldGlide&&GlideEnergy>0&&M->Velocity.Z<=0&&JumpHeldTime>.15f;
  M->GravityScale=bGliding?.12f:1.3f;
  if(bGliding){M->Velocity.Z=FMath::Max(M->Velocity.Z,-GlideFallSpeed);GlideEnergy=FMath::Max(0.f,GlideEnergy-Dt);GlideSeconds+=Dt;Set("bL2GlideUsed");}
 }
 RefreshPieces();
 for(auto* A:Pieces){
  if(A->Kind==EL2CloudKind::Recharge)A->SetActorLocation(A->Origin+A->Motion*FMath::Sin(Clock*2*PI/FMath::Max(.1f,A->Period)));
  if(!A->bEnabled)continue;FVector Delta=Pos-A->GetActorLocation();float Top=A->GetActorLocation().Z+A->Size.Z*.5f;
  if(A->Kind==EL2CloudKind::Recharge&&FMath::Abs(Delta.X)<A->Size.X*.5f&&FMath::Abs(Delta.Y)<A->Size.Y*.5f&&FMath::Abs(Delta.Z)<A->Size.Z*.5f&&Clock-A->LastTouch>1){
   A->LastTouch=Clock;GlideEnergy=GlideCapacity;bDashReady=true;M->Velocity.Z=FMath::Max(M->Velocity.Z,80.f);++RechargeCount;Set(A->SetsFlag);Quest->Notify(TEXT("青色充电站：滑翔能量与空中冲刺已恢复"),2);
  }
  bool OnTop=FMath::Abs(Delta.X)<A->Size.X*.5f+15&&FMath::Abs(Delta.Y)<A->Size.Y*.5f+15&&FMath::Abs(Pos.Z-88-Top)<18&&!M->IsFalling();
  if(A->Kind==EL2CloudKind::Checkpoint&&OnTop){const bool bFirstVisit=!A->SetsFlag.IsNone()&&!Has(A->SetsFlag);CurrentCP=FMath::Max(CurrentCP,A->Index);Quest->Checkpoint=FVector(A->GetActorLocation().X,A->GetActorLocation().Y,Top+90);Quest->CheckpointWorld=Quest->World;Quest->bCheckpointThird=true;if(Quest->State())Quest->State()->RecordCheckpoint(FTransform(Quest->Player()->GetControlRotation(),Quest->Checkpoint),true,Quest->World==EWMWorld::Memory);Set(A->SetsFlag);if(bFirstVisit)Quest->Notify(FString::Printf(TEXT("检查点 CP%d 已记录"),A->Index),3);if(A->Index==2)Set("bL2DashSectionCleared");if(A->Index==3)Set("bL2TimedCloudCleared");if(A->Index==4)Set("bL2GlideSectionCleared");if(A->Index==5)Set("bL2SpringSectionCleared");}
  if(A->Kind==EL2CloudKind::Spring&&OnTop&&Has(A->RequiresFlag)&&Clock-A->LastTouch>1){
   const float* Start=Activated.Find(A->RequiresFlag);bool Charged=A->Duration<=0||(Start&&Clock-*Start<A->Duration);
   if(Charged){A->LastTouch=Clock;P->LaunchCharacter(FVector(0,0,A->Boost),false,true);++SpringCount;Set(A->SetsFlag);Quest->Notify(TEXT("记忆弹簧已释放！空中调整方向抵达上层"),2);}
  }
 }
 if(!bMovementOnly&&Quest->World==EWMWorld::Memory&&Has("bL2CloudSectionEntered")&&Pos.X>2600&&Pos.Z<Quest->Checkpoint.Z-850){UE_LOG(LogTemp,Display,TEXT("CLOUD_FALL step=%d pos=%s doubles=%d dashes=%d glide=%.2f"),TestIndex,*Pos.ToString(),DoubleCount,DashCount,GlideSeconds);Quest->Respawn();}
 if(bTest)TestTick(Dt);
}

void AWML2CloudDirector::Check(bool OK,const FString& Text){Quest->TestCheck(OK,Text);if(!OK){bTestFailed=true;if(bTest)FPlatformMisc::RequestExitWithStatus(false,1);}}
void AWML2CloudDirector::TestTick(float Dt){
 if(FParse::Param(FCommandLine::Get(),TEXT("WMPerformance"))&&GEngine){
  static bool Started=false,Stopped=false;
  if(!Started&&Has("bL2CloudSectionEntered")){GEngine->StartFPSChart(TEXT("L2Cloud"),true);Started=true;}
  if(Started&&!Stopped&&Has("bL2CloudRouteVerified")){GEngine->StopFPSChart(TEXT("L2Cloud"));Stopped=true;}
 }
 if(Quest&&Quest->bNeedsRestore)return;

 if(bTestFailed)return;
 if(Quest->bMainMenu){Quest->StartGame();return;}
 auto* P=Quest->Player();auto* M=P->GetCharacterMovement();auto* PC=Cast<APlayerController>(P->GetController());
 if(FParse::Param(FCommandLine::Get(),TEXT("WMCloudMovementRegression"))){
  auto* Platform=Find("DoubleJumpLesson");if(!Platform){Check(false,TEXT("Regression platform exists"));return;}
  const float Top=Platform->GetActorLocation().Z+Platform->Size.Z*.5f;
  const FVector Edge=Platform->GetActorLocation()+FVector(Platform->Size.X*.55f,0,0);
  TestTime+=Dt;
  if(TestPhase==0){Quest->World=EWMWorld::Memory;Quest->ApplyWorld();RefreshPieces();
   FHitResult Hit;FCollisionQueryParams Params;Params.AddIgnoredActor(P);
   const bool HitEdge=GetWorld()->LineTraceSingleByChannel(Hit,FVector(Edge.X,Edge.Y,Top+100),FVector(Edge.X,Edge.Y,Top-150),ECC_Visibility,Params);
   Check(HitEdge&&Hit.ImpactPoint.Z>Top-35,TEXT("Visible cloud lip outside old cube has collision"));if(bTestFailed)return;
   P->SetActorLocation(FVector(Edge.X,Edge.Y,Top+250),false,nullptr,ETeleportType::TeleportPhysics);M->StopMovementImmediately();M->SetMovementMode(MOVE_Falling);TestPhase=1;TestTime=0;return;}
  if(TestPhase==1&&TestTime>1.5f){Check(!M->IsFalling()&&P->GetActorLocation().Z>Top+40,TEXT("Character lands on visible cloud lip without sinking"));if(bTestFailed)return;
   Quest->SafeTeleport(Platform->GetActorLocation()+FVector(0,0,Platform->Size.Z*.5f+90));ResetAbilities();TestPhase=2;TestTime=0;return;}
  if(TestPhase==2&&TestTime>.3f){JumpPressed();TestPhase=3;TestTime=0;return;}
  if(TestPhase==3&&TestTime>.12f){Dash();Check(DashLeft>0,TEXT("Air dash begins"));TestPhase=4;TestTime=0;return;}
  if(TestPhase==4&&TestTime>.06f){JumpPressed();TestPhase=5;TestTime=0;return;}
  if(TestPhase==5&&TestTime>.06f){Check(DashLeft<=0&&M->Velocity.Z>300,TEXT("Second jump interrupts dash and retains upward impulse"));
   Check(M->Velocity.Size2D()<=WalkSpeed+10,TEXT("Cancelling dash releases excess horizontal momentum"));
   Check(DoubleCount==1,TEXT("Second jump counted once"));const int32 Before=DoubleCount;P->StopJumping();JumpPressed();Check(DoubleCount==Before,TEXT("Third jump remains rejected"));
   Check(!bTestFailed,TEXT("CLOUD_MOVEMENT_REGRESSION_COMPLETE"));FPlatformMisc::RequestExitWithStatus(false,bTestFailed?1:0);}
  return;
 }
 if(FParse::Param(FCommandLine::Get(),TEXT("WMCloudProbeDash"))){
  const FVector Starts[]={FVector(5400,-1400,2530),FVector(7700,-1400,2530)};
  const float Ends[]={7250,9550};
  if(TestIndex>=2){Check(true,TEXT("L2_DASH_REQUIRED_PROBES_COMPLETE"));FPlatformMisc::RequestExit(false);bTestFailed=true;return;}
  if(TestPhase==0){Quest->World=EWMWorld::Memory;Set("bL2DashSeal");Quest->ApplyWorld();Check(Quest->SafeTeleport(Starts[TestIndex]),TEXT("No-dash probe safe setup"));ResetAbilities();TestTime=0;TestJump1=TestJump2=TestDash=false;TestPhase=1;return;}
  TestTime+=Dt;bHoldGlide=true;PC->SetControlRotation(FRotator(0,0,0));P->AddMovementInput(FVector(1,0,0),1);
  if(!TestJump1){JumpPressed();TestJump1=true;}
  if(TestTime>=.34f&&!TestJump2){P->StopJumping();JumpPressed();TestJump2=true;}
  if(TestTime>.48f&&!TestDash){int32 Before=DoubleCount;JumpPressed();Check(DoubleCount==Before,TEXT("Third airborne jump rejected"));TestDash=true;}
  if(P->GetActorLocation().Z<2480){Check(P->GetActorLocation().X<Ends[TestIndex],FString::Printf(TEXT("Gap %d: double jump + full glide without dash falls short (x %.0f < %.0f)"),TestIndex+1,P->GetActorLocation().X,Ends[TestIndex]));++TestIndex;TestPhase=0;}
  if(TestTime>8){Check(false,TEXT("No-dash probe timed out"));}return;
 }
 if(Has("bL2DoctorFinished")&&Has("bL2Returned")&&Has("bL2ClueCollected")&&CurrentCP==6&&!Has("bL2CloudRouteVerified")){
  Check(DoubleCount>0&&DashCount>=2&&RechargeCount>=4&&SpringCount>=4&&GlideSeconds>1,TEXT("L2_CLOUD_COMPLETE abilities, six checkpoints, four recharge and spring uses"));Set("bL2CloudRouteVerified");
 }
 if(Quest->bWon){if(TestPhase!=99){Check(Has("bL2Completed")&&CurrentCP==6&&DoubleCount>0&&DashCount>=2&&RechargeCount>=4&&SpringCount>=4&&GlideSeconds>1,TEXT("L2_CLOUD_COMPLETE abilities, six checkpoints, four recharge and spring uses"));Check(true,FString::Printf(TEXT("L2 duration %.1f seconds; double=%d dash=%d recharge=%d spring=%d glide=%.1f"),RunSeconds,DoubleCount,DashCount,RechargeCount,SpringCount,GlideSeconds));Check(true,TEXT("L2_STANDALONE_COMPLETE"));FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/TEXT("WaterMirrorBuild/L2_Cloud_Complete.png"),true,false);TestPhase=99;TestTime=0;}TestTime+=Dt;if(TestTime>2)FPlatformMisc::RequestExit(false);return;}
 int32 ResumeChapter=2;FParse::Value(FCommandLine::Get(),TEXT("WMResumeChapter="),ResumeChapter);
 if(ResumeChapter==2&&FParse::Param(FCommandLine::Get(),TEXT("WMSaveResumeWrite"))&&CurrentCP>=3&&TestIndex<Route.Num()&&Route[TestIndex].Action==TEXT("assert")&&!Quest->Locked()&&!M->IsFalling()){
  Check(Quest->State()->SaveProgress(Quest->ProgressSlot()),TEXT("B_RESUME_SNAPSHOT_WRITTEN"));FPlatformMisc::RequestExitWithStatus(false,0);return;
 }
 if(TestIndex>=Route.Num()){Check(false,TEXT("Route ended without completion"));return;}
 TestTime+=Dt;if(TestTime>40){Check(false,FString::Printf(TEXT("Route %d timeout: %s target %s action %s"),TestIndex,*P->GetActorLocation().ToString(),*Route[TestIndex].Position.ToString(),*Route[TestIndex].Action));return;}
 if(Quest->Transition>=0)return;if(!Quest->Dialogue.IsEmpty()){Quest->Interact();return;}
 const auto& S=Route[TestIndex];FVector Delta=S.Position-P->GetActorLocation(),Flat=FVector(Delta.X,Delta.Y,0);
 auto Next=[&](){if(S.Action.IsEmpty()&&CurrentCP==0&&Quest->World==EWMWorld::Memory&&Has("bL2EnteredMemory"))FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/TEXT("WaterMirrorBuild/L2_Memory_Courtyard.png"),true,false);Check(true,FString::Printf(TEXT("Physical cloud route %d %s"),TestIndex,*S.Action));++TestIndex;TestTime=0;TestPhase=0;TestJump1=TestJump2=TestDash=false;AirTime=0;bHoldGlide=false;P->StopJumping();};
 if((S.Action==TEXT("fall")||S.Action==TEXT("expired"))&&FParse::Param(FCommandLine::Get(),TEXT("WMCloudClean"))){Next();return;}
 if(S.Action==TEXT("fall")){
  if(TestPhase==0){TestRespawnStart=Quest->RespawnCount;TestPhase=1;}
  if(Quest->RespawnCount==TestRespawnStart){P->AddMovementInput(CurrentCP==1?FVector(0,-1,0):FVector(1,0,0),1);return;}
  Check(FVector::Dist(P->GetActorLocation(),Quest->Checkpoint)<50&&GlideEnergy>.9f&&bDashReady,TEXT("Real fall restores checkpoint/world/abilities and retains progress"));Next();return;
 }
 bool Fly=S.Action==TEXT("fly"),Jump=S.Action==TEXT("jump")||S.Action==TEXT("dash")||S.Action==TEXT("glide"),Spring=S.Action==TEXT("spring");
 if(Jump&&!TestJump1){JumpPressed();TestJump1=true;AirTime=0;}
 if(Jump||Fly||Spring){AirTime+=Dt;if(bTest&&AirTime<3&&S.Action==TEXT("dash")&&FMath::FloorToInt(AirTime*4)!=FMath::FloorToInt((AirTime-Dt)*4))UE_LOG(LogTemp,Display,TEXT("DASH_PROBE step=%d t=%.2f pos=%s vel=%s energy=%.2f dash=%.2f"),TestIndex,AirTime,*P->GetActorLocation().ToString(),*M->Velocity.ToString(),GlideEnergy,DashLeft);bHoldGlide=true;if(Jump&&AirTime>=S.SecondJump&&!TestJump2&&M->IsFalling()&&P->JumpCurrentCount>0&&P->CanJump()){P->StopJumping();JumpPressed();TestJump2=true;}if((S.Action==TEXT("dash")||Fly||S.Action==TEXT("glide"))&&AirTime>=S.DashAt&&!TestDash){Dash();TestDash=true;}}
 if(S.Action==TEXT("dash")&&TestDash&&TestPhase==0&&AirTime>S.DashAt+.1f){int32 Before=DashCount;Dash();Check(DashCount==Before,TEXT("Repeated dash rejected until landing or recharge"));TestPhase=1;}
 if(Flat.Size()>25){PC->SetControlRotation(Flat.Rotation());P->AddMovementInput(Flat.GetSafeNormal(),FMath::Min(1.f,Flat.Size()/100));return;}
 if(Fly){Next();return;}
 if(M->IsFalling())return;M->StopMovementImmediately();if(FMath::Abs(Delta.Z)>75){Check(false,FString::Printf(TEXT("Wrong landing at step %d: %s"),TestIndex,*P->GetActorLocation().ToString()));return;}
 if(S.Action==TEXT("use")){auto* N=Quest->Find(S.Target);if(!N){Check(false,TEXT("Missing interaction node"));return;}PC->SetControlRotation((N->GetActorLocation()-P->Camera->GetComponentLocation()).Rotation());if(TestPhase++<12)return;Check(Quest->Focus==N,TEXT("Normal interaction focus: ")+S.Target.ToString());Quest->Interact();}
 if(S.Action==TEXT("pulse")||S.Action==TEXT("wrong_rune")){auto* A=Find(S.Target);if(!A){Check(false,TEXT("Missing pulse target"));return;}PC->SetControlRotation((A->GetActorLocation()-P->Arm->GetComponentLocation()).Rotation());if(TestPhase++<15||PulseCooldown>0)return;Pulse();if(A->Index==0)Check(Has(A->SetsFlag),TEXT("Echo ray hit: ")+S.Target.ToString());if(S.Action==TEXT("wrong_rune"))Check(PuzzleProgress==0&&!Has("bL2PuzzleSolved"),TEXT("Wrong rune resets puzzle without locking route"));}
 if(S.Action==TEXT("wait")&&!Has(S.Target))return;
 if(S.Action==TEXT("assert")){Check(Has(S.Target),S.Target.ToString());const FString Shot=S.Target=="bL2ReturnedToRealityMidway"?TEXT("WaterMirrorBuild/L2_Reality_Return.png"):FString::Printf(TEXT("WaterMirrorBuild/Cloud_CP%d.png"),CurrentCP);FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/Shot,true,false);}
 if(S.Action==TEXT("expired")){float Expiry=0;for(auto* A:Pieces)if(A->Kind==EL2CloudKind::Timed&&A->RequiresFlag==S.Target)Expiry=FMath::Max(Expiry,A->Delay+A->Duration);if(TestTime<Expiry+.5f)return;bool Hidden=true;for(auto* A:Pieces)if(A->Kind==EL2CloudKind::Timed&&A->RequiresFlag==S.Target)Hidden&=!A->bEnabled;Check(Hidden,TEXT("Timed group disappears after fixed lifetime"));}
 if(S.Action==TEXT("negative_exit")){Quest->FinishLevel();Check(!Has("bL2Completed"),TEXT("Cannot exit before quest completion"));}
 if(S.Action==TEXT("clue_repeat")){int32 Before=Quest->State()->Clues.Num();Quest->UseNode(Quest->Find("Clue"));Check(Quest->State()->Clues.Num()==Before,TEXT("Clue remains unique"));}
 Next();
}

FString AWML2CloudDirector::DoctorDialogue() const {
 if(Has("bL2ClueCollected")&&Has("bL2Returned")&&Quest->World==EWMWorld::Reality)return WMCopy(TEXT("D24"))+TEXT("\n\n")+TEXT("医生：原来信寄到的是桥西旧药铺，不是现在的门牌。谢谢你穿过记忆带回记录。确认后，沿旧街继续走吧。");
 return Has("bL2MirrorActive")?TEXT("医生：沿庭院南侧蓝色裂隙进入云海。Space 二段跳与滑翔，Shift 冲刺，Q 解除晶体束缚，前往阁楼查看记录。"):WMCopyGroup({TEXT("D15"),TEXT("D16"),TEXT("D17")});
}

bool AWML2CloudDirector::UsesThirdPerson() const {return Quest&&Quest->Player()&&Quest->World==EWMWorld::Memory&&(Quest->Player()->GetActorLocation().Z>900||Quest->Player()->GetActorLocation().X>2600);}
