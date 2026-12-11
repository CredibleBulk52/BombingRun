#include "BRGameMode.h"
#include "BRBall.h"
#include "BRCharacter.h"
#include "BRGameState.h"
#include "BRGoal.h"
#include "BRHUD.h"
#include "BRMutator.h"
#include "ShooterWeapon.h"
#include "BRPlayerController.h"
#include "BRPlayerState.h"
#include "Engine/Engine.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "EngineUtils.h"
#include "Engine/World.h"
#include "GameFramework/PlayerStart.h"
#include "Kismet/GameplayStatics.h"
#include "TimerManager.h"
#include "BombingRun.h"

ABRGameMode::ABRGameMode()
{
	GameStateClass = ABRGameState::StaticClass();
	PlayerStateClass = ABRPlayerState::StaticClass();
	PlayerControllerClass = ABRPlayerController::StaticClass();
	HUDClass = ABRHUD::StaticClass();

	// start as soon as someone joins
	bDelayedStart = false;
}

void ABRGameMode::InitGame(const FString& MapName, const FString& Options, FString& ErrorMessage)
{
	Super::InitGame(MapName, Options, ErrorMessage);

	// match setup options from the URL (anything missing keeps its default)
	Rules.ScoreToWin = FMath::Max(1, UGameplayStatics::GetIntOption(Options, TEXT("ScoreToWin"), Rules.ScoreToWin));
	Rules.RunInPoints = FMath::Max(0, UGameplayStatics::GetIntOption(Options, TEXT("RunInPoints"), Rules.RunInPoints));
	Rules.ThrowInPoints = FMath::Max(0, UGameplayStatics::GetIntOption(Options, TEXT("ThrowInPoints"), Rules.ThrowInPoints));
	Rules.MaxPlayersPerTeam = FMath::Clamp(UGameplayStatics::GetIntOption(Options, TEXT("TeamSize"), Rules.MaxPlayersPerTeam), 1, 4);
	Rules.bFriendlyFire = UGameplayStatics::GetIntOption(Options, TEXT("FriendlyFire"), Rules.bFriendlyFire ? 1 : 0) != 0;

	// mutators adjust the tuning first; explicit options below can still override
	CreateMutators(Options);
	for (const UBRMutator* Mutator : ActiveMutators)
	{
		Mutator->ModifyTuning(Tuning);
	}

	auto GetFloatOption = [&Options](const TCHAR* Key, float Default)
	{
		const FString Value = UGameplayStatics::ParseOption(Options, Key);
		return Value.IsEmpty() ? Default : FCString::Atof(*Value);
	};

	Tuning.GravityScale = FMath::Max(0.05f, GetFloatOption(TEXT("Gravity"), Tuning.GravityScale));
	Tuning.MaxJumps = FMath::Clamp(UGameplayStatics::GetIntOption(Options, TEXT("Jumps"), Tuning.MaxJumps), 1, 10);
	Tuning.AirControl = FMath::Clamp(GetFloatOption(TEXT("AirControl"), Tuning.AirControl), 0.0f, 1.0f);
	Tuning.DamageScale = FMath::Max(0.0f, GetFloatOption(TEXT("DamageScale"), Tuning.DamageScale));

	UE_LOG(LogBombingRun, Log, TEXT("Bombing Run: first to %d, run-in %d, throw-in %d, %d per team, friendly fire %s"),
		Rules.ScoreToWin, Rules.RunInPoints, Rules.ThrowInPoints, Rules.MaxPlayersPerTeam, Rules.bFriendlyFire ? TEXT("on") : TEXT("off"));
}

void ABRGameMode::InitGameState()
{
	Super::InitGameState();

	if (ABRGameState* GS = GetGameState<ABRGameState>())
	{
		GS->SetRules(Rules);
		GS->SetTuning(Tuning);

		TArray<FString> Names;
		for (const UBRMutator* Mutator : ActiveMutators)
		{
			Names.Add(Mutator->GetMutatorName());
		}
		GS->SetActiveMutators(Names);
	}
}

TArray<TSubclassOf<UBRMutator>> ABRGameMode::GetMutatorRegistry()
{
	return {
		UBRMutator_LowGravity::StaticClass(),
		UBRMutator_QuadJump::StaticClass(),
		UBRMutator_AirControl::StaticClass(),
		UBRMutator_Instagib::StaticClass(),
		UBRMutator_TeleportDisc::StaticClass(),
	};
}

void ABRGameMode::CreateMutators(const FString& Options)
{
	// a ?Mutators= option (sent by the match setup menu) replaces the defaults entirely;
	// without one (e.g. playing the map straight from the editor) the defaults are used
	TArray<FString> Wanted;
	if (UGameplayStatics::HasOption(Options, TEXT("Mutators")))
	{
		UGameplayStatics::ParseOption(Options, TEXT("Mutators")).ParseIntoArray(Wanted, TEXT(","), true);
	}
	else
	{
		Wanted = DefaultMutators;
	}

	ActiveMutators.Reset();
	for (const TSubclassOf<UBRMutator>& MutatorClass : GetMutatorRegistry())
	{
		const UBRMutator* CDO = MutatorClass->GetDefaultObject<UBRMutator>();
		const FString Name = CDO->GetMutatorName();

		if (Wanted.ContainsByPredicate([&Name](const FString& W) { return W.TrimStartAndEnd().Equals(Name, ESearchCase::IgnoreCase); }))
		{
			ActiveMutators.Add(NewObject<UBRMutator>(this, MutatorClass));
			UE_LOG(LogBombingRun, Log, TEXT("Mutator on: %s"), *Name);
		}
	}
}

void ABRGameMode::GetStartingWeapons(TArray<TSubclassOf<AShooterWeapon>>& OutWeapons) const
{
	OutWeapons.Reset();
	if (DefaultWeaponClass)
	{
		OutWeapons.Add(DefaultWeaponClass);
	}

	for (const UBRMutator* Mutator : ActiveMutators)
	{
		Mutator->ModifyStartingWeapons(this, OutWeapons);
	}
}

void ABRGameMode::PreLogin(const FString& Options, const FString& Address, const FUniqueNetIdRepl& UniqueId, FString& ErrorMessage)
{
	Super::PreLogin(Options, Address, UniqueId, ErrorMessage);

	if (ErrorMessage.IsEmpty() && GetNumPlayers() >= Rules.MaxPlayersPerTeam * BRTeam::NumTeams)
	{
		ErrorMessage = TEXT("Both teams are full.");
	}
}

FString ABRGameMode::InitNewPlayer(APlayerController* NewPlayerController, const FUniqueNetIdRepl& UniqueId, const FString& Options, const FString& Portal)
{
	FString Result = Super::InitNewPlayer(NewPlayerController, UniqueId, Options, Portal);

	if (ABRPlayerState* PS = NewPlayerController->GetPlayerState<ABRPlayerState>())
	{
		// keep a team carried over from a previous map, otherwise balance
		if (PS->GetTeam() == BRTeam::None)
		{
			PS->SetTeam(PickTeamForNewPlayer());
		}

		// look chosen in the player's Personalize menu (sent on their join URL)
		PS->SetLook(
			FMath::Max(0, UGameplayStatics::GetIntOption(Options, TEXT("Character"), PS->GetCharacterIndex())),
			FMath::Max(0, UGameplayStatics::GetIntOption(Options, TEXT("Accent"), PS->GetAccentColorIndex())));

		if (AShooterPlayerController* ShooterPC = Cast<AShooterPlayerController>(NewPlayerController))
		{
			ShooterPC->SetTeam(PS->GetTeam());
		}

		UE_LOG(LogBombingRun, Log, TEXT("%s joins %s"), *PS->GetPlayerName(), *BRTeam::GetName(PS->GetTeam()));
	}

	return Result;
}

uint8 ABRGameMode::PickTeamForNewPlayer() const
{
	int32 Counts[BRTeam::NumTeams] = { 0, 0 };

	if (GameState)
	{
		for (APlayerState* Player : GameState->PlayerArray)
		{
			if (const ABRPlayerState* PS = Cast<ABRPlayerState>(Player))
			{
				if (PS->GetTeam() < BRTeam::NumTeams)
				{
					++Counts[PS->GetTeam()];
				}
			}
		}
	}

	return Counts[BRTeam::Blue] < Counts[BRTeam::Red] ? BRTeam::Blue : BRTeam::Red;
}

AActor* ABRGameMode::ChoosePlayerStart_Implementation(AController* Player)
{
	uint8 Team = BRTeam::None;
	if (Player)
	{
		if (const ABRPlayerState* PS = Player->GetPlayerState<ABRPlayerState>())
		{
			Team = PS->GetTeam();
		}
	}

	const FName WantedTag = Team == BRTeam::Red ? RedStartTag : (Team == BRTeam::Blue ? BlueStartTag : NAME_None);

	TArray<APlayerStart*> TeamStarts;
	TArray<APlayerStart*> AllStarts;
	for (TActorIterator<APlayerStart> It(GetWorld()); It; ++It)
	{
		AllStarts.Add(*It);
		if (WantedTag != NAME_None && It->PlayerStartTag == WantedTag)
		{
			TeamStarts.Add(*It);
		}
	}

	TArray<APlayerStart*>& Candidates = TeamStarts.Num() > 0 ? TeamStarts : AllStarts;
	if (Candidates.Num() == 0)
	{
		return Super::ChoosePlayerStart_Implementation(Player);
	}

	// prefer a start with nobody standing on it
	TArray<APlayerStart*> Free;
	for (APlayerStart* Start : Candidates)
	{
		bool bBlocked = false;
		for (TActorIterator<APawn> PawnIt(GetWorld()); PawnIt; ++PawnIt)
		{
			if (FVector::DistSquared(PawnIt->GetActorLocation(), Start->GetActorLocation()) < FMath::Square(120.0f))
			{
				bBlocked = true;
				break;
			}
		}
		if (!bBlocked)
		{
			Free.Add(Start);
		}
	}

	TArray<APlayerStart*>& Pool = Free.Num() > 0 ? Free : Candidates;
	return Pool[FMath::RandRange(0, Pool.Num() - 1)];
}

void ABRGameMode::RegisterBall(ABRBall* InBall)
{
	Ball = InBall;
	Ball->SetReturnTime(Rules.BallReturnTime);
	Ball->SetGravityScale(Tuning.GravityScale);

	if (ABRGameState* GS = GetGameState<ABRGameState>())
	{
		GS->SetBall(InBall);
	}
}

void ABRGameMode::OnBallPickedUp(ABRCharacter* Character)
{
	// nothing yet; a hook for announcements/stats later
}

bool ABRGameMode::IsScoringAllowed() const
{
	const ABRGameState* GS = GetGameState<ABRGameState>();
	return GS && GS->GetWinningTeam() == BRTeam::None;
}

void ABRGameMode::LogRouteTime(ABRCharacter* Scorer, const TCHAR* How)
{
	const FString Report = Scorer ? Scorer->GetRouteReport() : FString();
	if (Report.IsEmpty())
	{
		return;
	}

	const FString Map = UWorld::RemovePIEPrefix(GetWorld()->GetMapName());
	const FString Line = FString::Printf(TEXT("ROUTE TIME (%s): %s"), How, *Report);
	UE_LOG(LogTemp, Display, TEXT("%s"), *Line);
	if (GEngine)
	{
		GEngine->AddOnScreenDebugMessage(-1, 8.0f, FColor::Cyan, Line);
	}

	// keep a running list for comparing routes later: Saved/BRRouteTimes.csv
	const FString Path = FPaths::ProjectSavedDir() / TEXT("BRRouteTimes.csv");
	const FString Row = FString::Printf(TEXT("%s,%s,%s,\"%s\"\n"), *FDateTime::Now().ToString(), *Map, How, *Report);
	FFileHelper::SaveStringToFile(Row, *Path, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM, &IFileManager::Get(), FILEWRITE_Append);
}

void ABRGameMode::ScoreRunIn(ABRCharacter* Carrier, ABRGoal* Goal)
{
	if (!IsScoringAllowed() || !Carrier)
	{
		return;
	}

	const uint8 Team = Carrier->GetTeam();
	ABRPlayerState* Scorer = Carrier->GetPlayerState<ABRPlayerState>();

	LogRouteTime(Carrier, TEXT("run in"));

	if (ABRBall* CarriedBall = Carrier->GetCarriedBall())
	{
		CarriedBall->ReturnHome();
	}

	AwardPoints(Team, Rules.RunInPoints, Scorer, TEXT("runs it in"));
}

void ABRGameMode::ScoreThrowIn(ABRBall* InBall, ABRGoal* Goal)
{
	if (!IsScoringAllowed() || !InBall)
	{
		return;
	}

	const uint8 Team = InBall->GetLastThrowerTeam();
	ABRPlayerState* Scorer = InBall->GetLastThrower() ? InBall->GetLastThrower()->GetPlayerState<ABRPlayerState>() : nullptr;

	LogRouteTime(InBall->GetLastThrower(), TEXT("thrown in"));

	InBall->ReturnHome();

	AwardPoints(Team, Rules.ThrowInPoints, Scorer, TEXT("throws it in"));
}

void ABRGameMode::AwardPoints(uint8 Team, int32 Points, ABRPlayerState* Scorer, const FString& How)
{
	ABRGameState* GS = GetGameState<ABRGameState>();
	if (!GS || Team >= BRTeam::NumTeams)
	{
		return;
	}

	GS->AddTeamScore(Team, Points);

	if (Scorer)
	{
		Scorer->AddGoal();
	}

	const FString Who = Scorer ? Scorer->GetPlayerName() : BRTeam::GetName(Team);
	UE_LOG(LogBombingRun, Log, TEXT("%s %s for %s (+%d). Red %d - Blue %d"), *Who, *How, *BRTeam::GetName(Team), Points,
		GS->GetTeamScore(BRTeam::Red), GS->GetTeamScore(BRTeam::Blue));

	if (GS->GetTeamScore(Team) >= Rules.ScoreToWin)
	{
		GS->SetWinningTeam(Team);
		GS->Announce(FString::Printf(TEXT("%s TEAM WINS!"), *BRTeam::GetName(Team).ToUpper()), Team);

		// short break, then a fresh match on the same map
		GetWorldTimerManager().SetTimer(RestartTimer, this, &ABRGameMode::ResetMatch, Rules.RestartDelay, false);
	}
	else
	{
		GS->Announce(FString::Printf(TEXT("%s %s! +%d %s"), *Who, *How, Points, *BRTeam::GetName(Team)), Team);
	}
}

void ABRGameMode::ResetMatch()
{
	ABRGameState* GS = GetGameState<ABRGameState>();
	if (!GS)
	{
		return;
	}

	for (uint8 Team = 0; Team < BRTeam::NumTeams; ++Team)
	{
		GS->AddTeamScore(Team, -GS->GetTeamScore(Team));
	}
	GS->SetWinningTeam(BRTeam::None);
	GS->Announce(TEXT("New match! Get the ball!"), BRTeam::None);

	if (Ball)
	{
		Ball->ReturnHome();
	}

	// fresh bodies for everyone
	for (FConstPlayerControllerIterator It = GetWorld()->GetPlayerControllerIterator(); It; ++It)
	{
		if (APlayerController* PC = It->Get())
		{
			// destroying the body makes the controller ask for a new one (see ABRPlayerController)
			if (APawn* OldPawn = PC->GetPawn())
			{
				OldPawn->Destroy();
			}
			else
			{
				RestartPlayer(PC);
			}
		}
	}
}

void ABRGameMode::SetTuning(const FBRGameplayTuning& NewTuning)
{
	Tuning = NewTuning;

	if (ABRGameState* GS = GetGameState<ABRGameState>())
	{
		GS->SetTuning(Tuning);
	}

	if (Ball)
	{
		Ball->SetGravityScale(Tuning.GravityScale);
	}
}
