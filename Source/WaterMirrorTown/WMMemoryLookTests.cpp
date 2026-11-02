#include "WMMemoryLook.h"
#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWMMemoryLookTest,"WaterMirror.Visual.MemoryLook",EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FWMMemoryLookTest::RunTest(const FString&) {
 FPostProcessSettings Settings;
 TestEqual(TEXT("Reality leaves authored scene post processing untouched"),WMMemoryLook::Weight(0),0.f);
 TestEqual(TEXT("Memory applies full preset"),WMMemoryLook::Weight(1),1.f);
 TestEqual(TEXT("Reversing to reality removes the filter"),WMMemoryLook::Weight(WMMemoryLook::Advance(1,false,1)),0.f);
 TestTrue(TEXT("Filter weight fades smoothly"),WMMemoryLook::Weight(.25f)>0&&WMMemoryLook::Weight(.25f)<.25f);
 WMMemoryLook::Apply(Settings);
 TestTrue(TEXT("Memory saturation is only slightly reduced"),FMath::IsNearlyEqual(Settings.ColorSaturation.W,.85,1.e-6));
 TestTrue(TEXT("Memory corners remain soft"),FMath::IsNearlyEqual(Settings.VignetteIntensity,.30f));
 TestTrue(TEXT("Memory colour gain is gently warm"),Settings.ColorGain.X>Settings.ColorGain.Z&&Settings.ColorGain.X<1.05);
 TestFalse(TEXT("Filter does not override physical exposure"),Settings.bOverride_AutoExposureMethod||Settings.bOverride_CameraISO||Settings.bOverride_CameraShutterSpeed);
 const float Middle=WMMemoryLook::Advance(0,true,.20f);
 TestTrue(TEXT("Transition interpolates instead of snapping"),Middle>0&&Middle<1);
 TestEqual(TEXT("Memory transition settles"),WMMemoryLook::Advance(0,true,1),1.f);
 TestEqual(TEXT("Reality transition reverses"),WMMemoryLook::Advance(1,false,1),0.f);
 TestEqual(TEXT("Negative delta cannot move transition"),WMMemoryLook::Advance(.5f,true,-1),.5f);
 TestEqual(TEXT("Transition remains bounded"),WMMemoryLook::Advance(3,true,.1f),1.f);
 return true;
}
#endif
