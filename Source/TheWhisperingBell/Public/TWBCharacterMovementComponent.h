// Fill out your copyright notice in the Description page of Project Settings.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "TWBWaterSubsystem.h"
#include "TWBCharacterMovementComponent.generated.h"

class UMaterialParameterCollection;
class USoundBase;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FTWBEnterWaterSignature, float, ImpactSpeed, ETWBWaterType, WaterType);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FTWBWaterSignature, ETWBWaterType, WaterType);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FTWBSwimStrokeSignature, bool, bAtSurface, ETWBWaterType, WaterType);

UENUM(BlueprintType)
enum ETWBCustomMovementMode : uint8
{
	CMOVE_None UMETA(Hidden),
	CMOVE_Slide UMETA(DisplayName = "Slide"),
	CMOVE_MAX UMETA(Hidden),
};

UCLASS()
class THEWHISPERINGBELL_API UTWBCharacterMovementComponent : public UCharacterMovementComponent
{
	GENERATED_BODY()

#pragma region NetworkPrediction

	// Client prediction payload for run state.
	class FSavedMove_TWB : public FSavedMove_Character
	{
	public:
		enum CompressedFlags
		{
			FLAG_Run			= 0x10,
			FLAG_Sprint			= 0x20,
		};
		
		// Flags
		uint8 Saved_bWantsToRun:1;
		uint8 Saved_bWantsToSprint:1;


		FSavedMove_TWB();

		virtual bool CanCombineWith(const FSavedMovePtr& NewMove, ACharacter* InCharacter, float MaxDelta) const override;
		virtual void Clear() override;
		virtual uint8 GetCompressedFlags() const override;
		virtual void SetMoveFor(ACharacter* C, float InDeltaTime, FVector const& NewAccel, FNetworkPredictionData_Client_Character& ClientData) override;
		virtual void PrepMoveFor(ACharacter* C) override;
	};

	// Client-side move allocator for our saved-move type.
	class FNetworkPredictionData_Client_TWB : public FNetworkPredictionData_Client_Character
	{
	public:
		FNetworkPredictionData_Client_TWB(const UCharacterMovementComponent& ClientMovement);
		typedef FNetworkPredictionData_Client_Character Super;
		virtual FSavedMovePtr AllocateNewMove() override;
	};

#pragma endregion

private:
#pragma region Tuning

	// Movement tuning
	UPROPERTY(EditDefaultsOnly) float MaxRunSpeed = 750.f;
	UPROPERTY(EditDefaultsOnly) float MaxSprintSpeed = 900.f;

	// Slide tuning
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Slide", meta = (AllowPrivateAccess = "true"))
	bool bCanSlide = true;
	UPROPERTY(EditDefaultsOnly) float MinSlideSpeed = 400.f;
	UPROPERTY(EditDefaultsOnly) float MaxSlideSpeed = 400.f;
	UPROPERTY(EditDefaultsOnly) float SlideEnterImpulse = 400.f;
	UPROPERTY(EditDefaultsOnly) float SlideGravityForce = 4000.f;
	UPROPERTY(EditDefaultsOnly) float SlideFrictionFactor = 0.06f;
	UPROPERTY(EditDefaultsOnly) float BrakingDecelerationSliding = 1000.f;
	UPROPERTY(EditDefaultsOnly) float SlideViewYawLimitDegrees = 80.f;

	// Swimming tuning (water = static mesh components tagged Water_Sea / Water_Sewage)
	// How much of the capsule must be under water to start swimming, and below which it stops again.
	UPROPERTY(EditDefaultsOnly, Category = "Swimming") float SwimEnterImmersion = 0.6f;
	UPROPERTY(EditDefaultsOnly, Category = "Swimming") float SwimExitImmersion = 0.35f;
	// How far below a surface still counts as inside that water.
	UPROPERTY(EditDefaultsOnly, Category = "Swimming") float SeaMaxDepth = 100000.f;
	UPROPERTY(EditDefaultsOnly, Category = "Swimming") float SewageMaxDepth = 400.f;
	// Sprint while swimming multiplies Max Swim Speed by this.
	UPROPERTY(EditDefaultsOnly, Category = "Swimming") float SwimSprintMultiplier = 1.6f;
	// Sewage is thicker: slower and with more drag.
	UPROPERTY(EditDefaultsOnly, Category = "Swimming") float SewageSwimSpeedMultiplier = 0.75f;
	// Water drag: higher = stops and turns faster, less gliding.
	UPROPERTY(EditDefaultsOnly, Category = "Swimming") float SeaFluidFriction = 2.5f;
	UPROPERTY(EditDefaultsOnly, Category = "Swimming") float SewageFluidFriction = 3.5f;
	// Jump works while swimming when at most this much of the capsule is under water (i.e. at the surface).
	UPROPERTY(EditDefaultsOnly, Category = "Swimming") float SurfaceJumpImmersion = 0.85f;
	// Forward input swims where the camera looks (dive by looking down). Jump = up, crouch = down.
	UPROPERTY(EditDefaultsOnly, Category = "Swimming") bool bSwimFollowsCamera = true;
	// Collection the underwater post-process materials read (SeaUnderwater, SewageUnderwater, UnderwaterDepth).
	UPROPERTY(EditDefaultsOnly, Category = "Swimming") TSoftObjectPtr<UMaterialParameterCollection> WaterParameters;

	// Floating at the surface: near the top of the water the character settles upright, treading water,
	// with the eyes (camera) SurfaceEyeClearance above the water. Dive by looking down past SurfaceDiveAngle
	// while swimming forward, or with crouch. Jump at the surface leaps out as before.
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Surface") bool bFloatAtSurface = true;
	// How far above the water the eyes (BaseEyeHeight) sit while floating (cm).
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Surface") float SurfaceEyeClearance = 25.f;
	// Coming up from below: within this distance under the floating height you're carried up to float (cm).
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Surface") float SurfaceCatchDepth = 150.f;
	// How quickly the floating height is reached (1/s). Higher = snappier, lower = softer bob.
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Surface") float SurfaceSettleRate = 4.f;
	// Look down more than this (degrees) while swimming forward to dive from the surface.
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Surface") float SurfaceDiveAngle = 30.f;
	// A gentle bob while floating: height (cm) and speed (cycles per second). 0 height = none.
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Surface") float SurfaceBobHeight = 2.f;
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Surface") float SurfaceBobRate = 0.4f;
	// Jumping while floating at the surface is always allowed and this much stronger (to get out onto edges).
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Surface") float SurfaceJumpBoost = 1.25f;
	// Surface swimming (moving while at the surface): speed relative to Max Swim Speed, and how high the eyes
	// stay above the water while stroking (lower than treading water; blends with speed).
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Surface") float SurfaceSwimSpeedMultiplier = 0.85f;
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Surface") float SurfaceSwimEyeClearance = 12.f;
	// Horizontal speed (cm/s) above which floating counts as surface swimming (for the animation).
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Surface") float SurfaceSwimMinSpeed = 40.f;

	// Wading: where the floor is close enough to stand on, walk (slowed) instead of swimming.
	// Water up to this deep (surface to floor, cm) can be stood in.
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Wading") float MaxWadeDepth = 120.f;
	// Once swimming, the water must be this much shallower again before standing up (avoids flip-flopping).
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Wading") float WadeHysteresis = 15.f;
	// Walking speed in water reaching up to the chest is multiplied by this (less in shallower water).
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Wading") float WadeSpeedMultiplier = 0.6f;

	// Entering water from a jump or fall: keep this much of the downward speed, and never sink faster than
	// EntryMaxSinkSpeed, so the character dips under briefly and comes back up instead of plunging deep.
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Entry") float EntryVerticalKeep = 0.35f;
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Entry") float EntryMaxSinkSpeed = 250.f;
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Entry") float EntryHorizontalKeep = 0.7f;

	// Sounds (all optional; each also has a Blueprint event below). Played at the character.
	// Splash on entering the water; louder the harder the impact (full volume at EnterSoundFullSpeed).
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Sound") TObjectPtr<USoundBase> EnterWaterSound;
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Sound") float EnterSoundFullSpeed = 900.f;
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Sound") TObjectPtr<USoundBase> ExitWaterSound;
	// Head comes out of / goes under the water (e.g. a gasp, a muffled plunge).
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Sound") TObjectPtr<USoundBase> SurfacedSound;
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Sound") TObjectPtr<USoundBase> SubmergedSound;
	// Strokes, like footsteps: one every SurfaceStrokeDistance / UnderwaterStrokeDistance travelled (cm).
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Sound") TObjectPtr<USoundBase> SurfaceStrokeSound;
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Sound") TObjectPtr<USoundBase> UnderwaterStrokeSound;
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Sound") float SurfaceStrokeDistance = 140.f;
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Sound") float UnderwaterStrokeDistance = 180.f;
	// Quiet paddling while floating still: one every TreadSoundInterval seconds.
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Sound") TObjectPtr<USoundBase> TreadWaterSound;
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Sound") float TreadSoundInterval = 1.6f;
	// Volume of the water sounds in sewage relative to the sea.
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Sound") float SewageSoundVolume = 0.8f;

public:
	// Blueprint events (fire on every machine that simulates the character, once per frame).
	UPROPERTY(BlueprintAssignable, Category = "Swimming") FTWBEnterWaterSignature OnEnterWater;
	UPROPERTY(BlueprintAssignable, Category = "Swimming") FTWBWaterSignature OnExitWater;
	UPROPERTY(BlueprintAssignable, Category = "Swimming") FTWBWaterSignature OnSurfaced;
	UPROPERTY(BlueprintAssignable, Category = "Swimming") FTWBWaterSignature OnSubmerged;
	UPROPERTY(BlueprintAssignable, Category = "Swimming") FTWBSwimStrokeSignature OnSwimStroke;
	UPROPERTY(BlueprintAssignable, Category = "Swimming") FTWBWaterSignature OnTreadWater;
private:

#pragma endregion

#pragma region RuntimeState

	// Runtime state
	bool Safe_bWantsToRun = false;
	bool Safe_bWantsToSprint = false;
	bool bSavedOrientRotationToMovement = true;
	bool bSavedUseControllerDesiredRotation = false;
	bool bHasSavedRotationPolicy = false;

	// Water under/around the capsule, cached per location (GetPhysicsVolume is asked many times per move).
	mutable bool bHasCachedWater = false;
	mutable FVector CachedWaterLocation = FVector::ZeroVector;
	mutable FTWBWaterQuery CachedWater;
	mutable float CachedImmersion = 0.f;

	// Floating at the surface this frame (set by PhysSwimming, read by input shaping and the animation).
	bool bFloatingAtSurface = false;
	float SurfaceBobTime = 0.f;
	// Depth of the water at the cached location (surface to floor, cm; < 0 = no floor found within wading reach).
	mutable float CachedFloorDepth = -1.f;
	// Water events / sounds bookkeeping (cosmetic, per frame).
	bool bWasSwimming = false;
	bool bWasHeadUnder = false;
	bool bJumpedFromSurface = false;
	float LastEntrySpeed = 0.f;
	float StrokeDistance = 0.f;
	float TreadTimer = 0.f;
	ETWBWaterType LastWaterType = ETWBWaterType::NoWater;

	// Last values pushed to the water parameter collection (local player only).
	float LastSeaUnderwater = -1.f;
	float LastSewageUnderwater = -1.f;

#pragma endregion

public:
	UTWBCharacterMovementComponent();

#pragma region Overrides

	// UCharacterMovementComponent overrides
public:
	virtual FNetworkPredictionData_Client* GetPredictionData_Client() const override;
	virtual bool CanAttemptJump() const override;
	virtual bool IsMovingOnGround() const override;
	virtual bool CanCrouchInCurrentState() const override;
	virtual float GetMaxSpeed() const override;
	virtual float GetMaxBrakingDeceleration() const override;
	virtual APhysicsVolume* GetPhysicsVolume() const override;
	virtual float ImmersionDepth() const override;
	virtual FVector ConstrainInputAcceleration(const FVector& InputAcceleration) const override;
	virtual bool ShouldRemainVertical() const override;
	virtual void BeginPlay() override;
	virtual void TickComponent(float DeltaTime, enum ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

protected:
	virtual void UpdateFromCompressedFlags(uint8 Flags) override;
	virtual void UpdateCharacterStateBeforeMovement(float DeltaSeconds) override;
	virtual void OnMovementUpdated(float DeltaSeconds, const FVector& OldLocation, const FVector& OldVelocity) override;
	virtual void PhysCustom(float DeltaTime, int32 Iterations) override;
	virtual void PhysSwimming(float DeltaTime, int32 Iterations) override;
	virtual void OnMovementModeChanged(EMovementMode PreviousMovementMode, uint8 PreviousCustomMode) override;

#pragma endregion

private:
#pragma region SlideHelpers

	// Slide mode helpers
	void EnterSlide();
	void ExitSlide();
	bool CanSlide() const;
	void PhysSlide(float DeltaTime, int32 Iterations);
	void ApplySlideViewYawLimit() const;
	bool IsWithinSprintForwardCone() const;

#pragma endregion

#pragma region SwimHelpers

	// Swimming helpers
	UTWBWaterSubsystem* GetWaterSubsystem() const;
	float GetWaterImmersion() const;
	void UpdateUnderwaterView();
	void UpdateWaterEvents(float DeltaTime);
	void PlayWaterSound(USoundBase* Sound, float Volume = 1.f) const;
	bool CanStandInWater() const;

#pragma endregion

#pragma region InputAPI

	// Input/API surface
public:
	UFUNCTION(BlueprintCallable) void RunPressed();
	UFUNCTION(BlueprintCallable) void RunReleased();
	UFUNCTION(BlueprintCallable) void SprintPressed();
	UFUNCTION(BlueprintCallable) void SprintReleased();

	UFUNCTION(BlueprintCallable) void CrouchPressed();
	UFUNCTION(BlueprintCallable) void CrouchReleased();

	UFUNCTION(BlueprintPure) bool IsCustomMovementMode(ETWBCustomMovementMode InCustomMovementMode) const;
	UFUNCTION(BlueprintPure) bool IsMovementMode(EMovementMode InMovementMode) const;

	// Which water the character is in (None when dry). For animation/effects.
	UFUNCTION(BlueprintPure, Category = "Swimming") ETWBWaterType GetWaterType() const;
	// 0..1, how much of the capsule is under water.
	UFUNCTION(BlueprintPure, Category = "Swimming") float GetWaterImmersionAmount() const { return GetWaterImmersion(); }
	// True while floating upright at the surface (treading water). For the animation blueprint.
	UFUNCTION(BlueprintPure, Category = "Swimming") bool IsFloatingAtSurface() const { return IsSwimming() && bFloatingAtSurface; }
	// True while swimming along the surface (floating and moving). Treading water = floating and not this.
	UFUNCTION(BlueprintPure, Category = "Swimming") bool IsSurfaceSwimming() const { return IsFloatingAtSurface() && Velocity.Size2D() > SurfaceSwimMinSpeed; }
	// 0 = treading water still, 1 = full surface swimming speed. Handy as a blend weight.
	UFUNCTION(BlueprintPure, Category = "Swimming") float GetSurfaceSwimAlpha() const;

#pragma endregion
};
