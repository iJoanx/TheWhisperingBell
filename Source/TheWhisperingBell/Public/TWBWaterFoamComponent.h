// Fill out your copyright notice in the Description page of Project Settings.

#pragma once

#include "CoreMinimal.h"
#include "Components/StaticMeshComponent.h"
#include "TWBWaterFoamComponent.generated.h"

class UMaterialInstanceDynamic;

/**
 * Foam around a character at the waterline (wading, treading water, surface swimming).
 * A flat plane kept at the water surface under the owner; its material draws the foam
 * (and the contact line where the plane cuts the body, via Custom Depth).
 * Add it to a character that uses UTWBCharacterMovementComponent and give it a plane mesh + foam material.
 *
 * Material parameters it drives (all optional in the material):
 *   FoamAmount   0..1  fades in/out on entering/leaving the water
 *   FoamSpeed    0..1  horizontal speed relative to FullSpeed (stronger / trailing foam when moving)
 *   FoamDir      (x,y) world direction of travel (for the wake), 0 when still
 *   FoamDepth    0..1  how deep the body is in the water (0 = ankles, 1 = up to the head)
 *   FoamSegA0..7 / FoamSegB0..7  the body's physics capsules near the water, as segment ends (xyz, relative to
 *                this component) with the radius in A.w (< 0 = unused slot), so the foam can hug each limb.
 */
UCLASS(ClassGroup = (Water), meta = (BlueprintSpawnableComponent))
class THEWHISPERINGBELL_API UTWBWaterFoamComponent : public UStaticMeshComponent
{
	GENERATED_BODY()

public:
	UTWBWaterFoamComponent();

	// Radius of the foam area (cm). The plane mesh is scaled to this.
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Water Foam") float FoamRadius = 120.f;
	// Size of the plane mesh at scale 1 (cm, edge length). The engine's /Engine/BasicShapes/Plane is 100.
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Water Foam") float MeshSize = 100.f;
	// Lift above the water surface (cm) so it never z-fights with the water.
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Water Foam") float SurfaceOffset = 1.f;
	// Horizontal speed (cm/s) counted as full speed for FoamSpeed.
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Water Foam") float FullSpeed = 400.f;
	// How fast the foam fades in / out (per second).
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Water Foam") float FadeSpeed = 3.f;
	// Hide once the waterline is this close to the top of the head (cm), e.g. when diving.
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Water Foam") float HideBelowHeadMargin = 5.f;
	// Body capsules (from the mesh's physics asset) within this distance of the water surface (cm) are sent to the
	// material, so the foam follows the legs / torso where they meet the water. 0 = off (plain disc only).
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Water Foam") float BodyCapsuleReach = 40.f;

	static constexpr int32 MaxFoamSegments = 8;

	virtual void BeginPlay() override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	// Collects the physics capsules crossing / near the water plane and pushes them to the material.
	void UpdateBodySegments(const class ACharacter* Character, float SurfaceZ);

	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> FoamMID;
	float Amount = 0.f;
};
