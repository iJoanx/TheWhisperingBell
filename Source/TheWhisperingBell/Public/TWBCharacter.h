// Fill out your copyright notice in the Description page of Project Settings.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "TWBCharacter.generated.h"

/**
 * 
 */
UCLASS()
class THEWHISPERINGBELL_API ATWBCharacter : public ACharacter
{
	GENERATED_BODY()

protected:
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Movement")
	class UTWBCharacterMovementComponent* TWBCharacterMovementComponent;

public:
	// Sets default values for this character's properties
	ATWBCharacter(const FObjectInitializer& ObjectInitializer);

protected:
	virtual bool CanJumpInternal_Implementation() const override;

	// Called when the game starts or when spawned
	virtual void BeginPlay() override;

	// Re-applies the stepped-animation setting once we know who controls this character.
	virtual void NotifyControllerChanged() override;

public:	
	// Called every frame
	virtual void Tick(float DeltaTime) override;

private:
	// Pitches the mesh while swimming (see UTWBCharacterMovementComponent, Swimming|Tilt). Cosmetic only.
	void ApplySwimBodyTilt();
	bool bSwimTiltApplied = false;

public:

	// Called to bind functionality to input
	virtual void SetupPlayerInputComponent(class UInputComponent* PlayerInputComponent) override;
};
