// Menu screens, built entirely in C++ (no widget blueprints): the start menu with all its pages, and the in-game Esc menu.

#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Components/Button.h"
#include "BRSettingsSave.h"
#include "BRMenuWidgets.generated.h"

class UBorder;
class UCheckBox;
class UComboBoxString;
class UEditableTextBox;
class UInputKeySelector;
class USpinBox;
class UTextBlock;
class UVerticalBox;
class UWidget;
class UWidgetSwitcher;
class UBRGameInstance;
class UBRPreviewWidget;

/** A button that runs a C++ function when clicked, so each one doesn't need its own handler */
UCLASS()
class BOMBINGRUN_API UBRMenuButton : public UButton
{
	GENERATED_BODY()

public:

	TFunction<void()> OnPressed;

	UFUNCTION()
	void HandleClicked() { if (OnPressed) { OnPressed(); } }
};

/** Shared helpers for building simple menu layouts in code */
UCLASS(Abstract)
class BOMBINGRUN_API UBRMenuWidgetBase : public UUserWidget
{
	GENERATED_BODY()

protected:

	UTextBlock* MakeText(const FText& Text, int32 Size, const FLinearColor& Color = FLinearColor::White, bool bBold = false);
	UBRMenuButton* MakeButton(const FText& Label, TFunction<void()> OnPressed);
	USpinBox* MakeNumberBox(float Min, float Max, float Step, int32 Decimals);
	UComboBoxString* MakeChoice(const TArray<FText>& Options);
	UCheckBox* MakeCheckBox();

	/** Adds a child to a vertical box, centred, with some space below */
	void AddCentered(UVerticalBox* Box, UWidget* Child, float SpaceBelow = 12.0f);

	/** Adds a wide button to a vertical box, centred */
	UBRMenuButton* AddMenuButton(UVerticalBox* Box, const FText& Label, TFunction<void()> OnPressed);

	/** Adds a "label .... control  (note)" row to a vertical box */
	void AddLabeledRow(UVerticalBox* Box, const FText& Label, UWidget* Control, const FText& Note = FText::GetEmpty());

	/** Adds buttons side by side, centred */
	void AddButtonRow(UVerticalBox* Box, const TArray<UBRMenuButton*>& Buttons);

	/** A page: vertical box with a heading */
	UVerticalBox* MakePage(const FText& Heading);

	/** Full-screen dark background holding a centred column; returns the column */
	UVerticalBox* MakeScreen(float BackgroundOpacity);

	UBRGameInstance* GetBRGameInstance() const;
};

/** The start menu: title, then pages for Play, Personalize and Settings */
UCLASS()
class BOMBINGRUN_API UBRMainMenuWidget : public UBRMenuWidgetBase
{
	GENERATED_BODY()

public:

	/** Settings pages shown in the middle of the hub, in switcher order */
	enum class EPage : int32
	{
		HostSetup, Join,
		Profile, Crosshair, Hud,
		Controls, Keys, Video, Audio,
		Count
	};

	/** Tabs across the top of the hub */
	enum class ETab : int32 { Play, Personalize, Settings, Count };

protected:

	virtual void NativeOnInitialized() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

	/** Home screen (title + big buttons) or the hub (tabs, categories, page, preview) */
	UPROPERTY() TObjectPtr<UWidgetSwitcher> Screens;
	UPROPERTY() TObjectPtr<UWidgetSwitcher> Pages;
	UPROPERTY() TObjectPtr<UTextBlock> StatusLine;
	UPROPERTY() TObjectPtr<UTextBlock> PlayingAsLine;
	UPROPERTY() TObjectPtr<UBRPreviewWidget> Preview;

	UPROPERTY() TArray<TObjectPtr<UBRMenuButton>> TabButtons;
	UPROPERTY() TObjectPtr<UVerticalBox> NavBox;
	UPROPERTY() TArray<TObjectPtr<UBRMenuButton>> NavButtons;
	TArray<EPage> NavPages;

	EPage CurrentPage = EPage::HostSetup;
	ETab CurrentTab = ETab::Play;

	// match setup
	UPROPERTY() TArray<TObjectPtr<UCheckBox>> MutatorBoxes;
	TArray<FString> MutatorNames;
	UPROPERTY() TObjectPtr<USpinBox> ScoreToWinBox;
	UPROPERTY() TObjectPtr<USpinBox> RunInBox;
	UPROPERTY() TObjectPtr<USpinBox> ThrowInBox;
	UPROPERTY() TObjectPtr<USpinBox> TeamSizeBox;
	UPROPERTY() TObjectPtr<USpinBox> JumpCountBox;
	UPROPERTY() TObjectPtr<UCheckBox> FriendlyFireBox;
	UPROPERTY() TObjectPtr<UComboBoxString> MapChoice;

	// join
	UPROPERTY() TObjectPtr<UEditableTextBox> AddressBox;

	// profile
	UPROPERTY() TObjectPtr<UEditableTextBox> NameBox;
	UPROPERTY() TObjectPtr<UComboBoxString> CharacterChoice;
	UPROPERTY() TObjectPtr<UComboBoxString> AccentChoice;
	UPROPERTY() TObjectPtr<UBorder> AccentSwatch;

	// crosshair
	UPROPERTY() TObjectPtr<UComboBoxString> CrosshairStyleChoice;
	UPROPERTY() TObjectPtr<USpinBox> CrosshairSizeBox;
	UPROPERTY() TObjectPtr<USpinBox> CrosshairThicknessBox;
	UPROPERTY() TObjectPtr<USpinBox> CrosshairGapBox;
	UPROPERTY() TObjectPtr<UComboBoxString> CrosshairColorChoice;
	UPROPERTY() TObjectPtr<USpinBox> CrosshairOpacityBox;

	// HUD
	UPROPERTY() TObjectPtr<UComboBoxString> HudLayoutChoice;
	UPROPERTY() TObjectPtr<USpinBox> HudScaleBox;
	UPROPERTY() TObjectPtr<USpinBox> HudOpacityBox;
	UPROPERTY() TObjectPtr<UCheckBox> HudTeamLineBox;
	UPROPERTY() TObjectPtr<UCheckBox> HudMutatorsBox;
	UPROPERTY() TObjectPtr<UCheckBox> HudBallStatusBox;

	// controls
	UPROPERTY() TObjectPtr<USpinBox> SensitivityBox;
	UPROPERTY() TObjectPtr<UCheckBox> InvertYBox;
	UPROPERTY() TObjectPtr<USpinBox> FieldOfViewBox;

	// key bindings, one selector per entry in BRKeyBindings::GetBindableKeys()
	UPROPERTY() TArray<TObjectPtr<UInputKeySelector>> KeySelectors;
	TArray<FKey> ShownKeys;

	// video
	UPROPERTY() TObjectPtr<UComboBoxString> WindowModeChoice;
	UPROPERTY() TObjectPtr<UComboBoxString> ResolutionChoice;
	UPROPERTY() TObjectPtr<UComboBoxString> FrameCapChoice;
	UPROPERTY() TObjectPtr<UCheckBox> VSyncBox;
	TArray<FIntPoint> Resolutions;

	// audio
	UPROPERTY() TObjectPtr<USpinBox> MasterVolumeBox;
	UPROPERTY() TObjectPtr<USpinBox> EffectsVolumeBox;
	UPROPERTY() TObjectPtr<USpinBox> MusicVolumeBox;

	UWidget* BuildTitle(float Size);
	UWidget* BuildHome();
	UWidget* BuildHub();
	UWidget* BuildSetupPage();
	UWidget* BuildJoinPage();
	UWidget* BuildProfilePage();
	UWidget* BuildCrosshairPage();
	UWidget* BuildHudPage();
	UWidget* BuildControlsPage();
	UWidget* BuildKeysPage();
	UWidget* BuildVideoPage();
	UWidget* BuildAudioPage();

	/** Copies the saved settings into every control (also used to throw away unsaved changes) */
	void LoadFromSettings();

	/** Reads the crosshair controls into settings */
	FBRCrosshairSettings ReadCrosshairControls() const;

	/** Checks the key selectors for a new key, swapping with any other action that had it */
	void UpdateKeyBindings();

	void ShowHome();
	void ShowTab(ETab Tab);
	void ShowPage(EPage Page);

	/** Fills the preview panel for the current page from the (unsaved) controls */
	void UpdatePreview();

	/** Gives a row of buttons the selected/unselected look */
	static void SetSelected(UBRMenuButton* Button, bool bSelected);

	virtual FReply NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent) override;

	void StartMatch();
	void ConnectToHost();
	void SaveProfile();
	void SaveCrosshair();
	void SaveHud();
	void SaveControls();
	void ResetKeys();
	void ApplyVideo();
	void SaveAudio();
};

/** The in-game Esc menu: resume or leave */
UCLASS()
class BOMBINGRUN_API UBRPauseMenuWidget : public UBRMenuWidgetBase
{
	GENERATED_BODY()

protected:

	virtual void NativeOnInitialized() override;
	virtual FReply NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent) override;

	void Resume();
	void Leave();
};
