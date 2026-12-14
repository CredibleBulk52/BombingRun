#include "BRMenuDrawing.h"
#include "BRCrosshair.h"
#include "BRTypes.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Rendering/DrawElements.h"
#include "Rendering/SlateRenderer.h"
#include "Styling/CoreStyle.h"
#include "Widgets/SLeafWidget.h"

// ---------------------------------------------------------------------------
// Lightning bolt

class SBRBolt : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SBRBolt) {}
	SLATE_END_ARGS()

	void Construct(const FArguments& InArgs) {}

	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(70.0f, 96.0f); }

	virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& AllottedGeometry, const FSlateRect& MyCullingRect,
		FSlateWindowElementList& OutDrawElements, int32 LayerId, const FWidgetStyle& InWidgetStyle, bool bParentEnabled) const override
	{
		const FVector2f Size = FVector2f(AllottedGeometry.GetLocalSize());

		// a zig-zag leaning like a slash: top right to bottom left
		const TArray<FVector2f> Unit = {
			{ 0.80f, 0.02f }, { 0.38f, 0.50f }, { 0.64f, 0.50f }, { 0.20f, 0.98f },
		};
		TArray<FVector2f> Points;
		TArray<FVector2f> Shadow;
		for (const FVector2f& P : Unit)
		{
			Points.Add(P * Size);
			Shadow.Add(P * Size + FVector2f(4.0f, 4.0f));
		}

		const FPaintGeometry Geo = AllottedGeometry.ToPaintGeometry();
		const float Base = Size.Y / 96.0f;

		// drop shadow, outer glow, body, hot core
		FSlateDrawElement::MakeLines(OutDrawElements, LayerId, Geo, Shadow, ESlateDrawEffect::None, FLinearColor(0.0f, 0.0f, 0.0f, 0.6f), true, 12.0f * Base);
		FSlateDrawElement::MakeLines(OutDrawElements, LayerId + 1, Geo, Points, ESlateDrawEffect::None, FLinearColor(1.0f, 0.75f, 0.1f, 0.25f), true, 22.0f * Base);
		FSlateDrawElement::MakeLines(OutDrawElements, LayerId + 2, Geo, Points, ESlateDrawEffect::None, FLinearColor(1.0f, 0.82f, 0.15f, 1.0f), true, 11.0f * Base);
		FSlateDrawElement::MakeLines(OutDrawElements, LayerId + 3, Geo, Points, ESlateDrawEffect::None, FLinearColor(1.0f, 1.0f, 0.85f, 1.0f), true, 4.0f * Base);
		return LayerId + 3;
	}
};

TSharedRef<SWidget> UBRBoltWidget::RebuildWidget()
{
	Bolt = SNew(SBRBolt);
	return Bolt.ToSharedRef();
}

void UBRBoltWidget::ReleaseSlateResources(bool bReleaseChildren)
{
	Super::ReleaseSlateResources(bReleaseChildren);
	Bolt.Reset();
}

// ---------------------------------------------------------------------------
// Preview panel

/** Small drawing kit so each preview reads like a sketch: boxes, lines and text in local coordinates */
struct FBRCanvas
{
	const FGeometry& Geo;
	FSlateWindowElementList& Out;
	int32 Layer;

	void Box(float X, float Y, float W, float H, const FLinearColor& Color) const
	{
		FSlateDrawElement::MakeBox(Out, Layer, Geo.ToPaintGeometry(FVector2f(W, H), FSlateLayoutTransform(FVector2f(X, Y))),
			FCoreStyle::Get().GetBrush("WhiteBrush"), ESlateDrawEffect::None, Color);
	}

	void Line(FVector2f A, FVector2f B, const FLinearColor& Color, float Thickness) const
	{
		FSlateDrawElement::MakeLines(Out, Layer + 1, Geo.ToPaintGeometry(), TArray<FVector2f>{ A, B }, ESlateDrawEffect::None, Color, true, Thickness);
	}

	FVector2f Measure(const FString& Text, const FSlateFontInfo& Font) const
	{
		return FVector2f(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(Text, Font));
	}

	/** Align: 0 = left, 0.5 = centre, 1 = right of X */
	void Text(const FString& Text, float X, float Y, int32 Size, const FLinearColor& Color, float Align = 0.0f, bool bBold = false) const
	{
		const FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle(bBold ? "Bold" : "Regular", FMath::Max(4, Size));
		const FVector2f TextSize = Measure(Text, Font);
		FSlateDrawElement::MakeText(Out, Layer + 2, Geo.ToPaintGeometry(TextSize, FSlateLayoutTransform(FVector2f(X - TextSize.X * Align, Y))),
			Text, Font, ESlateDrawEffect::None, Color);
	}
};

class SBRPreview : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SBRPreview) {}
	SLATE_END_ARGS()

	FBRPreviewData Data;

	void Construct(const FArguments& InArgs) {}

	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(480.0f, 400.0f); }

	virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& AllottedGeometry, const FSlateRect& MyCullingRect,
		FSlateWindowElementList& OutDrawElements, int32 LayerId, const FWidgetStyle& InWidgetStyle, bool bParentEnabled) const override
	{
		const FBRCanvas C{ AllottedGeometry, OutDrawElements, LayerId };
		const FVector2f Size = FVector2f(AllottedGeometry.GetLocalSize());

		// panel
		C.Box(0, 0, Size.X, Size.Y, FLinearColor(0.008f, 0.012f, 0.025f, 1.0f));
		C.Box(0, 0, Size.X, 3, FLinearColor(1.0f, 0.75f, 0.2f, 1.0f));
		C.Text(TEXT("PREVIEW"), 14, 10, 12, FLinearColor(0.6f, 0.65f, 0.75f), 0.0f, true);

		switch (Data.Mode)
		{
		case EBRPreviewMode::Character:   DrawCharacter(C, Size); break;
		case EBRPreviewMode::Crosshair:   DrawCrosshair(C, Size); break;
		case EBRPreviewMode::Hud:         DrawHud(C, Size); break;
		case EBRPreviewMode::FieldOfView: DrawFieldOfView(C, Size); break;
		case EBRPreviewMode::Audio:       DrawAudio(C, Size); break;
		case EBRPreviewMode::Video:       DrawVideo(C, Size); break;
		case EBRPreviewMode::Card:        DrawCard(C, Size); break;
		default: break;
		}
		return LayerId + 3;
	}

private:

	/** A blocky figure: head and legs in the accent colour, torso and arms in the team colour */
	static void DrawFigure(const FBRCanvas& C, float CX, float Top, float Scale, const FLinearColor& Team, const FLinearColor& Accent)
	{
		const float S = Scale;
		const FLinearColor Outline(0.0f, 0.0f, 0.0f, 0.5f);
		auto Part = [&](float X, float Y, float W, float H, const FLinearColor& Col)
		{
			C.Box(CX + X * S - 2, Top + Y * S - 2, W * S + 4, H * S + 4, Outline);
			C.Box(CX + X * S, Top + Y * S, W * S, H * S, Col);
		};
		Part(-12, 0, 24, 24, Accent);          // head
		Part(-20, 28, 40, 52, Team);           // torso
		Part(-32, 30, 10, 46, Team);           // left arm
		Part(22, 30, 10, 46, Team);            // right arm
		Part(-18, 84, 16, 56, Accent);         // left leg
		Part(2, 84, 16, 56, Accent);           // right leg
	}

	void DrawCharacter(const FBRCanvas& C, const FVector2f& Size) const
	{
		const float Top = 80.0f;
		const float Scale = 1.6f;
		const float Left = Size.X * 0.3f;
		const float Right = Size.X * 0.7f;

		C.Text(Data.PlayerName, Size.X * 0.5f, 40, 20, FLinearColor::White, 0.5f, true);
		DrawFigure(C, Left, Top, Scale, BRTeam::GetColor(BRTeam::Red), Data.Accent);
		DrawFigure(C, Right, Top, Scale, BRTeam::GetColor(BRTeam::Blue), Data.Accent);
		C.Text(TEXT("On Red"), Left, Top + 150 * Scale, 14, BRTeam::GetColor(BRTeam::Red), 0.5f, true);
		C.Text(TEXT("On Blue"), Right, Top + 150 * Scale, 14, BRTeam::GetColor(BRTeam::Blue), 0.5f, true);
	}

	/** A simple arena backdrop: sky, far wall, floor */
	static void DrawScene(const FBRCanvas& C, float X, float Y, float W, float H)
	{
		C.Box(X, Y, W, H * 0.45f, FLinearColor(0.06f, 0.12f, 0.25f));
		C.Box(X, Y + H * 0.45f, W, H * 0.15f, FLinearColor(0.05f, 0.05f, 0.07f));
		C.Box(X, Y + H * 0.6f, W, H * 0.4f, FLinearColor(0.02f, 0.022f, 0.026f));
		// a goal ring in the distance
		C.Box(X + W * 0.62f, Y + H * 0.33f, W * 0.08f, H * 0.2f, FLinearColor(0.15f, 0.4f, 1.0f, 0.8f));
	}

	static void DrawCrosshairAt(const FBRCanvas& C, const FBRCrosshairSettings& Settings, FVector2f Mid, float Scale)
	{
		TArray<BRCrosshair::FSegment> Segments;
		BRCrosshair::Build(Settings, Scale, Segments);
		const FLinearColor Color = BRCrosshair::GetColor(Settings);
		const FLinearColor Outline(0.0f, 0.0f, 0.0f, Color.A * 0.5f);
		for (const BRCrosshair::FSegment& Seg : Segments)
		{
			C.Line(Mid + FVector2f(Seg.A), Mid + FVector2f(Seg.B), Outline, Seg.Thickness + 2.0f);
		}
		for (const BRCrosshair::FSegment& Seg : Segments)
		{
			FSlateDrawElement::MakeLines(C.Out, C.Layer + 2, C.Geo.ToPaintGeometry(), TArray<FVector2f>{ Mid + FVector2f(Seg.A), Mid + FVector2f(Seg.B) },
				ESlateDrawEffect::None, Color, true, Seg.Thickness);
		}
	}

	void DrawCrosshair(const FBRCanvas& C, const FVector2f& Size) const
	{
		DrawScene(C, 14, 36, Size.X - 28, Size.Y - 90);
		DrawCrosshairAt(C, Data.Crosshair, FVector2f(Size.X * 0.5f, 36 + (Size.Y - 90) * 0.5f), 2.0f);
		C.Text(TEXT("Shown at double size"), Size.X * 0.5f, Size.Y - 40, 14, FLinearColor(0.6f, 0.65f, 0.75f), 0.5f);
	}

	void DrawHud(const FBRCanvas& C, const FVector2f& Size) const
	{
		// a 16:9 "screen" with a sketch of the match HUD (ABRHUD draws the real one)
		const float W = Size.X - 28;
		const float H = W * 9.0f / 16.0f;
		const float X0 = 14, Y0 = 50;
		DrawScene(C, X0, Y0, W, H);

		const float Mock = H / 1080.0f;
		const float S = Mock * 1.6f * FMath::Clamp(Data.Hud.Scale, 0.5f, 2.0f);
		const float A = FMath::Clamp(Data.Hud.Opacity, 0.1f, 1.0f);
		auto Fade = [A](FLinearColor Col) { Col.A *= A; return Col; };
		auto Px = [S](float V) { return FMath::Max(5, FMath::RoundToInt(V * S)); };
		const FLinearColor Blue = BRTeam::GetColor(BRTeam::Blue);
		const FLinearColor Red = BRTeam::GetColor(BRTeam::Red);
		const FLinearColor Gold(1.0f, 0.56f, 0.1f);
		const FLinearColor Panel(0.006f, 0.011f, 0.022f, 0.8f);
		const float CX = X0 + W * 0.5f;

		// score bar: two wings and the ball emblem
		C.Box(CX - 30 * S - 150 * S, Y0 + 8 * S, 150 * S, 34 * S, Fade(Panel));
		C.Box(CX - 30 * S - 150 * S, Y0 + 8 * S, 150 * S, 2 * S, Fade(Blue));
		C.Box(CX + 30 * S, Y0 + 8 * S, 150 * S, 34 * S, Fade(Panel));
		C.Box(CX + 30 * S, Y0 + 8 * S, 150 * S, 2 * S, Fade(Red));
		C.Text(TEXT("5"), CX - 42 * S, Y0 + 10 * S, Px(26), Fade(FLinearColor::White), 1.0f, true);
		C.Text(TEXT("3"), CX + 42 * S, Y0 + 10 * S, Px(26), Fade(FLinearColor::White), 0.0f, true);
		C.Box(CX - 14 * S, Y0 + 11 * S, 28 * S, 28 * S, Fade(Panel));
		C.Box(CX - 5 * S, Y0 + 20 * S, 10 * S, 10 * S, Fade(Gold));

		// ball marker in the world
		const FVector2f Ball(X0 + W * 0.66f, Y0 + H * 0.42f);
		for (int32 i = 0; i < 4; ++i)
		{
			const float A0 = i * PI * 0.5f + 0.25f;
			const float A1 = A0 + PI * 0.5f - 0.5f;
			C.Line(Ball + FVector2f(FMath::Sin(A0), -FMath::Cos(A0)) * 14 * S, Ball + FVector2f(FMath::Sin(A1), -FMath::Cos(A1)) * 14 * S, Fade(Gold), 2.0f);
		}
		C.Box(Ball.X - 3 * S, Ball.Y - 3 * S, 6 * S, 6 * S, Fade(Gold));
		if (Data.Hud.bShowBallStatus)
		{
			C.Text(TEXT("LOOSE BALL"), Ball.X, Ball.Y + 20 * S, Px(11), Fade(Gold), 0.5f, true);
			C.Text(TEXT("24 m"), Ball.X, Ball.Y + 34 * S, Px(10), Fade(FLinearColor::White), 0.5f);
		}

		// off-screen arrow on the left edge (enemy carrier)
		C.Box(X0 + 14 * S, Y0 + H * 0.5f - 8 * S, 16 * S, 16 * S, Fade(Panel));
		C.Line(FVector2f(X0 + 12 * S, Y0 + H * 0.5f), FVector2f(X0 + 4 * S, Y0 + H * 0.5f), Fade(Red), 3.0f);

		// kill feed
		if (Data.Hud.bShowKillFeed)
		{
			C.Text(TEXT("Kai  [BEAM]  Vex"), X0 + W - 10 * S, Y0 + 10 * S, Px(10), Fade(FLinearColor(0.85f, 0.88f, 0.94f)), 1.0f);
			C.Text(TEXT("Rho  [RUN-IN +7]"), X0 + W - 10 * S, Y0 + 26 * S, Px(10), Fade(Gold), 1.0f);
		}

		// player panel and weapon panel
		const float PanelW = 130 * S, PanelH = 34 * S;
		C.Box(X0 + 10 * S, Y0 + H - 10 * S - PanelH, PanelW, PanelH, Fade(Panel));
		C.Box(X0 + 10 * S, Y0 + H - 10 * S - PanelH, 2 * S, PanelH, Fade(Blue));
		C.Text(Data.Hud.bShowTeamLine ? TEXT("YOU  [BLUE]") : TEXT("YOU"), X0 + 18 * S, Y0 + H - 10 * S - PanelH + 3 * S, Px(9), Fade(FLinearColor::White), 0.0f, true);
		C.Box(X0 + 18 * S, Y0 + H - 18 * S, 90 * S, 4 * S, Fade(FLinearColor(0.55f, 0.95f, 1.0f)));
		if (Data.Hud.bShowMutators)
		{
			C.Text(TEXT("LOWGRAVITY  INSTAGIB"), X0 + 10 * S, Y0 + H - 22 * S - PanelH, Px(8), Fade(FLinearColor(0.55f, 0.62f, 0.72f)), 0.0f, true);
		}
		C.Box(X0 + W - 10 * S - 115 * S, Y0 + H - 10 * S - PanelH, 115 * S, PanelH, Fade(Panel));
		C.Text(TEXT("BEAM RIFLE"), X0 + W - 16 * S, Y0 + H - 10 * S - PanelH + 3 * S, Px(10), Fade(FLinearColor::White), 1.0f, true);

		DrawCrosshairAt(C, Data.Crosshair, FVector2f(X0 + W * 0.5f, Y0 + H * 0.5f), Mock * 3.0f);
		C.Text(TEXT("Sketch of the match HUD"), Size.X * 0.5f, Y0 + H + 14, 14, FLinearColor(0.6f, 0.65f, 0.75f), 0.5f);
	}

	void DrawFieldOfView(const FBRCanvas& C, const FVector2f& Size) const
	{
		// seen from above: you at the bottom, the wedge is what fits on screen
		const FVector2f Eye(Size.X * 0.5f, Size.Y - 70.0f);
		// as tall as the panel allows, but never wider than it (the side players sit at 0.8 of the reach)
		const float Reach = FMath::Min(Size.Y - 170.0f, (Size.X * 0.5f - 24.0f) / 0.85f);
		const float Half = FMath::DegreesToRadians(FMath::Clamp(Data.FieldOfView, 70.0f, 120.0f) * 0.5f);
		const FLinearColor Edge(1.0f, 0.75f, 0.2f);

		const FVector2f LeftDir(-FMath::Sin(Half), -FMath::Cos(Half));
		const FVector2f RightDir(FMath::Sin(Half), -FMath::Cos(Half));

		// filled-looking wedge from many faint lines
		const int32 Steps = 40;
		for (int32 i = 0; i <= Steps; ++i)
		{
			const float Ang = -Half + 2.0f * Half * i / Steps;
			C.Line(Eye, Eye + FVector2f(FMath::Sin(Ang), -FMath::Cos(Ang)) * Reach, FLinearColor(1.0f, 0.75f, 0.2f, 0.12f), 4.0f);
		}
		C.Line(Eye, Eye + LeftDir * Reach, Edge, 2.0f);
		C.Line(Eye, Eye + RightDir * Reach, Edge, 2.0f);

		// some players standing around: inside the wedge you'd see them
		const TArray<FVector2f> Others = { { -0.55f, -0.55f }, { 0.1f, -0.8f }, { 0.5f, -0.45f }, { -0.15f, -0.35f }, { 0.75f, -0.15f }, { -0.8f, -0.2f } };
		for (const FVector2f& O : Others)
		{
			const FVector2f P = Eye + O * Reach;
			const float Angle = FMath::Abs(FMath::Atan2(O.X, -O.Y));
			const bool bSeen = Angle <= Half;
			C.Box(P.X - 6, P.Y - 6, 12, 12, bSeen ? BRTeam::GetColor(BRTeam::Blue) : FLinearColor(0.08f, 0.08f, 0.1f));
		}
		C.Box(Eye.X - 8, Eye.Y - 8, 16, 16, BRTeam::GetColor(BRTeam::Red));

		C.Text(FString::Printf(TEXT("%d° field of view"), FMath::RoundToInt(Data.FieldOfView)), Size.X * 0.5f, 36, 20, FLinearColor::White, 0.5f, true);
		C.Text(TEXT("Wider sees more, but things look smaller"), Size.X * 0.5f, Size.Y - 44, 14, FLinearColor(0.6f, 0.65f, 0.75f), 0.5f);
		C.Text(FString::Printf(TEXT("Mouse speed x%.2f%s"), Data.Sensitivity, TEXT("")), Size.X * 0.5f, 70, 14, FLinearColor(0.8f, 0.8f, 0.85f), 0.5f);
	}

	void DrawAudio(const FBRCanvas& C, const FVector2f& Size) const
	{
		const TArray<TPair<FString, float>> Bars = {
			{ TEXT("Master"), Data.MasterVolume },
			{ TEXT("Effects"), Data.EffectsVolume },
			{ TEXT("Music"), Data.MusicVolume },
		};
		const float BarW = 60.0f;
		const float MaxH = Size.Y - 150.0f;
		const float Base = Size.Y - 70.0f;
		for (int32 i = 0; i < Bars.Num(); ++i)
		{
			const float CX = Size.X * (0.25f + 0.25f * i);
			// effects and music are scaled by master, like they will be in game
			const float Value = FMath::Clamp(Bars[i].Value, 0.0f, 1.0f);
			const float Heard = i == 0 ? Value : Value * FMath::Clamp(Data.MasterVolume, 0.0f, 1.0f);
			C.Box(CX - BarW * 0.5f, Base - MaxH, BarW, MaxH, FLinearColor(0.03f, 0.035f, 0.05f));
			C.Box(CX - BarW * 0.5f, Base - MaxH * Heard, BarW, MaxH * Heard, i == 0 ? FLinearColor(1.0f, 0.75f, 0.2f) : FLinearColor(0.2f, 0.6f, 1.0f));
			C.Text(Bars[i].Key, CX, Base + 8, 16, FLinearColor::White, 0.5f, true);
			C.Text(FString::Printf(TEXT("%d%%"), FMath::RoundToInt(Value * 100.0f)), CX, Base - MaxH - 26, 14, FLinearColor(0.8f, 0.8f, 0.85f), 0.5f);
		}
		C.Text(TEXT("Bars show how loud each will actually play"), Size.X * 0.5f, 36, 14, FLinearColor(0.6f, 0.65f, 0.75f), 0.5f);
	}

	void DrawVideo(const FBRCanvas& C, const FVector2f& Size) const
	{
		// a monitor with the chosen shape
		const float Aspect = Data.Resolution.Y > 0 ? float(Data.Resolution.X) / Data.Resolution.Y : 16.0f / 9.0f;
		float W = Size.X - 80.0f;
		float H = W / Aspect;
		if (H > Size.Y - 170.0f)
		{
			H = Size.Y - 170.0f;
			W = H * Aspect;
		}
		const float X = (Size.X - W) * 0.5f;
		const float Y = 50.0f;
		C.Box(X - 8, Y - 8, W + 16, H + 16, FLinearColor(0.02f, 0.02f, 0.03f));
		DrawScene(C, X, Y, W, H);
		C.Box(Size.X * 0.5f - 30, Y + H + 8, 60, 20, FLinearColor(0.02f, 0.02f, 0.03f));

		C.Text(FString::Printf(TEXT("%d x %d"), Data.Resolution.X, Data.Resolution.Y), Size.X * 0.5f, Y + H + 40, 20, FLinearColor::White, 0.5f, true);
		C.Text(Data.VideoLine1, Size.X * 0.5f, Y + H + 68, 15, FLinearColor(0.8f, 0.8f, 0.85f), 0.5f);
		C.Text(Data.VideoLine2, Size.X * 0.5f, Y + H + 90, 15, FLinearColor(0.8f, 0.8f, 0.85f), 0.5f);
	}

	void DrawCard(const FBRCanvas& C, const FVector2f& Size) const
	{
		C.Text(Data.CardTitle, 24, 40, 22, FLinearColor::White, 0.0f, true);
		float Y = 80.0f;
		for (const FString& Line : Data.CardLines)
		{
			if (Line.IsEmpty())
			{
				Y += 10.0f;
				continue;
			}
			const bool bHeading = Line.StartsWith(TEXT("#"));
			if (bHeading)
			{
				C.Text(Line.Mid(1), 24, Y, 16, FLinearColor(1.0f, 0.75f, 0.2f), 0.0f, true);
				Y += 26.0f;
				continue;
			}

			// wrap long lines at spaces so they stay inside the card; continuation lines are indented
			const FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle("Regular", 15);
			const float MaxWidth = Size.X - 48.0f;
			FString Rest = Line;
			float Indent = 0.0f;
			while (!Rest.IsEmpty())
			{
				FString Piece = Rest;
				while (C.Measure(Piece, Font).X > MaxWidth - Indent)
				{
					int32 Space = INDEX_NONE;
					if (!Piece.FindLastChar(TEXT(' '), Space) || Space <= 0)
					{
						break;
					}
					Piece.LeftInline(Space);
				}
				C.Text(Piece, 24 + Indent, Y, 15, FLinearColor(0.85f, 0.87f, 0.92f));
				Y += 23.0f;
				Rest = Rest.Mid(Piece.Len()).TrimStart();
				Indent = 16.0f;
			}
		}
	}
};

TSharedRef<SWidget> UBRPreviewWidget::RebuildWidget()
{
	// clip so the drawings (field-of-view fan, crosshair sparks) stay inside the panel
	Preview = SNew(SBRPreview).Clipping(EWidgetClipping::ClipToBounds);
	Preview->Data = Data;
	return Preview.ToSharedRef();
}

void UBRPreviewWidget::SetData(const FBRPreviewData& InData)
{
	Data = InData;
	if (Preview)
	{
		Preview->Data = Data;
		Preview->Invalidate(EInvalidateWidgetReason::Paint);
	}
}

void UBRPreviewWidget::ReleaseSlateResources(bool bReleaseChildren)
{
	Super::ReleaseSlateResources(bReleaseChildren);
	Preview.Reset();
}
