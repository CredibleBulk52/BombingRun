#include "BRGameState.h"
#include "BRCharacter.h"
#include "EngineUtils.h"
#include "Net/UnrealNetwork.h"

ABRGameState::ABRGameState()
{
	TeamScores.Init(0, BRTeam::NumTeams);
}

void ABRGameState::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);

	DOREPLIFETIME(ABRGameState, TeamScores);
	DOREPLIFETIME(ABRGameState, Rules);
	DOREPLIFETIME(ABRGameState, Tuning);
	DOREPLIFETIME(ABRGameState, Ball);
	DOREPLIFETIME(ABRGameState, WinningTeam);
	DOREPLIFETIME(ABRGameState, Announcement);
	DOREPLIFETIME(ABRGameState, ActiveMutators);
	DOREPLIFETIME(ABRGameState, Feed);
}

void ABRGameState::AddTeamScore(uint8 Team, int32 Points)
{
	if (TeamScores.IsValidIndex(Team))
	{
		TeamScores[Team] += Points;
	}
}

void ABRGameState::SetTuning(const FBRGameplayTuning& NewTuning)
{
	Tuning = NewTuning;
	ApplyTuningToCharacters();
}

void ABRGameState::OnRep_Tuning()
{
	ApplyTuningToCharacters();
}

void ABRGameState::Announce(const FString& Text, uint8 Team)
{
	Announcement.Text = Text;
	Announcement.Team = Team;
	Announcement.ServerTime = GetServerWorldTimeSeconds();
}

void ABRGameState::AddFeedEntry(FBRFeedEntry Entry)
{
	Entry.ServerTime = GetServerWorldTimeSeconds();
	Feed.Add(Entry);

	const int32 MaxEntries = 6;
	if (Feed.Num() > MaxEntries)
	{
		Feed.RemoveAt(0, Feed.Num() - MaxEntries);
	}
}

void ABRGameState::ApplyTuningToCharacters()
{
	for (TActorIterator<ABRCharacter> It(GetWorld()); It; ++It)
	{
		It->ApplyTuning(Tuning);
	}
}
