#pragma once
#include "CoreMinimal.h"
#include "WML2Cloud.h"
#include "WML3Maze.generated.h"

UCLASS() class WATERMIRRORTOWN_API AWML3Point : public AWMNode {
 GENERATED_BODY()
public:
 UPROPERTY(EditAnywhere,Category="L3") int32 DestinationWorld=1;
 UPROPERTY(EditAnywhere,Category="L3") float ArrivalYaw=0;
 UPROPERTY(EditAnywhere,Category="L3") int32 CPIndex=0;
 UPROPERTY(EditAnywhere,Category="L3") bool bArrivalThird=false;
};

UCLASS() class WATERMIRRORTOWN_API AWML3Block : public AActor {
 GENERATED_BODY()
public:
 AWML3Block();
 UPROPERTY(VisibleAnywhere) UStaticMeshComponent* Mesh;
 UPROPERTY(EditAnywhere,Category="L3") FName Id;
 UPROPERTY(EditAnywhere,Category="L3") int32 WorldFilter=1;
 UPROPERTY(EditAnywhere,Category="L3") FName RequiresFlag;
 UPROPERTY(EditAnywhere,Category="L3") int32 StairGroup=0;
 UPROPERTY(EditAnywhere,Category="L3") int32 Orientation=0;
 UPROPERTY(EditAnywhere,Category="L3") bool bTarget=false;
 UPROPERTY(EditAnywhere,Category="L3") bool bTimed=false;
 UPROPERTY(EditAnywhere,Category="L3") float Lifetime=6;
 UPROPERTY(EditAnywhere,Category="L3") FVector RecoveryPoint;
 float Expiry=-1;
 bool bEnabled=false;
 float LastPresentationHit=-100;
 void SetPresentationState(float State,float Progress,const FLinearColor& Color);
 UPROPERTY(Transient) TObjectPtr<class UMaterialInstanceDynamic> StateMaterial;
};

/** L3 uses the existing two worlds. Cloud is a spatial region in Memory. */
UCLASS() class WATERMIRRORTOWN_API AWML3MazeDirector : public AWML2CloudDirector {
 GENERATED_BODY()
public:
 AWML3MazeDirector();
 virtual void BeginPlay() override;
 virtual void Tick(float Dt) override;
 virtual void Pulse() override;
 virtual void Input(float Dt) override;
 virtual bool Interact(AWMNode* Node) override;
 virtual FString Objective() const override;
 FString ChooseArchiveRoute(FName Choice);
 virtual float GetCloudTimerSeconds() const override;
 virtual float GetCloudTimerFraction() const override;
 virtual void Set(FName Flag) override;
 virtual void RefreshPieces() override;
 UPROPERTY(EditAnywhere,Category="L3|Route") FVector StairASafe=FVector(32000,8000,1890);
 UPROPERTY(EditAnywhere,Category="L3|Route") FVector StairBSafe=FVector(35000,8000,2490);
 UPROPERTY(EditAnywhere,Category="L3|Route") float CloudStartX=27000;
 UPROPERTY(BlueprintReadOnly,Category="L3|State") int32 SealCount=0;
 UPROPERTY(BlueprintReadOnly,Category="L3|State") int32 StairAOrientation=0;
 UPROPERTY(BlueprintReadOnly,Category="L3|State") int32 StairBOrientation=0;
 UPROPERTY(BlueprintReadOnly,Category="L3|State") int32 CPIndex=0;
 UPROPERTY() TArray<AWML3Block*> Blocks;
 UPROPERTY() TArray<AWML3Point*> Points;
 UPROPERTY(Transient) TArray<TObjectPtr<class UNiagaraComponent>> SealLinks;
 void UpdateSealLinks();
 bool SealLinksMatchState() const;
 UFUNCTION(BlueprintCallable,Category="L3|Validation") bool ValidateSealRendering();
 UFUNCTION(BlueprintCallable,Category="L3|Editor") static bool BuildSealEffectAsset();
 AWML3Block* Block(FName Id) const;
 UFUNCTION(BlueprintCallable,Category="L3|State") void Refresh();
 void UpdateBlockPresentation(AWML3Block& Block);
 bool Transfer(AWML3Point* Point);
 UFUNCTION(BlueprintCallable,Category="L3|Mechanisms") bool StartFountain();
 UFUNCTION(BlueprintPure,Category="L3|Mechanisms") float GetFountainProgress() const;
 UFUNCTION(BlueprintPure,Category="L3|State") bool CanEnterExit() const;
 static const TArray<FName>& ExitRequirements();
 void AdvanceFountain(float Dt);
 void ApplyFountainVisual();
 void MechanismAudit();
 void TargetVisualAudit();
 UPROPERTY(EditAnywhere,Category="L3|Lighting",meta=(ClampMin="1000",ClampMax="12000")) float RealitySunTemperature=4800.f;
 UPROPERTY(EditAnywhere,Category="L3|Lighting",meta=(ClampMin="1000",ClampMax="12000")) float MemorySunTemperature=5200.f;
 UPROPERTY(EditAnywhere,Category="L3|Lighting",meta=(ClampMin="0",ClampMax="4")) float RealitySkyIntensity=1.5f;
 UPROPERTY(EditAnywhere,Category="L3|Lighting",meta=(ClampMin="0",ClampMax="4")) float MemorySkyIntensity=1.f;
 void ApplyLightingLook();

 FVector FountainHighPoint=FVector::ZeroVector;
 UFUNCTION(BlueprintCallable,Category="L3|Mechanisms") bool ToggleStair(int32 Group);
 UFUNCTION(BlueprintPure,Category="L3|State") bool IsExitReady() const;
 UFUNCTION(BlueprintPure,Category="L3|State") bool IsMirrorAvailable(FName Id) const;
 virtual bool CaptureSave(UWMProgressSave* Save) const override;
 virtual bool RestoreSave(const UWMProgressSave* Save) override;
 virtual bool UsesThirdPerson() const override;
 virtual int32 MaximumCheckpoint() const override {return 8;}
 void HitTarget(AWML3Block* Target);
 void SaveCheckpoint(AWML3Point* Point);
 UFUNCTION() void ObserveCompletion(int32 CompletedLevel,int32 NextLevel);
 int32 CompletionNotifications=0;
 int32 CompletionNext=-1;
 void MazeTest(float Dt);
 void Verify(bool OK,const FString& Name);
 void SafetyAudit();
 bool bMazeTest=false,bAudit=false,bMazeFailed=false,bMazeReady=false;
 float MirrorCooldown=0,MazeTime=0,MazeStepTime=0,MazeAirTime=0;
 int32 MazeStep=0,MazePhase=0,MazeRespawns=0;
 bool bJump1=false,bJump2=false,bDashSent=false;
 TMap<FName,bool> PreFallFlags;
 EWMWorld PreFallWorld=EWMWorld::Reality;
};
