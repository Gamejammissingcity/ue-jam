#include "WMGameplay.h"
#include "Engine/Texture2D.h"
#include "Fonts/CompositeFont.h"
#include "Misc/Paths.h"
#include "Styling/CoreStyle.h"
#include "UObject/StrongObjectPtr.h"
#include "Widgets/SCompoundWidget.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScaleBox.h"
#include "Widgets/Layout/SConstraintCanvas.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/Text/STextBlock.h"

bool AWMHUD::IsArchiveUIOpen() const {
 const auto* D=Director();return LayoutPage==ELayoutPage::Main&&D&&D->Chapter==3&&!D->bMainMenu&&!D->bPaused&&!D->bJournal&&!D->bWon&&IsValid(D->DialogueNode)&&D->DialogueNode->Id=="ArchiveMap"&&!D->Dialogue.IsEmpty();
}
void AWMHUD::SelectArchiveRoute(int32 Index){ArchiveRoute=FMath::Clamp(Index,0,2);ArchiveAttempt=-1;}
void AWMHUD::ConfirmArchiveRoute(){if(!IsArchiveUIOpen())return;static const FName Routes[]={"ChoiceEast","ChoiceMarket","ChoiceWest"};ArchiveAttempt=ArchiveRoute;Director()->SelectTopic(Routes[ArchiveRoute]);}
namespace {
FSlateFontInfo ArchiveFont(int32 Size){static const auto Font=MakeShared<FStandaloneCompositeFont>(NAME_None,FPaths::ProjectContentDir()/TEXT("Slate/Fonts/ZCOOLQingKeHuangYou-Regular_webfix.ttf"),EFontHinting::Default,EFontLoadingPolicy::LazyLoad);return Size<=26?FSlateFontInfo(FPaths::ProjectContentDir()/TEXT("Slate/Fonts/NotoSansCJKsc-Regular.otf"),Size):FSlateFontInfo(Font,Size);}
class SWMArchiveUI final:public SCompoundWidget {
public:
 SLATE_BEGIN_ARGS(SWMArchiveUI){} SLATE_ARGUMENT(TWeakObjectPtr<AWMHUD>,HUD) SLATE_END_ARGS()
 TWeakObjectPtr<AWMHUD> HUD;
 TMap<FString,TSharedPtr<FSlateBrush>> Brushes;
 TArray<TStrongObjectPtr<UTexture2D>> Textures;
 TSharedPtr<SConstraintCanvas> Canvas;
 bool Reread=false;
 FLinearColor Ink=FLinearColor(FColor(79,89,96));
 const FSlateBrush* Brush(const FString& Name){if(auto* B=Brushes.Find(Name))return B->Get();TArray<FString> Parts;Name.ParseIntoArray(Parts,TEXT("_"));auto B=MakeShared<FSlateBrush>();const FString Path=FString::Printf(TEXT("/Game/UI/Textures/%s/%s.%s"),*Parts[2],*Name,*Name);if(auto* T=LoadObject<UTexture2D>(nullptr,*Path)){Textures.Emplace(T);B->SetResourceObject(T);B->ImageSize=FVector2D(T->GetSizeX(),T->GetSizeY());B->DrawAs=ESlateBrushDrawType::Image;}Brushes.Add(Name,B);return &B.Get();}
 void Put(float X,float Y,float W,float H,TSharedRef<SWidget> Widget){Canvas->AddSlot().Offset(FMargin(X,Y,W,H)).Alignment(FVector2D::ZeroVector)[Widget];}
 TSharedRef<SImage> Art(const FString& Name){return SNew(SImage).Image(Brush(Name)).Visibility(EVisibility::HitTestInvisible);}
 void Pic(const FString& Name,float X,float Y,float W,float H){Put(X,Y,W,H,Art(Name));}
 void Text(const TCHAR* Value,float X,float Y,float W,float H,int32 Size){Put(X,Y,W,H,SNew(STextBlock).Text(FText::FromString(Value)).Font(ArchiveFont(Size)).ColorAndOpacity(Ink).AutoWrapText(true));}
 void Action(float X,float Y,float W,float H,TSharedRef<SWidget> Content,TFunction<void()> Fn){Put(X,Y,W,H,SNew(SButton).ButtonStyle(&FCoreStyle::Get().GetWidgetStyle<FButtonStyle>("NoBorder")).IsFocusable(false).ContentPadding(0).HAlign(HAlign_Fill).VAlign(VAlign_Fill).OnClicked_Lambda([Fn](){Fn();return FReply::Handled();})[Content]);}
 bool Solved()const{auto* D=HUD.IsValid()?HUD->Director():nullptr;return D&&D->Has("L3_MapPuzzleSolved");}
 FLinearColor RouteTint(int32 I)const {if(Solved()&&I==2)return FLinearColor(FColor(111,154,123));if(HUD->ArchiveAttempt==I)return FLinearColor(FColor(201,130,107));if(HUD->ArchiveRoute==I)return FLinearColor(FColor(152,191,208));return FLinearColor(.28f,.31f,.31f,.55f);}
 FString Evidence(FName Id)const{const auto* D=HUD->Director();if(!D||!D->State())return TEXT("尚未取得，请在档案室阅读原始资料。");const auto* N=D->Find(Id);const FName Flag=Id=="EvidenceL1"?FName("L3_Evidence_L1"):FName("L3_Evidence_L2");return D->Has(Flag)&&N?N->Text:TEXT("尚未取得，请在档案室阅读原始资料。");}
 void Construct(const FArguments& A){HUD=A._HUD;Canvas=SNew(SConstraintCanvas);
 ChildSlot[SNew(SOverlay)+SOverlay::Slot()[SNew(SImage).Image(FCoreStyle::Get().GetBrush("WhiteBrush")).ColorAndOpacity(FLinearColor(FColor(110,128,110)))]+SOverlay::Slot()[SNew(SScaleBox).Stretch(EStretch::ScaleToFit)[SNew(SBox).WidthOverride(1920).HeightOverride(1080)[Canvas.ToSharedRef()]]]];
 SetVisibility(TAttribute<EVisibility>::CreateLambda([this](){return HUD.IsValid()&&HUD->IsArchiveUIOpen()?EVisibility::SelfHitTestInvisible:EVisibility::Collapsed;}));
 Put(0,0,1920,1080,SNew(SImage).Image(FCoreStyle::Get().GetBrush("WhiteBrush")).ColorAndOpacity(FLinearColor(FColor(110,128,110))));
 Pic(TEXT("T_UI_Menu_BG_Ripple"),0,0,1920,1080);Pic(TEXT("T_UI_Menu_BG_Sparkles"),0,0,1920,1080);
 // Geometry comes from the v9 map layout. Art is decorative; the existing L3 director owns the answer.
 Pic(TEXT("T_UI_Map_L3_Base"),590,46,1280,800);
 Put(718.8,174.8,1034.4,470.40000000000003,SNew(SImage).Image(Brush(TEXT("T_UI_Map_L3_Route_A"))).ColorAndOpacity_Lambda([this](){return RouteTint(0);}).Visibility(EVisibility::HitTestInvisible));
 Put(718.8,130.8,1016.8000000000001,514.4,SNew(SImage).Image(Brush(TEXT("T_UI_Map_L3_Route_B"))).ColorAndOpacity_Lambda([this](){return RouteTint(1);}).Visibility(EVisibility::HitTestInvisible));
 Put(718.8,180.4,1086.4,516.8000000000001,SNew(SImage).Image(Brush(TEXT("T_UI_Map_L3_Route_C"))).ColorAndOpacity_Lambda([this](){return RouteTint(2);}).Visibility(EVisibility::HitTestInvisible));
 Pic(TEXT("T_UI_Map_Landmark_Archive"),679.0,583.0,102,102);Text(TEXT("档案室"),649.0,683.0,180,40,24);
 Pic(TEXT("T_UI_Map_Landmark_TownCenter"),1691.0,135.0,102,102);Text(TEXT("镇中心"),1661.0,235.0,180,40,24);
 Pic(TEXT("T_UI_Map_Landmark_OldBridge"),1327.0,331.0,102,102);Text(TEXT("旧桥"),1297.0,431.0,180,40,24);
 Pic(TEXT("T_UI_Map_Landmark_Fountain"),987.0,443.0,102,102);Text(TEXT("喷泉"),957.0,543.0,180,40,24);
 Pic(TEXT("T_UI_Map_Landmark_Market"),1035.0,195.0,102,102);Text(TEXT("集市"),1005.0,295.0,180,40,24);
 Pic(TEXT("T_UI_Map_Landmark_CanalGate"),1327.0,547.0,102,102);Text(TEXT("水渠闸门"),1297.0,647.0,180,40,24);
 Pic(TEXT("T_UI_Map_Landmark_Apothecary"),1539.0,459.0,102,102);Text(TEXT("药铺"),1509.0,559.0,180,40,24);
 Put(1194,414,368,368,SNew(SImage).Image(Brush(TEXT("T_UI_Map_RangeRing"))).ColorAndOpacity(FLinearColor(FColor(147,128,188))).Visibility_Lambda([this](){return HUD->ArchiveShowRange?EVisibility::HitTestInvisible:EVisibility::Collapsed;}));
 Action(1207.6,355.0,64,64,SNew(SImage).Image_Lambda([this](){return Brush(Solved()&&0==2?TEXT("T_UI_Map_Marker_Correct"):HUD->ArchiveAttempt==0?TEXT("T_UI_Map_Marker_Incorrect"):HUD->ArchiveRoute==0?TEXT("T_UI_Map_Marker_Selected"):TEXT("T_UI_Map_Marker_Normal"));}),[this](){HUD->SelectArchiveRoute(0);});
 Text(TEXT("A"),1273.6,383.0,32,36,24);
 Action(1113.2,163.0,64,64,SNew(SImage).Image_Lambda([this](){return Brush(Solved()&&1==2?TEXT("T_UI_Map_Marker_Correct"):HUD->ArchiveAttempt==1?TEXT("T_UI_Map_Marker_Incorrect"):HUD->ArchiveRoute==1?TEXT("T_UI_Map_Marker_Selected"):TEXT("T_UI_Map_Marker_Normal"));}),[this](){HUD->SelectArchiveRoute(1);});
 Text(TEXT("B"),1179.2,191.0,32,36,24);
 Action(1346.0,539.0,64,64,SNew(SImage).Image_Lambda([this](){return Brush(Solved()&&2==2?TEXT("T_UI_Map_Marker_Correct"):HUD->ArchiveAttempt==2?TEXT("T_UI_Map_Marker_Incorrect"):HUD->ArchiveRoute==2?TEXT("T_UI_Map_Marker_Selected"):TEXT("T_UI_Map_Marker_Normal"));}),[this](){HUD->SelectArchiveRoute(2);});
 Text(TEXT("C"),1412.0,567.0,32,36,24);
 Text(TEXT("旧城区"),750,94,400,70,52);Text(TEXT("档案副本 • 第 3 号"),750,166,400,40,24);
 Pic(TEXT("T_UI_Map_ClueSheet"),56,64,500,900);Pic(TEXT("T_UI_Map_Landmark_Archive"),90,94,84,84);
 Text(TEXT("记忆档案室"),190,100,300,40,28);Text(TEXT("哪条路符合证据？"),190,144,320,50,28);
 Pic(TEXT("T_UI_Map_ClueBubble"),90,204,432,240);
 Put(114,226,380,188,SNew(SScrollBox)+SScrollBox::Slot()[SNew(STextBlock).Font(ArchiveFont(26)).ColorAndOpacity(Ink).AutoWrapText(true).Text_Lambda([this](){return FText::FromString(Evidence(Reread?FName("EvidenceL1"):FName("EvidenceL2")));})]);
 Action(152,450,96,114,Art(TEXT("T_UI_Note_Photo_Girl")),[this](){Reread=true;});Action(270,434,122,138,Art(TEXT("T_UI_Note_Photo_PlagueDoctor")),[this](){Reread=false;});
 Text(TEXT("点击人物重读已取得的证据"),90,594,432,40,24);
 const TCHAR* Titles[]={TEXT("旧桥资料"),TEXT("投递记录"),TEXT("档案地图")};const TCHAR* Flags[]={TEXT("L3_Evidence_L1"),TEXT("L3_Evidence_L2"),TEXT("L3_MapRead")};
 for(int32 I=0;I<3;++I){Put(106,660+I*90,414,82,SNew(STextBlock).Font(ArchiveFont(27)).ColorAndOpacity(Ink).AutoWrapText(true).Text_Lambda([this,I,Title=FString(Titles[I]),Flag=FName(Flags[I])](){auto* D=HUD->Director();return FText::FromString((D&&D->Has(Flag)?FString(TEXT("已读  ")):FString(TEXT("未读  ")))+Title);}));}
 for(int32 I=0;I<3;++I){Action(862+I*105,952,84,84,SNew(SOverlay)+SOverlay::Slot()[SNew(SImage).Image(Brush(TEXT("T_UI_Map_ToolButton_Fill"))).ColorAndOpacity_Lambda([this,I](){return HUD->ArchiveRoute==I?FLinearColor(FColor(152,191,208)):FLinearColor::White;})]+SOverlay::Slot()[Art(TEXT("T_UI_Map_ToolButton_Rim"))]+SOverlay::Slot().Padding(24)[Art(TEXT("T_UI_Map_Glyph_Pin"))],[this,I](){HUD->SelectArchiveRoute(I);});Text(*FString::Chr('A'+I),892+I*105,1040,50,40,24);}
 const TCHAR* Glyphs[]={TEXT("Check"),TEXT("Range"),TEXT("Link")};const float Xs[]={1206,1340,1440};
 for(int32 I=0;I<3;++I){Action(Xs[I],952,84,84,SNew(SOverlay)+SOverlay::Slot()[Art(TEXT("T_UI_Map_ToolButton_Fill"))]+SOverlay::Slot()[Art(TEXT("T_UI_Map_ToolButton_Rim"))]+SOverlay::Slot().Padding(24)[Art(FString(TEXT("T_UI_Map_Glyph_"))+Glyphs[I])],[this,I](){if(I==0)HUD->ConfirmArchiveRoute();else if(I==1)HUD->ArchiveShowRange=!HUD->ArchiveShowRange;else HUD->ArchiveShowLinks=!HUD->ArchiveShowLinks;});}
 Put(650,862,1200,78,SNew(STextBlock).Font(ArchiveFont(26)).ColorAndOpacity(FLinearColor::White).AutoWrapText(true).Text_Lambda([this](){auto* D=HUD->Director();if(HUD->ArchiveAttempt>=0&&D)return FText::FromString(D->Dialogue);return FText::FromString(TEXT("↑↓ 选择路线    Enter 确认    Esc 返回"));}));
 Action(1660,1000,190,58,SNew(STextBlock).Text(FText::FromString(TEXT("Esc 返回"))).Font(ArchiveFont(28)).ColorAndOpacity(FLinearColor::White),[this](){if(auto* D=HUD->Director())D->CloseDialogue(false);});
 // Only connect landmarks while the corresponding evidence is actually recorded.
 Put(1080,402,265,32,SNew(SImage).Image(Brush(TEXT("T_UI_Map_LinkArrow"))).ColorAndOpacity(FLinearColor(FColor(201,130,107))).RenderTransform(FSlateRenderTransform(FQuat2D(-.32f))).Visibility_Lambda([this](){auto* D=HUD->Director();return HUD->ArchiveShowLinks&&D&&D->Has("L3_Evidence_L1")?EVisibility::HitTestInvisible:EVisibility::Collapsed;}));
 }
};
}
void AWMHUD::BuildArchiveUI(const TSharedRef<SOverlay>& Root){Root->AddSlot()[SNew(SWMArchiveUI).HUD(this)];}
