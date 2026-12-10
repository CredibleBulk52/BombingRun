// Player controller for Bombing Run: the template shooter controller, respawning through the game mode.

#pragma once

#include "CoreMinimal.h"
#include "ShooterPlayerController.h"
#include "BRPlayerController.generated.h"

UCLASS()
class BOMBINGRUN_API ABRPlayerController : public AShooterPlayerController
{
	GENERATED_BODY()

protected:

	/** Server: our body was removed after dying, ask the game mode for a new one */
	virtual void OnPawnDestroyed(AActor* DestroyedActor) override;
};
