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

	/** Puts the player's rebound keys into the input setup */
	void ApplyKeyBindings();

	/** Scoreboard: shown while Tab is held; the mouse pointer appears so its buttons can be clicked */
	void OpenScoreboard();
	void CloseScoreboard();
	bool IsScoreboardOpen() const { return bScoreboardOpen; }

	/** Console: toggle the scoreboard without holding Tab (for screenshots and testing) */
	UFUNCTION(Exec)
	void ToggleScoreboard();

	/** Console (testing only, single player / host): pick up the ball wherever it is */
	UFUNCTION(Exec)
	void TestGrabBall();

	/** Ask the server to move us to the other team */
	void RequestSwitchTeam();

	/** A short note shown on this player's HUD (e.g. why a team switch was refused) */
	const FString& GetHudNote() const { return HudNote; }
	float GetHudNoteTime() const { return HudNoteTime; }

protected:

	UPROPERTY()
	TObjectPtr<UBRPauseMenuWidget> PauseMenu;

	/** Input setups currently in use (the shipped ones or rebound copies of them) */
	UPROPERTY()
	TArray<TObjectPtr<UInputMappingContext>> ActiveContexts;

	bool bScoreboardOpen = false;

	FString HudNote;
	float HudNoteTime = -100.0f;

	UFUNCTION(Server, Reliable)
	void ServerSwitchTeam();

	UFUNCTION(Client, Reliable)
	void ClientHudNote(const FString& Note);

	virtual void BeginPlay() override;
	virtual void SetupInputComponent() override;

	/** Server: our body was removed after dying, ask the game mode for a new one */
	virtual void OnPawnDestroyed(AActor* DestroyedActor) override;
};
