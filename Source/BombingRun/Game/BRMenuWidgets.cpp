#include "BRMenuWidgets.h"
#include "BRCrosshair.h"
#include "BRGameInstance.h"
#include "BRGameMode.h"
#include "BRKeyBindings.h"
#include "BRMenuDrawing.h"
#include "BRMutator.h"
#include "BRPlayerController.h"
#include "BRTypes.h"
#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/CheckBox.h"
#include "Components/ComboBoxString.h"
#include "Components/EditableTextBox.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/InputKeySelector.h"
#include "Components/Overlay.h"
#include "Components/OverlaySlot.h"
#include "Components/ScrollBox.h"
#include "Components/SizeBox.h"
#include "Components/SpinBox.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Components/WidgetSwitcher.h"
#include "Framework/Commands/InputChord.h"
#include "GameFramework/GameUserSettings.h"
#include "Engine/Engine.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Styling/CoreStyle.h"

#define LOCTEXT_NAMESPACE "BRMenu"

namespace BRMenuStyle
{
	const FLinearColor Background(0.015f, 0.02f, 0.04f, 1.0f);
	const FLinearColor ButtonColor(0.12f, 0.25f, 0.6f, 1.0f);
	const FLinearColor Accent(1.0f, 0.75f, 0.2f, 1.0f);
	const FLinearColor Dim(0.65f, 0.68f, 0.75f, 1.0f);
	const FLinearColor TitleRed(1.0f, 0.12f, 0.08f, 1.0f);
	const FLinearColor TitleBlue(0.1f, 0.4f, 1.0f, 1.0f);

	constexpr float LabelWidth = 280.0f;
	constexpr float ControlWidth = 220.0f;
	constexpr float ButtonWidth = 300.0f;

	const TArray<int32> FrameCaps = { 30, 60, 90, 120, 144, 0 };
}

using EPage = UBRMainMenuWidget::EPage;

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

UBRMenuButton* UBRMenuWidgetBase::MakeButton(const FText& Label, TFunction<void()> OnPressed)
{
	UBRMenuButton* Button = WidgetTree->ConstructWidget<UBRMenuButton>(UBRMenuButton::StaticClass());
	Button->SetBackgroundColor(BRMenuStyle::ButtonColor);
	Button->OnPressed = MoveTemp(OnPressed);
	Button->OnClicked.AddDynamic(Button, &UBRMenuButton::HandleClicked);

	UTextBlock* Text = MakeText(Label, 20, FLinearColor::White, true);
	Text->SetJustification(ETextJustify::Center);
	Button->AddChild(Text);
	return Button;
}

USpinBox* UBRMenuWidgetBase::MakeNumberBox(float Min, float Max, float Step, int32 Decimals)
{
	USpinBox* Box = WidgetTree->ConstructWidget<USpinBox>(USpinBox::StaticClass());
	Box->SetMinValue(Min);
	Box->SetMaxValue(Max);
	Box->SetMinSliderValue(Min);
	Box->SetMaxSliderValue(Max);
	Box->SetDelta(Step);
	Box->SetAlwaysUsesDeltaSnap(true);
	Box->SetMinFractionalDigits(Decimals);
	Box->SetMaxFractionalDigits(Decimals);
	Box->SetValue(Min);
	return Box;
}

UComboBoxString* UBRMenuWidgetBase::MakeChoice(const TArray<FText>& Options)
{
	UComboBoxString* Combo = WidgetTree->ConstructWidget<UComboBoxString>(UComboBoxString::StaticClass());
	for (const FText& Option : Options)
	{
		Combo->AddOption(Option.ToString());
	}
	Combo->SetSelectedIndex(0);
	return Combo;
}

UCheckBox* UBRMenuWidgetBase::MakeCheckBox()
{
	return WidgetTree->ConstructWidget<UCheckBox>(UCheckBox::StaticClass());
}

void UBRMenuWidgetBase::AddCentered(UVerticalBox* Box, UWidget* Child, float SpaceBelow)
{
	UVerticalBoxSlot* RowSlot = Box->AddChildToVerticalBox(Child);
	RowSlot->SetHorizontalAlignment(HAlign_Center);
	RowSlot->SetPadding(FMargin(0.0f, 0.0f, 0.0f, SpaceBelow));
}

UBRMenuButton* UBRMenuWidgetBase::AddMenuButton(UVerticalBox* Box, const FText& Label, TFunction<void()> OnPressed)
{
	UBRMenuButton* Button = MakeButton(Label, MoveTemp(OnPressed));
	USizeBox* Size = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
	Size->SetWidthOverride(BRMenuStyle::ButtonWidth);
	Size->AddChild(Button);
	AddCentered(Box, Size, 10.0f);
	return Button;
}

void UBRMenuWidgetBase::AddLabeledRow(UVerticalBox* Box, const FText& Label, UWidget* Control, const FText& Note)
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

	if (!Note.IsEmpty())
	{
		UHorizontalBoxSlot* NoteSlot = Row->AddChildToHorizontalBox(MakeText(Note, 14, BRMenuStyle::Dim));
		NoteSlot->SetVerticalAlignment(VAlign_Center);
		NoteSlot->SetPadding(FMargin(12.0f, 0.0f, 0.0f, 0.0f));
	}

	UVerticalBoxSlot* RowSlot = Box->AddChildToVerticalBox(Row);
	RowSlot->SetHorizontalAlignment(HAlign_Left);
	RowSlot->SetPadding(FMargin(0.0f, 3.0f));
}

void UBRMenuWidgetBase::AddButtonRow(UVerticalBox* Box, const TArray<UBRMenuButton*>& Buttons)
{
	UHorizontalBox* Row = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
	for (UBRMenuButton* Button : Buttons)
	{
		USizeBox* Size = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
		Size->SetWidthOverride(BRMenuStyle::ButtonWidth * 0.7f);
		Size->AddChild(Button);
		Row->AddChildToHorizontalBox(Size)->SetPadding(FMargin(8.0f, 0.0f));
	}

	UVerticalBoxSlot* RowSlot = Box->AddChildToVerticalBox(Row);
	RowSlot->SetHorizontalAlignment(HAlign_Center);
	RowSlot->SetPadding(FMargin(0.0f, 18.0f, 0.0f, 0.0f));
}

UVerticalBox* UBRMenuWidgetBase::MakePage(const FText& Heading)
{
	UVerticalBox* Page = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
	if (!Heading.IsEmpty())
	{
		AddCentered(Page, MakeText(Heading, 30, FLinearColor::White, true), 16.0f);
	}
	return Page;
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
// Start menu: building

void UBRMainMenuWidget::NativeOnInitialized()
{
	Super::NativeOnInitialized();
	SetIsFocusable(true);

	ParentPages.Init(EPage::Main, static_cast<int32>(EPage::Count));
	ParentPages[static_cast<int32>(EPage::HostSetup)] = EPage::Play;
	ParentPages[static_cast<int32>(EPage::Join)] = EPage::Play;
	ParentPages[static_cast<int32>(EPage::Profile)] = EPage::Personalize;
	ParentPages[static_cast<int32>(EPage::Crosshair)] = EPage::Personalize;
	ParentPages[static_cast<int32>(EPage::Hud)] = EPage::Personalize;
	ParentPages[static_cast<int32>(EPage::Controls)] = EPage::Settings;
	ParentPages[static_cast<int32>(EPage::Keys)] = EPage::Settings;
	ParentPages[static_cast<int32>(EPage::Video)] = EPage::Settings;
	ParentPages[static_cast<int32>(EPage::Audio)] = EPage::Settings;

	UVerticalBox* Column = MakeScreen(1.0f);
	AddCentered(Column, BuildTitle(), 32.0f);

	// pages, in the same order as EPage
	Pages = WidgetTree->ConstructWidget<UWidgetSwitcher>(UWidgetSwitcher::StaticClass());
	Pages->AddChild(BuildMainPage());
	Pages->AddChild(BuildPlayPage());
	Pages->AddChild(BuildSetupPage());
	Pages->AddChild(BuildJoinPage());
	Pages->AddChild(BuildPersonalizePage());
	Pages->AddChild(BuildProfilePage());
	Pages->AddChild(BuildCrosshairPage());
	Pages->AddChild(BuildHudPage());
	Pages->AddChild(BuildSettingsPage());
	Pages->AddChild(BuildControlsPage());
	Pages->AddChild(BuildKeysPage());
	Pages->AddChild(BuildVideoPage());
	Pages->AddChild(BuildAudioPage());
	AddCentered(Column, Pages, 24.0f);

	StatusLine = MakeText(FText::GetEmpty(), 16, BRMenuStyle::Accent);
	AddCentered(Column, StatusLine, 0.0f);

	LoadFromSettings();
	ShowPage(EPage::Main);
}

UWidget* UBRMainMenuWidget::BuildTitle()
{
	const UBRGameInstance* GI = GetBRGameInstance();
	const FString Title = GI ? GI->GameTitle : TEXT("Blast/Fumble");

	auto TitleWord = [this](const FString& Word, const FLinearColor& Color)
	{
		UTextBlock* Text = MakeText(FText::FromString(Word.ToUpper()), 76, Color, true);
		FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle("Bold", 76);
		Font.OutlineSettings.OutlineSize = 3;
		Font.OutlineSettings.OutlineColor = FLinearColor(0.0f, 0.0f, 0.0f, 0.9f);
		Font.LetterSpacing = 80;
		Text->SetFont(Font);
		return Text;
	};

	UHorizontalBox* Row = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());

	// "First/Second": first word red, a lightning bolt for the slash, second word blue
	FString First, Second;
	if (Title.Split(TEXT("/"), &First, &Second))
	{
		Row->AddChildToHorizontalBox(TitleWord(First, BRMenuStyle::TitleRed))->SetVerticalAlignment(VAlign_Center);

		USizeBox* BoltSize = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
		BoltSize->SetWidthOverride(84.0f);
		BoltSize->SetHeightOverride(110.0f);
		BoltSize->AddChild(WidgetTree->ConstructWidget<UBRBoltWidget>(UBRBoltWidget::StaticClass()));
		UHorizontalBoxSlot* BoltSlot = Row->AddChildToHorizontalBox(BoltSize);
		BoltSlot->SetVerticalAlignment(VAlign_Center);
		BoltSlot->SetPadding(FMargin(6.0f, 0.0f));

		Row->AddChildToHorizontalBox(TitleWord(Second, BRMenuStyle::TitleBlue))->SetVerticalAlignment(VAlign_Center);
	}
	else
	{
		Row->AddChildToHorizontalBox(TitleWord(Title, BRMenuStyle::Accent));
	}
	return Row;
}

UWidget* UBRMainMenuWidget::BuildMainPage()
{
	UVerticalBox* Page = MakePage(FText::GetEmpty());

	PlayingAsLine = MakeText(FText::GetEmpty(), 16, BRMenuStyle::Dim);
	AddCentered(Page, PlayingAsLine, 16.0f);

	AddMenuButton(Page, LOCTEXT("Play", "Play"), [this]() { ShowPage(EPage::Play); });
	AddMenuButton(Page, LOCTEXT("Personalize", "Personalize"), [this]() { ShowPage(EPage::Personalize); });
	AddMenuButton(Page, LOCTEXT("Settings", "Settings"), [this]() { ShowPage(EPage::Settings); });
	AddMenuButton(Page, LOCTEXT("Quit", "Quit"), [this]()
	{
		UKismetSystemLibrary::QuitGame(this, GetOwningPlayer(), EQuitPreference::Quit, false);
	});
	return Page;
}

UWidget* UBRMainMenuWidget::BuildPlayPage()
{
	UVerticalBox* Page = MakePage(LOCTEXT("PlayTitle", "Play"));
	AddMenuButton(Page, LOCTEXT("Host", "Host Game"), [this]() { ShowPage(EPage::HostSetup); });
	AddMenuButton(Page, LOCTEXT("Join", "Join Game"), [this]() { ShowPage(EPage::Join); });
	AddCentered(Page, MakeText(LOCTEXT("BrowserSoon", "A game browser is coming later. For now, join by IP address."), 14, BRMenuStyle::Dim), 12.0f);
	AddMenuButton(Page, LOCTEXT("Back", "Back"), [this]() { GoBack(); });
	return Page;
}

UWidget* UBRMainMenuWidget::BuildSetupPage()
{
	UVerticalBox* Page = MakePage(LOCTEXT("SetupTitle", "Match Setup"));

	AddCentered(Page, MakeText(LOCTEXT("MutatorsHeading", "Mutators"), 20, BRMenuStyle::Accent, true), 4.0f);
	MutatorBoxes.Reset();
	MutatorNames.Reset();
	for (const TSubclassOf<UBRMutator>& MutatorClass : ABRGameMode::GetMutatorRegistry())
	{
		const UBRMutator* Mutator = MutatorClass->GetDefaultObject<UBRMutator>();
		UCheckBox* Box = MakeCheckBox();
		AddLabeledRow(Page, Mutator->GetDisplayName(), Box, Mutator->GetDescription());
		MutatorBoxes.Add(Box);
		MutatorNames.Add(Mutator->GetMutatorName());
	}

	AddCentered(Page, MakeText(LOCTEXT("RulesHeading", "Rules"), 20, BRMenuStyle::Accent, true), 4.0f);
	ScoreToWinBox = MakeNumberBox(1, 99, 1, 0);
	AddLabeledRow(Page, LOCTEXT("ScoreToWin", "Score to win"), ScoreToWinBox);
	RunInBox = MakeNumberBox(0, 20, 1, 0);
	AddLabeledRow(Page, LOCTEXT("RunIn", "Points for a run-in"), RunInBox, LOCTEXT("RunInTip", "Carry the ball into the goal"));
	ThrowInBox = MakeNumberBox(0, 20, 1, 0);
	AddLabeledRow(Page, LOCTEXT("ThrowIn", "Points for a throw-in"), ThrowInBox, LOCTEXT("ThrowInTip", "Throw the ball through the goal"));
	TeamSizeBox = MakeNumberBox(1, 4, 1, 0);
	AddLabeledRow(Page, LOCTEXT("TeamSize", "Players per team"), TeamSizeBox);
	FriendlyFireBox = MakeCheckBox();
	AddLabeledRow(Page, LOCTEXT("FriendlyFire", "Friendly fire"), FriendlyFireBox, LOCTEXT("FriendlyFireTip", "Shots and teleports can kill teammates"));

	AddButtonRow(Page, {
		MakeButton(LOCTEXT("Back", "Back"), [this]() { GoBack(); }),
		MakeButton(LOCTEXT("StartMatch", "Start Match"), [this]() { StartMatch(); }),
	});
	return Page;
}

UWidget* UBRMainMenuWidget::BuildJoinPage()
{
	UVerticalBox* Page = MakePage(LOCTEXT("JoinTitle", "Join a Game"));

	AddressBox = WidgetTree->ConstructWidget<UEditableTextBox>(UEditableTextBox::StaticClass());
	AddressBox->SetHintText(LOCTEXT("AddressHint", "e.g. 192.168.1.20"));
	USizeBox* Size = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
	Size->SetWidthOverride(BRMenuStyle::ButtonWidth * 1.4f);
	Size->AddChild(AddressBox);
	AddCentered(Page, MakeText(LOCTEXT("AddressLabel", "Host's IP address"), 18), 6.0f);
	AddCentered(Page, Size, 8.0f);
	AddCentered(Page, MakeText(LOCTEXT("AddressNote", "Same house: use the host's local IP. Over the internet the host needs UDP port 7777 forwarded."), 14, BRMenuStyle::Dim), 0.0f);

	AddButtonRow(Page, {
		MakeButton(LOCTEXT("Back", "Back"), [this]() { GoBack(); }),
		MakeButton(LOCTEXT("Connect", "Join"), [this]() { ConnectToHost(); }),
	});
	return Page;
}

UWidget* UBRMainMenuWidget::BuildPersonalizePage()
{
	UVerticalBox* Page = MakePage(LOCTEXT("PersonalizeTitle", "Personalize"));
	AddMenuButton(Page, LOCTEXT("Profile", "Name & Character"), [this]() { ShowPage(EPage::Profile); });
	AddMenuButton(Page, LOCTEXT("Crosshair", "Crosshair"), [this]() { ShowPage(EPage::Crosshair); });
	AddMenuButton(Page, LOCTEXT("Hud", "HUD"), [this]() { ShowPage(EPage::Hud); });
	AddMenuButton(Page, LOCTEXT("Back", "Back"), [this]() { GoBack(); });
	return Page;
}

UWidget* UBRMainMenuWidget::BuildProfilePage()
{
	UVerticalBox* Page = MakePage(LOCTEXT("ProfileTitle", "Name & Character"));

	NameBox = WidgetTree->ConstructWidget<UEditableTextBox>(UEditableTextBox::StaticClass());
	NameBox->SetHintText(LOCTEXT("NameHint", "Up to 20 letters or numbers"));
	AddLabeledRow(Page, LOCTEXT("DisplayName", "Display name"), NameBox);

	CharacterChoice = MakeChoice({ LOCTEXT("CharRunner", "Runner (default)") });
	AddLabeledRow(Page, LOCTEXT("Character", "Character"), CharacterChoice, LOCTEXT("CharNote", "More models come with the art stage"));

	TArray<FText> ColorNames;
	for (const auto& Entry : BRPalette::Get())
	{
		ColorNames.Add(Entry.Key);
	}
	AccentChoice = MakeChoice(ColorNames);
	AddLabeledRow(Page, LOCTEXT("Accent", "Accent colour"), AccentChoice, LOCTEXT("AccentNote", "Head and legs. Your torso is always your team colour."));

	AccentSwatch = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass());
	USizeBox* SwatchSize = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
	SwatchSize->SetWidthOverride(120.0f);
	SwatchSize->SetHeightOverride(36.0f);
	SwatchSize->AddChild(AccentSwatch);
	AddLabeledRow(Page, FText::GetEmpty(), SwatchSize);

	AddButtonRow(Page, {
		MakeButton(LOCTEXT("Back", "Back"), [this]() { GoBack(); }),
		MakeButton(LOCTEXT("Save", "Save"), [this]() { SaveProfile(); }),
	});
	return Page;
}

UWidget* UBRMainMenuWidget::BuildCrosshairPage()
{
	UVerticalBox* Page = MakePage(LOCTEXT("CrosshairTitle", "Crosshair"));

	CrosshairPreview = WidgetTree->ConstructWidget<UBRCrosshairPreviewWidget>(UBRCrosshairPreviewWidget::StaticClass());
	USizeBox* PreviewSize = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
	PreviewSize->SetWidthOverride(160.0f);
	PreviewSize->SetHeightOverride(160.0f);
	PreviewSize->AddChild(CrosshairPreview);
	AddCentered(Page, PreviewSize, 12.0f);

	CrosshairStyleChoice = MakeChoice(BRCrosshair::GetStyleNames());
	AddLabeledRow(Page, LOCTEXT("Style", "Style"), CrosshairStyleChoice);
	CrosshairSizeBox = MakeNumberBox(0.5f, 3.0f, 0.1f, 1);
	AddLabeledRow(Page, LOCTEXT("Size", "Size"), CrosshairSizeBox);
	CrosshairThicknessBox = MakeNumberBox(1.0f, 6.0f, 0.5f, 1);
	AddLabeledRow(Page, LOCTEXT("Thickness", "Thickness"), CrosshairThicknessBox);
	CrosshairGapBox = MakeNumberBox(0.0f, 20.0f, 1.0f, 0);
	AddLabeledRow(Page, LOCTEXT("Gap", "Centre gap"), CrosshairGapBox);

	TArray<FText> ColorNames;
	for (const auto& Entry : BRPalette::Get())
	{
		ColorNames.Add(Entry.Key);
	}
	CrosshairColorChoice = MakeChoice(ColorNames);
	AddLabeledRow(Page, LOCTEXT("Colour", "Colour"), CrosshairColorChoice);
	CrosshairOpacityBox = MakeNumberBox(0.1f, 1.0f, 0.05f, 2);
	AddLabeledRow(Page, LOCTEXT("Opacity", "Opacity"), CrosshairOpacityBox);

	AddButtonRow(Page, {
		MakeButton(LOCTEXT("Back", "Back"), [this]() { GoBack(); }),
		MakeButton(LOCTEXT("Save", "Save"), [this]() { SaveCrosshair(); }),
	});
	return Page;
}

UWidget* UBRMainMenuWidget::BuildHudPage()
{
	UVerticalBox* Page = MakePage(LOCTEXT("HudTitle", "HUD"));

	HudLayoutChoice = MakeChoice({
		LOCTEXT("LayoutClassic", "Classic"),
		LOCTEXT("LayoutCorners", "Corners"),
		LOCTEXT("LayoutMinimal", "Minimal"),
	});
	AddLabeledRow(Page, LOCTEXT("Layout", "Layout"), HudLayoutChoice);
	AddCentered(Page, MakeText(LOCTEXT("LayoutNote", "Classic: big score at the top.  Corners: score top-right, info bottom-left.  Minimal: just a small score."), 14, BRMenuStyle::Dim), 8.0f);

	HudScaleBox = MakeNumberBox(0.5f, 2.0f, 0.1f, 1);
	AddLabeledRow(Page, LOCTEXT("HudScale", "Text size"), HudScaleBox);
	HudOpacityBox = MakeNumberBox(0.1f, 1.0f, 0.05f, 2);
	AddLabeledRow(Page, LOCTEXT("HudOpacity", "Opacity"), HudOpacityBox);
	HudTeamLineBox = MakeCheckBox();
	AddLabeledRow(Page, LOCTEXT("ShowTeam", "Show your team"), HudTeamLineBox);
	HudMutatorsBox = MakeCheckBox();
	AddLabeledRow(Page, LOCTEXT("ShowMutators", "Show mutator list"), HudMutatorsBox);
	HudBallStatusBox = MakeCheckBox();
	AddLabeledRow(Page, LOCTEXT("ShowBall", "Show ball status"), HudBallStatusBox);

	AddButtonRow(Page, {
		MakeButton(LOCTEXT("Back", "Back"), [this]() { GoBack(); }),
		MakeButton(LOCTEXT("Save", "Save"), [this]() { SaveHud(); }),
	});
	return Page;
}

UWidget* UBRMainMenuWidget::BuildSettingsPage()
{
	UVerticalBox* Page = MakePage(LOCTEXT("SettingsTitle", "Settings"));
	AddMenuButton(Page, LOCTEXT("Controls", "Mouse & View"), [this]() { ShowPage(EPage::Controls); });
	AddMenuButton(Page, LOCTEXT("Keys", "Key Bindings"), [this]() { ShowPage(EPage::Keys); });
	AddMenuButton(Page, LOCTEXT("Video", "Video"), [this]() { ShowPage(EPage::Video); });
	AddMenuButton(Page, LOCTEXT("Audio", "Audio"), [this]() { ShowPage(EPage::Audio); });
	AddMenuButton(Page, LOCTEXT("Back", "Back"), [this]() { GoBack(); });
	return Page;
}

UWidget* UBRMainMenuWidget::BuildControlsPage()
{
	UVerticalBox* Page = MakePage(LOCTEXT("ControlsTitle", "Mouse & View"));

	SensitivityBox = MakeNumberBox(0.1f, 5.0f, 0.05f, 2);
	AddLabeledRow(Page, LOCTEXT("Sensitivity", "Mouse sensitivity"), SensitivityBox, LOCTEXT("SensNote", "1.00 = normal"));
	InvertYBox = MakeCheckBox();
	AddLabeledRow(Page, LOCTEXT("InvertY", "Invert mouse up/down"), InvertYBox);
	FieldOfViewBox = MakeNumberBox(70.0f, 120.0f, 1.0f, 0);
	AddLabeledRow(Page, LOCTEXT("Fov", "Field of view"), FieldOfViewBox, LOCTEXT("FovNote", "Degrees, 90 = normal"));

	AddButtonRow(Page, {
		MakeButton(LOCTEXT("Back", "Back"), [this]() { GoBack(); }),
		MakeButton(LOCTEXT("Save", "Save"), [this]() { SaveControls(); }),
	});
	return Page;
}

UWidget* UBRMainMenuWidget::BuildKeysPage()
{
	UVerticalBox* Page = MakePage(LOCTEXT("KeysTitle", "Key Bindings"));
	AddCentered(Page, MakeText(LOCTEXT("KeysNote", "Click a key, then press the new key or mouse button. Esc cancels. Changes save straight away."), 14, BRMenuStyle::Dim), 10.0f);

	UScrollBox* Scroll = WidgetTree->ConstructWidget<UScrollBox>(UScrollBox::StaticClass());
	UVerticalBox* List = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
	Scroll->AddChild(List);

	KeySelectors.Reset();
	for (const BRKeyBindings::FBindableKey& Binding : BRKeyBindings::GetBindableKeys())
	{
		UInputKeySelector* Selector = WidgetTree->ConstructWidget<UInputKeySelector>(UInputKeySelector::StaticClass());
		Selector->SetAllowGamepadKeys(false);
		Selector->SetAllowModifierKeys(false);
		Selector->SetEscapeKeys({ EKeys::Escape });
		Selector->SetKeySelectionText(LOCTEXT("PressKey", "Press a key..."));
		AddLabeledRow(List, Binding.Label, Selector);
		KeySelectors.Add(Selector);
	}

	USizeBox* ScrollSize = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
	ScrollSize->SetHeightOverride(480.0f);
	ScrollSize->SetWidthOverride(BRMenuStyle::LabelWidth + BRMenuStyle::ControlWidth + 30.0f);
	ScrollSize->AddChild(Scroll);
	AddCentered(Page, ScrollSize, 0.0f);

	AddButtonRow(Page, {
		MakeButton(LOCTEXT("Back", "Back"), [this]() { GoBack(); }),
		MakeButton(LOCTEXT("ResetKeys", "Reset to Defaults"), [this]() { ResetKeys(); }),
	});
	return Page;
}

UWidget* UBRMainMenuWidget::BuildVideoPage()
{
	UVerticalBox* Page = MakePage(LOCTEXT("VideoTitle", "Video"));

	// same order as EWindowMode: Fullscreen, WindowedFullscreen, Windowed
	WindowModeChoice = MakeChoice({
		LOCTEXT("Fullscreen", "Fullscreen"),
		LOCTEXT("Borderless", "Borderless window"),
		LOCTEXT("Windowed", "Windowed"),
	});
	AddLabeledRow(Page, LOCTEXT("WindowMode", "Display mode"), WindowModeChoice);

	ResolutionChoice = WidgetTree->ConstructWidget<UComboBoxString>(UComboBoxString::StaticClass());
	AddLabeledRow(Page, LOCTEXT("Resolution", "Resolution"), ResolutionChoice);

	TArray<FText> CapNames;
	for (const int32 Cap : BRMenuStyle::FrameCaps)
	{
		CapNames.Add(Cap > 0 ? FText::AsNumber(Cap) : LOCTEXT("NoCap", "No limit"));
	}
	FrameCapChoice = MakeChoice(CapNames);
	AddLabeledRow(Page, LOCTEXT("FrameCap", "Frame rate limit"), FrameCapChoice);
	VSyncBox = MakeCheckBox();
	AddLabeledRow(Page, LOCTEXT("VSync", "VSync"), VSyncBox, LOCTEXT("VSyncNote", "Stops tearing, adds a little delay"));

	AddCentered(Page, MakeText(LOCTEXT("VideoNote", "Graphics quality stays on safe settings for now. Video changes only take effect in the real game, not editor test windows."), 14, BRMenuStyle::Dim), 0.0f);

	AddButtonRow(Page, {
		MakeButton(LOCTEXT("Back", "Back"), [this]() { GoBack(); }),
		MakeButton(LOCTEXT("Apply", "Apply"), [this]() { ApplyVideo(); }),
	});
	return Page;
}

UWidget* UBRMainMenuWidget::BuildAudioPage()
{
	UVerticalBox* Page = MakePage(LOCTEXT("AudioTitle", "Audio"));

	MasterVolumeBox = MakeNumberBox(0.0f, 1.0f, 0.05f, 2);
	AddLabeledRow(Page, LOCTEXT("Master", "Master volume"), MasterVolumeBox);
	EffectsVolumeBox = MakeNumberBox(0.0f, 1.0f, 0.05f, 2);
	AddLabeledRow(Page, LOCTEXT("Effects", "Effects volume"), EffectsVolumeBox, LOCTEXT("SoundLater", "Used once sounds are added"));
	MusicVolumeBox = MakeNumberBox(0.0f, 1.0f, 0.05f, 2);
	AddLabeledRow(Page, LOCTEXT("Music", "Music volume"), MusicVolumeBox, LOCTEXT("SoundLater", "Used once sounds are added"));

	AddButtonRow(Page, {
		MakeButton(LOCTEXT("Back", "Back"), [this]() { GoBack(); }),
		MakeButton(LOCTEXT("Save", "Save"), [this]() { SaveAudio(); }),
	});
	return Page;
}

// ---------------------------------------------------------------------------
// Start menu: behaviour

void UBRMainMenuWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);

	if (const UBRGameInstance* GI = GetBRGameInstance())
	{
		StatusLine->SetText(GI->GetStatusText());
	}

	// live previews
	switch (CurrentPage)
	{
	case EPage::Crosshair:
		CrosshairPreview->SetSettings(ReadCrosshairControls());
		break;
	case EPage::Profile:
		AccentSwatch->SetBrushColor(BRPalette::GetColor(AccentChoice->GetSelectedIndex()));
		break;
	case EPage::Keys:
		UpdateKeyBindings();
		break;
	default:
		break;
	}
}

void UBRMainMenuWidget::LoadFromSettings()
{
	const UBRGameInstance* GI = GetBRGameInstance();
	const UBRSettingsSave* Settings = GI ? GI->GetSettings() : nullptr;
	if (!Settings)
	{
		return;
	}

	// match setup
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

	// profile
	NameBox->SetText(FText::FromString(Settings->PlayerName));
	CharacterChoice->SetSelectedIndex(FMath::Clamp(Settings->CharacterIndex, 0, CharacterChoice->GetOptionCount() - 1));
	AccentChoice->SetSelectedIndex(FMath::Clamp(Settings->AccentColorIndex, 0, AccentChoice->GetOptionCount() - 1));
	PlayingAsLine->SetText(FText::Format(LOCTEXT("PlayingAs", "Playing as {0}"), FText::FromString(Settings->PlayerName)));

	// crosshair
	const FBRCrosshairSettings& Crosshair = Settings->Crosshair;
	CrosshairStyleChoice->SetSelectedIndex(static_cast<int32>(Crosshair.Style));
	CrosshairSizeBox->SetValue(Crosshair.Size);
	CrosshairThicknessBox->SetValue(Crosshair.Thickness);
	CrosshairGapBox->SetValue(Crosshair.Gap);
	CrosshairColorChoice->SetSelectedIndex(FMath::Clamp(Crosshair.ColorIndex, 0, CrosshairColorChoice->GetOptionCount() - 1));
	CrosshairOpacityBox->SetValue(Crosshair.Opacity);

	// HUD
	const FBRHudSettings& Hud = Settings->Hud;
	HudLayoutChoice->SetSelectedIndex(static_cast<int32>(Hud.Layout));
	HudScaleBox->SetValue(Hud.Scale);
	HudOpacityBox->SetValue(Hud.Opacity);
	HudTeamLineBox->SetIsChecked(Hud.bShowTeamLine);
	HudMutatorsBox->SetIsChecked(Hud.bShowMutators);
	HudBallStatusBox->SetIsChecked(Hud.bShowBallStatus);

	// mouse & view
	SensitivityBox->SetValue(Settings->Controls.MouseSensitivity);
	InvertYBox->SetIsChecked(Settings->Controls.bInvertY);
	FieldOfViewBox->SetValue(Settings->Controls.FieldOfView);

	// key bindings
	const TArray<BRKeyBindings::FBindableKey>& Bindable = BRKeyBindings::GetBindableKeys();
	ShownKeys.Reset();
	for (int32 i = 0; i < Bindable.Num(); ++i)
	{
		const FKey* Override = Settings->Controls.KeyOverrides.Find(BRKeyBindings::MakeId(Bindable[i].Action, Bindable[i].DefaultKey));
		const FKey Key = Override ? *Override : Bindable[i].DefaultKey;
		ShownKeys.Add(Key);
		KeySelectors[i]->SetSelectedKey(FInputChord(Key));
	}

	// video (from the engine's own saved settings) and frame cap (ours)
	if (UGameUserSettings* Video = GEngine ? GEngine->GetGameUserSettings() : nullptr)
	{
		WindowModeChoice->SetSelectedIndex(static_cast<int32>(Video->GetFullscreenMode()));
		VSyncBox->SetIsChecked(Video->IsVSyncEnabled());

		Resolutions.Reset();
		UKismetSystemLibrary::GetSupportedFullscreenResolutions(Resolutions);
		const FIntPoint Current = Video->GetScreenResolution();
		Resolutions.AddUnique(Current);
		Resolutions.Sort([](const FIntPoint& A, const FIntPoint& B) { return A.X != B.X ? A.X < B.X : A.Y < B.Y; });

		ResolutionChoice->ClearOptions();
		for (const FIntPoint& Res : Resolutions)
		{
			ResolutionChoice->AddOption(FString::Printf(TEXT("%d x %d"), Res.X, Res.Y));
		}
		ResolutionChoice->SetSelectedIndex(Resolutions.IndexOfByKey(Current));
	}
	FrameCapChoice->SetSelectedIndex(FMath::Max(0, BRMenuStyle::FrameCaps.IndexOfByKey(Settings->FrameRateCap)));

	// audio
	MasterVolumeBox->SetValue(Settings->Audio.MasterVolume);
	EffectsVolumeBox->SetValue(Settings->Audio.EffectsVolume);
	MusicVolumeBox->SetValue(Settings->Audio.MusicVolume);
}

FBRCrosshairSettings UBRMainMenuWidget::ReadCrosshairControls() const
{
	FBRCrosshairSettings Crosshair;
	Crosshair.Style = static_cast<EBRCrosshairStyle>(FMath::Max(0, CrosshairStyleChoice->GetSelectedIndex()));
	Crosshair.Size = CrosshairSizeBox->GetValue();
	Crosshair.Thickness = CrosshairThicknessBox->GetValue();
	Crosshair.Gap = CrosshairGapBox->GetValue();
	Crosshair.ColorIndex = FMath::Max(0, CrosshairColorChoice->GetSelectedIndex());
	Crosshair.Opacity = CrosshairOpacityBox->GetValue();
	return Crosshair;
}

void UBRMainMenuWidget::ShowPage(EPage Page)
{
	CurrentPage = Page;
	Pages->SetActiveWidgetIndex(static_cast<int32>(Page));

	if (UBRGameInstance* GI = GetBRGameInstance())
	{
		// clear old errors when moving around, except while a join is in progress
		if (Page != EPage::Join && Page != EPage::Play)
		{
			GI->SetStatusText(FText::GetEmpty());
		}
	}
}

void UBRMainMenuWidget::GoBack()
{
	LoadFromSettings();
	ShowPage(ParentPages[static_cast<int32>(CurrentPage)]);
}

void UBRMainMenuWidget::StartMatch()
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

void UBRMainMenuWidget::ConnectToHost()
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

void UBRMainMenuWidget::SaveProfile()
{
	UBRGameInstance* GI = GetBRGameInstance();
	if (!GI || !GI->GetSettings())
	{
		return;
	}

	GI->GetSettings()->CharacterIndex = FMath::Max(0, CharacterChoice->GetSelectedIndex());
	GI->GetSettings()->AccentColorIndex = FMath::Max(0, AccentChoice->GetSelectedIndex());
	GI->SetPlayerName(NameBox->GetText().ToString()); // also saves
	GoBack();
}

void UBRMainMenuWidget::SaveCrosshair()
{
	if (UBRGameInstance* GI = GetBRGameInstance(); GI && GI->GetSettings())
	{
		GI->GetSettings()->Crosshair = ReadCrosshairControls();
		GI->SaveSettings();
	}
	GoBack();
}

void UBRMainMenuWidget::SaveHud()
{
	if (UBRGameInstance* GI = GetBRGameInstance(); GI && GI->GetSettings())
	{
		FBRHudSettings& Hud = GI->GetSettings()->Hud;
		Hud.Layout = static_cast<EBRHudLayout>(FMath::Max(0, HudLayoutChoice->GetSelectedIndex()));
		Hud.Scale = HudScaleBox->GetValue();
		Hud.Opacity = HudOpacityBox->GetValue();
		Hud.bShowTeamLine = HudTeamLineBox->IsChecked();
		Hud.bShowMutators = HudMutatorsBox->IsChecked();
		Hud.bShowBallStatus = HudBallStatusBox->IsChecked();
		GI->SaveSettings();
	}
	GoBack();
}

void UBRMainMenuWidget::SaveControls()
{
	if (UBRGameInstance* GI = GetBRGameInstance(); GI && GI->GetSettings())
	{
		FBRControlSettings& Controls = GI->GetSettings()->Controls;
		Controls.MouseSensitivity = SensitivityBox->GetValue();
		Controls.bInvertY = InvertYBox->IsChecked();
		Controls.FieldOfView = FieldOfViewBox->GetValue();
		GI->SaveSettings();
	}
	GoBack();
}

void UBRMainMenuWidget::UpdateKeyBindings()
{
	UBRGameInstance* GI = GetBRGameInstance();
	if (!GI || !GI->GetSettings())
	{
		return;
	}

	const TArray<BRKeyBindings::FBindableKey>& Bindable = BRKeyBindings::GetBindableKeys();
	bool bChanged = false;

	for (int32 i = 0; i < KeySelectors.Num(); ++i)
	{
		const FKey Picked = KeySelectors[i]->GetSelectedKey().Key;
		if (Picked == ShownKeys[i])
		{
			continue;
		}
		if (!Picked.IsValid())
		{
			// cleared: put the old key back
			KeySelectors[i]->SetSelectedKey(FInputChord(ShownKeys[i]));
			continue;
		}

		// if another action already used this key, give it our old key (a swap)
		for (int32 j = 0; j < ShownKeys.Num(); ++j)
		{
			if (j != i && ShownKeys[j] == Picked)
			{
				ShownKeys[j] = ShownKeys[i];
				KeySelectors[j]->SetSelectedKey(FInputChord(ShownKeys[j]));
			}
		}
		ShownKeys[i] = Picked;
		bChanged = true;
	}

	if (bChanged)
	{
		TMap<FString, FKey>& Overrides = GI->GetSettings()->Controls.KeyOverrides;
		Overrides.Reset();
		for (int32 i = 0; i < Bindable.Num(); ++i)
		{
			if (ShownKeys[i] != Bindable[i].DefaultKey)
			{
				Overrides.Add(BRKeyBindings::MakeId(Bindable[i].Action, Bindable[i].DefaultKey), ShownKeys[i]);
			}
		}
		GI->SaveSettings();
	}
}

void UBRMainMenuWidget::ResetKeys()
{
	if (UBRGameInstance* GI = GetBRGameInstance(); GI && GI->GetSettings())
	{
		GI->GetSettings()->Controls.KeyOverrides.Reset();
		GI->SaveSettings();
	}
	LoadFromSettings();
}

void UBRMainMenuWidget::ApplyVideo()
{
	UBRGameInstance* GI = GetBRGameInstance();
	if (GI && GI->GetSettings())
	{
		const int32 CapIndex = FMath::Max(0, FrameCapChoice->GetSelectedIndex());
		GI->GetSettings()->FrameRateCap = BRMenuStyle::FrameCaps.IsValidIndex(CapIndex) ? BRMenuStyle::FrameCaps[CapIndex] : 60;
		GI->SaveSettings();
		GI->ApplyFrameRateCap();
	}

	if (UGameUserSettings* Video = GEngine ? GEngine->GetGameUserSettings() : nullptr)
	{
		Video->SetFullscreenMode(static_cast<EWindowMode::Type>(FMath::Clamp(WindowModeChoice->GetSelectedIndex(), 0, 2)));
		const int32 ResIndex = ResolutionChoice->GetSelectedIndex();
		if (Resolutions.IsValidIndex(ResIndex))
		{
			Video->SetScreenResolution(Resolutions[ResIndex]);
		}
		Video->SetVSyncEnabled(VSyncBox->IsChecked());

		// in the editor only remember the choice; changing the window there could upset the graphics driver
		if (GIsEditor)
		{
			Video->SaveSettings();
		}
		else
		{
			Video->ApplySettings(false);
		}
	}

	if (GI)
	{
		GI->SetStatusText(GIsEditor
			? LOCTEXT("VideoSavedEditor", "Video settings saved. They take effect when you run the real game.")
			: LOCTEXT("VideoApplied", "Video settings applied."));
	}
}

void UBRMainMenuWidget::SaveAudio()
{
	if (UBRGameInstance* GI = GetBRGameInstance(); GI && GI->GetSettings())
	{
		FBRAudioSettings& Audio = GI->GetSettings()->Audio;
		Audio.MasterVolume = MasterVolumeBox->GetValue();
		Audio.EffectsVolume = EffectsVolumeBox->GetValue();
		Audio.MusicVolume = MusicVolumeBox->GetValue();
		GI->SaveSettings();
		GI->ApplyAudioSettings();
	}
	GoBack();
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

	AddMenuButton(Column, LOCTEXT("Resume", "Resume"), [this]() { Resume(); });
	AddMenuButton(Column, bHosting ? LOCTEXT("StopHosting", "End Match") : LOCTEXT("Leave", "Leave Match"), [this]() { Leave(); });

	if (bHosting)
	{
		AddCentered(Column, MakeText(LOCTEXT("HostNote", "You are hosting: ending the match sends everyone back to the menu."), 14, BRMenuStyle::Dim), 0.0f);
	}
}

FReply UBRPauseMenuWidget::NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	if (InKeyEvent.GetKey() == EKeys::Escape || InKeyEvent.GetKey() == EKeys::F10)
	{
		Resume();
		return FReply::Handled();
	}
	return Super::NativeOnKeyDown(InGeometry, InKeyEvent);
}

void UBRPauseMenuWidget::Resume()
{
	if (ABRPlayerController* PC = Cast<ABRPlayerController>(GetOwningPlayer()))
	{
		PC->ClosePauseMenu();
	}
}

void UBRPauseMenuWidget::Leave()
{
	if (UBRGameInstance* GI = GetBRGameInstance())
	{
		GI->ReturnToMenu();
	}
}

#undef LOCTEXT_NAMESPACE
