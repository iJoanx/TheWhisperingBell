// Fill out your copyright notice in the Description page of Project Settings.


#include "TWBCharacterMovementComponent.h"

#include "GameFramework/Character.h"
#include "GameFramework/Controller.h"
#include "Components/CapsuleComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PhysicsVolume.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "Engine/World.h"

#pragma region SavedMove

UTWBCharacterMovementComponent::FSavedMove_TWB::FSavedMove_TWB()
{
	Saved_bWantsToRun = 0;
	Saved_bWantsToSprint = 0;
}

bool UTWBCharacterMovementComponent::FSavedMove_TWB::CanCombineWith(const FSavedMovePtr& NewMove, ACharacter* InCharacter, float MaxDelta) const
{
	FSavedMove_TWB* NewTWBMove = static_cast<FSavedMove_TWB*>(NewMove.Get());

	if (Saved_bWantsToRun != NewTWBMove->Saved_bWantsToRun)
	{
		return false;
	}
	if (Saved_bWantsToSprint != NewTWBMove->Saved_bWantsToSprint)
	{
		return false;
	}

	return FSavedMove_Character::CanCombineWith(NewMove, InCharacter, MaxDelta);
}

void UTWBCharacterMovementComponent::FSavedMove_TWB::Clear()
{
	FSavedMove_Character::Clear();

	Saved_bWantsToRun = 0;
	Saved_bWantsToSprint = 0;
}

uint8 UTWBCharacterMovementComponent::FSavedMove_TWB::GetCompressedFlags() const
{
	uint8 Result = FSavedMove_Character::GetCompressedFlags();

	if (Saved_bWantsToRun) Result |= FLAG_Run;
	if (Saved_bWantsToSprint) Result |= FLAG_Sprint;
	return Result;
}

void UTWBCharacterMovementComponent::FSavedMove_TWB::SetMoveFor(ACharacter* C, float InDeltaTime, FVector const& NewAccel, FNetworkPredictionData_Client_Character& ClientData)
{
	FSavedMove_Character::SetMoveFor(C, InDeltaTime, NewAccel, ClientData);
	UTWBCharacterMovementComponent* CharacterMovement = Cast<UTWBCharacterMovementComponent>(C->GetCharacterMovement());
	Saved_bWantsToRun = CharacterMovement->Safe_bWantsToRun;
	Saved_bWantsToSprint = CharacterMovement->Safe_bWantsToSprint;
}

void UTWBCharacterMovementComponent::FSavedMove_TWB::PrepMoveFor(ACharacter* C)
{
	FSavedMove_Character::PrepMoveFor(C);
	UTWBCharacterMovementComponent* CharacterMovement = Cast<UTWBCharacterMovementComponent>(C->GetCharacterMovement());
	CharacterMovement->Safe_bWantsToRun = Saved_bWantsToRun;
	CharacterMovement->Safe_bWantsToSprint = Saved_bWantsToSprint;
}

#pragma endregion

#pragma region PredictionData

UTWBCharacterMovementComponent::UTWBCharacterMovementComponent()
{
	NavAgentProps.bCanCrouch = true;
	NavAgentProps.bCanSwim = true;

	// Float with the head out of the water: rest where ~1/Buoyancy of the capsule is submerged.
	Buoyancy = 1.3f;
	// Stop quickly when letting go of the input instead of gliding on.
	BrakingDecelerationSwimming = 2000.f;
	WaterParameters = TSoftObjectPtr<UMaterialParameterCollection>(FSoftObjectPath(TEXT("/Game/Water/MPC_Water.MPC_Water")));
}


UTWBCharacterMovementComponent::FNetworkPredictionData_Client_TWB::FNetworkPredictionData_Client_TWB(const UCharacterMovementComponent& ClientMovement)
	: Super(ClientMovement)
{
}

FSavedMovePtr UTWBCharacterMovementComponent::FNetworkPredictionData_Client_TWB::AllocateNewMove()
{
	return FSavedMovePtr(new FSavedMove_TWB());
}

#pragma endregion

#pragma region MovementOverrides

void UTWBCharacterMovementComponent::UpdateFromCompressedFlags(uint8 Flags)
{
	Super::UpdateFromCompressedFlags(Flags);

	Safe_bWantsToRun = (Flags & FSavedMove_TWB::FLAG_Run) != 0;
	Safe_bWantsToSprint = (Flags & FSavedMove_TWB::FLAG_Sprint) != 0;
}

FNetworkPredictionData_Client* UTWBCharacterMovementComponent::GetPredictionData_Client() const
{
	check(PawnOwner != nullptr);

	if (ClientPredictionData == nullptr)
	{
		UTWBCharacterMovementComponent* MutableThis = const_cast<UTWBCharacterMovementComponent*>(this);

		MutableThis->ClientPredictionData = new FNetworkPredictionData_Client_TWB(*this);
		MutableThis->ClientPredictionData->MaxSmoothNetUpdateDist = 92.f;
		MutableThis->ClientPredictionData->NoSmoothNetUpdateDist = 140.f;
	}
	return ClientPredictionData;
}

bool UTWBCharacterMovementComponent::CanAttemptJump() const
{
	// At the surface, jump leaps out of the water (deeper down, jump swims up instead).
	if (IsSwimming())
	{
		// Floating upright at the surface: always allowed (and boosted, see OnMovementModeChanged).
		return IsJumpAllowed() && (bFloatingAtSurface || GetWaterImmersion() <= SurfaceJumpImmersion);
	}

	if (IsCustomMovementMode(CMOVE_Slide))
	{
		return IsJumpAllowed();
	}

	return Super::CanAttemptJump();
}

bool UTWBCharacterMovementComponent::IsMovingOnGround() const
{
	return Super::IsMovingOnGround() || IsCustomMovementMode(CMOVE_Slide);
}

bool UTWBCharacterMovementComponent::CanCrouchInCurrentState() const
{
	return Super::CanCrouchInCurrentState() && IsMovingOnGround();
}

float UTWBCharacterMovementComponent::GetMaxSpeed() const
{
	if (MovementMode == MOVE_Swimming)
	{
		float SwimSpeed = MaxSwimSpeed;
		if (Safe_bWantsToSprint)
		{
			SwimSpeed *= SwimSprintMultiplier;
		}
		if (CachedWater.Type == ETWBWaterType::Sewage)
		{
			SwimSpeed *= SewageSwimSpeedMultiplier;
		}
		if (bFloatingAtSurface)
		{
			SwimSpeed *= SurfaceSwimSpeedMultiplier;
		}
		return SwimSpeed;
	}

	// Wading: slower the deeper the water (full WadeSpeedMultiplier from ~60% of the capsule under water).
	float Wade = 1.f;
	if (MovementMode == MOVE_Walking)
	{
		const float Immersion = GetWaterImmersion();
		if (Immersion > 0.1f)
		{
			Wade = FMath::Lerp(1.f, WadeSpeedMultiplier, FMath::Clamp((Immersion - 0.1f) / 0.5f, 0.f, 1.f));
		}
	}

	if (MovementMode == MOVE_Walking && !IsCrouching())
	{
		if (Safe_bWantsToSprint && IsWithinSprintForwardCone())
		{
			return MaxSprintSpeed * Wade;
		}

		if (Safe_bWantsToRun || Safe_bWantsToSprint)
		{
			return MaxRunSpeed * Wade;
		}
	}
	if (MovementMode == MOVE_Walking && Wade < 1.f)
	{
		return Super::GetMaxSpeed() * Wade;
	}

	if (MovementMode == MOVE_Custom && CustomMovementMode == CMOVE_Slide)
	{
		return MaxSlideSpeed;
	}

	return Super::GetMaxSpeed();
}

float UTWBCharacterMovementComponent::GetMaxBrakingDeceleration() const
{
	if (MovementMode == MOVE_Custom && CustomMovementMode == CMOVE_Slide)
	{
		return BrakingDecelerationSliding;
	}

	return Super::GetMaxBrakingDeceleration();
}

void UTWBCharacterMovementComponent::UpdateCharacterStateBeforeMovement(float DeltaSeconds)
{
	// Water surfaces aren't physics volumes, so switch in and out of swimming here.
	// (Flying, e.g. a familiar, is left alone.)
	if (CanEverSwim() && UpdatedComponent)
	{
		const bool bInWater = IsInWater();
		// While rising (e.g. jumping out at the surface) don't get pulled back into swimming.
		if (bInWater && (IsMovingOnGround() || (IsFalling() && Velocity.Z <= 0.f)))
		{
			SetMovementMode(MOVE_Swimming);
		}
		else if (!bInWater && IsSwimming())
		{
			SetMovementMode(MOVE_Falling);
		}
	}

	// While running or sprinting, crouch input should branch into slide instead of standard crouch.
	if (MovementMode == MOVE_Walking && bWantsToCrouch && (Safe_bWantsToRun || Safe_bWantsToSprint) && CanSlide())
	{
		SetMovementMode(MOVE_Custom, CMOVE_Slide);
	}
	else if (IsCustomMovementMode(CMOVE_Slide) && !bWantsToCrouch)
	{
		SetMovementMode(MOVE_Walking);
	}

	Super::UpdateCharacterStateBeforeMovement(DeltaSeconds);
}

void UTWBCharacterMovementComponent::OnMovementUpdated(float DeltaSeconds, const FVector& OldLocation, const FVector& OldVelocity)
{
	Super::OnMovementUpdated(DeltaSeconds, OldLocation, OldVelocity);

	if (IsCustomMovementMode(CMOVE_Slide))
	{
		ApplySlideViewYawLimit();
	}
}

void UTWBCharacterMovementComponent::PhysCustom(float DeltaTime, int32 Iterations)
{
	if (CustomMovementMode == CMOVE_Slide)
	{
		PhysSlide(DeltaTime, Iterations);
		return;
	}

	Super::PhysCustom(DeltaTime, Iterations);
}

void UTWBCharacterMovementComponent::OnMovementModeChanged(EMovementMode PreviousMovementMode, uint8 PreviousCustomMode)
{
	Super::OnMovementModeChanged(PreviousMovementMode, PreviousCustomMode);

	if (PreviousMovementMode == MOVE_Custom && PreviousCustomMode == CMOVE_Slide)
	{
		ExitSlide();

		// A jump or walking off a ramp ends the slide. Clear the held crouch
		// request too, so landing cannot immediately start another slide.
		if (MovementMode == MOVE_Falling)
		{
			bWantsToCrouch = false;
		}
	}

	if (IsCustomMovementMode(CMOVE_Slide))
	{
		EnterSlide();
	}

	// Into the water from a jump or fall: brake, so the character dips under and floats back up.
	if (MovementMode == MOVE_Swimming && PreviousMovementMode != MOVE_Swimming)
	{
		LastEntrySpeed = FMath::Max(0.f, -Velocity.Z);
		if (PreviousMovementMode == MOVE_Falling)
		{
			Velocity.Z = FMath::Max(Velocity.Z * EntryVerticalKeep, -EntryMaxSinkSpeed);
			Velocity.X *= EntryHorizontalKeep;
			Velocity.Y *= EntryHorizontalKeep;
		}
	}

	// Jumping out while floating at the surface: a stronger leap, to reach edges.
	if (PreviousMovementMode == MOVE_Swimming && MovementMode == MOVE_Falling)
	{
		if (bFloatingAtSurface && CharacterOwner && CharacterOwner->bPressedJump && Velocity.Z > 0.f)
		{
			Velocity.Z *= SurfaceJumpBoost;
		}
		bFloatingAtSurface = false;
	}
}

#pragma endregion

#pragma region Swimming

void UTWBCharacterMovementComponent::BeginPlay()
{
	Super::BeginPlay();

	if (UTWBWaterSubsystem* Water = GetWaterSubsystem())
	{
		if (APhysicsVolume* Sea = Water->GetWaterVolume(ETWBWaterType::Sea))
		{
			Sea->FluidFriction = SeaFluidFriction;
		}
		if (APhysicsVolume* Sewage = Water->GetWaterVolume(ETWBWaterType::Sewage))
		{
			Sewage->FluidFriction = SewageFluidFriction;
		}
	}
}

void UTWBCharacterMovementComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	UpdateUnderwaterView();
	UpdateWaterEvents(DeltaTime);
}

UTWBWaterSubsystem* UTWBCharacterMovementComponent::GetWaterSubsystem() const
{
	const UWorld* World = GetWorld();
	return World ? World->GetSubsystem<UTWBWaterSubsystem>() : nullptr;
}

float UTWBCharacterMovementComponent::GetWaterImmersion() const
{
	if (!UpdatedComponent || !CharacterOwner)
	{
		return 0.f;
	}

	const FVector Location = UpdatedComponent->GetComponentLocation();
	if (!bHasCachedWater || !Location.Equals(CachedWaterLocation, 0.1))
	{
		bHasCachedWater = true;
		CachedWaterLocation = Location;
		CachedWater = FTWBWaterQuery();
		CachedImmersion = 0.f;

		if (UTWBWaterSubsystem* Water = GetWaterSubsystem())
		{
			const float HalfHeight = CharacterOwner->GetSimpleCollisionHalfHeight();
			CachedWater = Water->FindWater(Location, HalfHeight, SeaMaxDepth, SewageMaxDepth);
			CachedFloorDepth = -1.f;
			if (CachedWater.IsValid() && MaxWadeDepth > 0.f)
			{
				// How deep is the water here? Look for walkable floor up to MaxWadeDepth under the surface.
				FHitResult Hit;
				FCollisionQueryParams Params(SCENE_QUERY_STAT(TWBWadeFloor), false, CharacterOwner);
				const FVector Start(Location.X, Location.Y, FMath::Max(Location.Z, CachedWater.SurfaceZ));
				const FVector End(Location.X, Location.Y, CachedWater.SurfaceZ - MaxWadeDepth - 5.f);
				if (GetWorld() && GetWorld()->LineTraceSingleByChannel(Hit, Start, End, UpdatedComponent->GetCollisionObjectType(), Params)
					&& IsWalkable(Hit))
				{
					CachedFloorDepth = CachedWater.SurfaceZ - Hit.ImpactPoint.Z;
				}
			}
			if (CachedWater.IsValid() && HalfHeight > 0.f)
			{
				const float CapsuleBottom = Location.Z - HalfHeight;
				CachedImmersion = FMath::Clamp((CachedWater.SurfaceZ - CapsuleBottom) / (2.f * HalfHeight), 0.f, 1.f);
			}
		}
	}
	return CachedImmersion;
}

APhysicsVolume* UTWBCharacterMovementComponent::GetPhysicsVolume() const
{
	APhysicsVolume* BaseVolume = Super::GetPhysicsVolume();
	if ((BaseVolume && BaseVolume->bWaterVolume) || !CanEverSwim())
	{
		return BaseVolume; // a real water volume placed in the level still works as usual
	}

	// Hysteresis: need more water to start swimming than to keep swimming.
	const float Immersion = GetWaterImmersion();
	if (CanStandInWater())
	{
		return BaseVolume;  // floor within reach: wade instead of swimming
	}
	const float Needed = IsSwimming() ? SwimExitImmersion : SwimEnterImmersion;
	if (Immersion > 0.f && Immersion >= Needed)
	{
		if (UTWBWaterSubsystem* Water = GetWaterSubsystem())
		{
			if (APhysicsVolume* WaterVolume = Water->GetWaterVolume(CachedWater.Type))
			{
				return WaterVolume;
			}
		}
	}
	return BaseVolume;
}

float UTWBCharacterMovementComponent::ImmersionDepth() const
{
	const APhysicsVolume* BaseVolume = Super::GetPhysicsVolume();
	if (BaseVolume && BaseVolume->bWaterVolume)
	{
		return Super::ImmersionDepth();
	}
	// Floating at the surface: report the depth where buoyancy exactly cancels gravity, so the engine adds no
	// up/down drift of its own and PhysSwimming below sets the height.
	if (IsSwimming() && bFloatingAtSurface)
	{
		return 0.8f;  // PhysSwimming sets Buoyancy to 1 / 0.8 meanwhile: no net sinking or rising
	}
	return GetWaterImmersion();
}

void UTWBCharacterMovementComponent::PhysSwimming(float DeltaTime, int32 Iterations)
{
	bFloatingAtSurface = false;
	if (bFloatAtSurface && CharacterOwner && UpdatedComponent && !HasAnimRootMotion())
	{
		GetWaterImmersion(); // refresh CachedWater for this location
		if (CachedWater.IsValid())
		{
			// Where the capsule centre sits when the eyes are SurfaceEyeClearance above the water.
			// Treading water still -> head higher and a gentle bob; swimming along the surface -> head lower, no bob.
			const float SwimAlpha = GetSurfaceSwimAlpha();
			SurfaceBobTime += DeltaTime;
			const float Bob = SurfaceBobHeight * (1.f - SwimAlpha) * FMath::Sin(SurfaceBobTime * SurfaceBobRate * 2.f * PI);
			const float Clearance = FMath::Lerp(SurfaceEyeClearance, SurfaceSwimEyeClearance, SwimAlpha);
			const float FloatZ = CachedWater.SurfaceZ + Clearance - CharacterOwner->BaseEyeHeight + Bob;
			const float Below = FloatZ - UpdatedComponent->GetComponentLocation().Z;  // > 0: under the floating height
			const bool bDiving = Acceleration.Z < -0.1f * GetMaxAcceleration();
			const bool bRisingOut = Velocity.Z > MaxSwimSpeed;                       // jumped / leaping out
			if (!bDiving && !bRisingOut && Below < SurfaceCatchDepth && Below > -60.f)
			{
				bFloatingAtSurface = true;
				// Settle toward the floating height (first-order, no overshoot); never faster than a slow swim.
				const float Cap = 0.33f * MaxSwimSpeed;  // above this the engine damps upward speed in water
				Velocity.Z = FMath::Clamp(Below * SurfaceSettleRate, -Cap, Cap);
				Acceleration.Z = 0.f;
			}
		}
	}
	if (!bFloatingAtSurface)
	{
		SurfaceBobTime = 0.f;
		Super::PhysSwimming(DeltaTime, Iterations);
		return;
	}
	// While floating, buoyancy exactly cancels gravity whatever the Buoyancy setting is (it may be 0).
	const float SavedBuoyancy = Buoyancy;
	Buoyancy = 1.f / 0.8f;
	Super::PhysSwimming(DeltaTime, Iterations);
	Buoyancy = SavedBuoyancy;
}

float UTWBCharacterMovementComponent::GetSurfaceSwimAlpha() const
{
	if (!IsFloatingAtSurface())
	{
		return 0.f;
	}
	const float Full = FMath::Max(MaxSwimSpeed * SurfaceSwimSpeedMultiplier * 0.6f, SurfaceSwimMinSpeed + 1.f);
	return FMath::Clamp((Velocity.Size2D() - SurfaceSwimMinSpeed) / (Full - SurfaceSwimMinSpeed), 0.f, 1.f);
}

bool UTWBCharacterMovementComponent::CanStandInWater() const
{
	GetWaterImmersion();  // refresh the cache
	if (!CachedWater.IsValid() || CachedFloorDepth < 0.f)
	{
		return false;
	}
	const float Limit = IsSwimming() ? MaxWadeDepth - WadeHysteresis : MaxWadeDepth;
	return CachedFloorDepth <= Limit;
}

void UTWBCharacterMovementComponent::PlayWaterSound(USoundBase* Sound, float Volume) const
{
	if (Sound && CharacterOwner && Volume > 0.01f)
	{
		const float TypeVolume = (LastWaterType == ETWBWaterType::Sewage) ? SewageSoundVolume : 1.f;
		UGameplayStatics::PlaySoundAtLocation(this, Sound, CharacterOwner->GetActorLocation(), Volume * TypeVolume);
	}
}

void UTWBCharacterMovementComponent::UpdateWaterEvents(float DeltaTime)
{
	if (!CharacterOwner || !UpdatedComponent || GetNetMode() == NM_DedicatedServer)
	{
		return;
	}
	GetWaterImmersion();
	if (CachedWater.IsValid())
	{
		LastWaterType = CachedWater.Type;
	}
	const bool bSwimmingNow = IsSwimming();

	// In / out of the water.
	if (bSwimmingNow && !bWasSwimming)
	{
		PlayWaterSound(EnterWaterSound, FMath::Clamp(LastEntrySpeed / FMath::Max(EnterSoundFullSpeed, 1.f), 0.2f, 1.f));
		OnEnterWater.Broadcast(LastEntrySpeed, LastWaterType);
		StrokeDistance = 0.f;
		TreadTimer = 0.f;
	}
	else if (!bSwimmingNow && bWasSwimming)
	{
		PlayWaterSound(ExitWaterSound);
		OnExitWater.Broadcast(LastWaterType);
	}
	bWasSwimming = bSwimmingNow;

	// Head (eyes) under / above the water.
	const float EyeZ = UpdatedComponent->GetComponentLocation().Z + CharacterOwner->BaseEyeHeight;
	const bool bHeadUnder = CachedWater.IsValid() && EyeZ < CachedWater.SurfaceZ;
	if (bHeadUnder != bWasHeadUnder)
	{
		if (bHeadUnder)
		{
			PlayWaterSound(SubmergedSound);
			OnSubmerged.Broadcast(LastWaterType);
		}
		else if (bSwimmingNow)
		{
			PlayWaterSound(SurfacedSound);
			OnSurfaced.Broadcast(LastWaterType);
		}
		bWasHeadUnder = bHeadUnder;
	}

	// Strokes (like footsteps) and paddling while floating still.
	if (!bSwimmingNow)
	{
		return;
	}
	const float Speed = Velocity.Size();
	const bool bAtSurface = bFloatingAtSurface || !bHeadUnder;
	if (Speed > 30.f)
	{
		TreadTimer = 0.f;
		StrokeDistance += Speed * DeltaTime;
		const float Every = bAtSurface ? SurfaceStrokeDistance : UnderwaterStrokeDistance;
		if (Every > 1.f && StrokeDistance >= Every)
		{
			StrokeDistance = FMath::Fmod(StrokeDistance, Every);
			PlayWaterSound(bAtSurface ? SurfaceStrokeSound.Get() : UnderwaterStrokeSound.Get());
			OnSwimStroke.Broadcast(bAtSurface, LastWaterType);
		}
	}
	else if (bFloatingAtSurface)
	{
		TreadTimer += DeltaTime;
		if (TreadSoundInterval > 0.f && TreadTimer >= TreadSoundInterval)
		{
			TreadTimer = 0.f;
			PlayWaterSound(TreadWaterSound, 0.6f);
			OnTreadWater.Broadcast(LastWaterType);
		}
	}
}

FVector UTWBCharacterMovementComponent::ConstrainInputAcceleration(const FVector& InputAcceleration) const
{
	FVector Result = Super::ConstrainInputAcceleration(InputAcceleration);
	if (!IsSwimming() || !CharacterOwner)
	{
		return Result;
	}

	if (bSwimFollowsCamera)
	{
		// Forward/back input follows the camera pitch, strafing stays level.
		const FRotator View = CharacterOwner->GetControlRotation();
		const FVector YawForward = FRotator(0.f, View.Yaw, 0.f).Vector();
		const float Forward = FVector::DotProduct(FVector(Result.X, Result.Y, 0.f), YawForward);
		const FVector Strafe = FVector(Result.X, Result.Y, 0.f) - YawForward * Forward;
		// At the surface swim level unless looking down past SurfaceDiveAngle (then dive along the view).
		const float Pitch = FRotator::NormalizeAxis(View.Pitch);
		const bool bStayLevel = bFloatingAtSurface && Pitch > -SurfaceDiveAngle;
		Result = (bStayLevel ? YawForward : View.Vector()) * Forward + Strafe + FVector(0.f, 0.f, Result.Z);
	}

	// Jump swims up, crouch swims down (both already travel with every saved move).
	const float UpDown = (CharacterOwner->bPressedJump ? 1.f : 0.f) - (bWantsToCrouch ? 1.f : 0.f);
	Result.Z += UpDown;

	return Result.GetClampedToMaxSize(1.f);
}

bool UTWBCharacterMovementComponent::ShouldRemainVertical() const
{
	// Keep the capsule upright while swimming; the animation can tilt the body instead.
	return Super::ShouldRemainVertical() || IsSwimming();
}

ETWBWaterType UTWBCharacterMovementComponent::GetWaterType() const
{
	GetWaterImmersion();
	return CachedWater.Type;
}

void UTWBCharacterMovementComponent::UpdateUnderwaterView()
{
	if (!PawnOwner || !PawnOwner->IsLocallyControlled())
	{
		return;
	}
	const APlayerController* PC = Cast<APlayerController>(PawnOwner->GetController());
	if (!PC || !PC->PlayerCameraManager)
	{
		return;
	}
	UMaterialParameterCollection* Collection = WaterParameters.LoadSynchronous();
	UWorld* World = GetWorld();
	UMaterialParameterCollectionInstance* Parameters = (Collection && World) ? World->GetParameterCollectionInstance(Collection) : nullptr;
	UTWBWaterSubsystem* Water = GetWaterSubsystem();
	if (!Parameters || !Water)
	{
		return;
	}

	// The look follows the camera, not the capsule, so dipping the camera under shows it.
	const FVector CameraLocation = PC->PlayerCameraManager->GetCameraLocation();
	const FTWBWaterQuery CameraWater = Water->FindWater(CameraLocation, 0.f, SeaMaxDepth, SewageMaxDepth);
	const bool bUnder = CameraWater.IsValid() && CameraWater.Depth > 0.f;
	Water->UpdateUndersides(CameraLocation, bUnder && CameraWater.Type == ETWBWaterType::Sewage);
	const float Sea = (bUnder && CameraWater.Type == ETWBWaterType::Sea) ? 1.f : 0.f;
	const float Sewage = (bUnder && CameraWater.Type == ETWBWaterType::Sewage) ? 1.f : 0.f;

	if (Sea != LastSeaUnderwater)
	{
		Parameters->SetScalarParameterValue(TEXT("SeaUnderwater"), Sea);
		LastSeaUnderwater = Sea;
	}
	if (Sewage != LastSewageUnderwater)
	{
		Parameters->SetScalarParameterValue(TEXT("SewageUnderwater"), Sewage);
		LastSewageUnderwater = Sewage;
	}
	Parameters->SetScalarParameterValue(TEXT("UnderwaterDepth"), bUnder ? CameraWater.Depth : 0.f);
}

#pragma endregion

#pragma region Slide

void UTWBCharacterMovementComponent::EnterSlide()
{
	bWantsToCrouch = true;
	if (!bHasSavedRotationPolicy)
	{
		bSavedOrientRotationToMovement = bOrientRotationToMovement;
		bSavedUseControllerDesiredRotation = bUseControllerDesiredRotation;
		bHasSavedRotationPolicy = true;
	}

	bUseControllerDesiredRotation = false;
	bOrientRotationToMovement = false;
	Velocity += Velocity.GetSafeNormal2D() * SlideEnterImpulse;
	FindFloor(UpdatedComponent->GetComponentLocation(), CurrentFloor, true, nullptr);
}

void UTWBCharacterMovementComponent::ExitSlide()
{
	// Do not clear crouch intent here; let input release decide.
	// This avoids stand-up/slide flicker when slide ends due to MinSlideSpeed.
	if (bHasSavedRotationPolicy)
	{
		bOrientRotationToMovement = bSavedOrientRotationToMovement;
		bUseControllerDesiredRotation = bSavedUseControllerDesiredRotation;
		bHasSavedRotationPolicy = false;
	}
	else
	{
		bOrientRotationToMovement = true;
		bUseControllerDesiredRotation = false;
	}

	// Restore upright capsule orientation with a stable planar heading.
	FVector Forward2D = UpdatedComponent->GetForwardVector();
	Forward2D.Z = 0.f;
	if (Forward2D.IsNearlyZero())
	{
		Forward2D = CharacterOwner ? CharacterOwner->GetActorForwardVector() : FVector::ForwardVector;
		Forward2D.Z = 0.f;
	}
	if (Forward2D.IsNearlyZero())
	{
		Forward2D = FVector::ForwardVector;
	}

	const float UprightYaw = Forward2D.GetSafeNormal2D().Rotation().Yaw;
	const FRotator UprightRotation(0.f, UprightYaw, 0.f);
	FHitResult Hit;
	SafeMoveUpdatedComponent(FVector::ZeroVector, UprightRotation.Quaternion(), false, Hit);
}

bool UTWBCharacterMovementComponent::CanSlide() const
{
	if (!bCanSlide || !CharacterOwner || !UpdatedComponent)
	{
		return false;
	}

	const FVector Start = UpdatedComponent->GetComponentLocation();
	const float CapsuleHalfHeight = CharacterOwner->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
	const FVector End = Start + CapsuleHalfHeight * 2.5f * FVector::DownVector;
	FCollisionQueryParams QueryParams(SCENE_QUERY_STAT(TWB_CanSlide), false, CharacterOwner);
	const bool bValidSurface = GetWorld()->LineTraceTestByProfile(Start, End, TEXT("BlockAll"), QueryParams);
	const bool bEnoughSpeed = Velocity.SizeSquared2D() > FMath::Square(MinSlideSpeed);

	return bValidSurface && bEnoughSpeed;
}

void UTWBCharacterMovementComponent::PhysSlide(float DeltaTime, int32 Iterations)
{
	if (DeltaTime < MIN_TICK_TIME)
	{
		return;
	}

	if (!CanSlide())
	{
		SetMovementMode(MOVE_Walking);
		StartNewPhysics(DeltaTime, Iterations);
		return;
	}

	bJustTeleported = false;
	bool bCheckedFall = false;
	bool bTriedLedgeMove = false;
	float RemainingTime = DeltaTime;

	while ((RemainingTime >= MIN_TICK_TIME) &&
		(Iterations < MaxSimulationIterations) &&
		CharacterOwner &&
		(CharacterOwner->Controller || bRunPhysicsWithNoController || (CharacterOwner->GetLocalRole() == ROLE_SimulatedProxy)))
	{
		Iterations++;
		bJustTeleported = false;

		const float TimeTick = GetSimulationTimeStep(RemainingTime, Iterations);
		RemainingTime -= TimeTick;

		FMovementBaseInterfaceData* const OldMovementBaseInterfaceData = GetMovementBaseInterfaceData_Mutable();
		const bool bOldMovementBaseValid = OldMovementBaseInterfaceData && OldMovementBaseInterfaceData->IsValid();
		const FVector PreviousBaseLocation = bOldMovementBaseValid
			? OldMovementBaseInterfaceData->GetBodyInstanceOwner()->GetPhysicsOwnerTransform().GetLocation()
			: FVector::ZeroVector;
		const FVector OldLocation = UpdatedComponent->GetComponentLocation();
		const FFindFloorResult OldFloor = CurrentFloor;

		MaintainHorizontalGroundVelocity();
		const FVector OldVelocity = Velocity;

		FVector SlopeForce = CurrentFloor.HitResult.Normal;
		SlopeForce.Z = 0.f;
		Velocity += SlopeForce * SlideGravityForce * TimeTick;

		// Ignore player input during slide: no strafe and no forward acceleration influence.
		Acceleration = FVector::ZeroVector;
		CalcVelocity(TimeTick, GroundFriction * SlideFrictionFactor, false, GetMaxBrakingDeceleration());

		const FVector MoveVelocity = Velocity;
		const FVector Delta = TimeTick * MoveVelocity;
		const bool bZeroDelta = Delta.IsNearlyZero();
		FStepDownResult StepDownResult;
		const bool bFloorWalkable = CurrentFloor.IsWalkableFloor();

		if (bZeroDelta)
		{
			RemainingTime = 0.f;
		}
		else
		{
			MoveAlongFloor(MoveVelocity, TimeTick, &StepDownResult);

			if (IsFalling())
			{
				const float DesiredDist = Delta.Size();
				if (DesiredDist > KINDA_SMALL_NUMBER)
				{
					const float ActualDist = (UpdatedComponent->GetComponentLocation() - OldLocation).Size2D();
					RemainingTime += TimeTick * (1.f - FMath::Min(1.f, ActualDist / DesiredDist));
				}

				StartNewPhysics(RemainingTime, Iterations);
				return;
			}
			else if (IsSwimming())
			{
				StartSwimming(OldLocation, OldVelocity, TimeTick, RemainingTime, Iterations);
				return;
			}
		}

		if (StepDownResult.bComputedFloor)
		{
			CurrentFloor = StepDownResult.FloorResult;
		}
		else
		{
			FindFloor(UpdatedComponent->GetComponentLocation(), CurrentFloor, bZeroDelta, nullptr);
		}

		const bool bCheckLedges = !CanWalkOffLedges();
		if (bCheckLedges && !CurrentFloor.IsWalkableFloor())
		{
			const FVector NewDelta = bTriedLedgeMove ? FVector::ZeroVector : GetLedgeMove(OldLocation, Delta, OldFloor);
			if (!NewDelta.IsZero())
			{
				RevertMove(OldLocation, OldMovementBaseInterfaceData, PreviousBaseLocation, OldFloor, false);
				bTriedLedgeMove = true;
				Velocity = NewDelta / TimeTick;
				RemainingTime += TimeTick;
				continue;
			}

			const bool bMustJump = bZeroDelta || (!bOldMovementBaseValid ||
				(!CollisionEnabledHasQuery(OldMovementBaseInterfaceData->GetBodyInstanceOwner()->GetCollisionEnabled()) &&
					MovementBaseUtility::IsDynamicBase(OldMovementBaseInterfaceData)));
			if ((bMustJump || !bCheckedFall) && CheckFall(OldFloor, CurrentFloor.HitResult, Delta, OldLocation, RemainingTime, TimeTick, Iterations, bMustJump))
			{
				return;
			}

			bCheckedFall = true;
			RevertMove(OldLocation, OldMovementBaseInterfaceData, PreviousBaseLocation, OldFloor, true);
			RemainingTime = 0.f;
			break;
		}
		else
		{
			if (CurrentFloor.IsWalkableFloor())
			{
				if (ShouldCatchAir(OldFloor, CurrentFloor))
				{
					HandleWalkingOffLedge(OldFloor.HitResult.ImpactNormal, OldFloor.HitResult.Normal, OldLocation, TimeTick);
					if (IsMovingOnGround())
					{
						StartFalling(Iterations, RemainingTime, TimeTick, Delta, OldLocation);
					}
					return;
				}

				AdjustFloorHeight();
				SetBaseFromFloor(CurrentFloor);
			}
			else if (CurrentFloor.HitResult.bStartPenetrating && RemainingTime <= 0.f)
			{
				FHitResult Hit(CurrentFloor.HitResult);
				Hit.TraceEnd = Hit.TraceStart + FVector(0.f, 0.f, MAX_FLOOR_DIST);
				const FVector RequestedAdjustment = GetPenetrationAdjustment(Hit);
				ResolvePenetration(RequestedAdjustment, Hit, UpdatedComponent->GetComponentQuat());
				bForceNextFloorCheck = true;
			}

			if (IsSwimming())
			{
				StartSwimming(OldLocation, Velocity, TimeTick, RemainingTime, Iterations);
				return;
			}

			if (!CurrentFloor.IsWalkableFloor() && !CurrentFloor.HitResult.bStartPenetrating)
			{
				const bool bMustJump = bJustTeleported || bZeroDelta || (!bOldMovementBaseValid ||
					(!CollisionEnabledHasQuery(OldMovementBaseInterfaceData->GetBodyInstanceOwner()->GetCollisionEnabled()) &&
						MovementBaseUtility::IsDynamicBase(OldMovementBaseInterfaceData)));
				if ((bMustJump || !bCheckedFall) && CheckFall(OldFloor, CurrentFloor.HitResult, Delta, OldLocation, RemainingTime, TimeTick, Iterations, bMustJump))
				{
					return;
				}
				bCheckedFall = true;
			}
		}

		if (IsMovingOnGround() && bFloorWalkable)
		{
			if (!bJustTeleported && !HasAnimRootMotion() && !CurrentRootMotion.HasOverrideVelocity() && TimeTick >= MIN_TICK_TIME)
			{
				Velocity = (UpdatedComponent->GetComponentLocation() - OldLocation) / TimeTick;
				MaintainHorizontalGroundVelocity();
			}
		}

		if (UpdatedComponent->GetComponentLocation() == OldLocation)
		{
			RemainingTime = 0.f;
			break;
		}
	}

	FHitResult Hit;
	FVector FloorNormal = CurrentFloor.IsWalkableFloor() ? CurrentFloor.HitResult.Normal : FVector::UpVector;
	if (FloorNormal.IsNearlyZero())
	{
		FloorNormal = FVector::UpVector;
	}

	// Keep forward on the tangent plane so we tilt with slopes but do not twist unpredictably.
	FVector SlideForward = FVector::VectorPlaneProject(Velocity, FloorNormal).GetSafeNormal();
	if (SlideForward.IsNearlyZero())
	{
		SlideForward = FVector::VectorPlaneProject(UpdatedComponent->GetForwardVector(), FloorNormal).GetSafeNormal();
	}
	if (SlideForward.IsNearlyZero())
	{
		SlideForward = UpdatedComponent->GetForwardVector().GetSafeNormal();
	}

	const FQuat NewRotation = FRotationMatrix::MakeFromXZ(SlideForward, FloorNormal).ToQuat();
	SafeMoveUpdatedComponent(FVector::ZeroVector, NewRotation, false, Hit);
}

void UTWBCharacterMovementComponent::ApplySlideViewYawLimit() const
{
	if (!CharacterOwner || !CharacterOwner->Controller || !UpdatedComponent || !CharacterOwner->IsLocallyControlled())
	{
		return;
	}

	FRotator ControlRotation = CharacterOwner->Controller->GetControlRotation();
	const float SlideFacingYaw = UpdatedComponent->GetComponentRotation().Yaw;
	const float RawYawOffset = FMath::FindDeltaAngleDegrees(SlideFacingYaw, ControlRotation.Yaw);
	const float LimitedYawOffset = FMath::Clamp(RawYawOffset, -SlideViewYawLimitDegrees, SlideViewYawLimitDegrees);

	ControlRotation.Yaw = FRotator::NormalizeAxis(SlideFacingYaw + LimitedYawOffset);
	CharacterOwner->Controller->SetControlRotation(ControlRotation);
}

#pragma endregion

#pragma region Input

void UTWBCharacterMovementComponent::RunPressed()
{
	Safe_bWantsToRun = true;
}

void UTWBCharacterMovementComponent::RunReleased()
{
	Safe_bWantsToRun = false;
}

void UTWBCharacterMovementComponent::SprintPressed()
{
	Safe_bWantsToSprint = true;
}

void UTWBCharacterMovementComponent::SprintReleased()
{
	Safe_bWantsToSprint = false;
}

void UTWBCharacterMovementComponent::CrouchPressed()
{
	// Priority rule: crouch while running/sprinting => slide.
	const bool bWantsSlideFromRun = IsMovementMode(MOVE_Walking) && (Safe_bWantsToRun || Safe_bWantsToSprint) && CanSlide();
	bWantsToCrouch = true;

	if (bWantsSlideFromRun)
	{
		if (!IsCustomMovementMode(CMOVE_Slide))
		{
			SetMovementMode(MOVE_Custom, CMOVE_Slide);
		}
		return;
	}
}

void UTWBCharacterMovementComponent::CrouchReleased()
{
	// Hold-crouch behavior: releasing crouch always clears crouch intent.
	bWantsToCrouch = false;
}

#pragma endregion

#pragma region Helpers

bool UTWBCharacterMovementComponent::IsCustomMovementMode(ETWBCustomMovementMode InCustomMovementMode) const
{
	return MovementMode == MOVE_Custom && CustomMovementMode == InCustomMovementMode;
}

bool UTWBCharacterMovementComponent::IsMovementMode(EMovementMode InMovementMode) const
{
	return MovementMode == InMovementMode;
}

bool UTWBCharacterMovementComponent::IsWithinSprintForwardCone() const
{
	const FVector Input2D = Acceleration.GetSafeNormal2D();
	if (Input2D.IsNearlyZero())
	{
		return false;
	}

	FVector Forward2D = UpdatedComponent ? UpdatedComponent->GetForwardVector() : FVector::ForwardVector;
	Forward2D.Z = 0.f;
	Forward2D = Forward2D.GetSafeNormal();
	if (Forward2D.IsNearlyZero())
	{
		return false;
	}

	constexpr float SprintMinDot = 0.5f; // cos(60 deg)
	return FVector::DotProduct(Input2D, Forward2D) >= SprintMinDot;
}

#pragma endregion
