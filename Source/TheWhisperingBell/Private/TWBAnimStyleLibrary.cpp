// Fill out your copyright notice in the Description page of Project Settings.

#include "TWBAnimStyleLibrary.h"

#include "Components/SkeletalMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Character.h"
#include "Misc/ConfigCacheIni.h"

namespace TWBAnimStyle
{
	static const TCHAR* Section = TEXT("/Script/TheWhisperingBell.TWBAnimStyle");
	static const TCHAR* RateKey = TEXT("StepsPerSecond");
	static const TCHAR* OwnKey = TEXT("StepOwnCharacter");
	static const int32 Presets[] = { 0, 12, 8, 6 };

	static void Save()
	{
		if (GConfig)
		{
			GConfig->Flush(false, GGameUserSettingsIni);
		}
	}
}

int32 UTWBAnimStyleLibrary::GetAnimStepRate()
{
	int32 Rate = 0;
	if (GConfig)
	{
		GConfig->GetInt(TWBAnimStyle::Section, TWBAnimStyle::RateKey, Rate, GGameUserSettingsIni);
	}
	return FMath::Clamp(Rate, 0, 60);
}

void UTWBAnimStyleLibrary::SetAnimStepRate(const UObject* WorldContextObject, int32 StepsPerSecond)
{
	if (GConfig)
	{
		GConfig->SetInt(TWBAnimStyle::Section, TWBAnimStyle::RateKey, FMath::Clamp(StepsPerSecond, 0, 60), GGameUserSettingsIni);
		TWBAnimStyle::Save();
	}
	ApplyAnimStepToAll(WorldContextObject);
}

int32 UTWBAnimStyleLibrary::CycleAnimStepRate(const UObject* WorldContextObject, int32 Direction)
{
	const int32 Num = UE_ARRAY_COUNT(TWBAnimStyle::Presets);
	const int32 Current = GetAnimStepRate();
	int32 Index = 0;
	for (int32 i = 0; i < Num; ++i)
	{
		if (TWBAnimStyle::Presets[i] == Current)
		{
			Index = i;
			break;
		}
	}
	Index = (Index + (Direction >= 0 ? 1 : -1) + Num) % Num;
	SetAnimStepRate(WorldContextObject, TWBAnimStyle::Presets[Index]);
	return TWBAnimStyle::Presets[Index];
}

FText UTWBAnimStyleLibrary::GetAnimStepRateText()
{
	const int32 Rate = GetAnimStepRate();
	return Rate <= 0 ? NSLOCTEXT("TWB", "AnimSmooth", "Smooth") : FText::Format(NSLOCTEXT("TWB", "AnimFps", "{0} fps"), FText::AsNumber(Rate));
}

bool UTWBAnimStyleLibrary::GetStepOwnCharacter()
{
	bool bOwn = true;
	if (GConfig)
	{
		GConfig->GetBool(TWBAnimStyle::Section, TWBAnimStyle::OwnKey, bOwn, GGameUserSettingsIni);
	}
	return bOwn;
}

void UTWBAnimStyleLibrary::SetStepOwnCharacter(const UObject* WorldContextObject, bool bStepOwnCharacter)
{
	if (GConfig)
	{
		GConfig->SetBool(TWBAnimStyle::Section, TWBAnimStyle::OwnKey, bStepOwnCharacter, GGameUserSettingsIni);
		TWBAnimStyle::Save();
	}
	ApplyAnimStepToAll(WorldContextObject);
}

void UTWBAnimStyleLibrary::ApplyAnimStepToCharacter(ACharacter* Character)
{
	if (!Character || Character->IsNetMode(NM_DedicatedServer))
	{
		return;
	}
	const int32 Rate = GetAnimStepRate();
	const bool bStep = Rate > 0 && (GetStepOwnCharacter() || !Character->IsLocallyControlled());
	const float Interval = bStep ? 1.f / static_cast<float>(Rate) : 0.f;

	TInlineComponentArray<USkeletalMeshComponent*> Meshes(Character);
	for (USkeletalMeshComponent* MeshComp : Meshes)
	{
		if (MeshComp)
		{
			MeshComp->SetComponentTickInterval(Interval);
		}
	}
}

void UTWBAnimStyleLibrary::ApplyAnimStepToAll(const UObject* WorldContextObject)
{
	UWorld* World = GEngine ? GEngine->GetWorldFromContextObject(WorldContextObject, EGetWorldErrorMode::ReturnNull) : nullptr;
	if (!World)
	{
		return;
	}
	for (TActorIterator<ACharacter> It(World); It; ++It)
	{
		ApplyAnimStepToCharacter(*It);
	}
}
