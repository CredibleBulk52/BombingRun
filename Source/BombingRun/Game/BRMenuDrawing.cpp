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
		// a 16:9 "screen"
		const float W = Size.X - 28;
		const float H = W * 9.0f / 16.0f;
		const float X0 = 14, Y0 = 50;
		DrawScene(C, X0, Y0, W, H);

		const float Mock = H / 1080.0f;                       // screen pixels to preview pixels
		// text drawn 1.8x bigger than true scale so it can be read in the small preview
		const float S = Mock * 1.8f * FMath::Clamp(Data.Hud.Scale, 0.5f, 2.0f);
		const float A = FMath::Clamp(Data.Hud.Opacity, 0.1f, 1.0f);
		auto Fade = [A](FLinearColor Col) { Col.A *= A; return Col; };
		auto Px = [S](float V) { return FMath::Max(5, FMath::RoundToInt(V * S)); };
		const FLinearColor Grey(0.85f, 0.85f, 0.85f);
		const float Margin = 20.0f * Mock;

		const FString Score = TEXT("RED  3   :   5  BLUE");
		switch (Data.Hud.Layout)
		{
		case EBRHudLayout::Classic:
			C.Text(Score, X0 + W * 0.5f, Y0 + 20 * S, Px(48), Fade(FLinearColor::White), 0.5f, true);
			C.Text(TEXT("First to 15"), X0 + W * 0.5f, Y0 + 75 * S, Px(28), Fade(Grey), 0.5f);
			break;
		case EBRHudLayout::Corners:
			C.Text(Score, X0 + W - Margin, Y0 + Margin, Px(36), Fade(FLinearColor::White), 1.0f, true);
			C.Text(TEXT("First to 15"), X0 + W - Margin, Y0 + Margin + 45 * S, Px(24), Fade(Grey), 1.0f);
			break;
		case EBRHudLayout::Minimal:
			C.Text(Score, X0 + W * 0.5f, Y0 + 12 * S, Px(32), Fade(FLinearColor::White), 0.5f, true);
			break;
		}

		if (Data.Hud.Layout != EBRHudLayout::Minimal)
		{
			TArray<TPair<FString, FLinearColor>> Lines;
			if (Data.Hud.bShowTeamLine)
			{
				Lines.Add({ TEXT("You are on Red"), BRTeam::GetColor(BRTeam::Red) });
			}
			if (Data.Hud.bShowMutators)
			{
				Lines.Add({ TEXT("Mutators: LowGravity, Instagib"), Grey });
			}
			const float LineH = 34.0f * S;
			float Y = Data.Hud.Layout == EBRHudLayout::Classic ? Y0 + 120.0f * S : Y0 + H - Margin - LineH * Lines.Num() - 60.0f * Mock;
			for (const auto& Line : Lines)
			{
				C.Text(Line.Key, X0 + Margin, Y, Px(26), Fade(Line.Value), 0.0f);
				Y += LineH;
			}
		}

		if (Data.Hud.bShowBallStatus)
		{
			C.Text(TEXT("Ball is loose!"), X0 + W * 0.5f, Y0 + H - 140 * Mock, Px(32), Fade(FLinearColor(1.0f, 0.85f, 0.3f)), 0.5f);
		}

		DrawCrosshairAt(C, Data.Crosshair, FVector2f(X0 + W * 0.5f, Y0 + H * 0.5f), Mock * 3.0f);
		C.Text(TEXT("Your crosshair and HUD in a match"), Size.X * 0.5f, Y0 + H + 14, 14, FLinearColor(0.6f, 0.65f, 0.75f), 0.5f);
	}

	void DrawFieldOfView(const FBRCanvas& C, const FVector2f& Size) const
	{
		// seen from above: you at the bottom, the wedge is what fits on screen
		const FVector2f Eye(Size.X * 0.5f, Size.Y - 70.0f);
		const float Reach = Size.Y - 170.0f;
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
			C.Text(bHeading ? Line.Mid(1) : Line, 24, Y, bHeading ? 16 : 15,
				bHeading ? FLinearColor(1.0f, 0.75f, 0.2f) : FLinearColor(0.85f, 0.87f, 0.92f), 0.0f, bHeading);
			Y += bHeading ? 26.0f : 23.0f;
		}
	}
};

TSharedRef<SWidget> UBRPreviewWidget::RebuildWidget()
{
	Preview = SNew(SBRPreview);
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
