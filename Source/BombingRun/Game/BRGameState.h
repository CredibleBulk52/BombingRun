// Match data that every player can see: scores, rules, the ball, announcements.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameState.h"
#include "BRTypes.h"
#include "BRGameState.generated.h"

class ABRBall;

/** A short message shown in the middle of everyone's screen (e.g. "Red scores!") */
USTRUCT(BlueprintType)
struct FBRAnnouncement
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly)
	FString Text;

	UPROPERTY(BlueprintReadOnly)
	uint8 Team = BRTeam::None;

	/** Server time it was made, so the HUD can fade it out */
	UPROPERTY(BlueprintReadOnly)
	float ServerTime = -100.0f;
};

UENUM()
enum class EBRFeedKind : uint8
{
	/** Left killed Right (Left empty = Right died on their own) */
	Kill,
	/** Left scored for their team */
	Score,
	/** Anything else, e.g. a team switch */
	Info,
};

/** One line of the kill / score feed in the top-right corner */
USTRUCT(BlueprintType)
struct FBRFeedEntry
{
	GENERATED_BODY()

	UPROPERTY()
	EBRFeedKind Kind = EBRFeedKind::Info;

	/** Killer, scorer, or the subject of an info line */
	UPROPERTY()
	FString Left;

	UPROPERTY()
	uint8 LeftTeam = BRTeam::None;

	/** Victim (kills only) */
	UPROPERTY()
	FString Right;

	UPROPERTY()
	uint8 RightTeam = BRTeam::None;

	/** How: weapon for kills ("BEAM", "TELEFRAG"), "RUN-IN +7" for scores, text for info */
	UPROPERTY()
	FString Tag;

	/** Server time it happened, so the HUD can fade it out */
	UPROPERTY()
	float ServerTime = -100.0f;
};

UCLASS()
class BOMBINGRUN_API ABRGameState : public AGameState
{
	GENERATED_BODY()

protected:

	/** Score per team, indexed by team */
	UPROPERTY(Replicated, BlueprintReadOnly, Category="Score")
	TArray<int32> TeamScores;

	/** The rules this match is using */
	UPROPERTY(Replicated, BlueprintReadOnly, Category="Rules")
	FBRMatchRules Rules;

	/** Gameplay tuning (what mutators will change) */
	UPROPERTY(ReplicatedUsing=OnRep_Tuning, BlueprintReadOnly, Category="Rules")
	FBRGameplayTuning Tuning;

	/** The match ball */
	UPROPERTY(Replicated, BlueprintReadOnly, Category="Ball")
	TObjectPtr<ABRBall> Ball;

	/** Team that won the match, or None while it's still going */
	UPROPERTY(Replicated, BlueprintReadOnly, Category="Score")
	uint8 WinningTeam = BRTeam::None;

	/** Names of the mutators running this match */
	UPROPERTY(Replicated, BlueprintReadOnly, Category="Rules")
	TArray<FString> ActiveMutators;

	/** Latest centre-screen message */
	UPROPERTY(Replicated, BlueprintReadOnly, Category="HUD")
	FBRAnnouncement Announcement;

	/** Recent kills, scores and team switches, newest last */
	UPROPERTY(Replicated)
	TArray<FBRFeedEntry> Feed;

	UFUNCTION()
	void OnRep_Tuning();

public:

	ABRGameState();

	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

	int32 GetTeamScore(uint8 Team) const { return TeamScores.IsValidIndex(Team) ? TeamScores[Team] : 0; }
	void AddTeamScore(uint8 Team, int32 Points);

	const FBRMatchRules& GetRules() const { return Rules; }
	void SetRules(const FBRMatchRules& NewRules) { Rules = NewRules; }

	const FBRGameplayTuning& GetTuning() const { return Tuning; }
	void SetTuning(const FBRGameplayTuning& NewTuning);

	ABRBall* GetBall() const { return Ball; }
	void SetBall(ABRBall* NewBall) { Ball = NewBall; }

	const TArray<FString>& GetActiveMutators() const { return ActiveMutators; }
	void SetActiveMutators(const TArray<FString>& Names) { ActiveMutators = Names; }

	uint8 GetWinningTeam() const { return WinningTeam; }
	void SetWinningTeam(uint8 Team) { WinningTeam = Team; }

	const FBRAnnouncement& GetAnnouncement() const { return Announcement; }
	void Announce(const FString& Text, uint8 Team);

	const TArray<FBRFeedEntry>& GetFeed() const { return Feed; }

	/** Server: add a line to everyone's feed (stamps the time, keeps the last few) */
	void AddFeedEntry(FBRFeedEntry Entry);

	/** Pushes the tuning values onto every character on this machine */
	void ApplyTuningToCharacters();
};
