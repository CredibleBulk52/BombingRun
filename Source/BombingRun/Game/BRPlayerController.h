// Player controller for Bombing Run: the template shooter controller, respawning through the game mode.

#pragma once

#include "CoreMinimal.h"
#include "ShooterPlayerController.h"
#include "BRPlayerController.generated.h"

class UBRPauseMenuWidget;

UCLASS()
class BOMBINGRUN_API ABRPlayerController : public AShooterPlayerController
{
	GENERATED_BODY()

public:

	/** Opens or closes the in-game menu (Esc, or F10 when playing in the editor where Esc stops play) */
	void TogglePauseMenu();
	void ClosePauseMenu();

protected:

	UPROPERTY()
	TObjectPtr<UBRPauseMenuWidget> PauseMenu;

	virtual void SetupInputComponent() override;

	/** Server: our body was removed after dying, ask the game mode for a new one */
	virtual void OnPawnDestroyed(AActor* DestroyedActor) override;
};
