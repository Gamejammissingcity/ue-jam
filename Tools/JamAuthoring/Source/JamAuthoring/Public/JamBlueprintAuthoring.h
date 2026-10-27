#pragma once
#include "Kismet/BlueprintFunctionLibrary.h"
#include "JamBlueprintAuthoring.generated.h"

UCLASS()
class JAMAUTHORING_API UJamBlueprintAuthoring : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
    UFUNCTION(BlueprintCallable, Category="Jam|Authoring")
    static FString ApplySpec(const FString& Json);
};
