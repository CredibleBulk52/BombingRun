#include "BRPlayerController.h"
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

void ABRPlayerController::SetupInputComponent()
{
	Super::SetupInputComponent();

	if (IsLocalPlayerController())
	{
		ApplyKeyBindings();

		// our HUD draws the crosshair the player picked, so hide the template's centre dot
		if (BulletCounterUI)
		{
			if (UWidget* TemplateCrosshair = BulletCounterUI->GetWidgetFromName(TEXT("Image_58")))
			{
				TemplateCrosshair->SetVisibility(ESlateVisibility::Collapsed);
			}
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
	}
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
