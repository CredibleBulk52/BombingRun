// Simple gameplay pieces for arena maps: lethal hazard zones, jump pads and glowing team-colour markers.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "BRArenaActors.generated.h"

class UBoxComponent;
class UStaticMeshComponent;

/** Gives a mesh a flat glowing colour (uses the M_BRGlow material's "Color" parameter) */
namespace BRGlow
{
	void Apply(UStaticMeshComponent* Mesh, const FLinearColor& Color, float Brightness);
}

/** A box that instantly kills any player who touches it, and sends a loose ball home */
UCLASS()
class BOMBINGRUN_API ABRHazardVolume : public AActor
{
	GENERATED_BODY()

	UPROPERTY(VisibleAnywhere, Category="Components")
	TObjectPtr<UBoxComponent> KillZone;

	/** Glowing sheet on top of the zone so players can see it */
	UPROPERTY(VisibleAnywhere, Category="Components")
	TObjectPtr<UStaticMeshComponent> Surface;

public:

	ABRHazardVolume();

	/** Size of the zone in cm (full width, depth, height) */
	UPROPERTY(EditAnywhere, Category="Hazard")
	FVector Size = FVector(400.0f, 400.0f, 200.0f);

	UPROPERTY(EditAnywhere, Category="Hazard")
	FLinearColor Color = FLinearColor(1.0f, 0.35f, 0.05f);

	virtual void OnConstruction(const FTransform& Transform) override;

protected:

	virtual void BeginPlay() override;

	void UpdateShape();

	UFUNCTION()
	void OnOverlap(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);
};

/** Invisible box that notes which route a player went through, for timing routes in playtests */
UCLASS()
class BOMBINGRUN_API ABRRouteTag : public AActor
{
	GENERATED_BODY()

	UPROPERTY(VisibleAnywhere, Category="Components")
	TObjectPtr<UBoxComponent> Zone;

public:

	ABRRouteTag();

	UPROPERTY(EditAnywhere, Category="Route")
	FVector Size = FVector(400.0f, 400.0f, 400.0f);

	UPROPERTY(EditAnywhere, Category="Route")
	FName RouteName;

	virtual void OnConstruction(const FTransform& Transform) override;

protected:

	virtual void BeginPlay() override;

	UFUNCTION()
	void OnOverlap(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);
};

/** Throws players in an arc so they land on a target point. Works with any gravity setting. */
UCLASS()
class BOMBINGRUN_API ABRJumpPad : public AActor
{
	GENERATED_BODY()

	UPROPERTY(VisibleAnywhere, Category="Components")
	TObjectPtr<UBoxComponent> Trigger;

	UPROPERTY(VisibleAnywhere, Category="Components")
	TObjectPtr<UStaticMeshComponent> Pad;

public:

	ABRJumpPad();

	/** Where players should land, relative to the pad (drag the diamond in the editor) */
	UPROPERTY(EditAnywhere, Category="Jump Pad", meta=(MakeEditWidget=true))
	FVector Target = FVector(0.0f, 1000.0f, 1000.0f);

	/** How far above the higher of start/target the arc peaks (cm) */
	UPROPERTY(EditAnywhere, Category="Jump Pad", meta=(ClampMin=50))
	float ArcHeight = 300.0f;

	UPROPERTY(EditAnywhere, Category="Jump Pad")
	FLinearColor Color = FLinearColor(0.2f, 1.0f, 0.4f);

	virtual void OnConstruction(const FTransform& Transform) override;

	/** Launch velocity that lands at Target from Start under the given gravity (negative, cm/s²) */
	static FVector SolveLaunch(const FVector& Start, const FVector& End, float GravityZ, float ArcHeight);

protected:

	virtual void BeginPlay() override;

	UFUNCTION()
	void OnOverlap(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);
};

/** A glowing box used as a team marker (banner, stripe) in grey-box maps. No collision. */
UCLASS()
class BOMBINGRUN_API ABRGlowBox : public AActor
{
	GENERATED_BODY()

	UPROPERTY(VisibleAnywhere, Category="Components")
	TObjectPtr<UStaticMeshComponent> Mesh;

public:

	ABRGlowBox();

	UPROPERTY(EditAnywhere, Category="Glow")
	FLinearColor Color = FLinearColor::White;

	UPROPERTY(EditAnywhere, Category="Glow")
	float Brightness = 4.0f;

	virtual void OnConstruction(const FTransform& Transform) override;

protected:

	virtual void BeginPlay() override;
};
