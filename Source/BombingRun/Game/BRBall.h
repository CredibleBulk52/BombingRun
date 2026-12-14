// The match ball: picked up by touching it, carried, thrown, dropped on death.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "BRBall.generated.h"

class USphereComponent;
class UStaticMeshComponent;
class UProjectileMovementComponent;
class UPointLightComponent;
class UFXSystemAsset;
class UFXSystemComponent;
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

	/** How hard a pass steers toward the teammate it was thrown to */
	UPROPERTY(EditAnywhere, Category="Ball|Pass", meta=(Units="cm/s^2"))
	float PassHomingAcceleration = 3200.0f;

	/** A pass stops steering once it is flying this far off the line to its teammate (too steep an arc, or it overshot) */
	UPROPERTY(EditAnywhere, Category="Ball|Pass", meta=(Units="deg"))
	float PassMaxTrackAngle = 55.0f;

	/** After a throw, the thrower can't catch their own ball for this long */
	UPROPERTY(EditAnywhere, Category="Ball", meta=(Units="s"))
	float ThrowerPickupDelay = 0.6f;

	/** Where the (hidden) ball rides relative to the carrier; the carrier wears the aura instead */
	UPROPERTY(EditAnywhere, Category="Ball")
	FVector CarryOffset = FVector(0.0f, 0.0f, 0.0f);

	/** Collision radius of the ball. 34 cm (was 28) so throw-ins through the goal rim are a little harder. */
	UPROPERTY(EditAnywhere, Category="Ball", meta=(Units="cm", ClampMin=10))
	float BallRadius = 34.0f;

	/** The loose ball's look: a Niagara system from the Energy Balls pack (each map's ball can pick its own) */
	UPROPERTY(EditAnywhere, Category="Ball|Look")
	TSoftObjectPtr<UFXSystemAsset> BallEffect;

	/** Effect scale for the loose ball; 0.37 makes NS_BR_FireBall3's molten core fill the 34 cm collision */
	UPROPERTY(EditAnywhere, Category="Ball|Look")
	float BallEffectScale = 0.37f;

	/** What the carrier wears while holding the ball: the same effect, recoloured by a User.TeamTint colour */
	UPROPERTY(EditAnywhere, Category="Ball|Look")
	TSoftObjectPtr<UFXSystemAsset> CarrierAuraEffect;

	/** Aura scale and offset from the carrier's capsule centre (taller than wide, so it wraps the body) */
	UPROPERTY(EditAnywhere, Category="Ball|Look")
	FVector CarrierAuraScale = FVector(0.85f, 0.85f, 1.05f);

	UPROPERTY(EditAnywhere, Category="Ball|Look")
	FVector CarrierAuraOffset = FVector(0.0f, 0.0f, 0.0f);

	/** Hide the aura from the carrier's own first-person camera (it would fill their screen) */
	UPROPERTY(EditAnywhere, Category="Ball|Look")
	bool bHideAuraFromCarrier = true;

	/** The loose ball's effect, created at BeginPlay (null on a dedicated server or if the asset is missing) */
	UPROPERTY(Transient)
	TObjectPtr<UFXSystemComponent> EnergyEffect;

	/** The aura on the current carrier (owned by the carrier, so it dies with them) */
	UPROPERTY(Transient)
	TObjectPtr<UFXSystemComponent> CarrierAura;

	/** Who is wearing CarrierAura */
	UPROPERTY(Transient)
	TObjectPtr<ABRCharacter> AuraWearer;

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

	/** Teammate a pass is steering toward (server, only while the pass is tracking) */
	TWeakObjectPtr<ABRCharacter> PassTarget;
	FTimerHandle PassTrackTimer;

	/** Server: checks the pass can still see its target, and lets go if not */
	void UpdatePassTracking();
	void StopPassTracking();

	UFUNCTION()
	void OnBallBounce(const FHitResult& ImpactResult, const FVector& ImpactVelocity);

	/** Server time a loose ball will go home (-1 while not loose), so HUDs can show a countdown */
	UPROPERTY(Replicated)
	float ReturnAtServerTime = -1.0f;

public:

	ABRBall();

	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

protected:

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void OnConstruction(const FTransform& Transform) override;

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
	float MinShotPush = 700.0f;

	UPROPERTY(EditAnywhere, Category="Ball", meta=(Units="cm/s"))
	float MaxShotPush = 2600.0f;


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

	/** Creates a Niagara component for an effect asset (by reflection: this module has no Niagara dependency) */
	UFXSystemComponent* MakeEffectComponent(UObject* Outer, UFXSystemAsset* Effect, bool bWithUserParameters = false) const;

	/** Puts the team-tinted aura on the carrier, or takes it off (visual only, runs on every machine) */
	void UpdateCarrierAura();

	/** Server: make the ball loose with the given velocity */
	void Release(const FVector& StartLocation, const FVector& Velocity, bool bIsThrow, ABRCharacter* Thrower);

public:

	/** Server: try to give the ball to this character. Returns true on success. */
	bool TryPickup(ABRCharacter* Character);

	/** Server: the carrier throws the ball where they are aiming */
	void Throw();

	/** Server: the carrier passes to a teammate; the ball steers toward them until it hits something or the arc gets too steep */
	void Pass(ABRCharacter* Target);

	/** Server: the carrier lets go (e.g. they died) */
	void Drop();

	/** Server: send the ball back to the centre */
	void ReturnHome();

	/** Server: return timer settings come from the match rules */
	void SetReturnTime(float Seconds) { ReturnTime = Seconds; }

	/** Server: apply gravity scale from tuning */
	void SetGravityScale(float Scale);

	EBRBallState GetBallState() const { return BallState; }
	float GetReturnAtServerTime() const { return ReturnAtServerTime; }
	float GetReturnTime() const { return ReturnTime; }
	ABRCharacter* GetCarrier() const { return Carrier; }
	bool IsThrownInFlight() const { return bThrownInFlight; }
	uint8 GetLastThrowerTeam() const { return LastThrowerTeam; }
	ABRCharacter* GetLastThrower() const { return LastThrower; }
};
