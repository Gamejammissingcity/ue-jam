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

class UCameraComponent; class USpringArmComponent; class UStaticMeshComponent; class UInputAction; class UInputMappingContext; class AWMDirector;
UENUM(BlueprintType) enum class EWMWorld : uint8 { Reality, Memory };
UENUM(BlueprintType) enum class EWMKind : uint8 { Mirror, Lever, NPC, Readable, Clue, Return, Checkpoint, JumpZone, Route, FinishJump, FarBank, Exit, Fall };

// B 的公共进度数据；不保存关卡 Actor，不生成或替换地图。
DECLARE_DYNAMIC_MULTICAST_DELEGATE_ThreeParams(FWMStateChanged, FName, StateName, bool, Value, int32, Revision);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FWMLevelCompleted, int32, CompletedLevel, int32, NextLevel);
UCLASS() class WATERMIRRORTOWN_API UWMProgressSave : public USaveGame {
 GENERATED_BODY()
public:
 UPROPERTY() int32 SchemaVersion=1;
 UPROPERTY() TMap<FName,bool> Flags;
 UPROPERTY() TArray<FString> Clues;
 UPROPERTY() int32 CurrentLevel=1;
 UPROPERTY() bool InMemory=false;
 UPROPERTY() bool HasCheckpoint=false;
 UPROPERTY() FTransform CheckpointTransform;
 UPROPERTY() bool CheckpointThirdPerson=false;
};

UCLASS() class WATERMIRRORTOWN_API UWMGameInstance : public UGameInstance {
 GENERATED_BODY()
public:
 UPROPERTY(BlueprintReadOnly) TMap<FName,bool> Flags;
 UPROPERTY(BlueprintReadOnly) TArray<FString> Clues;
 UPROPERTY(BlueprintReadOnly) bool bGameStarted=false;
 UFUNCTION(BlueprintPure) bool Has(FName Key) const { const bool* V=Flags.Find(Key); return V && *V; }
 UFUNCTION(BlueprintCallable) void Set(FName Key);
 UFUNCTION(BlueprintCallable) void ResetRun();
 // 统一查询兼容旧 B 接口的别名，存储仍只使用 A 工程原有的状态。
 UFUNCTION(BlueprintPure,Category="B Public") bool HasState(FName StateName) const;
 UFUNCTION(BlueprintCallable,Category="B Public") void SetState(FName StateName,bool Value);
 UFUNCTION(BlueprintCallable,Category="B Public") void RecordCheckpoint(const FTransform& Transform,bool ThirdPerson);
 UFUNCTION(BlueprintCallable,Category="B Public") bool SaveProgress(const FString& SlotName=TEXT("MissingWaterCityProgress"));
 // 只恢复数据；存在运行中的 Director 时拒绝加载，避免状态与场景不同步。
 UFUNCTION(BlueprintCallable,Category="B Public") bool LoadProgress(const FString& SlotName=TEXT("MissingWaterCityProgress"));
 UPROPERTY(BlueprintAssignable,Category="B Public") FWMStateChanged OnStateChanged;
 UPROPERTY(BlueprintAssignable,Category="B Public") FWMLevelCompleted OnLevelCompleted;
 UPROPERTY(BlueprintReadOnly,Category="B Public") int32 Revision=0;
 UPROPERTY(BlueprintReadOnly,Category="B Public") int32 CurrentLevel=1;
 UPROPERTY(BlueprintReadOnly,Category="B Public") bool InMemory=false;
 UPROPERTY(BlueprintReadOnly,Category="B Public") bool HasCheckpoint=false;
 UPROPERTY(BlueprintReadOnly,Category="B Public") FTransform CheckpointTransform;
 UPROPERTY(BlueprintReadOnly,Category="B Public") bool CheckpointThirdPerson=false;
 UPROPERTY(BlueprintReadOnly,Category="B Public") bool LastSaveSucceeded=false;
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
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Water Mirror") bool bThirdPerson=false;
 bool Active(const AWMDirector* D) const;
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
};

UCLASS() class WATERMIRRORTOWN_API AWMController : public APlayerController {
 GENERATED_BODY()
public:
 AWMController();
 virtual void OnPossess(APawn* InPawn) override;
 virtual void PlayerTick(float Delta) override;
 void RefreshInputMode();
 bool bInputModeInitialized=false;
 AWMDirector* Director() const;
};

UCLASS() class WATERMIRRORTOWN_API AWMDirector : public AActor {
 GENERATED_BODY()
public:
 AWMDirector();
 virtual void BeginPlay() override;
 virtual void Tick(float Delta) override;
 UPROPERTY(EditAnywhere,BlueprintReadOnly,Category="Water Mirror") int32 Chapter=1;
 UPROPERTY(EditAnywhere,BlueprintReadOnly,Category="Water Mirror") bool bStandalonePreview=false;
 UPROPERTY(EditAnywhere,BlueprintReadOnly,Category="Water Mirror") FVector SpawnPoint;
 UPROPERTY(EditAnywhere,Category="Water Mirror") TArray<FWMTestStep> TestRoute;
 UPROPERTY(BlueprintReadOnly) EWMWorld World=EWMWorld::Reality;
 UPROPERTY(BlueprintReadOnly) bool bMainMenu=false;
 UPROPERTY(BlueprintReadOnly) bool bPaused=false;
 UPROPERTY(BlueprintReadOnly) bool bWon=false;
 UPROPERTY(BlueprintReadOnly) FString Dialogue;
 UPROPERTY(BlueprintReadOnly) FString Notice;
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
 UFUNCTION(BlueprintCallable) void UseNode(AWMNode* Node);
 UFUNCTION(BlueprintCallable) void StartGame();
 UFUNCTION(BlueprintCallable) void Escape();
 UFUNCTION(BlueprintCallable) void Restart();
 UFUNCTION(BlueprintCallable) void Journal();
 void ApplyWorld();
 bool SafeTeleport(FVector Target);
 void Respawn();
 void FinishLevel();
 AWMNode* Find(FName Id) const;
 FVector Checkpoint;
 bool bCheckpointThird=false;
 bool bSwitched=false;
 float MechanismTime=-1;
 float NoticeTime=0;
 TMap<TWeakObjectPtr<AActor>,FVector> InitialLocations;
 bool bTesting=false;
 int32 TestIndex=0;
 float StepTime=0;
 bool bJumpSent=false;
 float TestWarmup=0;
 bool bFinalShot=false;
 float ControlProbeTime=0;
 bool bControlProbeDone=false;
 FRotator ControlProbeRotation;
 FVector ControlProbePosition;
 void TestTick(float Delta);
 void TestCheck(bool Condition,const FString& Name);
};

UCLASS() class WATERMIRRORTOWN_API AWMHUD : public AHUD {
 GENERATED_BODY()
public:
 virtual void BeginPlay() override;
 virtual void EndPlay(const EEndPlayReason::Type Reason) override;
 virtual void DrawHUD() override;
 TSharedPtr<class SWidget> RootWidget;
 AWMDirector* Director() const;
};

UCLASS() class WATERMIRRORTOWN_API AWMGameMode : public AGameModeBase {
 GENERATED_BODY()
public: AWMGameMode();
};
