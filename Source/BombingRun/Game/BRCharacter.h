// The Bombing Run player: the template shooter character plus ball carrying and team rules.

#pragma once

#include "CoreMinimal.h"
#include "ShooterCharacter.h"
#include "BRTypes.h"
#include "BRCharacter.generated.h"

class ABRBall;
class UTextRenderComponent;
class AShooterWeapon;
class UInputAction;
class ABRTeleportDisc;

UCLASS()
class BOMBINGRUN_API ABRCharacter : public AShooterCharacter
{
	GENERATED_BODY()

	/** Name tag above the head, coloured by team (hidden from yourself) */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Components", meta=(AllowPrivateAccess="true"))
	TObjectPtr<UTextRenderComponent> NameTag;

protected:

	/** Weapon every player spawns with if the game mode doesn't say otherwise */
	UPROPERTY(EditAnywhere, Category="Bombing Run")
	TSubclassOf<AShooterWeapon> DefaultWeaponClass;

	/** The ball launcher shown while carrying the ball (server spawns it on first pickup) */
	UPROPERTY()
	TObjectPtr<AShooterWeapon> BallLauncher;

	/** Weapon to go back to after letting go of the ball (server) */
	UPROPERTY()
	TObjectPtr<AShooterWeapon> WeaponBeforeBall;

	/** The ball this character is holding, if any */
	UPROPERTY(ReplicatedUsing=OnRep_CarriedBall, BlueprintReadOnly, Category="Bombing Run")
	TObjectPtr<ABRBall> CarriedBall;

	/** Route timer: when this player last picked up the ball (-1 = not timing), and where they went since */
	float RouteStartTime = -1.0f;
	TArray<FName> RouteTrail;

	/** Gravity scale before tuning, remembered so mutators scale from it */
	float BaseGravityScale = 1.0f;

	/** Running speed before tuning */
	float BaseWalkSpeed = 0.0f;

	/** Button that looks through the teleport disc's camera */
	UPROPERTY(EditAnywhere, Category="Input")
	TObjectPtr<UInputAction> DiscViewAction;

	/** Button that teleports to the disc */
	UPROPERTY(EditAnywhere, Category="Input")
	TObjectPtr<UInputAction> TeleportAction;

	/** Who last hurt us and with what, so the kill feed can name them (server) */
	TWeakObjectPtr<AController> LastHitBy;
	TWeakObjectPtr<AActor> LastHitCauser;

	/** Set once this body's death has been counted, so falling after dying doesn't count twice (server) */
	bool bDeathReported = false;

	/** Server: tell the game mode we died (once) */
	void ReportDeath(AController* Killer, AActor* DamageCauser);

	/** Set when the killing blow blows the body apart (instagib, teleport) */
	UPROPERTY(Replicated)
	bool bGibbed = false;

	/** Direction the killing blow came from, for flinging the pieces */
	UPROPERTY(Replicated)
	FVector_NetQuantizeNormal GibDirection;

public:

	ABRCharacter();

	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

protected:

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void OnRep_PlayerState() override;
	virtual void PossessedBy(AController* NewController) override;
	virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;

	/** Look through the disc camera, or back to normal */
	void ToggleDiscView();

	/** Teleport to the disc, if the disc gun is in hand and a disc is out */
	void DoTeleport();

	UFUNCTION(Server, Reliable)
	void ServerTeleport();

	/** Pass aim: while carrying, holding the teleport key locks onto a teammate you can see */
	UPROPERTY(EditAnywhere, Category="Bombing Run|Pass", meta=(Units="deg"))
	float PassLockAngle = 25.0f;

	/** A locked teammate stays locked until they drift this far from your aim */
	UPROPERTY(EditAnywhere, Category="Bombing Run|Pass", meta=(Units="deg"))
	float PassKeepAngle = 35.0f;

	UPROPERTY(EditAnywhere, Category="Bombing Run|Pass", meta=(Units="cm"))
	float PassMaxRange = 6000.0f;

	/** Owning client: pass aim held, and who it is locked onto */
	bool bPassAiming = false;
	TWeakObjectPtr<ABRCharacter> LocalPassTarget;

	/** Server: who the owner has locked, used by the next throw */
	TWeakObjectPtr<ABRCharacter> ServerPassTarget;

	void UpdatePassAim();
	bool IsPassKeyHeld() const;
	ABRCharacter* FindPassTarget(ABRCharacter* Current) const;

	/** Can this teammate be passed to from here (alive, in range, nothing in the way)? */
	bool CanPassTo(const ABRCharacter* Target, const FVector& From) const;

	UFUNCTION(Server, Reliable)
	void ServerSetPassTarget(ABRCharacter* Target);

	/** The disc this player has out, if any (owning client and server) */
	ABRTeleportDisc* GetMyDisc() const;

	/** Gib instead of ragdoll when needed */
	virtual void HandleDeathPresentation() override;

	/** Throws body pieces around (local effect) */
	void SpawnGibs();

	/** No shooting while the scoreboard has the mouse */
	virtual bool CanStartFiring() const override;

	/** While carrying the ball, the fire button throws instead of shooting */
	virtual void HandleStartFiring() override;

	/** No weapon switching while carrying the ball */
	virtual void HandleSwitchWeapon() override;

	/** Server: make this weapon the one in hand */
	void EquipWeapon(AShooterWeapon* Weapon);

	/** Drop the ball when killed */
	virtual void Die() override;

	/** Falling off the map counts as a death */
	virtual void FellOutOfWorld(const class UDamageType& DmgType) override;

	UFUNCTION()
	void OnRep_CarriedBall();

	/** Updates name tag text/colour from the player state */
	void RefreshNameTag();

	/** Team colour on the torso, the player's accent colour on head and legs */
	void RefreshBodyColors();

	/** What the body colours were last set to, so they are only redone when something changes */
	uint8 AppliedColorTeam = 254;
	int32 AppliedAccent = -1;

	/** Mouse sensitivity and invert Y from the player's settings */
	virtual void DoAim(float Yaw, float Pitch) override;

	/** Field of view from the player's settings */
	virtual void NotifyControllerChanged() override;

public:

	/** Team rules (no friendly fire) and damage scaling */
	virtual float TakeDamage(float Damage, struct FDamageEvent const& DamageEvent, AController* EventInstigator, AActor* DamageCauser) override;

	/** Applies gravity/jump/air control/etc from the game state */
	void ApplyTuning(const FBRGameplayTuning& Tuning);

	/** True if this character is allowed to grab the ball right now */
	bool CanPickUpBall() const;

	ABRBall* GetCarriedBall() const { return CarriedBall; }

	/** Owning client: holding pass aim while carrying, and the teammate locked (may be null) */
	bool IsPassAiming() const { return bPassAiming; }
	ABRCharacter* GetPassTarget() const { return LocalPassTarget.Get(); }
	void SetCarriedBall(ABRBall* Ball);

	/** Route timer (server): remember a route this player passed through since picking up the ball */
	void NoteRoute(FName Route);

	/** Route timer (server): "Upper > GoalRoof, 9.4 s" since the last ball pickup, or empty if not timing */
	FString GetRouteReport() const;
};
