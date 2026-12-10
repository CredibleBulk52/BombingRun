#include "BRMutator.h"
#include "BRGameMode.h"
#include "ShooterWeapon.h"

void UBRMutator_Instagib::ModifyStartingWeapons(const ABRGameMode* GameMode, TArray<TSubclassOf<AShooterWeapon>>& Weapons) const
{
	if (GameMode && GameMode->GetInstagibWeaponClass())
	{
		// replace the normal guns, but keep extras added by other mutators (e.g. the disc gun)
		Weapons.RemoveAll([GameMode](const TSubclassOf<AShooterWeapon>& Weapon) { return Weapon == GameMode->GetDefaultWeaponClass(); });
		Weapons.Insert(GameMode->GetInstagibWeaponClass(), 0);
	}
}

void UBRMutator_TeleportDisc::ModifyStartingWeapons(const ABRGameMode* GameMode, TArray<TSubclassOf<AShooterWeapon>>& Weapons) const
{
	if (GameMode && GameMode->GetDiscLauncherClass())
	{
		Weapons.AddUnique(GameMode->GetDiscLauncherClass());
	}
}
