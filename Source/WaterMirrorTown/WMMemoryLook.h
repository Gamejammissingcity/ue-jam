#pragma once

#include "CoreMinimal.h"
#include "Engine/Scene.h"

namespace WMMemoryLook {
constexpr float FadeSeconds = .65f;

inline float Advance(float Current, bool InMemory, float DeltaSeconds) {
 const float Target=InMemory?1.f:0.f;
 return FMath::FInterpConstantTo(FMath::Clamp(Current,0.f,1.f),Target,FMath::Max(DeltaSeconds,0.f),1.f/FadeSeconds);
}

inline float Weight(float Blend) {
 return FMath::SmoothStep(0.f,1.f,FMath::Clamp(Blend,0.f,1.f));
}

inline void Apply(FPostProcessSettings& Settings) {
 // Blend this memory-only preset over the scene; reality has zero blend weight.
 Settings.bOverride_ColorSaturation=true;
 Settings.ColorSaturation=FVector4(1,1,1,.85f);
 Settings.bOverride_ColorContrast=true;
 Settings.ColorContrast=FVector4(1,1,1,.97f);
 Settings.bOverride_ColorGain=true;
 Settings.ColorGain=FVector4(1.035f,1.012f,.97f,1);
 Settings.bOverride_ColorOffset=true;
 Settings.ColorOffset=FVector4(.004f,.003f,.002f,0);
 Settings.bOverride_VignetteIntensity=true;
 Settings.VignetteIntensity=.30f;
}
}
