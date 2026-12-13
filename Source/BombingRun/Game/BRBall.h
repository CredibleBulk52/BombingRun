// The match ball: picked up by touching it, carried, thrown, dropped on death.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "BRBall.generated.h"

class USphereComponent;
class UStaticMeshComponent;
class UProjectileMovementComponent;
class UPointLightComponent;
class ABRCharacter;

UENUM(BlueprintType)
enum class EBRBallState : uint8
{
	/** Sitting at its spawn point in the middle of the arena */
	Home,
	/** Held by a player */
	Carried,
	/** Thrown or dropped, out in the world */
	Loose
};

UCLASS()
class BOMBINGRUN_API ABRBall : public AActor
{
	GENERATED_BODY()

	/** Collision sphere; the ball's root */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Components", meta=(AllowPrivateAccess="true"))
	TObjectPtr<USphereComponent> Collision;

	/** What the ball looks like */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Components", meta=(AllowPrivateAccess="true"))
	TObjectPtr<UStaticMeshComponent> Mesh;

	/** Glow so it's easy to spot */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Components", meta=(AllowPrivateAccess="true"))
	TObjectPtr<UPointLightComponent> Glow;

	/** Flight and bouncing when thrown */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Components", meta=(AllowPrivateAccess="true"))
	TObjectPtr<UProjectileMovementComponent> Movement;

protected:

	/** How fast the ball leaves the thrower's hands */
	UPROPERTY(EditAnywhere, Category="Ball", meta=(Units="cm/s"))
	float ThrowSpeed = 2200.0f;

	/** Extra upward push on a throw so it arcs nicely */
	UPROPERTY(EditAnywhere, Category="Ball", meta=(Units="cm/s"))
	float ThrowUpBoost = 250.0f;

	/** After a throw, the thrower can't catch their own ball for this long */
	UPROPERTY(EditAnywhere, Category="Ball", meta=(Units="s"))
	float ThrowerPickupDelay = 0.6f;

	/** Where the ball sits relative to the carrier */
	UPROPERTY(EditAnywhere, Category="Ball")
	FVector CarryOffset = FVector(40.0f, 25.0f, 10.0f);

	/** Current state */
	UPROPERTY(ReplicatedUsing=OnRep_BallState, BlueprintReadOnly, Category="Ball")
	EBRBallState BallState = EBRBallState::Home;

	/** Who is holding it (if Carried) */
	UPROPERTY(ReplicatedUsing=OnRep_BallState, BlueprintReadOnly, Category="Ball")
	TObjectPtr<ABRCharacter> Carrier;

	/** Who threw it last (if Loose) */
	UPROPERTY(Replicated, BlueprintReadOnly, Category="Ball")
	TObjectPtr<ABRCharacter> LastThrower;

	/** Team of the last thrower, kept even if the thrower dies */
	UPROPERTY(Replicated, BlueprintReadOnly, Category="Ball")
	uint8 LastThrowerTeam = 255;

	/** True while a deliberate throw is in flight (only throws can score a throw-in) */
	UPROPERTY(Replicated, BlueprintReadOnly, Category="Ball")
	bool bThrownInFlight = false;

	/** Where the ball returns to */
	FTransform HomeTransform;

	/** World time of the last throw (server) */
	float LastThrowTime = -100.0f;

	/** Seconds before a loose ball returns home */
	float ReturnTime = 30.0f;

	FTimerHandle ReturnTimer;

public:

	ABRBall();

	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

protected:

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	/** Falling off the map sends the ball home instead of deleting it */
	virtual void FellOutOfWorld(const class UDamageType& DmgType) override;

public:
	/** Shots knock a loose ball off course */
	virtual float TakeDamage(float Damage, struct FDamageEvent const& DamageEvent, AController* EventInstigator, AActor* DamageCauser) override;

protected:
	/** Speed a shot adds to a loose ball, per point of damage (capped below) */
	UPROPERTY(EditAnywhere, Category="Ball")
	float ShotPushPerDamage = 30.0f;

	UPROPERTY(EditAnywhere, Category="Ball", meta=(Units="cm/s"))
	float MinShotPush = 400.0f;

	UPROPERTY(EditAnywhere, Category="Ball", meta=(Units="cm/s"))
	float MaxShotPush = 1500.0f;


	UFUNCTION()
	void OnBallOverlap(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);

	UFUNCTION()
	void OnBallStopped(const FHitResult& ImpactResult);

	UFUNCTION()
	void OnRep_BallState();

	/** Turns physics/collision on or off to match the current state, on any machine */
	void UpdateStatePresentation();

	// swaps the plain sphere for the energy ball effect (visual only)
	void AttachEnergyEffect();

	/** Server: make the ball loose with the given velocity */
	void Release(const FVector& StartLocation, const FVector& Velocity, bool bIsThrow, ABRCharacter* Thrower);

public:

	/** Server: try to give the ball to this character. Returns true on success. */
	bool TryPickup(ABRCharacter* Character);

	/** Server: the carrier throws the ball where they are aiming */
	void Throw();

	/** Server: the carrier lets go (e.g. they died) */
	void Drop();

	/** Server: send the ball back to the centre */
	void ReturnHome();

	/** Server: return timer settings come from the match rules */
	void SetReturnTime(float Seconds) { ReturnTime = Seconds; }

	/** Server: apply gravity scale from tuning */
	void SetGravityScale(float Scale);

	EBRBallState GetBallState() const { return BallState; }
	ABRCharacter* GetCarrier() const { return Carrier; }
	bool IsThrownInFlight() const { return bThrownInFlight; }
	uint8 GetLastThrowerTeam() const { return LastThrowerTeam; }
	ABRCharacter* GetLastThrower() const { return LastThrower; }
};
