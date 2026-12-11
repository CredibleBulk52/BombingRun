#include "BRGameInstance.h"
#include "BRGameMode.h"
#include "BRMutator.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "AudioDevice.h"
#include "HAL/IConsoleManager.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "BombingRun.h"

namespace
{
	const TCHAR* SettingsSlot = TEXT("BRSettings");
}

void UBRGameInstance::Init()
{
	Super::Init();

	Settings = Cast<UBRSettingsSave>(UGameplayStatics::LoadGameFromSlot(SettingsSlot, 0));
	if (!Settings)
	{
		Settings = Cast<UBRSettingsSave>(UGameplayStatics::CreateSaveGameObject(UBRSettingsSave::StaticClass()));
	}

	ApplyFrameRateCap();

	if (GEngine)
	{
		GEngine->OnNetworkFailure().AddUObject(this, &UBRGameInstance::HandleNetworkFailure);
		GEngine->OnTravelFailure().AddUObject(this, &UBRGameInstance::HandleTravelFailure);
	}
}

void UBRGameInstance::Shutdown()
{
	if (GEngine)
	{
		GEngine->OnNetworkFailure().RemoveAll(this);
		GEngine->OnTravelFailure().RemoveAll(this);
	}

	Super::Shutdown();
}

void UBRGameInstance::SaveSettings()
{
	if (Settings)
	{
		UGameplayStatics::SaveGameToSlot(Settings, SettingsSlot, 0);
	}
}

FString UBRGameInstance::CleanPlayerName(const FString& Name)
{
	FString Clean;
	for (const TCHAR C : Name.TrimStartAndEnd())
	{
		if (FChar::IsAlnum(C) || C == TEXT('_') || C == TEXT('-') || C == TEXT('.'))
		{
			Clean.AppendChar(C);
		}
		else if (C == TEXT(' '))
		{
			Clean.AppendChar(TEXT('_'));
		}
	}

	Clean = Clean.Left(20);
	return Clean.IsEmpty() ? TEXT("Player") : Clean;
}

void UBRGameInstance::SetPlayerName(const FString& NewName)
{
	if (Settings)
	{
		Settings->PlayerName = CleanPlayerName(NewName);
		SaveSettings();
	}
}

FString UBRGameInstance::BuildMatchOptions(const FBRMatchSetup& Setup)
{
	// only send mutators the game knows about; "None" keeps the option present so the defaults are not used
	TArray<FString> Known;
	for (const TSubclassOf<UBRMutator>& MutatorClass : ABRGameMode::GetMutatorRegistry())
	{
		const FString Name = MutatorClass->GetDefaultObject<UBRMutator>()->GetMutatorName();
		if (Setup.Mutators.Contains(Name))
		{
			Known.Add(Name);
		}
	}

	// the jump count only matters with Multi Jump on; without it players get a single jump
	const FString JumpOption = Known.Contains(TEXT("QuadJump")) ? FString::Printf(TEXT("?Jumps=%d"), FMath::Clamp(Setup.JumpCount, 2, 6)) : FString();

	return JumpOption + FString::Printf(TEXT("?ScoreToWin=%d?RunInPoints=%d?ThrowInPoints=%d?TeamSize=%d?FriendlyFire=%d?Mutators=%s"),
		FMath::Max(1, Setup.ScoreToWin),
		FMath::Max(0, Setup.RunInPoints),
		FMath::Max(0, Setup.ThrowInPoints),
		FMath::Clamp(Setup.TeamSize, 1, 4),
		Setup.bFriendlyFire ? 1 : 0,
		Known.Num() > 0 ? *FString::Join(Known, TEXT(",")) : TEXT("None"));
}

FString UBRGameInstance::BuildPlayerOptions() const
{
	if (!Settings)
	{
		return FString();
	}
	return FString::Printf(TEXT("?Name=%s?Character=%d?Accent=%d"), *Settings->PlayerName, Settings->CharacterIndex, Settings->AccentColorIndex);
}

void UBRGameInstance::ApplyFrameRateCap()
{
	if (!Settings || GIsEditor)
	{
		return;
	}

	// set from code so it wins over the t.MaxFPS=60 safety line in DefaultEngine.ini
	if (IConsoleVariable* MaxFPS = IConsoleManager::Get().FindConsoleVariable(TEXT("t.MaxFPS")))
	{
		MaxFPS->Set(FMath::Max(0, Settings->FrameRateCap), ECVF_SetByCode);
	}
}

void UBRGameInstance::ApplyAudioSettings()
{
	if (!Settings)
	{
		return;
	}

	if (UWorld* World = GetWorld())
	{
		FAudioDeviceHandle Device = World->GetAudioDevice();
		if (Device.IsValid())
		{
			Device->SetTransientPrimaryVolume(FMath::Clamp(Settings->Audio.MasterVolume, 0.0f, 1.0f));
		}
	}
}

int32 UBRGameInstance::FindArenaMapIndex(const FString& Path) const
{
	const int32 Index = ArenaMaps.IndexOfByPredicate([&Path](const FBRArenaMapEntry& Entry) { return Entry.Path == Path; });
	return Index == INDEX_NONE ? 0 : Index;
}

void UBRGameInstance::HostMatch(const FBRMatchSetup& Setup)
{
	if (!Settings)
	{
		return;
	}

	Settings->MatchSetup = Setup;
	SaveSettings();

	bLeavingOnPurpose = false;
	StatusText = FText::GetEmpty();

	const FString Options = FString::Printf(TEXT("listen%s%s"), *BuildPlayerOptions(), *BuildMatchOptions(Setup));
	// the chosen map if it is one of the listed maps, otherwise the default arena
	FString Map = ArenaMap;
	if (ArenaMaps.ContainsByPredicate([&Setup](const FBRArenaMapEntry& Entry) { return Entry.Path == Setup.MapPath; }))
	{
		Map = Setup.MapPath;
	}
	UE_LOG(LogBombingRun, Log, TEXT("Hosting %s?%s"), *Map, *Options);
	UGameplayStatics::OpenLevel(this, FName(*Map), true, Options);
}

void UBRGameInstance::JoinMatch(const FString& Address)
{
	const FString Clean = Address.TrimStartAndEnd();
	APlayerController* PC = GetFirstLocalPlayerController();
	if (!Settings || !PC || Clean.IsEmpty())
	{
		return;
	}

	Settings->LastJoinAddress = Clean;
	SaveSettings();

	bLeavingOnPurpose = false;
	StatusText = FText::Format(NSLOCTEXT("BRMenu", "Connecting", "Connecting to {0}..."), FText::FromString(Clean));

	UE_LOG(LogBombingRun, Log, TEXT("Joining %s"), *Clean);
	PC->ClientTravel(Clean + BuildPlayerOptions(), TRAVEL_Absolute);
}

void UBRGameInstance::ReturnToMenu()
{
	bLeavingOnPurpose = true;
	StatusText = FText::GetEmpty();
	UGameplayStatics::OpenLevel(this, FName(*MenuMap), true);
}

void UBRGameInstance::HandleNetworkFailure(UWorld* World, UNetDriver* NetDriver, ENetworkFailure::Type FailureType, const FString& ErrorString)
{
	if (bLeavingOnPurpose)
	{
		return;
	}

	UE_LOG(LogBombingRun, Warning, TEXT("Network failure %s: %s"), ENetworkFailure::ToString(FailureType), *ErrorString);

	switch (FailureType)
	{
	case ENetworkFailure::ConnectionLost:
		StatusText = NSLOCTEXT("BRMenu", "ConnectionLost", "Lost connection to the host.");
		break;
	case ENetworkFailure::ConnectionTimeout:
		StatusText = NSLOCTEXT("BRMenu", "ConnectionTimeout", "Could not reach the host. Check the address and that they are hosting.");
		break;
	default:
		StatusText = ErrorString.IsEmpty()
			? NSLOCTEXT("BRMenu", "NetworkError", "Could not connect to the host.")
			: FText::FromString(ErrorString);
		break;
	}
}

void UBRGameInstance::HandleTravelFailure(UWorld* World, ETravelFailure::Type FailureType, const FString& ErrorString)
{
	UE_LOG(LogBombingRun, Warning, TEXT("Travel failure %s: %s"), ETravelFailure::ToString(FailureType), *ErrorString);
	StatusText = ErrorString.IsEmpty()
		? NSLOCTEXT("BRMenu", "TravelError", "Could not load the match.")
		: FText::FromString(ErrorString);
}
