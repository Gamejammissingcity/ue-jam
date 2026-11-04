#include "WMGameplay.h"
#include "WML2Cloud.h"
#include "WML3Maze.h"
#include "Camera/CameraComponent.h"
#include "Camera/CameraActor.h"
#include "GameFramework/SpringArmComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Animation/AnimInstance.h"
#include "Components/DirectionalLightComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/TextRenderActor.h"
#include "Engine/World.h"
#include "Engine/Engine.h"
#include "Engine/Canvas.h"
#include "Engine/GameViewportClient.h"
#include "GameMapsSettings.h"
#include "UnrealClient.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "InputKeyEventArgs.h"
#include "Blueprint/WidgetBlueprintLibrary.h"
#include "Misc/CommandLine.h"
#include "Misc/Paths.h"
#include "Misc/PackageName.h"
#include "Misc/FileHelper.h"
#include "HAL/PlatformMisc.h"
#include "HAL/IConsoleManager.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Input/SInputKeySelector.h"
#include "Widgets/Images/SImage.h"
#include "Brushes/SlateColorBrush.h"
#include "Brushes/SlateNoResource.h"
#include "Widgets/Layout/SScaleBox.h"
#include "Widgets/Layout/SConstraintCanvas.h"
#include "Widgets/Input/SSlider.h"
#include "AudioDevice.h"
#include "Fonts/CompositeFont.h"
#include "Misc/ConfigCacheIni.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Engine/Texture2D.h"
#include "UObject/StrongObjectPtr.h"
#include "Styling/CoreStyle.h"

AWMNode::AWMNode(){ RootComponent=CreateDefaultSubobject<USceneComponent>(TEXT("Root")); }
bool AWMNode::Active(const AWMDirector* D) const { return bEnabled && D && (WorldFilter<0 || WorldFilter==(int32)D->World) && (RequiresFlag.IsNone() || D->Has(RequiresFlag)); }
EWMMirrorAvailability AWMNode::MirrorAvailability(const AWMDirector* D) const {
 if(!D||!bEnabled||(WorldFilter>=0&&WorldFilter!=int32(D->World)))return EWMMirrorAvailability::Locked;
 if(D->Chapter==3&&(Id=="M7"||Id=="M7Return")&&!D->Has("L3_M7Unlocked"))return EWMMirrorAvailability::Sealed;
 if(!Active(D))return EWMMirrorAvailability::Locked;
 if(auto* Maze=Cast<AWML3MazeDirector>(AWML2CloudDirector::Get(this)))
  if(!Maze->IsMirrorAvailable(Id))return EWMMirrorAvailability::Locked;
 return EWMMirrorAvailability::Available;
}
bool AWMNode::Contains(FVector P) const { FVector V=(P-GetActorLocation()).GetAbs(); return V.X<Extent.X && V.Y<Extent.Y && V.Z<Extent.Z; }

AWMCharacter::AWMCharacter(){
 GetCapsuleComponent()->InitCapsuleSize(34,88);
 GetCharacterMovement()->MaxWalkSpeed=420;GetCharacterMovement()->JumpZVelocity=600;
 GetCharacterMovement()->GravityScale=1.3f;GetCharacterMovement()->AirControl=0.65f;GetCharacterMovement()->MaxStepHeight=40;
 Arm=CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraArm"));Arm->SetupAttachment(RootComponent);Arm->bUsePawnControlRotation=true;Arm->TargetArmLength=0;Arm->SetRelativeLocation(FVector(0,0,65));Arm->ProbeSize=14;
 Camera=CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));Camera->SetupAttachment(Arm);Camera->FieldOfView=85;
 Body=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("GrayboxBody"));Body->SetupAttachment(RootComponent);
 static ConstructorHelpers::FObjectFinder<UStaticMesh> BodyMesh(TEXT("/Engine/BasicShapes/Cylinder"));Body->SetStaticMesh(BodyMesh.Object);Body->SetRelativeScale3D(FVector(.55,.55,1.5));Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);Body->SetVisibility(false);
 // 复用仓库 Third Person Template 的 Quinn 和动画，保留 A 的胶囊、输入及跳跃参数。
 static ConstructorHelpers::FObjectFinder<USkeletalMesh> TemplateMesh(TEXT("/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple.SKM_Quinn_Simple"));
 static ConstructorHelpers::FClassFinder<UAnimInstance> TemplateAnim(TEXT("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed"));
 GetMesh()->SetSkeletalMesh(TemplateMesh.Object);GetMesh()->SetAnimInstanceClass(TemplateAnim.Class);
 GetMesh()->SetRelativeLocation(FVector(0,0,-87));GetMesh()->SetRelativeRotation(FRotator(0,-90,0));
 GetMesh()->SetCollisionEnabled(ECollisionEnabled::NoCollision);GetMesh()->SetVisibility(false);
 bUseControllerRotationYaw=true;
}
void AWMCharacter::BeginPlay(){Super::BeginPlay();}
void AWMCharacter::SetupPlayerInputComponent(UInputComponent* Input){
 Super::SetupPlayerInputComponent(Input);
 UEnhancedInputComponent* E=Cast<UEnhancedInputComponent>(Input); auto* PC=Cast<APlayerController>(Controller);
 if(!E || !PC || !PC->GetLocalPlayer()) return;
 Mapping=NewObject<UInputMappingContext>(this);
 auto Make=[this](UInputAction*& A,FKey Key){A=NewObject<UInputAction>(this);A->ValueType=EInputActionValueType::Boolean;Mapping->MapKey(A,Key);};
 Make(ForwardAction,EKeys::W);Make(BackAction,EKeys::S);Make(LeftAction,EKeys::A);Make(RightAction,EKeys::D);
 LookYawAction=NewObject<UInputAction>(this);LookYawAction->ValueType=EInputActionValueType::Axis1D;Mapping->MapKey(LookYawAction,EKeys::MouseX);
 LookPitchAction=NewObject<UInputAction>(this);LookPitchAction->ValueType=EInputActionValueType::Axis1D;Mapping->MapKey(LookPitchAction,EKeys::MouseY);
 E->BindAction(LookYawAction,ETriggerEvent::Triggered,this,&AWMCharacter::LookYaw);
 E->BindAction(LookPitchAction,ETriggerEvent::Triggered,this,&AWMCharacter::LookPitch);
 E->BindAction(ForwardAction,ETriggerEvent::Triggered,this,&AWMCharacter::MoveForward);
 E->BindAction(BackAction,ETriggerEvent::Triggered,this,&AWMCharacter::MoveBack);
 E->BindAction(LeftAction,ETriggerEvent::Triggered,this,&AWMCharacter::MoveLeft);
 E->BindAction(RightAction,ETriggerEvent::Triggered,this,&AWMCharacter::MoveRight);
 if(auto* Sub=ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer())) Sub->AddMappingContext(Mapping,10);
}
void AWMCharacter::Move(float F,float R){auto* PC=Cast<AWMController>(Controller);auto* D=PC?PC->Director():nullptr;if(!D||D->Locked())return;FRotator Y(0,Controller->GetControlRotation().Yaw,0);AddMovementInput(Y.Vector(),F);AddMovementInput(FRotationMatrix(Y).GetUnitAxis(EAxis::Y),R);}
void AWMCharacter::MoveForward(){Move(1,0);} void AWMCharacter::MoveBack(){Move(-1,0);} void AWMCharacter::MoveLeft(){Move(0,-1);} void AWMCharacter::MoveRight(){Move(0,1);}
void AWMCharacter::LookYaw(const FInputActionValue& V){auto* PC=Cast<AWMController>(Controller);auto* D=PC?PC->Director():nullptr;if(D&&!D->Locked())AddControllerYawInput(V.Get<float>()*.6f);}
void AWMCharacter::LookPitch(const FInputActionValue& V){auto* PC=Cast<AWMController>(Controller);auto* D=PC?PC->Director():nullptr;if(D&&!D->Locked())AddControllerPitchInput(-V.Get<float>()*.6f);}
void AWMCharacter::CameraMode(bool T){bThird=T;Arm->TargetArmLength=T?380:0;Arm->SetRelativeLocation(FVector(0,0,T?90:65));GetMesh()->SetVisibility(T);Body->SetVisibility(T&&!GetMesh()->GetSkeletalMeshAsset());}
AWMDirector* AWMController::Director() const {for(TActorIterator<AWMDirector> I(GetWorld());I;++I)return *I;return nullptr;}
AWMController::AWMController(){bShouldPerformFullTickWhenPaused=true;PrimaryActorTick.bTickEvenWhenPaused=true;}
FString AWMController::KeyHint(bool Notebook) const
{
 return (Notebook ? NotebookKey : InteractionKey).GetDisplayName().ToString();
}
bool AWMController::RebindUIKey(FName Action,FKey Key)
{
 const TArray<FKey> Reserved = {EKeys::W,EKeys::A,EKeys::S,EKeys::D,EKeys::SpaceBar,EKeys::Escape,EKeys::Enter,
  EKeys::LeftShift,EKeys::RightShift,EKeys::Q,EKeys::LeftMouseButton,EKeys::RightMouseButton};
 if (!Key.IsValid() || Key.IsModifierKey() || Key.IsGamepadKey() || Key.IsMouseButton() || Key.IsAxis1D() || Key.IsAxis2D() ||
     Reserved.Contains(Key) || (Action!=TEXT("Interact") && Action!=TEXT("Notebook"))) return false;
 FKey& Target = Action==TEXT("Notebook") ? NotebookKey : InteractionKey;
 const FKey Other = Action==TEXT("Notebook") ? InteractionKey : NotebookKey;
 if (Key==Other) return false;
 Target=Key;
 SaveConfig();
 return true;
}
void AWMController::OnPossess(APawn* P){Super::OnPossess(P);if(P)SetControlRotation(FRotator(0,P->GetActorRotation().Yaw,0));ResetIgnoreLookInput();ResetIgnoreMoveInput();bInputModeInitialized=false;}
void AWMController::RefreshInputMode(){auto* D=Director();if(!D)return;bool UI=D->Modal();if(bInputModeInitialized&&UI==bShowMouseCursor)return;bInputModeInitialized=true;bShowMouseCursor=UI;if(UI){FInputModeGameAndUI Mode;Mode.SetHideCursorDuringCapture(false);SetInputMode(Mode);}else{FInputModeGameOnly Mode;Mode.SetConsumeCaptureMouseDown(false);SetInputMode(Mode);ResetIgnoreLookInput();ResetIgnoreMoveInput();UWidgetBlueprintLibrary::SetFocusToGameViewport();}}
void AWMController::PlayerTick(float D){
 Super::PlayerTick(D);auto* M=Director();if(!M)return;
 RefreshInputMode();
 if (const auto* HUD = Cast<AWMHUD>(GetHUD()); HUD && HUD->IsSelectingKey()) return;
 if(WasInputKeyJustPressed(EKeys::Escape)){auto* HUD=Cast<AWMHUD>(GetHUD());if(!HUD||!HUD->CloseLayoutPage())M->Escape();}
 if(WasInputKeyJustPressed(NotebookKey)){auto* HUD=Cast<AWMHUD>(GetHUD());if(!HUD||!HUD->CloseLayoutPage())M->Journal();}
 if(WasInputKeyJustPressed(EKeys::Enter)){if(auto* HUD=Cast<AWMHUD>(GetHUD());HUD&&HUD->CloseLayoutPage())return;if(M->bMainMenu)M->StartGame();else if(M->bWon)M->Restart();else{M->CloseDialogue();if(auto* HUD=Cast<AWMHUD>(GetHUD()))HUD->CloseLayoutPage();M->bJournal=false;M->bPaused=false;UGameplayStatics::SetGamePaused(this,false);}}
 if(WasInputKeyJustPressed(InteractionKey)){auto* HUD=Cast<AWMHUD>(GetHUD());if(!HUD||!HUD->CloseLayoutPage())M->Interact();}
 if(!M->Locked()){
  FRotator Rot=GetControlRotation();Rot.Pitch=FMath::ClampAngle(Rot.Pitch,-75,75);Rot.Roll=0;SetControlRotation(Rot);
  if(auto* Cloud=AWML2CloudDirector::Get(this)){Cloud->Input(D);}else if(WasInputKeyJustPressed(EKeys::SpaceBar))if(auto* C=Cast<AWMCharacter>(GetPawn()))C->Jump();
  if(WasInputKeyJustReleased(EKeys::SpaceBar))if(auto* C=Cast<AWMCharacter>(GetPawn()))C->StopJumping();
 }
}
AWMGameMode::AWMGameMode(){DefaultPawnClass=AWMCharacter::StaticClass();PlayerControllerClass=AWMController::StaticClass();HUDClass=AWMHUD::StaticClass();}
AWMDirector::AWMDirector(){PrimaryActorTick.bCanEverTick=true;}
void AWMDirector::Notify(const FString& Message,float Duration)
{
 if (Message.IsEmpty() || Notice==Message || PendingNotices.ContainsByPredicate(
  [&Message](const TPair<FString,float>& Item){return Item.Key==Message;})) return;
 Duration = FMath::Clamp(Duration,1.f,10.f);
 if (Notice.IsEmpty())
 {
  Notice=Message;
  NoticeTime=Duration;
 }
 else PendingNotices.Emplace(Message,Duration);
}
void AWMDirector::TickNotifications(float DeltaSeconds)
{
 NoticeTime=FMath::Max(0.f,NoticeTime-DeltaSeconds);
 if (NoticeTime>0.f) return;
 Notice.Empty();
 if (!PendingNotices.IsEmpty())
 {
  Notice=PendingNotices[0].Key;
  NoticeTime=PendingNotices[0].Value;
  PendingNotices.RemoveAt(0);
 }
}
UWMGameInstance* AWMDirector::State()const{return Cast<UWMGameInstance>(GetGameInstance());}
AWMCharacter* AWMDirector::Player()const{return Cast<AWMCharacter>(UGameplayStatics::GetPlayerCharacter(this,0));}
bool AWMDirector::Has(FName F)const{return State()&&State()->Has(F);}
void AWMDirector::Flag(FName F){if(!F.IsNone()&&State()){bool Changed=!State()->Has(F);State()->Set(F);UE_LOG(LogTemp,Display,TEXT("WM_STATE %s"),*F.ToString());if(Changed&&(F=="bL1Completed"||F=="bL2Completed"||F=="bL3Completed")){if(!bTesting&&Chapter==3)State()->SaveProgress(ProgressSlot());State()->OnLevelCompleted.Broadcast(Chapter,Chapter<3?Chapter+1:0);}}}
bool AWMDirector::Modal()const{return bMainMenu||bPaused||bWon||bJournal||!Dialogue.IsEmpty();}
bool AWMDirector::Locked()const{return Modal()||Transition>=0;}
AWMNode* AWMDirector::Find(FName Id)const{for(auto* N:Nodes)if(IsValid(N)&&N->Id==Id)return N;return nullptr;}
void AWMDirector::BeginPlay(){
 Super::BeginPlay();
 // 保留地图中的旧独立预览标记；三关开放由运行入口控制，测试可单独运行 L1。
 bStandalonePreview=FParse::Param(FCommandLine::Get(),TEXT("WMIntegrationAudit"))||FParse::Param(FCommandLine::Get(),TEXT("WMTestL1"))||(Chapter==2&&(FParse::Param(FCommandLine::Get(),TEXT("WMTestL2"))||FParse::Param(FCommandLine::Get(),TEXT("WMCloudStandalone"))))||(Chapter==3&&FParse::Param(FCommandLine::Get(),TEXT("WMTestL3")));
 for(TActorIterator<AWMNode>I(GetWorld());I;++I)Nodes.Add(*I);
 if(State()){State()->CurrentLevel=Chapter;State()->InMemory=false;State()->HasCheckpoint=false;}
 Checkpoint=SpawnPoint;CheckpointWorld=EWMWorld::Reality;bMainMenu=(Chapter==1||bStandalonePreview) && State()&&!State()->bGameStarted;
 if(Chapter==1)Flag("bL1Started");if(Chapter==3)Flag("bL3Started");
 for(TActorIterator<AActor>I(GetWorld());I;++I)if(I->ActorHasTag("Boat")||I->ActorHasTag("WaterLevel")||I->ActorHasTag("Gate"))InitialLocations.Add(*I,I->GetActorLocation());
 bTesting=FParse::Param(FCommandLine::Get(),TEXT("WMTestUI"))||FParse::Param(FCommandLine::Get(),TEXT("WMTest"))||FParse::Param(FCommandLine::Get(),TEXT("WMTestL1"))||FParse::Param(FCommandLine::Get(),TEXT("WMTestL2"))||FParse::Param(FCommandLine::Get(),TEXT("WMTestL3"))||FParse::Param(FCommandLine::Get(),TEXT("WML3Audit"))||FParse::Param(FCommandLine::Get(),TEXT("WMIntegrationAudit"));
 bAutomationRun=bTesting;
 bHasContinueSave=UGameplayStatics::DoesSaveGameExist(ProgressSlot(),0);
 if(State()&&State()->PendingRestore){State()->ApplySave(State()->PendingRestore);bNeedsRestore=State()->PendingRestore->HasSceneSnapshot;bMainMenu=false;if(!bNeedsRestore){State()->PendingRestore=nullptr;State()->bSaveOnChapterArrival=true;}}
 ApplyWorld();
 // Play In Editor starts from the open map. A fresh run still needs the title scene.
 const FName TitleMap(*UGameMapsSettings::GetGameDefaultMap());
 if (bMainMenu && !bTesting && TitleMap != LevelMap(1) && CurrentSceneMap() == LevelMap(1))
  UGameplayStatics::OpenLevel(this, TitleMap, true, TEXT("WMTitlePreview"));
 if(State()&&FParse::Param(FCommandLine::Get(),TEXT("WMSaveResumeRead"))&&!State()->bResumeCommandHandled){State()->bResumeCommandHandled=true;TestCheck(ContinueGame(),TEXT("B_RESUME_REQUEST_ACCEPTED"));}
 if(bTesting&&Chapter>1&&!bStandalonePreview&&!FParse::Param(FCommandLine::Get(),TEXT("WMTestL3Chain")))TestCheck(Has(FName(*FString::Printf(TEXT("bL%dCompleted"),Chapter-1)))&&!State()->Clues.IsEmpty(),TEXT("B chapter transition retains previous completion and evidence"));
 UE_LOG(LogTemp,Display,TEXT("WM_LEVEL_READY L%d nodes=%d"),Chapter,Nodes.Num());
}
namespace
{
const FVector TitleCameraOrigin(1500.f, -30.f, 490.f);
constexpr TCHAR TitleSkyNotifications[] = TEXT("r.SkyAtmosphere.EditorNotifications");
}

void AWMDirector::UpdateTitleCamera(float DeltaSeconds, APlayerController& Controller)
{
 const bool bNeedsCamera = !IsValid(TitleCamera);
 if (bNeedsCamera)
 {
  FActorSpawnParameters Params;
  Params.Owner = this;
  Params.ObjectFlags |= RF_Transient;
  TitleCamera = GetWorld()->SpawnActor<ACameraActor>(Params);
  if (!IsValid(TitleCamera)) return;
  TitleCamera->GetCameraComponent()->SetFieldOfView(76.f);
  if (GetWorld()->URL.HasOption(TEXT("WMTitlePreview")))
  {
   // This preview contains greybox labels that should stay out of the opening shot.
   for (TActorIterator<ATextRenderActor> Label(GetWorld()); Label; ++Label)
    Controller.HiddenActors.AddUnique(*Label);
   if (auto* Notifications = IConsoleManager::Get().FindConsoleVariable(TitleSkyNotifications))
   {
    PreviousTitleSkyNotifications = Notifications->GetInt();
    Notifications->SetWithCurrentPriority(0);
   }
  }
 }

 TitleCameraTime = FMath::Fmod(TitleCameraTime + DeltaSeconds, 24.f);
 const float Glide = FMath::Sin(TitleCameraTime * UE_TWO_PI / 24.f);
 const FVector Position = TitleCameraOrigin + FVector(55.f, 220.f, 35.f) * Glide;
 const FVector LookAt(150.f, 410.f + 95.f * Glide, 155.f);
 TitleCamera->SetActorLocationAndRotation(Position, (LookAt - Position).Rotation());
 if (Controller.GetViewTarget() != TitleCamera) Controller.SetViewTarget(TitleCamera);
}

void AWMDirector::RestoreTitleSkyNotifications()
{
 if (!PreviousTitleSkyNotifications.IsSet()) return;
 if (auto* Notifications = IConsoleManager::Get().FindConsoleVariable(TitleSkyNotifications))
  Notifications->SetWithCurrentPriority(PreviousTitleSkyNotifications.GetValue());
 PreviousTitleSkyNotifications.Reset();
}

void AWMDirector::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
 RestoreTitleSkyNotifications();
 Super::EndPlay(EndPlayReason);
}

void AWMDirector::StartGame()
{
 bMainMenu = false;
 if (State()) State()->bGameStarted = true;
 if (auto* P = Player())
 {
  if (auto* PC = Cast<AWMController>(P->GetController()))
  {
   PC->SetControlRotation(FRotator(0, PC->GetControlRotation().Yaw, 0));
   if (PC->GetViewTarget() == TitleCamera) PC->SetViewTarget(P);
   PC->RefreshInputMode();
  }
 }
 if (IsValid(TitleCamera)) TitleCamera->Destroy();
 TitleCamera = nullptr;
 RestoreTitleSkyNotifications();
 if (GetWorld()->URL.HasOption(TEXT("WMTitlePreview")) && CurrentSceneMap() != LevelMap(1))
  UGameplayStatics::OpenLevel(this, LevelMap(1));
}
void AWMDirector::Restart(){const FName Target=ResolveRestartMap(Chapter,CurrentSceneMap());UGameplayStatics::SetGamePaused(this,false);if(State())State()->ResetRun();UGameplayStatics::OpenLevel(this,Target);}
void AWMDirector::ReturnToTitle()
{
 UGameplayStatics::SetGamePaused(this, false);
 if (auto* Progress = State())
 {
  Progress->ResetRun();
  Progress->bGameStarted = false;
 }
 UGameplayStatics::OpenLevel(this, FName(*UGameMapsSettings::GetGameDefaultMap()), true, TEXT("WMTitlePreview"));
}
void AWMDirector::Escape(){if(Transition>=0)return;if(!Dialogue.IsEmpty()){CloseDialogue(false);return;}if(bJournal){bJournal=false;return;}if(!bMainMenu&&!bWon){bPaused=!bPaused;UGameplayStatics::SetGamePaused(this,bPaused);}}
void AWMDirector::Journal(){if(Transition>=0||bMainMenu||bWon||bPaused)return;bJournal=!bJournal;CloseDialogue(false);}
FString AWMDirector::Objective()const{
 if(auto* Cloud=AWML2CloudDirector::Get(this))return Cloud->Objective();
 if(Chapter==1){
  if(!Has("bL1EnteredMemory"))return TEXT("L1：现实旧桥已断。使用右岸 M1 进入记忆");
  if(!Has("bL1BridgeObserved"))return World==EWMWorld::Memory?TEXT("前往桥头：查看记忆中的完整旧桥与堵路小船"):TEXT("先使用 M1 返回记忆，前往桥头查看完整旧桥");
  if(!Has("bL1GateOpened"))return World==EWMWorld::Memory?TEXT("旧桥完整，但小船堵路。通过 M1 回现实开启水闸"):TEXT("在现实中操作水车旁的黄色拉杆，放走小船");
  if(!Has("bL1BoatMoved"))return TEXT("现实水闸已开启，等待小船驶离桥头");
  if(!Has("bL1ReenteredMemory"))return TEXT("小船已驶离。再次使用 M1 进入记忆，走过完整旧桥");
  if(!Has("bL1ReachedFarBank"))return World==EWMWorld::Memory?TEXT("沿记忆中的完整旧桥过河，抵达左岸 M2"):TEXT("现实的桥仍然断裂。使用 M1 回记忆过桥");
  if(!Has("bL1Returned")||World==EWMWorld::Memory)return TEXT("使用左岸 M2 返回现实，寻找远岸线索");
  if(!Has("bL1ClueCollected"))return TEXT("调查现实远岸的黄色记录点，按交互键收集线索");
  return TEXT("线索已记入笔记。前往紫色出口完成 L1");
 }
 if(Chapter==2){if(!Has("bL2Started"))return TEXT("L2 井边的花药铺：与庭院中的医生交谈");if(!Has("bL2MirrorActive"))return TEXT("开启旧井旁的拉杆，升高井水");if(!Has("bL2ClueCollected"))return TEXT("进入记忆：木箱 → 花架 → 雨棚 → 阳台 → 屋檐 → 阁楼");if(!Has("bL2Returned"))return TEXT("打开笔记查看投递记录；使用阁楼快捷返回点");if(!Has("bL2DoctorFinished"))return TEXT("回到现实，与医生谈谈投递地址");return TEXT("前往紫色旧街出口");}
 if(!Has("bL3Mirror1Active"))return TEXT("L3 记忆迷径：开启喷泉水闸");if(!Has("bL3EnteredMemory"))return TEXT("现实拱门坍塌了：使用 M5 进入记忆");if(!Has("bL3RouteFound"))return TEXT("穿过拱门，路牌指向右侧屋顶；左侧是死胡同");if(!Has("bL3JumpCompleted"))return TEXT("沿橙色平台完成屋顶跳跃，青色平台为检查点");if(!Has("bL3ReturnedToReality"))return TEXT("旧集市挡住出口。使用庭院 M6 返回现实");return TEXT("穿过消失的集市，前往镇中心");
}
FString AWMDirector::Prompt() const
{
 if (!Focus) return {};
 const auto* PC = Cast<AWMController>(UGameplayStatics::GetPlayerController(this,0));
 const FString Key = TEXT("[") + (PC ? PC->KeyHint() : TEXT("E")) + TEXT("] ");
 if (Focus->Kind==EWMKind::Mirror || Focus->Kind==EWMKind::Return) {
  const auto Availability=Focus->MirrorAvailability(this);
  if(Availability==EWMMirrorAvailability::Sealed)return TEXT("水镜已封印 · 解除连接的封印节点后开启");
  if(Availability==EWMMirrorAvailability::Locked)return TEXT("水镜尚未开启 · 先完成附近机关");
  return Key + (Focus->Kind==EWMKind::Return||World==EWMWorld::Memory?TEXT("返回现实"):TEXT("进入记忆"));
 }
 return Key + Focus->DisplayName;
}
void AWMDirector::Interact(){if(!Dialogue.IsEmpty()){CloseDialogue();return;}if(Locked())return;UseNode(Focus);}
namespace
{
FString WMSpeaker(const AWMNode* Node);
FString WMDialogueBody(const AWMDirector& Director);
}

void AWMDirector::UseNode(AWMNode* N){
 auto* P=Player();if(!IsValid(N)||!P||Locked()||!N->Active(this)||FVector::Dist(P->GetActorLocation(),N->GetActorLocation())>310||!HasInteractionLineOfSight(N))return;
 EvidenceTitle.Empty();bPendingDoctorCompletion=false;
 if(auto* Cloud=AWML2CloudDirector::Get(this))if(Cloud->Interact(N)){
  if(N->Kind==EWMKind::NPC && !Dialogue.IsEmpty() && State()){
   const FString Entry=WMSpeaker(N)+TEXT("\n")+WMDialogueBody(*this);
   auto& History=State()->DialogueHistory;
   if(History.IsEmpty()||History.Last()!=Entry){History.Add(Entry);State()->bProgressDirty=true;}
  }
  return;
 }
 switch(N->Kind){
 case EWMKind::Mirror:case EWMKind::Return:
  if(N->Id=="M2"&&!Has("bL1ReachedFarBank"))return;
  if(N->Id=="M6"&&!Has("bL3JumpCompleted"))return;
  if(N->Kind==EWMKind::Return&&!Has("bL2ClueCollected"))return;
  PendingMirror=N;Transition=0;bSwitched=false;P->GetCharacterMovement()->StopMovementImmediately();break;
 case EWMKind::Lever:
  if(N->Id=="GateL2"&&(World!=EWMWorld::Reality||!Has("bL2Started")))return;
  if(N->Id=="GateL1"&&(World!=EWMWorld::Reality||!Has("bL1BridgeObserved")||!Has("bL1ReturnedForGate"))){Dialogue=TEXT("先进入记忆，到桥头查看完整旧桥，再从 M1 返回现实开启水闸。");break;}
  if(!Has(N->SetsFlag)){Flag(N->SetsFlag);MechanismTime=0;Notify(TEXT("水闸已开启，水流正在恢复……"),4);}break;
 case EWMKind::NPC:
  DialogueNode=N;
  if(Chapter==1&&N->Id=="Owner"){Dialogue=Has("bL1GateOpened")?TEXT("旅店老板：现实里的水流终于恢复了。小船驶离后，再去记忆里走过那座完整的桥吧。"):Has("bL1BridgeObserved")?TEXT("旅店老板：你看到了完整旧桥？水闸还在现实的水车旁，打开它便能放走渡口小船。"):TEXT("旅店老板：现实的桥已经断了。先去岸边水镜看看旧桥从前的样子，再回来告诉我。");}
  else if(Chapter==2&&N->Id=="Doctor"){Flag("bL2Started");if(Has("bL2ClueCollected")&&Has("bL2Returned")&&World==EWMWorld::Reality){bPendingDoctorCompletion=!Has("bL2DoctorFinished");Dialogue=TEXT("医生：原来记录写的是桥西旧址，不是现在的门牌。谢谢你帮我找回这段记忆。沿旧街去镇中心吧。");}else Dialogue=Has("bL2MirrorActive")?TEXT("医生：记忆里的花架与雨棚能通往阁楼。只需记下投递记录，不必带走那张纸。"):TEXT("医生：我记得那封信送到这里，可阁楼的记录也许能说得更清楚。先打开井边水闸吧。");}else Dialogue=N->Text.IsEmpty()?Objective():N->Text;if(N->Id=="Doctor")if(auto* Cloud=AWML2CloudDirector::Get(this))Dialogue=Cloud->DoctorDialogue();break;
 case EWMKind::Clue:
  EvidenceTitle=N->DisplayName;
  if(Chapter==1){if(World!=EWMWorld::Reality||!Has("bL1Returned")||!Has("bL1ReachedFarBank"))break;if(!Has("bL1ClueCollected")){Flag("bL1ClueCollected");if(State())State()->AddEvidence(FName(*FString::Printf(TEXT("L%d.%s"),Chapter,*N->Id.ToString())),N->Text);Notify(TEXT("已收集线索：远岸渡口记录（可在笔记查看）"),7);}Dialogue=N->Text;break;}
  if(Chapter!=2||World!=EWMWorld::Memory)break;
  if(!Has("bL2ClueCollected")){
   const FName EvidenceId(*FString::Printf(TEXT("L2.%s"),*N->Id.ToString()));
   if(!State()||(!State()->Evidence.Contains(EvidenceId)&&!State()->AddEvidence(EvidenceId,N->Text))){Notify(TEXT("线索内容不可用，尚未记录进度"),4);break;}
   Flag("bL2ClueCollected");Notify(TEXT("已获得线索：旧信件投递记录（可在笔记查看）"),7);
  }Dialogue=N->Text;break;
 case EWMKind::Readable:Dialogue=N->Text;break;
 default:break;
 }
 if (N->Kind == EWMKind::NPC && !Dialogue.IsEmpty() && State())
 {
  const FString Entry = WMSpeaker(N) + TEXT("\n") + WMDialogueBody(*this);
  auto& History = State()->DialogueHistory;
  if (History.IsEmpty() || History.Last() != Entry) { History.Add(Entry); State()->bProgressDirty=true; }
 }

}
void AWMDirector::ApplyWorld(){
 // Native mechanisms own visibility/collision; world tags must not reopen a locked path.
 for(TActorIterator<AActor> I(GetWorld());I;++I){
  if(Cast<AWML2CloudPiece>(*I)||Cast<AWML3Block>(*I))continue;
  const bool R=I->ActorHasTag("Reality"),M=I->ActorHasTag("Memory");
  if(R||M||I->ActorHasTag("L2Mirror")){
   bool On=(!R&&!M)||(R&&World==EWMWorld::Reality)||(M&&World==EWMWorld::Memory);
   On&=!I->ActorHasTag("Flow")||Has("bL1GateOpened");
   On&=Chapter!=2||!I->ActorHasTag("L2Mirror")||Has("bL2MirrorActive");
   I->SetActorHiddenInGame(!On);I->SetActorEnableCollision(On&&!I->ActorHasTag("NoCollision"));
  }
  if(Chapter==1&&I->ActorHasTag("Boat")&&Has("bL1BoatMoved"))I->SetActorEnableCollision(false);
  if(I->ActorHasTag("NoCollision"))I->SetActorEnableCollision(false);
 }
 if(auto* Cloud=AWML2CloudDirector::Get(this))Cloud->RefreshPieces();
 if(bTesting){bool OK=true;for(TActorIterator<AActor> I(GetWorld());I;++I){
  if(Cast<AWML2CloudPiece>(*I)||Cast<AWML3Block>(*I))continue;
  bool R=I->ActorHasTag("Reality"),M=I->ActorHasTag("Memory");if(!R&&!M&&!I->ActorHasTag("L2Mirror"))continue;
  bool On=(!R&&!M)||(R&&World==EWMWorld::Reality)||(M&&World==EWMWorld::Memory);
  On&=!I->ActorHasTag("Flow")||Has("bL1GateOpened");On&=Chapter!=2||!I->ActorHasTag("L2Mirror")||Has("bL2MirrorActive");
  const bool Collide=On&&!I->ActorHasTag("NoCollision")&&!(Chapter==1&&I->ActorHasTag("Boat")&&Has("bL1BoatMoved"));
  OK&=(I->IsHidden()!=On)&&I->GetActorEnableCollision()==Collide;
 }TestCheck(OK,TEXT("World visibility and collision synchronized"));}
 if(bUseMemoryLook){UpdateMemoryLook(0,!bMemoryLookInitialized);}
 else{
  for(TActorIterator<ADirectionalLight>I(GetWorld());I;++I)if(auto* Light=Cast<UDirectionalLightComponent>(I->GetLightComponent()))Light->SetIntensity(World==EWMWorld::Memory?100000.f:65000.f);
  for(TActorIterator<APostProcessVolume>I(GetWorld());I;++I){I->Settings.bOverride_ColorSaturation=true;I->Settings.ColorSaturation=FVector4(1,1,1,World==EWMWorld::Memory?1.1f:.65f);}
 }
 if(bTesting){
  FCollisionQueryParams Q;Q.AddIgnoredActor(Player());FHitResult H;
  if(Chapter==1){bool Bridge=GetWorld()->LineTraceSingleByChannel(H,FVector(0,600,100),FVector(0,600,-80),ECC_Visibility,Q);TestCheck(Bridge==(World==EWMWorld::Memory),TEXT("Reality bridge gap / memory bridge floor collision"));
   if(World==EWMWorld::Memory&&!Has("bL1BoatMoved")){bool Boat=GetWorld()->SweepSingleByChannel(H,FVector(1000,600,90),FVector(0,600,90),FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(34,87),Q);TestCheck(Boat&&H.GetActor()&&H.GetActor()->ActorHasTag("Boat"),TEXT("Boat physically blocks bridge approach"));}
  }
  if(Chapter==3&&!AWML2CloudDirector::Get(this)){bool Arch=GetWorld()->SweepSingleByChannel(H,FVector(1300,1150,90),FVector(1300,1850,90),FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(34,87),Q);TestCheck(Arch==(World==EWMWorld::Reality),TEXT("Reality arch blocked / memory arch open"));bool Market=GetWorld()->SweepSingleByChannel(H,FVector(4000,650,90),FVector(4000,80,90),FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(34,87),Q);TestCheck(Market==(World==EWMWorld::Memory),TEXT("Memory market blocked / reality exit open"));}
 }
}
bool AWMDirector::SafeTeleport(FVector Target){
 auto* P=Player();if(!P)return false;
 FCollisionQueryParams Params;Params.AddIgnoredActor(P);
 if(GetWorld()->OverlapBlockingTestByChannel(Target,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(P->GetCapsuleComponent()->GetScaledCapsuleRadius(),FMath::Max(1.f,P->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()-1)),Params))return false;
 FHitResult Ground;if(!GetWorld()->LineTraceSingleByChannel(Ground,Target,Target-FVector(0,0,200),ECC_Pawn,Params)||Ground.ImpactNormal.Z<P->GetCharacterMovement()->GetWalkableFloorZ())return false;
 P->GetCharacterMovement()->StopMovementImmediately();bool OK=P->TeleportTo(Target,P->GetActorRotation(),false,false);if(OK){P->GetCharacterMovement()->SetMovementMode(MOVE_Walking);if(auto* C=P->GetController()){FRotator R=C->GetControlRotation();R.Roll=0;C->SetControlRotation(R);}}return OK;
}
void AWMDirector::Respawn(){
 if(!Player())return;
 ++RespawnCount;World=CheckpointWorld;ApplyWorld();
 bool OK=SafeTeleport(Checkpoint);
 if(!OK){World=EWMWorld::Reality;ApplyWorld();OK=SafeTeleport(SpawnPoint);if(OK){Checkpoint=SpawnPoint;CheckpointWorld=EWMWorld::Reality;bCheckpointThird=false;}}
 if(OK){bool Third=false;for(auto* N:Nodes)if(IsValid(N)&&N->Kind==EWMKind::JumpZone&&N->Active(this)&&N->Contains(Player()->GetActorLocation()))Third=true;if(auto* Cloud=AWML2CloudDirector::Get(this))Third=Cloud->UsesThirdPerson();Player()->CameraMode(Third);if(State()){State()->SetWorldState(World==EWMWorld::Memory);if(Chapter==2)State()->SetState("bL2InJumpArea",Third);else if(Chapter==3)State()->SetState("L3_InJumpArea",Third);}Notify(TEXT("已返回安全点，任务与线索进度保留"),3);UE_LOG(LogTemp,Display,TEXT("WM_RESPAWN %s"),*Player()->GetActorLocation().ToString());}
 else{Notify(TEXT("安全落点不可用，请暂停并重新开始"),8);}
}
bool AWMDirector::CanCompleteLevel() const {
 if(World!=EWMWorld::Reality||!State())return false;
 const FName Completed(*FString::Printf(TEXT("bL%dCompleted"),Chapter));
 if(Has(Completed))return false;
 if(auto* Maze=Cast<AWML3MazeDirector>(AWML2CloudDirector::Get(this)))return Maze->IsExitReady();
 const bool Ready=Chapter==1?(Has("bL1BridgeObserved")&&Has("bL1ReturnedForGate")&&Has("bL1GateOpened")&&Has("bL1BoatMoved")&&Has("bL1BridgePathOpen")&&Has("bL1ReenteredMemory")&&Has("bL1ReachedFarBank")&&Has("bL1Returned")&&Has("bL1ClueCollected")):
  Chapter==2?(Has("bL2ClueCollected")&&Has("bL2Returned")&&Has("bL2DoctorFinished")):
  Chapter==3&&(Has("bL3EnteredMemory")&&Has("bL3RouteFound")&&Has("bL3JumpCompleted")&&Has("bL3ReturnedToReality"));
 return Ready;
}
void AWMDirector::FinishLevel(){
 if(!CanCompleteLevel())return;
 const FName Completed(*FString::Printf(TEXT("bL%dCompleted"),Chapter));
 if(Chapter<3&&!bStandalonePreview&&!FPackageName::DoesPackageExist(LevelMap(Chapter+1).ToString())){Notify(TEXT("下一章地图未安装，当前进度保留"),8);return;}
 if(bTesting&&Chapter==2&&!bL2CompletionTestDone&&FParse::Param(FCommandLine::Get(),TEXT("WMCoreSafety"))){bL2CompletionTestDone=true;RunL2CompletionTests();}
 if(auto* Maze=Cast<AWML3MazeDirector>(AWML2CloudDirector::Get(this))){Flag("L3_Completed");Maze->Refresh();}
 Flag(Completed);
 if(bTesting&&Chapter==1&&!bStandalonePreview&&FParse::Param(FCommandLine::Get(),TEXT("WMCoreSafety")))RunMirrorPrefabTests();
 if(bTesting)TestCheck(true,TEXT("B public completion API accepted authored conditions"));
 if(bStandalonePreview||Chapter==3){bWon=true;return;}
 State()->bSaveOnChapterArrival=true;
 UGameplayStatics::OpenLevel(this,LevelMap(Chapter+1));
}
void AWMDirector::Tick(float Dt){
 Super::Tick(Dt);auto* P=Player();if(!P)return;
 if(!bIntegrationTestDone&&FParse::Param(FCommandLine::Get(),TEXT("WMIntegrationAudit"))){bIntegrationTestDone=true;StartGame();RunLevelIntegrationTests();return;}
 UpdateMemoryLook(Dt);
 if(bNeedsRestore){bNeedsRestore=false;if(!RestoreSavedScene()){UE_LOG(LogTemp,Error,TEXT("WM_RESTORE_FAILED: scene or safe spawn changed"));if(bTesting){TestCheck(false,TEXT("B resume safe scene restore"));return;}State()->ResetRun();State()->bGameStarted=false;UGameplayStatics::OpenLevel(this,TEXT("/Game/WaterMirrorTown/Levels/L1/L1_BrokenBridge"));}return;}
 if(State()&&State()->bSaveOnChapterArrival&&!bNeedsRestore&&!bMainMenu&&!P->GetCharacterMovement()->IsFalling()){State()->RecordCheckpoint(P->GetActorTransform(),P->bThird);if(State()->SaveProgress(ProgressSlot())){State()->bSaveOnChapterArrival=false;bHasContinueSave=true;if(bTesting)TestCheck(true,TEXT("B new chapter autosave created"));}}
 if (bMainMenu)
 {
  if (auto* PC = Cast<APlayerController>(P->GetController())) UpdateTitleCamera(Dt, *PC);
 }
 if(bTesting&&!FParse::Param(FCommandLine::Get(),TEXT("WMTestUI"))&&!AWML2CloudDirector::Get(this))TestTick(Dt);
 if(bPaused||bMainMenu||bWon){P->GetCharacterMovement()->StopMovementImmediately();return;}
 if (!Modal()) TickNotifications(Dt);
 AutosaveRetry=FMath::Max(0.f,AutosaveRetry-Dt);
 if (State() && State()->bProgressDirty && !bAutomationRun && AutosaveRetry<=0 && Transition<0 && !P->GetCharacterMovement()->IsFalling()) {
  bHasContinueSave = State()->SaveProgress(ProgressSlot()) || bHasContinueSave;
  AutosaveRetry=1.f;
 }
 if(Transition>=0){
  if(!IsValid(PendingMirror)){Transition=-1;PendingMirror=nullptr;Notify(TEXT("水镜已失效，本次切换已取消"),4);return;}
  Transition+=Dt;
  if(Transition>=.6f&&!bSwitched){
   bSwitched=true;EWMWorld Old=World;World=PendingMirror->Kind==EWMKind::Return?EWMWorld::Reality:(World==EWMWorld::Reality?EWMWorld::Memory:EWMWorld::Reality);ApplyWorld();
   if(!SafeTeleport(PendingMirror->SafePoint)){World=Old;ApplyWorld();Notify(TEXT("目标落点受阻，本次切换已取消"),4);}
   else{
    if(PendingMirror->bUseDestinationRotation&&P->GetController()){FRotator R=PendingMirror->DestinationRotation;R.Roll=0;P->GetController()->SetControlRotation(R);}
    P->CameraMode(false);Checkpoint=PendingMirror->SafePoint;CheckpointWorld=World;bCheckpointThird=false;
    if(State()){State()->SetWorldState(World==EWMWorld::Memory);State()->RecordCheckpoint(P->GetActorTransform(),false,World==EWMWorld::Memory);}
    if(Chapter==1&&World==EWMWorld::Memory)Flag("bL1EnteredMemory");
    if(Chapter==1&&PendingMirror->Id=="M1"&&World==EWMWorld::Reality&&Has("bL1BridgeObserved"))Flag("bL1ReturnedForGate");
    if(Chapter==1&&PendingMirror->Id=="M1"&&World==EWMWorld::Memory&&Has("bL1BoatMoved"))Flag("bL1ReenteredMemory");
    if(PendingMirror->Id=="M2"&&World==EWMWorld::Reality)Flag("bL1Returned");
    if(Chapter==2&&World==EWMWorld::Reality&&Has("bL2ClueCollected"))Flag("bL2Returned");
    if(Chapter==3&&World==EWMWorld::Memory)Flag("bL3EnteredMemory");
    if(PendingMirror->Id=="M6"&&World==EWMWorld::Reality)Flag("bL3ReturnedToReality");
    if(auto* Cloud=AWML2CloudDirector::Get(this))Cloud->AfterMirror(PendingMirror);
   }
  }
  if(Transition>=1.2f){Transition=-1;PendingMirror=nullptr;}return;
 }
 if(MechanismTime>=0&&!Cast<AWML3MazeDirector>(AWML2CloudDirector::Get(this))){
  if(bTesting&&Chapter==2&&!bWaterMechanismTestDone&&MechanismTime>.5f){
   bWaterMechanismTestDone=true;
   auto* Mirror=Find("M3");auto* Lever=Find("GateL2");
   TestCheck(Mirror&&!Mirror->Active(this)&&!Has("bL2MirrorActive"),TEXT("L2 rising water keeps mirror disabled"));
   const float Before=MechanismTime;const int32 BeforeRevision=State()->Revision;
   UseNode(Lever);
   TestCheck(MechanismTime==Before&&State()->Revision==BeforeRevision,TEXT("L2 repeated lever does not restart water or broadcast again"));
   TestCheck(GetMechanismProgress()>0&&GetMechanismProgress()<1,TEXT("L2 visual progress follows running water mechanism"));
   auto* Snapshot=NewObject<UWMProgressSave>();
   TestCheck(CaptureSave(Snapshot)&&FMath::IsNearlyEqual(Snapshot->MechanismTime,Before),TEXT("L2 mid-animation snapshot retains mechanism time"));
  }
  MechanismTime+=Dt;float A=FMath::Clamp(MechanismTime/WaterRiseDuration,0.f,1.f);
  for(auto& Pair:InitialLocations)if(AActor* V=Pair.Key.Get()){if(V->ActorHasTag("Boat"))V->SetActorLocation(Pair.Value+FVector(0,-1700*A,0));if(V->ActorHasTag("Gate"))V->SetActorLocation(Pair.Value+FVector(0,0,300*A));if(V->ActorHasTag("WaterLevel"))V->SetActorLocation(Pair.Value+FVector(0,0,WaterRiseHeight*A));}
  if(A>=1){if(Chapter==1){Flag("bL1BoatMoved");Flag("bL1BridgePathOpen");ApplyWorld();}else if(Chapter==2){Flag("bL2MirrorActive");ApplyWorld();}else Flag("bL3Mirror1Active");MechanismTime=-1;}
 }
 if(Has("bL1GateOpened")&&Chapter==1){for(TActorIterator<AActor>I(GetWorld());I;++I){if(I->ActorHasTag("Wheel"))I->AddActorLocalRotation(FRotator(0,0,Dt*45));if(I->ActorHasTag("Flow")){I->SetActorHiddenInGame(World!=EWMWorld::Reality);}}}
 Focus=nullptr;float Best=310;bool JumpArea=false;FVector Pos=P->GetActorLocation();
 for(auto* N:Nodes){if(!IsValid(N))continue;
  const bool MirrorHint=(N->Kind==EWMKind::Mirror||N->Kind==EWMKind::Return)&&(N->WorldFilter<0||N->WorldFilter==int32(World));
  if(!N->Active(this)&&!MirrorHint)continue;
  if((uint8)N->Kind<=(uint8)EWMKind::Return){float Dist=FVector::Dist(Pos,N->GetActorLocation());FVector View=P->Camera->GetForwardVector();FVector Dir=(N->GetActorLocation()-P->Camera->GetComponentLocation()).GetSafeNormal();if(Dist<Best&&(FVector::DotProduct(View,Dir)>0.1f||Dist<155)){if(HasInteractionLineOfSight(N)){Focus=N;Best=Dist;}}continue;}
  if(Cast<AWML3Point>(N))continue;
  if(Modal()||!N->Contains(Pos))continue;
  if(N->Kind==EWMKind::JumpZone){JumpArea=true;}
  else if(N->Kind==EWMKind::Fall){Respawn();return;}
  else if(!P->GetCharacterMovement()->IsFalling()){
   if(N->Kind==EWMKind::Checkpoint){Checkpoint=N->SafePoint;CheckpointWorld=World;bCheckpointThird=true;if(State())State()->RecordCheckpoint(FTransform(P->GetActorRotation(),Checkpoint),true,World==EWMWorld::Memory);if(!Has(N->SetsFlag)){Flag(N->SetsFlag);Notify(TEXT("检查点已记录"),3);}}
   else if(N->Kind==EWMKind::FarBank||N->Kind==EWMKind::Route||N->Kind==EWMKind::FinishJump){if(!Has(N->SetsFlag))Flag(N->SetsFlag);}
   else if(N->Kind==EWMKind::Exit)TryCompleteLevel();
  }
 }
 if(!AWML2CloudDirector::Get(this)&&P->bThird!=JumpArea)P->CameraMode(JumpArea);
 if(State()){State()->SetWorldState(World==EWMWorld::Memory);if(Chapter==2&&!AWML2CloudDirector::Get(this))State()->SetState("bL2InJumpArea",JumpArea);}
 if(Pos.Z<-350)Respawn();
}

void AWMDirector::TestCheck(bool OK,const FString& Name){
 FString Line=FString::Printf(TEXT("%s | L%d | %s\n"),OK?TEXT("PASS"):TEXT("FAIL"),Chapter,*Name);
 FFileHelper::SaveStringToFile(Line,*(FPaths::ProjectSavedDir()/TEXT("WaterMirrorBuild/runtime-tests.txt")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM,&IFileManager::Get(),FILEWRITE_Append);
 UE_LOG(LogTemp,Display,TEXT("WM_TEST %s"),*Line);
 if(!OK)FPlatformMisc::RequestExitWithStatus(false,2);
}
void AWMDirector::TestTick(float Dt){
 int32 ResumeChapter=1;FParse::Value(FCommandLine::Get(),TEXT("WMResumeChapter="),ResumeChapter);
 const bool ResumePoint=Chapter==1?(Has("bL1BoatMoved")&&!Has("bL1ReenteredMemory")):Chapter==2?(Has("bL2CheckpointReached")&&!Has("bL2ClueCollected")):(Has("bL3CheckpointReached")&&!Has("bL3JumpCompleted"));
 if(FParse::Param(FCommandLine::Get(),TEXT("WMSaveResumeWrite"))&&Chapter==ResumeChapter&&ResumePoint&&!Locked()&&!Player()->GetCharacterMovement()->IsFalling()){
  TestCheck(State()->SaveProgress(ProgressSlot()),TEXT("B_RESUME_SNAPSHOT_WRITTEN"));FPlatformMisc::RequestExitWithStatus(false,0);return;
 }
 const bool bArtTitle = bMainMenu && GetWorld()->URL.HasOption(TEXT("WMTitlePreview"));
 const float MenuShotTime = bArtTitle ? 5.f : .4f;
 TestWarmup += Dt;
 if (TestWarmup < MenuShotTime + .6f)
 {
  if (bMainMenu && TestWarmup - Dt < MenuShotTime && TestWarmup >= MenuShotTime)
   FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/TEXT("WaterMirrorBuild/MainMenu.png"),true,false);
  return;
 }
 if(bWon){if(FParse::Param(FCommandLine::Get(),TEXT("WMCoreSafety"))&&!bRecoveryTestDone){bRecoveryTestDone=true;RunPublicSafetyTests();if(Chapter==1)RunMirrorPrefabTests();}if(!bFinalShot){bFinalShot=true;StepTime=0;FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/TEXT("WaterMirrorBuild/FinalScreen.png"),true,false);}if(StepTime<2){StepTime+=Dt;return;}if(bStandalonePreview){TestCheck(State()&&State()->HasState("bGateOpened")&&State()->HasState("bReachedFarBank")&&State()->HasCheckpoint&&!State()->InMemory&&State()->CurrentLevel==1,TEXT("B public API observes A route and mirror checkpoint"));TestCheck(Has("bL1Completed"),TEXT("L1_STANDALONE_COMPLETE"));}else TestCheck(Has("bL1Completed")&&Has("bL2Completed")&&Has("bL3Completed"),TEXT("MAIN_MENU_TO_END_COMPLETE"));FPlatformMisc::RequestExitWithStatus(false,0);return;}
 if (bMainMenu)
 {
  auto* P = Player();
  auto* PC = Cast<APlayerController>(P->GetController());
  TestCheck(PC && IsValid(TitleCamera) && PC->GetViewTarget() == TitleCamera &&
   FVector::Dist(TitleCamera->GetActorLocation(), TitleCameraOrigin) > 1.f,
   TEXT("Main menu renders the moving scene camera"));
  StartGame();
  TestCheck(PC && PC->GetViewTarget() == P, TEXT("Starting the game restores the player camera"));
  return;
 }
 if(Chapter==1&&!bControlProbeDone){
  auto* PC=Cast<AWMController>(Player()->GetController());if(!PC)return;
  if(ControlProbeTime==0){ControlProbeRotation=PC->GetControlRotation();ControlProbePosition=Player()->GetActorLocation();TestCheck(FMath::Abs(ControlProbeRotation.Pitch)<1,TEXT("Spawn looks horizontally, not into floor"));}
  ControlProbeTime+=Dt;
  if(ControlProbeTime<.3f){PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX,IE_Axis,8,1));PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseY,IE_Axis,4,1));return;}
  if(ControlProbeTime<.6f)return;
  FRotator Now=PC->GetControlRotation();TestCheck(FMath::Abs(FMath::FindDeltaAngleDegrees(ControlProbeRotation.Yaw,Now.Yaw))>2,TEXT("MouseX input reaches Enhanced Input and rotates yaw"));TestCheck(FMath::Abs(Now.Pitch-ControlProbeRotation.Pitch)>1,TEXT("MouseY input reaches Enhanced Input and rotates pitch"));
  TestCheck(!PC->bShowMouseCursor&&!PC->IsLookInputIgnored(),TEXT("Menu releases cursor and restores look input"));PC->SetControlRotation(ControlProbeRotation);bControlProbeDone=true;
 }
 if(TestIndex>=TestRoute.Num())return;
 auto* P=Player();if(!P)return;StepTime+=Dt;auto& S=TestRoute[TestIndex];
 if(StepTime>35){TestCheck(false,FString::Printf(TEXT("step %d timeout at %s target %s action %s"),TestIndex,*P->GetActorLocation().ToString(),*S.Position.ToString(),*S.Action));return;}
 if(Transition>=0)return;
 if(!Dialogue.IsEmpty()){if(StepTime<.35f)return;Interact();return;}
 FVector Delta=S.Position-P->GetActorLocation();FVector Flat(Delta.X,Delta.Y,0);
 if(Flat.Size()>22){
  P->GetController()->SetControlRotation(Flat.Rotation());P->AddMovementInput(Flat.GetSafeNormal(),FMath::Min(1.f,Flat.Size()/65));
  if(S.Jump&&!bJumpSent&&!P->GetCharacterMovement()->IsFalling()){P->Jump();bJumpSent=true;}
  return;
 }
 if(P->GetCharacterMovement()->IsFalling())return;
 P->GetCharacterMovement()->StopMovementImmediately();P->StopJumping();
 if(FMath::Abs(Delta.Z)>65){TestCheck(false,TEXT("Platform landing height mismatch"));return;}
 if(S.Action==TEXT("use")){auto* N=Find(S.Node);if(!N){TestCheck(false,TEXT("Missing interaction node"));return;}P->GetController()->SetControlRotation((N->GetActorLocation()-P->Camera->GetComponentLocation()).Rotation());Focus=N;Interact();if(N->Kind==EWMKind::NPC){TestCheck(!Dialogue.IsEmpty()&&!AvailableTopics().IsEmpty(),TEXT("B07 authored NPC has offline dialogue and recommended topics"));if(!AvailableTopics().IsEmpty())SelectTopic(AvailableTopics()[0].Id);TestCheck(!Dialogue.IsEmpty(),TEXT("B07 authored NPC topic can be selected"));}if(N->Kind==EWMKind::Clue)TestCheck(!EvidenceTitle.IsEmpty()&&!Dialogue.IsEmpty(),TEXT("B07 authored clue displays an evidence card"));if(Transition>=0){float Before=Transition;Interact();TestCheck(Transition==Before,TEXT("Repeated mirror input locked"));}}
 if(S.Action==TEXT("wait")&&!Has(S.ExpectedFlag))return;
 if(Chapter==2&&S.Action==TEXT("wait")&&S.ExpectedFlag=="bL2MirrorActive"){
  auto* Mirror=Find("M3");bool WaterFound=false,WaterCorrect=true;
  for(const auto& Pair:InitialLocations)if(auto* Actor=Pair.Key.Get())if(Actor->ActorHasTag("WaterLevel")){
   WaterFound=true;WaterCorrect&=Actor->GetActorLocation().Equals(Pair.Value+FVector(0,0,70),.1f)&&!Actor->GetActorEnableCollision();
  }
  TestCheck(WaterFound&&WaterCorrect&&Mirror&&Mirror->Active(this)&&GetMechanismProgress()==1,TEXT("L2 final water height unlocks mirror without adding collision"));
  const int32 BeforeRevision=State()->Revision;UseNode(Find("GateL2"));
  TestCheck(MechanismTime<0&&State()->Revision==BeforeRevision,TEXT("L2 completed lever remains single use"));
 }
 if(S.Action==TEXT("assert"))TestCheck(Has(S.ExpectedFlag),S.ExpectedFlag.ToString());
 if(S.Action==TEXT("negative_exit")){TestCheck(!TryCompleteLevel(),TEXT("B05 public completion API rejects missing conditions"));TestCheck(!Has("bL1Completed")&&!Has("bL2Completed")&&!Has("bL3Completed"),TEXT("Premature exit rejected"));}
 if(S.Action==TEXT("reject_gate")){Focus=Find("GateL1");Interact();TestCheck(!Has("bL1GateOpened"),TEXT("Gate rejected before observation or while in memory"));}
 if(S.Action==TEXT("check_reality_gate"))TestCheck(World==EWMWorld::Reality&&Has("bL1GateOpened")&&Has("bL1ReturnedForGate"),TEXT("Gate opened in reality after memory observation"));
 if(S.Action==TEXT("check_boat")){bool OK=true;for(auto& Pair:InitialLocations)if(auto* A=Pair.Key.Get())if(A->ActorHasTag("Boat"))OK&=A->GetActorLocation().Equals(Pair.Value+FVector(0,-1700,0),1.f)&&!A->GetActorEnableCollision();TestCheck(OK&&Has("bL1BoatMoved"),TEXT("Boat final position persists across world switches and repeated lever use"));}
 if(S.Action==TEXT("l1_clue_repeat")){int32 Count=State()->Clues.Num();Dialogue.Empty();Focus=Find("ClueL1");Interact();TestCheck(Has("bL1ClueCollected")&&State()->Clues.Num()==Count&&Count==1,TEXT("L1 reality clue collected exactly once"));}
 if(S.Action==TEXT("fall")){const auto Clues=State()->Clues;P->SetActorLocation(FVector(0,0,-500));Respawn();TestCheck(FVector::Dist(P->GetActorLocation(),Checkpoint)<5&&State()->Clues==Clues&&P->bThird,TEXT("B authored jump checkpoint restores third person and preserves evidence"));}
 if(S.Action==TEXT("clue_repeat")){int32 Count=State()->Clues.Num();Dialogue.Empty();Focus=Find("Clue");Interact();TestCheck(State()->Clues.Num()==Count&&Count==2&&State()->Evidence.Contains("L2.Clue"),TEXT("Clue is idempotent across chapters"));}
 if(S.Action==TEXT("use")){auto* N=Find(S.Node);if(N&&(N->Kind==EWMKind::NPC||N->Kind==EWMKind::Clue))FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/FString::Printf(TEXT("WaterMirrorBuild/B07_L%d_%s.png"),Chapter,*N->Id.ToString()),true,false);}
 if(S.Jump){TestCheck(P->bThird,TEXT("Single jump landed with third person camera"));TestCheck(P->GetMesh()->GetSkeletalMeshAsset()&&P->GetMesh()->GetAnimInstance()&&P->GetMesh()->IsVisible()&&!P->Body->IsVisible(),TEXT("B04 template character and animation active in jump area"));}
 if(S.Action==TEXT("assert")&&(S.ExpectedFlag=="bL2Returned"||S.ExpectedFlag=="bL1Returned"||S.ExpectedFlag=="bL3ReturnedToReality"))TestCheck(!P->bThird,TEXT("Return restores first person camera"));
 if(S.Jump||S.Action==TEXT("assert"))FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/FString::Printf(TEXT("WaterMirrorBuild/L%d_step%02d.png"),Chapter,TestIndex),true,false);
 TestCheck(true,FString::Printf(TEXT("physical route step %d %s"),TestIndex,*S.Action));++TestIndex;StepTime=0;bJumpSent=false;
}

namespace
{
FSlateFontInfo WMInterfaceFont(float Size)
{
 static const TSharedRef<const FCompositeFont> Family = []()
 {
  const FString Dir = FPaths::ProjectContentDir() / TEXT("Slate/Fonts");
  auto Font = MakeShared<FStandaloneCompositeFont>(NAME_None, Dir / TEXT("ShareTechMono-Regular.ttf"),
      EFontHinting::Default, EFontLoadingPolicy::LazyLoad);
  Font->FallbackTypeface.Typeface = FTypeface(NAME_None, Dir / TEXT("NotoSansCJKsc-Regular.otf"),
      EFontHinting::Default, EFontLoadingPolicy::LazyLoad);
  return StaticCastSharedRef<const FCompositeFont>(Font);
 }();
 return FSlateFontInfo(Family, Size);
}

FString WMSpeaker(const AWMNode* Node)
{
 if (!IsValid(Node)) return {};
 if (Node->Id == TEXT("Owner")) return TEXT("旅馆老板");
 if (Node->Id == TEXT("Doctor")) return TEXT("医生");
 FString Name = Node->DisplayName;
 if (Name.StartsWith(TEXT("与")) && Name.EndsWith(TEXT("交谈")))
  Name = Name.Mid(1, Name.Len() - 3).TrimStartAndEnd();
 return Name;
}

FString WMDialogueBody(const AWMDirector& Director)
{
 const FString Speaker = WMSpeaker(Director.DialogueNode);
 FString Body = Director.Dialogue;
 FString Prefix, Remainder;
 if (Body.Split(TEXT("："), &Prefix, &Remainder) || Body.Split(TEXT(":"), &Prefix, &Remainder))
 {
  Prefix.TrimStartAndEndInline();
  if ((!Speaker.IsEmpty() && Prefix == Speaker) ||
      (Speaker == TEXT("旅馆老板") && Prefix == TEXT("旅店老板")))
   Body = Remainder.TrimStartAndEnd();
 }
 return Body;
}
}

void AWMDirector::SelectTopic(FName Id)
{
 for (const auto& Topic : AvailableTopics())
 {
  if (Topic.Id != Id) continue;
  Dialogue = Topic.Text;
  if(Chapter==3&&IsValid(DialogueNode)&&DialogueNode->Id=="ArchiveMap")
   if(auto* Maze=Cast<AWML3MazeDirector>(AWML2CloudDirector::Get(this)))Dialogue=Maze->ChooseArchiveRoute(Id);
  if (auto* Progress = State(); Progress && !Dialogue.IsEmpty() && IsValid(DialogueNode))
  {
   const FString Selection = TEXT("YOU\n") + Topic.Label;
   const FString Reply = WMSpeaker(DialogueNode) + TEXT("\n") + WMDialogueBody(*this);
   auto& History = Progress->DialogueHistory;
   if (History.Num()<2 || History[History.Num()-2]!=Selection || History.Last()!=Reply)
   {
    History.Add(Selection);
    History.Add(Reply);
   State()->bProgressDirty=true;
   }
  }
  return;
 }
}

struct FWMHUDArt
{
 FSlateBrush Dialogue, Notebook, NameTag, NoteIcon, Next, Bubble, Sticky, Girl, Doctor, Paper, Back, Blue, Orange, Yellow, Grey, SaveTab, OriginalPause, OriginalOptions, HistoryGrey, HistoryWhite, HistoryName, HistoryYou;
 TArray<TStrongObjectPtr<UTexture2D>> Textures;

 void Load(FSlateBrush& Brush, const TCHAR* Module, const TCHAR* Name,
           FVector2D Size, FMargin Margin = FMargin(0))
 {
  const FString Path = FString::Printf(TEXT("/Game/UI/Textures/%s/%s.%s"), Module, Name, Name);
  if (UTexture2D* Texture = LoadObject<UTexture2D>(nullptr, *Path))
  {
   Textures.Emplace(Texture);
   Brush.SetResourceObject(Texture);
   Brush.ImageSize = Size;
   Brush.Margin = Margin;
   Brush.DrawAs = Margin == FMargin(0) ? ESlateBrushDrawType::Image : ESlateBrushDrawType::Box;
  }
 }
};

AWMDirector* AWMHUD::Director()const{for(TActorIterator<AWMDirector>I(GetWorld());I;++I)return *I;return nullptr;}
void AWMHUD::BeginPlay(){
 Super::BeginPlay();if(!GEngine||!GEngine->GameViewport)return;
 HUDArt = MakeShared<FWMHUDArt>();
 HUDArt->Load(HUDArt->Dialogue, TEXT("Dialog"), TEXT("T_UI_Dialog_Box"), FVector2D(846,167), FMargin(.026f,.1317f));
 HUDArt->Load(HUDArt->Notebook, TEXT("Common"), TEXT("T_UI_Common_NotebookPanel"), FVector2D(430,536), FMargin(.0697f,.0652f,.0929f,.0652f));
 HUDArt->Load(HUDArt->NameTag, TEXT("Dialog"), TEXT("T_UI_Dialog_NameTag"), FVector2D(450,161));
 HUDArt->Load(HUDArt->NoteIcon, TEXT("HUD"), TEXT("T_UI_HUD_NoteIcon"), FVector2D(138,100));
 HUDArt->Load(HUDArt->Next, TEXT("Dialog"), TEXT("T_UI_Dialog_NextButton"), FVector2D(294,85));
 HUDArt->Load(HUDArt->Bubble, TEXT("Dialog"), TEXT("T_UI_Dialog_BubbleEllipsis"), FVector2D(190,158));
 HUDArt->Load(HUDArt->Sticky, TEXT("Note"), TEXT("T_UI_Note_StickyNote"), FVector2D(826,766));
 HUDArt->Load(HUDArt->Girl, TEXT("Note"), TEXT("T_UI_Note_Photo_Girl"), FVector2D(285,338));
 HUDArt->Load(HUDArt->Doctor, TEXT("Note"), TEXT("T_UI_Note_Photo_PlagueDoctor"), FVector2D(304,343));
 HUDArt->Load(HUDArt->Paper, TEXT("Note"), TEXT("T_UI_Note_PaperSlip"), FVector2D(473,302));
 HUDArt->Load(HUDArt->Back, TEXT("Note"), TEXT("T_UI_Note_Arrow_Left"), FVector2D(268,143));
 HUDArt->Load(HUDArt->Blue, TEXT("Pause"), TEXT("T_UI_Pause_Card_Blue"), FVector2D(759,700));
 HUDArt->Load(HUDArt->Orange, TEXT("Pause"), TEXT("T_UI_Pause_Card_Orange"), FVector2D(718,662));
 HUDArt->Load(HUDArt->Yellow, TEXT("Pause"), TEXT("T_UI_Pause_Card_Yellow"), FVector2D(779,718));
 HUDArt->Load(HUDArt->Grey, TEXT("Pause"), TEXT("T_UI_Pause_Card_Grey"), FVector2D(779,718));
 HUDArt->Load(HUDArt->SaveTab, TEXT("Save"), TEXT("T_UI_Save_TabLabel"), FVector2D(926,201));
 HUDArt->Load(HUDArt->OriginalPause, TEXT("Pause"), TEXT("T_UI_Pause_OriginalLayout"), FVector2D(1920,1080));
 HUDArt->Load(HUDArt->OriginalOptions, TEXT("Pause"), TEXT("T_UI_Options_OriginalLayout"), FVector2D(1920,1080));
 HUDArt->Load(HUDArt->HistoryGrey, TEXT("History"), TEXT("T_UI_History_Box_Grey"), FVector2D(568,205), FMargin(.014f,.039f));
 HUDArt->Load(HUDArt->HistoryWhite, TEXT("History"), TEXT("T_UI_History_Box_White"), FVector2D(568,167), FMargin(.014f,.048f));
 HUDArt->Load(HUDArt->HistoryName, TEXT("History"), TEXT("T_UI_History_Pill_Yellow"), FVector2D(199,73), FMargin(.18f,0));
 HUDArt->Load(HUDArt->HistoryYou, TEXT("History"), TEXT("T_UI_History_Pill_Blue"), FVector2D(128,81), FMargin(.31f,0));
 if (GConfig)
  GConfig->GetFloat(TEXT("WaterMirror.UI"), TEXT("MasterVolume"), MasterVolume, GGameUserSettingsIni);
 MasterVolume = FMath::IsFinite(MasterVolume) ? FMath::Clamp(MasterVolume, 0.f, 1.f) : 1.f;
 if (auto* Audio = GetWorld()->GetAudioDeviceRaw()) Audio->SetTransientPrimaryVolume(MasterVolume);
 RootWidget=SNew(SOverlay).Visibility_Lambda([this](){return IsMemoryDialogueReview()?EVisibility::Collapsed:EVisibility::SelfHitTestInvisible;})
 +SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(24)
 [SNew(SBorder).Visibility_Lambda([this](){const auto* D=Director();return D&&!D->bMainMenu&&!D->bWon&&!D->bPaused&&!D->bJournal?EVisibility::HitTestInvisible:EVisibility::Collapsed;}).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush")).BorderBackgroundColor(FLinearColor(.02,.04,.06,.85)).Padding(14)
 [SNew(STextBlock).Font(WMInterfaceFont(18)).ColorAndOpacity(FLinearColor::White).Text_Lambda([this](){auto* D=Director();return FText::FromString(D&&!D->bMainMenu?((D->World==EWMWorld::Reality?FString(TEXT("现实  |  ")):FString(TEXT("记忆  |  ")))+D->Objective()):FString(TEXT("水镜小镇 | Blockout MVP")));})]]
 +SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(20,20,20,40)
 [SNew(STextBlock).Font(WMInterfaceFont(20)).ColorAndOpacity(FLinearColor(1,.9,.5)).Text_Lambda([this](){auto* D=Director();return FText::FromString(D&&!D->Modal()?D->Prompt()+TEXT("\nWASD · ")+CastChecked<AWMController>(GetOwningPlayerController())->KeyHint()+TEXT(" 交互 · Space 跳跃 · ")+CastChecked<AWMController>(GetOwningPlayerController())->KeyHint(true)+TEXT(" 笔记 · Esc 暂停"):TEXT(""));})]
 +SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Bottom).Padding(24)
 [SNew(SBox).WidthOverride(138).HeightOverride(100)
  .Visibility_Lambda([this](){const auto* D=Director();return D&&!D->Modal()&&HUDArt->NoteIcon.GetResourceObject()?EVisibility::HitTestInvisible:EVisibility::Collapsed;})
  [SNew(SOverlay)
   +SOverlay::Slot()[SNew(SImage).Image(&HUDArt->NoteIcon)]
   +SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(2,46,0,0)
   [SNew(SBox).WidthOverride(27).HeightOverride(25)
    [SNew(STextBlock).Text_Lambda([this](){const auto* PC=Cast<AWMController>(GetOwningPlayerController());return FText::FromString(PC?PC->KeyHint(true):TEXT("J"));}).Justification(ETextJustify::Center)
     .Font(WMInterfaceFont(17)).ColorAndOpacity(FLinearColor::White)]]]];
 BuildReferenceLayout(StaticCastSharedPtr<SOverlay>(RootWidget).ToSharedRef());
 BuildHandoffHUD(StaticCastSharedPtr<SOverlay>(RootWidget).ToSharedRef());
 GEngine->GameViewport->AddViewportWidgetContent(RootWidget.ToSharedRef(),10);
 CreateMemoryLookReview();
}
bool AWMHUD::CloseLayoutPage()
{
 if (LayoutPage == ELayoutPage::Main) return false;
 if (LayoutPage == ELayoutPage::Options && GConfig)
 {
  GConfig->SetFloat(TEXT("WaterMirror.UI"), TEXT("MasterVolume"), MasterVolume, GGameUserSettingsIni);
  GConfig->Flush(false, GGameUserSettingsIni);
 }
 LayoutPage = ELayoutPage::Main;
 return true;
}

bool AWMHUD::IsSelectingKey() const
{
 return (InteractionSelector.IsValid() && InteractionSelector->GetIsSelectingKey()) ||
        (NotebookSelector.IsValid() && NotebookSelector->GetIsSelectingKey());
}

void AWMHUD::BuildReferenceLayout(const TSharedRef<SOverlay>& Root)
{
 const auto Label = [](const TCHAR* Text, int32 Size, FLinearColor Color = FLinearColor::Black)
 {
  return SNew(STextBlock).Text(FText::FromString(Text))
      .Font(WMInterfaceFont(Size)).ColorAndOpacity(Color);
 };
 const auto Place = [](const TSharedRef<SConstraintCanvas>& LayoutCanvas, float X, float Y,
                       float W, float H, const TSharedRef<SWidget>& Widget)
 {
  LayoutCanvas->AddSlot()
   .Anchors(FAnchors(X/1920.f,Y/1080.f,(X+W)/1920.f,(Y+H)/1080.f))
   .Alignment(FVector2D::ZeroVector).Offset(FMargin(0))[Widget];
 };
 const auto Art = [](const FSlateBrush& Brush)
 {
  return SNew(SImage).Image(&Brush).Visibility(EVisibility::HitTestInvisible);
 };
 const auto Button = [&](const TCHAR* Text, TFunction<void()> Action, const FSlateBrush* Brush = nullptr)
 {
  return SNew(SButton).ButtonStyle(&FCoreStyle::Get().GetWidgetStyle<FButtonStyle>("NoBorder"))
   .ContentPadding(0).HAlign(HAlign_Fill).VAlign(VAlign_Fill)
   .OnClicked_Lambda([Action=MoveTemp(Action)](){Action();return FReply::Handled();})
   [SNew(SOverlay)
    +SOverlay::Slot()[SNew(SImage).Image(Brush).Visibility(EVisibility::HitTestInvisible)]
    +SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)[Label(Text,33)]];
 };
 const auto Screen = [&](TFunction<bool(const AWMDirector&)> Visible, bool Backdrop)
 {
  auto LayoutCanvas = SNew(SConstraintCanvas);
  LayoutCanvas->SetVisibility(TAttribute<EVisibility>::CreateLambda([this,Visible=MoveTemp(Visible)]()
   {const auto* D=Director();return D&&Visible(*D)?EVisibility::SelfHitTestInvisible:EVisibility::Collapsed;}));
  if (Backdrop)
  {
   Root->AddSlot()[LayoutCanvas];
   Place(LayoutCanvas,0,0,1920,1080,SNew(SImage).Image(FCoreStyle::Get().GetBrush("WhiteBrush"))
       .ColorAndOpacity(FLinearColor(.98f,.98f,.97f)));
  }
  else
   Root->AddSlot()[SNew(SScaleBox).Stretch(EStretch::ScaleToFit).Visibility(EVisibility::SelfHitTestInvisible)
    [SNew(SBox).Visibility(EVisibility::SelfHitTestInvisible).WidthOverride(1920).HeightOverride(1080)[LayoutCanvas]]];
  return LayoutCanvas;
 };

 Root->AddSlot()
 [SNew(SImage).Image(FCoreStyle::Get().GetBrush("WhiteBrush"))
  .Visibility_Lambda([this]()
   {const auto* D=Director();return D&&D->bMainMenu&&LayoutPage==ELayoutPage::Main?EVisibility::HitTestInvisible:EVisibility::Collapsed;})
  .ColorAndOpacity(FLinearColor(.012f,.024f,.025f,.29f))];

 auto Title = Screen([this](const AWMDirector& D)
  {return D.bMainMenu && LayoutPage==ELayoutPage::Main;},false);
 const FLinearColor Ivory(.98f,.96f,.88f);
 const FLinearColor Gold(1.f,.78f,.41f);
 FSlateFontInfo TitleKickerFont = WMInterfaceFont(34);
 TitleKickerFont.LetterSpacing = 180;
 Place(Title,140,247,620,48,SNew(STextBlock).Text(FText::FromString(TEXT("WATER MIRROR TOWN")))
  .Font(TitleKickerFont).ColorAndOpacity(Gold)
  .ShadowOffset(FVector2D(1,2)).ShadowColorAndOpacity(FLinearColor::Black));
 Place(Title,130,309,830,175,SNew(STextBlock).Text(FText::FromString(TEXT("水镜小镇")))
  .Font(WMInterfaceFont(124)).ColorAndOpacity(Ivory)
  .ShadowOffset(FVector2D(2,4)).ShadowColorAndOpacity(FLinearColor(0,0,0,.75f)));
 Place(Title,141,504,70,3,SNew(SImage).Image(FCoreStyle::Get().GetBrush("WhiteBrush"))
  .ColorAndOpacity(Gold));

 static const FButtonStyle TitleButtonStyle = FButtonStyle()
  .SetNormal(FSlateNoResource())
  .SetHovered(FSlateColorBrush(FLinearColor(.01f,.025f,.025f,.65f)))
  .SetPressed(FSlateColorBrush(FLinearColor(.01f,.025f,.025f,.85f)));
 const auto TitleButton = [&](const TCHAR* Text, TFunction<void()> Action, bool bPrimary = false)
 {
  return SNew(SButton).ButtonStyle(&TitleButtonStyle).HAlign(HAlign_Left).VAlign(VAlign_Center)
   .ContentPadding(FMargin(14,0))
   .OnClicked_Lambda([Action=MoveTemp(Action)](){Action();return FReply::Handled();})
   [SNew(STextBlock).Text(FText::FromString(Text)).Font(WMInterfaceFont(bPrimary?39:32))
    .ColorAndOpacity(bPrimary?Gold:Ivory)
    .ShadowOffset(FVector2D(1,2)).ShadowColorAndOpacity(FLinearColor::Black)];
 };
 Place(Title,127,546,280,72,TitleButton(TEXT("开始游戏"),[this](){if(auto* D=Director())D->StartGame();},true));
 auto TitleLoad = TitleButton(TEXT("继续游戏"),[this](){if(auto* D=Director())D->ContinueGame();});
 TitleLoad->SetEnabled(TAttribute<bool>::CreateLambda([this](){const auto* D=Director();return D&&D->bHasContinueSave;}));
 Place(Title,127,627,280,68,TitleLoad);
 Place(Title,127,704,280,68,TitleButton(TEXT("设置"),[this](){OpenOptions();}));
 Place(Title,127,781,280,68,TitleButton(TEXT("退出游戏"),[this](){if(auto* PC=GetOwningPlayerController())PC->ConsoleCommand(TEXT("quit"));}));
 Place(Title,141,891,680,84,SNew(STextBlock).AutoWrapText(true)
  .Font(WMInterfaceFont(26)).ColorAndOpacity(Ivory)
  .ShadowOffset(FVector2D(1,2)).ShadowColorAndOpacity(FLinearColor::Black)
  .Text_Lambda([this](){const auto* D=Director();return D?FText::FromString(D->Notice):FText::GetEmpty();}));

 auto Ending = Screen([](const AWMDirector& D){return D.bWon;},true);
 Place(Ending,410,220,1100,635,Art(HUDArt->Dialogue));
 Place(Ending,520,325,880,130,Label(TEXT("旅程完成"),82));
 Place(Ending,525,500,820,65,SNew(STextBlock).Font(WMInterfaceFont(38))
  .ColorAndOpacity(FLinearColor::Black)
  .Text_Lambda([this](){const auto* D=Director();return FText::FromString(D&&D->bStandalonePreview
    ?TEXT("L1 · 断桥与旅店"):TEXT("水镜小镇 · 三关已完成"));}));
 Place(Ending,520,650,415,95,Button(TEXT("重新开始"),[this](){if(auto* D=Director())D->Restart();},&HUDArt->Next));
 Place(Ending,975,650,415,95,Button(TEXT("退出游戏"),[this](){if(auto* PC=GetOwningPlayerController())PC->ConsoleCommand(TEXT("quit"));},&HUDArt->Next));

 auto Dialog = Screen([this](const AWMDirector& D){return LayoutPage==ELayoutPage::Main&&!D.bMainMenu&&!D.bWon&&!D.bPaused&&!D.bJournal&&!D.Dialogue.IsEmpty();},false);
 Place(Dialog,137,710,1692,334,Art(HUDArt->Dialogue));
 Place(Dialog,204,618,450,161,Art(HUDArt->NameTag));
 Place(Dialog,240,665,380,60,SNew(STextBlock)
  .Font(WMInterfaceFont(36)).ColorAndOpacity(FLinearColor::Black)
  .Text_Lambda([this](){const auto* D=Director();if(!D)return FText::GetEmpty();
   if(!D->EvidenceTitle.IsEmpty())return FText::FromString(TEXT("获得线索"));
   if(IsValid(D->DialogueNode))return FText::FromString(WMSpeaker(D->DialogueNode));
   return FText::FromString(TEXT("提示"));}));
 Place(Dialog,1285,148,190,158,SNew(SImage).Image(&HUDArt->Bubble)
  .Visibility_Lambda([this](){const auto* D=Director();return D&&IsValid(D->DialogueNode)?EVisibility::HitTestInvisible:EVisibility::Collapsed;}));
 Place(Dialog,205,790,1190,139,SNew(SScrollBox)
  +SScrollBox::Slot()[SNew(STextBlock).WrapTextAt(1140)
   .Font(WMInterfaceFont(34)).ColorAndOpacity(FLinearColor::Black)
   .Text_Lambda([this](){const auto* D=Director();return D?FText::FromString(WMDialogueBody(*D)):FText::GetEmpty();})]);
 Place(Dialog,1484,942,294,85,SNew(SOverlay)
  +SOverlay::Slot()[Button(TEXT(""),[this](){if(auto* D=Director())D->CloseDialogue();},&HUDArt->Next)]
  +SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
  [SNew(STextBlock).Visibility(EVisibility::HitTestInvisible).Font(WMInterfaceFont(33)).ColorAndOpacity(FLinearColor::Black)
   .Text_Lambda([this](){const auto* PC=Cast<AWMController>(GetOwningPlayerController());return FText::FromString(TEXT("继续 [")+(PC?PC->KeyHint():TEXT("E"))+TEXT("]"));})]);
 Place(Dialog,1484,830,294,75,Button(TEXT("历史"),[this](){OpenHistory();},&HUDArt->Next));
 static const FTextBlockStyle TopicText = FTextBlockStyle()
     .SetFont(WMInterfaceFont(28))
     .SetColorAndOpacity(FLinearColor::White);
 for(int32 Index=0;Index<3;++Index)
 {
  Place(Dialog,205+Index*415,952,395,64,SNew(SButton).TextStyle(&TopicText)
   .HAlign(HAlign_Center).VAlign(VAlign_Center)
   .Visibility_Lambda([this,Index](){const auto* D=Director();return D&&D->AvailableTopics().IsValidIndex(Index)?EVisibility::Visible:EVisibility::Collapsed;})
   .Text_Lambda([this,Index](){const auto* D=Director();const auto Topics=D?D->AvailableTopics():TArray<FWMDialogueTopic>();
    return Topics.IsValidIndex(Index)?FText::FromString(Topics[Index].Label):FText::GetEmpty();})
   .OnClicked_Lambda([this,Index](){if(auto* D=Director()){const auto Topics=D->AvailableTopics();if(Topics.IsValidIndex(Index))D->SelectTopic(Topics[Index].Id);}return FReply::Handled();}));
 }

 auto Note = Screen([this](const AWMDirector& D){return LayoutPage==ELayoutPage::Main&&D.bJournal&&!D.bPaused&&!D.bMainMenu&&!D.bWon;},true);
 Place(Note,92,36,550,210,Label(TEXT("NOTE"),128));
 Place(Note,73,443,285,338,Art(HUDArt->Girl));
 Place(Note,464,250,304,343,Art(HUDArt->Doctor));
 Place(Note,555,753,473,302,Art(HUDArt->Paper));
 Place(Note,1004,93,886,766,Art(HUDArt->Sticky));
 Place(Note,1138,100,600,80,Label(TEXT("TARGET LIST"),44));
 Place(Note,1110,215,640,480,SNew(SScrollBox)
  +SScrollBox::Slot()[SNew(STextBlock).AutoWrapText(true)
   .Font(WMInterfaceFont(32)).ColorAndOpacity(FLinearColor::Black)
   .Text_Lambda([this](){const auto* D=Director();if(!D)return FText::GetEmpty();
    const auto* State=D->State();
    return FText::FromString(D->Objective()+TEXT("\n\n")+(State&&State->Clues.Num()?FString::Join(State->Clues,TEXT("\n\n")):TEXT("尚未收集线索")));})]);
 Place(Note,33,930,268,143,Button(TEXT("返回"),[this](){if(auto* D=Director())D->Journal();},&HUDArt->Back));

 Place(Note,580,835,420,100,Button(TEXT("对话历史"),[this](){OpenHistory();}));
 auto History = Screen([this](const AWMDirector& D)
  {return LayoutPage==ELayoutPage::History&&(D.bJournal||!D.Dialogue.IsEmpty());},true);
 Place(History,92,36,550,210,Label(TEXT("NOTE"),128));
 Place(History,154,335,576,646,Art(HUDArt->Doctor));
 Place(History,1042,7,861,1073,Art(HUDArt->Notebook));
 Place(History,1000,40,880,1000,SNew(SScrollBox)
  +SScrollBox::Slot()[SAssignNew(HistoryRows,SVerticalBox)]);
 Place(History,33,930,268,143,Button(TEXT("BACK"),[this](){CloseLayoutPage();},&HUDArt->Back));

 auto Pause = Screen([this](const AWMDirector& D){return D.bPaused&&LayoutPage==ELayoutPage::Main;},true);
 // The original pause artwork already contains the lettering and overlapping cards.
 if (HUDArt->OriginalPause.GetResourceObject())
 {
  Place(Pause,0,0,1920,1080,Art(HUDArt->OriginalPause));
  Place(Pause,970,90,820,360,Button(TEXT(""),[this](){OpenOptions();}));
  Place(Pause,985,555,865,465,Button(TEXT(""),[this](){LayoutPage=ELayoutPage::Save;}));
  Place(Pause,20,493,710,177,Button(TEXT(""),[this](){if(auto* D=Director())D->ReturnToTitle();}));
  Place(Pause,160,732,810,348,Button(TEXT(""),[this](){if(auto* D=Director())D->Escape();}));
 }
 else
 {
  Place(Pause,22,78,759,700,Art(HUDArt->Blue));
  Place(Pause,340,383,718,662,Art(HUDArt->Orange));
  Place(Pause,752,239,779,718,Art(HUDArt->Yellow));
  Place(Pause,1105,187,779,718,Art(HUDArt->Grey));
  Place(Pause,80,95,630,92,Label(TEXT("PAUSE"),65));
  Place(Pause,80,220,610,130,Button(TEXT("保存 / 读取"),[this](){LayoutPage=ELayoutPage::Save;},&HUDArt->Next));
  Place(Pause,390,810,310,130,Button(TEXT("设置"),[this](){OpenOptions();},&HUDArt->Next));
  Place(Pause,777,500,290,130,Button(TEXT("返回标题"),[this](){if(auto* D=Director())D->ReturnToTitle();},&HUDArt->Next));
  Place(Pause,1230,450,500,140,Button(TEXT("继续游戏"),[this](){if(auto* D=Director())D->Escape();},&HUDArt->Next));
 }

 auto Save = Screen([this](const AWMDirector& D){return D.bPaused&&LayoutPage==ELayoutPage::Save;},true);
 Place(Save,0,0,1920,1080,SNew(SImage).Image(FCoreStyle::Get().GetBrush("WhiteBrush"))
  .ColorAndOpacity(FLinearColor(FColor(81,108,249))));
 Place(Save,108,61,650,210,Label(TEXT("SAVE"),150,FLinearColor::White));
 const auto SaveStatus=MakeShared<FString>();
 Place(Save,233,414,1133,245,Button(TEXT("保存当前进度"),[this,SaveStatus](){if(auto* D=Director())*SaveStatus=D->SaveGame()?TEXT("进度已保存"):TEXT("暂时无法保存：请站稳并等待切换结束");},&HUDArt->SaveTab));
 auto LoadButton=Button(TEXT("读取存档"),[this,SaveStatus](){if(auto* D=Director())if(!D->ContinueGame())*SaveStatus=TEXT("存档不可用或与当前地图不兼容，原存档保留");},&HUDArt->SaveTab);
 LoadButton->SetEnabled(TAttribute<bool>::CreateLambda([this](){const auto* D=Director();return D&&D->bHasContinueSave;}));
 Place(Save,650,743,1133,245,LoadButton);
 Place(Save,235,670,750,68,SNew(STextBlock).WrapTextAt(710)
  .Font(WMInterfaceFont(30)).ColorAndOpacity(FLinearColor::White)
  .Text_Lambda([SaveStatus](){return FText::FromString(*SaveStatus);}));
 Place(Save,33,930,268,143,Button(TEXT("返回"),[this](){CloseLayoutPage();},&HUDArt->Back));

 auto Options = Screen([this](const AWMDirector& D){return (D.bMainMenu||D.bPaused)&&LayoutPage==ELayoutPage::Options;},true);
 if (HUDArt->OriginalOptions.GetResourceObject())
 {
  Place(Options,0,0,1920,1080,Art(HUDArt->OriginalOptions));
  Place(Options,37,951,218,120,Button(TEXT(""),[this](){CloseLayoutPage();}));
 }
 else
 {
  Place(Options,0,0,1920,1080,SNew(SImage).Image(FCoreStyle::Get().GetBrush("WhiteBrush"))
   .ColorAndOpacity(FLinearColor(.53f,.105f,.01f)));
  Place(Options,210,150,760,110,Label(TEXT("OPTIONS"),96));
  Place(Options,330,493,360,80,Label(TEXT("VOLUME"),44));
  Place(Options,33,930,268,143,Button(TEXT("BACK"),[this](){CloseLayoutPage();},&HUDArt->Back));
 }
 Place(Options,752,518,755,48,SNew(SSlider)
  .RenderTransformPivot(FVector2D(0,.5f))
  .RenderTransform_Lambda([this]()
   {
    FVector2D Size(1920,1080);
    int32 ViewportWidth=0, ViewportHeight=0;
    if (GetOwningPlayerController()) GetOwningPlayerController()->GetViewportSize(ViewportWidth,ViewportHeight);
    if (ViewportWidth>0&&ViewportHeight>0) Size=FVector2D(ViewportWidth,ViewportHeight);
    return TOptional<FSlateRenderTransform>(FSlateRenderTransform(FQuat2D(FMath::Atan2(-260.f*Size.Y/1080.f,715.f*Size.X/1920.f))));
   })
  .SliderBarColor(FLinearColor::Transparent).SliderHandleColor(FLinearColor::Black)
  .Value_Lambda([this](){return MasterVolume;})
  .OnValueChanged_Lambda([this](float Value)
   {MasterVolume=Value;if(GetWorld())if(auto* Audio=GetWorld()->GetAudioDeviceRaw())Audio->SetTransientPrimaryVolume(Value);}));

 // 在原稿音量区下方补交互/笔记改键，所有实际输入和提示共用控制器配置。
 Place(Options,1250,800,280,55,Label(TEXT("交互 / 对话"),28));
 Place(Options,1250,875,280,55,Label(TEXT("笔记"),28));
 static const FTextBlockStyle KeySelectorText=FTextBlockStyle()
  .SetFont(WMInterfaceFont(30)).SetColorAndOpacity(FLinearColor::White);
 const auto MakeKeySelector = [this](bool Notebook)
 {
  const auto Updating=MakeShared<bool>(false);
  auto Selector=SNew(SInputKeySelector).TextStyle(&KeySelectorText)
   .AllowModifierKeys(false).AllowGamepadKeys(false)
   .KeySelectionText(FText::FromString(TEXT("请按一个键")))
   .SelectedKey_Lambda([this,Notebook](){const auto* PC=Cast<AWMController>(GetOwningPlayerController());return FInputChord(PC?(Notebook?PC->NotebookKey:PC->InteractionKey):EKeys::Invalid);})
   .OnKeySelected_Lambda([this,Notebook,Updating](const FInputChord& Chord)
   {
    if(*Updating)return;
    TGuardValue<bool> Guard(*Updating,true);
    auto* PC=Cast<AWMController>(GetOwningPlayerController());
    const bool OK=PC&&PC->RebindUIKey(Notebook?TEXT("Notebook"):TEXT("Interact"),Chord.Key);
    KeyRebindStatus=OK?TEXT("已保存；游戏中的按键提示同步更新"):TEXT("此按键已被占用，请换一个键");
    const auto Selector=Notebook?NotebookSelector:InteractionSelector;
    if(Selector.IsValid()&&PC)Selector->SetSelectedKey(FInputChord(Notebook?PC->NotebookKey:PC->InteractionKey));
   });
  if(Notebook)NotebookSelector=Selector;else InteractionSelector=Selector;
  return Selector;
 };
 Place(Options,1570,800,260,55,MakeKeySelector(false));
 Place(Options,1570,875,260,55,MakeKeySelector(true));
 Place(Options,1250,955,620,100,SNew(STextBlock).AutoWrapText(true).Font(WMInterfaceFont(23)).ColorAndOpacity(FLinearColor::Black)
  .Text_Lambda([this](){return FText::FromString(KeyRebindStatus.IsEmpty()?TEXT("点击按键修改，Esc 取消；移动与技能键保持不变"):KeyRebindStatus);}));
}

void AWMHUD::OpenOptions()
{
 const auto* D = Director();
 if (D && (D->bMainMenu || D->bPaused)) LayoutPage = ELayoutPage::Options;
}

void AWMHUD::OpenHistory()
{
 const auto* D = Director();
 if (!HistoryRows.IsValid() || !D || (!D->bJournal && D->Dialogue.IsEmpty())) return;
 const auto* Progress = D ? D->State() : nullptr;
 HistoryRows->ClearChildren();
 if (Progress && !Progress->DialogueHistory.IsEmpty())
 {
  for (const FString& Entry : Progress->DialogueHistory)
  {
   FString Speaker, Body;
   if (!Entry.Split(TEXT("\n"), &Speaker, &Body)) Body = Entry;
   const bool bPlayer = Speaker == TEXT("YOU");
   HistoryRows->AddSlot().AutoHeight().Padding(0,0,0,22)
   [SNew(SVerticalBox)
    +SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Left)
    [SNew(SBorder).BorderImage(bPlayer?&HUDArt->HistoryYou:&HUDArt->HistoryName).Padding(FMargin(18,7))
     [SNew(STextBlock).Text(FText::FromString(Speaker)).Font(WMInterfaceFont(28)).ColorAndOpacity(FLinearColor::Black)]]
    +SVerticalBox::Slot().AutoHeight().Padding(80,8,36,0)
    [SNew(SBorder).BorderImage(bPlayer?&HUDArt->HistoryWhite:&HUDArt->HistoryGrey).Padding(16)
     [SNew(STextBlock).Text(FText::FromString(Body)).WrapTextAt(690).AutoWrapText(true).Font(WMInterfaceFont(25)).ColorAndOpacity(FLinearColor::Black)]]];
  }
 }
 else
  HistoryRows->AddSlot().AutoHeight().Padding(90,65,36,0)
   [SNew(STextBlock).Text(FText::FromString(TEXT("尚无对话记录"))).Font(WMInterfaceFont(26)).ColorAndOpacity(FLinearColor::Black)];
 LayoutPage = ELayoutPage::History;
}

void AWMHUD::EndPlay(const EEndPlayReason::Type R){if(GEngine&&GEngine->GameViewport){if(RootWidget.IsValid())GEngine->GameViewport->RemoveViewportWidgetContent(RootWidget.ToSharedRef());if(MemoryLookReviewWidget.IsValid())GEngine->GameViewport->RemoveViewportWidgetContent(MemoryLookReviewWidget.ToSharedRef());}RootWidget.Reset();MemoryLookReviewWidget.Reset();Super::EndPlay(R);}
void AWMHUD::DrawHUD(){Super::DrawHUD();auto* D=Director();if(!D||!Canvas)return;
 if(D->Transition>=0){float T=D->Transition;float A=FMath::Clamp(1-FMath::Abs(T-.6f)/.3f,0.f,1.f);DrawRect(FLinearColor(.015,.08,.14,A),0,0,Canvas->SizeX,Canvas->SizeY);for(int R=0;R<4;++R){float Radius=FMath::Fmod(T*700+R*180,1000.f);for(int I=0;I<64;++I){float X=I*2*PI/64,Y=(I+1)*2*PI/64;Canvas->K2_DrawLine(FVector2D(Canvas->SizeX*.5f+FMath::Cos(X)*Radius,Canvas->SizeY*.5f+FMath::Sin(X)*Radius),FVector2D(Canvas->SizeX*.5f+FMath::Cos(Y)*Radius,Canvas->SizeY*.5f+FMath::Sin(Y)*Radius),2,FLinearColor(.3,.8,1,A*.5));}}}
}




