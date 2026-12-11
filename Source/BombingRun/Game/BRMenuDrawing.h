// Small hand-drawn menu pieces: the lightning bolt in the title and the live preview panel beside each settings page.

#pragma once

#include "CoreMinimal.h"
#include "Components/Widget.h"
#include "BRSettingsSave.h"
#include "BRMenuDrawing.generated.h"

class SBRBolt;
class SBRPreview;

/** A glowing yellow lightning bolt, used as the slash in the game title */
UCLASS()
class BOMBINGRUN_API UBRBoltWidget : public UWidget
{
	GENERATED_BODY()

public:

	virtual void ReleaseSlateResources(bool bReleaseChildren) override;

protected:

	virtual TSharedRef<SWidget> RebuildWidget() override;

	TSharedPtr<SBRBolt> Bolt;
};

/** What the preview panel is showing */
enum class EBRPreviewMode : uint8
{
	None,
	Character,
	Crosshair,
	Hud,
	FieldOfView,
	Audio,
	Video,
	Card,
};

/** Everything the preview panel might need; the menu fills in the parts for the current page */
struct FBRPreviewData
{
	EBRPreviewMode Mode = EBRPreviewMode::None;

	FString PlayerName;
	FLinearColor Accent = FLinearColor::White;

	FBRCrosshairSettings Crosshair;
	FBRHudSettings Hud;

	float FieldOfView = 90.0f;
	float Sensitivity = 1.0f;

	float MasterVolume = 1.0f;
	float EffectsVolume = 1.0f;
	float MusicVolume = 1.0f;

	FIntPoint Resolution = FIntPoint(1920, 1080);
	FString VideoLine1;
	FString VideoLine2;

	/** Card mode: a heading and lines of text */
	FString CardTitle;
	TArray<FString> CardLines;
};

/** The live preview to the right of each settings page */
UCLASS()
class BOMBINGRUN_API UBRPreviewWidget : public UWidget
{
	GENERATED_BODY()

public:

	void SetData(const FBRPreviewData& InData);

	virtual void ReleaseSlateResources(bool bReleaseChildren) override;

protected:

	virtual TSharedRef<SWidget> RebuildWidget() override;

	FBRPreviewData Data;
	TSharedPtr<SBRPreview> Preview;
};
