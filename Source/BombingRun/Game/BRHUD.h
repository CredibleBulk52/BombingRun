// Simple text HUD: team scores, ball status, announcements.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "BRHUD.generated.h"

UCLASS()
class BOMBINGRUN_API ABRHUD : public AHUD
{
	GENERATED_BODY()

public:

	virtual void DrawHUD() override;

protected:

	/** Draws text centred horizontally at the given height */
	void DrawDiscCamera(class UFont* Font, float UIScale);

	void DrawCentered(const FString& Text, float Y, const FLinearColor& Color, UFont* Font, float Scale = 1.0f);
};
