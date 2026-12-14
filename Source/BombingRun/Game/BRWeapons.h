// Bombing Run weapons: ball launcher, instagib beam rifle, teleport-disc gun.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "ShooterWeapon.h"
#include "BRWeapons.generated.h"

class USphereComponent;
class UStaticMeshComponent;
class UProjectileMovementComponent;
class UPointLightComponent;
class UCameraComponent;
class ABRTeleportDisc;

/**
 *  Shown in the carrier's hands while they hold the ball. Its only job is to fire the ball,
 *  which the character handles; this weapon never shoots anything itself.
 */
UCLASS(Abstract)
class BOMBINGRUN_API ABRBallLauncher : public AShooterWeapon
{
	GENERATED_BODY()

protected:
	virtual void FireProjectile(const FVector& TargetLocation) override {}
};

/**
 *  Instant-hit beam rifle for instagib: one hit kills.
 */
UCLASS(Abstract)
class BOMBINGRUN_API ABRBeamWeapon : public AShooterWeapon
{
	GENERATED_BODY()

protected:

	/** Damage per hit (enough to kill anyone) */
	UPROPERTY(EditAnywhere, Category="Beam")
	float BeamDamage = 1000.0f;

	/** How far the beam reaches */
	UPROPERTY(EditAnywhere, Category="Beam", meta=(Units="cm"))
	float BeamRange = 20000.0f;

	/** Server time of the last shot, so the owner's HUD can show the recharge */
	UPROPERTY(Replicated)
	float LastShotServerTime = -100.0f;

	virtual void FireProjectile(const FVector& TargetLocation) override;

public:
	ABRBeamWeapon();
	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

	/** 0 just after a shot, 1 when it can fire again */
	float GetRechargeFraction() const;

protected:
	/** Everyone draws the beam */
	UFUNCTION(NetMulticast, Unreliable)
	void MulticastShowBeam(FVector_NetQuantize Start, FVector_NetQuantize End, uint8 Team);
};

/**
 *  Teleport-disc gun: fire to throw a disc; firing again replaces the one that is out.
 *  The teleport button (see ABRCharacter) moves you to the disc.
 */
UCLASS(Abstract)
class BOMBINGRUN_API ABRDiscLauncher : public AShooterWeapon
{
	GENERATED_BODY()

protected:

	/** Disc to throw */
	UPROPERTY(EditAnywhere, Category="Disc")
	TSubclassOf<ABRTeleportDisc> DiscClass;

	/** The disc currently out in the world (server and owner) */
	UPROPERTY(Replicated)
	TObjectPtr<ABRTeleportDisc> ActiveDisc;

	/** Damage dealt to enemies standing in the teleport path */
	UPROPERTY(EditAnywhere, Category="Disc")
	float TeleportKillDamage = 100000.0f;

	/** Discs you can throw before waiting */
	UPROPERTY(EditAnywhere, Category="Disc", meta=(ClampMin=1))
	int32 MaxCharges = 10;

	/** Time for an empty launcher to refill completely, at a steady rate */
	UPROPERTY(EditAnywhere, Category="Disc", meta=(ClampMin=1, Units="s"))
	float FullRechargeTime = 30.0f;

	/** Charges at ChargeStampTime; the count since then grows at a steady rate (server writes, owner reads) */
	UPROPERTY(Replicated)
	float ChargesAtStamp = 10.0f;

	UPROPERTY(Replicated)
	float ChargeStampTime = 0.0f;

public:
	ABRDiscLauncher();

	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

	ABRTeleportDisc* GetActiveDisc() const { return ActiveDisc; }

	/** Charges right now, with the part-filled next one as the fraction */
	float GetCharges() const;
	int32 GetMaxCharges() const { return MaxCharges; }

	/** Server: move the owner to the disc, killing enemies in the path. Does nothing if no disc is out. */
	void TeleportToDisc();

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void FireProjectile(const FVector& TargetLocation) override;
};

/**
 *  The thrown teleport disc. Enemies can shoot it to destroy it.
 */
UCLASS()
class BOMBINGRUN_API ABRTeleportDisc : public AActor
{
	GENERATED_BODY()

	UPROPERTY(VisibleAnywhere, Category="Components")
	TObjectPtr<USphereComponent> Collision;

	UPROPERTY(VisibleAnywhere, Category="Components")
	TObjectPtr<UStaticMeshComponent> Mesh;

	UPROPERTY(VisibleAnywhere, Category="Components")
	TObjectPtr<UPointLightComponent> Glow;

	UPROPERTY(VisibleAnywhere, Category="Components")
	TObjectPtr<UProjectileMovementComponent> Movement;

	/** What the thrower sees when looking through the disc */
	UPROPERTY(VisibleAnywhere, Category="Components")
	TObjectPtr<UCameraComponent> Camera;

	/** Owner's team, for colour and for who may destroy it */
	UPROPERTY(ReplicatedUsing=OnRep_Team)
	uint8 Team = 255;

public:
	ABRTeleportDisc();

	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
	virtual float TakeDamage(float Damage, struct FDamageEvent const& DamageEvent, AController* EventInstigator, AActor* DamageCauser) override;
	virtual void Tick(float DeltaSeconds) override;

	void SetTeam(uint8 InTeam);

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	UFUNCTION()
	void OnRep_Team();

	void ApplyTeamColor();
};

/**
 *  Short-lived glowing line drawn for a beam shot (local only, not replicated).
 */
UCLASS()
class BOMBINGRUN_API ABRBeamEffect : public AActor
{
	GENERATED_BODY()

	UPROPERTY(VisibleAnywhere, Category="Components")
	TObjectPtr<UStaticMeshComponent> Beam;

	float Age = 0.0f;
	float StartThickness = 0.06f;

public:
	ABRBeamEffect();

	void Setup(const FVector& Start, const FVector& End, const FLinearColor& Color);

	virtual void Tick(float DeltaSeconds) override;
};
