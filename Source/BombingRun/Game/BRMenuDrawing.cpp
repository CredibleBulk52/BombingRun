#include "BRMenuDrawing.h"
#include "BRCrosshair.h"
#include "Rendering/DrawElements.h"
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
// Crosshair preview

class SBRCrosshairPreview : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SBRCrosshairPreview) {}
	SLATE_END_ARGS()

	FBRCrosshairSettings Settings;

	void Construct(const FArguments& InArgs) {}

	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(160.0f, 160.0f); }

	virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& AllottedGeometry, const FSlateRect& MyCullingRect,
		FSlateWindowElementList& OutDrawElements, int32 LayerId, const FWidgetStyle& InWidgetStyle, bool bParentEnabled) const override
	{
		const FVector2f Size = FVector2f(AllottedGeometry.GetLocalSize());
		const FVector2f Mid = Size * 0.5f;

		// a grey-blue square like a sky/wall behind the crosshair
		FSlateDrawElement::MakeBox(OutDrawElements, LayerId, AllottedGeometry.ToPaintGeometry(),
			FCoreStyle::Get().GetBrush("WhiteBrush"), ESlateDrawEffect::None, FLinearColor(0.18f, 0.22f, 0.3f, 1.0f));

		// draw at 2x so the details are easy to see
		TArray<BRCrosshair::FSegment> Segments;
		BRCrosshair::Build(Settings, 2.0f, Segments);
		const FLinearColor Color = BRCrosshair::GetColor(Settings);
		const FLinearColor Outline(0.0f, 0.0f, 0.0f, Color.A * 0.5f);

		for (int32 Pass = 0; Pass < 2; ++Pass)
		{
			for (const BRCrosshair::FSegment& Seg : Segments)
			{
				const TArray<FVector2f> Line = { Mid + FVector2f(Seg.A), Mid + FVector2f(Seg.B) };
				FSlateDrawElement::MakeLines(OutDrawElements, LayerId + 1 + Pass, AllottedGeometry.ToPaintGeometry(), Line,
					ESlateDrawEffect::None, Pass == 0 ? Outline : Color, false, Seg.Thickness + (Pass == 0 ? 2.0f : 0.0f));
			}
		}
		return LayerId + 2;
	}
};

TSharedRef<SWidget> UBRCrosshairPreviewWidget::RebuildWidget()
{
	Preview = SNew(SBRCrosshairPreview);
	Preview->Settings = Settings;
	return Preview.ToSharedRef();
}

void UBRCrosshairPreviewWidget::SetSettings(const FBRCrosshairSettings& InSettings)
{
	Settings = InSettings;
	if (Preview)
	{
		Preview->Settings = Settings;
		Preview->Invalidate(EInvalidateWidgetReason::Paint);
	}
}

void UBRCrosshairPreviewWidget::ReleaseSlateResources(bool bReleaseChildren)
{
	Super::ReleaseSlateResources(bReleaseChildren);
	Preview.Reset();
}
