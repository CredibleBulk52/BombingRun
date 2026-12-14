#include "BRPlayerController.h"
#include "BRCharacter.h"
#include "BRGameState.h"
#include "BRBall.h"
#include "BRGameMode.h"
#include "BRMenuWidgets.h"
#include "BRGameInstance.h"
#include "BRKeyBindings.h"
#include "ShooterBulletCounterUI.h"
#include "EnhancedInputSubsystems.h"
#include "InputMappingContext.h"
#include "Engine/LocalPlayer.h"
#include "Blueprint/UserWidget.h"
#include "Components/InputComponent.h"
#include "Engine/World.h"

void ABRPlayerController::OnPawnDestroyed(AActor* DestroyedActor)
{
	// don't call the template version: it spawns pawns its own way
	if (!HasAuthority() || IsPendingKillPending())
	{
		return;
	}

	if (ABRGameMode* GM = GetWorld()->GetAuthGameMode<ABRGameMode>())
	{
		// only respawn if we don't already have a new body
		if (GetPawn() == nullptr || GetPawn() == DestroyedActor)
		{
			GM->RestartPlayer(this);
		}
	}
}

void ABRPlayerController::BeginPlay()
{
	Super::BeginPlay();

	// The main menu leaves input in UI-only mode with the cursor showing, and that carries over
	// when the match map opens (in a packaged game nothing else resets it), so the player could
	// neither move nor open the pause menu. Hand input back to the game.
	if (IsLocalController())
	{
		SetInputMode(FInputModeGameOnly());
		SetShowMouseCursor(false);

		// the template's ammo widget is made in Super::BeginPlay; our HUD replaces it
		if (BulletCounterUI)
		{
			BulletCounterUI->SetVisibility(ESlateVisibility::Collapsed);
		}
	}
}

void ABRPlayerController::SetupInputComponent()
{
	Super::SetupInputComponent();

	if (IsLocalPlayerController())
	{
		ApplyKeyBindings();

		// our HUD (ABRHUD) draws the crosshair, health and weapon panel, so hide the template's widget
		if (BulletCounterUI)
		{
			BulletCounterUI->SetVisibility(ESlateVisibility::Collapsed);
		}

		if (UBRGameInstance* GI = GetGameInstance<UBRGameInstance>())
		{
			GI->ApplyAudioSettings();
		}
	}

	if (InputComponent)
	{
		InputComponent->BindKey(EKeys::Escape, IE_Pressed, this, &ABRPlayerController::TogglePauseMenu);
		InputComponent->BindKey(EKeys::F10, IE_Pressed, this, &ABRPlayerController::TogglePauseMenu);

		// hold Tab for the scoreboard (don't eat the key, so other bindings still see it)
		FInputKeyBinding& TabDown = InputComponent->BindKey(EKeys::Tab, IE_Pressed, this, &ABRPlayerController::OpenScoreboard);
		TabDown.bConsumeInput = false;
		FInputKeyBinding& TabUp = InputComponent->BindKey(EKeys::Tab, IE_Released, this, &ABRPlayerController::CloseScoreboard);
		TabUp.bConsumeInput = false;
	}

	// lets the HUD's scoreboard buttons receive mouse clicks
	bEnableClickEvents = true;
	bEnableMouseOverEvents = true;
}

void ABRPlayerController::OpenScoreboard()
{
	if (bScoreboardOpen || (PauseMenu && PauseMenu->IsInViewport()))
	{
		return;
	}
	bScoreboardOpen = true;

	// pointer on, looking around paused; moving still works
	FInputModeGameAndUI Mode;
	Mode.SetHideCursorDuringCapture(false);
	Mode.SetLockMouseToViewportBehavior(EMouseLockMode::LockAlways);
	SetInputMode(Mode);
	SetShowMouseCursor(true);
	SetIgnoreLookInput(true);

	int32 SizeX = 0, SizeY = 0;
	GetViewportSize(SizeX, SizeY);
	SetMouseLocation(SizeX / 2, FMath::RoundToInt(SizeY * 0.78f));
}

void ABRPlayerController::CloseScoreboard()
{
	if (!bScoreboardOpen)
	{
		return;
	}
	bScoreboardOpen = false;

	SetIgnoreLookInput(false);
	if (!(PauseMenu && PauseMenu->IsInViewport()))
	{
		SetInputMode(FInputModeGameOnly());
		SetShowMouseCursor(false);
	}
}

void ABRPlayerController::ToggleScoreboard()
{
	if (bScoreboardOpen)
	{
		CloseScoreboard();
	}
	else
	{
		OpenScoreboard();
	}
}

void ABRPlayerController::TestGrabBall()
{
#if !UE_BUILD_SHIPPING
	// only on the machine that runs the match, so it can't be used as a cheat by clients
	if (HasAuthority())
	{
		const ABRGameState* GS = GetWorld()->GetGameState<ABRGameState>();
		if (ABRBall* Ball = GS ? GS->GetBall() : nullptr)
		{
			const bool bOk = Ball->TryPickup(Cast<ABRCharacter>(GetPawn()));
			UE_LOG(LogTemp, Display, TEXT("TestGrabBall: %s"), bOk ? TEXT("picked up") : TEXT("refused"));
		}
	}
#endif
}

void ABRPlayerController::RequestSwitchTeam()
{
	ServerSwitchTeam();
}

void ABRPlayerController::ServerSwitchTeam_Implementation()
{
	ABRGameMode* GM = GetWorld()->GetAuthGameMode<ABRGameMode>();
	FString Reason;
	if (GM && !GM->SwitchTeam(this, Reason) && !Reason.IsEmpty())
	{
		ClientHudNote(Reason);
	}
}

void ABRPlayerController::ClientHudNote_Implementation(const FString& Note)
{
	HudNote = Note;
	HudNoteTime = GetWorld()->GetRealTimeSeconds();
}

void ABRPlayerController::TogglePauseMenu()
{
	if (!IsLocalController())
	{
		return;
	}

	if (PauseMenu && PauseMenu->IsInViewport())
	{
		ClosePauseMenu();
		return;
	}

	if (!PauseMenu)
	{
		PauseMenu = CreateWidget<UBRPauseMenuWidget>(this, UBRPauseMenuWidget::StaticClass());
	}

	CloseScoreboard();

	if (PauseMenu)
	{
		PauseMenu->AddToViewport(10);

		FInputModeUIOnly Mode;
		Mode.SetWidgetToFocus(PauseMenu->TakeWidget());
		Mode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
		SetInputMode(Mode);
		SetShowMouseCursor(true);
	}
}

void ABRPlayerController::ClosePauseMenu()
{
	if (PauseMenu)
	{
		PauseMenu->RemoveFromParent();
	}

	SetInputMode(FInputModeGameOnly());
	SetShowMouseCursor(false);
}

void ABRPlayerController::ApplyKeyBindings()
{
	UEnhancedInputLocalPlayerSubsystem* Subsystem = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(GetLocalPlayer());
	const UBRGameInstance* GI = GetGameInstance<UBRGameInstance>();
	if (!Subsystem || !GI || !GI->GetSettings())
	{
		return;
	}

	// take out whatever is in use now (the shipped setups were added by the template controller)
	TArray<UInputMappingContext*> Originals;
	Originals.Append(DefaultMappingContexts);
	if (!ShouldUseTouchControls())
	{
		Originals.Append(MobileExcludedMappingContexts);
	}
	for (UInputMappingContext* Context : Originals)
	{
		Subsystem->RemoveMappingContext(Context);
	}
	for (UInputMappingContext* Context : ActiveContexts)
	{
		Subsystem->RemoveMappingContext(Context);
	}
	ActiveContexts.Reset();

	// and put back copies with the player's keys
	for (UInputMappingContext* Context : Originals)
	{
		UInputMappingContext* Rebound = BRKeyBindings::MakeRebound(Context, GI->GetSettings()->Controls.KeyOverrides, this);
		if (Rebound)
		{
			Subsystem->AddMappingContext(Rebound, 0);
			ActiveContexts.Add(Rebound);
		}
	}
}
