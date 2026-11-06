#include "WMLocalization.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Fonts/CompositeFont.h"
#include "Internationalization/Regex.h"
namespace {
 bool Chinese=false,Initialized=false;
 TMap<FString,FString> Cache;
 struct FEntry {FString ZH,EN,Pattern,Replacement;};
 const TArray<FEntry>& Catalog(){static const TArray<FEntry> Entries={
#include "WMLocalizationCatalog.inl"
 };return Entries;}
}
void WMInitializeLanguage(){if(Initialized)return;Initialized=true;FString Language=TEXT("en");if(GConfig)GConfig->GetString(TEXT("WaterMirror.UI"),TEXT("Language"),Language,GGameUserSettingsIni);FParse::Value(FCommandLine::Get(),TEXT("WMLanguage="),Language);Chinese=Language.StartsWith(TEXT("zh"));}
bool WMIsChinese(){WMInitializeLanguage();return Chinese;}
void WMSetLanguage(bool Value,bool Persist){Initialized=true;Chinese=Value;Cache.Empty();if(Persist&&GConfig){GConfig->SetString(TEXT("WaterMirror.UI"),TEXT("Language"),Chinese?TEXT("zh-Hans"):TEXT("en"),GGameUserSettingsIni);GConfig->Flush(false,GGameUserSettingsIni);}}
FString WMTranslate(const FString& Source){
 WMInitializeLanguage();if(Source.IsEmpty())return Source;if(const auto* Hit=Cache.Find(Source))return *Hit;
 FString Result=Source;
 // Backing gameplay text stays in its authored language; only presentation is translated.
 if(Chinese){for(const auto& E:Catalog())if(Source.Equals(E.EN,ESearchCase::IgnoreCase)){Result=E.ZH;break;}if(Source==TEXT("NOTE"))Result=TEXT("笔记");}
 if(!Chinese){
  for(const auto& E:Catalog())if(Source==E.ZH){Result=E.EN;break;}
  if(Result==Source){
   for(const auto& E:Catalog())if(!E.Pattern.IsEmpty()){
    FRegexMatcher M(FRegexPattern(E.Pattern),Result);if(M.FindNext()){
     FString Replacement=E.Replacement;for(int32 I=8;I>=1;--I)if(Replacement.Contains(FString::Printf(TEXT("{%d}"),I)))Replacement.ReplaceInline(*FString::Printf(TEXT("{%d}"),I),*M.GetCaptureGroup(I),ESearchCase::CaseSensitive);
     Result=Result.Left(M.GetMatchBeginning())+Replacement+Result.Mid(M.GetMatchEnding());
    }
   }
   for(const auto& E:Catalog())if(E.Pattern.IsEmpty())Result.ReplaceInline(*E.ZH,*E.EN,ESearchCase::CaseSensitive);
  }
  bool HasCJK=false;for(TCHAR C:Result)if(C>=0x4e00&&C<=0x9fff){HasCJK=true;break;}
  if(HasCJK&&Source!=TEXT("中文")){static TSet<FString> Reported;if(!Reported.Contains(Source)){Reported.Add(Source);UE_LOG(LogTemp,Warning,TEXT("WM_LOCALIZATION_MISSING: %s"),*Source);}}
 }
 if(Cache.Num()>512)Cache.Empty();Cache.Add(Source,Result);return Result;
}
FText WMText(const FString& Source){return FText::FromString(WMTranslate(Source));}
FSlateFontInfo WMLocalizedFont(float Size,bool Display){
 const FString Dir=FPaths::ProjectContentDir()/TEXT("Slate/Fonts");
 if(!WMIsChinese()){
  static const auto English=[](){const FString Base=FPaths::ProjectContentDir()/TEXT("Slate/Fonts");auto F=MakeShared<FStandaloneCompositeFont>(NAME_None,Base/TEXT("ShareTechMono-Regular.ttf"),EFontHinting::Default,EFontLoadingPolicy::LazyLoad);F->FallbackTypeface.Typeface=FTypeface(NAME_None,Base/TEXT("NotoSansCJKsc-Regular.otf"),EFontHinting::Default,EFontLoadingPolicy::LazyLoad);return F;}();
  return FSlateFontInfo(English,Size);
 }
 static const auto Family=[](){const FString Base=FPaths::ProjectContentDir()/TEXT("Slate/Fonts");auto F=MakeShared<FStandaloneCompositeFont>(NAME_None,Base/TEXT("ZCOOLQingKeHuangYou-Regular_webfix.ttf"),EFontHinting::Default,EFontLoadingPolicy::LazyLoad);F->FallbackTypeface.Typeface=FTypeface(NAME_None,Base/TEXT("NotoSansCJKsc-Regular.otf"),EFontHinting::Default,EFontLoadingPolicy::LazyLoad);return F;}();
 return Display?FSlateFontInfo(Family,Size):FSlateFontInfo(Dir/TEXT("NotoSansCJKsc-Regular.otf"),Size);
}
