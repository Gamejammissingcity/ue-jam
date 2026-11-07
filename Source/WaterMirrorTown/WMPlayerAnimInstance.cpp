#include "WMPlayerAnimInstance.h"
#include "WMGameplay.h"
#include "WML2Cloud.h"
#include "Animation/AnimInstanceProxy.h"
#include "Animation/AnimNode_SequencePlayer.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimationPoseData.h"
#include "AnimationRuntime.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "UObject/ConstructorHelpers.h"

namespace {
const TCHAR* PlayerActionNames[]={TEXT("IdlePose"),TEXT("Walk"),TEXT("Run"),TEXT("Jump"),TEXT("Attack"),TEXT("SlideStart"),TEXT("SlideLoop"),TEXT("SlideEnd")};
// 两个动画播放器交叉淡入，避免状态切换时硬切骨骼。游戏对象只在主线程读取。
struct FPlayerPose : FAnimNode_Base {
 FAnimNode_SequencePlayer_Standalone Players[2];
 UAnimSequence* Desired=nullptr;
 bool bLoop=true,bRestart=false;
 float Rate=1,Alpha=1;
 int32 Active=0;
 virtual void Initialize_AnyThread(const FAnimationInitializeContext& C) override {for(auto& P:Players)P.Initialize_AnyThread(C);}
 virtual void CacheBones_AnyThread(const FAnimationCacheBonesContext& C) override {for(auto& P:Players)P.CacheBones_AnyThread(C);}
 virtual void Update_AnyThread(const FAnimationUpdateContext& C) override {
  if(Desired&&(Players[Active].GetSequence()!=Desired||bRestart)){
   Active=1-Active;Players[Active].SetSequence(Desired);Players[Active].SetLoopAnimation(bLoop);Players[Active].SetStartPosition(0);
   Players[Active].Initialize_AnyThread(FAnimationInitializeContext(C.AnimInstanceProxy));Alpha=0;bRestart=false;
  }
  Alpha=FMath::Min(1.f,Alpha+C.GetDeltaTime()/.12f);Players[Active].SetPlayRate(Rate);
  Players[Active].Update_AnyThread(C.FractionalWeight(Alpha));
  if(Alpha<1)Players[1-Active].Update_AnyThread(C.FractionalWeight(1-Alpha));
 }
 virtual void Evaluate_AnyThread(FPoseContext& Output) override {
  if(Alpha>=1){Players[Active].Evaluate_AnyThread(Output);return;}
  FPoseContext Current(Output),Previous(Output);Players[Active].Evaluate_AnyThread(Current);Players[1-Active].Evaluate_AnyThread(Previous);
  FAnimationPoseData A(Current),B(Previous),Result(Output);FAnimationRuntime::BlendTwoPosesTogether(A,B,Alpha,Result);
 }
};
struct FPlayerProxy : FAnimInstanceProxy {
 FPlayerPose Root;int32 LastRestart=0;
 explicit FPlayerProxy(UAnimInstance* Instance):FAnimInstanceProxy(Instance){}
 virtual FAnimNode_Base* GetCustomRootNode() override{return &Root;}
 virtual void GetCustomNodes(TArray<FAnimNode_Base*>& Nodes) override {Nodes.Add(&Root);Nodes.Add(&Root.Players[0]);Nodes.Add(&Root.Players[1]);}
 virtual void PreUpdate(UAnimInstance* Instance,float Dt) override {
  FAnimInstanceProxy::PreUpdate(Instance,Dt);auto* A=CastChecked<UWMPlayerAnimInstance>(Instance);
  Root.Desired=A->Clips.IsValidIndex(A->State)?A->Clips[A->State].Get():nullptr;Root.Rate=A->Rate;
  Root.bLoop=A->State==0||A->State==1||A->State==2||A->State==6;Root.bRestart=A->Restart!=LastRestart;LastRestart=A->Restart;
 }
};
}
UWMPlayerAnimInstance::UWMPlayerAnimInstance(){
 for(const TCHAR* Name:PlayerActionNames){const FString Path=FString(TEXT("/Game/Art/Player/AN_Player_"))+Name;ConstructorHelpers::FObjectFinder<UAnimSequence> Clip(*Path);Clips.Add(Clip.Object);}
 RootMotionMode=ERootMotionMode::IgnoreRootMotion;
}
void UWMPlayerAnimInstance::PlayAttack(){AttackLeft=Clips.IsValidIndex(4)&&Clips[4]?Clips[4]->GetPlayLength():1.f;++Restart;}
void UWMPlayerAnimInstance::NativeUpdateAnimation(float Dt){
 Super::NativeUpdateAnimation(Dt);auto* P=Cast<AWMCharacter>(TryGetPawnOwner());if(!P)return;auto* M=P->GetCharacterMovement();auto* C=AWML2CloudDirector::Get(P);
 const bool Sliding=C&&(C->bGliding||C->DashLeft>0);const float Speed=P->GetVelocity().Size2D();Rate=1;
 const bool NewJump=P->JumpCurrentCount>LastJumpCount;LastJumpCount=P->JumpCurrentCount;
 if(NewJump){AttackLeft=0;SlideEndLeft=0;++Restart;}
 AttackLeft=FMath::Max(0.f,AttackLeft-Dt);
 if(Sliding){SlideTime=bWasSliding?SlideTime+Dt:0;SlideEndLeft=0;}
 else if(bWasSliding&&!NewJump)SlideEndLeft=.2f;
 else SlideEndLeft=FMath::Max(0.f,SlideEndLeft-Dt);
 bWasSliding=Sliding;
 if(AttackLeft>0)State=4;
 else if(Sliding){State=SlideTime<.18f?5:6;if(State==5&&Clips[5])Rate=Clips[5]->GetPlayLength()/.18f;}
 else if(SlideEndLeft>0){State=7;if(Clips[7])Rate=Clips[7]->GetPlayLength()/.2f;}
 else if(M->IsFalling())State=3;
 else if(Speed>450){State=2;Rate=FMath::Clamp(Speed/560.f,.8f,1.3f);}
 else if(Speed>8){State=1;Rate=FMath::Clamp(Speed/420.f,.5f,1.2f);}
 else State=0;
 Action=PlayerActionNames[State];
}
FAnimInstanceProxy* UWMPlayerAnimInstance::CreateAnimInstanceProxy(){return new FPlayerProxy(this);}
void UWMPlayerAnimInstance::DestroyAnimInstanceProxy(FAnimInstanceProxy* Proxy){delete Proxy;}
