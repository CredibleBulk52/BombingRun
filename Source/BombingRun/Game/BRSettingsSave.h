// The player's saved menu choices: name, look, crosshair, HUD, controls, audio and the last match setup.

#pragma once

#include "CoreMinimal.h"
#include "InputCoreTypes.h"
#include "GameFramework/SaveGame.h"
#include "BRSettingsSave.generated.h"

/** Colours players can pick for crosshairs and character accents */
namespace BRPalette
{
	inline const TArray<TPair<FText, FLinearColor>>& Get()
	{
		static const TArray<TPair<FText, FLinearColor>> Colors = {
			{ NSLOCTEXT("BRPalette", "White", "White"),   FLinearColor(1.0f, 1.0f, 1.0f) },
			{ NSLOCTEXT("BRPalette", "Yellow", "Yellow"), FLinearColor(1.0f, 0.85f, 0.1f) },
			{ NSLOCTEXT("BRPalette", "Green", "Green"),   FLinearColor(0.2f, 1.0f, 0.3f) },
			{ NSLOCTEXT("BRPalette", "Cyan", "Cyan"),     FLinearColor(0.1f, 0.9f, 1.0f) },
			{ NSLOCTEXT("BRPalette", "Pink", "Pink"),     FLinearColor(1.0f, 0.3f, 0.8f) },
			{ NSLOCTEXT("BRPalette", "Orange", "Orange"), FLinearColor(1.0f, 0.45f, 0.05f) },
			{ NSLOCTEXT("BRPalette", "Purple", "Purple"), FLinearColor(0.55f, 0.25f, 1.0f) },
			{ NSLOCTEXT("BRPalette", "Black", "Black"),   FLinearColor(0.02f, 0.02f, 0.02f) },
		};
		return Colors;
	}

	inline FLinearColor GetColor(int32 Index)
	{
		const auto& Colors = Get();
		return Colors.IsValidIndex(Index) ? Colors[Index].Value : FLinearColor::White;
	}
}

UENUM(BlueprintType)
enum class EBRCrosshairStyle : uint8
{
	Cross,
	CrossDot,
	Dot,
	Circle,
	CircleDot,
	Chevron,
};

USTRUCT(BlueprintType)
struct FBRCrosshairSettings
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadWrite)
	EBRCrosshairStyle Style = EBRCrosshairStyle::CrossDot;

	/** Overall size, 1 = normal */
	UPROPERTY(BlueprintReadWrite)
	float Size = 1.0f;

	/** Line thickness in pixels at 1080p */
	UPROPERTY(BlueprintReadWrite)
	float Thickness = 2.0f;

	/** Space in the middle of cross styles, in pixels at 1080p */
	UPROPERTY(BlueprintReadWrite)
	float Gap = 5.0f;

	/** Index into BRPalette */
	UPROPERTY(BlueprintReadWrite)
	int32 ColorIndex = 2;

	UPROPERTY(BlueprintReadWrite)
	float Opacity = 0.9f;
};

UENUM(BlueprintType)
enum class EBRHudLayout : uint8
{
	/** Big score at the top, info top-left */
	Classic,
	/** Small score in the top-right corner, info bottom-left */
	Corners,
	/** Just the score, small, at the top */
	Minimal,
};

USTRUCT(BlueprintType)
struct FBRHudSettings
{
	GENERATED_BODY()

	/** No longer used (the HUD has one layout now); kept so old saved settings still load */
	UPROPERTY(BlueprintReadWrite)
	EBRHudLayout Layout = EBRHudLayout::Classic;

	/** Text size, 1 = normal */
	UPROPERTY(BlueprintReadWrite)
	float Scale = 1.0f;

	UPROPERTY(BlueprintReadWrite)
	float Opacity = 1.0f;

	UPROPERTY(BlueprintReadWrite)
	bool bShowMutators = true;

	UPROPERTY(BlueprintReadWrite)
	bool bShowBallStatus = true;

	UPROPERTY(BlueprintReadWrite)
	bool bShowTeamLine = true;

	/** Kills and scores listed in the top-right corner */
	UPROPERTY(BlueprintReadWrite)
	bool bShowKillFeed = true;
};

USTRUCT(BlueprintType)
struct FBRControlSettings
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadWrite)
	float MouseSensitivity = 1.0f;

	UPROPERTY(BlueprintReadWrite)
	bool bInvertY = false;

	/** Horizontal field of view in degrees */
	UPROPERTY(BlueprintReadWrite)
	float FieldOfView = 90.0f;

	/** Rebound keys: "ActionName|DefaultKey" -> new key */
	UPROPERTY(BlueprintReadWrite)
	TMap<FString, FKey> KeyOverrides;
};

USTRUCT(BlueprintType)
struct FBRAudioSettings
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadWrite)
	float MasterVolume = 1.0f;

	UPROPERTY(BlueprintReadWrite)
	float EffectsVolume = 1.0f;

	UPROPERTY(BlueprintReadWrite)
	float MusicVolume = 0.7f;
};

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

	/** How many jumps before landing when the Multi Jump mutator is on */
	UPROPERTY(BlueprintReadWrite)
	int32 JumpCount = 3;

	/** Map to play, e.g. /Game/BombingRun/Maps/Lvl_BRGreybox (empty = the default arena) */
	UPROPERTY(BlueprintReadWrite)
	FString MapPath;
};

UCLASS()
class BOMBINGRUN_API UBRSettingsSave : public USaveGame
{
	GENERATED_BODY()

public:

	UPROPERTY()
	FString PlayerName = TEXT("Player");

	/** Which character model (only one until real art exists) */
	UPROPERTY()
	int32 CharacterIndex = 0;

	/** Personal accent colour, index into BRPalette (team colour stays the main colour) */
	UPROPERTY()
	int32 AccentColorIndex = 1;

	UPROPERTY()
	FBRCrosshairSettings Crosshair;

	UPROPERTY()
	FBRHudSettings Hud;

	UPROPERTY()
	FBRControlSettings Controls;

	UPROPERTY()
	FBRAudioSettings Audio;

	/** Frame rate cap in the real game (0 = none). Play-in-editor always stays at the safe 60. */
	UPROPERTY()
	int32 FrameRateCap = 60;

	UPROPERTY()
	FBRMatchSetup MatchSetup;

	UPROPERTY()
	FString LastJoinAddress = TEXT("127.0.0.1");
};
