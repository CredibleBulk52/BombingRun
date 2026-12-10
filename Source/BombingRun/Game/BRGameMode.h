// Bombing Run rules: two teams, one ball, score by carrying or throwing it into the enemy goal.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameMode.h"
#include "BRTypes.h"
#include "BRGameMode.generated.h"

class ABRBall;
class ABRGoal;
class ABRCharacter;
class ABRPlayerState;

/**
 *  Match options can be passed on the map URL, e.g.
 *    ?ScoreToWin=15?RunInPoints=7?ThrowInPoints=3?TeamSize=4
 *    ?Gravity=1.0?Jumps=1?AirControl=0.35?DamageScale=1.0
 *  These are the hook for a future match-setup menu and mutators.
 */
UCLASS()
class BOMBINGRUN_API ABRGameMode : public AGameMode
{
	GENERATED_BODY()

protected:

	/** Default match rules (overridden by URL options) */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Bombing Run")
	FBRMatchRules Rules;

	/** Default gameplay tuning (overridden by URL options; mutators will change these) */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Bombing Run")
	FBRGameplayTuning Tuning;

	/** Player start tags used for each team's spawn points */
	UPROPERTY(EditAnywhere, Category="Bombing Run")
	FName RedStartTag = FName("Red");

	UPROPERTY(EditAnywhere, Category="Bombing Run")
	FName BlueStartTag = FName("Blue");

	/** The match ball, once it has registered */
	UPROPERTY()
	TObjectPtr<ABRBall> Ball;

	FTimerHandle RestartTimer;

public:

	ABRGameMode();

	virtual void InitGame(const FString& MapName, const FString& Options, FString& ErrorMessage) override;
	virtual void InitGameState() override;
	virtual void PreLogin(const FString& Options, const FString& Address, const FUniqueNetIdRepl& UniqueId, FString& ErrorMessage) override;
	virtual FString InitNewPlayer(APlayerController* NewPlayerController, const FUniqueNetIdRepl& UniqueId, const FString& Options, const FString& Portal = TEXT("")) override;
	virtual AActor* ChoosePlayerStart_Implementation(AController* Player) override;
	virtual bool ShouldSpawnAtStartSpot(AController* Player) override { return false; }

	/** Called by the ball when it spawns */
	void RegisterBall(ABRBall* InBall);

	/** Called by the ball when someone grabs it */
	void OnBallPickedUp(ABRCharacter* Character);

	/** Called by a goal when an attacker carries the ball in */
	void ScoreRunIn(ABRCharacter* Carrier, ABRGoal* Goal);

	/** Called by a goal when an attacker's throw goes through */
	void ScoreThrowIn(ABRBall* InBall, ABRGoal* Goal);

	/** Change gameplay tuning mid-match (for mutators / admin) */
	UFUNCTION(BlueprintCallable, Category="Bombing Run")
	void SetTuning(const FBRGameplayTuning& NewTuning);

protected:

	/** Adds points, announces it, checks for a winner */
	void AwardPoints(uint8 Team, int32 Points, ABRPlayerState* Scorer, const FString& How);

	/** Scores back to zero, ball home, everyone respawns */
	void ResetMatch();

	/** Picks the team with fewer players */
	uint8 PickTeamForNewPlayer() const;

	/** Returns true while goals count */
	bool IsScoringAllowed() const;
};
