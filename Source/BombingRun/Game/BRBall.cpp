#include "BRBall.h"
#include "GameFramework/GameStateBase.h"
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
#include "BRTypes.h"

ABRBall::ABRBall()
{
	SetCanBeDamaged(true);

	bReplicates = true;
	SetReplicatingMovement(true);
	bAlwaysRelevant = true;

	// collision: bounce off the world, overlap players (to be picked up) and triggers (goals)
	Collision = CreateDefaultSubobject<USphereComponent>(TEXT("Collision"));
	Collision->InitSphereRadius(BallRadius);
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
	Mesh->SetRelativeScale3D(FVector(BallRadius / 50.0f));		// the engine sphere is 100 cm across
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

	// Induction's ball: NS_FireBall_3 from the Energy Balls pack (picked 2026-12-13); the aura is its team-tinted copy.
	// Built by Tools/Art/Ball/ball_assets.py. Other maps can point their ball at other effects from the pack.
	BallEffect = TSoftObjectPtr<UFXSystemAsset>(FSoftObjectPath(TEXT("/Game/BombingRun/Art/FX/Ball/NS_BR_FireBall3.NS_BR_FireBall3")));
	CarrierAuraEffect = TSoftObjectPtr<UFXSystemAsset>(FSoftObjectPath(TEXT("/Game/BombingRun/Art/FX/Ball/NS_BR_FireBall3_Aura.NS_BR_FireBall3_Aura")));
}

void ABRBall::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);

	// a radius edited on a placed ball takes effect in the editor too
	Collision->SetSphereRadius(BallRadius);
	Mesh->SetRelativeScale3D(FVector(BallRadius / 50.0f));
}

void ABRBall::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);

	DOREPLIFETIME(ABRBall, BallState);
	DOREPLIFETIME(ABRBall, Carrier);
	DOREPLIFETIME(ABRBall, LastThrower);
	DOREPLIFETIME(ABRBall, LastThrowerTeam);
	DOREPLIFETIME(ABRBall, bThrownInFlight);
	DOREPLIFETIME(ABRBall, ReturnAtServerTime);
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
		Movement->OnProjectileBounce.AddDynamic(this, &ABRBall::OnBallBounce);

		// let the game mode know this is the match ball
		if (ABRGameMode* GM = GetWorld()->GetAuthGameMode<ABRGameMode>())
		{
			GM->RegisterBall(this);
		}
	}

	AttachEnergyEffect();
	UpdateStatePresentation();
}

UFXSystemComponent* ABRBall::MakeEffectComponent(UObject* Outer, UFXSystemAsset* Effect, bool bWithUserParameters) const
{
	UClass* EffectClass = FindObject<UClass>(nullptr, TEXT("/Script/Niagara.NiagaraComponent"));
	FObjectProperty* AssetProp = EffectClass ? FindFProperty<FObjectProperty>(EffectClass, TEXT("Asset")) : nullptr;
	if (!Effect || !AssetProp || GetNetMode() == NM_DedicatedServer)
	{
		return nullptr;
	}
	UFXSystemComponent* Fx = NewObject<UFXSystemComponent>(Outer, EffectClass);

	// Go through the component's own SetAsset so it copies the system's User parameters (e.g. User.TeamTint);
	// writing the Asset property alone leaves the component with no user parameters to override.
	// (Only where needed: the loose ball set up this way would not activate in PIE.)
	UFunction* SetAsset = bWithUserParameters ? Fx->FindFunction(FName("SetAsset")) : nullptr;
	if (SetAsset)
	{
		uint8* Parms = static_cast<uint8*>(FMemory_Alloca_Aligned(SetAsset->ParmsSize, SetAsset->GetMinAlignment()));
		SetAsset->InitializeStruct(Parms);
		for (TFieldIterator<FProperty> It(SetAsset); It && It->HasAnyPropertyFlags(CPF_Parm); ++It)
		{
			if (FObjectProperty* ObjParm = CastField<FObjectProperty>(*It))
			{
				ObjParm->SetObjectPropertyValue_InContainer(Parms, Effect);
			}
			else if (FBoolProperty* BoolParm = CastField<FBoolProperty>(*It))
			{
				BoolParm->SetPropertyValue_InContainer(Parms, true);
			}
		}
		Fx->ProcessEvent(SetAsset, Parms);
		SetAsset->DestroyStruct(Parms);
	}
	else
	{
		AssetProp->SetObjectPropertyValue_InContainer(Fx, Effect);
	}
	Fx->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Fx->SetCastShadow(false);
	return Fx;
}

void ABRBall::AttachEnergyEffect()
{
	// loaded here rather than cooked as a hard reference, so a missing asset only costs the look (plain sphere)
	UFXSystemComponent* Fx = MakeEffectComponent(this, BallEffect.LoadSynchronous());
	if (!Fx)
	{
		return;
	}
	Fx->SetupAttachment(Collision);
	Fx->SetRelativeScale3D(FVector(BallEffectScale));
	Fx->RegisterComponent();
	Fx->Activate(true);
	EnergyEffect = Fx;
	Mesh->SetVisibility(false);
	Glow->SetLightColor(FLinearColor(1.0f, 0.42f, 0.08f));		// match the fire ball's orange
	CarrierAuraEffect.LoadSynchronous();		// load the aura now so the first pickup doesn't hitch
}

void ABRBall::UpdateCarrierAura()
{
	ABRCharacter* Wearer = BallState == EBRBallState::Carried ? Carrier.Get() : nullptr;

	if (Wearer != AuraWearer || !IsValid(CarrierAura))
	{
		if (IsValid(CarrierAura))
		{
			CarrierAura->DestroyComponent();
		}
		CarrierAura = nullptr;
		AuraWearer = Wearer;

		if (Wearer && Wearer->GetRootComponent())
		{
			// owned by the carrier, so OwnerNoSee hides it from their own camera and it goes away with their body
			if (UFXSystemComponent* Fx = MakeEffectComponent(Wearer, CarrierAuraEffect.LoadSynchronous(), true))
			{
				Fx->SetupAttachment(Wearer->GetRootComponent());
				Fx->SetRelativeLocation(CarrierAuraOffset);
				Fx->SetRelativeScale3D(CarrierAuraScale);
				Fx->SetOwnerNoSee(bHideAuraFromCarrier);
				Fx->RegisterComponent();
				Fx->Activate(true);
				CarrierAura = Fx;
			}
		}
	}

	// the team can arrive after the pickup on a client, so refresh the colour every time
	if (IsValid(CarrierAura) && AuraWearer)
	{
		const FLinearColor TeamColor = BRTeam::GetColor(AuraWearer->GetTeam());
		CarrierAura->SetColorParameter(FName("TeamTint"), TeamColor);
		CarrierAura->SetColorParameter(FName("LavaEmissive"), TeamColor * 20.0f);		// the molten shell's material glow
	}
}

void ABRBall::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	Super::EndPlay(EndPlayReason);

	GetWorld()->GetTimerManager().ClearTimer(ReturnTimer);
	ReturnAtServerTime = -1.0f;

	if (IsValid(CarrierAura))
	{
		CarrierAura->DestroyComponent();
	}
	CarrierAura = nullptr;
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
	ReturnAtServerTime = -1.0f;
	StopPassTracking();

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

void ABRBall::Pass(ABRCharacter* Target)
{
	if (!HasAuthority() || BallState != EBRBallState::Carried || !Carrier)
	{
		return;
	}
	if (!Target || Target == Carrier || Target->IsDead())
	{
		Throw();
		return;
	}

	// leaves like a normal throw; the homing does the rest
	Throw();

	PassTarget = Target;
	Movement->HomingTargetComponent = Target->GetRootComponent();
	Movement->HomingAccelerationMagnitude = PassHomingAcceleration;
	Movement->bIsHomingProjectile = true;
	GetWorld()->GetTimerManager().SetTimer(PassTrackTimer, this, &ABRBall::UpdatePassTracking, 0.05f, true);
}

void ABRBall::UpdatePassTracking()
{
	const ABRCharacter* Target = PassTarget.Get();
	if (!Target || Target->IsDead() || BallState != EBRBallState::Loose || !Movement->IsActive())
	{
		StopPassTracking();
		return;
	}

	// too steep an arc, or it has already gone past them
	const FVector ToTarget = Target->GetActorLocation() - GetActorLocation();
	const FVector Vel = Movement->Velocity;
	if (Vel.SizeSquared() > 1.0f && ToTarget.SizeSquared() > 1.0f)
	{
		const float CosAngle = FVector::DotProduct(Vel.GetSafeNormal(), ToTarget.GetSafeNormal());
		if (CosAngle < FMath::Cos(FMath::DegreesToRadians(PassMaxTrackAngle)))
		{
			StopPassTracking();
		}
	}
}

void ABRBall::StopPassTracking()
{
	GetWorld()->GetTimerManager().ClearTimer(PassTrackTimer);
	PassTarget.Reset();
	Movement->bIsHomingProjectile = false;
	Movement->HomingTargetComponent = nullptr;
}

void ABRBall::OnBallBounce(const FHitResult& ImpactResult, const FVector& ImpactVelocity)
{
	// any contact with the level breaks a pass
	if (HasAuthority() && PassTarget.IsValid())
	{
		StopPassTracking();
	}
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
	if (const AGameStateBase* GS = GetWorld()->GetGameState())
	{
		ReturnAtServerTime = GS->GetServerWorldTimeSeconds() + ReturnTime;
	}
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
	if (HasAuthority())
	{
		StopPassTracking();
	}
}

void ABRBall::ReturnHome()
{
	if (!HasAuthority())
	{
		return;
	}

	GetWorld()->GetTimerManager().ClearTimer(ReturnTimer);
	ReturnAtServerTime = -1.0f;
	StopPassTracking();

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

	// a carried ball disappears: the carrier wears its effect instead
	Glow->SetVisibility(!bCarried);
	// The loose ball's effect is removed while carried and made fresh on release: a hidden or deactivated Niagara
	// component was culled and would not start again (PIE, 2026-12-13).
	if (bCarried && EnergyEffect)
	{
		EnergyEffect->DestroyComponent();
		EnergyEffect = nullptr;
	}
	else if (!bCarried && !EnergyEffect && HasActorBegunPlay())
	{
		AttachEnergyEffect();
	}
	Mesh->SetVisibility(!bCarried && !EnergyEffect);
	UpdateCarrierAura();
}
