#include "BRHUD.h"
#include "BRBall.h"
#include "BRCrosshair.h"
#include "BRGameInstance.h"
#include "BRCharacter.h"
#include "BRGameState.h"
#include "BRGoal.h"
#include "BRPlayerController.h"
#include "BRPlayerState.h"
#include "BRWeapons.h"
#include "ShooterWeapon.h"
#include "CanvasItem.h"
#include "CollisionQueryParams.h"
#include "Engine/Canvas.h"
#include "Engine/Font.h"
#include "UObject/ConstructorHelpers.h"
#include "Engine/Engine.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Rendering/SlateRenderer.h"
#include "Styling/CoreStyle.h"

// ---------------------------------------------------------------------------
// Colours

const FLinearColor ABRHUD::BallGold(1.0f, 0.56f, 0.1f, 1.0f);
const FLinearColor ABRHUD::BallHot(1.0f, 0.9f, 0.62f, 1.0f);
const FLinearColor ABRHUD::Ink(0.0f, 0.0f, 0.0f, 1.0f);
const FLinearColor ABRHUD::Panel(0.006f, 0.011f, 0.022f, 0.74f);
const FLinearColor ABRHUD::Steel(0.55f, 0.78f, 1.0f, 1.0f);
const FLinearColor ABRHUD::TextMain(0.93f, 0.96f, 1.0f, 1.0f);
const FLinearColor ABRHUD::TextDim(0.55f, 0.62f, 0.72f, 1.0f);

FLinearColor ABRHUD::TeamColor(uint8 Team)
{
	if (Team == BRTeam::Red)
	{
		return FLinearColor(1.0f, 0.2f, 0.12f, 1.0f);
	}
	if (Team == BRTeam::Blue)
	{
		return FLinearColor(0.16f, 0.56f, 1.0f, 1.0f);
	}
	return FLinearColor(0.8f, 0.8f, 0.8f, 1.0f);
}

namespace
{
	FLinearColor WithAlpha(FLinearColor C, float A) { C.A = A; return C; }

	/** "Lvl_BRInduction_TransferCourt" -> "INDUCTION  TRANSFER COURT" */
	FString PrettyMapName(const UWorld* World)
	{
		FString Name = UWorld::RemovePIEPrefix(World->GetMapName());
		Name.RemoveFromStart(TEXT("Lvl_BR"));
		Name.RemoveFromStart(TEXT("Lvl_"));
		FString Out;
		for (int32 i = 0; i < Name.Len(); ++i)
		{
			const TCHAR Ch = Name[i];
			if (Ch == TEXT('_'))
			{
				Out += TEXT("  ");
				continue;
			}
			if (i > 0 && FChar::IsUpper(Ch) && FChar::IsLower(Name[i - 1]))
			{
				Out += TEXT(' ');
			}
			Out += Ch;
		}
		return Out.ToUpper();
	}

	FString WeaponName(const AShooterWeapon* Weapon)
	{
		if (Cast<ABRBallLauncher>(Weapon)) return TEXT("BALL LAUNCHER");
		if (Cast<ABRBeamWeapon>(Weapon))   return TEXT("BEAM RIFLE");
		if (Cast<ABRDiscLauncher>(Weapon)) return TEXT("DISC LAUNCHER");
		return Weapon ? TEXT("PULSE RIFLE") : TEXT("UNARMED");
	}
}

// ---------------------------------------------------------------------------
// Setup

ABRHUD::ABRHUD()
{
	// canvas text drawn with a Slate font still needs a runtime-cached UFont attached
	static ConstructorHelpers::FObjectFinder<UFont> Roboto(TEXT("/Engine/EngineFonts/Roboto.Roboto"));
	RuntimeFont = Roboto.Object;
}

void ABRHUD::BeginPlay()
{
	Super::BeginPlay();

	// soft glow: alpha falls off smoothly from the middle, colour is premultiplied so additive looks right
	const int32 N = 64;
	TArray<uint8> Pixels;
	Pixels.SetNumUninitialized(N * N * 4);
	for (int32 Y = 0; Y < N; ++Y)
	{
		for (int32 X = 0; X < N; ++X)
		{
			const float DX = (X + 0.5f) / N * 2.0f - 1.0f;
			const float DY = (Y + 0.5f) / N * 2.0f - 1.0f;
			const float R = FMath::Clamp(FMath::Sqrt(DX * DX + DY * DY), 0.0f, 1.0f);
			const float A = FMath::Pow(1.0f - R, 2.2f);
			const uint8 V = static_cast<uint8>(FMath::RoundToInt(A * 255.0f));
			uint8* P = &Pixels[(Y * N + X) * 4];
			P[0] = V; P[1] = V; P[2] = V; P[3] = V;
		}
	}
	GlowTexture = UTexture2D::CreateTransient(N, N, PF_B8G8R8A8, TEXT("BRHudGlow"), Pixels);
	if (GlowTexture)
	{
		GlowTexture->Filter = TF_Bilinear;
		GlowTexture->SRGB = false;
		GlowTexture->UpdateResource();
	}

	TArray<uint8> White;
	White.Init(255, 4 * 4 * 4);
	WhiteTexture = UTexture2D::CreateTransient(4, 4, PF_B8G8R8A8, TEXT("BRHudWhite"), White);
	if (WhiteTexture)
	{
		WhiteTexture->UpdateResource();
	}
}

// ---------------------------------------------------------------------------
// Drawing kit

void ABRHUD::Tri(const FVector2D& A, const FVector2D& B, const FVector2D& C, const FLinearColor& CA, const FLinearColor& CB, const FLinearColor& CC, bool bAdditive)
{
	const FTexture* Tex = WhiteTexture ? WhiteTexture->GetResource() : nullptr;
	if (!Tex && Canvas->DefaultTexture)
	{
		Tex = Canvas->DefaultTexture->GetResource();
	}
	if (!Tex)
	{
		return;
	}

	FCanvasUVTri T;
	T.V0_Pos = A; T.V1_Pos = B; T.V2_Pos = C;
	T.V0_UV = FVector2D(0.5f, 0.5f); T.V1_UV = T.V0_UV; T.V2_UV = T.V0_UV;
	T.V0_Color = Fade(CA); T.V1_Color = Fade(CB); T.V2_Color = Fade(CC);
	if (bAdditive)
	{
		// additive blending ignores alpha, so fold it into the colour
		for (FLinearColor* Col : { &T.V0_Color, &T.V1_Color, &T.V2_Color })
		{
			Col->R *= Col->A; Col->G *= Col->A; Col->B *= Col->A;
		}
	}

	FCanvasTriangleItem Item(T, Tex);
	Item.BlendMode = bAdditive ? SE_BLEND_Additive : SE_BLEND_Translucent;
	Canvas->DrawItem(Item);
}

void ABRHUD::Quad(const FVector2D& P0, const FVector2D& P1, const FVector2D& P2, const FVector2D& P3,
	const FLinearColor& C0, const FLinearColor& C1, const FLinearColor& C2, const FLinearColor& C3, bool bAdditive)
{
	Tri(P0, P1, P2, C0, C1, C2, bAdditive);
	Tri(P0, P2, P3, C0, C2, C3, bAdditive);
}

void ABRHUD::Rect(float X, float Y, float W, float H, const FLinearColor& Color)
{
	Quad({ X, Y }, { X + W, Y }, { X + W, Y + H }, { X, Y + H }, Color, Color, Color, Color);
}

void ABRHUD::RectH(float X, float Y, float W, float H, const FLinearColor& Left, const FLinearColor& Right)
{
	Quad({ X, Y }, { X + W, Y }, { X + W, Y + H }, { X, Y + H }, Left, Right, Right, Left);
}

void ABRHUD::RectV(float X, float Y, float W, float H, const FLinearColor& Top, const FLinearColor& Bottom)
{
	Quad({ X, Y }, { X + W, Y }, { X + W, Y + H }, { X, Y + H }, Top, Top, Bottom, Bottom);
}

void ABRHUD::Poly(const TArray<FVector2D>& Points, const FLinearColor& Color, bool bAdditive)
{
	for (int32 i = 1; i + 1 < Points.Num(); ++i)
	{
		Tri(Points[0], Points[i], Points[i + 1], Color, Color, Color, bAdditive);
	}
}

void ABRHUD::Outline(const TArray<FVector2D>& Points, const FLinearColor& Color, float Thickness)
{
	for (int32 i = 0; i < Points.Num(); ++i)
	{
		Line(Points[i], Points[(i + 1) % Points.Num()], Color, Thickness);
	}
}

void ABRHUD::Line(const FVector2D& A, const FVector2D& B, const FLinearColor& Color, float Thickness)
{
	const FVector2D Dir = (B - A).GetSafeNormal();
	const FVector2D N = FVector2D(-Dir.Y, Dir.X) * (Thickness * 0.5f);
	Quad(A + N, B + N, B - N, A - N, Color, Color, Color, Color);
}

void ABRHUD::Ring(const FVector2D& Center, float Radius, float Thickness, float A0, float A1, const FLinearColor& Color, bool bAdditive)
{
	const float Span = A1 - A0;
	const int32 Segments = FMath::Clamp(FMath::CeilToInt(FMath::Abs(Span) / (2.0f * PI) * 64.0f), 2, 96);
	const float In = Radius - Thickness * 0.5f;
	const float Out = Radius + Thickness * 0.5f;
	for (int32 i = 0; i < Segments; ++i)
	{
		const float T0 = A0 + Span * i / Segments;
		const float T1 = A0 + Span * (i + 1) / Segments;
		const FVector2D D0(FMath::Sin(T0), -FMath::Cos(T0));
		const FVector2D D1(FMath::Sin(T1), -FMath::Cos(T1));
		Quad(Center + D0 * In, Center + D0 * Out, Center + D1 * Out, Center + D1 * In, Color, Color, Color, Color, bAdditive);
	}
}

void ABRHUD::Disc(const FVector2D& Center, float Radius, const FLinearColor& Color)
{
	const int32 Segments = 28;
	for (int32 i = 0; i < Segments; ++i)
	{
		const float T0 = 2.0f * PI * i / Segments;
		const float T1 = 2.0f * PI * (i + 1) / Segments;
		Tri(Center, Center + FVector2D(FMath::Sin(T0), -FMath::Cos(T0)) * Radius, Center + FVector2D(FMath::Sin(T1), -FMath::Cos(T1)) * Radius, Color, Color, Color);
	}
}

void ABRHUD::Glow(const FVector2D& Center, float Radius, const FLinearColor& Color)
{
	if (!GlowTexture || !GlowTexture->GetResource())
	{
		return;
	}
	FLinearColor C = Fade(Color);
	C.R *= C.A; C.G *= C.A; C.B *= C.A;
	FCanvasTileItem Item(Center - FVector2D(Radius, Radius), GlowTexture->GetResource(), FVector2D(Radius * 2.0f, Radius * 2.0f), C);
	Item.BlendMode = SE_BLEND_Additive;
	Canvas->DrawItem(Item);
}

FVector2D ABRHUD::MeasureText(const FString& Str, float Size, FName Face, int32 Spacing) const
{
	if (Str.IsEmpty() || !FSlateApplication::IsInitialized() || !Canvas)
	{
		return FVector2D::ZeroVector;
	}
	FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle(Face, FMath::Max(4.0f, Size * S));
	Font.LetterSpacing = Spacing;
	return FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(Str, Font, Canvas->GetDPIScale());
}

FVector2D ABRHUD::Text(const FString& Str, float X, float Y, float Size, const FLinearColor& Color, float AlignX, float AlignY, FName Face, int32 Spacing)
{
	if (Str.IsEmpty() || !FSlateApplication::IsInitialized())
	{
		return FVector2D::ZeroVector;
	}

	FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle(Face, FMath::Max(4.0f, Size * S));
	Font.LetterSpacing = Spacing;
	const FVector2D Sz = FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(Str, Font, Canvas->GetDPIScale());

	const FLinearColor C = Fade(Color);
	FCanvasTextItem Item(FVector2D(FMath::RoundToFloat(X - Sz.X * AlignX), FMath::RoundToFloat(Y - Sz.Y * AlignY)), FText::FromString(Str), Font, C);
	Item.Font = RuntimeFont ? RuntimeFont.Get() : GEngine->GetMediumFont();
	Item.EnableShadow(FLinearColor(0.0f, 0.0f, 0.0f, 0.65f * C.A), FVector2D(1.0f, 1.0f) * FMath::Max(1.0f, S * 1.4f));
	Canvas->DrawItem(Item);
	return Sz;
}

TArray<FVector2D> ABRHUD::CutBox(float X, float Y, float W, float H, float Cut) const
{
	return {
		{ X + Cut, Y }, { X + W, Y }, { X + W, Y + H - Cut }, { X + W - Cut, Y + H }, { X, Y + H }, { X, Y + Cut },
	};
}

// ---------------------------------------------------------------------------
// Main

void ABRHUD::DrawHUD()
{
	Super::DrawHUD();

	const ABRGameState* GS = GetWorld()->GetGameState<ABRGameState>();
	if (!GS || !Canvas)
	{
		return;
	}

	// the player's HUD choices from the Personalize menu
	FBRHudSettings Hud;
	FBRCrosshairSettings CrosshairSettings;
	if (const UBRGameInstance* GI = GetGameInstance<UBRGameInstance>())
	{
		if (GI->GetSettings())
		{
			Hud = GI->GetSettings()->Hud;
			CrosshairSettings = GI->GetSettings()->Crosshair;
		}
	}

	const float UIScale = Canvas->ClipY / 1080.0f;
	S = UIScale * FMath::Clamp(Hud.Scale, 0.5f, 2.0f);
	Opacity = FMath::Clamp(Hud.Opacity, 0.1f, 1.0f);
	Time = GetWorld()->GetRealTimeSeconds();
	DeltaTime = FMath::Clamp(Time - LastDrawTime, 0.0f, 0.1f);
	LastDrawTime = Time;
	ServerNow = GS->GetServerWorldTimeSeconds();
	bMarkerLabels = Hud.bShowBallStatus;

	if (PlayerOwner && PlayerOwner->PlayerCameraManager)
	{
		CamLoc = PlayerOwner->PlayerCameraManager->GetCameraLocation();
		CamRot = PlayerOwner->PlayerCameraManager->GetCameraRotation();
	}

	const ABRPlayerState* MyPS = PlayerOwner ? PlayerOwner->GetPlayerState<ABRPlayerState>() : nullptr;
	const uint8 MyTeam = MyPS && MyPS->GetTeam() != BRTeam::None ? MyPS->GetTeam() : BRTeam::Blue;
	const ABRCharacter* MyPawn = PlayerOwner ? Cast<ABRCharacter>(PlayerOwner->GetPawn()) : nullptr;
	const bool bAlive = MyPawn && !MyPawn->IsDead();
	const bool bDiscView = PlayerOwner && Cast<ABRTeleportDisc>(PlayerOwner->GetViewTarget());

	// world markers first, so panels sit on top of them
	if (bDiscView)
	{
		DrawDiscCamera();
	}
	DrawObjectives(GS, MyTeam, MyPawn);

	if (bAlive && !bDiscView && PlayerOwner->GetViewTarget() == MyPawn)
	{
		if (MyPawn->GetCarriedBall())
		{
			DrawPassReticle(MyPawn);
			DrawCarrierRing(MyPawn);
		}
		DrawRechargeRing(MyPawn);
		const float SavedOpacity = Opacity;
		Opacity = 1.0f;     // the crosshair has its own opacity setting
		DrawCrosshair(CrosshairSettings, UIScale);
		Opacity = SavedOpacity;
	}

	DrawScoreBar(GS, MyTeam);
	if (Hud.bShowKillFeed)
	{
		DrawKillFeed(GS);
	}
	if (bAlive)
	{
		DrawPlayerPanel(GS, MyPS, MyPawn, Hud.bShowTeamLine, Hud.bShowMutators);
		DrawWeaponPanel(MyPawn);
	}
	else
	{
		DrawDeathNotice(GS, MyPS);
	}
	DrawAnnouncement(GS);
	DrawHudNote();

	const ABRPlayerController* BRPC = Cast<ABRPlayerController>(PlayerOwner);
	if (BRPC && BRPC->IsScoreboardOpen())
	{
		Opacity = 1.0f;
		DrawScoreboard(GS, MyPS);
	}
}

// ---------------------------------------------------------------------------
// Score bar

void ABRHUD::DrawScoreBar(const ABRGameState* GS, uint8 MyTeam)
{
	// notice score changes for the flash
	for (uint8 Team = 0; Team < 2; ++Team)
	{
		const int32 Score = GS->GetTeamScore(Team);
		if (LastScores[Team] >= 0 && Score > LastScores[Team])
		{
			ScoreFlashTime[Team] = Time;
		}
		LastScores[Team] = Score;
	}

	const uint8 Enemy = MyTeam == BRTeam::Red ? BRTeam::Blue : BRTeam::Red;
	DrawTeamWing(GS, MyTeam, true, true);
	DrawTeamWing(GS, Enemy, false, false);

	const FVector2D Center(Canvas->ClipX * 0.5f, 52.0f * S);
	DrawBallEmblem(GS, MyTeam, Center);

	// under the emblem: the target score, or the loose ball's return countdown
	const ABRBall* Ball = GS->GetBall();
	if (Ball && Ball->GetBallState() == EBRBallState::Loose && Ball->GetReturnAtServerTime() > 0.0f)
	{
		const int32 Left = FMath::CeilToInt(FMath::Max(0.0f, Ball->GetReturnAtServerTime() - ServerNow));
		Text(FString::Printf(TEXT("RETURNS IN %d"), Left), Center.X, Center.Y + 44.0f * S, 11.0f, Left <= 5 ? FLinearColor(1.0f, 0.3f, 0.15f) : BallHot, 0.5f, 0.0f, TEXT("Bold"), 300);
	}
	else
	{
		Text(FString::Printf(TEXT("FIRST TO %d"), GS->GetRules().ScoreToWin), Center.X, Center.Y + 44.0f * S, 11.0f, TextDim, 0.5f, 0.0f, TEXT("Bold"), 300);
	}
}

void ABRHUD::DrawTeamWing(const ABRGameState* GS, uint8 Team, bool bLeft, bool bMine)
{
	const float CX = Canvas->ClipX * 0.5f;
	const float Dir = bLeft ? -1.0f : 1.0f;
	const float Top = 22.0f * S;
	const float H = 54.0f * S;
	const float Inner = 44.0f * S;            // gap left for the emblem
	const float Len = 250.0f * S;
	const float Slant = 22.0f * S;
	const FLinearColor TC = TeamColor(Team);

	auto P = [CX, Dir](float Along, float Y) { return FVector2D(CX + Dir * Along, Y); };

	// body: a slanted wing, brightest next to the emblem
	const FVector2D A = P(Inner, Top), B = P(Inner + Len, Top), C = P(Inner + Len - Slant, Top + H), D = P(Inner + 10.0f * S, Top + H);
	Quad(A, B, C, D, Panel, WithAlpha(Panel, 0.5f), WithAlpha(Panel, 0.5f), Panel);
	Quad(A, B, C, D, WithAlpha(TC, 0.42f), WithAlpha(TC, 0.0f), WithAlpha(TC, 0.0f), WithAlpha(TC, 0.3f));

	// score flash
	const float FlashAge = Time - ScoreFlashTime[Team];
	if (FlashAge < 1.6f)
	{
		const float F = 1.0f - FlashAge / 1.6f;
		Quad(A, B, C, D, WithAlpha(TC, 0.7f * F), WithAlpha(TC, 0.15f * F), WithAlpha(TC, 0.15f * F), WithAlpha(TC, 0.6f * F), true);
	}

	// edges: bright top rail, thin bottom line, a short tail running out past the wing
	Line(A, B, WithAlpha(TC, 0.95f), 2.5f * S);
	Line(D, C, WithAlpha(TC, 0.35f), 1.0f * S);
	const FVector2D TailA = P(Inner + Len + 6.0f * S, Top), TailB = P(Inner + Len + 90.0f * S, Top);
	Quad(TailA + FVector2D(0, -0.75f * S), TailB + FVector2D(0, -0.75f * S), TailB + FVector2D(0, 0.75f * S), TailA + FVector2D(0, 0.75f * S),
		WithAlpha(TC, 0.6f), WithAlpha(TC, 0.0f), WithAlpha(TC, 0.0f), WithAlpha(TC, 0.6f));
	for (int32 i = 0; i < 3; ++i)
	{
		const FVector2D T = P(Inner + Len + 14.0f * S + i * 9.0f * S, Top + 5.0f * S);
		Line(T, T + FVector2D(0, 5.0f * S), WithAlpha(TC, 0.5f - i * 0.15f), 1.5f * S);
	}

	// big score next to the emblem
	const int32 Score = GS->GetTeamScore(Team);
	const FVector2D ScoreSize = Text(FString::FromInt(Score), CX + Dir * (Inner + 26.0f * S), Top + H * 0.5f + 1.0f * S, 40.0f, TextMain, bLeft ? 1.0f : 0.0f, 0.5f, TEXT("BoldCondensed"));

	// team name and "you" tag further out
	const float NameAlong = Inner + 26.0f * S + ScoreSize.X + 16.0f * S;
	Text(BRTeam::GetName(Team).ToUpper(), CX + Dir * NameAlong, Top + 9.0f * S, 15.0f, TC, bLeft ? 1.0f : 0.0f, 0.0f, TEXT("BoldCondensed"), 250);
	Text(bMine ? TEXT("YOUR TEAM") : TEXT("ENEMY"), CX + Dir * NameAlong, Top + 30.0f * S, 9.0f, TextDim, bLeft ? 1.0f : 0.0f, 0.0f, TEXT("Bold"), 250);

	// progress toward the win: one segment per point (continuous bar past 30 points)
	const int32 Goal = FMath::Max(1, GS->GetRules().ScoreToWin);
	const float BarY = Top + H + 6.0f * S;
	const float BarH = 4.0f * S;
	const float BarLen = Len - 30.0f * S;
	const float Start = Inner + 12.0f * S;
	const float Frac = FMath::Clamp(static_cast<float>(Score) / Goal, 0.0f, 1.0f);
	if (Goal <= 30)
	{
		const float Gap = 2.0f * S;
		const float Seg = (BarLen - Gap * (Goal - 1)) / Goal;
		for (int32 i = 0; i < Goal; ++i)
		{
			const float Along = Start + i * (Seg + Gap);
			const float X0 = bLeft ? CX - Along - Seg : CX + Along;
			Rect(X0, BarY, Seg, BarH, i < Score ? WithAlpha(TC, 0.95f) : FLinearColor(1.0f, 1.0f, 1.0f, 0.1f));
		}
	}
	else
	{
		const float X0 = bLeft ? CX - Start - BarLen : CX + Start;
		Rect(X0, BarY, BarLen, BarH, FLinearColor(1.0f, 1.0f, 1.0f, 0.1f));
		Rect(bLeft ? CX - Start - BarLen * Frac : CX + Start, BarY, BarLen * Frac, BarH, WithAlpha(TC, 0.95f));
	}

	// winner glow
	if (GS->GetWinningTeam() == Team)
	{
		const float Pulse = 0.5f + 0.5f * FMath::Sin(Time * 5.0f);
		Glow(P(Inner + Len * 0.4f, Top + H * 0.5f), 160.0f * S, WithAlpha(TC, 0.35f + 0.25f * Pulse));
	}
}

void ABRHUD::DrawBallEmblem(const ABRGameState* GS, uint8 MyTeam, const FVector2D& Center)
{
	const ABRBall* Ball = GS->GetBall();
	const EBRBallState State = Ball ? Ball->GetBallState() : EBRBallState::Home;

	FLinearColor Col = BallGold;
	FString Word = TEXT("HOME");
	if (State == EBRBallState::Loose)
	{
		Word = TEXT("LOOSE");
	}
	else if (State == EBRBallState::Carried && Ball && Ball->GetCarrier())
	{
		const uint8 CarrierTeam = Ball->GetCarrier()->GetTeam();
		Col = TeamColor(CarrierTeam);
		Word = CarrierTeam == MyTeam ? TEXT("OURS") : TEXT("THEIRS");
	}

	// hexagon housing
	const float R = 30.0f * S;
	TArray<FVector2D> Hex;
	for (int32 i = 0; i < 6; ++i)
	{
		const float A = PI / 6.0f + i * PI / 3.0f;
		Hex.Add(Center + FVector2D(FMath::Cos(A), FMath::Sin(A)) * R);
	}
	Poly(Hex, FLinearColor(0.004f, 0.008f, 0.016f, 0.88f));
	Outline(Hex, WithAlpha(Col, 0.9f), 2.0f * S);

	TArray<FVector2D> InnerHex;
	for (const FVector2D& V : Hex)
	{
		InnerHex.Add(Center + (V - Center) * 0.78f);
	}
	Outline(InnerHex, WithAlpha(Steel, 0.18f), 1.0f * S);

	// the ball: glow, spinning dashes, hot core
	const float Pulse = State == EBRBallState::Loose ? 0.5f + 0.5f * FMath::Sin(Time * 6.0f) : 0.5f + 0.5f * FMath::Sin(Time * 2.0f);
	Glow(Center, 34.0f * S, WithAlpha(Col, 0.45f + 0.25f * Pulse));
	for (int32 i = 0; i < 3; ++i)
	{
		const float A = Time * 1.6f + i * 2.0f * PI / 3.0f;
		Ring(Center, 13.0f * S, 2.0f * S, A, A + 1.3f, WithAlpha(Col, 0.95f));
	}
	Disc(Center, 6.5f * S, WithAlpha(Col, 1.0f));
	Disc(Center, 3.5f * S, WithAlpha(BallHot, 1.0f));

	// loose: the return countdown drains around the hexagon
	if (State == EBRBallState::Loose && Ball && Ball->GetReturnAtServerTime() > 0.0f)
	{
		const float Left = FMath::Max(0.0f, Ball->GetReturnAtServerTime() - ServerNow);
		const float Frac = FMath::Clamp(Left / FMath::Max(1.0f, Ball->GetReturnTime()), 0.0f, 1.0f);
		Ring(Center, R + 6.0f * S, 3.0f * S, 0.0f, 2.0f * PI, FLinearColor(1.0f, 1.0f, 1.0f, 0.08f));
		Ring(Center, R + 6.0f * S, 3.0f * S, 0.0f, 2.0f * PI * Frac, WithAlpha(FMath::Lerp(FLinearColor(1.0f, 0.2f, 0.1f), BallGold, FMath::Clamp(Frac * 3.0f, 0.0f, 1.0f)), 0.95f));
	}

	// state word in a small tab above
	const FVector2D WordSize = MeasureText(Word, 9.0f, TEXT("Bold"), 300);
	const float TabW = WordSize.X + 14.0f * S;
	Rect(Center.X - TabW * 0.5f, Center.Y - R - 14.0f * S, TabW, 13.0f * S, WithAlpha(Col, 0.85f));
	Text(Word, Center.X, Center.Y - R - 7.5f * S, 9.0f, FLinearColor(0.02f, 0.02f, 0.03f, 1.0f), 0.5f, 0.5f, TEXT("Bold"), 300);
}

// ---------------------------------------------------------------------------
// Ball and goal markers

void ABRHUD::DrawObjectives(const ABRGameState* GS, uint8 MyTeam, const ABRCharacter* MyPawn)
{
	const ABRBall* Ball = GS->GetBall();
	if (!Ball)
	{
		return;
	}

	const ABRGoal* EnemyGoal = nullptr;
	const ABRGoal* OurGoal = nullptr;
	for (TActorIterator<ABRGoal> It(GetWorld()); It; ++It)
	{
		(It->GetDefendingTeam() == MyTeam ? OurGoal : EnemyGoal) = *It;
	}

	const ABRCharacter* Carrier = Ball->GetCarrier();
	const EBRBallState State = Ball->GetBallState();
	const AActor* Me = PlayerOwner ? PlayerOwner->GetPawn() : nullptr;
	const bool bCompass = MyPawn && !MyPawn->IsDead() && PlayerOwner && PlayerOwner->GetViewTarget() == MyPawn;

	// Goals are common knowledge, so their markers show through walls (ghosted).
	// The ball and its carrier only show in plain sight; otherwise the compass notch is all you get.
	auto ShowGoal = [&](const ABRGoal* Goal, const FLinearColor& Color, const FString& Label, float Importance, int32 Slot)
	{
		const FVector At = Goal->GetActorLocation();
		FVector2D Screen;
		if (ProjectToScreen(At, Screen))
		{
			const bool bBlocked = !HasLineOfSight(At, Goal, Me);
			DrawMarker(Screen, FVector::Dist(At, CamLoc) / 100.0f, Color, Label, true, -1.0f, false, bBlocked, Importance);
		}
		if (bCompass)
		{
			DrawCompassNotch(At, Color, false, Importance, Slot);
		}
	};

	// carrying it yourself: the goal you're attacking
	if (Carrier && Carrier == MyPawn)
	{
		if (EnemyGoal)
		{
			ShowGoal(EnemyGoal, BallGold, TEXT("SCORE"), 1.0f, 0);
		}
		return;
	}

	FVector Target = Ball->GetActorLocation();
	FLinearColor Color = BallGold;
	FString Label = TEXT("BALL");
	float Countdown = -1.0f;
	bool bThreat = false;
	const AActor* IgnoreA = Ball;
	const AActor* IgnoreB = Me;

	if (State == EBRBallState::Carried && Carrier)
	{
		const bool bEnemy = Carrier->GetTeam() != MyTeam;
		Target = Carrier->GetActorLocation() + FVector(0.0f, 0.0f, 115.0f);
		Color = TeamColor(Carrier->GetTeam());
		Label = bEnemy ? TEXT("CARRIER") : TEXT("ESCORT");
		bThreat = bEnemy;
		IgnoreA = Carrier;

		// enemy has it: your own goal, faintly
		if (bEnemy && OurGoal)
		{
			ShowGoal(OurGoal, TeamColor(MyTeam), TEXT("DEFEND"), 0.55f, 1);
		}
	}
	else if (State == EBRBallState::Loose)
	{
		Label = TEXT("LOOSE BALL");
		if (Ball->GetReturnAtServerTime() > 0.0f)
		{
			Countdown = FMath::Clamp((Ball->GetReturnAtServerTime() - ServerNow) / FMath::Max(1.0f, Ball->GetReturnTime()), 0.0f, 1.0f);
		}
	}

	FVector2D Screen;
	const bool bInSight = ProjectToScreen(Target, Screen) && HasLineOfSight(Target, IgnoreA, IgnoreB)
		// the carrier's body can hide the point above their head; check their chest too
		|| (Carrier && ProjectToScreen(Target, Screen) && HasLineOfSight(Carrier->GetActorLocation(), IgnoreA, IgnoreB));
	if (bInSight)
	{
		DrawMarker(Screen, FVector::Dist(Target, CamLoc) / 100.0f, Color, Label, false, Countdown, bThreat, false, 1.0f);
	}
	if (bCompass)
	{
		DrawCompassNotch(Target, Color, true, bInSight ? 0.45f : 1.0f, 0);
	}
}

bool ABRHUD::ProjectToScreen(const FVector& World, FVector2D& OutScreen) const
{
	const FVector Local = CamRot.UnrotateVector(World - CamLoc);
	if (Local.X <= 10.0f)
	{
		return false;
	}
	const FVector P = Canvas->Project(World);
	OutScreen = FVector2D(P.X, P.Y);
	const float M = 60.0f * S;
	return OutScreen.X > M && OutScreen.X < Canvas->ClipX - M && OutScreen.Y > 110.0f * S && OutScreen.Y < Canvas->ClipY - 130.0f * S;
}

bool ABRHUD::HasLineOfSight(const FVector& World, const AActor* IgnoreA, const AActor* IgnoreB) const
{
	FCollisionQueryParams Params(SCENE_QUERY_STAT(BRHudSight), false);
	for (const AActor* Ignore : { IgnoreA, IgnoreB, static_cast<const AActor*>(PlayerOwner ? PlayerOwner->GetPawn() : nullptr) })
	{
		if (Ignore)
		{
			Params.AddIgnoredActor(Ignore);
		}
	}
	return !GetWorld()->LineTraceTestByChannel(CamLoc, World, ECC_Visibility, Params);
}

void ABRHUD::DrawMarker(const FVector2D& Screen, float Meters, const FLinearColor& Color, const FString& Label,
	bool bGoalStyle, float Countdown, bool bThreat, bool bBlocked, float Importance)
{
	const FVector2D Mid(Canvas->ClipX * 0.5f, Canvas->ClipY * 0.5f);
	const float SavedOpacity = Opacity;
	Opacity *= Importance;
	const float Pulse = 0.5f + 0.5f * FMath::Sin(Time * (bThreat ? 9.0f : 4.0f));

	// fade when it sits right on the crosshair so it never hides a shot
	const float FromMid = FVector2D::Distance(Screen, Mid);
	Opacity *= FMath::GetMappedRangeValueClamped(FVector2f(40.0f * S, 170.0f * S), FVector2f(0.35f, 1.0f), FromMid);
	if (bBlocked)
	{
		Opacity *= 0.6f;
	}

	const float K = S * FMath::GetMappedRangeValueClamped(FVector2f(5.0f, 70.0f), FVector2f(1.3f, 0.95f), Meters);
	const FVector2D C = Screen;

	Glow(C, 54.0f * K, WithAlpha(Color, 0.28f + (bThreat ? 0.2f * Pulse : 0.0f)));

	if (bGoalStyle)
	{
		// four corner brackets that breathe in and out
		const float Box = (22.0f + 3.0f * Pulse) * K;
		const float Arm = 9.0f * K;
		const float T = 2.5f * K;
		for (int32 Corner = 0; Corner < 4; ++Corner)
		{
			const float SX = (Corner & 1) ? 1.0f : -1.0f;
			const float SY = (Corner & 2) ? 1.0f : -1.0f;
			const FVector2D P = C + FVector2D(SX * Box, SY * Box);
			Line(P, P - FVector2D(SX * Arm, 0.0f), WithAlpha(Color, 0.95f), T);
			Line(P - FVector2D(0.0f, T * 0.5f * SY), P - FVector2D(0.0f, SY * Arm), WithAlpha(Color, 0.95f), T);
		}
		Ring(C, 9.0f * K, 1.5f * K, 0.0f, 2.0f * PI, WithAlpha(Color, 0.7f));
		Disc(C, 3.0f * K, WithAlpha(Color, 1.0f));
	}
	else
	{
		// segmented ring turning slowly around a diamond core
		const float Spin = Time * (bThreat ? 2.4f : 0.9f);
		for (int32 i = 0; i < 4; ++i)
		{
			const float A = Spin + i * PI * 0.5f;
			Ring(C, 24.0f * K, 2.6f * K, A + 0.18f, A + PI * 0.5f - 0.18f, WithAlpha(Color, 0.95f));
		}
		Ring(C, 15.0f * K, 1.2f * K, 0.0f, 2.0f * PI, WithAlpha(Steel, 0.35f));

		for (int32 i = 0; i < 4; ++i)
		{
			const float A = i * PI * 0.5f;
			const FVector2D D(FMath::Sin(A), -FMath::Cos(A));
			Line(C + D * 30.0f * K, C + D * 36.0f * K, WithAlpha(Color, 0.7f), 1.6f * K);
		}

		const float Core = 7.5f * K;
		Poly({ C + FVector2D(0, -Core), C + FVector2D(Core, 0), C + FVector2D(0, Core), C + FVector2D(-Core, 0) }, WithAlpha(Color, 1.0f));
		const float Hot = Core * 0.45f;
		Poly({ C + FVector2D(0, -Hot), C + FVector2D(Hot, 0), C + FVector2D(0, Hot), C + FVector2D(-Hot, 0) }, WithAlpha(BallHot, 1.0f));

		// enemy carrier: chevrons closing in
		if (bThreat)
		{
			const float R = (40.0f - 5.0f * Pulse) * K;
			for (int32 i = 0; i < 4; ++i)
			{
				const float A = PI * 0.25f + i * PI * 0.5f;
				const FVector2D D(FMath::Sin(A), -FMath::Cos(A));
				const FVector2D Side(-D.Y, D.X);
				const FVector2D Tip = C + D * R;
				Tri(Tip, Tip + D * 9.0f * K + Side * 6.0f * K, Tip + D * 9.0f * K - Side * 6.0f * K, WithAlpha(Color, 1.0f), WithAlpha(Color, 0.6f), WithAlpha(Color, 0.6f));
			}
		}

		// loose: how long before it goes home
		if (Countdown >= 0.0f)
		{
			const FLinearColor Warn = FMath::Lerp(FLinearColor(1.0f, 0.18f, 0.08f), Color, FMath::Clamp(Countdown * 3.0f, 0.0f, 1.0f));
			Ring(C, 31.0f * K, 3.0f * K, 0.0f, 2.0f * PI, FLinearColor(0.0f, 0.0f, 0.0f, 0.45f));
			Ring(C, 31.0f * K, 3.0f * K, 0.0f, 2.0f * PI * Countdown, WithAlpha(Warn, 0.95f));
		}
	}

	// one short word under the marker
	if (bMarkerLabels && !Label.IsEmpty())
	{
		const float LY = C.Y + 42.0f * K;
		const FVector2D LabelSize = MeasureText(Label, 12.0f, TEXT("BoldCondensed"), 220);
		const float PlateW = LabelSize.X + 30.0f * S;
		RectH(C.X - PlateW * 0.5f, LY - 2.0f * S, PlateW * 0.5f, 19.0f * S, FLinearColor(0, 0, 0, 0.0f), FLinearColor(0, 0, 0, 0.5f));
		RectH(C.X, LY - 2.0f * S, PlateW * 0.5f, 19.0f * S, FLinearColor(0, 0, 0, 0.5f), FLinearColor(0, 0, 0, 0.0f));
		Text(Label, C.X, LY, 12.0f, Color, 0.5f, 0.0f, TEXT("BoldCondensed"), 220);
	}

	Opacity = SavedOpacity;
}

void ABRHUD::DrawCompassNotch(const FVector& World, const FLinearColor& Color, bool bHotCold, float Strength, int32 Slot)
{
	// direction relative to where the player faces, ignoring look up/down:
	// straight ahead sits at the top edge, behind at the bottom, left and right at the sides
	const FVector Flat = FRotator(0.0f, CamRot.Yaw, 0.0f).UnrotateVector(World - CamLoc);     // X ahead, Y right, Z up
	const float Meters = Flat.Size() / 100.0f;
	FVector2D Dir(Flat.Y, -Flat.X);
	if (Dir.SizeSquared() < KINDA_SMALL_NUMBER)
	{
		Dir = FVector2D(0.0f, -1.0f);
	}
	Dir.Normalize();

	// an oval just inside the screen edge, kept below the score bar
	const float Top = 150.0f * S;
	const float Bottom = Canvas->ClipY - 70.0f * S;
	const FVector2D C(Canvas->ClipX * 0.5f, (Top + Bottom) * 0.5f);
	const float RX = Canvas->ClipX * 0.5f - 56.0f * S;
	const float RY = (Bottom - Top) * 0.5f;
	const FVector2D P = C + Dir * (1.0f / FMath::Sqrt(FMath::Square(Dir.X / RX) + FMath::Square(Dir.Y / RY)));

	// hot or cold: 0 far away, 1 right on top of it
	const float Heat = bHotCold ? FMath::GetMappedRangeValueClamped(FVector2f(8.0f, 110.0f), FVector2f(1.0f, 0.0f), Meters) : 0.45f;
	const float Hz = bHotCold ? FMath::Lerp(0.5f, 3.6f, Heat * Heat) : 0.6f;
	const int32 Idx = FMath::Clamp(Slot, 0, 1);
	CompassPhase[Idx] = FMath::Fmod(CompassPhase[Idx] + DeltaTime * Hz * 2.0f * PI, 2.0f * PI);
	const float Beat = 0.5f + 0.5f * FMath::Sin(CompassPhase[Idx]);
	const float Bright = FMath::Lerp(0.6f, 1.0f, Heat) * FMath::Lerp(0.6f, 1.0f, Beat) * Strength;
	const float K = S * FMath::Lerp(0.85f, 1.25f, Heat);

	// glow and a chevron pointing out toward it
	const FVector2D Side(-Dir.Y, Dir.X);
	Glow(P, (34.0f + 26.0f * Heat * Beat) * K, WithAlpha(Color, (0.25f + 0.4f * Heat) * Bright));
	const FVector2D Tip = P + Dir * (12.0f + 3.0f * Heat * Beat) * K;
	const FVector2D Wing = P - Dir * 4.0f * K;
	const FVector2D Notch = P + Dir * 2.0f * K;
	Tri(Tip, Wing + Side * 13.0f * K, Notch, WithAlpha(Color, Bright), WithAlpha(Color, Bright * 0.55f), WithAlpha(Color, Bright * 0.8f), true);
	Tri(Tip, Notch, Wing - Side * 13.0f * K, WithAlpha(Color, Bright), WithAlpha(Color, Bright * 0.8f), WithAlpha(Color, Bright * 0.55f), true);

	// what it is, just inside the chevron: a diamond for the ball, a square for a goal
	const FVector2D I = P - Dir * 14.0f * K;
	const float R = 6.0f * K;
	if (bHotCold)
	{
		Poly({ I + FVector2D(0, -R), I + FVector2D(R, 0), I + FVector2D(0, R), I + FVector2D(-R, 0) }, WithAlpha(Color, Bright));
		Disc(I, 2.2f * K, WithAlpha(BallHot, Bright));
	}
	else
	{
		Outline({ I + FVector2D(-R, -R), I + FVector2D(R, -R), I + FVector2D(R, R), I + FVector2D(-R, R) }, WithAlpha(Color, Bright), 2.0f * K);
	}

	// well above or below you: a small caret beside it
	const float Rise = (World.Z - CamLoc.Z) / 100.0f;
	if (FMath::Abs(Rise) > 4.0f)
	{
		const float Up = Rise > 0.0f ? -1.0f : 1.0f;
		const FVector2D A = I - Dir * 13.0f * K;
		Tri(A + FVector2D(0.0f, Up * 5.0f * K), A + FVector2D(-5.0f * K, -Up * 2.0f * K), A + FVector2D(5.0f * K, -Up * 2.0f * K), WithAlpha(TextMain, 0.8f * Strength), WithAlpha(TextMain, 0.8f * Strength), WithAlpha(TextMain, 0.8f * Strength));
	}
}

void ABRHUD::DrawPassReticle(const ABRCharacter* MyPawn)
{
	const ABRCharacter* Target = MyPawn->GetPassTarget();
	if (!Target)
	{
		return;
	}

	FVector2D P;
	if (!ProjectToScreen(Target->GetActorLocation() + FVector(0.0f, 0.0f, 30.0f), P))
	{
		return;
	}

	const FLinearColor TC = TeamColor(Target->GetTeam());
	const float Meters = FVector::Dist(Target->GetActorLocation(), CamLoc) / 100.0f;
	const float K = S * FMath::GetMappedRangeValueClamped(FVector2f(5.0f, 50.0f), FVector2f(1.6f, 0.9f), Meters);
	const float Spin = Time * 1.6f;

	// four corners turning round the teammate, closing in as the lock settles
	for (int32 i = 0; i < 4; ++i)
	{
		const float A = Spin + PI * 0.25f + i * PI * 0.5f;
		const FVector2D D(FMath::Sin(A), -FMath::Cos(A));
		const FVector2D Side(-D.Y, D.X);
		const FVector2D Corner = P + D * 46.0f * K;
		Line(Corner, Corner - D * 10.0f * K + Side * 10.0f * K, WithAlpha(TC, 0.95f), 2.5f * K);
		Line(Corner, Corner - D * 10.0f * K - Side * 10.0f * K, WithAlpha(TC, 0.95f), 2.5f * K);
	}
	Ring(P, 34.0f * K, 1.5f * K, 0.0f, 2.0f * PI, WithAlpha(TC, 0.45f));
	Glow(P, 50.0f * K, WithAlpha(TC, 0.25f));

	// gold line from the crosshair to the lock
	const FVector2D Mid(Canvas->ClipX * 0.5f, Canvas->ClipY * 0.5f);
	const FVector2D ToP = P - Mid;
	if (ToP.Size() > 90.0f * S)
	{
		const FVector2D Dir = ToP.GetSafeNormal();
		Line(Mid + Dir * 40.0f * S, P - Dir * 48.0f * K, WithAlpha(BallGold, 0.35f), 1.5f * S);
	}

	Text(TEXT("PASS"), P.X, P.Y + 56.0f * K, 12.0f, TC, 0.5f, 0.0f, TEXT("BoldCondensed"), 250);
}

void ABRHUD::DrawCarrierRing(const ABRCharacter* MyPawn)
{
	const FVector2D C(Canvas->ClipX * 0.5f, Canvas->ClipY * 0.5f);
	const float R = 38.0f * S;
	const bool bAiming = MyPawn->IsPassAiming();
	const bool bLocked = MyPawn->GetPassTarget() != nullptr;
	const FLinearColor RingCol = bLocked ? TeamColor(MyPawn->GetTeam()) : BallGold;

	for (int32 i = 0; i < 8; ++i)
	{
		const float A = Time * (bAiming ? 2.6f : 1.2f) + i * PI * 0.25f;
		Ring(C, R, 2.0f * S, A + 0.12f, A + PI * 0.25f - 0.12f, WithAlpha(RingCol, 0.75f));
	}
	for (int32 i = 0; i < 2; ++i)
	{
		const float A = -Time * 2.4f + i * PI;
		const FVector2D D(FMath::Sin(A), -FMath::Cos(A));
		Glow(C + D * R, 9.0f * S, WithAlpha(BallHot, 0.9f));
	}
}

void ABRHUD::DrawRechargeRing(const ABRCharacter* MyPawn)
{
	const ABRBeamWeapon* Beam = Cast<ABRBeamWeapon>(MyPawn->GetCurrentWeapon());
	if (!Beam || MyPawn->GetCarriedBall())
	{
		return;
	}

	const float Frac = Beam->GetRechargeFraction();
	const FVector2D C(Canvas->ClipX * 0.5f, Canvas->ClipY * 0.5f);
	const float R = 22.0f * S;
	if (Frac < 1.0f)
	{
		Ring(C, R, 2.5f * S, 0.0f, 2.0f * PI, FLinearColor(0.0f, 0.0f, 0.0f, 0.35f));
		Ring(C, R, 2.5f * S, 0.0f, 2.0f * PI * Frac, WithAlpha(Steel, 0.9f));
	}
	else if (LastBeamFrac < 1.0f)
	{
		BeamReadyTime = Time;
	}
	LastBeamFrac = Frac;

	// a short flash as it comes back
	const float Since = Time - BeamReadyTime;
	if (Frac >= 1.0f && Since < 0.3f)
	{
		const float F = 1.0f - Since / 0.3f;
		Ring(C, R + 6.0f * S * (1.0f - F), 2.0f * S, 0.0f, 2.0f * PI, WithAlpha(FLinearColor(0.7f, 0.95f, 1.0f), F));
	}
}

// ---------------------------------------------------------------------------
// Kill feed

void ABRHUD::DrawKillFeed(const ABRGameState* GS)
{
	const TArray<FBRFeedEntry>& Feed = GS->GetFeed();
	const float Right = Canvas->ClipX - 26.0f * S;
	float Y = 26.0f * S;
	const float RowH = 28.0f * S;
	const float Life = 7.0f;

	for (int32 i = Feed.Num() - 1; i >= 0; --i)
	{
		const FBRFeedEntry& E = Feed[i];
		const float Age = ServerNow - E.ServerTime;
		if (Age < 0.0f || Age > Life)
		{
			continue;
		}

		const float In = FMath::Clamp(Age / 0.2f, 0.0f, 1.0f);
		const float Out = FMath::Clamp((Life - Age) / 0.8f, 0.0f, 1.0f);
		const float SavedOpacity = Opacity;
		Opacity *= In * Out;
		const float X = Right + (1.0f - In) * 40.0f * S;

		const FLinearColor LeftCol = TeamColor(E.LeftTeam);
		const FLinearColor RightCol = TeamColor(E.RightTeam);
		const bool bScore = E.Kind == EBRFeedKind::Score;

		// lay out right to left: [left name] [tag chip] [right name]
		const FVector2D RightSize = E.Right.IsEmpty() ? FVector2D::ZeroVector : MeasureText(E.Right, 14.0f);
		const FVector2D TagSize = MeasureText(E.Tag, 10.0f, TEXT("Bold"), 150);
		const FVector2D LeftSize = E.Left.IsEmpty() ? FVector2D::ZeroVector : MeasureText(E.Left, 14.0f);
		const float Pad = 10.0f * S;
		const float ChipW = TagSize.X + 14.0f * S;
		const float Total = LeftSize.X + (LeftSize.X > 0 ? Pad : 0) + ChipW + (RightSize.X > 0 ? Pad + RightSize.X : 0) + 22.0f * S;

		RectH(X - Total - 30.0f * S, Y, Total + 30.0f * S, RowH - 4.0f * S, FLinearColor(0, 0, 0, 0.0f), FLinearColor(0.005f, 0.01f, 0.02f, 0.7f));
		Rect(X - 3.0f * S, Y, 3.0f * S, RowH - 4.0f * S, bScore ? BallGold : (E.Left.IsEmpty() ? RightCol : LeftCol));

		const float MidY = Y + (RowH - 4.0f * S) * 0.5f;
		float Cursor = X - 12.0f * S;
		if (RightSize.X > 0)
		{
			Text(E.Right, Cursor, MidY, 14.0f, RightCol, 1.0f, 0.5f);
			Cursor -= RightSize.X + Pad;
		}

		const FLinearColor ChipFill = bScore ? WithAlpha(BallGold, 0.9f) : FLinearColor(1.0f, 1.0f, 1.0f, 0.1f);
		Rect(Cursor - ChipW, MidY - 8.0f * S, ChipW, 16.0f * S, ChipFill);
		if (!bScore)
		{
			Outline({ FVector2D(Cursor - ChipW, MidY - 8.0f * S), FVector2D(Cursor, MidY - 8.0f * S), FVector2D(Cursor, MidY + 8.0f * S), FVector2D(Cursor - ChipW, MidY + 8.0f * S) },
				FLinearColor(1.0f, 1.0f, 1.0f, 0.25f), 1.0f);
		}
		Text(E.Tag, Cursor - ChipW * 0.5f, MidY, 10.0f, bScore ? FLinearColor(0.03f, 0.02f, 0.0f, 1.0f) : TextMain, 0.5f, 0.5f, TEXT("Bold"), 150);
		Cursor -= ChipW + Pad;

		if (LeftSize.X > 0)
		{
			Text(E.Left, Cursor, MidY, 14.0f, LeftCol, 1.0f, 0.5f);
		}

		Opacity = SavedOpacity;
		Y += RowH * In;
	}
}

// ---------------------------------------------------------------------------
// Player and weapon panels

void ABRHUD::DrawPlayerPanel(const ABRGameState* GS, const ABRPlayerState* MyPS, const ABRCharacter* MyPawn, bool bShowTeam, bool bShowMutators)
{
	// a compact box for jumps left (plus health, outside Instagib)
	const uint8 Team = MyPS ? MyPS->GetTeam() : BRTeam::None;
	const FLinearColor TC = bShowTeam ? TeamColor(Team) : Steel;
	const bool bInstagib = GS->GetActiveMutators().ContainsByPredicate([](const FString& M) { return M.Equals(TEXT("Instagib"), ESearchCase::IgnoreCase); });

	const int32 MaxJumps = FMath::Max(1, MyPawn->JumpMaxCount);
	const bool bGrounded = MyPawn->GetCharacterMovement() && MyPawn->GetCharacterMovement()->IsMovingOnGround();
	const int32 Left = bGrounded ? MaxJumps : FMath::Max(0, MaxJumps - MyPawn->JumpCurrentCount);

	const float PipStep = 22.0f * S;
	const float W = FMath::Max(150.0f * S, 82.0f * S + MaxJumps * PipStep);
	const float H = bInstagib ? 64.0f * S : 88.0f * S;
	const float X = 28.0f * S;
	const float Y = Canvas->ClipY - 28.0f * S - H;
	const float Cut = 12.0f * S;

	const TArray<FVector2D> Box = CutBox(X, Y, W, H, Cut);
	Poly(Box, Panel);
	Quad(Box[0], Box[1], Box[2], Box[5], WithAlpha(TC, 0.16f), WithAlpha(TC, 0.0f), WithAlpha(TC, 0.0f), WithAlpha(TC, 0.1f));
	Outline(Box, WithAlpha(Steel, 0.16f), 1.0f);
	Line(Box[0], Box[1], WithAlpha(TC, 0.9f), 2.0f * S);
	Rect(X, Y + Cut + 4.0f * S, 4.0f * S, H - Cut - 8.0f * S, WithAlpha(TC, 0.95f));

	// jumps: the count, and one diamond per jump that empties as you use them
	const float RowY = Y + 34.0f * S;
	Text(FString::FromInt(Left), X + 20.0f * S, RowY, 34.0f, Left == 0 ? FLinearColor(1.0f, 0.35f, 0.2f) : TextMain, 0.0f, 0.5f, TEXT("BoldCondensed"));
	for (int32 i = 0; i < MaxJumps; ++i)
	{
		const FVector2D C(X + 66.0f * S + i * PipStep + PipStep * 0.5f, RowY);
		const float R = 7.5f * S;
		const TArray<FVector2D> Diamond = { C + FVector2D(0, -R), C + FVector2D(R, 0), C + FVector2D(0, R), C + FVector2D(-R, 0) };
		if (i < Left)
		{
			Glow(C, 16.0f * S, WithAlpha(TC, 0.25f));
			Poly(Diamond, WithAlpha(Steel, 0.95f));
		}
		else
		{
			Outline(Diamond, FLinearColor(1.0f, 1.0f, 1.0f, 0.25f), 1.2f * S);
		}
	}

	if (!bInstagib)
	{
		const float MaxHP = FMath::Max(1.0f, MyPawn->GetMaxHP());
		const float Frac = FMath::Clamp(MyPawn->GetCurrentHP() / MaxHP, 0.0f, 1.0f);
		const FLinearColor HPCol = Frac < 0.3f ? FLinearColor(1.0f, 0.22f, 0.12f) : (Frac < 0.6f ? FLinearColor(1.0f, 0.72f, 0.2f) : FLinearColor(0.55f, 0.95f, 1.0f));
		const float BarX = X + 20.0f * S;
		const float BarW = W - 40.0f * S;
		Rect(BarX, Y + H - 22.0f * S, BarW, 8.0f * S, FLinearColor(1.0f, 1.0f, 1.0f, 0.08f));
		Rect(BarX, Y + H - 22.0f * S, BarW * Frac, 8.0f * S, WithAlpha(HPCol, 0.95f));
	}

	// mutator chips just above the panel
	if (bShowMutators)
	{
		float CX = X;
		const float CY = Y - 24.0f * S;
		for (const FString& Mutator : GS->GetActiveMutators())
		{
			const FString Word = Mutator.ToUpper();
			const FVector2D Size = MeasureText(Word, 8.5f, TEXT("Bold"), 200);
			const float ChipW = Size.X + 12.0f * S;
			Rect(CX, CY, ChipW, 15.0f * S, FLinearColor(0.005f, 0.01f, 0.02f, 0.6f));
			Rect(CX, CY, 2.0f * S, 15.0f * S, WithAlpha(Steel, 0.7f));
			Text(Word, CX + 7.0f * S, CY + 7.5f * S, 8.5f, TextDim, 0.0f, 0.5f, TEXT("Bold"), 200);
			CX += ChipW + 5.0f * S;
		}
		if (GS->GetRules().bFriendlyFire)
		{
			const FString Word = TEXT("FRIENDLY FIRE");
			const FVector2D Size = MeasureText(Word, 8.5f, TEXT("Bold"), 200);
			Rect(CX, CY, Size.X + 12.0f * S, 15.0f * S, FLinearColor(1.0f, 0.5f, 0.1f, 0.8f));
			Text(Word, CX + 6.0f * S, CY + 7.5f * S, 8.5f, FLinearColor(0.02f, 0.01f, 0.0f, 1.0f), 0.0f, 0.5f, TEXT("Bold"), 200);
		}
	}
}

void ABRHUD::DrawWeaponPanel(const ABRCharacter* MyPawn)
{
	const AShooterWeapon* Weapon = MyPawn->GetCurrentWeapon();
	const bool bBall = MyPawn->GetCarriedBall() != nullptr;
	const FLinearColor Accent = bBall ? BallGold : Steel;

	const float W = 300.0f * S;
	const float H = 88.0f * S;
	const float X = Canvas->ClipX - 28.0f * S - W;
	const float Y = Canvas->ClipY - 28.0f * S - H;
	const float Cut = 14.0f * S;

	// mirror of the player panel: cut on the top-right and bottom-left
	const TArray<FVector2D> Box = {
		{ X, Y }, { X + W - Cut, Y }, { X + W, Y + Cut }, { X + W, Y + H }, { X + Cut, Y + H }, { X, Y + H - Cut },
	};
	Poly(Box, Panel);
	Quad(Box[0], Box[1], Box[3], Box[4], WithAlpha(Accent, 0.0f), WithAlpha(Accent, 0.14f), WithAlpha(Accent, 0.08f), WithAlpha(Accent, 0.0f));
	Outline(Box, WithAlpha(Steel, 0.16f), 1.0f);
	Line(Box[0], Box[1], WithAlpha(Accent, 0.9f), 2.0f * S);
	Rect(X + W - 4.0f * S, Y + Cut + 4.0f * S, 4.0f * S, H - Cut - 8.0f * S, WithAlpha(Accent, 0.95f));

	const float RightX = X + W - 18.0f * S;
	Text(WeaponName(Weapon), RightX, Y + 10.0f * S, 17.0f, bBall ? BallGold : TextMain, 1.0f, 0.0f, TEXT("BoldCondensed"), 150);

	const int32 Mag = Weapon ? Weapon->GetMagazineSize() : 0;
	const ABRBeamWeapon* Beam = Cast<ABRBeamWeapon>(Weapon);
	const ABRDiscLauncher* DiscGun = Cast<ABRDiscLauncher>(Weapon);
	if (bBall)
	{
		const FVector2D C(X + 34.0f * S, Y + H * 0.55f);
		Glow(C, 30.0f * S, WithAlpha(BallGold, 0.5f + 0.2f * FMath::Sin(Time * 4.0f)));
		Disc(C, 9.0f * S, WithAlpha(BallGold, 1.0f));
		Disc(C, 4.5f * S, WithAlpha(BallHot, 1.0f));
	}
	else if (Beam)
	{
		// recharge gauge: a circle that fills between shots
		const float Frac = Beam->GetRechargeFraction();
		const bool bReady = Frac >= 1.0f;
		const FVector2D C(X + 46.0f * S, Y + H * 0.5f + 4.0f * S);
		const float R = 24.0f * S;
		const FLinearColor Charge = bReady ? FLinearColor(0.55f, 0.95f, 1.0f) : Steel;
		Ring(C, R, 4.0f * S, 0.0f, 2.0f * PI, FLinearColor(1.0f, 1.0f, 1.0f, 0.08f));
		Ring(C, R, 4.0f * S, 0.0f, 2.0f * PI * Frac, WithAlpha(Charge, 0.95f));
		for (int32 i = 0; i < 12; ++i)
		{
			const float A = i * PI / 6.0f;
			const FVector2D D(FMath::Sin(A), -FMath::Cos(A));
			Line(C + D * (R + 5.0f * S), C + D * (R + 8.0f * S), FLinearColor(1.0f, 1.0f, 1.0f, (i / 12.0f) < Frac ? 0.35f : 0.1f), 1.2f * S);
		}
		Disc(C, 13.0f * S * (bReady ? 1.0f : Frac), WithAlpha(Charge, bReady ? 0.9f : 0.35f));
		if (bReady)
		{
			Glow(C, 34.0f * S, WithAlpha(Charge, 0.35f + 0.1f * FMath::Sin(Time * 3.0f)));
		}
	}
	else if (DiscGun)
	{
		// charges: a count, and one pip per disc; the next pip fills as it recharges
		const float Charges = DiscGun->GetCharges();
		const int32 Max = FMath::Max(1, DiscGun->GetMaxCharges());
		const int32 Full = FMath::FloorToInt(Charges);
		const float Part = Charges - Full;
		const FVector2D Count = Text(FString::FromInt(Full), X + 18.0f * S, Y + H - 8.0f * S, 30.0f, Full == 0 ? FLinearColor(1.0f, 0.3f, 0.2f) : TextMain, 0.0f, 1.0f, TEXT("BoldCondensed"));

		const float Gap = 4.0f * S;
		const float RowLeft = X + 18.0f * S + FMath::Max(Count.X, 26.0f * S) + 14.0f * S;
		const float PipW = FMath::Min(14.0f * S, (RightX - RowLeft - Gap * (Max - 1)) / Max);
		const float PipH = 16.0f * S;
		const float PY = Y + H - 30.0f * S;
		const float Lean = 4.0f * S;
		for (int32 i = 0; i < Max; ++i)
		{
			const float PX = RowLeft + i * (PipW + Gap);
			const TArray<FVector2D> Pip = { { PX + Lean, PY }, { PX + PipW + Lean, PY }, { PX + PipW, PY + PipH }, { PX, PY + PipH } };
			if (i < Full)
			{
				Poly(Pip, WithAlpha(Steel, 0.95f));
			}
			else
			{
				Poly(Pip, FLinearColor(1.0f, 1.0f, 1.0f, 0.07f));
				if (i == Full && Part > 0.0f)
				{
					// fill from the bottom up
					const float FillTop = PY + PipH * (1.0f - Part);
					const float LeanAt = Lean * (1.0f - Part);
					Poly({ { PX + LeanAt, FillTop }, { PX + PipW + LeanAt, FillTop }, { PX + PipW, PY + PipH }, { PX, PY + PipH } }, WithAlpha(Steel, 0.45f));
				}
			}
		}
	}
	else if (Weapon && Mag > 0)
	{
		const int32 Bullets = Weapon->GetBulletCount();
		const FVector2D Count = Text(FString::FromInt(Bullets), X + 18.0f * S, Y + H - 8.0f * S, 30.0f, Bullets == 0 ? FLinearColor(1.0f, 0.3f, 0.2f) : TextMain, 0.0f, 1.0f, TEXT("BoldCondensed"));

		const int32 Ticks = FMath::Min(Mag, 30);
		const float TickGap = 2.0f * S;
		const float RowLeft = X + 18.0f * S + FMath::Max(Count.X, 30.0f * S) + 12.0f * S;
		const float TickW = FMath::Min(6.0f * S, (RightX - RowLeft - TickGap * (Ticks - 1)) / Ticks);
		const int32 Lit = FMath::CeilToInt(static_cast<float>(Bullets) / Mag * Ticks);
		for (int32 i = 0; i < Ticks; ++i)
		{
			const float TX = RightX - (i + 1) * TickW - i * TickGap;
			Rect(TX, Y + H - 26.0f * S, TickW, 12.0f * S, i < Lit ? WithAlpha(Accent, 0.9f) : FLinearColor(1.0f, 1.0f, 1.0f, 0.08f));
		}
	}
}

// ---------------------------------------------------------------------------
// Messages

void ABRHUD::DrawAnnouncement(const ABRGameState* GS)
{
	const FBRAnnouncement& Note = GS->GetAnnouncement();
	const float Age = ServerNow - Note.ServerTime;
	const bool bWinner = GS->GetWinningTeam() != BRTeam::None;
	if (Note.Text.IsEmpty() || (Age > 4.0f && !bWinner) || Age < 0.0f)
	{
		return;
	}

	const float In = FMath::Clamp(Age / 0.25f, 0.0f, 1.0f);
	const float Out = bWinner ? 1.0f : FMath::Clamp((4.0f - Age) / 0.6f, 0.0f, 1.0f);
	const float SavedOpacity = Opacity;
	Opacity = FMath::Max(Opacity, 0.85f) * In * Out;

	const FLinearColor TC = Note.Team == BRTeam::None ? BallGold : TeamColor(Note.Team);
	const float CX = Canvas->ClipX * 0.5f;
	const float CY = Canvas->ClipY * 0.27f;
	const float BandW = (560.0f + 240.0f * In) * S;
	const float BandH = 70.0f * S;

	RectH(CX - BandW, CY - BandH * 0.5f, BandW, BandH, FLinearColor(0, 0, 0, 0.0f), FLinearColor(0.004f, 0.008f, 0.016f, 0.75f));
	RectH(CX, CY - BandH * 0.5f, BandW, BandH, FLinearColor(0.004f, 0.008f, 0.016f, 0.75f), FLinearColor(0, 0, 0, 0.0f));
	RectH(CX - BandW, CY - BandH * 0.5f, BandW, 2.0f * S, WithAlpha(TC, 0.0f), WithAlpha(TC, 1.0f));
	RectH(CX, CY - BandH * 0.5f, BandW, 2.0f * S, WithAlpha(TC, 1.0f), WithAlpha(TC, 0.0f));
	RectH(CX - BandW, CY + BandH * 0.5f - 2.0f * S, BandW, 2.0f * S, WithAlpha(TC, 0.0f), WithAlpha(TC, 0.6f));
	RectH(CX, CY + BandH * 0.5f - 2.0f * S, BandW, 2.0f * S, WithAlpha(TC, 0.6f), WithAlpha(TC, 0.0f));
	Glow(FVector2D(CX, CY), 220.0f * S, WithAlpha(TC, 0.18f * (2.0f - In)));

	Text(Note.Text.ToUpper(), CX, CY, 34.0f, TextMain, 0.5f, 0.5f, TEXT("BoldCondensed"), 180);
	Opacity = SavedOpacity;
}

void ABRHUD::DrawDeathNotice(const ABRGameState* GS, const ABRPlayerState* MyPS)
{
	if (!MyPS)
	{
		return;
	}

	// who got us, from the feed
	FString By;
	uint8 ByTeam = BRTeam::None;
	FString How;
	for (int32 i = GS->GetFeed().Num() - 1; i >= 0; --i)
	{
		const FBRFeedEntry& E = GS->GetFeed()[i];
		if (E.Kind == EBRFeedKind::Kill && E.Right == MyPS->GetPlayerName() && ServerNow - E.ServerTime < 8.0f)
		{
			By = E.Left;
			ByTeam = E.LeftTeam;
			How = E.Tag;
			break;
		}
	}

	const float CX = Canvas->ClipX * 0.5f;
	const float CY = Canvas->ClipY * 0.62f;
	RectH(CX - 260.0f * S, CY - 34.0f * S, 260.0f * S, 82.0f * S, FLinearColor(0, 0, 0, 0.0f), FLinearColor(0, 0, 0, 0.6f));
	RectH(CX, CY - 34.0f * S, 260.0f * S, 82.0f * S, FLinearColor(0, 0, 0, 0.6f), FLinearColor(0, 0, 0, 0.0f));
	Text(TEXT("ELIMINATED"), CX, CY - 12.0f * S, 30.0f, FLinearColor(1.0f, 0.25f, 0.18f), 0.5f, 0.5f, TEXT("BoldCondensed"), 300);
	if (!By.IsEmpty())
	{
		Text(FString::Printf(TEXT("BY %s  \u00B7  %s"), *By.ToUpper(), *How), CX, CY + 14.0f * S, 12.0f, TeamColor(ByTeam), 0.5f, 0.5f, TEXT("Bold"), 150);
	}
	else if (!How.IsEmpty())
	{
		Text(How, CX, CY + 14.0f * S, 12.0f, TextDim, 0.5f, 0.5f, TEXT("Bold"), 150);
	}
	const int32 Dots = 1 + static_cast<int32>(Time * 2.0f) % 3;
	Text(FString(TEXT("RESPAWNING")) + FString::ChrN(Dots, TEXT('.')), CX, CY + 34.0f * S, 10.0f, TextDim, 0.5f, 0.5f, TEXT("Bold"), 250);
}

void ABRHUD::DrawHudNote()
{
	const ABRPlayerController* PC = Cast<ABRPlayerController>(PlayerOwner);
	if (!PC || PC->GetHudNote().IsEmpty())
	{
		return;
	}
	const float Age = Time - PC->GetHudNoteTime();
	if (Age < 0.0f || Age > 3.0f)
	{
		return;
	}
	const float SavedOpacity = Opacity;
	Opacity = FMath::Clamp((3.0f - Age) / 0.5f, 0.0f, 1.0f);
	const float CX = Canvas->ClipX * 0.5f;
	const float CY = Canvas->ClipY * 0.7f;
	const FVector2D Size = MeasureText(PC->GetHudNote().ToUpper(), 13.0f, TEXT("BoldCondensed"), 150);
	Rect(CX - Size.X * 0.5f - 16.0f * S, CY - 14.0f * S, Size.X + 32.0f * S, 28.0f * S, FLinearColor(0.02f, 0.01f, 0.0f, 0.75f));
	Rect(CX - Size.X * 0.5f - 16.0f * S, CY - 14.0f * S, 3.0f * S, 28.0f * S, BallGold);
	Text(PC->GetHudNote().ToUpper(), CX, CY, 13.0f, BallHot, 0.5f, 0.5f, TEXT("BoldCondensed"), 150);
	Opacity = SavedOpacity;
}

// ---------------------------------------------------------------------------
// Scoreboard

void ABRHUD::DrawScoreboard(const ABRGameState* GS, const ABRPlayerState* MyPS)
{
	// darken the game behind it
	RectV(0, 0, Canvas->ClipX, Canvas->ClipY, FLinearColor(0.0f, 0.005f, 0.012f, 0.72f), FLinearColor(0.0f, 0.0f, 0.0f, 0.82f));

	const float W = FMath::Min(1240.0f * S, Canvas->ClipX - 40.0f * S);
	const float X = (Canvas->ClipX - W) * 0.5f;
	const float Y = 120.0f * S;

	// header
	Text(TEXT("BOMBING RUN"), X, Y, 11.0f, BallGold, 0.0f, 0.0f, TEXT("Bold"), 400);
	Text(PrettyMapName(GetWorld()), X, Y + 16.0f * S, 30.0f, TextMain, 0.0f, 0.0f, TEXT("BoldCondensed"), 120);
	const FBRMatchRules& Rules = GS->GetRules();
	Text(FString::Printf(TEXT("FIRST TO %d   \u00B7   RUN-IN %d   \u00B7   THROW-IN %d   \u00B7   %d V %d"), Rules.ScoreToWin, Rules.RunInPoints, Rules.ThrowInPoints, Rules.MaxPlayersPerTeam, Rules.MaxPlayersPerTeam),
		X + W, Y + 4.0f * S, 11.0f, TextDim, 1.0f, 0.0f, TEXT("Bold"), 200);
	if (GS->GetActiveMutators().Num() > 0)
	{
		Text(FString::Join(GS->GetActiveMutators(), TEXT("  \u00B7  ")).ToUpper(), X + W, Y + 24.0f * S, 10.0f, Steel, 1.0f, 0.0f, TEXT("Bold"), 200);
	}
	RectH(X, Y + 58.0f * S, W, 1.0f * S, WithAlpha(Steel, 0.5f), WithAlpha(Steel, 0.0f));

	// two team columns, your team on the left
	const uint8 MyTeam = MyPS && MyPS->GetTeam() != BRTeam::None ? MyPS->GetTeam() : BRTeam::Blue;
	const uint8 Enemy = MyTeam == BRTeam::Red ? BRTeam::Blue : BRTeam::Red;
	const float Gap = 24.0f * S;
	const float ColW = (W - Gap) * 0.5f;
	const float ColY = Y + 76.0f * S;
	DrawScoreboardColumn(GS, MyPS, MyTeam, X, ColY, ColW);
	DrawScoreboardColumn(GS, MyPS, Enemy, X + ColW + Gap, ColY, ColW);

	// switch team button
	const int32 Rows = FMath::Max(Rules.MaxPlayersPerTeam, 1);
	const float BtnY = ColY + 84.0f * S + 30.0f * S + Rows * 42.0f * S + 34.0f * S;
	const float BtnW = 320.0f * S;
	const float BtnH = 48.0f * S;
	const float BtnX = (Canvas->ClipX - BtnW) * 0.5f;

	int32 EnemyCount = 0;
	for (const APlayerState* P : GS->PlayerArray)
	{
		if (const ABRPlayerState* PS = Cast<ABRPlayerState>(P))
		{
			EnemyCount += PS->GetTeam() == Enemy ? 1 : 0;
		}
	}
	const bool bCanSwitch = EnemyCount < Rules.MaxPlayersPerTeam;

	float MX = -1.0f, MY = -1.0f;
	if (PlayerOwner)
	{
		PlayerOwner->GetMousePosition(MX, MY);
	}
	const bool bHover = bCanSwitch && MX >= BtnX && MX <= BtnX + BtnW && MY >= BtnY && MY <= BtnY + BtnH;
	const FLinearColor EC = TeamColor(Enemy);

	const TArray<FVector2D> Btn = CutBox(BtnX, BtnY, BtnW, BtnH, 12.0f * S);
	Poly(Btn, bCanSwitch ? WithAlpha(EC, bHover ? 0.55f : 0.22f) : FLinearColor(0.1f, 0.1f, 0.12f, 0.6f));
	Outline(Btn, bCanSwitch ? WithAlpha(EC, bHover ? 1.0f : 0.7f) : FLinearColor(1.0f, 1.0f, 1.0f, 0.15f), (bHover ? 2.0f : 1.5f) * S);
	if (bHover)
	{
		Glow(FVector2D(BtnX + BtnW * 0.5f, BtnY + BtnH * 0.5f), 200.0f * S, WithAlpha(EC, 0.25f));
	}
	const FString Label = bCanSwitch ? FString::Printf(TEXT("SWITCH TO %s"), *BRTeam::GetName(Enemy).ToUpper()) : FString::Printf(TEXT("%s TEAM IS FULL"), *BRTeam::GetName(Enemy).ToUpper());
	Text(Label, BtnX + BtnW * 0.5f, BtnY + BtnH * 0.5f, 17.0f, bCanSwitch ? TextMain : TextDim, 0.5f, 0.5f, TEXT("BoldCondensed"), 250);
	Text(TEXT("HOLD TAB  \u00B7  CLICK TO SWITCH  \u00B7  RESPAWNS YOU AT YOUR NEW BASE"), Canvas->ClipX * 0.5f, BtnY + BtnH + 12.0f * S, 9.0f, TextDim, 0.5f, 0.0f, TEXT("Bold"), 200);

	if (bCanSwitch)
	{
		AddHitBox(FVector2D(BtnX, BtnY), FVector2D(BtnW, BtnH), TEXT("SwitchTeam"), true);
	}
}

void ABRHUD::DrawScoreboardColumn(const ABRGameState* GS, const ABRPlayerState* MyPS, uint8 Team, float X, float Y, float W)
{
	const FLinearColor TC = TeamColor(Team);
	const FBRMatchRules& Rules = GS->GetRules();

	// team header
	const float HeadH = 72.0f * S;
	const TArray<FVector2D> Head = CutBox(X, Y, W, HeadH, 14.0f * S);
	Poly(Head, Panel);
	Quad(Head[0], Head[1], Head[2], Head[5], WithAlpha(TC, 0.5f), WithAlpha(TC, 0.05f), WithAlpha(TC, 0.0f), WithAlpha(TC, 0.3f));
	Line(Head[0], Head[1], TC, 2.5f * S);
	Text(BRTeam::GetName(Team).ToUpper(), X + 22.0f * S, Y + 14.0f * S, 24.0f, TextMain, 0.0f, 0.0f, TEXT("BoldCondensed"), 250);
	Text(MyPS && MyPS->GetTeam() == Team ? TEXT("YOUR TEAM") : TEXT("ENEMY TEAM"), X + 22.0f * S, Y + 46.0f * S, 9.0f, TextDim, 0.0f, 0.0f, TEXT("Bold"), 300);
	Text(FString::FromInt(GS->GetTeamScore(Team)), X + W - 22.0f * S, Y + HeadH * 0.5f, 48.0f, TextMain, 1.0f, 0.5f, TEXT("BoldCondensed"));

	// progress
	const float Frac = FMath::Clamp(static_cast<float>(GS->GetTeamScore(Team)) / FMath::Max(1, Rules.ScoreToWin), 0.0f, 1.0f);
	Rect(X, Y + HeadH + 4.0f * S, W, 3.0f * S, FLinearColor(1.0f, 1.0f, 1.0f, 0.08f));
	Rect(X, Y + HeadH + 4.0f * S, W * Frac, 3.0f * S, TC);

	// column titles
	const float TitleY = Y + HeadH + 18.0f * S;
	const float ColGoals = X + W - 250.0f * S;
	const float ColKills = X + W - 180.0f * S;
	const float ColDeaths = X + W - 110.0f * S;
	const float ColPing = X + W - 24.0f * S;
	Text(TEXT("PLAYER"), X + 22.0f * S, TitleY, 9.0f, TextDim, 0.0f, 0.0f, TEXT("Bold"), 250);
	Text(TEXT("GOALS"), ColGoals, TitleY, 9.0f, TextDim, 1.0f, 0.0f, TEXT("Bold"), 250);
	Text(TEXT("KILLS"), ColKills, TitleY, 9.0f, TextDim, 1.0f, 0.0f, TEXT("Bold"), 250);
	Text(TEXT("DEATHS"), ColDeaths, TitleY, 9.0f, TextDim, 1.0f, 0.0f, TEXT("Bold"), 250);
	Text(TEXT("PING"), ColPing, TitleY, 9.0f, TextDim, 1.0f, 0.0f, TEXT("Bold"), 250);

	// players, best first
	TArray<const ABRPlayerState*> Players;
	for (const APlayerState* P : GS->PlayerArray)
	{
		if (const ABRPlayerState* PS = Cast<ABRPlayerState>(P))
		{
			if (PS->GetTeam() == Team)
			{
				Players.Add(PS);
			}
		}
	}
	Players.Sort([](const ABRPlayerState& A, const ABRPlayerState& B)
	{
		if (A.GetGoalsScored() != B.GetGoalsScored()) return A.GetGoalsScored() > B.GetGoalsScored();
		return A.GetKills() > B.GetKills();
	});

	const ABRBall* Ball = GS->GetBall();
	const APlayerState* CarrierPS = Ball && Ball->GetCarrier() ? Ball->GetCarrier()->GetPlayerState() : nullptr;

	const float RowH = 42.0f * S;
	const int32 Rows = FMath::Max(Rules.MaxPlayersPerTeam, Players.Num());
	float RY = TitleY + 18.0f * S;
	for (int32 i = 0; i < Rows; ++i)
	{
		const ABRPlayerState* PS = Players.IsValidIndex(i) ? Players[i] : nullptr;
		const bool bMe = PS && PS == MyPS;
		const float MidY = RY + (RowH - 4.0f * S) * 0.5f;

		Rect(X, RY, W, RowH - 4.0f * S, bMe ? WithAlpha(TC, 0.22f) : FLinearColor(0.01f, 0.016f, 0.03f, i % 2 == 0 ? 0.7f : 0.55f));
		if (bMe)
		{
			Rect(X, RY, 4.0f * S, RowH - 4.0f * S, TC);
			Outline({ FVector2D(X, RY), FVector2D(X + W, RY), FVector2D(X + W, RY + RowH - 4.0f * S), FVector2D(X, RY + RowH - 4.0f * S) }, WithAlpha(TC, 0.6f), 1.0f);
		}

		if (!PS)
		{
			Text(TEXT("OPEN SLOT"), X + 22.0f * S, MidY, 11.0f, FLinearColor(1.0f, 1.0f, 1.0f, 0.18f), 0.0f, 0.5f, TEXT("Bold"), 300);
			RY += RowH;
			continue;
		}

		float NameX = X + 22.0f * S;
		if (PS == CarrierPS)
		{
			// carrying the ball right now
			const FVector2D C(NameX + 6.0f * S, MidY);
			Glow(C, 16.0f * S, WithAlpha(BallGold, 0.6f));
			const float R = 6.0f * S;
			Poly({ C + FVector2D(0, -R), C + FVector2D(R, 0), C + FVector2D(0, R), C + FVector2D(-R, 0) }, BallGold);
			NameX += 20.0f * S;
		}
		Text(PS->GetPlayerName(), NameX, MidY, 17.0f, bMe ? TextMain : FLinearColor(0.85f, 0.88f, 0.94f), 0.0f, 0.5f, TEXT("BoldCondensed"), 60);

		Text(FString::FromInt(PS->GetGoalsScored()), ColGoals, MidY, 17.0f, PS->GetGoalsScored() > 0 ? BallGold : TextMain, 1.0f, 0.5f, TEXT("BoldCondensed"));
		Text(FString::FromInt(PS->GetKills()), ColKills, MidY, 17.0f, TextMain, 1.0f, 0.5f, TEXT("BoldCondensed"));
		Text(FString::FromInt(PS->GetDeaths()), ColDeaths, MidY, 17.0f, TextMain, 1.0f, 0.5f, TEXT("BoldCondensed"));
		const int32 Ping = FMath::RoundToInt(PS->GetPingInMilliseconds());
		Text(FString::FromInt(Ping), ColPing, MidY, 13.0f, Ping > 120 ? FLinearColor(1.0f, 0.5f, 0.3f) : TextDim, 1.0f, 0.5f, TEXT("Regular"));

		RY += RowH;
	}
}

void ABRHUD::NotifyHitBoxClick(FName BoxName)
{
	Super::NotifyHitBoxClick(BoxName);

	if (BoxName == TEXT("SwitchTeam"))
	{
		if (ABRPlayerController* PC = Cast<ABRPlayerController>(PlayerOwner))
		{
			PC->RequestSwitchTeam();
		}
	}
}

// ---------------------------------------------------------------------------
// Crosshair and disc camera (unchanged look)

void ABRHUD::DrawCrosshair(const FBRCrosshairSettings& Settings, float UIScale)
{
	TArray<BRCrosshair::FSegment> Segments;
	BRCrosshair::Build(Settings, UIScale, Segments);

	const FVector2D Mid(Canvas->ClipX * 0.5f, Canvas->ClipY * 0.5f);
	const FLinearColor Color = BRCrosshair::GetColor(Settings);
	const FLinearColor Outlines(0.0f, 0.0f, 0.0f, Color.A * 0.5f);

	// thin dark outline first so it shows on bright backgrounds
	for (const BRCrosshair::FSegment& Seg : Segments)
	{
		DrawLine(Mid.X + Seg.A.X, Mid.Y + Seg.A.Y, Mid.X + Seg.B.X, Mid.Y + Seg.B.Y, Outlines, Seg.Thickness + 2.0f);
	}
	for (const BRCrosshair::FSegment& Seg : Segments)
	{
		DrawLine(Mid.X + Seg.A.X, Mid.Y + Seg.A.Y, Mid.X + Seg.B.X, Mid.Y + Seg.B.Y, Color, Seg.Thickness);
	}
}

void ABRHUD::DrawDiscCamera()
{
	const FVector2D Mid(Canvas->ClipX * 0.5f, Canvas->ClipY * 0.5f);
	const float Radius = Canvas->ClipY * 0.46f;
	const float UIScale = Canvas->ClipY / 1080.0f;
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

	Text(TEXT("DISC CAMERA  \u00B7  RIGHT CLICK TO TELEPORT  \u00B7  Q TO RETURN"), Mid.X, Canvas->ClipY - 50.0f * UIScale, 13.0f, Rim, 0.5f, 0.5f, TEXT("BoldCondensed"), 200);
}
