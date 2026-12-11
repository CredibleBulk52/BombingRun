#include "BRArenaActors.h"
#include "BRBall.h"
#include "BRCharacter.h"
#include "BRWeapons.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/DamageType.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/ConstructorHelpers.h"

namespace BRGlow
{
	void Apply(UStaticMeshComponent* Mesh, const FLinearColor& Color, float Brightness)
	{
		if (!Mesh || !Mesh->GetMaterial(0))
		{
			return;
		}
		// make a fresh tinted copy of the glow material (the base is kept as-is)
		UMaterialInterface* Base = Mesh->GetMaterial(0);
		if (UMaterialInstanceDynamic* Existing = Cast<UMaterialInstanceDynamic>(Base))
		{
			Existing->SetVectorParameterValue(FName("Color"), Color * Brightness);
			return;
		}
		if (UMaterialInstanceDynamic* MID = UMaterialInstanceDynamic::Create(Base, Mesh))
		{
			MID->SetVectorParameterValue(FName("Color"), Color * Brightness);
			Mesh->SetMaterial(0, MID);
		}
	}

	static UMaterialInterface* LoadGlowMaterial()
	{
		static ConstructorHelpers::FObjectFinder<UMaterialInterface> GlowMaterial(TEXT("/Game/BombingRun/Materials/M_BRGlow.M_BRGlow"));
		return GlowMaterial.Object;
	}
}

// ---------------------------------------------------------------------------------------------
// Hazard

ABRHazardVolume::ABRHazardVolume()
{
	PrimaryActorTick.bCanEverTick = false;

	KillZone = CreateDefaultSubobject<UBoxComponent>(TEXT("KillZone"));
	KillZone->SetCollisionProfileName(FName("Trigger"));
	KillZone->SetGenerateOverlapEvents(true);
	RootComponent = KillZone;

	Surface = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Surface"));
	Surface->SetupAttachment(KillZone);
	Surface->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Surface->SetCastShadow(false);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> CubeMesh(TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (CubeMesh.Succeeded())
	{
		Surface->SetStaticMesh(CubeMesh.Object);
	}
	if (UMaterialInterface* Glow = BRGlow::LoadGlowMaterial())
	{
		Surface->SetMaterial(0, Glow);
	}
}

void ABRHazardVolume::UpdateShape()
{
	KillZone->SetBoxExtent(Size * 0.5f);
	// thin glowing sheet at the top of the zone
	Surface->SetRelativeLocation(FVector(0.0f, 0.0f, Size.Z * 0.5f - 5.0f));
	Surface->SetRelativeScale3D(FVector(Size.X / 100.0f, Size.Y / 100.0f, 0.1f));
	BRGlow::Apply(Surface, Color, 2.0f);
}

void ABRHazardVolume::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	UpdateShape();
}

void ABRHazardVolume::BeginPlay()
{
	Super::BeginPlay();
	UpdateShape();
	if (HasAuthority())
	{
		KillZone->OnComponentBeginOverlap.AddDynamic(this, &ABRHazardVolume::OnOverlap);
	}
}

void ABRHazardVolume::OnOverlap(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult)
{
	if (ABRCharacter* Character = Cast<ABRCharacter>(OtherActor))
	{
		if (!Character->IsDead())
		{
			UGameplayStatics::ApplyDamage(Character, 100000.0f, nullptr, this, UDamageType::StaticClass());
		}
	}
	else if (ABRBall* Ball = Cast<ABRBall>(OtherActor))
	{
		if (Ball->GetBallState() == EBRBallState::Loose)
		{
			Ball->ReturnHome();
		}
	}
	else if (ABRTeleportDisc* Disc = Cast<ABRTeleportDisc>(OtherActor))
	{
		// a disc that lands in a hazard is lost, so nobody can teleport into one
		Disc->Destroy();
	}
}

// ---------------------------------------------------------------------------------------------
// Jump pad

ABRJumpPad::ABRJumpPad()
{
	PrimaryActorTick.bCanEverTick = false;

	Trigger = CreateDefaultSubobject<UBoxComponent>(TEXT("Trigger"));
	Trigger->InitBoxExtent(FVector(120.0f, 120.0f, 60.0f));
	Trigger->SetCollisionProfileName(FName("Trigger"));
	Trigger->SetGenerateOverlapEvents(true);
	RootComponent = Trigger;

	// flat glowing disc on the floor (the pad's origin sits on the floor)
	Pad = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Pad"));
	Pad->SetupAttachment(Trigger);
	Pad->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Pad->SetRelativeLocation(FVector(0.0f, 0.0f, -55.0f));
	Pad->SetRelativeScale3D(FVector(2.2f, 2.2f, 0.1f));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> CylinderMesh(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	if (CylinderMesh.Succeeded())
	{
		Pad->SetStaticMesh(CylinderMesh.Object);
	}
	if (UMaterialInterface* Glow = BRGlow::LoadGlowMaterial())
	{
		Pad->SetMaterial(0, Glow);
	}
}

void ABRJumpPad::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	BRGlow::Apply(Pad, Color, 3.0f);
}

void ABRJumpPad::BeginPlay()
{
	Super::BeginPlay();
	BRGlow::Apply(Pad, Color, 3.0f);
	Trigger->OnComponentBeginOverlap.AddDynamic(this, &ABRJumpPad::OnOverlap);
}

FVector ABRJumpPad::SolveLaunch(const FVector& Start, const FVector& End, float GravityZ, float InArcHeight)
{
	const float G = FMath::Max(1.0f, -GravityZ);
	const float ApexZ = FMath::Max(Start.Z, End.Z) + InArcHeight;

	// straight up to the top of the arc, then fall onto the target
	const float UpSpeed = FMath::Sqrt(2.0f * G * (ApexZ - Start.Z));
	const float TimeUp = UpSpeed / G;
	const float TimeDown = FMath::Sqrt(2.0f * (ApexZ - End.Z) / G);

	const FVector Flat(End.X - Start.X, End.Y - Start.Y, 0.0f);
	const FVector Sideways = Flat / FMath::Max(0.05f, TimeUp + TimeDown);
	return FVector(Sideways.X, Sideways.Y, UpSpeed);
}

void ABRJumpPad::OnOverlap(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult)
{
	ACharacter* Character = Cast<ACharacter>(OtherActor);
	if (!Character || !Character->GetCharacterMovement())
	{
		return;
	}

	// the server and the player's own machine both launch, so it feels instant and stays in sync
	if (!HasAuthority() && !Character->IsLocallyControlled())
	{
		return;
	}

	const FVector Start = Character->GetActorLocation();
	const FVector End = GetActorTransform().TransformPosition(Target) + FVector(0.0f, 0.0f, Character->GetSimpleCollisionHalfHeight());
	const FVector Velocity = SolveLaunch(Start, End, Character->GetCharacterMovement()->GetGravityZ(), ArcHeight);
	Character->LaunchCharacter(Velocity, true, true);
}

// ---------------------------------------------------------------------------------------------
// Glow box

ABRGlowBox::ABRGlowBox()
{
	PrimaryActorTick.bCanEverTick = false;

	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Mesh->SetCastShadow(false);
	RootComponent = Mesh;
	static ConstructorHelpers::FObjectFinder<UStaticMesh> CubeMesh(TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (CubeMesh.Succeeded())
	{
		Mesh->SetStaticMesh(CubeMesh.Object);
	}
	if (UMaterialInterface* Glow = BRGlow::LoadGlowMaterial())
	{
		Mesh->SetMaterial(0, Glow);
	}
}

void ABRGlowBox::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	BRGlow::Apply(Mesh, Color, Brightness);
}

void ABRGlowBox::BeginPlay()
{
	Super::BeginPlay();
	BRGlow::Apply(Mesh, Color, Brightness);
}

// ---------------------------------------------------------------------------------------------
// Route tag

ABRRouteTag::ABRRouteTag()
{
	PrimaryActorTick.bCanEverTick = false;

	Zone = CreateDefaultSubobject<UBoxComponent>(TEXT("Zone"));
	Zone->SetCollisionProfileName(FName("Trigger"));
	Zone->SetGenerateOverlapEvents(true);
	Zone->SetHiddenInGame(true);
	RootComponent = Zone;
}

void ABRRouteTag::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	Zone->SetBoxExtent(Size * 0.5f);
}

void ABRRouteTag::BeginPlay()
{
	Super::BeginPlay();
	Zone->SetBoxExtent(Size * 0.5f);
	if (HasAuthority())
	{
		Zone->OnComponentBeginOverlap.AddDynamic(this, &ABRRouteTag::OnOverlap);
	}
}

void ABRRouteTag::OnOverlap(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult)
{
	if (ABRCharacter* Character = Cast<ABRCharacter>(OtherActor))
	{
		Character->NoteRoute(RouteName);
	}
}
