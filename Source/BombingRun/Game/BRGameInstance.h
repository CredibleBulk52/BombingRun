// Lives for the whole time the game is running: keeps saved settings and handles hosting, joining and leaving matches.

#pragma once

#include "CoreMinimal.h"
#include "Engine/GameInstance.h"
#include "Engine/EngineBaseTypes.h"
#include "BRSettingsSave.h"
#include "BRGameInstance.generated.h"

class UNetDriver;

/** A map players can pick when hosting */
USTRUCT(BlueprintType)
struct FBRArenaMapEntry
{
	GENERATED_BODY()

	/** Package path, e.g. /Game/BombingRun/Maps/Lvl_BRGreybox */
	UPROPERTY(Config, BlueprintReadOnly)
	FString Path;

	/** Name shown in the menu */
	UPROPERTY(Config, BlueprintReadOnly)
	FString DisplayName;
};

UCLASS(Config=Game)
class BOMBINGRUN_API UBRGameInstance : public UGameInstance
{
	GENERATED_BODY()

public:

	/** Title shown on the main menu (change it in Config/DefaultGame.ini) */
	UPROPERTY(Config, BlueprintReadOnly, Category="Menu")
	FString GameTitle = TEXT("Blast/Fumble");

	/** Map that hosts play on */
	UPROPERTY(Config, BlueprintReadOnly, Category="Menu")
	FString ArenaMap = TEXT("/Game/BombingRun/Maps/Lvl_BRTestArena");

	/** Maps the host can choose from (set in Config/DefaultGame.ini); the first is the default */
	UPROPERTY(Config, BlueprintReadOnly, Category="Menu")
	TArray<FBRArenaMapEntry> ArenaMaps;

	/** Index into ArenaMaps for a map path, or 0 if it is not in the list */
	int32 FindArenaMapIndex(const FString& Path) const;

	/** Map that shows the main menu */
	UPROPERTY(Config, BlueprintReadOnly, Category="Menu")
	FString MenuMap = TEXT("/Game/BombingRun/Maps/Lvl_BRMenu");

	virtual void Init() override;
	virtual void Shutdown() override;

	/** The player's saved choices (loaded at start) */
	UBRSettingsSave* GetSettings() const { return Settings; }

	/** Writes the settings to disk */
	void SaveSettings();

	/** Sets and saves the player's name (cleaned up so it is safe to send) */
	void SetPlayerName(const FString& NewName);

	/** Sets the frame rate cap from the saved settings (not in the editor, which stays at the safe 60) */
	void ApplyFrameRateCap();

	/** Sets the overall game volume from the saved audio settings */
	void ApplyAudioSettings();

	/** Options every player sends when hosting or joining: name and look, e.g. "?Name=Sam?Accent=2" */
	FString BuildPlayerOptions() const;

	/** Saves the setup and opens the arena as a host others can join */
	void HostMatch(const FBRMatchSetup& Setup);

	/** Saves the address and connects to a host; Address can be "1.2.3.4" or "1.2.3.4:7777" */
	void JoinMatch(const FString& Address);

	/** Leaves the current match (or stops hosting) and goes back to the main menu */
	void ReturnToMenu();

	/** Line of status or error text for the main menu, e.g. "Lost connection to the host." */
	const FText& GetStatusText() const { return StatusText; }
	void SetStatusText(const FText& Text) { StatusText = Text; }

	/** Turns a setup into URL options for ABRGameMode, e.g. "?ScoreToWin=15?Mutators=Instagib" */
	static FString BuildMatchOptions(const FBRMatchSetup& Setup);

	/** Removes characters that would break a URL from a player name */
	static FString CleanPlayerName(const FString& Name);

protected:

	UPROPERTY()
	TObjectPtr<UBRSettingsSave> Settings;

	FText StatusText;

	/** True while we are leaving on purpose, so the disconnect is not reported as an error */
	bool bLeavingOnPurpose = false;

	void HandleNetworkFailure(UWorld* World, UNetDriver* NetDriver, ENetworkFailure::Type FailureType, const FString& ErrorString);
	void HandleTravelFailure(UWorld* World, ETravelFailure::Type FailureType, const FString& ErrorString);
};
