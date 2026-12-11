#include "BRMenuWidgets.h"
#include "BRGameInstance.h"
#include "BRGameMode.h"
#include "BRMutator.h"
#include "BRPlayerController.h"
#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/Button.h"
#include "Components/CheckBox.h"
#include "Components/EditableTextBox.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/Overlay.h"
#include "Components/OverlaySlot.h"
#include "Components/SizeBox.h"
#include "Components/SpinBox.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Components/WidgetSwitcher.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Styling/CoreStyle.h"

#define LOCTEXT_NAMESPACE "BRMenu"

namespace BRMenuStyle
{
	const FLinearColor Background(0.015f, 0.02f, 0.04f, 1.0f);
	const FLinearColor ButtonColor(0.12f, 0.25f, 0.6f, 1.0f);
	const FLinearColor Accent(1.0f, 0.75f, 0.2f, 1.0f);
	const FLinearColor Dim(0.65f, 0.68f, 0.75f, 1.0f);

	constexpr float LabelWidth = 260.0f;
	constexpr float ControlWidth = 180.0f;
	constexpr float ButtonWidth = 260.0f;

	enum EPage : int32 { Main = 0, Setup, Join, Name };
}

// ---------------------------------------------------------------------------
// Layout helpers

UBRGameInstance* UBRMenuWidgetBase::GetBRGameInstance() const
{
	return Cast<UBRGameInstance>(GetGameInstance());
}

UTextBlock* UBRMenuWidgetBase::MakeText(const FText& Text, int32 Size, const FLinearColor& Color, bool bBold)
{
	UTextBlock* Block = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
	Block->SetText(Text);
	Block->SetFont(FCoreStyle::GetDefaultFontStyle(bBold ? "Bold" : "Regular", Size));
	Block->SetColorAndOpacity(FSlateColor(Color));
	return Block;
}

UButton* UBRMenuWidgetBase::MakeButton(const FText& Label)
{
	UButton* Button = WidgetTree->ConstructWidget<UButton>(UButton::StaticClass());
	Button->SetBackgroundColor(BRMenuStyle::ButtonColor);

	UTextBlock* Text = MakeText(Label, 20, FLinearColor::White, true);
	Text->SetJustification(ETextJustify::Center);
	Button->AddChild(Text);
	return Button;
}

USpinBox* UBRMenuWidgetBase::MakeNumberBox(int32 Min, int32 Max, int32 Value)
{
	USpinBox* Box = WidgetTree->ConstructWidget<USpinBox>(USpinBox::StaticClass());
	Box->SetMinValue(Min);
	Box->SetMaxValue(Max);
	Box->SetMinSliderValue(Min);
	Box->SetMaxSliderValue(Max);
	Box->SetDelta(1.0f);
	Box->SetAlwaysUsesDeltaSnap(true);
	Box->SetMinFractionalDigits(0);
	Box->SetMaxFractionalDigits(0);
	Box->SetValue(Value);
	return Box;
}

void UBRMenuWidgetBase::AddCentered(UVerticalBox* Box, UWidget* Child, float SpaceBelow)
{
	UVerticalBoxSlot* Slot = Box->AddChildToVerticalBox(Child);
	Slot->SetHorizontalAlignment(HAlign_Center);
	Slot->SetPadding(FMargin(0.0f, 0.0f, 0.0f, SpaceBelow));
}

void UBRMenuWidgetBase::AddLabeledRow(UVerticalBox* Box, const FText& Label, UWidget* Control, const FText& ToolTip)
{
	UHorizontalBox* Row = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());

	USizeBox* LabelSize = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
	LabelSize->SetWidthOverride(BRMenuStyle::LabelWidth);
	LabelSize->AddChild(MakeText(Label, 18));
	Row->AddChildToHorizontalBox(LabelSize)->SetVerticalAlignment(VAlign_Center);

	USizeBox* ControlSize = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
	ControlSize->SetWidthOverride(BRMenuStyle::ControlWidth);
	ControlSize->AddChild(Control);
	Row->AddChildToHorizontalBox(ControlSize)->SetVerticalAlignment(VAlign_Center);

	if (!ToolTip.IsEmpty())
	{
		Row->AddChildToHorizontalBox(MakeText(ToolTip, 14, BRMenuStyle::Dim))->SetVerticalAlignment(VAlign_Center);
	}

	UVerticalBoxSlot* Slot = Box->AddChildToVerticalBox(Row);
	Slot->SetHorizontalAlignment(HAlign_Left);
	Slot->SetPadding(FMargin(0.0f, 3.0f));
}

void UBRMenuWidgetBase::AddButtonRow(UVerticalBox* Box, const TArray<UButton*>& Buttons)
{
	UHorizontalBox* Row = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
	for (UButton* Button : Buttons)
	{
		USizeBox* Size = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
		Size->SetWidthOverride(BRMenuStyle::ButtonWidth * 0.75f);
		Size->AddChild(Button);
		Row->AddChildToHorizontalBox(Size)->SetPadding(FMargin(8.0f, 0.0f));
	}

	UVerticalBoxSlot* Slot = Box->AddChildToVerticalBox(Row);
	Slot->SetHorizontalAlignment(HAlign_Center);
	Slot->SetPadding(FMargin(0.0f, 18.0f, 0.0f, 0.0f));
}

UVerticalBox* UBRMenuWidgetBase::MakeScreen(float BackgroundOpacity)
{
	UOverlay* Root = WidgetTree->ConstructWidget<UOverlay>(UOverlay::StaticClass());
	WidgetTree->RootWidget = Root;

	UBorder* Background = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass());
	FLinearColor Color = BRMenuStyle::Background;
	Color.A = BackgroundOpacity;
	Background->SetBrushColor(Color);
	UOverlaySlot* BackgroundSlot = Root->AddChildToOverlay(Background);
	BackgroundSlot->SetHorizontalAlignment(HAlign_Fill);
	BackgroundSlot->SetVerticalAlignment(VAlign_Fill);

	UVerticalBox* Column = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
	UOverlaySlot* ColumnSlot = Root->AddChildToOverlay(Column);
	ColumnSlot->SetHorizontalAlignment(HAlign_Center);
	ColumnSlot->SetVerticalAlignment(VAlign_Center);
	return Column;
}

// ---------------------------------------------------------------------------
// Main menu

void UBRMainMenuWidget::NativeOnInitialized()
{
	Super::NativeOnInitialized();

	const UBRGameInstance* GI = GetBRGameInstance();
	UVerticalBox* Column = MakeScreen(1.0f);

	const FString Title = GI ? GI->GameTitle : TEXT("Untitled Arena Game");
	AddCentered(Column, MakeText(FText::FromString(Title.ToUpper()), 56, BRMenuStyle::Accent, true), 4.0f);
	AddCentered(Column, MakeText(LOCTEXT("Subtitle", "Team ball arena"), 18, BRMenuStyle::Dim), 36.0f);

	Pages = WidgetTree->ConstructWidget<UWidgetSwitcher>(UWidgetSwitcher::StaticClass());
	Pages->AddChild(BuildMainPage());
	Pages->AddChild(BuildSetupPage());
	Pages->AddChild(BuildJoinPage());
	Pages->AddChild(BuildNamePage());
	AddCentered(Column, Pages, 24.0f);

	StatusLine = MakeText(FText::GetEmpty(), 16, BRMenuStyle::Accent);
	AddCentered(Column, StatusLine, 0.0f);

	LoadFromSettings();
	ShowPage(BRMenuStyle::Main);
}

void UBRMainMenuWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);

	if (const UBRGameInstance* GI = GetBRGameInstance())
	{
		StatusLine->SetText(GI->GetStatusText());
	}
}

UWidget* UBRMainMenuWidget::BuildMainPage()
{
	UVerticalBox* Page = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());

	PlayingAsLine = MakeText(FText::GetEmpty(), 16, BRMenuStyle::Dim);
	AddCentered(Page, PlayingAsLine, 16.0f);

	auto AddMenuButton = [this, Page](const FText& Label) -> UButton*
	{
		UButton* Button = MakeButton(Label);
		USizeBox* Size = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
		Size->SetWidthOverride(BRMenuStyle::ButtonWidth);
		Size->AddChild(Button);
		AddCentered(Page, Size, 10.0f);
		return Button;
	};

	AddMenuButton(LOCTEXT("Host", "Host Game"))->OnClicked.AddDynamic(this, &UBRMainMenuWidget::OnHostClicked);
	AddMenuButton(LOCTEXT("Join", "Join Game"))->OnClicked.AddDynamic(this, &UBRMainMenuWidget::OnJoinClicked);
	AddMenuButton(LOCTEXT("Name", "Player Name"))->OnClicked.AddDynamic(this, &UBRMainMenuWidget::OnNameClicked);
	AddMenuButton(LOCTEXT("Quit", "Quit"))->OnClicked.AddDynamic(this, &UBRMainMenuWidget::OnQuitClicked);

	return Page;
}

UWidget* UBRMainMenuWidget::BuildSetupPage()
{
	UVerticalBox* Page = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
	AddCentered(Page, MakeText(LOCTEXT("SetupTitle", "Match Setup"), 30, FLinearColor::White, true), 16.0f);

	AddCentered(Page, MakeText(LOCTEXT("MutatorsHeading", "Mutators"), 20, BRMenuStyle::Accent, true), 4.0f);
	MutatorBoxes.Reset();
	MutatorNames.Reset();
	for (const TSubclassOf<UBRMutator>& MutatorClass : ABRGameMode::GetMutatorRegistry())
	{
		const UBRMutator* Mutator = MutatorClass->GetDefaultObject<UBRMutator>();
		UCheckBox* Box = WidgetTree->ConstructWidget<UCheckBox>(UCheckBox::StaticClass());
		AddLabeledRow(Page, Mutator->GetDisplayName(), Box, Mutator->GetDescription());
		MutatorBoxes.Add(Box);
		MutatorNames.Add(Mutator->GetMutatorName());
	}

	UVerticalBox* Spacer = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
	AddCentered(Page, Spacer, 12.0f);
	AddCentered(Page, MakeText(LOCTEXT("RulesHeading", "Rules"), 20, BRMenuStyle::Accent, true), 4.0f);

	ScoreToWinBox = MakeNumberBox(1, 99, 15);
	AddLabeledRow(Page, LOCTEXT("ScoreToWin", "Score to win"), ScoreToWinBox);
	RunInBox = MakeNumberBox(0, 20, 7);
	AddLabeledRow(Page, LOCTEXT("RunIn", "Points for a run-in"), RunInBox, LOCTEXT("RunInTip", "Carry the ball into the goal"));
	ThrowInBox = MakeNumberBox(0, 20, 3);
	AddLabeledRow(Page, LOCTEXT("ThrowIn", "Points for a throw-in"), ThrowInBox, LOCTEXT("ThrowInTip", "Throw the ball through the goal"));
	TeamSizeBox = MakeNumberBox(1, 4, 4);
	AddLabeledRow(Page, LOCTEXT("TeamSize", "Players per team"), TeamSizeBox);
	FriendlyFireBox = WidgetTree->ConstructWidget<UCheckBox>(UCheckBox::StaticClass());
	AddLabeledRow(Page, LOCTEXT("FriendlyFire", "Friendly fire"), FriendlyFireBox, LOCTEXT("FriendlyFireTip", "Shots and teleports can kill teammates"));

	UButton* Back = MakeButton(LOCTEXT("Back", "Back"));
	Back->OnClicked.AddDynamic(this, &UBRMainMenuWidget::OnBackClicked);
	UButton* Start = MakeButton(LOCTEXT("StartMatch", "Start Match"));
	Start->OnClicked.AddDynamic(this, &UBRMainMenuWidget::OnStartMatchClicked);
	AddButtonRow(Page, { Back, Start });

	return Page;
}

UWidget* UBRMainMenuWidget::BuildJoinPage()
{
	UVerticalBox* Page = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
	AddCentered(Page, MakeText(LOCTEXT("JoinTitle", "Join a Game"), 30, FLinearColor::White, true), 16.0f);

	AddressBox = WidgetTree->ConstructWidget<UEditableTextBox>(UEditableTextBox::StaticClass());
	AddressBox->SetHintText(LOCTEXT("AddressHint", "e.g. 192.168.1.20"));
	USizeBox* Size = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
	Size->SetWidthOverride(BRMenuStyle::ButtonWidth * 1.5f);
	Size->AddChild(AddressBox);
	AddCentered(Page, MakeText(LOCTEXT("AddressLabel", "Host's IP address"), 18), 6.0f);
	AddCentered(Page, Size, 8.0f);
	AddCentered(Page, MakeText(LOCTEXT("AddressNote", "Same house: use the host's local IP. Over the internet the host needs UDP port 7777 forwarded."), 14, BRMenuStyle::Dim), 0.0f);

	UButton* Back = MakeButton(LOCTEXT("Back", "Back"));
	Back->OnClicked.AddDynamic(this, &UBRMainMenuWidget::OnBackClicked);
	UButton* Connect = MakeButton(LOCTEXT("Connect", "Join"));
	Connect->OnClicked.AddDynamic(this, &UBRMainMenuWidget::OnConnectClicked);
	AddButtonRow(Page, { Back, Connect });

	return Page;
}

UWidget* UBRMainMenuWidget::BuildNamePage()
{
	UVerticalBox* Page = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
	AddCentered(Page, MakeText(LOCTEXT("NameTitle", "Player Name"), 30, FLinearColor::White, true), 16.0f);

	NameBox = WidgetTree->ConstructWidget<UEditableTextBox>(UEditableTextBox::StaticClass());
	NameBox->SetHintText(LOCTEXT("NameHint", "Up to 20 letters or numbers"));
	USizeBox* Size = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
	Size->SetWidthOverride(BRMenuStyle::ButtonWidth * 1.5f);
	Size->AddChild(NameBox);
	AddCentered(Page, Size, 0.0f);

	UButton* Back = MakeButton(LOCTEXT("Back", "Back"));
	Back->OnClicked.AddDynamic(this, &UBRMainMenuWidget::OnBackClicked);
	UButton* Save = MakeButton(LOCTEXT("Save", "Save"));
	Save->OnClicked.AddDynamic(this, &UBRMainMenuWidget::OnSaveNameClicked);
	AddButtonRow(Page, { Back, Save });

	return Page;
}

void UBRMainMenuWidget::LoadFromSettings()
{
	const UBRGameInstance* GI = GetBRGameInstance();
	const UBRSettingsSave* Settings = GI ? GI->GetSettings() : nullptr;
	if (!Settings)
	{
		return;
	}

	const FBRMatchSetup& Setup = Settings->MatchSetup;
	for (int32 i = 0; i < MutatorBoxes.Num(); ++i)
	{
		MutatorBoxes[i]->SetIsChecked(Setup.Mutators.Contains(MutatorNames[i]));
	}
	ScoreToWinBox->SetValue(Setup.ScoreToWin);
	RunInBox->SetValue(Setup.RunInPoints);
	ThrowInBox->SetValue(Setup.ThrowInPoints);
	TeamSizeBox->SetValue(Setup.TeamSize);
	FriendlyFireBox->SetIsChecked(Setup.bFriendlyFire);

	AddressBox->SetText(FText::FromString(Settings->LastJoinAddress));
	NameBox->SetText(FText::FromString(Settings->PlayerName));
	PlayingAsLine->SetText(FText::Format(LOCTEXT("PlayingAs", "Playing as {0}"), FText::FromString(Settings->PlayerName)));
}

void UBRMainMenuWidget::ShowPage(int32 Index)
{
	Pages->SetActiveWidgetIndex(Index);
}

void UBRMainMenuWidget::OnHostClicked()
{
	ShowPage(BRMenuStyle::Setup);
}

void UBRMainMenuWidget::OnJoinClicked()
{
	ShowPage(BRMenuStyle::Join);
}

void UBRMainMenuWidget::OnNameClicked()
{
	ShowPage(BRMenuStyle::Name);
}

void UBRMainMenuWidget::OnQuitClicked()
{
	UKismetSystemLibrary::QuitGame(this, GetOwningPlayer(), EQuitPreference::Quit, false);
}

void UBRMainMenuWidget::OnBackClicked()
{
	LoadFromSettings();
	ShowPage(BRMenuStyle::Main);
}

void UBRMainMenuWidget::OnStartMatchClicked()
{
	UBRGameInstance* GI = GetBRGameInstance();
	if (!GI)
	{
		return;
	}

	FBRMatchSetup Setup;
	Setup.Mutators.Reset();
	for (int32 i = 0; i < MutatorBoxes.Num(); ++i)
	{
		if (MutatorBoxes[i]->IsChecked())
		{
			Setup.Mutators.Add(MutatorNames[i]);
		}
	}
	Setup.ScoreToWin = FMath::RoundToInt(ScoreToWinBox->GetValue());
	Setup.RunInPoints = FMath::RoundToInt(RunInBox->GetValue());
	Setup.ThrowInPoints = FMath::RoundToInt(ThrowInBox->GetValue());
	Setup.TeamSize = FMath::RoundToInt(TeamSizeBox->GetValue());
	Setup.bFriendlyFire = FriendlyFireBox->IsChecked();

	GI->HostMatch(Setup);
}

void UBRMainMenuWidget::OnConnectClicked()
{
	if (UBRGameInstance* GI = GetBRGameInstance())
	{
		const FString Address = AddressBox->GetText().ToString().TrimStartAndEnd();
		if (Address.IsEmpty())
		{
			GI->SetStatusText(LOCTEXT("NoAddress", "Type the host's IP address first."));
			return;
		}
		GI->JoinMatch(Address);
	}
}

void UBRMainMenuWidget::OnSaveNameClicked()
{
	if (UBRGameInstance* GI = GetBRGameInstance())
	{
		GI->SetPlayerName(NameBox->GetText().ToString());
	}
	OnBackClicked();
}

// ---------------------------------------------------------------------------
// In-game Esc menu

void UBRPauseMenuWidget::NativeOnInitialized()
{
	Super::NativeOnInitialized();
	SetIsFocusable(true);

	UVerticalBox* Column = MakeScreen(0.6f);
	AddCentered(Column, MakeText(LOCTEXT("PauseTitle", "Menu"), 36, FLinearColor::White, true), 8.0f);
	AddCentered(Column, MakeText(LOCTEXT("PauseNote", "The match keeps going while this is open."), 16, BRMenuStyle::Dim), 24.0f);

	const bool bHosting = GetWorld() && GetWorld()->GetNetMode() == NM_ListenServer;

	UButton* Resume = MakeButton(LOCTEXT("Resume", "Resume"));
	Resume->OnClicked.AddDynamic(this, &UBRPauseMenuWidget::OnResumeClicked);
	UButton* Leave = MakeButton(bHosting ? LOCTEXT("StopHosting", "End Match") : LOCTEXT("Leave", "Leave Match"));
	Leave->OnClicked.AddDynamic(this, &UBRPauseMenuWidget::OnLeaveClicked);

	for (UButton* Button : { Resume, Leave })
	{
		USizeBox* Size = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
		Size->SetWidthOverride(BRMenuStyle::ButtonWidth);
		Size->AddChild(Button);
		AddCentered(Column, Size, 10.0f);
	}

	if (bHosting)
	{
		AddCentered(Column, MakeText(LOCTEXT("HostNote", "You are hosting: ending the match sends everyone back to the menu."), 14, BRMenuStyle::Dim), 0.0f);
	}
}

FReply UBRPauseMenuWidget::NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	if (InKeyEvent.GetKey() == EKeys::Escape || InKeyEvent.GetKey() == EKeys::F10)
	{
		OnResumeClicked();
		return FReply::Handled();
	}
	return Super::NativeOnKeyDown(InGeometry, InKeyEvent);
}

void UBRPauseMenuWidget::OnResumeClicked()
{
	if (ABRPlayerController* PC = Cast<ABRPlayerController>(GetOwningPlayer()))
	{
		PC->ClosePauseMenu();
	}
}

void UBRPauseMenuWidget::OnLeaveClicked()
{
	if (UBRGameInstance* GI = GetBRGameInstance())
	{
		GI->ReturnToMenu();
	}
}

#undef LOCTEXT_NAMESPACE
