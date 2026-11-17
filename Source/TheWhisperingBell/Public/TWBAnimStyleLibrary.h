// Fill out your copyright notice in the Description page of Project Settings.

#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "TWBAnimStyleLibrary.generated.h"

class ACharacter;

/**
 * Stylised "stepped" animation (stop-motion / animating on twos): characters' poses update only
 * N times per second while they still move smoothly through the world. Purely cosmetic and local
 * to each player, so nothing is replicated. The choice is saved in GameUserSettings.ini.
 */
UCLASS()
class THEWHISPERINGBELL_API UTWBAnimStyleLibrary : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	/** Pose updates per second. 0 = smooth (every frame). */
	UFUNCTION(BlueprintPure, Category = "TWB|Animation Style")
	static int32 GetAnimStepRate();

	/** Saves the rate (0 = smooth) and applies it to every character in the world right away. */
	UFUNCTION(BlueprintCallable, Category = "TWB|Animation Style", meta = (WorldContext = "WorldContextObject"))
	static void SetAnimStepRate(const UObject* WorldContextObject, int32 StepsPerSecond);

	/** Steps to the next (+1) or previous (-1) preset: Smooth, 12, 8, 6. Saves, applies and returns the new rate. */
	UFUNCTION(BlueprintCallable, Category = "TWB|Animation Style", meta = (WorldContext = "WorldContextObject"))
	static int32 CycleAnimStepRate(const UObject* WorldContextObject, int32 Direction = 1);

	/** Menu text for the current rate: "Smooth" or "12 fps". */
	UFUNCTION(BlueprintPure, Category = "TWB|Animation Style")
	static FText GetAnimStepRateText();

	/** Whether your own character is stepped too (otherwise only other players and familiars). */
	UFUNCTION(BlueprintPure, Category = "TWB|Animation Style")
	static bool GetStepOwnCharacter();

	UFUNCTION(BlueprintCallable, Category = "TWB|Animation Style", meta = (WorldContext = "WorldContextObject"))
	static void SetStepOwnCharacter(const UObject* WorldContextObject, bool bStepOwnCharacter);

	/** Applies the saved setting to one character's skeletal meshes. Called automatically by TWBCharacter. */
	UFUNCTION(BlueprintCallable, Category = "TWB|Animation Style")
	static void ApplyAnimStepToCharacter(ACharacter* Character);

	/** Applies the saved setting to every character in the world. */
	UFUNCTION(BlueprintCallable, Category = "TWB|Animation Style", meta = (WorldContext = "WorldContextObject"))
	static void ApplyAnimStepToAll(const UObject* WorldContextObject);
};
