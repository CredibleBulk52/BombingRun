#include "BRMenuWidgets.h"
#include "BRCrosshair.h"
#include "BRGameInstance.h"
#include "BRGameMode.h"
#include "BRKeyBindings.h"
#include "BRMenuDrawing.h"
#include "Engine/LocalPlayer.h"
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
	Box->SetForegroundColor(FSlateColor(FLinearColor(0.02f, 0.02f, 0.03f)));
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
	// long text wraps to the page width instead of running off the side
	if (UTextBlock* Text = Cast<UTextBlock>(Child))
	{
		if (Text->GetText().ToString().Len() > 50)
		{
			Text->SetAutoWrapText(true);
			Text->SetJustification(ETextJustify::Center);
			UVerticalBoxSlot* WrapSlot = Box->AddChildToVerticalBox(Text);
			WrapSlot->SetHorizontalAlignment(HAlign_Fill);
			WrapSlot->SetPadding(FMargin(0.0f, 0.0f, 0.0f, SpaceBelow));
			return;
		}
	}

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

	UVerticalBoxSlot* RowSlot = Box->AddChildToVerticalBox(Row);
	RowSlot->SetHorizontalAlignment(HAlign_Left);
	RowSlot->SetPadding(FMargin(0.0f, 3.0f));

	if (!Note.IsEmpty())
	{
		UTextBlock* NoteText = MakeText(Note, 13, BRMenuStyle::Dim);
		NoteText->SetAutoWrapText(true);
		UVerticalBoxSlot* NoteSlot = Box->AddChildToVerticalBox(NoteText);
		NoteSlot->SetHorizontalAlignment(HAlign_Fill);
		NoteSlot->SetPadding(FMargin(BRMenuStyle::LabelWidth, 0.0f, 0.0f, 4.0f));
	}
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

	UOverlay* Root = WidgetTree->ConstructWidget<UOverlay>(UOverlay::StaticClass());
	WidgetTree->RootWidget = Root;

	UBorder* Background = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass());
	Background->SetBrushColor(BRMenuStyle::Background);
	UOverlaySlot* BackgroundSlot = Root->AddChildToOverlay(Background);
	BackgroundSlot->SetHorizontalAlignment(HAlign_Fill);
	BackgroundSlot->SetVerticalAlignment(VAlign_Fill);

	Screens = WidgetTree->ConstructWidget<UWidgetSwitcher>(UWidgetSwitcher::StaticClass());
	UOverlaySlot* ScreensSlot = Root->AddChildToOverlay(Screens);
	ScreensSlot->SetHorizontalAlignment(HAlign_Center);
	ScreensSlot->SetVerticalAlignment(VAlign_Center);
	Screens->AddChild(BuildHome());
	Screens->AddChild(BuildHub());

	// one status line under everything (errors, "Saved", "Connecting...")
	StatusLine = MakeText(FText::GetEmpty(), 16, BRMenuStyle::Accent);
	UOverlaySlot* StatusSlot = Root->AddChildToOverlay(StatusLine);
	StatusSlot->SetHorizontalAlignment(HAlign_Center);
	StatusSlot->SetVerticalAlignment(VAlign_Bottom);
	StatusSlot->SetPadding(FMargin(0.0f, 0.0f, 0.0f, 30.0f));

	LoadFromSettings();
	ShowHome();

	// testing aid: -MenuPage=N opens straight to a settings page (0 = Host ... 8 = Audio)
	int32 StartPage = -1;
	if (FParse::Value(FCommandLine::Get(), TEXT("MenuPage="), StartPage) && StartPage >= 0 && StartPage < static_cast<int32>(EPage::Count))
	{
		const EPage Page = static_cast<EPage>(StartPage);
		ShowTab(Page <= EPage::Join ? ETab::Play : (Page <= EPage::Hud ? ETab::Personalize : ETab::Settings));
		ShowPage(Page);
	}
}

UWidget* UBRMainMenuWidget::BuildTitle(float FontSize)
{
	const UBRGameInstance* GI = GetBRGameInstance();
	const FString Title = GI ? GI->GameTitle : TEXT("Blast/Fumble");

	auto TitleWord = [this, FontSize](const FString& Word, const FLinearColor& Color)
	{
		UTextBlock* Text = MakeText(FText::FromString(Word.ToUpper()), FontSize, Color, true);
		FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle("Bold", FontSize);
		Font.OutlineSettings.OutlineSize = FMath::Max(1, FMath::RoundToInt(FontSize / 25.0f));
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
		BoltSize->SetWidthOverride(FontSize * 1.1f);
		BoltSize->SetHeightOverride(FontSize * 1.45f);
		BoltSize->AddChild(WidgetTree->ConstructWidget<UBRBoltWidget>(UBRBoltWidget::StaticClass()));
		UHorizontalBoxSlot* BoltSlot = Row->AddChildToHorizontalBox(BoltSize);
		BoltSlot->SetVerticalAlignment(VAlign_Center);
		BoltSlot->SetPadding(FMargin(FontSize * 0.08f, 0.0f));

		Row->AddChildToHorizontalBox(TitleWord(Second, BRMenuStyle::TitleBlue))->SetVerticalAlignment(VAlign_Center);
	}
	else
	{
		Row->AddChildToHorizontalBox(TitleWord(Title, BRMenuStyle::Accent));
	}
	return Row;
}

UWidget* UBRMainMenuWidget::BuildHome()
{
	UVerticalBox* Home = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
	AddCentered(Home, BuildTitle(76.0f), 32.0f);

	PlayingAsLine = MakeText(FText::GetEmpty(), 16, BRMenuStyle::Dim);
	AddCentered(Home, PlayingAsLine, 16.0f);

	AddMenuButton(Home, LOCTEXT("Play", "Play"), [this]() { ShowTab(ETab::Play); });
	AddMenuButton(Home, LOCTEXT("Personalize", "Personalize"), [this]() { ShowTab(ETab::Personalize); });
	AddMenuButton(Home, LOCTEXT("Settings", "Settings"), [this]() { ShowTab(ETab::Settings); });
	AddMenuButton(Home, LOCTEXT("Quit", "Quit"), [this]()
	{
		UKismetSystemLibrary::QuitGame(this, GetOwningPlayer(), EQuitPreference::Quit, false);
	});
	return Home;
}

UWidget* UBRMainMenuWidget::BuildHub()
{
	UVerticalBox* Hub = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());

	// top bar: small title, tabs, main menu button
	UHorizontalBox* TopBar = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
	UHorizontalBoxSlot* TitleSlot = TopBar->AddChildToHorizontalBox(BuildTitle(30.0f));
	TitleSlot->SetVerticalAlignment(VAlign_Center);
	TitleSlot->SetPadding(FMargin(0.0f, 0.0f, 40.0f, 0.0f));

	const TArray<FText> TabNames = { LOCTEXT("TabPlay", "PLAY"), LOCTEXT("TabPersonalize", "PERSONALIZE"), LOCTEXT("TabSettings", "SETTINGS") };
	TabButtons.Reset();
	for (int32 i = 0; i < TabNames.Num(); ++i)
	{
		UBRMenuButton* Tab = MakeButton(TabNames[i], [this, i]() { ShowTab(static_cast<ETab>(i)); });
		USizeBox* TabSize = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
		TabSize->SetWidthOverride(200.0f);
		TabSize->SetHeightOverride(46.0f);
		TabSize->AddChild(Tab);
		UHorizontalBoxSlot* TabSlot = TopBar->AddChildToHorizontalBox(TabSize);
		TabSlot->SetVerticalAlignment(VAlign_Center);
		TabSlot->SetPadding(FMargin(4.0f, 0.0f));
		TabButtons.Add(Tab);
	}

	UBRMenuButton* HomeButton = MakeButton(LOCTEXT("MainMenu", "Main Menu"), [this]() { ShowHome(); });
	USizeBox* HomeSize = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
	HomeSize->SetWidthOverride(170.0f);
	HomeSize->SetHeightOverride(40.0f);
	HomeSize->AddChild(HomeButton);
	UHorizontalBoxSlot* HomeSlot = TopBar->AddChildToHorizontalBox(HomeSize);
	HomeSlot->SetVerticalAlignment(VAlign_Center);
	HomeSlot->SetPadding(FMargin(40.0f, 0.0f, 0.0f, 0.0f));

	UVerticalBoxSlot* TopSlot = Hub->AddChildToVerticalBox(TopBar);
	TopSlot->SetHorizontalAlignment(HAlign_Center);
	TopSlot->SetPadding(FMargin(0.0f, 0.0f, 0.0f, 10.0f));

	// a thin gold rule under the tabs
	UBorder* Rule = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass());
	Rule->SetBrushColor(BRMenuStyle::Accent);
	USizeBox* RuleSize = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
	RuleSize->SetHeightOverride(2.0f);
	RuleSize->AddChild(Rule);
	UVerticalBoxSlot* RuleSlot = Hub->AddChildToVerticalBox(RuleSize);
	RuleSlot->SetHorizontalAlignment(HAlign_Fill);
	RuleSlot->SetPadding(FMargin(0.0f, 0.0f, 0.0f, 20.0f));

	// body: categories | page | preview
	UHorizontalBox* Body = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());

	NavBox = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
	USizeBox* NavSize = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
	NavSize->SetWidthOverride(260.0f);
	NavSize->AddChild(NavBox);
	Body->AddChildToHorizontalBox(NavSize)->SetPadding(FMargin(0.0f, 0.0f, 30.0f, 0.0f));

	// pages, in the same order as EPage
	Pages = WidgetTree->ConstructWidget<UWidgetSwitcher>(UWidgetSwitcher::StaticClass());
	Pages->AddChild(BuildSetupPage());
	Pages->AddChild(BuildJoinPage());
	Pages->AddChild(BuildProfilePage());
	Pages->AddChild(BuildCrosshairPage());
	Pages->AddChild(BuildHudPage());
	Pages->AddChild(BuildControlsPage());
	Pages->AddChild(BuildKeysPage());
	Pages->AddChild(BuildVideoPage());
	Pages->AddChild(BuildAudioPage());
	USizeBox* PageSize = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
	PageSize->SetWidthOverride(BRMenuStyle::LabelWidth + BRMenuStyle::ControlWidth + 140.0f);
	PageSize->SetHeightOverride(620.0f);
	PageSize->AddChild(Pages);
	Body->AddChildToHorizontalBox(PageSize)->SetPadding(FMargin(0.0f, 0.0f, 30.0f, 0.0f));

	Preview = WidgetTree->ConstructWidget<UBRPreviewWidget>(UBRPreviewWidget::StaticClass());
	USizeBox* PreviewSize = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
	PreviewSize->SetWidthOverride(480.0f);
	PreviewSize->SetHeightOverride(520.0f);
	PreviewSize->AddChild(Preview);
	Body->AddChildToHorizontalBox(PreviewSize)->SetVerticalAlignment(VAlign_Top);

	Hub->AddChildToVerticalBox(Body)->SetHorizontalAlignment(HAlign_Center);
	return Hub;
}

UWidget* UBRMainMenuWidget::BuildSetupPage()
{
	UVerticalBox* Page = MakePage(LOCTEXT("SetupTitle", "Match Setup"));

	// map picker (the list comes from the game instance's config)
	TArray<FText> MapNames;
	if (const UBRGameInstance* GI = GetBRGameInstance())
	{
		for (const FBRArenaMapEntry& Entry : GI->ArenaMaps)
		{
			MapNames.Add(FText::FromString(Entry.DisplayName));
		}
	}
	if (MapNames.Num() == 0)
	{
		MapNames.Add(LOCTEXT("DefaultMap", "Default arena"));
	}
	MapChoice = MakeChoice(MapNames);
	AddLabeledRow(Page, LOCTEXT("Map", "Map"), MapChoice);

	// mutators and rules scroll, so Start Match below them is always on screen
	UScrollBox* Scroll = WidgetTree->ConstructWidget<UScrollBox>(UScrollBox::StaticClass());
	Scroll->SetAlwaysShowScrollbar(true);
	UVerticalBox* List = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
	Scroll->AddChild(List);

	AddCentered(List, MakeText(LOCTEXT("MutatorsHeading", "Mutators"), 20, BRMenuStyle::Accent, true), 4.0f);
	MutatorBoxes.Reset();
	MutatorNames.Reset();
	for (const TSubclassOf<UBRMutator>& MutatorClass : ABRGameMode::GetMutatorRegistry())
	{
		const UBRMutator* Mutator = MutatorClass->GetDefaultObject<UBRMutator>();
		UCheckBox* Box = MakeCheckBox();
		AddLabeledRow(List, Mutator->GetDisplayName(), Box, Mutator->GetDescription());
		MutatorBoxes.Add(Box);
		MutatorNames.Add(Mutator->GetMutatorName());
	}

	AddCentered(List, MakeText(LOCTEXT("RulesHeading", "Rules"), 20, BRMenuStyle::Accent, true), 4.0f);
	ScoreToWinBox = MakeNumberBox(1, 99, 1, 0);
	AddLabeledRow(List, LOCTEXT("ScoreToWin", "Score to win"), ScoreToWinBox);
	RunInBox = MakeNumberBox(0, 20, 1, 0);
	AddLabeledRow(List, LOCTEXT("RunIn", "Points for a run-in"), RunInBox, LOCTEXT("RunInTip", "Carry the ball into the goal"));
	ThrowInBox = MakeNumberBox(0, 20, 1, 0);
	AddLabeledRow(List, LOCTEXT("ThrowIn", "Points for a throw-in"), ThrowInBox, LOCTEXT("ThrowInTip", "Throw the ball through the goal"));
	TeamSizeBox = MakeNumberBox(1, 4, 1, 0);
	AddLabeledRow(List, LOCTEXT("TeamSize", "Players per team"), TeamSizeBox);
	JumpCountBox = MakeNumberBox(2, 6, 1, 0);
	AddLabeledRow(List, LOCTEXT("JumpCount", "Jumps with Multi Jump"), JumpCountBox, LOCTEXT("JumpCountTip", "2 = double jump, 3 = triple, 4 = quad"));
	FriendlyFireBox = MakeCheckBox();
	AddLabeledRow(List, LOCTEXT("FriendlyFire", "Friendly fire"), FriendlyFireBox, LOCTEXT("FriendlyFireTip", "Shots and teleports can kill teammates"));

	USizeBox* ScrollSize = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
	ScrollSize->SetHeightOverride(400.0f);
	ScrollSize->SetWidthOverride(BRMenuStyle::LabelWidth + BRMenuStyle::ControlWidth + 120.0f);
	ScrollSize->AddChild(Scroll);
	AddCentered(Page, ScrollSize, 0.0f);

	AddButtonRow(Page, {
		MakeButton(LOCTEXT("StartMatch", "Start Match"), [this]() { StartMatch(); }),
	});
	return Page;
}

UWidget* UBRMainMenuWidget::BuildJoinPage()
{
	UVerticalBox* Page = MakePage(LOCTEXT("JoinTitle", "Join a Game"));

	AddressBox = WidgetTree->ConstructWidget<UEditableTextBox>(UEditableTextBox::StaticClass());
	AddressBox->SetForegroundColor(FLinearColor(0.02f, 0.02f, 0.03f));
	AddressBox->SetHintText(LOCTEXT("AddressHint", "e.g. 192.168.1.20"));
	USizeBox* Size = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
	Size->SetWidthOverride(BRMenuStyle::ButtonWidth * 1.4f);
	Size->AddChild(AddressBox);
	AddCentered(Page, MakeText(LOCTEXT("AddressLabel", "Host's IP address"), 18), 6.0f);
	AddCentered(Page, Size, 8.0f);
	AddCentered(Page, MakeText(LOCTEXT("AddressNote", "Same house: the host's local IP. Online: their Tailscale address, or their public IP with UDP port 7777 forwarded."), 14, BRMenuStyle::Dim), 0.0f);

	AddButtonRow(Page, {
		MakeButton(LOCTEXT("Connect", "Join"), [this]() { ConnectToHost(); }),
	});
	return Page;
}

UWidget* UBRMainMenuWidget::BuildProfilePage()
{
	UVerticalBox* Page = MakePage(LOCTEXT("ProfileTitle", "Name & Character"));

	NameBox = WidgetTree->ConstructWidget<UEditableTextBox>(UEditableTextBox::StaticClass());
	NameBox->SetForegroundColor(FLinearColor(0.02f, 0.02f, 0.03f));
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
		MakeButton(LOCTEXT("Revert", "Undo Changes"), [this]() { LoadFromSettings(); }),
		MakeButton(LOCTEXT("Save", "Save"), [this]() { SaveProfile(); }),
	});
	return Page;
}

UWidget* UBRMainMenuWidget::BuildCrosshairPage()
{
	UVerticalBox* Page = MakePage(LOCTEXT("CrosshairTitle", "Crosshair"));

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
		MakeButton(LOCTEXT("Revert", "Undo Changes"), [this]() { LoadFromSettings(); }),
		MakeButton(LOCTEXT("Save", "Save"), [this]() { SaveCrosshair(); }),
	});
	return Page;
}

UWidget* UBRMainMenuWidget::BuildHudPage()
{
	UVerticalBox* Page = MakePage(LOCTEXT("HudTitle", "HUD"));

	AddCentered(Page, MakeText(LOCTEXT("HudNote", "Score bar on top, ball marker in the world, your panels in the bottom corners. Hold Tab in a match for the scoreboard."), 14, BRMenuStyle::Dim), 8.0f);

	HudScaleBox = MakeNumberBox(0.5f, 2.0f, 0.1f, 1);
	AddLabeledRow(Page, LOCTEXT("HudScale", "Text size"), HudScaleBox);
	HudOpacityBox = MakeNumberBox(0.1f, 1.0f, 0.05f, 2);
	AddLabeledRow(Page, LOCTEXT("HudOpacity", "Opacity"), HudOpacityBox);
	HudTeamLineBox = MakeCheckBox();
	AddLabeledRow(Page, LOCTEXT("ShowTeam", "Show your team tag"), HudTeamLineBox);
	HudMutatorsBox = MakeCheckBox();
	AddLabeledRow(Page, LOCTEXT("ShowMutators", "Show mutator list"), HudMutatorsBox);
	HudBallStatusBox = MakeCheckBox();
	AddLabeledRow(Page, LOCTEXT("ShowBall", "Show ball marker labels"), HudBallStatusBox);
	HudKillFeedBox = MakeCheckBox();
	AddLabeledRow(Page, LOCTEXT("ShowFeed", "Show kill feed"), HudKillFeedBox);

	AddButtonRow(Page, {
		MakeButton(LOCTEXT("Revert", "Undo Changes"), [this]() { LoadFromSettings(); }),
		MakeButton(LOCTEXT("Save", "Save"), [this]() { SaveHud(); }),
	});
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
		MakeButton(LOCTEXT("Revert", "Undo Changes"), [this]() { LoadFromSettings(); }),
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
		// dark, smaller text so long names like "Right Mouse Button" fit and read on the grey button
		FTextBlockStyle KeyStyle = FTextBlockStyle().SetFont(FCoreStyle::GetDefaultFontStyle("Bold", 13)).SetColorAndOpacity(FSlateColor(FLinearColor(0.02f, 0.02f, 0.03f)));
		Selector->SetTextStyle(KeyStyle);
		AddLabeledRow(List, Binding.Label, Selector);
		KeySelectors.Add(Selector);
	}

	USizeBox* ScrollSize = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
	ScrollSize->SetHeightOverride(480.0f);
	ScrollSize->SetWidthOverride(BRMenuStyle::LabelWidth + BRMenuStyle::ControlWidth + 30.0f);
	ScrollSize->AddChild(Scroll);
	AddCentered(Page, ScrollSize, 0.0f);

	AddButtonRow(Page, {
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
		MakeButton(LOCTEXT("Revert", "Undo Changes"), [this]() { LoadFromSettings(); }),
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
		MakeButton(LOCTEXT("Revert", "Undo Changes"), [this]() { LoadFromSettings(); }),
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

	if (Screens->GetActiveWidgetIndex() == 1)
	{
		if (CurrentPage == EPage::Profile)
		{
			AccentSwatch->SetBrushColor(BRPalette::GetColor(AccentChoice->GetSelectedIndex()));
		}
		if (CurrentPage == EPage::Keys)
		{
			UpdateKeyBindings();
		}
		UpdatePreview();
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
	JumpCountBox->SetValue(FMath::Clamp(Setup.JumpCount, 2, 6));
	FriendlyFireBox->SetIsChecked(Setup.bFriendlyFire);
	if (const UBRGameInstance* MapGI = GetBRGameInstance())
	{
		MapChoice->SetSelectedIndex(FMath::Clamp(MapGI->FindArenaMapIndex(Setup.MapPath), 0, MapChoice->GetOptionCount() - 1));
	}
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
	HudScaleBox->SetValue(Hud.Scale);
	HudOpacityBox->SetValue(Hud.Opacity);
	HudTeamLineBox->SetIsChecked(Hud.bShowTeamLine);
	HudMutatorsBox->SetIsChecked(Hud.bShowMutators);
	HudBallStatusBox->SetIsChecked(Hud.bShowBallStatus);
	HudKillFeedBox->SetIsChecked(Hud.bShowKillFeed);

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

void UBRMainMenuWidget::SetSelected(UBRMenuButton* Button, bool bSelected)
{
	if (Button)
	{
		Button->SetBackgroundColor(bSelected ? FLinearColor(0.95f, 0.65f, 0.1f, 1.0f) : BRMenuStyle::ButtonColor);
	}
}

void UBRMainMenuWidget::ShowHome()
{
	// anything not saved is thrown away
	LoadFromSettings();
	Screens->SetActiveWidgetIndex(0);
}

void UBRMainMenuWidget::ShowTab(ETab Tab)
{
	CurrentTab = Tab;
	Screens->SetActiveWidgetIndex(1);
	for (int32 i = 0; i < TabButtons.Num(); ++i)
	{
		SetSelected(TabButtons[i], i == static_cast<int32>(Tab));
	}

	struct FCategory { FText Label; EPage Page; };
	TArray<FCategory> Categories;
	switch (Tab)
	{
	case ETab::Play:
		Categories = {
			{ LOCTEXT("CatHost", "Host Game"), EPage::HostSetup },
			{ LOCTEXT("CatJoin", "Join Game"), EPage::Join },
		};
		break;
	case ETab::Personalize:
		Categories = {
			{ LOCTEXT("CatProfile", "Name & Character"), EPage::Profile },
			{ LOCTEXT("CatCrosshair", "Crosshair"), EPage::Crosshair },
			{ LOCTEXT("CatHud", "HUD Layout"), EPage::Hud },
		};
		break;
	default:
		Categories = {
			{ LOCTEXT("CatControls", "Mouse & View"), EPage::Controls },
			{ LOCTEXT("CatKeys", "Key Bindings"), EPage::Keys },
			{ LOCTEXT("CatVideo", "Video"), EPage::Video },
			{ LOCTEXT("CatAudio", "Audio"), EPage::Audio },
		};
		break;
	}

	// rebuild the category list down the left
	NavBox->ClearChildren();
	NavButtons.Reset();
	NavPages.Reset();
	for (const FCategory& Category : Categories)
	{
		const EPage Page = Category.Page;
		UBRMenuButton* Button = MakeButton(Category.Label, [this, Page]() { ShowPage(Page); });
		USizeBox* Size = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass());
		Size->SetHeightOverride(50.0f);
		Size->AddChild(Button);
		NavBox->AddChildToVerticalBox(Size)->SetPadding(FMargin(0.0f, 0.0f, 0.0f, 8.0f));
		NavButtons.Add(Button);
		NavPages.Add(Page);
	}

	if (Categories.Num() > 0)
	{
		ShowPage(Categories[0].Page);
	}
}

void UBRMainMenuWidget::ShowPage(EPage Page)
{
	CurrentPage = Page;
	Pages->SetActiveWidgetIndex(static_cast<int32>(Page));
	for (int32 i = 0; i < NavButtons.Num(); ++i)
	{
		SetSelected(NavButtons[i], NavPages[i] == Page);
	}

	if (UBRGameInstance* GI = GetBRGameInstance())
	{
		// clear old messages when moving around, except while a join is in progress
		if (Page != EPage::Join)
		{
			GI->SetStatusText(FText::GetEmpty());
		}
	}
}

FReply UBRMainMenuWidget::NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	if (InKeyEvent.GetKey() == EKeys::Escape && Screens->GetActiveWidgetIndex() == 1)
	{
		ShowHome();
		return FReply::Handled();
	}
	return Super::NativeOnKeyDown(InGeometry, InKeyEvent);
}

void UBRMainMenuWidget::UpdatePreview()
{
	const UBRGameInstance* GI = GetBRGameInstance();
	const UBRSettingsSave* Settings = GI ? GI->GetSettings() : nullptr;

	FBRPreviewData Data;
	Data.PlayerName = UBRGameInstance::CleanPlayerName(NameBox->GetText().ToString());
	Data.Crosshair = Settings ? Settings->Crosshair : FBRCrosshairSettings();

	switch (CurrentPage)
	{
	case EPage::HostSetup:
	{
		Data.Mode = EBRPreviewMode::Card;
		Data.CardTitle = TEXT("Match Preview");
		const int32 Size = FMath::RoundToInt(TeamSizeBox->GetValue());
		Data.CardLines.Add(FString::Printf(TEXT("Map: %s"), *MapChoice->GetSelectedOption()));
		Data.CardLines.Add(TEXT("#Rules"));
		Data.CardLines.Add(FString::Printf(TEXT("First team to %d points wins"), FMath::RoundToInt(ScoreToWinBox->GetValue())));
		Data.CardLines.Add(FString::Printf(TEXT("Run-in: %d points    Throw-in: %d points"), FMath::RoundToInt(RunInBox->GetValue()), FMath::RoundToInt(ThrowInBox->GetValue())));
		Data.CardLines.Add(FString::Printf(TEXT("Up to %d vs %d players"), Size, Size));
		Data.CardLines.Add(FriendlyFireBox->IsChecked() ? TEXT("Friendly fire ON: watch your aim") : TEXT("Friendly fire off"));
		{
			const int32 JumpIndex = MutatorNames.IndexOfByKey(FString(TEXT("QuadJump")));
			if (MutatorBoxes.IsValidIndex(JumpIndex) && MutatorBoxes[JumpIndex]->IsChecked())
			{
				Data.CardLines.Add(FString::Printf(TEXT("%d jumps before landing"), FMath::RoundToInt(JumpCountBox->GetValue())));
			}
		}
		Data.CardLines.Add(FString());
		Data.CardLines.Add(TEXT("#Mutators"));
		bool bAny = false;
		for (int32 i = 0; i < MutatorBoxes.Num(); ++i)
		{
			if (MutatorBoxes[i]->IsChecked())
			{
				const UBRMutator* Mutator = ABRGameMode::GetMutatorRegistry()[i]->GetDefaultObject<UBRMutator>();
				Data.CardLines.Add(FString::Printf(TEXT("%s: %s"), *Mutator->GetDisplayName().ToString(), *Mutator->GetDescription().ToString()));
				bAny = true;
			}
		}
		if (!bAny)
		{
			Data.CardLines.Add(TEXT("None: standard rules"));
		}
		break;
	}
	case EPage::Join:
		Data.Mode = EBRPreviewMode::Card;
		Data.CardTitle = TEXT("Joining a Game");
		Data.CardLines = {
			TEXT("#You will join as"),
			Data.PlayerName,
			FString(),
			TEXT("#Finding the address"),
			TEXT("Same house: the host's local IP, like 192.168.1.20."),
			TEXT("Tailscale (easiest online): the host's 100.x.y.z address from the Tailscale icon."),
			TEXT("Port forwarding: the host's public IP, with UDP port 7777 forwarded on their router."),
			TEXT("Testing on one PC: 127.0.0.1"),
			FString(),
			TEXT("#Coming later"),
			TEXT("A game browser that finds games for you."),
		};
		break;
	case EPage::Profile:
		Data.Mode = EBRPreviewMode::Character;
		Data.Accent = BRPalette::GetColor(AccentChoice->GetSelectedIndex());
		break;
	case EPage::Crosshair:
		Data.Mode = EBRPreviewMode::Crosshair;
		Data.Crosshair = ReadCrosshairControls();
		break;
	case EPage::Hud:
		Data.Mode = EBRPreviewMode::Hud;
		Data.Hud.Scale = HudScaleBox->GetValue();
		Data.Hud.Opacity = HudOpacityBox->GetValue();
		Data.Hud.bShowTeamLine = HudTeamLineBox->IsChecked();
		Data.Hud.bShowMutators = HudMutatorsBox->IsChecked();
		Data.Hud.bShowBallStatus = HudBallStatusBox->IsChecked();
		Data.Hud.bShowKillFeed = HudKillFeedBox->IsChecked();
		break;
	case EPage::Controls:
		Data.Mode = EBRPreviewMode::FieldOfView;
		Data.FieldOfView = FieldOfViewBox->GetValue();
		Data.Sensitivity = SensitivityBox->GetValue();
		break;
	case EPage::Keys:
	{
		Data.Mode = EBRPreviewMode::Card;
		Data.CardTitle = TEXT("Your Keys");
		const TArray<BRKeyBindings::FBindableKey>& Bindable = BRKeyBindings::GetBindableKeys();
		for (int32 i = 0; i < Bindable.Num() && i < ShownKeys.Num(); ++i)
		{
			const bool bChanged = ShownKeys[i] != Bindable[i].DefaultKey;
			Data.CardLines.Add(FString::Printf(TEXT("%s:  %s%s"), *Bindable[i].Label.ToString(), *ShownKeys[i].GetDisplayName().ToString(), bChanged ? TEXT("   (changed)") : TEXT("")));
		}
		break;
	}
	case EPage::Video:
	{
		Data.Mode = EBRPreviewMode::Video;
		const int32 ResIndex = ResolutionChoice->GetSelectedIndex();
		if (Resolutions.IsValidIndex(ResIndex))
		{
			Data.Resolution = Resolutions[ResIndex];
		}
		Data.VideoLine1 = WindowModeChoice->GetSelectedOption();
		Data.VideoLine2 = FString::Printf(TEXT("Frame limit: %s    VSync: %s"), *FrameCapChoice->GetSelectedOption(), VSyncBox->IsChecked() ? TEXT("on") : TEXT("off"));
		break;
	}
	case EPage::Audio:
		Data.Mode = EBRPreviewMode::Audio;
		Data.MasterVolume = MasterVolumeBox->GetValue();
		Data.EffectsVolume = EffectsVolumeBox->GetValue();
		Data.MusicVolume = MusicVolumeBox->GetValue();
		break;
	default:
		break;
	}

	Preview->SetData(Data);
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
	Setup.JumpCount = FMath::RoundToInt(JumpCountBox->GetValue());
	Setup.bFriendlyFire = FriendlyFireBox->IsChecked();
	if (GI->ArenaMaps.IsValidIndex(MapChoice->GetSelectedIndex()))
	{
		Setup.MapPath = GI->ArenaMaps[MapChoice->GetSelectedIndex()].Path;
	}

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
	LoadFromSettings();
	GI->SetStatusText(LOCTEXT("Saved", "Saved."));
}

void UBRMainMenuWidget::SaveCrosshair()
{
	if (UBRGameInstance* GI = GetBRGameInstance(); GI && GI->GetSettings())
	{
		GI->GetSettings()->Crosshair = ReadCrosshairControls();
		GI->SaveSettings();
		GI->SetStatusText(LOCTEXT("Saved", "Saved."));
	}
}

void UBRMainMenuWidget::SaveHud()
{
	if (UBRGameInstance* GI = GetBRGameInstance(); GI && GI->GetSettings())
	{
		FBRHudSettings& Hud = GI->GetSettings()->Hud;
		Hud.Scale = HudScaleBox->GetValue();
		Hud.Opacity = HudOpacityBox->GetValue();
		Hud.bShowTeamLine = HudTeamLineBox->IsChecked();
		Hud.bShowMutators = HudMutatorsBox->IsChecked();
		Hud.bShowBallStatus = HudBallStatusBox->IsChecked();
		Hud.bShowKillFeed = HudKillFeedBox->IsChecked();
		GI->SaveSettings();
		GI->SetStatusText(LOCTEXT("Saved", "Saved."));
	}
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
		GI->SetStatusText(LOCTEXT("Saved", "Saved."));
	}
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
		GI->SetStatusText(LOCTEXT("Saved", "Saved."));
	}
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
	AddMenuButton(Column, LOCTEXT("SwitchTeam", "Switch Team"), [this]()
	{
		if (ABRPlayerController* PC = Cast<ABRPlayerController>(GetOwningPlayer()))
		{
			PC->RequestSwitchTeam();
		}
		Resume();
	});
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
