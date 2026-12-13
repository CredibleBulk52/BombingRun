#include "BRBall.h"
#include "BRCharacter.h"
#include "BRGameMode.h"
#include "Components/SphereComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "GameFramework/ProjectileMovementComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "TimerManager.h"
#include "Engine/DamageEvents.h"
#include "UObject/ConstructorHelpers.h"
#include "Net/UnrealNetwork.h"
#include "FXSystemComponent.h"
#include "FXSystemAsset.h"

ABRBall::ABRBall()
{
	SetCanBeDamaged(true);

	bReplicates = true;
	SetReplicatingMovement(true);
	bAlwaysRelevant = true;

	// collision: bounce off the world, overlap players (to be picked up) and triggers (goals)
	Collision = CreateDefaultSubobject<USphereComponent>(TEXT("Collision"));
	Collision->InitSphereRadius(28.0f);
	Collision->SetCollisionObjectType(ECC_WorldDynamic);
	Collision->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	Collision->SetCollisionResponseToAllChannels(ECR_Block);
	Collision->SetCollisionResponseToChannel(ECC_Pawn, ECR_Overlap);
	Collision->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	Collision->SetCollisionResponseToChannel(ECC_GameTraceChannel1, ECR_Ignore); // projectiles pass through
	Collision->SetGenerateOverlapEvents(true);
	Collision->CanCharacterStepUpOn = ECB_No;
	RootComponent = Collision;

	// look: an engine sphere scaled to fit the collision
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	Mesh->SetupAttachment(Collision);
	Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Mesh->SetRelativeScale3D(FVector(0.56f));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> SphereMesh(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	if (SphereMesh.Succeeded())
	{
		Mesh->SetStaticMesh(SphereMesh.Object);
	}

	Glow = CreateDefaultSubobject<UPointLightComponent>(TEXT("Glow"));
	Glow->SetupAttachment(Collision);
	Glow->SetIntensity(3000.0f);
	Glow->SetAttenuationRadius(400.0f);
	Glow->SetLightColor(FLinearColor(1.0f, 0.85f, 0.3f));
	Glow->SetCastShadows(false);

	// flight
	Movement = CreateDefaultSubobject<UProjectileMovementComponent>(TEXT("Movement"));
	Movement->SetUpdatedComponent(Collision);
	Movement->bShouldBounce = true;
	Movement->Bounciness = 0.45f;
	Movement->Friction = 0.3f;
	Movement->BounceVelocityStopSimulatingThreshold = 60.0f;
	Movement->InitialSpeed = 0.0f;
	Movement->MaxSpeed = 5000.0f;
	Movement->ProjectileGravityScale = 1.0f;
	Movement->bAutoActivate = false;
}

void ABRBall::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);

	DOREPLIFETIME(ABRBall, BallState);
	DOREPLIFETIME(ABRBall, Carrier);
	DOREPLIFETIME(ABRBall, LastThrower);
	DOREPLIFETIME(ABRBall, LastThrowerTeam);
	DOREPLIFETIME(ABRBall, bThrownInFlight);
}

void ABRBall::BeginPlay()
{
	Super::BeginPlay();

	HomeTransform = GetActorTransform();

	// don't rest on ragdolls or loose physics props (a dead carrier's body would hold the ball up)
	Collision->SetCollisionResponseToChannel(ECC_PhysicsBody, ECR_Ignore);

	if (HasAuthority())
	{
		Collision->OnComponentBeginOverlap.AddDynamic(this, &ABRBall::OnBallOverlap);
		Movement->OnProjectileStop.AddDynamic(this, &ABRBall::OnBallStopped);

		// let the game mode know this is the match ball
		if (ABRGameMode* GM = GetWorld()->GetAuthGameMode<ABRGameMode>())
		{
			GM->RegisterBall(this);
		}
	}

	AttachEnergyEffect();
	UpdateStatePresentation();
}

namespace
{
	// The ball's look: our copy of the Energy Balls pack's fire ball, the same effect the transformer hall's containment
	// unit holds. Loaded by path and created through the engine's generic effect classes, so this module needs no
	// Niagara dependency. (A cooked build must cook /Game/BombingRun/Art/FX/Ball; the editor and PIE load it directly.)
	const TCHAR* BallEffectPath = TEXT("/Game/BombingRun/Art/FX/Ball/NS_BR_Ball.NS_BR_Ball");
	constexpr float BallEffectScale = 0.3f;		// tune the effect's size against the 28 cm collision here
}

void ABRBall::AttachEnergyEffect()
{
	UFXSystemAsset* Effect = LoadObject<UFXSystemAsset>(nullptr, BallEffectPath);
	UClass* EffectClass = FindObject<UClass>(nullptr, TEXT("/Script/Niagara.NiagaraComponent"));
	FObjectProperty* AssetProp = EffectClass ? FindFProperty<FObjectProperty>(EffectClass, TEXT("Asset")) : nullptr;
	if (!Effect || !AssetProp || GetNetMode() == NM_DedicatedServer)
	{
		return;		// keep the plain sphere
	}
	UFXSystemComponent* Fx = NewObject<UFXSystemComponent>(this, EffectClass, TEXT("EnergyEffect"));
	AssetProp->SetObjectPropertyValue_InContainer(Fx, Effect);
	Fx->SetupAttachment(Collision);
	Fx->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Fx->SetRelativeScale3D(FVector(BallEffectScale));
	Fx->RegisterComponent();
	Fx->Activate(true);
	Mesh->SetVisibility(false);
	Glow->SetLightColor(FLinearColor(1.0f, 0.42f, 0.08f));		// match the fire ball's orange
}

void ABRBall::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	Super::EndPlay(EndPlayReason);

	GetWorld()->GetTimerManager().ClearTimer(ReturnTimer);
}

void ABRBall::FellOutOfWorld(const UDamageType& DmgType)
{
	if (HasAuthority())
	{
		ReturnHome();
	}
}

void ABRBall::OnBallOverlap(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult)
{
	if (ABRCharacter* Character = Cast<ABRCharacter>(OtherActor))
	{
		TryPickup(Character);
	}
}

bool ABRBall::TryPickup(ABRCharacter* Character)
{
	if (!HasAuthority() || !Character || BallState == EBRBallState::Carried)
	{
		return false;
	}

	if (!Character->CanPickUpBall())
	{
		return false;
	}

	// the thrower can't instantly re-catch their own throw
	if (Character == LastThrower && GetWorld()->GetTimeSeconds() - LastThrowTime < ThrowerPickupDelay)
	{
		return false;
	}

	GetWorld()->GetTimerManager().ClearTimer(ReturnTimer);

	Movement->StopMovementImmediately();
	Movement->Deactivate();

	if (LastThrower)
	{
		Collision->IgnoreActorWhenMoving(LastThrower, false);
	}

	BallState = EBRBallState::Carried;
	Carrier = Character;
	bThrownInFlight = false;

	// attachment replicates to clients
	AttachToComponent(Character->GetRootComponent(), FAttachmentTransformRules::SnapToTargetNotIncludingScale);
	SetActorRelativeLocation(CarryOffset);

	Character->SetCarriedBall(this);
	UpdateStatePresentation();

	if (ABRGameMode* GM = GetWorld()->GetAuthGameMode<ABRGameMode>())
	{
		GM->OnBallPickedUp(Character);
	}

	return true;
}

void ABRBall::Throw()
{
	if (!HasAuthority() || BallState != EBRBallState::Carried || !Carrier)
	{
		return;
	}

	const FRotator Aim = Carrier->GetBaseAimRotation();
	const FVector Start = Carrier->GetPawnViewLocation() + Aim.Vector() * 60.0f;
	const FVector Velocity = Aim.Vector() * ThrowSpeed + FVector::UpVector * ThrowUpBoost + Carrier->GetVelocity() * 0.5f;

	Release(Start, Velocity, true, Carrier);
}

void ABRBall::Drop()
{
	if (!HasAuthority() || BallState != EBRBallState::Carried || !Carrier)
	{
		return;
	}

	const FVector Start = Carrier->GetActorLocation() + FVector(0.0f, 0.0f, 40.0f);
	const FVector Velocity = Carrier->GetVelocity() * 0.5f + FVector::UpVector * 200.0f;

	Release(Start, Velocity, false, nullptr);
}

void ABRBall::Release(const FVector& StartLocation, const FVector& Velocity, bool bIsThrow, ABRCharacter* Thrower)
{
	if (Carrier)
	{
		Carrier->SetCarriedBall(nullptr);
	}

	DetachFromActor(FDetachmentTransformRules::KeepWorldTransform);
	SetActorLocation(StartLocation, false, nullptr, ETeleportType::TeleportPhysics);

	BallState = EBRBallState::Loose;
	Carrier = nullptr;
	bThrownInFlight = bIsThrow;

	if (bIsThrow)
	{
		LastThrower = Thrower;
		LastThrowerTeam = Thrower ? Thrower->GetTeam() : 255;
		LastThrowTime = GetWorld()->GetTimeSeconds();
		Collision->IgnoreActorWhenMoving(Thrower, true);
	}

	UpdateStatePresentation();

	Movement->SetUpdatedComponent(Collision);
	Movement->Activate(true);
	Movement->Velocity = Velocity;

	// loose balls go home if nobody touches them
	GetWorld()->GetTimerManager().SetTimer(ReturnTimer, this, &ABRBall::ReturnHome, ReturnTime, false);
}

float ABRBall::TakeDamage(float Damage, FDamageEvent const& DamageEvent, AController* EventInstigator, AActor* DamageCauser)
{
	if (!HasAuthority() || BallState != EBRBallState::Loose || Damage <= 0.0f)
	{
		return 0.0f;
	}

	// which way was the shot going?
	FVector Dir = FVector::ZeroVector;
	if (DamageEvent.IsOfType(FPointDamageEvent::ClassID))
	{
		Dir = static_cast<const FPointDamageEvent&>(DamageEvent).ShotDirection;
	}
	if (Dir.IsNearlyZero() && DamageCauser)
	{
		Dir = DamageCauser->GetVelocity();
	}
	if (Dir.IsNearlyZero() && DamageCauser)
	{
		Dir = GetActorLocation() - DamageCauser->GetActorLocation();
	}
	Dir = Dir.GetSafeNormal();
	if (Dir.IsNearlyZero())
	{
		return 0.0f;
	}

	const float Push = FMath::Clamp(Damage * ShotPushPerDamage, MinShotPush, MaxShotPush);

	// wake the movement up again if the ball had come to rest
	Movement->SetUpdatedComponent(Collision);
	Movement->Activate(true);
	Movement->Velocity = Movement->Velocity + Dir * Push;

	return Damage;
}

void ABRBall::OnBallStopped(const FHitResult& ImpactResult)
{
	// once it stops rolling it's no longer a throw
	bThrownInFlight = false;
}

void ABRBall::ReturnHome()
{
	if (!HasAuthority())
	{
		return;
	}

	GetWorld()->GetTimerManager().ClearTimer(ReturnTimer);

	if (Carrier)
	{
		Carrier->SetCarriedBall(nullptr);
	}

	DetachFromActor(FDetachmentTransformRules::KeepWorldTransform);

	Movement->StopMovementImmediately();
	Movement->Deactivate();

	if (LastThrower)
	{
		Collision->IgnoreActorWhenMoving(LastThrower, false);
	}

	BallState = EBRBallState::Home;
	Carrier = nullptr;
	LastThrower = nullptr;
	LastThrowerTeam = 255;
	bThrownInFlight = false;

	SetActorTransform(HomeTransform, false, nullptr, ETeleportType::TeleportPhysics);
	UpdateStatePresentation();

	// someone may already be standing on the spot
	TArray<AActor*> Overlapping;
	GetOverlappingActors(Overlapping, ABRCharacter::StaticClass());
	for (AActor* Actor : Overlapping)
	{
		if (TryPickup(Cast<ABRCharacter>(Actor)))
		{
			break;
		}
	}
}

void ABRBall::SetGravityScale(float Scale)
{
	Movement->ProjectileGravityScale = Scale;
}

void ABRBall::OnRep_BallState()
{
	UpdateStatePresentation();
}

void ABRBall::UpdateStatePresentation()
{
	const bool bCarried = BallState == EBRBallState::Carried;

	// a carried ball shouldn't bump into things or trigger goals by itself
	Collision->SetCollisionEnabled(bCarried ? ECollisionEnabled::NoCollision : ECollisionEnabled::QueryOnly);

	// only a loose ball can be shot
	Collision->SetCollisionResponseToChannel(ECC_GameTraceChannel1, BallState == EBRBallState::Loose ? ECR_Block : ECR_Ignore);

	if (HasAuthority())
	{
		SetOwner(bCarried ? Carrier.Get() : nullptr);
	}

	// clients don't simulate flight while carried
	if (!HasAuthority() && bCarried)
	{
		Movement->StopMovementImmediately();
		Movement->Deactivate();
	}
}
