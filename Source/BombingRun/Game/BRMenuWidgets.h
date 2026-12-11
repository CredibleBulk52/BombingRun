// Menu screens, built entirely in C++ (no widget blueprints): the main menu with its pages, and the in-game Esc menu.

#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "BRMenuWidgets.generated.h"

class UButton;
class UCheckBox;
class UEditableTextBox;
class UPanelWidget;
class USpinBox;
class UTextBlock;
class UVerticalBox;
class UWidget;
class UWidgetSwitcher;
class UBRGameInstance;

/** Shared helpers for building simple menu layouts in code */
UCLASS(Abstract)
class BOMBINGRUN_API UBRMenuWidgetBase : public UUserWidget
{
	GENERATED_BODY()

protected:

	UTextBlock* MakeText(const FText& Text, int32 Size, const FLinearColor& Color = FLinearColor::White, bool bBold = false);
	UButton* MakeButton(const FText& Label);
	USpinBox* MakeNumberBox(int32 Min, int32 Max, int32 Value);

	/** Adds a child to a vertical box, centred, with some space below */
	void AddCentered(UVerticalBox* Box, UWidget* Child, float SpaceBelow = 12.0f);

	/** Adds a "label .... control" row to a vertical box */
	void AddLabeledRow(UVerticalBox* Box, const FText& Label, UWidget* Control, const FText& ToolTip = FText::GetEmpty());

	/** Adds buttons side by side, centred */
	void AddButtonRow(UVerticalBox* Box, const TArray<UButton*>& Buttons);

	/** Full-screen dark background holding a centred column; returns the column */
	UVerticalBox* MakeScreen(float BackgroundOpacity);

	UBRGameInstance* GetBRGameInstance() const;
};

/** The main menu: title, then pages for Host (match setup), Join, and Player Name */
UCLASS()
class BOMBINGRUN_API UBRMainMenuWidget : public UBRMenuWidgetBase
{
	GENERATED_BODY()

protected:

	virtual void NativeOnInitialized() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

	UPROPERTY() TObjectPtr<UWidgetSwitcher> Pages;
	UPROPERTY() TObjectPtr<UTextBlock> StatusLine;
	UPROPERTY() TObjectPtr<UTextBlock> PlayingAsLine;

	// match setup page
	UPROPERTY() TArray<TObjectPtr<UCheckBox>> MutatorBoxes;
	TArray<FString> MutatorNames;
	UPROPERTY() TObjectPtr<USpinBox> ScoreToWinBox;
	UPROPERTY() TObjectPtr<USpinBox> RunInBox;
	UPROPERTY() TObjectPtr<USpinBox> ThrowInBox;
	UPROPERTY() TObjectPtr<USpinBox> TeamSizeBox;
	UPROPERTY() TObjectPtr<UCheckBox> FriendlyFireBox;

	// join page
	UPROPERTY() TObjectPtr<UEditableTextBox> AddressBox;

	// name page
	UPROPERTY() TObjectPtr<UEditableTextBox> NameBox;

	UWidget* BuildMainPage();
	UWidget* BuildSetupPage();
	UWidget* BuildJoinPage();
	UWidget* BuildNamePage();

	/** Copies the saved settings into the boxes */
	void LoadFromSettings();

	void ShowPage(int32 Index);

	UFUNCTION() void OnHostClicked();
	UFUNCTION() void OnJoinClicked();
	UFUNCTION() void OnNameClicked();
	UFUNCTION() void OnQuitClicked();
	UFUNCTION() void OnBackClicked();
	UFUNCTION() void OnStartMatchClicked();
	UFUNCTION() void OnConnectClicked();
	UFUNCTION() void OnSaveNameClicked();
};

/** The in-game Esc menu: resume or leave */
UCLASS()
class BOMBINGRUN_API UBRPauseMenuWidget : public UBRMenuWidgetBase
{
	GENERATED_BODY()

protected:

	virtual void NativeOnInitialized() override;
	virtual FReply NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent) override;

	UFUNCTION() void OnResumeClicked();
	UFUNCTION() void OnLeaveClicked();
};
