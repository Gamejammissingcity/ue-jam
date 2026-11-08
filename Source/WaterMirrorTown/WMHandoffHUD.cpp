#include "WMLocalization.h"
#include "WMGameplay.h"
#include "WML2Cloud.h"
#include "Engine/Texture2D.h"
#include "EngineUtils.h"
#include "Fonts/CompositeFont.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/Paths.h"
#include "Styling/CoreStyle.h"
#include "UObject/StrongObjectPtr.h"
#include "Widgets/SCompoundWidget.h"
#include "Widgets/SOverlay.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Notifications/SProgressBar.h"
#include "Widgets/Text/STextBlock.h"

namespace
{
FSlateFontInfo HandoffFont(float Size){return WMLocalizedFont(Size);}

/** 只展示任务和技能的现有状态，不在界面另建倒计时或改动玩法。 */
class SWMHandoffHUD final : public SCompoundWidget
{
public:
 SLATE_BEGIN_ARGS(SWMHandoffHUD) {}
  SLATE_ARGUMENT(TWeakObjectPtr<AWMHUD>, HUD)
 SLATE_END_ARGS()

 void Construct(const FArguments& InArgs)
 {
  HUD = InArgs._HUD;
  SetCanTick(true);
  auto LoadUI=[this](const TCHAR* Name,FSlateBrush& Brush,FMargin Margin){auto* T=LoadObject<UTexture2D>(nullptr,*FString::Printf(TEXT("/Game/UI/Textures/HUD/%s.%s"),Name,Name));if(T){AbilityTextures.Emplace(T);Brush.SetResourceObject(T);Brush.ImageSize=FVector2D(T->GetSizeX(),T->GetSizeY());Brush.DrawAs=ESlateBrushDrawType::Box;Brush.Margin=Margin;}};
  LoadUI(TEXT("T_UI_HUD_ObjectivePanel"),CardBrush,FMargin(.1333f,.2933f,.075f,.24f));
  LoadUI(TEXT("T_UI_HUD_Bar_Frame"),BarFrame,FMargin(.055f,0,.055f,0));
  LoadUI(TEXT("T_UI_HUD_Bar_Fill"),BarFill,FMargin(.0547f,0,.0547f,0));
  EnergyStyle=FCoreStyle::Get().GetWidgetStyle<FProgressBarStyle>("ProgressBar");EnergyStyle.SetBackgroundImage(BarFrame).SetFillImage(BarFill);

  const TCHAR* Names[]={TEXT("DoubleJump"),TEXT("Glide"),TEXT("AirDash"),TEXT("EchoPulse")};
  for(int32 I=0;I<4;++I){const FString Name=FString(TEXT("T_UI_HUD_Ability_"))+Names[I];if(auto* T=LoadObject<UTexture2D>(nullptr,*FString::Printf(TEXT("/Game/UI/Textures/HUD/%s.%s"),*Name,*Name))){AbilityTextures.Emplace(T);AbilityBrush[I].SetResourceObject(T);AbilityBrush[I].ImageSize=FVector2D(64,64);AbilityBrush[I].DrawAs=ESlateBrushDrawType::Image;}}

  CrosshairMaterial.Reset(LoadObject<UMaterialInterface>(nullptr,
   TEXT("/Game/UI/Materials/M_UI_Crosshair.M_UI_Crosshair")));
  if (CrosshairMaterial.IsValid())
  {
   CrosshairBrush.SetResourceObject(CrosshairMaterial.Get());
   CrosshairBrush.ImageSize=FVector2D(32,32);
   CrosshairBrush.DrawAs=ESlateBrushDrawType::Image;
  }
  if (auto* Ring=LoadObject<UMaterialInterface>(nullptr,
   TEXT("/Game/UI/Materials/M_UI_CloudRing.M_UI_CloudRing")))
  {
   CloudRingMaterial.Reset(UMaterialInstanceDynamic::Create(Ring,HUD.Get()));
   CloudRingMaterial->SetScalarParameterValue(TEXT("Progress"),0.f);
   CloudRingBrush.SetResourceObject(CloudRingMaterial.Get());
   CloudRingBrush.ImageSize=FVector2D(92,92);
   CloudRingBrush.DrawAs=ESlateBrushDrawType::Image;
  }
  StickyTexture.Reset(LoadObject<UTexture2D>(nullptr,
   TEXT("/Game/UI/Textures/Note/T_UI_Note_StickyNote.T_UI_Note_StickyNote")));
  if (StickyTexture.IsValid())
  {
   StickyBrush.SetResourceObject(StickyTexture.Get());
   StickyBrush.ImageSize = FVector2D(826,766);
   StickyBrush.DrawAs = ESlateBrushDrawType::Image;
  }
  else
  {
   StickyBrush = *FCoreStyle::Get().GetBrush("WhiteBrush");
   StickyBrush.TintColor = FLinearColor(1.f,.85f,.25f);
  }

  SetVisibility(TAttribute<EVisibility>::CreateLambda([this]()
   {const auto* D=Director();return D&&!D->Modal()?EVisibility::HitTestInvisible:EVisibility::Collapsed;}));

  ChildSlot
  [SNew(SOverlay)
   +SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Top).Padding(24)
   [SNew(SBox).WidthOverride(340).HeightOverride(245)
    .Visibility_Lambda([this]()
     {const auto* D=Director();return D&&!D->Notice.IsEmpty()?EVisibility::HitTestInvisible:EVisibility::Collapsed;})
    [SNew(SOverlay)
     +SOverlay::Slot()[SNew(SImage).Image(&StickyBrush)]
     +SOverlay::Slot().Padding(37,36,40,40)
     [SNew(SVerticalBox)
      +SVerticalBox::Slot().AutoHeight().Padding(0,0,0,12)
      [SNew(STextBlock).Text(WMText(TEXT("任务提示"))).Font(HandoffFont(19))
       .ColorAndOpacity(FLinearColor::Black)]
      +SVerticalBox::Slot().FillHeight(1)
      [SNew(STextBlock).AutoWrapText(true).Font(HandoffFont(17))
       .ColorAndOpacity(FLinearColor::Black)
       .Text_Lambda([this]()
        {const auto* D=Director();return D?WMText(D->Notice):FText::GetEmpty();})]]]]
   +SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Bottom).Padding(32,24,24,132)
   [SNew(SBox).WidthOverride(333)
    .Visibility_Lambda([this](){return ShowAbilities()?EVisibility::HitTestInvisible:EVisibility::Collapsed;})
    [SNew(SBorder).BorderImage(&CardBrush)
     .BorderBackgroundColor(FLinearColor::White).Padding(FMargin(42,34,24,32))
     [SNew(SVerticalBox)
      +SVerticalBox::Slot().AutoHeight()
      [SNew(STextBlock).Font(HandoffFont(16)).ColorAndOpacity(FLinearColor(FColor(59,42,26)))
       .Text_Lambda([this]()
       {
        const auto* C=Cloud();
        return C?WMText(FString::Printf(TEXT("%s  %.1f / %.1f"),
         C->bGliding?TEXT("滑翔中"):TEXT("滑翔能量"),C->GlideEnergy,C->GlideCapacity)):FText::GetEmpty();
       })]
      +SVerticalBox::Slot().AutoHeight().Padding(0,7,0,11)
      [SNew(SBox).HeightOverride(24)
       [SNew(SProgressBar).Style(&EnergyStyle).FillColorAndOpacity(FLinearColor(FColor(152,191,208)))
        .Percent_Lambda([this]()->TOptional<float>
        {
         const auto* C=Cloud();
         return C&&C->GlideCapacity>KINDA_SMALL_NUMBER?
          FMath::Clamp(C->GlideEnergy/C->GlideCapacity,0.f,1.f):0.f;
        })]]
      +SVerticalBox::Slot().AutoHeight().Padding(0,0,0,6)
      [SNew(STextBlock).Font(HandoffFont(15)).ColorAndOpacity(FLinearColor(FColor(59,42,26)))
       .Text_Lambda([this]()
       {
        const auto* C=Cloud();
        return C?WMText(C->bDashReady?TEXT("空中冲刺 · 就绪 [左Shift]"):
         TEXT("空中冲刺 · 落地或补给恢复")):FText::GetEmpty();
       })]
      +SVerticalBox::Slot().AutoHeight()
      [SNew(STextBlock).Font(HandoffFont(15)).ColorAndOpacity(FLinearColor(FColor(59,42,26)))
       .Text_Lambda([this]()
       {
        const auto* C=Cloud();
        if (!C) return FText::GetEmpty();
        return WMText(C->PulseCooldown>0.f?
         FString::Printf(TEXT("记忆冲击 · 冷却 %.1f 秒"),C->PulseCooldown):
         FString(TEXT("记忆冲击 · 就绪 [Q / 左键]")));
       })]
      +SVerticalBox::Slot().AutoHeight().Padding(0,8,0,0)
      [SNew(STextBlock).Font(HandoffFont(13)).ColorAndOpacity(FLinearColor(FColor(79,89,96)))
       .Text_Lambda([this](){const auto* D=Director();const auto* P=D?D->Player():nullptr;
        return WMText(FString::Printf(TEXT("跳跃 · 剩余 %d/2 [空格] / 按住滑翔"),P?FMath::Clamp(2-P->JumpCurrentCount,0,2):0));})]]]]
   +SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Bottom).Padding(32,0,0,56)
   [SNew(SHorizontalBox).Visibility_Lambda([this](){return ShowAbilities()?EVisibility::HitTestInvisible:EVisibility::Collapsed;})
    +SHorizontalBox::Slot().AutoWidth()[SNew(SBox).WidthOverride(64).HeightOverride(64)[SNew(SImage).Image(&AbilityBrush[0]).ColorAndOpacity_Lambda([this](){const auto* D=Director();return FLinearColor(1,1,1,D&&D->Player()&&D->Player()->JumpCurrentCount<2?1.f:.35f);})]]
    +SHorizontalBox::Slot().AutoWidth().Padding(8,0)[SNew(SBox).WidthOverride(64).HeightOverride(64)[SNew(SImage).Image(&AbilityBrush[1]).ColorAndOpacity_Lambda([this](){const auto* C=Cloud();return FLinearColor(1,1,1,C&&C->GlideEnergy>0?1.f:.35f);})]]
    +SHorizontalBox::Slot().AutoWidth()[SNew(SBox).WidthOverride(64).HeightOverride(64)[SNew(SImage).Image(&AbilityBrush[2]).ColorAndOpacity_Lambda([this](){const auto* C=Cloud();return FLinearColor(1,1,1,C&&C->bDashReady?1.f:.35f);})]]
    +SHorizontalBox::Slot().AutoWidth().Padding(8,0)[SNew(SBox).WidthOverride(64).HeightOverride(64)[SNew(SImage).Image(&AbilityBrush[3]).ColorAndOpacity_Lambda([this](){const auto* C=Cloud();return FLinearColor(1,1,1,C&&C->PulseCooldown<=0?1.f:.35f);})]]]
   +SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
   [SNew(SBox).WidthOverride(92).HeightOverride(92)
    .Visibility_Lambda([this](){return CloudRingMaterial.IsValid()&&ShowCloudTimer()?
     EVisibility::HitTestInvisible:EVisibility::Collapsed;})
    [SNew(SImage).Image(&CloudRingBrush)]]
   +SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
   [SNew(SBox).WidthOverride(32).HeightOverride(32)
    .Visibility_Lambda([this](){return CrosshairMaterial.IsValid()?
     EVisibility::HitTestInvisible:EVisibility::Collapsed;})
    [SNew(SImage).Image(&CrosshairBrush)]]
   +SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center).Padding(0,145,0,0)
   [SNew(SBox).WidthOverride(190)
    .Visibility_Lambda([this]()
     {return ShowCloudTimer()?EVisibility::HitTestInvisible:EVisibility::Collapsed;})
    [SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
     .BorderBackgroundColor(FLinearColor(.015f,.035f,.045f,.76f)).Padding(10)
      [SNew(STextBlock).Font(HandoffFont(16)).Justification(ETextJustify::Center)
       .ColorAndOpacity(FLinearColor::White)
       .Text_Lambda([this]()
       {
        const auto* C=Cloud();
        return C?WMText(FString::Printf(TEXT("云台剩余 %.1f 秒"),C->GetCloudTimerSeconds())):
         FText::GetEmpty();
       })]]]
  ];
 }

 virtual void Tick(const FGeometry& Geometry,const double CurrentTime,const float DeltaTime) override
 {
  SCompoundWidget::Tick(Geometry,CurrentTime,DeltaTime);
  if (CloudRingMaterial.IsValid())
  {
   const auto* C=Cloud();
   // 与云台消失和秒数读取同一状态，Slate 不累计时间。
   const float Progress=C?FMath::Clamp(C->GetCloudTimerFraction(),0.f,1.f):0.f;
   CloudRingMaterial->SetScalarParameterValue(TEXT("Progress"),Progress);
   CloudRingMaterial->SetVectorParameterValue(TEXT("Color"),
    FMath::Lerp(FLinearColor(1.f,.32f,.12f),FLinearColor(.5f,.8f,1.f),Progress));
  }
 }

private:
 AWMDirector* Director() const {return HUD.IsValid()?HUD->Director():nullptr;}

 AWML2CloudDirector* Cloud() const
 {
  if (HUD.IsValid()&&HUD->GetWorld())
   for (TActorIterator<AWML2CloudDirector> It(HUD->GetWorld());It;++It)
    if (IsValid(*It)) return *It;
  return nullptr;
 }

 bool ShowAbilities() const
 {
  const auto* D=Director();
  const auto* C=Cloud();
  // L3 继承了同一套移动技能；离开记忆/跳跃区时隐藏。
  return D&&!D->Modal()&&C&&(D->World==EWMWorld::Memory||C->UsesThirdPerson());
 }

 bool ShowCloudTimer() const
 {
  const auto* C=Cloud();
  return ShowAbilities()&&C&&C->GetCloudTimerSeconds()>0.f;
 }

 TWeakObjectPtr<AWMHUD> HUD;
 TStrongObjectPtr<UTexture2D> StickyTexture;
 TStrongObjectPtr<UMaterialInterface> CrosshairMaterial;
 TStrongObjectPtr<UMaterialInstanceDynamic> CloudRingMaterial;
 FSlateBrush CardBrush,BarFrame,BarFill;FProgressBarStyle EnergyStyle;
 FSlateBrush AbilityBrush[4];
 TArray<TStrongObjectPtr<UTexture2D>> AbilityTextures;
 FSlateBrush StickyBrush;
 FSlateBrush CrosshairBrush,CloudRingBrush;
};
}

void AWMHUD::BuildHandoffHUD(const TSharedRef<SOverlay>& Root)
{
 Root->AddSlot()[SNew(SWMHandoffHUD).HUD(TWeakObjectPtr<AWMHUD>(this))];
}
