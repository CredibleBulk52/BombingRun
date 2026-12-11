#include "BRHUD.h"
#include "BRBall.h"
#include "BRCharacter.h"
#include "BRGameState.h"
#include "BRPlayerState.h"
#include "BRWeapons.h"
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

void ABRHUD::DrawDiscCamera(UFont* Font, float UIScale)
{
	const FVector2D Mid(Canvas->ClipX * 0.5f, Canvas->ClipY * 0.5f);
	const float Radius = Canvas->ClipY * 0.46f;
	const float Far = Canvas->ClipX + Canvas->ClipY;
	const FLinearColor Black(0.0f, 0.0f, 0.0f, 1.0f);

	// black out everything outside a circle with lots of thick spokes
	const int32 Spokes = 180;
	const float Thickness = Radius * 2.0f * PI / Spokes * 4.0f;
	for (int32 i = 0; i < Spokes; ++i)
	{
		const float Angle = 2.0f * PI * i / Spokes;
		const FVector2D Dir(FMath::Cos(Angle), FMath::Sin(Angle));
		const FVector2D Start = Mid + Dir * (Radius + Thickness * 0.5f);
		const FVector2D End = Mid + Dir * Far;
		DrawLine(Start.X, Start.Y, End.X, End.Y, Black, Thickness);
	}

	// lens rim
	const FLinearColor Rim(0.6f, 0.9f, 1.0f, 0.8f);
	const int32 RimSegments = 96;
	for (int32 i = 0; i < RimSegments; ++i)
	{
		const float A0 = 2.0f * PI * i / RimSegments;
		const float A1 = 2.0f * PI * (i + 1) / RimSegments;
		const FVector2D P0 = Mid + FVector2D(FMath::Cos(A0), FMath::Sin(A0)) * Radius;
		const FVector2D P1 = Mid + FVector2D(FMath::Cos(A1), FMath::Sin(A1)) * Radius;
		DrawLine(P0.X, P0.Y, P1.X, P1.Y, Rim, 2.0f);
	}

	// crosshair with a gap in the middle
	const float Gap = 12.0f * UIScale;
	const float Arm = Radius * 0.85f;
	DrawLine(Mid.X - Arm, Mid.Y, Mid.X - Gap, Mid.Y, Rim, 1.5f);
	DrawLine(Mid.X + Gap, Mid.Y, Mid.X + Arm, Mid.Y, Rim, 1.5f);
	DrawLine(Mid.X, Mid.Y - Arm, Mid.X, Mid.Y - Gap, Rim, 1.5f);
	DrawLine(Mid.X, Mid.Y + Gap, Mid.X, Mid.Y + Arm, Rim, 1.5f);

	// small tick marks along the crosshair
	for (int32 i = 1; i <= 4; ++i)
	{
		const float D = Arm * i / 5.0f;
		const float T = 6.0f * UIScale;
		DrawLine(Mid.X - D, Mid.Y - T, Mid.X - D, Mid.Y + T, Rim, 1.0f);
		DrawLine(Mid.X + D, Mid.Y - T, Mid.X + D, Mid.Y + T, Rim, 1.0f);
		DrawLine(Mid.X - T, Mid.Y - D, Mid.X + T, Mid.Y - D, Rim, 1.0f);
		DrawLine(Mid.X - T, Mid.Y + D, Mid.X + T, Mid.Y + D, Rim, 1.0f);
	}

	DrawCentered(TEXT("DISC CAMERA  -  fire to teleport, right click to return"), Canvas->ClipY - 50.0f * UIScale, Rim, Font, 1.1f * UIScale);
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

	// looking through the teleport disc: dark lens edge and a crosshair
	if (PlayerOwner && Cast<ABRTeleportDisc>(PlayerOwner->GetViewTarget()))
	{
		DrawDiscCamera(Small, UIScale);
	}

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
	if (GS->GetRules().bFriendlyFire)
	{
		DrawText(TEXT("Friendly fire ON"), FLinearColor(1.0f, 0.6f, 0.2f), 20.0f * UIScale, 75.0f * UIScale, Small, 1.1f * UIScale);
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
