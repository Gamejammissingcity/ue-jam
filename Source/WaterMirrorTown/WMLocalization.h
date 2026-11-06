#pragma once
#include "CoreMinimal.h"
#include "Fonts/SlateFontInfo.h"
// Game-only language preference. Never changes the editor or operating system language.
WATERMIRRORTOWN_API void WMInitializeLanguage();
WATERMIRRORTOWN_API bool WMIsChinese();
WATERMIRRORTOWN_API void WMSetLanguage(bool Chinese,bool Persist=true);
WATERMIRRORTOWN_API FString WMTranslate(const FString& Source);
WATERMIRRORTOWN_API FText WMText(const FString& Source);
WATERMIRRORTOWN_API FSlateFontInfo WMLocalizedFont(float Size,bool Display=false);
