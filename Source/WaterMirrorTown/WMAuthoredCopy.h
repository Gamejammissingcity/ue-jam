#pragma once
#include "CoreMinimal.h"
class AWMDirector;
struct FWMDialogueTopic;
FString WMCopy(const TCHAR* Id);
FString WMCopyGroup(const TArray<FString>& Ids);
bool WMTranslateAuthoredCopy(const FString& Source, bool Chinese, FString& Result);
void WMUpdateAuthoredCopy(AWMDirector& Director);
void WMAppendAuthoredTopics(const AWMDirector& Director, TArray<FWMDialogueTopic>& Topics);
