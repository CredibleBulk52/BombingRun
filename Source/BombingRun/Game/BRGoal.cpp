#include "BRGoal.h"
#include "BRBall.h"
#include "BRCharacter.h"
#include "BRArenaActors.h"
#include "BRGameMode.h"
#include "Components/SphereComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/ConstructorHelpers.h"

ABRGoal::ABRGoal()
{
	// the goal never moves and has no changing state, so it doesn't need to replicate
	bReplicates = false;

	ScoringZone = CreateDefaultSubobject<USphereComponent>(TEXT("ScoringZone"));
	// 134 (was 140): the ball grew from 28 to 34 cm, so the zone shrinks by the same 6 cm and a thrown ball still
	// first touches it at 168 cm from the centre, while the rim's opening for the bigger ball gets tighter
	ScoringZone->InitSphereRadius(134.0f);
	ScoringZone->SetCollisionProfileName(FName("Trigger"));
	ScoringZone->SetGenerateOverlapEvents(true);
	RootComponent = ScoringZone;

	// a flattened cylinder standing on its edge reads as a hoop/disc
	Hoop = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Hoop"));
	Hoop->SetupAttachment(ScoringZone);
	Hoop->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Hoop->SetRelativeRotation(FRotator(0.0f, 0.0f, 90.0f));
	Hoop->SetRelativeScale3D(FVector(2.8f, 2.8f, 0.05f));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> CylinderMesh(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	if (CylinderMesh.Succeeded())
	{
		Hoop->SetStaticMesh(CylinderMesh.Object);
	}

	// the rim: a circle of short solid blocks around the hoop, in the same plane as the hoop
	static ConstructorHelpers::FObjectFinder<UStaticMesh> CubeMesh(TEXT("/Engine/BasicShapes/Cube.Cube"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> GlowMaterial(TEXT("/Game/BombingRun/Materials/M_BRGlow.M_BRGlow"));
	constexpr int32 NumSegments = 20;
	constexpr float RimRadius = 185.0f;     // centre line of the rim; the hoop's opening is 140
	constexpr float RimThickness = 50.0f;   // from the inside edge to the outside edge
	constexpr float RimDepth = 40.0f;       // front to back
	const float SegmentLength = 2.0f * PI * RimRadius / NumSegments * 1.15f;  // a little overlap so there are no gaps
	for (int32 i = 0; i < NumSegments; ++i)
	{
		UStaticMeshComponent* Segment = CreateDefaultSubobject<UStaticMeshComponent>(*FString::Printf(TEXT("Rim_%d"), i));
		Segment->SetupAttachment(ScoringZone);
		Segment->SetCollisionProfileName(FName("BlockAll"));
		Segment->SetCastShadow(false);
		if (CubeMesh.Succeeded())
		{
			Segment->SetStaticMesh(CubeMesh.Object);
		}
		if (GlowMaterial.Succeeded())
		{
			Segment->SetMaterial(0, GlowMaterial.Object);
		}
		// the hoop faces along Y, so the rim circles in the X/Z plane
		const float Angle = 360.0f * i / NumSegments;
		const float Rad = FMath::DegreesToRadians(Angle);
		Segment->SetRelativeLocation(FVector(FMath::Cos(Rad) * RimRadius, 0.0f, FMath::Sin(Rad) * RimRadius));
		Segment->SetRelativeRotation(FRotator(Angle + 90.0f, 0.0f, 0.0f));  // long side along the circle
		Segment->SetRelativeScale3D(FVector(SegmentLength, RimDepth, RimThickness) / 100.0f);
		RimSegments.Add(Segment);
	}

	Label = CreateDefaultSubobject<UTextRenderComponent>(TEXT("Label"));
	Label->SetupAttachment(ScoringZone);
	Label->SetRelativeLocation(FVector(0.0f, 0.0f, 300.0f));
	Label->SetHorizontalAlignment(EHTA_Center);
	Label->SetWorldSize(60.0f);
}

void ABRGoal::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);

	Label->SetText(FText::FromString(FString::Printf(TEXT("%s GOAL"), *BRTeam::GetName(DefendingTeam).ToUpper())));
	Label->SetTextRenderColor(BRTeam::GetColor(DefendingTeam).ToFColor(true));

	// tint the hoop in the team colour (the engine's basic shape material has a "Color" parameter)
	if (UMaterialInstanceDynamic* MID = Hoop->CreateDynamicMaterialInstance(0))
	{
		MID->SetVectorParameterValue(FName("Color"), BRTeam::GetColor(DefendingTeam));
	}
	for (UStaticMeshComponent* Segment : RimSegments)
	{
		BRGlow::Apply(Segment, BRTeam::GetColor(DefendingTeam), 3.0f);
	}
}

void ABRGoal::BeginPlay()
{
	Super::BeginPlay();

	for (UStaticMeshComponent* Segment : RimSegments)
	{
		BRGlow::Apply(Segment, BRTeam::GetColor(DefendingTeam), 3.0f);
	}

	// scoring is decided by the server only
	if (HasAuthority())
	{
		ScoringZone->OnComponentBeginOverlap.AddDynamic(this, &ABRGoal::OnZoneOverlap);
	}
}

void ABRGoal::OnZoneOverlap(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult)
{
	ABRGameMode* GM = GetWorld()->GetAuthGameMode<ABRGameMode>();
	if (!GM)
	{
		return;
	}

	// run-in: an attacker carrying the ball enters the goal
	if (ABRCharacter* Character = Cast<ABRCharacter>(OtherActor))
	{
		if (Character->GetCarriedBall() && Character->GetTeam() != DefendingTeam && !Character->IsDead())
		{
			GM->ScoreRunIn(Character, this);
		}
		return;
	}

	// throw-in: an attacker's thrown ball passes through
	if (ABRBall* Ball = Cast<ABRBall>(OtherActor))
	{
		if (Ball->GetBallState() == EBRBallState::Loose && Ball->IsThrownInFlight() && Ball->GetLastThrowerTeam() != DefendingTeam)
		{
			GM->ScoreThrowIn(Ball, this);
		}
	}
}
