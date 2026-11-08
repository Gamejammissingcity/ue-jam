#pragma once
#include "CoreMinimal.h"
#include "Engine/GameInstance.h"
#include "GameFramework/SaveGame.h"
#include "GameFramework/Actor.h"
#include "GameFramework/Character.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "InputActionValue.h"
#include "WMGameplay.generated.h"

class UAudioComponent; class UCameraComponent; class USpringArmComponent; class UStaticMeshComponent; class UInputAction; class UInputMappingContext; class AWMDirector;
UENUM(BlueprintType) enum class EWMWorld : uint8 { Reality, Memory };
UENUM(BlueprintType) enum class EWMMirrorAvailability : uint8 { Locked, Available, Sealed };
UENUM(BlueprintType) enum class EWMKind : uint8 { Mirror, Lever, NPC, Readable, Clue, Return, Checkpoint, JumpZone, Route, FinishJump, FarBank, Exit, Fall };

// B 的公共进度数据；不保存关卡 Actor，不生成或替换地图。
DECLARE_DYNAMIC_MULTICAST_DELEGATE_ThreeParams(FWMStateChanged, FName, StateName, bool, Value, int32, Revision);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FWMLevelCompleted, int32, CompletedLevel, int32, NextLevel);
USTRUCT() struct FWMCloudSnapshot {
 GENERATED_BODY()
 UPROPERTY() int32 Version=0;
 UPROPERTY() float Clock=0;
 UPROPERTY() TMap<FName,float> Activated;
 UPROPERTY() TMap<FName,float> LastTouches;
 UPROPERTY() int32 Checkpoint=0;
 UPROPERTY() int32 PuzzleProgress=0;
 UPROPERTY() int32 RouteIndex=0;
 UPROPERTY() int32 DoubleCount=0;
 UPROPERTY() int32 DashCount=0;
 UPROPERTY() int32 RechargeCount=0;
 UPROPERTY() int32 SpringCount=0;
 UPROPERTY() float GlideSeconds=0;
 UPROPERTY() float RunSeconds=0;
};
USTRUCT() struct FWMMazeSnapshot {
 GENERATED_BODY()
 UPROPERTY() int32 Version=0;
 UPROPERTY() int32 Checkpoint=0;
 UPROPERTY() int32 StairA=0;
 UPROPERTY() int32 StairB=0;
 UPROPERTY() int32 RouteIndex=0;
 UPROPERTY() float Time=0;
 UPROPERTY() float MirrorCooldown=0;
 UPROPERTY() TMap<FName,float> Expiries;
};
UCLASS() class WATERMIRRORTOWN_API UWMProgressSave : public USaveGame {
 GENERATED_BODY()
public:
 UPROPERTY() int32 SchemaVersion=2;
 UPROPERTY() float PlayedSeconds=0;
 UPROPERTY() FString SavedAt;
 UPROPERTY() TMap<FName,bool> Flags;
 UPROPERTY() TArray<FString> Clues;
 UPROPERTY() TArray<FString> DialogueHistory;
 UPROPERTY() int32 CurrentLevel=1;
 UPROPERTY() bool InMemory=false;
 UPROPERTY() bool HasCheckpoint=false;
 UPROPERTY() FTransform CheckpointTransform;
 UPROPERTY() bool CheckpointThirdPerson=false;
 UPROPERTY() bool CheckpointInMemory=false;
 UPROPERTY() FWMCloudSnapshot Cloud;
 UPROPERTY() FWMMazeSnapshot Maze;
 UPROPERTY() TMap<FName,FString> Evidence;
 UPROPERTY() bool HasSceneSnapshot=false;
 // Optional in schema 2: older saves use their chapter's formal map.
 UPROPERTY() FName SceneMap;
 UPROPERTY() FTransform PlayerTransform;
 UPROPERTY() FRotator ViewRotation;
 UPROPERTY() TMap<FName,FTransform> MechanismTransforms;
 UPROPERTY() float MechanismTime=-1;
 UPROPERTY() int32 ValidationRouteIndex=0;
};

UCLASS() class WATERMIRRORTOWN_API UWMGameInstance : public UGameInstance {
 GENERATED_BODY()
public:
 UPROPERTY(BlueprintReadOnly) TMap<FName,bool> Flags;
 UPROPERTY(BlueprintReadOnly) TArray<FString> Clues;
 TArray<FString> DialogueHistory;
 UPROPERTY(BlueprintReadOnly) bool bGameStarted=false;
 float PlayedSeconds=0;
 int32 ActiveSaveSlot=1;
 UFUNCTION(BlueprintPure) bool Has(FName Key) const { const bool* V=Flags.Find(Key); return V && *V; }
 UFUNCTION(BlueprintCallable) void Set(FName Key);
 UFUNCTION(BlueprintCallable) void ResetRun();
 // 统一查询兼容旧 B 接口的别名，存储仍只使用 A 工程原有的状态。
 UFUNCTION(BlueprintPure,Category="B Public") bool HasState(FName StateName) const;
 UFUNCTION(BlueprintCallable,Category="B Public") void SetState(FName StateName,bool Value);
 UFUNCTION(BlueprintCallable,Category="B Public") void RecordCheckpoint(const FTransform& Transform,bool ThirdPerson,bool InMemoryWorld=false);
 UFUNCTION(BlueprintCallable,Category="B Public") bool SaveProgress(const FString& SlotName=TEXT("MissingWaterCityProgress"));
 // 数据接口不直接改变活动场景；续玩通过 Director 的 ContinueGame 重新加载并恢复。
 UFUNCTION(BlueprintCallable,Category="B Public") bool LoadProgress(const FString& SlotName=TEXT("MissingWaterCityProgress"));
 UFUNCTION(BlueprintCallable,Category="B Public") void SetWorldState(bool InMemoryWorld);
 UFUNCTION(BlueprintCallable,Category="B Public") bool AddEvidence(FName Id,const FString& Text);
 void ApplySave(const UWMProgressSave* Save);
 UPROPERTY(BlueprintReadOnly,Category="B Public") TMap<FName,FString> Evidence;
 UPROPERTY() UWMProgressSave* PendingRestore=nullptr;
 bool bResumeCommandHandled=false;
 bool bSaveOnChapterArrival=false;
 UPROPERTY(BlueprintAssignable,Category="B Public") FWMStateChanged OnStateChanged;
 UPROPERTY(BlueprintAssignable,Category="B Public") FWMLevelCompleted OnLevelCompleted;
 UPROPERTY(BlueprintReadOnly,Category="B Public") int32 Revision=0;
 UPROPERTY(BlueprintReadOnly,Category="B Public") int32 CurrentLevel=1;
 UPROPERTY(BlueprintReadOnly,Category="B Public") bool InMemory=false;
 UPROPERTY(BlueprintReadOnly,Category="B Public") bool HasCheckpoint=false;
 UPROPERTY(BlueprintReadOnly,Category="B Public") FTransform CheckpointTransform;
 UPROPERTY(BlueprintReadOnly,Category="B Public") bool CheckpointThirdPerson=false;
 UPROPERTY(BlueprintReadOnly,Category="B Public") bool CheckpointInMemory=false;
 UPROPERTY(BlueprintReadOnly,Category="B Public") bool LastSaveSucceeded=false;
 bool bProgressDirty=false;
};

USTRUCT(BlueprintType) struct FWMDialogueTopic {
 GENERATED_BODY()
 UPROPERTY(EditAnywhere,BlueprintReadWrite) FName Id;
 UPROPERTY(EditAnywhere,BlueprintReadWrite) FString Label;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,meta=(MultiLine=true)) FString Text;
 UPROPERTY(EditAnywhere,BlueprintReadWrite) FName RequiredFlag;
};

/** One reusable configured interaction/trigger. Extent is in world centimetres. */
UCLASS() class WATERMIRRORTOWN_API AWMNode : public AActor {
 GENERATED_BODY()
public:
 AWMNode();
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Water Mirror") EWMKind Kind=EWMKind::Readable;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Water Mirror") FName Id;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Water Mirror") FString DisplayName;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Water Mirror",meta=(MultiLine=true)) FString Text;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Water Mirror") int32 WorldFilter=-1;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Water Mirror") FVector Extent=FVector(140,140,140);
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Water Mirror") FVector SafePoint;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Water Mirror") FName RequiresFlag;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Water Mirror") FName SetsFlag;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Water Mirror") bool bEnabled=true;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Water Mirror") bool bThirdPerson=false;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Water Mirror") TArray<FWMDialogueTopic> Topics;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Water Mirror") bool bUseDestinationRotation=false;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Water Mirror") FRotator DestinationRotation;
 UFUNCTION(BlueprintPure,Category="Water Mirror") bool Active(const AWMDirector* D) const;
 UFUNCTION(BlueprintPure,Category="Water Mirror") EWMMirrorAvailability MirrorAvailability(const AWMDirector* D) const;
 bool Contains(FVector P) const;
};

USTRUCT() struct FWMTestStep {
 GENERATED_BODY()
 UPROPERTY(EditAnywhere) FVector Position=FVector::ZeroVector;
 UPROPERTY(EditAnywhere) FString Action;
 UPROPERTY(EditAnywhere) FName Node;
 UPROPERTY(EditAnywhere) FName ExpectedFlag;
 UPROPERTY(EditAnywhere) bool Jump=false;
};

UCLASS() class WATERMIRRORTOWN_API AWMCharacter : public ACharacter {
 GENERATED_BODY()
public:
 AWMCharacter();
 virtual void BeginPlay() override;
 virtual void SetupPlayerInputComponent(UInputComponent* Input) override;
 UPROPERTY(VisibleAnywhere) UCameraComponent* Camera;
 UPROPERTY(VisibleAnywhere) USpringArmComponent* Arm;
 UPROPERTY(VisibleAnywhere) UStaticMeshComponent* Body;
 UPROPERTY() UInputMappingContext* Mapping;
 UPROPERTY() UInputAction* ForwardAction;
 UPROPERTY() UInputAction* BackAction;
 UPROPERTY() UInputAction* LeftAction;
 UPROPERTY() UInputAction* RightAction;
 UPROPERTY() UInputAction* LookYawAction;
 UPROPERTY() UInputAction* LookPitchAction;
 void LookYaw(const FInputActionValue& Value);
 void LookPitch(const FInputActionValue& Value);
 bool bThird=false;
 void MoveForward(); void MoveBack(); void MoveLeft(); void MoveRight();
 void Move(float Forward,float Right);
 void CameraMode(bool Third);
 UFUNCTION(BlueprintCallable,Category="主角|动画") void PlayPulseAnimation();
};

UCLASS(Config=Game) class WATERMIRRORTOWN_API AWMController : public APlayerController {
 GENERATED_BODY()
public:
 AWMController();
 virtual void OnPossess(APawn* InPawn) override;
 virtual void PlayerTick(float Delta) override;
 void RefreshInputMode();
 UPROPERTY(Config,BlueprintReadOnly,Category="Input") FKey InteractionKey=EKeys::E;
 UPROPERTY(Config,BlueprintReadOnly,Category="Input") FKey NotebookKey=EKeys::J;
 UFUNCTION(BlueprintCallable,Category="Input") bool RebindUIKey(FName Action,FKey Key);
 FString KeyHint(bool Notebook=false) const;
 bool bInputModeInitialized=false;
 AWMDirector* Director() const;
};

UCLASS() class WATERMIRRORTOWN_API AWMDirector : public AActor {
 GENERATED_BODY()
public:
 AWMDirector();
 virtual void BeginPlay() override;
 virtual void Tick(float Delta) override;
 virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
 UPROPERTY(EditAnywhere,BlueprintReadOnly,Category="Water Mirror") int32 Chapter=1;
 UPROPERTY(EditAnywhere,BlueprintReadOnly,Category="Water Mirror") bool bStandalonePreview=false;
 // Opt-in visual test; existing chapter maps retain their original world lighting.
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Water Mirror|Visual") bool bUseMemoryLook=false;
 UPROPERTY(BlueprintReadOnly,Category="Water Mirror|Visual") float MemoryLookBlend=0;
 UPROPERTY(EditAnywhere,BlueprintReadOnly,Category="Water Mirror") FVector SpawnPoint;
 UPROPERTY(EditAnywhere,Category="Water Mirror") TArray<FWMTestStep> TestRoute;
 UPROPERTY(BlueprintReadOnly) EWMWorld World=EWMWorld::Reality;
 UPROPERTY(BlueprintReadOnly) bool bMainMenu=false;
 UPROPERTY(BlueprintReadOnly) bool bPaused=false;
 UPROPERTY(BlueprintReadOnly) bool bWon=false;
 UPROPERTY(BlueprintReadOnly) FString Dialogue;
 UPROPERTY(BlueprintReadOnly) FString EvidenceTitle;
 UPROPERTY(BlueprintReadOnly) FString Notice;
 UFUNCTION(BlueprintCallable,Category="UI") void Notify(const FString& Message,float Duration=4.f);
 void TickNotifications(float DeltaSeconds);
 TArray<TPair<FString,float>> PendingNotices;
 UPROPERTY(BlueprintReadOnly) bool bJournal=false;
 UPROPERTY(BlueprintReadOnly) float Transition=-1;
 UPROPERTY(BlueprintReadOnly) AWMNode* Focus=nullptr;
 UPROPERTY() TArray<AWMNode*> Nodes;
 UPROPERTY() AWMNode* PendingMirror=nullptr;
 UWMGameInstance* State() const;
 AWMCharacter* Player() const;
 bool Has(FName Flag) const;
 void Flag(FName Name);
 bool Modal() const;
 bool Locked() const;
 FString Objective() const;
 FString Prompt() const;
 UFUNCTION(BlueprintCallable) void Interact();
 UFUNCTION(BlueprintCallable,Category="B Public") void CloseDialogue(bool Confirmed=true);
 UFUNCTION(BlueprintCallable) void UseNode(AWMNode* Node);
 bool HasInteractionLineOfSight(const AWMNode* Node) const;
 void RunLevelIntegrationTests();
 bool bIntegrationTestDone=false;
 UFUNCTION(BlueprintCallable) void StartGame();
 UFUNCTION(BlueprintCallable) void Escape();
 UFUNCTION(BlueprintCallable) void Restart();
 void ReturnToTitle();
 UFUNCTION(BlueprintCallable) void Journal();
 UFUNCTION(BlueprintCallable,Category="B Public") bool SaveGame();
 UFUNCTION(BlueprintCallable,Category="B Public") bool ContinueGame();
 UFUNCTION(BlueprintCallable,Category="B Public") bool TryCompleteLevel();
 // 供出口外观查询；不写状态、不切关，和实际通关共用条件。
 UFUNCTION(BlueprintPure,Category="B Public") bool CanCompleteLevel() const;
 void UpdateL1BridgeProgress();
 // 同一机关时间轴的归一化进度，供水面/镜面表现查询，不另维护动画时钟。
 UFUNCTION(BlueprintPure,Category="B Public") float GetMechanismProgress() const;
 static constexpr float WaterRiseDuration=3.f;
 static constexpr float WaterRiseHeight=70.f;
 UFUNCTION(BlueprintPure,Category="B Public") static FName LevelMap(int32 Level);
 UFUNCTION(BlueprintPure,Category="B Public") TArray<FWMDialogueTopic> AvailableTopics() const;
 UFUNCTION(BlueprintCallable,Category="B Public") void SelectTopic(FName Id);
 bool CaptureSave(UWMProgressSave* Save) const;
 bool RestoreSavedScene();
 FString ProgressSlot() const;
 FName CurrentSceneMap() const;
 static FName ResolveSceneMap(int32 Level,FName SavedMap=NAME_None);
 static FName ResolveRestartMap(int32 Level,FName CurrentMap);
 UPROPERTY() AWMNode* DialogueNode=nullptr;
 bool bPendingDoctorCompletion=false;
 UPROPERTY(Transient) TObjectPtr<UAudioComponent> LevelMusic;
 static const TCHAR* ResolveMusicAsset(int32 Level, bool MainMenu, bool Ending);
 void StartLevelMusic();
 void PlayMirrorWaterDrop(FName MirrorId);
 float ChapterTravelTimeRemaining=0.f;
 bool bNeedsRestore=false;
 bool bHasContinueSave=false;
 bool bRecoveryTestDone=false;
 bool bWaterMechanismTestDone=false;
 bool bL2CompletionTestDone=false;
 void UpdateTitleCamera(float DeltaSeconds, APlayerController& Controller);
 void RestoreTitleSkyNotifications();
 UPROPERTY(Transient) TObjectPtr<class ACameraActor> TitleCamera;
 float TitleCameraTime=0.f;
 TOptional<int32> PreviousTitleSkyNotifications;
 void ApplyWorld();
 void UpdateMemoryLook(float DeltaSeconds,bool Snap=false);
 bool bMemoryLookInitialized=false;
 bool SafeTeleport(FVector Target);
 void Respawn();
 void FinishLevel();
 AWMNode* Find(FName Id) const;
 FVector Checkpoint;
 EWMWorld CheckpointWorld=EWMWorld::Reality;
 bool bCheckpointThird=false;
 bool bSwitched=false;
 float MechanismTime=-1;
 float NoticeTime=0;
 float AutosaveRetry=0;
 FVector WaterLevelOffset(float Progress) const { return FVector(0,0,(Chapter==2 ? 100.f : WaterRiseHeight)*Progress); }
 TMap<TWeakObjectPtr<AActor>,FVector> InitialLocations;
 bool bTesting=false;
 bool bAutomationRun=false;
 int32 TestIndex=0;
 float StepTime=0;
 bool bJumpSent=false;
 float TestWarmup=0;
 bool bFinalShot=false;
 float TestAimTime=0;
 int32 RespawnCount=0;
 int32 TestFallStart=-1;
 float ControlProbeTime=0;
 bool bControlProbeDone=false;
 FRotator ControlProbeRotation;
 FVector ControlProbePosition;
 void TestTick(float Delta);
 void RunPublicSafetyTests();
 void RunL2CompletionTests();
 void RunMirrorPrefabTests();
 void TestCheck(bool Condition,const FString& Name);
};

UCLASS() class WATERMIRRORTOWN_API AWMHUD : public AHUD {
 GENERATED_BODY()
public:
 virtual void BeginPlay() override;
 virtual void EndPlay(const EEndPlayReason::Type Reason) override;
 virtual void DrawHUD() override;
 TSharedPtr<class SWidget> RootWidget;
 TSharedPtr<struct FWMHUDArt> HUDArt;
 void BuildRuntimeUI();
 UFUNCTION(BlueprintCallable,Category="UI") void SetUILanguage(const FString& Language);
 UFUNCTION(BlueprintPure,Category="UI") FString GetUILanguage() const;
 bool bRebuildLanguageUI=false;
 void BuildDeliveryUI(const TSharedRef<class SOverlay>& Root);
 TFunction<bool(FKey)> DeliveryInput;
 bool bDeliveryLoadMode=false;
 UFUNCTION(BlueprintCallable,Category="UI") bool NavigateDeliveryUI(FKey Key) {return DeliveryInput?DeliveryInput(Key):false;}
 void BuildArchiveUI(const TSharedRef<class SOverlay>& Root);
 UFUNCTION(BlueprintPure) bool IsArchiveUIOpen() const;
 UFUNCTION(BlueprintCallable) void SelectArchiveRoute(int32 Index);
 UFUNCTION(BlueprintCallable) void ConfirmArchiveRoute();
 int32 ArchiveRoute=0;
 int32 ArchiveAttempt=-1;
 bool ArchiveShowRange=true, ArchiveShowLinks=true;
 void BuildHandoffHUD(const TSharedRef<class SOverlay>& Root);
 FString KeyRebindStatus;
 UFUNCTION(BlueprintCallable,Category="UI") bool CloseLayoutPage();
 bool IsSelectingKey() const;
 TSharedPtr<class SInputKeySelector> InteractionSelector;
 TSharedPtr<class SInputKeySelector> NotebookSelector;
 UFUNCTION() void OpenHistory();
 UFUNCTION() void OpenOptions();
 enum class ELayoutPage { Main, Save, Options, History, People };
 ELayoutPage LayoutPage = ELayoutPage::Main;
 float MasterVolume = 1.f;
 TSharedPtr<class SWidget> MemoryLookReviewWidget;
 bool IsMemoryDialogueReview() const;
 void CreateMemoryLookReview();
 AWMDirector* Director() const;
};

UCLASS() class WATERMIRRORTOWN_API AWMGameMode : public AGameModeBase {
 GENERATED_BODY()
public: AWMGameMode();
};
