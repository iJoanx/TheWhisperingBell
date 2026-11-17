// Fill out your copyright notice in the Description page of Project Settings.


#include "TWBCharacter.h"
#include <TWBCharacterMovementComponent.h>
#include "Components/SkeletalMeshComponent.h"
#include "TWBAnimStyleLibrary.h"

// Sets default values
ATWBCharacter::ATWBCharacter(const FObjectInitializer& ObjectInitializer)
	: Super(ObjectInitializer.SetDefaultSubobjectClass<UTWBCharacterMovementComponent>(ACharacter::CharacterMovementComponentName))
{
	TWBCharacterMovementComponent = Cast<UTWBCharacterMovementComponent>(GetCharacterMovement());
 	// Set this character to call Tick() every frame.  You can turn this off to improve performance if you don't need it.
	PrimaryActorTick.bCanEverTick = true;

}

bool ATWBCharacter::CanJumpInternal_Implementation() const
{
	if (TWBCharacterMovementComponent && TWBCharacterMovementComponent->IsCustomMovementMode(CMOVE_Slide))
	{
		return JumpIsAllowedInternal();
	}

	return Super::CanJumpInternal_Implementation();
}

// Called when the game starts or when spawned
void ATWBCharacter::BeginPlay()
{
	Super::BeginPlay();
	UTWBAnimStyleLibrary::ApplyAnimStepToCharacter(this);
}

void ATWBCharacter::NotifyControllerChanged()
{
	Super::NotifyControllerChanged();
	UTWBAnimStyleLibrary::ApplyAnimStepToCharacter(this);
}

// Called every frame
void ATWBCharacter::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	ApplySwimBodyTilt();
}

void ATWBCharacter::ApplySwimBodyTilt()
{
	USkeletalMeshComponent* MeshComp = GetMesh();
	if (!MeshComp || !TWBCharacterMovementComponent)
	{
		return;
	}
	const float Pitch = TWBCharacterMovementComponent->GetSwimBodyPitch();
	const FVector RestoreOffset(0.f, 0.f, TWBCharacterMovementComponent->GetCapsuleRestoreMeshOffset());
	if (Pitch == 0.f && RestoreOffset.IsZero())
	{
		if (bSwimTiltApplied)
		{
			// Back to the normal mesh placement (BaseTranslationOffset also follows crouching).
			MeshComp->SetRelativeLocationAndRotation(GetBaseTranslationOffset(), GetBaseRotationOffset());
			bSwimTiltApplied = false;
		}
		return;
	}
	// Rotate the default mesh placement around a pivot in the body, in actor space (+pitch = head up).
	const FQuat Tilt = FRotator(Pitch, 0.f, 0.f).Quaternion();
	const FVector Pivot(0.f, 0.f, TWBCharacterMovementComponent->GetSwimTiltPivotHeight());
	const FVector Location = Pivot + Tilt.RotateVector(GetBaseTranslationOffset() - Pivot) + RestoreOffset;
	MeshComp->SetRelativeLocationAndRotation(Location, Tilt * GetBaseRotationOffset());
	bSwimTiltApplied = true;
}

// Called to bind functionality to input
void ATWBCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);

}
