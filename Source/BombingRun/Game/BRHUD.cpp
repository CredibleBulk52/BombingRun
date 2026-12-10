#include "BRHUD.h"
#include "BRBall.h"
#include "BRCharacter.h"
#include "BRGameState.h"
#include "BRPlayerState.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/Font.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"

void ABRHUD::DrawCentered(const FString& Text, float Y, const FLinearColor& Color, UFont* Font, float Scale)
{
	float W = 0.0f, H = 0.0f;
	GetTextSize(Text, W, H, Font, Scale);
	DrawText(Text, Color, (Canvas->ClipX - W) * 0.5f, Y, Font, Scale);
}

void ABRHUD::DrawHUD()
{
	Super::DrawHUD();

	const ABRGameState* GS = GetWorld()->GetGameState<ABRGameState>();
	if (!GS || !Canvas)
	{
		return;
	}

	UFont* Big = GEngine->GetLargeFont();
	UFont* Small = GEngine->GetMediumFont();
	const float UIScale = Canvas->ClipY / 1080.0f;

	// scores
	const FString Score = FString::Printf(TEXT("RED  %d   :   %d  BLUE"), GS->GetTeamScore(BRTeam::Red), GS->GetTeamScore(BRTeam::Blue));
	DrawCentered(Score, 20.0f * UIScale, FLinearColor::White, Big, 1.6f * UIScale);
	DrawCentered(FString::Printf(TEXT("First to %d"), GS->GetRules().ScoreToWin), 60.0f * UIScale, FLinearColor(0.8f, 0.8f, 0.8f), Small, 1.2f * UIScale);

	// your team
	const ABRPlayerState* MyPS = PlayerOwner ? PlayerOwner->GetPlayerState<ABRPlayerState>() : nullptr;
	if (MyPS)
	{
		const uint8 Team = MyPS->GetTeam();
		DrawText(FString::Printf(TEXT("You are on %s"), *BRTeam::GetName(Team)), BRTeam::GetColor(Team), 20.0f * UIScale, 20.0f * UIScale, Small, 1.3f * UIScale);
	}

	// mutators
	if (GS->GetActiveMutators().Num() > 0)
	{
		DrawText(FString::Printf(TEXT("Mutators: %s"), *FString::Join(GS->GetActiveMutators(), TEXT(", "))), FLinearColor(0.8f, 0.8f, 0.8f), 20.0f * UIScale, 50.0f * UIScale, Small, 1.1f * UIScale);
	}

	// ball status
	FString BallText;
	FLinearColor BallColor = FLinearColor(1.0f, 0.85f, 0.3f);
	if (const ABRBall* Ball = GS->GetBall())
	{
		const ABRCharacter* MyChar = PlayerOwner ? Cast<ABRCharacter>(PlayerOwner->GetPawn()) : nullptr;
		switch (Ball->GetBallState())
		{
		case EBRBallState::Home:
			BallText = TEXT("Ball is at the centre");
			break;
		case EBRBallState::Loose:
			BallText = TEXT("Ball is loose!");
			break;
		case EBRBallState::Carried:
			if (MyChar && Ball->GetCarrier() == MyChar)
			{
				BallText = TEXT("YOU HAVE THE BALL - fire to throw, or run it into the enemy goal");
			}
			else if (const ABRCharacter* Carrier = Ball->GetCarrier())
			{
				const ABRPlayerState* CarrierPS = Carrier->GetPlayerState<ABRPlayerState>();
				const uint8 CarrierTeam = CarrierPS ? CarrierPS->GetTeam() : Carrier->GetTeam();
				BallText = FString::Printf(TEXT("%s has the ball (%s)"), CarrierPS ? *CarrierPS->GetPlayerName() : TEXT("Someone"), *BRTeam::GetName(CarrierTeam));
				BallColor = BRTeam::GetColor(CarrierTeam);
			}
			break;
		}
	}
	DrawCentered(BallText, Canvas->ClipY - 140.0f * UIScale, BallColor, Small, 1.4f * UIScale);

	// announcement in the middle, shown for a few seconds
	const FBRAnnouncement& Note = GS->GetAnnouncement();
	const float Age = GS->GetServerWorldTimeSeconds() - Note.ServerTime;
	if (!Note.Text.IsEmpty() && (Age < 4.0f || GS->GetWinningTeam() != BRTeam::None))
	{
		DrawCentered(Note.Text, Canvas->ClipY * 0.3f, BRTeam::GetColor(Note.Team), Big, 2.0f * UIScale);
	}
}
