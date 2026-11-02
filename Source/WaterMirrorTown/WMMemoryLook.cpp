#include "WMMemoryLook.h"
#include "WMGameplay.h"
#include "Camera/CameraComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Misc/CommandLine.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Widgets/SOverlay.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/Text/STextBlock.h"
#include "Widgets/Input/SButton.h"
#include "Styling/CoreStyle.h"

void AWMDirector::UpdateMemoryLook(float DeltaSeconds,bool Snap) {
 if(!bUseMemoryLook)return;
 auto* Character=Player();if(!Character||!Character->Camera)return;
 MemoryLookBlend=Snap?(World==EWMWorld::Memory?1.f:0.f):WMMemoryLook::Advance(MemoryLookBlend,World==EWMWorld::Memory,DeltaSeconds);
 Character->Camera->PostProcessBlendWeight=WMMemoryLook::Weight(MemoryLookBlend);
 WMMemoryLook::Apply(Character->Camera->PostProcessSettings);
 bMemoryLookInitialized=true;
}

bool AWMHUD::IsMemoryDialogueReview() const {
 const auto* D=Director();
 return FParse::Param(FCommandLine::Get(),TEXT("WMMemoryLookUIReview"))&&D&&D->bUseMemoryLook&&!D->Dialogue.IsEmpty()&&D->DialogueNode&&D->DialogueNode->Kind==EWMKind::NPC;
}

void AWMHUD::CreateMemoryLookReview() {
 // Screenshot-only compatibility layer, not the final dialogue/history UI.
 if(!FParse::Param(FCommandLine::Get(),TEXT("WMMemoryLookUIReview"))||!GEngine||!GEngine->GameViewport)return;
 static const FSlateRoundedBoxBrush Panel(FLinearColor(.86f,.86f,.84f,1),22.f);
 static const FSlateRoundedBoxBrush NameTag(FLinearColor(.30f,.30f,.29f,1),16.f);
 static const FSlateRoundedBoxBrush Bubble(FLinearColor(.74f,.74f,.72f,1),22.f);
 static const FTextBlockStyle ReplyText=FTextBlockStyle().SetFont(FCoreStyle::GetDefaultFontStyle("Regular",20)).SetColorAndOpacity(FLinearColor(.055f,.055f,.05f));
 static const FButtonStyle ReplyStyle=FButtonStyle().SetNormal(FSlateRoundedBoxBrush(FLinearColor(.68f,.68f,.66f),12.f)).SetHovered(FSlateRoundedBoxBrush(FLinearColor(.76f,.76f,.73f),12.f)).SetPressed(FSlateRoundedBoxBrush(FLinearColor(.59f,.59f,.56f),12.f));
 auto Speaker=[this](){auto* D=Director();return FText::FromString(D&&D->DialogueNode?D->DialogueNode->DisplayName:TEXT("对话"));};
 auto Reply=[this](int32 Index){return SNew(SButton).ButtonStyle(&ReplyStyle).TextStyle(&ReplyText).ContentPadding(14).HAlign(HAlign_Left)
  .Text_Lambda([this,Index](){auto* D=Director();auto Topics=D?D->AvailableTopics():TArray<FWMDialogueTopic>();return FText::FromString(Topics.IsValidIndex(Index)?Topics[Index].Label:FString());})
  .Visibility_Lambda([this,Index](){auto* D=Director();return D&&D->AvailableTopics().IsValidIndex(Index)?EVisibility::Visible:EVisibility::Collapsed;})
  .OnClicked_Lambda([this,Index](){if(auto* D=Director()){auto Topics=D->AvailableTopics();if(Topics.IsValidIndex(Index))D->SelectTopic(Topics[Index].Id);}return FReply::Handled();});};
 MemoryLookReviewWidget=SNew(SOverlay).Visibility(EVisibility::SelfHitTestInvisible)
 +SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Center).Padding(30)
 [SNew(SBox).WidthOverride_Lambda([](){FVector2D Size;GEngine->GameViewport->GetViewportSize(Size);return FOptionalSize(Size.X*.42f);})
  .HeightOverride_Lambda([](){FVector2D Size;GEngine->GameViewport->GetViewportSize(Size);return FOptionalSize(Size.Y*.84f);})
  .Visibility_Lambda([this](){return IsMemoryDialogueReview()?EVisibility::Visible:EVisibility::Collapsed;})
 [SNew(SBorder).BorderImage(&Panel).Padding(24)
 [SNew(SScrollBox)+SScrollBox::Slot()
 [SNew(SVerticalBox)
  +SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Left).Padding(0,0,0,20)
  [SNew(SBorder).BorderImage(&NameTag).Padding(14,7)[SNew(STextBlock).Text_Lambda(Speaker).Font(FCoreStyle::GetDefaultFontStyle("Bold",22)).ColorAndOpacity(FLinearColor::White)]]
  +SVerticalBox::Slot().AutoHeight().Padding(10,0,10,28)
  [SNew(STextBlock).Text_Lambda([this](){auto* D=Director();return FText::FromString(D?D->Dialogue:FString());}).AutoWrapText(true).Font(FCoreStyle::GetDefaultFontStyle("Regular",24)).ColorAndOpacity(FLinearColor(.055f,.055f,.05f))]
  +SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Left).Padding(0,0,0,12)
  [SNew(SBorder).BorderImage(&NameTag).Padding(14,7)[SNew(STextBlock).Text(FText::FromString(TEXT("你"))).Font(FCoreStyle::GetDefaultFontStyle("Bold",22)).ColorAndOpacity(FLinearColor::White)]]
  +SVerticalBox::Slot().AutoHeight().Padding(10,0,10,10)[Reply(0)]
  +SVerticalBox::Slot().AutoHeight().Padding(10,0,10,10)[Reply(1)]
  +SVerticalBox::Slot().AutoHeight().Padding(10,0,10,24)[Reply(2)]
  +SVerticalBox::Slot().AutoHeight().Padding(10,0,10,0)
  [SNew(SButton).ButtonStyle(&ReplyStyle).TextStyle(&ReplyText).ContentPadding(14).Text(FText::FromString(TEXT("结束对话  [E]"))).OnClicked_Lambda([this](){if(auto* D=Director())D->CloseDialogue();return FReply::Handled();})]
 ]]]]
 +SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Bottom).Padding(60,0,0,45)
 [SNew(SBox).WidthOverride_Lambda([](){FVector2D Size;GEngine->GameViewport->GetViewportSize(Size);return FOptionalSize(Size.X*.47f);})
  .Visibility_Lambda([this](){return IsMemoryDialogueReview()?EVisibility::Visible:EVisibility::Collapsed;})
 [SNew(SBorder).BorderImage(&Bubble).Padding(22)
 [SNew(SVerticalBox)
  +SVerticalBox::Slot().AutoHeight().Padding(0,0,0,12)[SNew(STextBlock).Text_Lambda(Speaker).Font(FCoreStyle::GetDefaultFontStyle("Bold",24)).ColorAndOpacity(FLinearColor(.055f,.055f,.05f))]
  +SVerticalBox::Slot().AutoHeight()[SNew(STextBlock).Text_Lambda([this](){auto* D=Director();return FText::FromString(D?D->Dialogue.Left(72):FString());}).AutoWrapText(true).Font(FCoreStyle::GetDefaultFontStyle("Regular",21)).ColorAndOpacity(FLinearColor(.055f,.055f,.05f))]
 ]]]
 +SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Bottom).Padding(36)
 [SNew(SButton).ButtonStyle(&ReplyStyle).TextStyle(&ReplyText).ContentPadding(FMargin(20,10)).Text(FText::FromString(TEXT("NOTE  [J]")))
  .Visibility_Lambda([this](){auto* D=Director();return D&&D->bUseMemoryLook&&!D->Modal()?EVisibility::Visible:EVisibility::Collapsed;})
  .OnClicked_Lambda([this](){if(auto* D=Director())D->Journal();return FReply::Handled();})];
 GEngine->GameViewport->AddViewportWidgetContent(MemoryLookReviewWidget.ToSharedRef(),20);
}
