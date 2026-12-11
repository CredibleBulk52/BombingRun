#include "BRMenuGameMode.h"
#include "BRMenuWidgets.h"
#include "Blueprint/UserWidget.h"

ABRMenuGameMode::ABRMenuGameMode()
{
	PlayerControllerClass = ABRMenuPlayerController::StaticClass();
	DefaultPawnClass = nullptr;
}

void ABRMenuPlayerController::BeginPlay()
{
	Super::BeginPlay();

	if (!IsLocalController())
	{
		return;
	}

	Menu = CreateWidget<UBRMainMenuWidget>(this, UBRMainMenuWidget::StaticClass());
	if (Menu)
	{
		Menu->AddToViewport();

		FInputModeUIOnly Mode;
		Mode.SetWidgetToFocus(Menu->TakeWidget());
		Mode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
		SetInputMode(Mode);
	}
	SetShowMouseCursor(true);
}
