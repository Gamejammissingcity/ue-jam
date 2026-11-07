#pragma once
#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "WMPlayerAnimInstance.generated.h"
class UAnimSequence;
/** 主角交付动画；只读取移动状态，不改变角色碰撞或技能参数。 */
UCLASS()
class WATERMIRRORTOWN_API UWMPlayerAnimInstance : public UAnimInstance {
 GENERATED_BODY()
public:
 UWMPlayerAnimInstance();
 virtual void NativeUpdateAnimation(float DeltaSeconds) override;
 virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override;
 virtual void DestroyAnimInstanceProxy(FAnimInstanceProxy* Proxy) override;
 UFUNCTION(BlueprintCallable, Category="主角|动画") void PlayAttack();
 UPROPERTY(BlueprintReadOnly, Category="主角|动画") FName Action=TEXT("IdlePose");
 UPROPERTY() TArray<TObjectPtr<UAnimSequence>> Clips;
 int32 State=0, Restart=0;
 float Rate=1;
private:
 float AttackLeft=0,SlideTime=0,SlideEndLeft=0;
 bool bWasSliding=false;
 int32 LastJumpCount=0;
};
