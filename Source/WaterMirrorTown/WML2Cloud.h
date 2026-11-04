#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WMGameplay.h"
#include "WML2Cloud.generated.h"

UENUM(BlueprintType) enum class EL2CloudKind:uint8 { Platform,Timed,Recharge,Spring,Target,Checkpoint,Barrier,Decoration };

UCLASS() class WATERMIRRORTOWN_API AWML2CloudPiece:public AActor {
 GENERATED_BODY()
public:
 AWML2CloudPiece();
 UPROPERTY(VisibleAnywhere,BlueprintReadOnly) UStaticMeshComponent* Mesh;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="L2") EL2CloudKind Kind=EL2CloudKind::Platform;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="L2") FName Id;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="L2") FName RequiresFlag;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="L2") FName SetsFlag;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="L2") int32 WorldFilter=1;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="L2") int32 Index=0;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="L2") FVector Size=FVector(500,500,60);
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="L2") float Duration=12;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="L2") float Delay=0;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="L2") FVector Motion=FVector(0,160,0);
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="L2") float Period=4;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="L2") float Boost=1100;
 FVector Origin;
 float LastTouch=-100;
 bool bEnabled=false;
 void SetPresentationState(float State,float Progress,const FLinearColor& Color);
 UPROPERTY(Transient) TObjectPtr<class UMaterialInstanceDynamic> StateMaterial;
};

USTRUCT() struct FL2CloudTestStep {
 GENERATED_BODY()
 UPROPERTY(EditAnywhere) FVector Position=FVector::ZeroVector;
 UPROPERTY(EditAnywhere) FString Action;
 UPROPERTY(EditAnywhere) FName Target;
 UPROPERTY(EditAnywhere) float SecondJump=.34f;
 UPROPERTY(EditAnywhere) float DashAt=.65f;
};

/** L2-only movement and modular mechanism coordinator. No actors of this type in L1/L3. */
UCLASS() class WATERMIRRORTOWN_API AWML2CloudDirector:public AActor {
 GENERATED_BODY()
public:
 AWML2CloudDirector();
 virtual void BeginPlay() override;
 virtual void Tick(float Dt) override;
 static AWML2CloudDirector* Get(const UObject* Context);
 UPROPERTY(EditAnywhere,Category="L2|Abilities") float WalkSpeed=560;
 UPROPERTY(EditAnywhere,Category="L2|Abilities") float GlideCapacity=1.1f;
 UPROPERTY(EditAnywhere,Category="L2|Abilities") float GlideFallSpeed=100;
 UPROPERTY(EditAnywhere,Category="L2|Abilities") float DashSpeed=1700;
 UPROPERTY(EditAnywhere,Category="L2|Abilities") float DashDuration=.32f;
 UPROPERTY(EditAnywhere,Category="L2|Abilities") float PulseRange=1300;
 UPROPERTY(EditAnywhere,Category="L2|Test") TArray<FL2CloudTestStep> Route;
 UPROPERTY(BlueprintReadOnly) float GlideEnergy=1.1f;
 UPROPERTY(BlueprintReadOnly) bool bDashReady=true;
 UPROPERTY(BlueprintReadOnly) bool bGliding=false;
 UPROPERTY(BlueprintReadOnly) int32 CurrentCP=0;
 UPROPERTY() AWMDirector* Quest;
 UPROPERTY() TArray<AWML2CloudPiece*> Pieces;
 virtual void Input(float Dt);
 void JumpPressed();
 void Dash();
 virtual void Pulse();
 void ResetAbilities();
 virtual bool Interact(AWMNode* Node);
 void AfterMirror(AWMNode* Node);
 virtual FString Objective() const;
 FString AbilityText() const;
 UFUNCTION(BlueprintPure,Category="L2|UI") virtual float GetCloudTimerSeconds() const;
 UFUNCTION(BlueprintPure,Category="L2|UI") virtual float GetCloudTimerFraction() const;
 void UpdatePiecePresentation(AWML2CloudPiece& Piece);
 FString DoctorDialogue() const;
 virtual bool CaptureSave(UWMProgressSave* Save) const;
 virtual bool RestoreSave(const UWMProgressSave* Save);
 virtual void RefreshPieces();
 void TestTick(float Dt);
 void Check(bool OK,const FString& Text);
 AWML2CloudPiece* Find(FName Id) const;
 bool Has(FName Flag) const;
 virtual void Set(FName Flag);
 virtual int32 MaximumCheckpoint() const {return 6;}
 virtual bool UsesThirdPerson() const;
 bool bMovementOnly=false;
 float Clock=0,DashLeft=0,JumpHeldTime=0,PulseCooldown=0,SpringUntil=0;
 FVector DashDirection;
 TMap<FName,float> Activated;
 bool bHoldGlide=false,bInitialised=false,bTest=false,bTestFailed=false;
 int32 LastRespawn=0,PuzzleProgress=0,RechargeCount=0,DashCount=0,DoubleCount=0,SpringCount=0;
 float GlideSeconds=0,RunSeconds=0;
 int32 TestIndex=0,TestPhase=0,TestRespawnStart=0;
 float TestTime=0,AirTime=0;
 bool TestJump1=false,TestJump2=false,TestDash=false;
 EWMWorld LastWorld=EWMWorld::Reality;
};
