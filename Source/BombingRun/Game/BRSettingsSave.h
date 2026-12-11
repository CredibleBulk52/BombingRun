// The player's saved menu choices: name, last match setup and last address joined.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "BRSettingsSave.generated.h"

/** Match setup chosen on the host screen; turned into URL options for ABRGameMode */
USTRUCT(BlueprintType)
struct FBRMatchSetup
{
	GENERATED_BODY()

	/** Mutator short names, e.g. LowGravity, Instagib */
	UPROPERTY(BlueprintReadWrite)
	TArray<FString> Mutators = { TEXT("LowGravity"), TEXT("QuadJump"), TEXT("AirControl"), TEXT("Instagib"), TEXT("TeleportDisc") };

	UPROPERTY(BlueprintReadWrite)
	int32 ScoreToWin = 15;

	UPROPERTY(BlueprintReadWrite)
	int32 RunInPoints = 7;

	UPROPERTY(BlueprintReadWrite)
	int32 ThrowInPoints = 3;

	UPROPERTY(BlueprintReadWrite)
	int32 TeamSize = 4;

	UPROPERTY(BlueprintReadWrite)
	bool bFriendlyFire = false;
};

UCLASS()
class BOMBINGRUN_API UBRSettingsSave : public USaveGame
{
	GENERATED_BODY()

public:

	UPROPERTY()
	FString PlayerName = TEXT("Player");

	UPROPERTY()
	FBRMatchSetup MatchSetup;

	UPROPERTY()
	FString LastJoinAddress = TEXT("127.0.0.1");
};
