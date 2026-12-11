// Mutators: optional rule tweaks that can be stacked in any mix for a match.

#pragma once

#include "CoreMinimal.h"
#include "UObject/Object.h"
#include "BRTypes.h"
#include "BRMutator.generated.h"

class ABRGameMode;
class AShooterWeapon;

/**
 *  Base class for a mutator. The game mode creates one of each active mutator
 *  at match start and calls these hooks. Add a new mutator by subclassing this
 *  and listing it in ABRGameMode::GetMutatorRegistry().
 */
UCLASS(Abstract)
class BOMBINGRUN_API UBRMutator : public UObject
{
	GENERATED_BODY()

public:

	/** Short name used in match options, e.g. ?Mutators=LowGravity,Instagib */
	virtual FString GetMutatorName() const PURE_VIRTUAL(UBRMutator::GetMutatorName, return FString(););

	/** Name shown in the match setup menu */
	virtual FText GetDisplayName() const { return FText::FromString(GetMutatorName()); }

	/** One line describing what it does, shown in the match setup menu */
	virtual FText GetDescription() const { return FText::GetEmpty(); }

	/** Change gravity, jumps, air control, damage... */
	virtual void ModifyTuning(FBRGameplayTuning& Tuning) const {}

	/** Change the weapons each player spawns with (first one is equipped) */
	virtual void ModifyStartingWeapons(const ABRGameMode* GameMode, TArray<TSubclassOf<AShooterWeapon>>& Weapons) const {}
};

/** Floaty jumps and long throws */
UCLASS()
class BOMBINGRUN_API UBRMutator_LowGravity : public UBRMutator
{
	GENERATED_BODY()
public:
	virtual FString GetMutatorName() const override { return TEXT("LowGravity"); }
	virtual FText GetDisplayName() const override { return NSLOCTEXT("BRMutator", "LowGravityName", "Low Gravity"); }
	virtual FText GetDescription() const override { return NSLOCTEXT("BRMutator", "LowGravityDesc", "Floaty jumps and long throws"); }
	virtual void ModifyTuning(FBRGameplayTuning& Tuning) const override { Tuning.GravityScale *= 0.35f; }
};

/** Up to four jumps before landing */
UCLASS()
class BOMBINGRUN_API UBRMutator_QuadJump : public UBRMutator
{
	GENERATED_BODY()
public:
	virtual FString GetMutatorName() const override { return TEXT("QuadJump"); }
	// keeps its old short name "QuadJump" so saved setups still work
	virtual FText GetDisplayName() const override { return NSLOCTEXT("BRMutator", "QuadJumpName", "Multi Jump"); }
	virtual FText GetDescription() const override { return NSLOCTEXT("BRMutator", "QuadJumpDesc", "Jump again in mid-air (how many times is set under Rules)"); }
	virtual void ModifyTuning(FBRGameplayTuning& Tuning) const override { Tuning.MaxJumps = 4; }
};

/** Full steering in mid-air */
UCLASS()
class BOMBINGRUN_API UBRMutator_AirControl : public UBRMutator
{
	GENERATED_BODY()
public:
	virtual FString GetMutatorName() const override { return TEXT("AirControl"); }
	virtual FText GetDisplayName() const override { return NSLOCTEXT("BRMutator", "AirControlName", "Air Control"); }
	virtual FText GetDescription() const override { return NSLOCTEXT("BRMutator", "AirControlDesc", "Full steering in mid-air"); }
	virtual void ModifyTuning(FBRGameplayTuning& Tuning) const override { Tuning.AirControl = 1.0f; }
};

/** Everyone gets a one-shot beam rifle and nothing else */
UCLASS()
class BOMBINGRUN_API UBRMutator_Instagib : public UBRMutator
{
	GENERATED_BODY()
public:
	virtual FString GetMutatorName() const override { return TEXT("Instagib"); }
	virtual FText GetDisplayName() const override { return NSLOCTEXT("BRMutator", "InstagibName", "Instagib"); }
	virtual FText GetDescription() const override { return NSLOCTEXT("BRMutator", "InstagibDesc", "One-shot beam rifles only"); }
	virtual void ModifyStartingWeapons(const ABRGameMode* GameMode, TArray<TSubclassOf<AShooterWeapon>>& Weapons) const override;
};

/** Adds the teleport-disc gun */
UCLASS()
class BOMBINGRUN_API UBRMutator_TeleportDisc : public UBRMutator
{
	GENERATED_BODY()
public:
	virtual FString GetMutatorName() const override { return TEXT("TeleportDisc"); }
	virtual FText GetDisplayName() const override { return NSLOCTEXT("BRMutator", "TeleportDiscName", "Teleport Disc"); }
	virtual FText GetDescription() const override { return NSLOCTEXT("BRMutator", "TeleportDiscDesc", "Throw a disc and teleport to it"); }
	virtual void ModifyStartingWeapons(const ABRGameMode* GameMode, TArray<TSubclassOf<AShooterWeapon>>& Weapons) const override;
};
