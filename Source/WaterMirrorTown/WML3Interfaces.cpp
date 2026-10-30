#include "WML3Maze.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Misc/CommandLine.h"

bool AWML3MazeDirector::UsesThirdPerson() const {
 if(!Quest||!Quest->Player()||Quest->World!=EWMWorld::Memory)return false;
 const FVector P=Quest->Player()->GetActorLocation();return P.X>CloudStartX||(P.X<18500&&P.Z>250);
}
bool AWML3MazeDirector::IsExitReady() const {
 if(!Quest||Quest->World!=EWMWorld::Reality||Has("bL3Completed")||Has("L3_Completed"))return false;
 const auto& Required=ExitRequirements();
 for(FName Key:Required)if(!Has(Key))return false;return true;
}
bool AWML3MazeDirector::IsMirrorAvailable(FName Id) const {
 if(!Quest||MirrorCooldown>0)return false;
 auto* N=Cast<AWML3Point>(Quest->Find(Id));
 if(!N||!N->Active(Quest)||(N->Kind!=EWMKind::Mirror&&N->Kind!=EWMKind::Return))return false;
 if(Id=="M5"||Id=="M5Return")return Has("L3_M5Active");
 if(Id=="M7"||Id=="M7Return")return Has("L3_M7Unlocked");
 if(Id=="M8")return Has("L3_M8Available");
 if(Id=="Shortcut"||Id=="ShortcutBack")return Has("L3_AnchorBActive");
 if(Id=="M9"||Id=="M10")return Has("L3_M9Active");return true;
}
bool AWML3MazeDirector::CaptureSave(UWMProgressSave* Save) const {
 if(!Save||!Super::CaptureSave(Save))return false;
 auto& Data=Save->Maze;Data.Version=1;Data.Checkpoint=CPIndex;
 Data.StairA=StairAOrientation;Data.StairB=StairBOrientation;Data.RouteIndex=bMazeTest?MazeStep:0;
 Data.Time=MazeTime;Data.MirrorCooldown=MirrorCooldown;
 for(auto* B:Blocks)if(IsValid(B))Data.Expiries.Add(B->Id,B->Expiry);
 return true;
}
bool AWML3MazeDirector::RestoreSave(const UWMProgressSave* Save) {
 if(!Save||Save->Maze.Version!=1)return false;
 const auto& Data=Save->Maze;
 if(Data.Checkpoint<0||Data.Checkpoint>8||Data.StairA<0||Data.StairA>1||Data.StairB<0||Data.StairB>1||
    Data.RouteIndex<0||(bMazeTest&&Data.RouteIndex>=Route.Num())||!FMath::IsFinite(Data.Time)||Data.Time<0||
    !FMath::IsFinite(Data.MirrorCooldown)||Data.MirrorCooldown<0||Data.Expiries.Num()!=Blocks.Num())return false;
 if(Data.StairA!=int(Save->Flags.FindRef("L3_StairANorth"))||Data.StairB!=int(Save->Flags.FindRef("L3_StairBAcross")))return false;
 for(auto* B:Blocks)if(!IsValid(B)||!Data.Expiries.Contains(B->Id)||!FMath::IsFinite(Data.Expiries[B->Id]))return false;
 if(Save->Flags.FindRef("L3_M5Active")){if(Save->MechanismTime>=0)return false;}
 else if(Save->Flags.FindRef("L3_FountainStarted")){if(Save->MechanismTime<0||Save->MechanismTime>=AWMDirector::WaterRiseDuration)return false;}
 else if(Save->MechanismTime>=0)return false;
 if(!Super::RestoreSave(Save))return false;
 CPIndex=Data.Checkpoint;StairAOrientation=Data.StairA;StairBOrientation=Data.StairB;
 MazeTime=Data.Time;MirrorCooldown=Data.MirrorCooldown;
 for(auto* B:Blocks)B->Expiry=Data.Expiries[B->Id];
 if(bMazeTest){MazeStep=Data.RouteIndex;MazePhase=0;MazeStepTime=MazeAirTime=0;bJump1=bJump2=bDashSent=false;}
 if(FParse::Param(FCommandLine::Get(),TEXT("WML3FountainResume")))Verify(GetFountainProgress()>0&&GetFountainProgress()<1&&!IsMirrorAvailable("M5"),TEXT("L3_FOUNTAIN_MID_RISE_RESTORED"));
 MazeRespawns=Quest->RespawnCount;bMazeReady=true;Refresh();
 if(Quest->bTesting)Verify(CurrentCP==CPIndex&&StairAOrientation==Data.StairA&&StairBOrientation==Data.StairB,TEXT("L3_INTERFACE_SNAPSHOT_RESTORED"));
 return true;
}