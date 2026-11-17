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

	// Networking: on a listen server, animate other players' characters every frame instead of
	// only when their movement packets arrive (which makes them play in slow motion under lag).
	// Off while a root motion montage plays, so root motion stays in sync with the client's moves.
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Character Movement (Networking)", meta = (AllowPrivateAccess = "true"))
	bool bSmoothRemoteAnimOnListenServer = true;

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
	// Three swim speeds like on land (cm/s): walking = Max Swim Speed (Character Movement: Swimming),
	// running = SwimRunSpeed, sprinting = SwimSprintSpeed (sprint only when swimming roughly forward, as on land).
	// The surface and sewage multipliers below still apply on top.
	UPROPERTY(EditDefaultsOnly, Category = "Swimming") float SwimRunSpeed = 450.f;
	UPROPERTY(EditDefaultsOnly, Category = "Swimming") float SwimSprintSpeed = 600.f;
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

	// Body tilt (cosmetic, the capsule stays upright): under water the whole mesh pitches towards where the
	// camera looks while moving, and goes back upright when still. Applied by ATWBCharacter around a pivot
	// SwimTiltPivotHeight above the capsule centre.
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Tilt") bool bTiltBodyUnderwater = true;
	// Steepest tilt (degrees) up or down.
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Tilt") float SwimTiltMaxPitch = 80.f;
	// How quickly the body follows (higher = snappier).
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Tilt") float SwimTiltSpeed = 4.f;
	// Speed (cm/s) where tilting starts; full tilt at twice this.
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Tilt") float SwimTiltMinSpeed = 40.f;
	// Extra forward lean while moving (degrees), for stroke animations authored upright. 0 if the
	// stroke animation already lies flat. Under water / at the surface separately.
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Tilt") float UnderwaterMoveLean = 0.f;
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Tilt") float SurfaceMoveLean = 0.f;
	// Pivot of the tilt, cm above the capsule centre (0 = middle of the body).
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Tilt") float SwimTiltPivotHeight = 0.f;

	// Smaller capsule while swimming (a lying-down body doesn't fit a tall standing capsule): shrinks around its
	// centre on entering the water, grows back on leaving it once there is room to stand. 0 = off.
	UPROPERTY(EditDefaultsOnly, Category = "Swimming|Capsule") float SwimCapsuleHalfHeight = 50.f;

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
	// Current cosmetic body pitch while swimming (degrees, + = head up). See Swimming|Tilt.
	float SwimBodyPitch = 0.f;
	// Swim capsule: currently shrunk, and the mesh height offset easing out after growing back.
	bool bSwimCapsuleShrunk = false;
	float CapsuleRestoreMeshOffset = 0.f;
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
	virtual void TickCharacterPose(float DeltaTime) override;

protected:
	virtual void UpdateFromCompressedFlags(uint8 Flags) override;
	virtual void UpdateCharacterStateBeforeMovement(float DeltaSeconds) override;
	virtual void UpdateCharacterStateAfterMovement(float DeltaSeconds) override;
	virtual void OnMovementUpdated(float DeltaSeconds, const FVector& OldLocation, const FVector& OldVelocity) override;
	virtual void PhysCustom(float DeltaTime, int32 Iterations) override;
	virtual void PhysSwimming(float DeltaTime, int32 Iterations) override;
	virtual void OnMovementModeChanged(EMovementMode PreviousMovementMode, uint8 PreviousCustomMode) override;

#pragma endregion

private:
	/** True on a listen server for another player's character whose animation we tick every frame ourselves. */
	bool ShouldTickRemoteAnimLocally() const;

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
	void UpdateSwimBodyPitch(float DeltaTime);
	// Swim capsule shrink / grow back (see Swimming|Capsule).
	void UpdateSwimCapsule();
	bool TryRestoreStandingCapsule();
	// Leaving the water where there is floor to stand on: go straight to walking (no falling / landing).
	bool TryWalkOutOfWater();
	// 0..1 surface swim blend from horizontal speed only (usable while the floating flag is being worked out).
	float GetSurfaceSwimSpeedAlpha() const;
	// Half height of the normal standing capsule (scaled). Water depth is always measured with this one,
	// so shrinking the capsule never changes whether the character counts as swimming.
	float GetStandingHalfHeight() const;
	// Floating at the surface, also valid on simulated proxies (for animation / tilt only).
	bool IsAtSurfaceCosmetic() const;
	bool IsSimulatedProxy() const;
	// Surface / sewage slow-down applied on top of the three swim speeds.
	float GetSwimSpeedScale() const;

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
	// (Other players' copies don't run the swim physics; there it is worked out from the height in the water.)
	UFUNCTION(BlueprintPure, Category = "Swimming") bool IsFloatingAtSurface() const { return IsSwimming() && IsAtSurfaceCosmetic(); }
	// True while swimming along the surface (floating and moving). Treading water = floating and not this.
	UFUNCTION(BlueprintPure, Category = "Swimming") bool IsSurfaceSwimming() const { return IsFloatingAtSurface() && Velocity.Size2D() > SurfaceSwimMinSpeed; }
	// 0 = treading water still, 1 = full surface swimming speed. Handy as a blend weight.
	UFUNCTION(BlueprintPure, Category = "Swimming") float GetSurfaceSwimAlpha() const;
	// Swimming at run / sprint speed (same rules as on land). For the animation blueprint.
	UFUNCTION(BlueprintPure, Category = "Swimming") bool IsSwimRunning() const;
	UFUNCTION(BlueprintPure, Category = "Swimming") bool IsSwimSprinting() const;
	// 0 = still, 1 = walk speed, 2 = run speed, 3 = sprint speed (in between while speeding up/slowing down).
	// Handy as a blend space axis: idle tread -> slow stroke -> faster stroke -> sprint stroke.
	UFUNCTION(BlueprintPure, Category = "Swimming") float GetSwimSpeedTier() const;
	// Current body pitch (degrees, + = head up) the character applies to the mesh while swimming.
	UFUNCTION(BlueprintPure, Category = "Swimming") float GetSwimBodyPitch() const { return SwimBodyPitch; }
	UFUNCTION(BlueprintPure, Category = "Swimming") float GetSwimTiltPivotHeight() const { return SwimTiltPivotHeight; }
	// Water surface height at the character (swimming or wading). False when not in / over any water.
	UFUNCTION(BlueprintPure, Category = "Swimming") bool GetWaterSurfaceZ(float& OutSurfaceZ) const;
	// Bottom of the standing capsule (feet), for effects that need the body's height range.
	UFUNCTION(BlueprintPure, Category = "Swimming") float GetStandingCapsuleHalfHeight() const { return GetStandingHalfHeight(); }
	// Extra mesh height (cm) easing to 0 after the capsule grew back, so the body doesn't pop up.
	float GetCapsuleRestoreMeshOffset() const { return CapsuleRestoreMeshOffset; }

#pragma endregion
};
