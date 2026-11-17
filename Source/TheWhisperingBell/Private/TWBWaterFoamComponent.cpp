// Fill out your copyright notice in the Description page of Project Settings.


#include "TWBWaterFoamComponent.h"

#include "TWBCharacterMovementComponent.h"
#include "GameFramework/Character.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Components/SkeletalMeshComponent.h"
#include "PhysicsEngine/PhysicsAsset.h"
#include "PhysicsEngine/SkeletalBodySetup.h"
#include "PhysicsEngine/BodySetup.h"

UTWBWaterFoamComponent::UTWBWaterFoamComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostPhysics;  // after the character moved this frame
	SetUsingAbsoluteLocation(true);  // we place it ourselves at the water surface
	SetUsingAbsoluteRotation(true);  // always flat
	SetCollisionEnabled(ECollisionEnabled::NoCollision);
	SetGenerateOverlapEvents(false);
	CastShadow = false;
	bReceivesDecals = false;
	SetCanEverAffectNavigation(false);
	SetHiddenInGame(true);
}

void UTWBWaterFoamComponent::BeginPlay()
{
	Super::BeginPlay();
	// Purely visual: nothing to do on a dedicated server (nobody sees it there).
	if (GetNetMode() == NM_DedicatedServer)
	{
		SetComponentTickEnabled(false);
		SetHiddenInGame(true);
		return;
	}
	if (GetMaterial(0))
	{
		FoamMID = CreateAndSetMaterialInstanceDynamic(0);
	}
}

void UTWBWaterFoamComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	const ACharacter* Character = Cast<ACharacter>(GetOwner());
	const UTWBCharacterMovementComponent* Movement = Character ? Cast<UTWBCharacterMovementComponent>(Character->GetCharacterMovement()) : nullptr;
	if (!Movement)
	{
		return;
	}

	// Visible while the waterline crosses the body: above the feet and below the top of the head.
	float SurfaceZ = 0.f;
	bool bWanted = false;
	const FVector Location = Character->GetActorLocation();
	const float HalfHeight = Movement->GetStandingCapsuleHalfHeight();
	if (Movement->GetWaterSurfaceZ(SurfaceZ))
	{
		const float Feet = Location.Z - HalfHeight;
		const float Head = Location.Z + HalfHeight;
		bWanted = SurfaceZ > Feet + 2.f && SurfaceZ < Head - HideBelowHeadMargin;
	}
	Amount = FMath::FInterpConstantTo(Amount, bWanted ? 1.f : 0.f, DeltaTime, FadeSpeed);
	if (Amount <= 0.f)
	{
		SetHiddenInGame(true);
		return;
	}
	SetHiddenInGame(false);

	// Flat on the water, centred on the character.
	if (bWanted)
	{
		SetWorldLocationAndRotation(FVector(Location.X, Location.Y, SurfaceZ + SurfaceOffset), FRotator::ZeroRotator);
		const float Scale = 2.f * FoamRadius / FMath::Max(MeshSize, 1.f);
		SetWorldScale3D(FVector(Scale, Scale, 1.f));
	}

	if (FoamMID)
	{
		const FVector Velocity2D(Movement->Velocity.X, Movement->Velocity.Y, 0.f);
		const float Speed = Velocity2D.Size();
		const FVector Dir = Speed > 1.f ? Velocity2D / Speed : FVector::ZeroVector;
		FoamMID->SetScalarParameterValue(TEXT("FoamAmount"), Amount);
		FoamMID->SetScalarParameterValue(TEXT("FoamSpeed"), FMath::Clamp(Speed / FMath::Max(FullSpeed, 1.f), 0.f, 1.f));
		FoamMID->SetVectorParameterValue(TEXT("FoamDir"), FLinearColor(Dir.X, Dir.Y, 0.f, 0.f));
		FoamMID->SetScalarParameterValue(TEXT("FoamDepth"), FMath::Clamp((SurfaceZ - (Location.Z - HalfHeight)) / FMath::Max(2.f * HalfHeight, 1.f), 0.f, 1.f));
		if (bWanted)
		{
			UpdateBodySegments(Character, SurfaceZ);
		}
	}
}

void UTWBWaterFoamComponent::UpdateBodySegments(const ACharacter* Character, float SurfaceZ)
{
	struct FSegment
	{
		FVector A, B;
		float Radius;
		float Gap;  // how far the capsule's surface is from the water plane (<= 0: it crosses it)
	};
	TArray<FSegment, TInlineAllocator<32>> Segments;

	const USkeletalMeshComponent* Mesh = Character->GetMesh();
	const UPhysicsAsset* Physics = Mesh ? Mesh->GetPhysicsAsset() : nullptr;
	if (Physics && BodyCapsuleReach > 0.f)
	{
		for (const TObjectPtr<USkeletalBodySetup>& Body : Physics->SkeletalBodySetups)
		{
			if (!Body)
			{
				continue;
			}
			const int32 BoneIndex = Mesh->GetBoneIndex(Body->BoneName);
			if (BoneIndex == INDEX_NONE)
			{
				continue;
			}
			const FTransform BoneTM = Mesh->GetBoneTransform(BoneIndex);
			const float Scale = BoneTM.GetMaximumAxisScale();
			auto Add = [&](const FVector& A, const FVector& B, float Radius)
			{
				// Distance of the segment to the plane, minus the radius.
				const float MinZ = FMath::Min(A.Z, B.Z), MaxZ = FMath::Max(A.Z, B.Z);
				const float SegGap = SurfaceZ < MinZ ? MinZ - SurfaceZ : (SurfaceZ > MaxZ ? SurfaceZ - MaxZ : 0.f);
				const float Gap = SegGap - Radius;
				if (Gap <= BodyCapsuleReach)
				{
					Segments.Add({ A, B, Radius, Gap });
				}
			};
			for (const FKSphylElem& Capsule : Body->AggGeom.SphylElems)
			{
				const FTransform ElemTM = Capsule.GetTransform() * BoneTM;
				const FVector Axis = ElemTM.GetUnitAxis(EAxis::Z) * (0.5f * Capsule.Length * Scale);
				Add(ElemTM.GetLocation() - Axis, ElemTM.GetLocation() + Axis, Capsule.Radius * Scale);
			}
			for (const FKSphereElem& Sphere : Body->AggGeom.SphereElems)
			{
				const FVector Center = BoneTM.TransformPosition(Sphere.Center);
				Add(Center, Center, Sphere.Radius * Scale);
			}
		}
	}

	// Closest to the water first; send the first MaxFoamSegments, mark the rest of the slots unused.
	Segments.Sort([](const FSegment& L, const FSegment& R) { return L.Gap < R.Gap; });
	static const FName NamesA[MaxFoamSegments] = { "FoamSegA0", "FoamSegA1", "FoamSegA2", "FoamSegA3", "FoamSegA4", "FoamSegA5", "FoamSegA6", "FoamSegA7" };
	static const FName NamesB[MaxFoamSegments] = { "FoamSegB0", "FoamSegB1", "FoamSegB2", "FoamSegB3", "FoamSegB4", "FoamSegB5", "FoamSegB6", "FoamSegB7" };
	const FVector Origin = GetComponentLocation();
	for (int32 i = 0; i < MaxFoamSegments; ++i)
	{
		const FName& NameA = NamesA[i];
		const FName& NameB = NamesB[i];
		if (Segments.IsValidIndex(i))
		{
			const FVector A = Segments[i].A - Origin, B = Segments[i].B - Origin;
			FoamMID->SetVectorParameterValue(NameA, FLinearColor(A.X, A.Y, A.Z, Segments[i].Radius));
			FoamMID->SetVectorParameterValue(NameB, FLinearColor(B.X, B.Y, B.Z, 0.f));
		}
		else
		{
			FoamMID->SetVectorParameterValue(NameA, FLinearColor(0.f, 0.f, 0.f, -1.f));
			FoamMID->SetVectorParameterValue(NameB, FLinearColor(0.f, 0.f, 0.f, 0.f));
		}
	}
}
