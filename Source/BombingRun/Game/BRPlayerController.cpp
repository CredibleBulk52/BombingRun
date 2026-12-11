#include "BRPlayerController.h"
#include "BRGameMode.h"
#include "BRMenuWidgets.h"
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
