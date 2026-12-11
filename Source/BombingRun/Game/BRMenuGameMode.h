// Game mode and controller for the main menu map: no players spawn, the menu just shows.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/PlayerController.h"
#include "BRMenuGameMode.generated.h"

class UBRMainMenuWidget;

UCLASS()
class BOMBINGRUN_API ABRMenuPlayerController : public APlayerController
{
	GENERATED_BODY()

protected:

	UPROPERTY()
	TObjectPtr<UBRMainMenuWidget> Menu;

	virtual void BeginPlay() override;
};

UCLASS()
class BOMBINGRUN_API ABRMenuGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:

	ABRMenuGameMode();

	/** Nobody gets a body in the menu */
	virtual void HandleStartingNewPlayer_Implementation(APlayerController* NewPlayer) override {}
};
