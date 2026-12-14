#include "BRWeapons.h"
#include "BRCharacter.h"
#include "BombingRunCharacter.h"
#include "BRTypes.h"
#include "BRGameState.h"
#include "ShooterWeaponHolder.h"
#include "Components/SphereComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/CapsuleComponent.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/ProjectileMovementComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Engine/DamageEvents.h"
#include "GameFramework/DamageType.h"
#include "GameFramework/Controller.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"
#include "Net/UnrealNetwork.h"

namespace
{
	float ServerTimeNow(const UWorld* World)
	{
		const AGameStateBase* GS = World ? World->GetGameState() : nullptr;
		return GS ? GS->GetServerWorldTimeSeconds() : (World ? World->GetTimeSeconds() : 0.0f);
	}

	uint8 GetOwnerTeam(const AActor* Owner)
	{
		const ABRCharacter* Character = Cast<ABRCharacter>(Owner);
		return Character ? Character->GetTeam() : BRTeam::None;
	}
}

// ---------------------------------------------------------------- Beam rifle

ABRBeamWeapon::ABRBeamWeapon()
{
}

void ABRBeamWeapon::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);

	DOREPLIFETIME_CONDITION(ABRBeamWeapon, LastShotServerTime, COND_OwnerOnly);
}

float ABRBeamWeapon::GetRechargeFraction() const
{
	if (RefireRate <= KINDA_SMALL_NUMBER)
	{
		return 1.0f;
	}
	return FMath::Clamp((ServerTimeNow(GetWorld()) - LastShotServerTime) / RefireRate, 0.0f, 1.0f);
}

void ABRBeamWeapon::FireProjectile(const FVector& TargetLocation)
{
	APawn* Shooter = Cast<APawn>(GetOwner());
	if (!Shooter || !HasAuthority())
	{
		return;
	}

	// trace from the eyes along the aim
	const FVector EyeLoc = Shooter->GetPawnViewLocation();
	const FVector Dir = Shooter->GetBaseAimRotation().Vector();
	const FVector TraceEnd = EyeLoc + Dir * BeamRange;

	LastShotServerTime = ServerTimeNow(GetWorld());

	FCollisionQueryParams Params(SCENE_QUERY_STAT(BRBeam), true, Shooter);
	Params.AddIgnoredActor(this);

	FHitResult Hit;
	// the projectile channel hits players, walls and discs the same way bullets do
	const bool bHit = GetWorld()->LineTraceSingleByChannel(Hit, EyeLoc, TraceEnd, ECC_GameTraceChannel1, Params);
	const FVector End = bHit ? Hit.ImpactPoint : TraceEnd;

	if (bHit && Hit.GetActor())
	{
		UGameplayStatics::ApplyPointDamage(Hit.GetActor(), BeamDamage, Dir, Hit, Shooter->GetController(), this, UDamageType::StaticClass());
	}

	// draw from the gun, not the eyes
	const FVector MuzzleLoc = GetFirstPersonMesh()->DoesSocketExist(MuzzleSocketName) ? GetFirstPersonMesh()->GetSocketLocation(MuzzleSocketName) : EyeLoc;
	MulticastShowBeam(MuzzleLoc, End, GetOwnerTeam(Shooter));

	if (WeaponOwner)
	{
		WeaponOwner->PlayFiringMontage(FiringMontage);
		WeaponOwner->AddWeaponRecoil(FiringRecoil);
	}
}

void ABRBeamWeapon::MulticastShowBeam_Implementation(FVector_NetQuantize Start, FVector_NetQuantize End, uint8 Team)
{
	// nothing to draw on a dedicated server
	if (GetNetMode() == NM_DedicatedServer)
	{
		return;
	}

	// start the beam at the gun tip this viewer actually sees:
	// your own first-person gun, or the third-person gun of someone else
	FVector BeamStart = Start;
	const APawn* Shooter = Cast<APawn>(GetOwner());
	USkeletalMeshComponent* GunMesh = (Shooter && Shooter->IsLocallyControlled()) ? GetFirstPersonMesh() : GetThirdPersonMesh();
	if (GunMesh && GunMesh->DoesSocketExist(MuzzleSocketName))
	{
		BeamStart = GunMesh->GetSocketLocation(MuzzleSocketName);

		// the first-person gun is drawn squashed toward the camera with its own field of view,
		// so move the start point to where the muzzle actually appears on screen
		if (GunMesh == GetFirstPersonMesh())
		{
			if (const ABombingRunCharacter* FPChar = Cast<ABombingRunCharacter>(Shooter))
			{
				if (UCameraComponent* FPCamera = FPChar->GetFirstPersonCameraComponent())
				{
					FMinimalViewInfo ViewInfo;
					FPCamera->GetCameraView(0.0f, ViewInfo);
					BeamStart = UGameplayStatics::TransformWorldToFirstPerson(ViewInfo, BeamStart, false);
				}
			}
		}
	}

	FActorSpawnParameters SpawnParams;
	SpawnParams.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	if (ABRBeamEffect* Effect = GetWorld()->SpawnActor<ABRBeamEffect>(ABRBeamEffect::StaticClass(), FTransform::Identity, SpawnParams))
	{
		Effect->Setup(BeamStart, End, BRTeam::GetColor(Team));
	}
}

// ---------------------------------------------------------------- Beam effect

ABRBeamEffect::ABRBeamEffect()
{
	PrimaryActorTick.bCanEverTick = true;
	bReplicates = false;
	InitialLifeSpan = 0.4f;

	Beam = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Beam"));
	Beam->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Beam->SetCastShadow(false);
	RootComponent = Beam;

	static ConstructorHelpers::FObjectFinder<UStaticMesh> CylinderMesh(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	if (CylinderMesh.Succeeded())
	{
		Beam->SetStaticMesh(CylinderMesh.Object);
	}

	// unlit glowing material, tinted per team
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> GlowMaterial(TEXT("/Game/BombingRun/Materials/M_BRGlow.M_BRGlow"));
	if (GlowMaterial.Succeeded())
	{
		Beam->SetMaterial(0, GlowMaterial.Object);
	}
}

void ABRBeamEffect::Setup(const FVector& Start, const FVector& End, const FLinearColor& Color)
{
	// the engine cylinder is 100 units tall along Z, centred on its origin
	const FVector Delta = End - Start;
	const float Length = Delta.Size();
	SetActorLocation(Start + Delta * 0.5f);
	SetActorRotation(FRotationMatrix::MakeFromZ(Delta.GetSafeNormal()).Rotator());
	SetActorScale3D(FVector(StartThickness, StartThickness, Length / 100.0f));

	if (UMaterialInstanceDynamic* MID = Beam->CreateDynamicMaterialInstance(0))
	{
		MID->SetVectorParameterValue(FName("Color"), Color * 8.0f);
	}
}

void ABRBeamEffect::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	// thin out and disappear
	Age += DeltaSeconds;
	const float Alpha = FMath::Clamp(1.0f - Age / InitialLifeSpan, 0.0f, 1.0f);
	FVector Scale = GetActorScale3D();
	Scale.X = Scale.Y = StartThickness * Alpha;
	SetActorScale3D(Scale);
}

// ---------------------------------------------------------------- Disc launcher

ABRDiscLauncher::ABRDiscLauncher()
{
	DiscClass = ABRTeleportDisc::StaticClass();
}

void ABRDiscLauncher::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);

	DOREPLIFETIME_CONDITION(ABRDiscLauncher, ActiveDisc, COND_OwnerOnly);
	DOREPLIFETIME_CONDITION(ABRDiscLauncher, ChargesAtStamp, COND_OwnerOnly);
	DOREPLIFETIME_CONDITION(ABRDiscLauncher, ChargeStampTime, COND_OwnerOnly);
}

void ABRDiscLauncher::BeginPlay()
{
	Super::BeginPlay();

	if (HasAuthority())
	{
		ChargesAtStamp = MaxCharges;
		ChargeStampTime = ServerTimeNow(GetWorld());
	}
}

float ABRDiscLauncher::GetCharges() const
{
	const float PerSecond = MaxCharges / FMath::Max(1.0f, FullRechargeTime);
	return FMath::Min(static_cast<float>(MaxCharges), ChargesAtStamp + FMath::Max(0.0f, ServerTimeNow(GetWorld()) - ChargeStampTime) * PerSecond);
}

void ABRDiscLauncher::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	// the disc goes away with its gun (e.g. when the owner dies)
	if (HasAuthority() && IsValid(ActiveDisc))
	{
		ActiveDisc->Destroy();
	}
	ActiveDisc = nullptr;

	Super::EndPlay(EndPlayReason);
}

void ABRDiscLauncher::FireProjectile(const FVector& TargetLocation)
{
	APawn* Shooter = Cast<APawn>(GetOwner());
	if (!Shooter || !HasAuthority())
	{
		return;
	}

	// only one disc out at a time: firing again replaces it
	if (IsValid(ActiveDisc))
	{
		ActiveDisc->Destroy();
		ActiveDisc = nullptr;
	}

	// throw a new disc, if one has charged
	const float Charges = GetCharges();
	if (Charges < 1.0f)
	{
		return;
	}
	ChargesAtStamp = Charges - 1.0f;
	ChargeStampTime = ServerTimeNow(GetWorld());

	FActorSpawnParameters SpawnParams;
	SpawnParams.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	SpawnParams.Owner = Shooter;
	SpawnParams.Instigator = Shooter;

	const FTransform SpawnTransform = CalculateProjectileSpawnTransform(TargetLocation);
	ActiveDisc = GetWorld()->SpawnActor<ABRTeleportDisc>(DiscClass ? *DiscClass : ABRTeleportDisc::StaticClass(), SpawnTransform, SpawnParams);
	if (ActiveDisc)
	{
		ActiveDisc->SetTeam(GetOwnerTeam(Shooter));
	}

	if (WeaponOwner)
	{
		WeaponOwner->PlayFiringMontage(FiringMontage);
	}
}

// ---------------------------------------------------------------- Teleport disc

ABRTeleportDisc::ABRTeleportDisc()
{
	bReplicates = true;
	SetReplicatingMovement(true);
	SetCanBeDamaged(true);

	Collision = CreateDefaultSubobject<USphereComponent>(TEXT("Collision"));
	Collision->InitSphereRadius(14.0f);
	Collision->SetCollisionObjectType(ECC_WorldDynamic);
	Collision->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	Collision->SetCollisionResponseToAllChannels(ECR_Block);
	Collision->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore);
	Collision->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	Collision->SetCollisionResponseToChannel(ECC_PhysicsBody, ECR_Ignore);
	Collision->CanCharacterStepUpOn = ECB_No;
	Collision->SetGenerateOverlapEvents(true);  // so hazards can destroy it
	RootComponent = Collision;

	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	Mesh->SetupAttachment(Collision);
	Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Mesh->SetRelativeScale3D(FVector(0.35f, 0.35f, 0.06f));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> CylinderMesh(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	if (CylinderMesh.Succeeded())
	{
		Mesh->SetStaticMesh(CylinderMesh.Object);
	}
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> DiscGlowMaterial(TEXT("/Game/BombingRun/Materials/M_BRGlow.M_BRGlow"));
	if (DiscGlowMaterial.Succeeded())
	{
		Mesh->SetMaterial(0, DiscGlowMaterial.Object);
	}

	Glow = CreateDefaultSubobject<UPointLightComponent>(TEXT("Glow"));
	Glow->SetupAttachment(Collision);
	Glow->SetIntensity(1500.0f);
	Glow->SetAttenuationRadius(250.0f);
	Glow->SetCastShadows(false);

	Movement = CreateDefaultSubobject<UProjectileMovementComponent>(TEXT("Movement"));
	Movement->SetUpdatedComponent(Collision);
	Movement->InitialSpeed = 2200.0f;
	Movement->MaxSpeed = 2200.0f;
	Movement->bShouldBounce = true;
	Movement->Bounciness = 0.3f;
	Movement->Friction = 0.6f;
	Movement->ProjectileGravityScale = 1.0f;

	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
	Camera->SetupAttachment(Collision);
	Camera->SetRelativeLocation(FVector(0.0f, 0.0f, 40.0f));
	Camera->SetUsingAbsoluteRotation(true);
	Camera->SetFieldOfView(100.0f);

	PrimaryActorTick.bCanEverTick = true;
}

void ABRTeleportDisc::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	// the disc camera looks wherever its thrower is aiming
	if (const APawn* Thrower = GetInstigator())
	{
		if (Thrower->IsLocallyControlled() && Thrower->GetController())
		{
			Camera->SetWorldRotation(Thrower->GetControlRotation());

			// while looking through the disc, hide its own glowing top: the camera sits 40 cm above it, so looking
			// down filled the view with a big glowing circle (local only, everyone else still sees the disc)
			const APlayerController* PC = Cast<APlayerController>(Thrower->GetController());
			const bool bViewingThroughDisc = PC && PC->GetViewTarget() == this;
			if (Mesh->IsVisible() == bViewingThroughDisc)
			{
				Mesh->SetVisibility(!bViewingThroughDisc);
			}
		}
	}
}

void ABRTeleportDisc::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	// if someone was looking through this disc, give them their own eyes back
	if (APawn* Thrower = GetInstigator())
	{
		if (APlayerController* PC = Cast<APlayerController>(Thrower->GetController()))
		{
			if (PC->IsLocalController() && PC->GetViewTarget() == this)
			{
				PC->SetViewTarget(Thrower);
			}
		}
	}

	Super::EndPlay(EndPlayReason);
}

void ABRTeleportDisc::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);

	DOREPLIFETIME(ABRTeleportDisc, Team);
}

void ABRTeleportDisc::BeginPlay()
{
	Super::BeginPlay();

	// don't bounce off the thrower
	Collision->IgnoreActorWhenMoving(GetInstigator(), true);

	// follow the match gravity (low gravity mutator)
	if (const ABRGameState* GS = GetWorld()->GetGameState<ABRGameState>())
	{
		Movement->ProjectileGravityScale = GS->GetTuning().GravityScale;
	}

	ApplyTeamColor();
}

void ABRTeleportDisc::SetTeam(uint8 InTeam)
{
	Team = InTeam;
	ApplyTeamColor();
}

void ABRTeleportDisc::OnRep_Team()
{
	ApplyTeamColor();
}

void ABRTeleportDisc::ApplyTeamColor()
{
	const FLinearColor Color = BRTeam::GetColor(Team);
	Glow->SetLightColor(Color);
	if (UMaterialInstanceDynamic* MID = Mesh->CreateDynamicMaterialInstance(0))
	{
		MID->SetVectorParameterValue(FName("Color"), Color * 3.0f);
	}
}

float ABRTeleportDisc::TakeDamage(float Damage, FDamageEvent const& DamageEvent, AController* EventInstigator, AActor* DamageCauser)
{
	if (!HasAuthority() || Damage <= 0.0f)
	{
		return 0.0f;
	}

	// only enemies can knock out a disc
	const ABRCharacter* Attacker = EventInstigator ? Cast<ABRCharacter>(EventInstigator->GetPawn()) : nullptr;
	if (Attacker && Attacker->GetTeam() != Team)
	{
		Destroy();
		return Damage;
	}

	return 0.0f;
}

void ABRDiscLauncher::TeleportToDisc()
{
	APawn* Shooter = Cast<APawn>(GetOwner());
	if (!Shooter || !HasAuthority() || !IsValid(ActiveDisc))
	{
		return;
	}

	const FVector From = Shooter->GetActorLocation();
	ABRTeleportDisc* Disc = ActiveDisc;
	const FVector Dest = Disc->GetActorLocation() + FVector(0.0f, 0.0f, 100.0f);

	// anyone from the other team caught in the path is killed
	float Radius = 34.0f, HalfHeight = 88.0f;
	if (const ACharacter* ShooterChar = Cast<ACharacter>(Shooter))
	{
		ShooterChar->GetCapsuleComponent()->GetScaledCapsuleSize(Radius, HalfHeight);
	}
	FCollisionQueryParams Params(SCENE_QUERY_STAT(BRTelefrag), false, Shooter);
	TArray<FHitResult> Hits;
	GetWorld()->SweepMultiByObjectType(Hits, From, Dest, FQuat::Identity, FCollisionObjectQueryParams(ECC_Pawn), FCollisionShape::MakeCapsule(Radius, HalfHeight), Params);

	const ABRGameState* GS = GetWorld()->GetGameState<ABRGameState>();
	const bool bFriendlyFire = GS && GS->GetRules().bFriendlyFire;

	TSet<AActor*> Victims;
	for (const FHitResult& Hit : Hits)
	{
		ABRCharacter* Victim = Cast<ABRCharacter>(Hit.GetActor());
		if (Victim && Victim != Shooter && !Victim->IsDead() && (bFriendlyFire || Victim->GetTeam() != GetOwnerTeam(Shooter)))
		{
			Victims.Add(Victim);
		}
	}
	for (AActor* Victim : Victims)
	{
		UGameplayStatics::ApplyDamage(Victim, TeleportKillDamage, Shooter->GetController(), this, UDamageType::StaticClass());
	}

	// the route timer notes teleports, since they skip the route markers
	if (ABRCharacter* ShooterBR = Cast<ABRCharacter>(Shooter))
	{
		ShooterBR->NoteRoute(FName("Disc"));
	}

	// arrive facing where you were looking (the disc camera uses the same view)
	const FRotator Facing(0.0f, Shooter->GetControlRotation().Yaw, 0.0f);
	// arriving can kill the owner (e.g. in a hazard), which removes this gun and its disc
	// while TeleportTo is still running, so only touch them afterwards if they still exist
	TWeakObjectPtr<ABRTeleportDisc> WeakDisc = Disc;
	if (Shooter->TeleportTo(Dest, Facing))
	{
		if (WeakDisc.IsValid())
		{
			WeakDisc->Destroy();
		}
		if (IsValid(this))
		{
			ActiveDisc = nullptr;
		}
	}
}
