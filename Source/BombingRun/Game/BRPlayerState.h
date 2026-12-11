// Per-player data that everyone can see (team, goals scored).

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerState.h"
#include "BRTypes.h"
#include "BRPlayerState.generated.h"

UCLASS()
class BOMBINGRUN_API ABRPlayerState : public APlayerState
{
	GENERATED_BODY()

protected:

	/** Which team this player is on */
	UPROPERTY(Replicated, BlueprintReadOnly, Category="Team")
	uint8 TeamIndex = BRTeam::None;

	/** Goals this player has scored this match */
	UPROPERTY(Replicated, BlueprintReadOnly, Category="Score")
	int32 GoalsScored = 0;

	/** Personal accent colour (index into BRPalette), chosen in the Personalize menu */
	UPROPERTY(Replicated, BlueprintReadOnly, Category="Look")
	int32 AccentColorIndex = 1;

	/** Character model choice (only one model until real art exists) */
	UPROPERTY(Replicated, BlueprintReadOnly, Category="Look")
	int32 CharacterIndex = 0;

public:

	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

	/** Keep team across map changes / restarts */
	virtual void CopyProperties(APlayerState* PlayerState) override;

	uint8 GetTeam() const { return TeamIndex; }
	void SetTeam(uint8 NewTeam) { TeamIndex = NewTeam; }

	int32 GetGoalsScored() const { return GoalsScored; }
	void AddGoal() { ++GoalsScored; }

	int32 GetAccentColorIndex() const { return AccentColorIndex; }
	int32 GetCharacterIndex() const { return CharacterIndex; }
	void SetLook(int32 InCharacterIndex, int32 InAccentColorIndex) { CharacterIndex = InCharacterIndex; AccentColorIndex = InAccentColorIndex; }
};
