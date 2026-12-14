// The in-match HUD, drawn with the canvas every frame:
//   score bar (top centre), ball / goal markers with off-screen arrows, kill feed (top right),
//   player panel (bottom left), weapon panel (bottom right), announcements, and the Tab scoreboard.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "BRHUD.generated.h"

class ABRBall;
class ABRCharacter;
class ABRGameState;
class ABRPlayerState;
class UTexture2D;
class UFont;

UCLASS()
class BOMBINGRUN_API ABRHUD : public AHUD
{
	GENERATED_BODY()

public:

	ABRHUD();

	virtual void BeginPlay() override;
	virtual void DrawHUD() override;

	/** Scoreboard buttons */
	virtual void NotifyHitBoxClick(FName BoxName) override;

protected:

	/** Soft round glow (white, alpha fades to the edge), made at startup */
	UPROPERTY(Transient)
	TObjectPtr<UTexture2D> GlowTexture;

	/** Runtime-cached font: canvas text needs one alongside the Slate font info */
	UPROPERTY(Transient)
	TObjectPtr<UFont> RuntimeFont;

	/** Plain white, for filled shapes */
	UPROPERTY(Transient)
	TObjectPtr<UTexture2D> WhiteTexture;

	// ---- per-frame state, set at the top of DrawHUD

	/** Screen height / 1080 times the player's HUD size setting */
	float S = 1.0f;

	/** Multiplies every colour's alpha (the player's HUD opacity; 1 for the scoreboard) */
	float Opacity = 1.0f;

	/** Real time, for animation */
	float Time = 0.0f;

	/** Server time, for feed / announcement / countdown ages */
	float ServerNow = 0.0f;

	/** Text plates under world markers (HUD setting "ball marker labels") */
	bool bMarkerLabels = true;

	FVector CamLoc = FVector::ZeroVector;
	FRotator CamRot = FRotator::ZeroRotator;

	/** Scores last frame and when they last changed, for the score flash */
	int32 LastScores[2] = { -1, -1 };
	float ScoreFlashTime[2] = { -100.0f, -100.0f };

	/** Compass pulse phases (they speed up as you get closer, so the phase is carried frame to frame) */
	float CompassPhase[2] = { 0.0f, 0.0f };
	float LastDrawTime = 0.0f;
	float DeltaTime = 0.0f;

	/** Beam recharge, to flash the ring the moment it is ready */
	float LastBeamFrac = 1.0f;
	float BeamReadyTime = -100.0f;

	// ---- drawing kit (screen pixels)

	FLinearColor Fade(FLinearColor C, float Mul = 1.0f) const { C.A *= Mul * Opacity; return C; }

	void Tri(const FVector2D& A, const FVector2D& B, const FVector2D& C, const FLinearColor& CA, const FLinearColor& CB, const FLinearColor& CC, bool bAdditive = false);
	void Quad(const FVector2D& P0, const FVector2D& P1, const FVector2D& P2, const FVector2D& P3,
		const FLinearColor& C0, const FLinearColor& C1, const FLinearColor& C2, const FLinearColor& C3, bool bAdditive = false);
	void Rect(float X, float Y, float W, float H, const FLinearColor& Color);
	/** Left-to-right gradient */
	void RectH(float X, float Y, float W, float H, const FLinearColor& Left, const FLinearColor& Right);
	/** Top-to-bottom gradient */
	void RectV(float X, float Y, float W, float H, const FLinearColor& Top, const FLinearColor& Bottom);
	/** Convex shape, filled */
	void Poly(const TArray<FVector2D>& Points, const FLinearColor& Color, bool bAdditive = false);
	/** Closed outline through the points */
	void Outline(const TArray<FVector2D>& Points, const FLinearColor& Color, float Thickness);
	void Line(const FVector2D& A, const FVector2D& B, const FLinearColor& Color, float Thickness);
	/** Arc of a ring. Angles in radians, 0 = straight up, increasing clockwise. */
	void Ring(const FVector2D& Center, float Radius, float Thickness, float A0, float A1, const FLinearColor& Color, bool bAdditive = false);
	void Disc(const FVector2D& Center, float Radius, const FLinearColor& Color);
	void Glow(const FVector2D& Center, float Radius, const FLinearColor& Color);

	/** Text; Align 0 = left/top, 0.5 = centre, 1 = right/bottom. Size is in 1080p pixels (scaled by S). Returns the drawn size. */
	FVector2D Text(const FString& Str, float X, float Y, float Size, const FLinearColor& Color,
		float AlignX = 0.0f, float AlignY = 0.0f, FName Face = TEXT("BoldCondensed"), int32 Spacing = 0);
	FVector2D MeasureText(const FString& Str, float Size, FName Face = TEXT("BoldCondensed"), int32 Spacing = 0) const;

	/** Panel with its top-left and bottom-right corners cut at an angle */
	TArray<FVector2D> CutBox(float X, float Y, float W, float H, float Cut) const;

	// ---- sections

	void DrawScoreBar(const ABRGameState* GS, uint8 MyTeam);
	void DrawTeamWing(const ABRGameState* GS, uint8 Team, bool bLeft, bool bMine);
	void DrawBallEmblem(const ABRGameState* GS, uint8 MyTeam, const FVector2D& Center);

	void DrawObjectives(const ABRGameState* GS, uint8 MyTeam, const ABRCharacter* MyPawn);
	/** Where a world point lands on screen, if it is in front of the camera and inside the HUD's safe area */
	bool ProjectToScreen(const FVector& World, FVector2D& OutScreen) const;
	/** True when nothing blocks the view from the camera to this point */
	bool HasLineOfSight(const FVector& World, const AActor* IgnoreA, const AActor* IgnoreB) const;

	/** One on-screen world marker (callers decide whether it may be shown) */
	void DrawMarker(const FVector2D& Screen, float Meters, const FLinearColor& Color, const FString& Label,
		bool bGoalStyle, float Countdown, bool bThreat, bool bBlocked, float Importance = 1.0f);

	/**
	 *  Compass notch on a ring round the crosshair, pointing at a world point. With bHotCold it
	 *  brightens and pulses faster as the point gets closer; Slot keeps each notch's pulse apart.
	 */
	void DrawCompassNotch(const FVector& World, const FLinearColor& Color, bool bHotCold, float Strength, int32 Slot);

	/** Lock reticle on the teammate a pass would go to */
	void DrawPassReticle(const ABRCharacter* MyPawn);
	void DrawCarrierRing(const ABRCharacter* MyPawn);

	/** Beam rifle: a small circle round the crosshair fills back up between shots */
	void DrawRechargeRing(const ABRCharacter* MyPawn);

	void DrawKillFeed(const ABRGameState* GS);
	void DrawPlayerPanel(const ABRGameState* GS, const ABRPlayerState* MyPS, const ABRCharacter* MyPawn, bool bShowTeam, bool bShowMutators);
	void DrawWeaponPanel(const ABRCharacter* MyPawn);
	void DrawAnnouncement(const ABRGameState* GS);
	void DrawDeathNotice(const ABRGameState* GS, const ABRPlayerState* MyPS);
	void DrawHudNote();
	void DrawScoreboard(const ABRGameState* GS, const ABRPlayerState* MyPS);
	void DrawScoreboardColumn(const ABRGameState* GS, const ABRPlayerState* MyPS, uint8 Team, float X, float Y, float W);

	/** Looking through the teleport disc: dark lens edge and a crosshair */
	void DrawDiscCamera();

	/** Draws the player's chosen crosshair in the middle of the screen */
	void DrawCrosshair(const struct FBRCrosshairSettings& Settings, float UIScale);

	// ---- colours

	static FLinearColor TeamColor(uint8 Team);
	static const FLinearColor BallGold;
	static const FLinearColor BallHot;
	static const FLinearColor Ink;
	static const FLinearColor Panel;
	static const FLinearColor Steel;
	static const FLinearColor TextMain;
	static const FLinearColor TextDim;
};
