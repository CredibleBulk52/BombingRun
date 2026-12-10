#include "BRPlayerController.h"
#include "BRGameMode.h"
#include "Engine/World.h"

void ABRPlayerController::OnPawnDestroyed(AActor* DestroyedActor)
{
	// don't call the template version: it spawns pawns its own way
	if (!HasAuthority() || IsPendingKillPending())
	{
		return;
	}

	if (ABRGameMode* GM = GetWorld()->GetAuthGameMode<ABRGameMode>())
	{
		// only respawn if we don't already have a new body
		if (GetPawn() == nullptr || GetPawn() == DestroyedActor)
		{
			GM->RestartPlayer(this);
		}
	}
}
