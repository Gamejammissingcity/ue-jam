#include "WMGameplay.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWMPublicProgressTest,"WaterMirror.B.PublicProgress",EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FWMPublicProgressTest::RunTest(const FString&) {
 auto* State=NewObject<UWMGameInstance>();
 TestFalse(TEXT("Unknown state is false"),State->HasState("Unknown"));
 State->Set("bL1GateOpened");
 TestTrue(TEXT("B alias reads A state"),State->HasState("bGateOpened"));
 const int32 Revision=State->Revision;
 State->SetState("bGateOpened",true);
 TestEqual(TEXT("Repeated event is idempotent"),State->Revision,Revision);
 TestEqual(TEXT("Alias does not create second state"),State->Flags.Num(),1);
 State->Set("bL2ClueCollected");State->Set("bL3RouteFound");
 State->SetState("bL2InJumpArea",true);
 TestTrue(TEXT("Evidence accepted once"),State->AddEvidence("L1.Test",TEXT("A 的线索")));
 TestFalse(TEXT("Repeated evidence ID rejected"),State->AddEvidence("L1.Test",TEXT("修改后的文本")));
 State->CurrentLevel=2;State->InMemory=true;
 const FTransform Checkpoint(FRotator(0,90,0),FVector(100,200,300));
 State->RecordCheckpoint(Checkpoint,true);
 State->DialogueHistory.Add(TEXT("旅店老板：先去岸边水镜看看。"));
 const FString Slot=TEXT("__BIntegration_")+FGuid::NewGuid().ToString(EGuidFormats::Digits);
 TestTrue(TEXT("Save to isolated real disk slot"),State->SaveProgress(Slot));
 auto* Restored=NewObject<UWMGameInstance>();
 TestTrue(TEXT("Load into independent state instance"),Restored->LoadProgress(Slot));
 TestTrue(TEXT("Native state and B alias retained"),Restored->Has("bL1GateOpened")&&Restored->HasState("bGateOpened"));
 TestTrue(TEXT("Clues retained"),Restored->Clues==State->Clues);
 TestTrue(TEXT("Dialogue history survives a disk save"),Restored->DialogueHistory==State->DialogueHistory);
 TestTrue(TEXT("Evidence IDs retained"),Restored->Evidence.Contains("L1.Test")&&Restored->Evidence.Num()==1);
 TestTrue(TEXT("L1 L2 L3 flags survive the same save"),Restored->HasState("bL1GateOpened")&&Restored->HasState("bL2ClueCollected")&&Restored->HasState("bL3RouteFound"));
 TestEqual(TEXT("Chapter retained"),Restored->CurrentLevel,2);
 TestTrue(TEXT("World and checkpoint retained"),Restored->InMemory&&Restored->HasCheckpoint&&Restored->CheckpointTransform.Equals(Checkpoint)&&Restored->CheckpointThirdPerson);
 TestFalse(TEXT("Transient jump area cleared"),Restored->HasState("bL2InJumpArea"));
 const FName ArtMap=TEXT("/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration");
 TestEqual(TEXT("Campaign L1 uses the existing boat art scene"),AWMDirector::LevelMap(1),ArtMap);
 TestTrue(TEXT("Greybox snapshot cannot reopen old L1 or apply its transforms to art"),AWMDirector::ResolveSceneMap(1,TEXT("/Game/WaterMirrorTown/Levels/L1/L1_BrokenBridge")).IsNone());
 for(int32 Level=1;Level<=3;++Level){
  TestEqual(TEXT("Legacy saves retain formal chapter map"),AWMDirector::ResolveSceneMap(Level),AWMDirector::LevelMap(Level));
  TestEqual(TEXT("Formal scene round trips"),AWMDirector::ResolveSceneMap(Level,AWMDirector::LevelMap(Level)),AWMDirector::LevelMap(Level));
 }
 TestEqual(TEXT("Art save keeps its map"),AWMDirector::ResolveSceneMap(1,ArtMap),ArtMap);
 TestTrue(TEXT("Cross-chapter scene rejected"),AWMDirector::ResolveSceneMap(2,ArtMap).IsNone()&&AWMDirector::ResolveSceneMap(1,AWMDirector::LevelMap(2)).IsNone());
 TestTrue(TEXT("Unknown scene rejected"),AWMDirector::ResolveSceneMap(1,TEXT("/Game/Unknown")).IsNone());
 TestTrue(TEXT("Invalid chapter rejected"),AWMDirector::ResolveSceneMap(0,ArtMap).IsNone());
 TestEqual(TEXT("Art restart stays in art scene"),AWMDirector::ResolveRestartMap(1,ArtMap),ArtMap);
 TestEqual(TEXT("Formal campaign restart still starts L1"),AWMDirector::ResolveRestartMap(2,AWMDirector::LevelMap(2)),AWMDirector::LevelMap(1));
 auto* MapSave=NewObject<UWMProgressSave>();MapSave->SceneMap=ArtMap;MapSave->HasSceneSnapshot=true;
 TestTrue(TEXT("Write scene identity to isolated slot"),UGameplayStatics::SaveGameToSlot(MapSave,Slot,0));
 auto* MapLoaded=Cast<UWMProgressSave>(UGameplayStatics::LoadGameFromSlot(Slot,0));
 TestTrue(TEXT("Scene identity survives disk serialization"),MapLoaded&&MapLoaded->SceneMap==ArtMap&&MapLoaded->SchemaVersion==2);
 auto* Invalid=NewObject<UWMProgressSave>();Invalid->SchemaVersion=99;
 TestTrue(TEXT("Write incompatible test schema"),UGameplayStatics::SaveGameToSlot(Invalid,Slot,0));
 const int32 Before=Restored->Revision;
 TestFalse(TEXT("Reject incompatible schema"),Restored->LoadProgress(Slot));
 TestEqual(TEXT("Failed load does not mutate live state"),Restored->Revision,Before);
 TestTrue(TEXT("Delete only our unique test slot"),UGameplayStatics::DeleteGameInSlot(Slot,0));
 TestFalse(TEXT("Missing save is rejected"),Restored->LoadProgress(Slot));
 for(int32 Level=1;Level<=3;++Level){State->CurrentLevel=Level;TestTrue(TEXT("Valid chapter has a map"),!AWMDirector::LevelMap(Level).IsNone());TestTrue(TEXT("Save each chapter"),State->SaveProgress(Slot));TestTrue(TEXT("Load each chapter"),Restored->LoadProgress(Slot));TestEqual(TEXT("Chapter identity round trips"),Restored->CurrentLevel,Level);}
 TestTrue(TEXT("Remove chapter test slot"),UGameplayStatics::DeleteGameInSlot(Slot,0));
 TestTrue(TEXT("Invalid chapter has no map"),AWMDirector::LevelMap(0).IsNone()&&AWMDirector::LevelMap(4).IsNone());
 Restored->ResetRun();
 TestTrue(TEXT("New game clears dialogue history"),Restored->DialogueHistory.IsEmpty());
 TestTrue(TEXT("Reset clears run data"),Restored->Flags.IsEmpty()&&Restored->Clues.IsEmpty()&&Restored->Evidence.IsEmpty()&&!Restored->HasCheckpoint&&Restored->CurrentLevel==1&&!Restored->InMemory);
 return true;
}
#endif
