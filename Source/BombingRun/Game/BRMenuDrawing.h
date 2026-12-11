// Small hand-drawn menu pieces: the lightning bolt in the title and the crosshair preview.

#pragma once

#include "CoreMinimal.h"
#include "Components/Widget.h"
#include "BRSettingsSave.h"
#include "BRMenuDrawing.generated.h"

class SBRBolt;
class SBRCrosshairPreview;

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

/** Shows a crosshair exactly as the HUD will draw it, on a dark square */
UCLASS()
class BOMBINGRUN_API UBRCrosshairPreviewWidget : public UWidget
{
	GENERATED_BODY()

public:

	void SetSettings(const FBRCrosshairSettings& InSettings);

	virtual void ReleaseSlateResources(bool bReleaseChildren) override;

protected:

	virtual TSharedRef<SWidget> RebuildWidget() override;

	FBRCrosshairSettings Settings;
	TSharedPtr<SBRCrosshairPreview> Preview;
};
