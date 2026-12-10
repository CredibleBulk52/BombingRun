#include "BRPlayerState.h"
#include "Net/UnrealNetwork.h"

void ABRPlayerState::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);

	DOREPLIFETIME(ABRPlayerState, TeamIndex);
	DOREPLIFETIME(ABRPlayerState, GoalsScored);
}

void ABRPlayerState::CopyProperties(APlayerState* PlayerState)
{
	Super::CopyProperties(PlayerState);

	if (ABRPlayerState* Other = Cast<ABRPlayerState>(PlayerState))
	{
		Other->TeamIndex = TeamIndex;
	}
}
