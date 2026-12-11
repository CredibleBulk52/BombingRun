// Crosshair shapes as plain line segments, so the in-game HUD and the menu preview draw exactly the same thing.

#pragma once

#include "CoreMinimal.h"
#include "BRSettingsSave.h"

namespace BRCrosshair
{
	struct FSegment
	{
		FVector2D A;
		FVector2D B;
		float Thickness;
	};

	/** Segments around (0,0). Scale is the UI scale (screen height / 1080). */
	inline void Build(const FBRCrosshairSettings& Settings, float Scale, TArray<FSegment>& Out)
	{
		Out.Reset();

		const float S = FMath::Max(0.1f, Settings.Size) * Scale;
		const float T = FMath::Max(1.0f, Settings.Thickness * Scale);
		const float Gap = FMath::Max(0.0f, Settings.Gap) * S;
		const float Arm = 10.0f * S;
		const float DotHalf = FMath::Max(1.0f, Settings.Thickness * Scale * 0.75f);

		auto AddDot = [&Out, DotHalf]()
		{
			// a short thick line makes a square dot
			Out.Add({ FVector2D(-DotHalf, 0.0f), FVector2D(DotHalf, 0.0f), DotHalf * 2.0f });
		};

		auto AddCross = [&Out, Gap, Arm, T]()
		{
			Out.Add({ FVector2D(-Gap - Arm, 0.0f), FVector2D(-Gap, 0.0f), T });
			Out.Add({ FVector2D(Gap, 0.0f), FVector2D(Gap + Arm, 0.0f), T });
			Out.Add({ FVector2D(0.0f, -Gap - Arm), FVector2D(0.0f, -Gap), T });
			Out.Add({ FVector2D(0.0f, Gap), FVector2D(0.0f, Gap + Arm), T });
		};

		auto AddCircle = [&Out, S, T]()
		{
			const float Radius = 11.0f * S;
			const int32 Segments = 32;
			for (int32 i = 0; i < Segments; ++i)
			{
				const float A0 = 2.0f * PI * i / Segments;
				const float A1 = 2.0f * PI * (i + 1) / Segments;
				Out.Add({ FVector2D(FMath::Cos(A0), FMath::Sin(A0)) * Radius, FVector2D(FMath::Cos(A1), FMath::Sin(A1)) * Radius, T });
			}
		};

		switch (Settings.Style)
		{
		case EBRCrosshairStyle::Cross:
			AddCross();
			break;
		case EBRCrosshairStyle::CrossDot:
			AddCross();
			AddDot();
			break;
		case EBRCrosshairStyle::Dot:
			AddDot();
			break;
		case EBRCrosshairStyle::Circle:
			AddCircle();
			break;
		case EBRCrosshairStyle::CircleDot:
			AddCircle();
			AddDot();
			break;
		case EBRCrosshairStyle::Chevron:
		{
			const float W = 8.0f * S;
			Out.Add({ FVector2D(-W, Gap + W), FVector2D(0.0f, Gap), T });
			Out.Add({ FVector2D(0.0f, Gap), FVector2D(W, Gap + W), T });
			break;
		}
		}
	}

	inline FLinearColor GetColor(const FBRCrosshairSettings& Settings)
	{
		FLinearColor Color = BRPalette::GetColor(Settings.ColorIndex);
		Color.A = FMath::Clamp(Settings.Opacity, 0.05f, 1.0f);
		return Color;
	}

	inline TArray<FText> GetStyleNames()
	{
		return {
			NSLOCTEXT("BRCrosshair", "Cross", "Cross"),
			NSLOCTEXT("BRCrosshair", "CrossDot", "Cross + dot"),
			NSLOCTEXT("BRCrosshair", "Dot", "Dot"),
			NSLOCTEXT("BRCrosshair", "Circle", "Circle"),
			NSLOCTEXT("BRCrosshair", "CircleDot", "Circle + dot"),
			NSLOCTEXT("BRCrosshair", "Chevron", "Chevron"),
		};
	}
}
