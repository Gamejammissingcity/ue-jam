#include "WMAuthoredCopy.h"
#include "WMGameplay.h"
#include "WMLocalization.h"

namespace
{
struct FCopyLine { const TCHAR* Id; const TCHAR* Chinese; const TCHAR* English; };
const FCopyLine Lines[] = {
#include "WMAuthoredCopyData.inl"
};
const FCopyLine PlacedLines[] = {
#include "WML3CopyData.inl"
#include "WMPlacedCopyData.inl"
};
FString DialogueRange(int32 First, int32 Last)
{
 TArray<FString> Ids;
 for (int32 Row = First; Row <= Last; ++Row) Ids.Add(FString::Printf(TEXT("D%d"), Row));
 return WMCopyGroup(Ids);
}
}

FString WMCopy(const TCHAR* Id)
{
 for (const auto& Line : PlacedLines) if (FString(Line.Id) == Id) return Line.Chinese;
 for (const auto& Line : Lines) if (FString(Line.Id) == Id) return Line.Chinese;
 return {};
}

FString WMCopyGroup(const TArray<FString>& Ids)
{
 TArray<FString> Paragraphs;
 for (const auto& Id : Ids) { FString Line = WMCopy(*Id); if (!Line.IsEmpty()) Paragraphs.Add(Line); }
 return FString::Join(Paragraphs, TEXT("\n\n"));
}

bool WMTranslateAuthoredCopy(const FString& Source, bool Chinese, FString& Result)
{
 for (const auto& Line : PlacedLines)
  if (Source == Line.Id || Source == Line.Chinese || Source == Line.English)
  { Result = Chinese ? Line.Chinese : Line.English; return true; }
 for (const auto& Line : PlacedLines) {
  const FString Key(Line.Id);
  if (Key.Len() > 20 && Source.Contains(Key)) {
   const int32 At=Source.Find(Key);
   Result=WMTranslate(Source.Left(At)) + (Chinese ? FString(Line.Chinese) : FString(Line.English)) + WMTranslate(Source.Mid(At+Key.Len()));
   return true;
  }
 }
 const FCopyLine Labels[] = {
  {TEXT(""),TEXT("旧桥与小镇"),TEXT("The Bridge and the Town")},
  {TEXT(""),TEXT("药铺与旧路"),TEXT("The Apothecary and the Old Road")},
  {TEXT(""),TEXT("旅人的来历"),TEXT("The Traveler's Story")},
  {TEXT(""),TEXT("小镇往事"),TEXT("Memories of the Town")}
 };
 for (const auto& Label : Labels)
  if (Source == Label.Chinese || Source == Label.English)
  { Result = Chinese ? Label.Chinese : Label.English; return true; }
 for (const auto& Line : Lines)
 {
  if (FString(Line.Id) == TEXT("NPC2") && Source == FString(Line.Chinese).RightChop(3))
  { Result = Chinese ? Source : FString(Line.English).RightChop(8); return true; }
  if (Source == Line.Chinese || Source == Line.English || Source == Line.Id)
  {
   Result = Chinese ? Line.Chinese : Line.English;
   return true;
  }
 }
 // Narrative paragraphs and saved journal entries are language-neutral authored text.
 TArray<FString> Paragraphs;
 Source.ParseIntoArray(Paragraphs, TEXT("\n\n"), false);
 if (Paragraphs.Num() < 2) return false;
 bool Changed = false;
 for (auto& Paragraph : Paragraphs)
 {
  FString Translated;
  if (WMTranslateAuthoredCopy(Paragraph, Chinese, Translated)) { Paragraph = Translated; Changed = true; }
  else Paragraph = WMTranslate(Paragraph);
 }
 if (Changed) { Result = FString::Join(Paragraphs, TEXT("\n\n")); return true; }
 return false;
}

void WMStoryBeat(AWMDirector& D, const TCHAR* Flag, std::initializer_list<const TCHAR*> Ids)
{
 const FName Key(Flag);
 if (D.Has(Key)) return;
 D.Flag(Key);
 for (const TCHAR* Id : Ids)
 {
  const FString Line = WMCopy(Id);
  if (!Line.IsEmpty()) D.Notify(Line, FMath::Clamp(1.5f + Line.Len() / 7.f, 3.f, 10.f));
 }
}

void WMUpdateAuthoredCopy(AWMDirector& D)
{
 auto* S = D.State();
 if (!S) return;
 // Migrate only the previous import's prose dumps; never remove actual evidence.
 const int32 Removed = S->Clues.RemoveAll([S](const FString& Text) {
  if (S->Evidence.FindKey(Text)) return false;
  for (const auto& Line : Lines)
   if (Text == Line.Chinese || Text == Line.English || Text.StartsWith(FString(Line.Chinese) + TEXT("\n\n")) || Text.StartsWith(FString(Line.English) + TEXT("\n\n"))) return true;
  return false;
 });
 if (Removed) S->bProgressDirty = true;
}

void WMAppendAuthoredTopics(const AWMDirector& D, TArray<FWMDialogueTopic>& Topics)
{
 if (!D.DialogueNode) return;
 const bool Owner = D.DialogueNode->Id == TEXT("Owner");
 const bool Doctor = D.DialogueNode->Id == TEXT("Doctor");
 if (!Owner && !Doctor) return;
 struct FTurn { const TCHAR* Question; const TCHAR* Answer; };
 const FTurn Inn[]={{TEXT("Q_Leave"),TEXT("D6")},{TEXT("Q_Bridge"),TEXT("D7")},{TEXT("Q_Town"),TEXT("D9")},{TEXT("Q_Tower"),TEXT("D10")},{TEXT("Q_Memory"),TEXT("D11")}};
 const FTurn Request[]={{TEXT("Q_Help"),TEXT("D18")},{TEXT("Q_Record"),TEXT("D19")},{TEXT("Q_Blocked"),TEXT("D21")},{TEXT("Q_Water"),TEXT("D22")}};
 const FTurn Lore[]={{TEXT("Q_Clock"),TEXT("D30")},{TEXT("Q_Gift"),TEXT("D31")},{TEXT("Q_Trade"),TEXT("D32")},{TEXT("Q_Rain"),TEXT("D39")},{TEXT("Q_Exit"),TEXT("D42")}};
 const bool Returned = Doctor && D.Has("bL2ClueCollected");
 const FTurn* Turns = Owner ? Inn : Returned ? Lore : Request;
 const int32 Count = Owner ? UE_ARRAY_COUNT(Inn) : Returned ? UE_ARRAY_COUNT(Lore) : UE_ARRAY_COUNT(Request);
 int32 Next = 0;
 for (int32 I=0; I<Count; ++I) if (D.Dialogue == WMCopy(Turns[I].Answer)) Next=I+1;
 Topics.Reset();
 if (Next < Count) {
  FWMDialogueTopic T; T.Id=FName(Turns[Next].Answer); T.Label=WMCopy(Turns[Next].Question); T.Text=WMCopy(Turns[Next].Answer); Topics.Add(T);
 }
 FWMDialogueTopic Goal; Goal.Id=TEXT("CurrentObjective"); Goal.Label=TEXT("查看当前目标"); Goal.Text=D.Objective(); Topics.Add(Goal);
}

#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Engine/World.h"
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWMAuthoredCopyTest, "WaterMirror.Copy.BilingualWorkbook",
 EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FWMAuthoredCopyTest::RunTest(const FString&)
{
 const bool PreviousLanguage = WMIsChinese();
 TestEqual(TEXT("All nonempty workbook copy rows are imported"), static_cast<int32>(UE_ARRAY_COUNT(Lines)), 83);
 for (const auto& Line : Lines)
 {
  WMSetLanguage(false, false);
  TestEqual(FString(Line.Id) + TEXT(" English"), WMTranslate(Line.Chinese), FString(Line.English));
  WMSetLanguage(true, false);
  TestEqual(FString(Line.Id) + TEXT(" Chinese round trip"), WMTranslate(Line.English), FString(Line.Chinese));
 }
 WMSetLanguage(false, false);
 const FString Group = WMCopyGroup({TEXT("S20"),TEXT("S21"),TEXT("S22")});
 const FString Translated = WMTranslate(Group);
 TestTrue(TEXT("Multi-paragraph journal text translates all items"), Translated.Contains(TEXT("parrot feather")) && Translated.Contains(TEXT("bronze clock")) && Translated.Contains(TEXT("A letter.")));
 WMSetLanguage(true, false);
 TestEqual(TEXT("Language toggle restores authored journal"), WMTranslate(Group), Group);
 TestTrue(TEXT("Blank worksheet placeholders stay blank"), WMCopy(TEXT("S41")).IsEmpty());
 for (const auto& Line : PlacedLines) {
  WMSetLanguage(false,false); TestEqual(FString(Line.Id)+TEXT(" placed English"), WMTranslate(Line.Id), FString(Line.English));
  WMSetLanguage(true,false); TestEqual(FString(Line.Id)+TEXT(" placed Chinese"), WMTranslate(Line.Id), FString(Line.Chinese));
 }
 for(int32 Chapter=1;Chapter<=3;++Chapter){
  const FString Menu=AWMDirector::ResolveMusicAsset(Chapter,true,false);
  const FString Ending=AWMDirector::ResolveMusicAsset(Chapter,false,true);
  const FString Level=AWMDirector::ResolveMusicAsset(Chapter,false,false);
  TestEqual(TEXT("Title and ending share uploaded track"),Menu,Ending);
  TestTrue(TEXT("Title uses uploaded track"),Menu.Contains(TEXT("SW_MenuEnding")));
  TestFalse(TEXT("Gameplay has its own track"),Menu==Level);
  TestTrue(TEXT("Correct chapter track"),Level.Contains(FString::Printf(TEXT("SW_L%d_"),Chapter)));
 }
 UWorld* World=UWorld::CreateWorld(EWorldType::Game,false);
 auto* Progress=NewObject<UWMGameInstance>(World); World->SetGameInstance(Progress);
 auto* Director=World->SpawnActor<AWMDirector>(); auto* NPC=World->SpawnActor<AWMNode>();
 NPC->Kind=EWMKind::NPC; NPC->Id=TEXT("Owner"); Director->DialogueNode=NPC; Director->Dialogue=WMCopy(TEXT("D2"));
 TSet<FName> Seen;
 for(int32 I=0;I<5;++I){
  const auto Topics=Director->AvailableTopics();
  TestEqual(TEXT("One next question plus goal"),Topics.Num(),2);
  if(Topics.Num()!=2) break;
  TestFalse(TEXT("Next question advances"),Seen.Contains(Topics[0].Id)); Seen.Add(Topics[0].Id);
  Director->SelectTopic(Topics[0].Id);
  TestEqual(TEXT("Only the selected answer is shown"),Director->Dialogue,Topics[0].Text);
  TestFalse(TEXT("No multi-answer dump"),Director->Dialogue.Contains(TEXT("\n\n")));
 }
 TestEqual(TEXT("No extra story after last turn"),Director->AvailableTopics().Num(),1);
 TestEqual(TEXT("Five Q/A pairs recorded"),Progress->DialogueHistory.Num(),10);
 NPC->Id=TEXT("Doctor");Director->Chapter=2;Director->World=EWMWorld::Reality;
 Progress->Set(TEXT("bL2ClueCollected"));Progress->Set(TEXT("bL2Returned"));
 Director->bPendingDoctorCompletion=true;Director->Dialogue=TEXT("Delivery complete");
 Director->SelectTopic(Director->AvailableTopics()[0].Id);
 TestFalse(TEXT("Reading lore does not complete doctor"),Progress->Has(TEXT("bL2DoctorFinished")));
 Director->CloseDialogue();TestTrue(TEXT("Confirming still completes doctor"),Progress->Has(TEXT("bL2DoctorFinished")));
 const FString Evidence=TEXT("Collected ferry evidence");Progress->Clues={WMCopy(TEXT("INTRO")),WMCopyGroup({TEXT("S1"),TEXT("S2")}),Evidence};Progress->Evidence.Add(TEXT("L1.Clue"),Evidence);
 WMUpdateAuthoredCopy(*Director);TestEqual(TEXT("Legacy prose removed but evidence retained"),Progress->Clues.Num(),1);
 TestEqual(TEXT("Evidence survives migration"),Progress->Clues[0],Evidence);
 Director->Notice.Empty();Director->PendingNotices.Reset();
 WMStoryBeat(*Director,TEXT("bStoryAutomation"),{TEXT("S3"),TEXT("S4"),TEXT("S5")});
 TestEqual(TEXT("Story beat shows first line"),Director->Notice,WMCopy(TEXT("S3")));
 TestEqual(TEXT("Story beat queues remaining lines"),Director->PendingNotices.Num(),2);
 WMStoryBeat(*Director,TEXT("bStoryAutomation"),{TEXT("S3"),TEXT("S4"),TEXT("S5")});
 TestEqual(TEXT("Story beat only plays once per save"),Director->PendingNotices.Num(),2);
 TestFalse(TEXT("Exit question is placed"),WMCopy(TEXT("Q_Exit")).IsEmpty());
 World->DestroyWorld(false);
 WMSetLanguage(PreviousLanguage, false);
 return true;
}
#endif
