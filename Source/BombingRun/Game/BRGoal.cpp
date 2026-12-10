#include "BRGoal.h"
#include "BRBall.h"
#include "BRCharacter.h"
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
	ScoringZone->InitSphereRadius(140.0f);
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

	Label = CreateDefaultSubobject<UTextRenderComponent>(TEXT("Label"));
	Label->SetupAttachment(ScoringZone);
	Label->SetRelativeLocation(FVector(0.0f, 0.0f, 200.0f));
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
}

void ABRGoal::BeginPlay()
{
	Super::BeginPlay();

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
