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
class AShooterWeapon;
class UBRMutator;

/**
 *  Match options can be passed on the map URL, e.g.
 *    ?ScoreToWin=15?RunInPoints=7?ThrowInPoints=3?TeamSize=4?FriendlyFire=0
 *    ?Gravity=1.0?Jumps=1?AirControl=0.35?DamageScale=1.0
 *    ?Mutators=LowGravity,QuadJump,AirControl,Instagib,TeleportDisc
 *  The match setup menu (UBRGameInstance::HostMatch) fills these in.
 *  If ?Mutators= is given it replaces DefaultMutators; otherwise DefaultMutators are used.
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

	/** Mutators used when no ?Mutators= option is given (e.g. playing the map straight from the editor) */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Bombing Run|Mutators")
	TArray<FString> DefaultMutators;

	/** Normal starting weapon */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Bombing Run|Weapons")
	TSubclassOf<AShooterWeapon> DefaultWeaponClass;

	/** One-shot beam rifle used by the Instagib mutator */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Bombing Run|Weapons")
	TSubclassOf<AShooterWeapon> InstagibWeaponClass;

	/** Teleport-disc gun added by the TeleportDisc mutator */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Bombing Run|Weapons")
	TSubclassOf<AShooterWeapon> DiscLauncherClass;

	/** Gun shown while carrying the ball */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Bombing Run|Weapons")
	TSubclassOf<AShooterWeapon> BallLauncherClass;

	/** Mutators running this match */
	UPROPERTY()
	TArray<TObjectPtr<UBRMutator>> ActiveMutators;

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

	/** Weapons a freshly spawned player gets, after mutators have had their say */
	void GetStartingWeapons(TArray<TSubclassOf<AShooterWeapon>>& OutWeapons) const;

	TSubclassOf<AShooterWeapon> GetDefaultWeaponClass() const { return DefaultWeaponClass; }
	TSubclassOf<AShooterWeapon> GetInstagibWeaponClass() const { return InstagibWeaponClass; }
	TSubclassOf<AShooterWeapon> GetDiscLauncherClass() const { return DiscLauncherClass; }
	TSubclassOf<AShooterWeapon> GetBallLauncherClass() const { return BallLauncherClass; }

	/** All mutators that can be turned on */
	static TArray<TSubclassOf<UBRMutator>> GetMutatorRegistry();

	/** Called by the ball when it spawns */
	void RegisterBall(ABRBall* InBall);

	/** Called by the ball when someone grabs it */
	void OnBallPickedUp(ABRCharacter* Character);

	/** Called by a goal when an attacker carries the ball in */
	void ScoreRunIn(ABRCharacter* Carrier, ABRGoal* Goal);

	/** Called by a goal when an attacker's throw goes through */
	void ScoreThrowIn(ABRBall* InBall, ABRGoal* Goal);

	/** Playtest helper: show and record how long the scorer took since picking up the ball, and which route */
	void LogRouteTime(ABRCharacter* Scorer, const TCHAR* How);

	/** Server: a player died. Killer may be null (hazard, fall) or the victim's own controller (own goal). */
	void OnPlayerKilled(ABRCharacter* Victim, AController* Killer, AActor* DamageCauser);

	/** Server: move this player to the other team. Returns false with a reason if not allowed right now. */
	bool SwitchTeam(APlayerController* Player, FString& OutReason);

	/** Seconds a player must wait between team switches */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Bombing Run")
	float TeamSwitchCooldown = 5.0f;

	/** Change gameplay tuning mid-match (for mutators / admin) */
	UFUNCTION(BlueprintCallable, Category="Bombing Run")
	void SetTuning(const FBRGameplayTuning& NewTuning);

protected:

	/** Adds points, announces it, checks for a winner */
	void AwardPoints(uint8 Team, int32 Points, ABRPlayerState* Scorer, const FString& How, const FString& FeedTag);

	/** Scores back to zero, ball home, everyone respawns */
	void ResetMatch();

	/** Creates the mutators named in DefaultMutators and the options string */
	void CreateMutators(const FString& Options);

	/** Picks the team with fewer players */
	uint8 PickTeamForNewPlayer() const;

	/** Players on a team right now */
	int32 CountTeamPlayers(uint8 Team) const;

	/** Returns true while goals count */
	bool IsScoringAllowed() const;
};
