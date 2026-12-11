// Shared settings for the Bombing Run game mode.

#pragma once

#include "CoreMinimal.h"
#include "BRTypes.generated.h"

/** Team indices. Red attacks Blue's goal and vice versa. */
namespace BRTeam
{
	static constexpr uint8 Red = 0;
	static constexpr uint8 Blue = 1;
	static constexpr uint8 None = 255;
	static constexpr int32 NumTeams = 2;

	inline FString GetName(uint8 Team)
	{
		return Team == Red ? TEXT("Red") : (Team == Blue ? TEXT("Blue") : TEXT("None"));
	}

	inline FLinearColor GetColor(uint8 Team)
	{
		return Team == Red ? FLinearColor(1.0f, 0.15f, 0.1f) : (Team == Blue ? FLinearColor(0.15f, 0.4f, 1.0f) : FLinearColor::White);
	}
}

/**
 *  Match rules: how points are scored and how a match is won.
 *  These can be changed per match (see ABRGameMode::InitGame for the options).
 */
USTRUCT(BlueprintType)
struct FBRMatchRules
{
	GENERATED_BODY()

	/** First team to reach this score wins */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Rules", meta=(ClampMin=1))
	int32 ScoreToWin = 15;

	/** Points for carrying the ball into the enemy goal */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Rules", meta=(ClampMin=0))
	int32 RunInPoints = 7;

	/** Points for throwing the ball through the enemy goal */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Rules", meta=(ClampMin=0))
	int32 ThrowInPoints = 3;

	/** Most players allowed on each team */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Rules", meta=(ClampMin=1, ClampMax=4))
	int32 MaxPlayersPerTeam = 4;

	/** If true, players can hurt and telefrag their own teammates */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Rules")
	bool bFriendlyFire = false;

	/** Seconds a dropped ball sits untouched before returning to the center */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Rules", meta=(ClampMin=1, Units="s"))
	float BallReturnTime = 30.0f;

	/** Seconds after a match ends before the next one starts */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Rules", meta=(ClampMin=1, Units="s"))
	float RestartDelay = 10.0f;
};

/**
 *  Gameplay tuning values that future mutators (low gravity, instagib,
 *  multi-jump, air control...) will change. Characters read these from the
 *  game state, so every machine agrees on them.
 */
USTRUCT(BlueprintType)
struct FBRGameplayTuning
{
	GENERATED_BODY()

	/** Multiplier on world gravity for players and the ball (1 = normal) */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Tuning", meta=(ClampMin=0.05))
	float GravityScale = 1.0f;

	/** How many jumps a player can make before landing (1 = normal) */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Tuning", meta=(ClampMin=1, ClampMax=10))
	int32 MaxJumps = 1;

	/** Steering while airborne, 0 = none, 1 = full */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Tuning", meta=(ClampMin=0, ClampMax=1))
	float AirControl = 0.35f;

	/** Multiplier on all weapon damage (huge values give one-hit kills) */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Tuning", meta=(ClampMin=0))
	float DamageScale = 1.0f;

	/** Multiplier on ground running speed */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Tuning", meta=(ClampMin=0.1))
	float WalkSpeedScale = 1.1f;
};
