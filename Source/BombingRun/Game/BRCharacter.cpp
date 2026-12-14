#include "BRCharacter.h"
#include "BRBall.h"
#include "BRGameMode.h"
#include "BRGameState.h"
#include "BRPlayerState.h"
#include "BRPlayerController.h"
#include "BRWeapons.h"
#include "BRGib.h"
#include "BRGameInstance.h"
#include "BRSettingsSave.h"
#include "Camera/CameraComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "EnhancedInputComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Kismet/GameplayStatics.h"
#include "ShooterWeapon.h"
#include "Components/TextRenderComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/Controller.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/DamageEvents.h"
#include "Engine/World.h"
#include "Net/UnrealNetwork.h"
#include "InputAction.h"
#include "EnhancedInputSubsystems.h"
#include "EngineUtils.h"
#include "UObject/ConstructorHelpers.h"

ABRCharacter::ABRCharacter()
{
	static ConstructorHelpers::FObjectFinder<UInputAction> TeleportInput(TEXT("/Game/BombingRun/Input/IA_Teleport.IA_Teleport"));
	if (TeleportInput.Succeeded())
	{
		TeleportAction = TeleportInput.Object;
	}

	NameTag = CreateDefaultSubobject<UTextRenderComponent>(TEXT("NameTag"));
	NameTag->SetupAttachment(GetRootComponent());
	NameTag->SetRelativeLocation(FVector(0.0f, 0.0f, 120.0f));
	NameTag->SetHorizontalAlignment(EHTA_Center);
	NameTag->SetWorldSize(24.0f);
	NameTag->SetOwnerNoSee(true);
}

void ABRCharacter::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);

	DOREPLIFETIME(ABRCharacter, CarriedBall);
	DOREPLIFETIME(ABRCharacter, bGibbed);
	DOREPLIFETIME(ABRCharacter, GibDirection);
}

void ABRCharacter::BeginPlay()
{
	Super::BeginPlay();

	BaseGravityScale = GetCharacterMovement()->GravityScale;
	BaseWalkSpeed = GetCharacterMovement()->MaxWalkSpeed;

	// pick up the current gameplay tuning (works on server and clients)
	if (ABRGameState* GS = GetWorld()->GetGameState<ABRGameState>())
	{
		ApplyTuning(GS->GetTuning());
	}

	// everyone starts armed; mutators may change the loadout
	if (HasAuthority())
	{
		TArray<TSubclassOf<AShooterWeapon>> Loadout;
		if (ABRGameMode* GM = GetWorld()->GetAuthGameMode<ABRGameMode>())
		{
			GM->GetStartingWeapons(Loadout);
		}
		if (Loadout.Num() == 0 && DefaultWeaponClass)
		{
			Loadout.Add(DefaultWeaponClass);
		}

		for (const TSubclassOf<AShooterWeapon>& WeaponClass : Loadout)
		{
			AddWeaponClass(WeaponClass);
		}

		// hold the first weapon in the list
		if (OwnedWeapons.Num() > 0)
		{
			EquipWeapon(OwnedWeapons[0]);
		}
	}

	RefreshNameTag();
}

void ABRCharacter::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	// removed without dying (fell out of the world, match reset...): don't take the ball with us
	if (HasAuthority() && CarriedBall && EndPlayReason == EEndPlayReason::Destroyed)
	{
		CarriedBall->Drop();
	}

	Super::EndPlay(EndPlayReason);
}

void ABRCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	// keep name tags facing the local camera
	if (NameTag && GetWorld()->GetFirstPlayerController() && GetWorld()->GetFirstPlayerController()->PlayerCameraManager)
	{
		const FVector CamLoc = GetWorld()->GetFirstPlayerController()->PlayerCameraManager->GetCameraLocation();
		NameTag->SetWorldRotation((CamLoc - NameTag->GetComponentLocation()).Rotation());
	}

	RefreshBodyColors();

	if (IsLocallyControlled())
	{
		UpdatePassAim();
	}

	// leave the disc camera if the disc gun is no longer in hand
	if (IsLocallyControlled())
	{
		APlayerController* PC = Cast<APlayerController>(GetController());
		if (PC && PC->GetViewTarget() != this && Cast<ABRTeleportDisc>(PC->GetViewTarget()) && (IsDead() || !GetMyDisc()))
		{
			PC->SetViewTarget(this);
		}
	}
}

void ABRCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);

	if (UEnhancedInputComponent* EIC = Cast<UEnhancedInputComponent>(PlayerInputComponent))
	{
		if (DiscViewAction)
		{
			EIC->BindAction(DiscViewAction, ETriggerEvent::Started, this, &ABRCharacter::ToggleDiscView);
		}
		if (TeleportAction)
		{
			EIC->BindAction(TeleportAction, ETriggerEvent::Started, this, &ABRCharacter::DoTeleport);
		}
	}
}

ABRTeleportDisc* ABRCharacter::GetMyDisc() const
{
	const ABRDiscLauncher* Launcher = Cast<ABRDiscLauncher>(CurrentWeapon);
	return Launcher ? Launcher->GetActiveDisc() : nullptr;
}

void ABRCharacter::DoTeleport()
{
	if (!IsDead() && GetMyDisc())
	{
		ServerTeleport();
	}
}

void ABRCharacter::ServerTeleport_Implementation()
{
	if (IsDead())
	{
		return;
	}
	if (ABRDiscLauncher* Launcher = Cast<ABRDiscLauncher>(CurrentWeapon))
	{
		Launcher->TeleportToDisc();
	}
}

void ABRCharacter::ToggleDiscView()
{
	APlayerController* PC = Cast<APlayerController>(GetController());
	if (!PC || IsDead())
	{
		return;
	}

	if (PC->GetViewTarget() != this)
	{
		PC->SetViewTarget(this);
	}
	else if (ABRTeleportDisc* Disc = GetMyDisc())
	{
		PC->SetViewTarget(Disc);
	}
}

void ABRCharacter::HandleDeathPresentation()
{
	const bool bFirstTime = !bDeathHandledLocally;

	Super::HandleDeathPresentation();

	if (bFirstTime && bGibbed)
	{
		SpawnGibs();
	}
}

void ABRCharacter::SpawnGibs()
{
	// nothing to see on a dedicated server
	if (GetNetMode() == NM_DedicatedServer)
	{
		return;
	}

	USkeletalMeshComponent* Body = GetMesh();
	auto BoneLoc = [Body, this](FName Bone, const FVector& Fallback)
	{
		return (Body && Body->DoesSocketExist(Bone)) ? Body->GetSocketLocation(Bone) : GetActorLocation() + Fallback;
	};

	const FLinearColor Color = BRTeam::GetColor(GetTeam()) * 0.6f + FLinearColor(0.25f, 0.25f, 0.25f);
	const FVector Center = GetActorLocation();
	const FVector Push = FVector(GibDirection) * 500.0f;

	// head, torso, two arms, two legs
	ABRGib::SpawnPiece(this, EBRGibShape::Head, BoneLoc("head", FVector(0, 0, 70)), BoneLoc("head", FVector(0, 0, 90)), Color, Center, Push);
	ABRGib::SpawnPiece(this, EBRGibShape::Torso, BoneLoc("pelvis", FVector(0, 0, 0)), BoneLoc("neck_01", FVector(0, 0, 60)), Color, Center, Push);
	ABRGib::SpawnPiece(this, EBRGibShape::Limb, BoneLoc("upperarm_l", FVector(0, -25, 50)), BoneLoc("hand_l", FVector(0, -60, 10)), Color, Center, Push);
	ABRGib::SpawnPiece(this, EBRGibShape::Limb, BoneLoc("upperarm_r", FVector(0, 25, 50)), BoneLoc("hand_r", FVector(0, 60, 10)), Color, Center, Push);
	ABRGib::SpawnPiece(this, EBRGibShape::Limb, BoneLoc("thigh_l", FVector(0, -12, -5)), BoneLoc("foot_l", FVector(0, -12, -85)), Color, Center, Push);
	ABRGib::SpawnPiece(this, EBRGibShape::Limb, BoneLoc("thigh_r", FVector(0, 12, -5)), BoneLoc("foot_r", FVector(0, 12, -85)), Color, Center, Push);

	// the body itself is gone
	if (Body)
	{
		Body->SetVisibility(false, true);
		Body->SetSimulatePhysics(false);
		Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	}
	if (CurrentWeapon)
	{
		CurrentWeapon->SetActorHiddenInGame(true);
	}
}

void ABRCharacter::PossessedBy(AController* NewController)
{
	Super::PossessedBy(NewController);

	// server: copy the team from the player state
	if (ABRPlayerState* PS = GetPlayerState<ABRPlayerState>())
	{
		SetTeam(PS->GetTeam());
	}

	RefreshNameTag();
}

void ABRCharacter::OnRep_PlayerState()
{
	Super::OnRep_PlayerState();

	RefreshNameTag();
}

void ABRCharacter::RefreshNameTag()
{
	if (!NameTag)
	{
		return;
	}

	if (ABRPlayerState* PS = GetPlayerState<ABRPlayerState>())
	{
		NameTag->SetText(FText::FromString(PS->GetPlayerName()));
		NameTag->SetTextRenderColor(BRTeam::GetColor(PS->GetTeam()).ToFColor(true));
	}
}

bool ABRCharacter::CanStartFiring() const
{
	const ABRPlayerController* PC = Cast<ABRPlayerController>(GetController());
	return !(PC && PC->IsScoreboardOpen());
}

void ABRCharacter::HandleStartFiring()
{
	// runs on the server
	if (CarriedBall)
	{
		// a locked pass goes to the teammate if they can still be reached from here
		ABRCharacter* Target = ServerPassTarget.Get();
		if (Target && CanPassTo(Target, GetPawnViewLocation()))
		{
			CarriedBall->Pass(Target);
		}
		else
		{
			CarriedBall->Throw();
		}
		ServerPassTarget.Reset();
		return;
	}

	Super::HandleStartFiring();
}

void ABRCharacter::HandleSwitchWeapon()
{
	if (CarriedBall)
	{
		return;
	}

	Super::HandleSwitchWeapon();
}

void ABRCharacter::EquipWeapon(AShooterWeapon* Weapon)
{
	if (!HasAuthority() || !Weapon || Weapon == CurrentWeapon)
	{
		return;
	}

	if (CurrentWeapon)
	{
		CurrentWeapon->DeactivateWeapon();
	}

	CurrentWeapon = Weapon;
	CurrentWeapon->ActivateWeapon(PlayerTag);
}

void ABRCharacter::Die()
{
	// let go of the ball before anything else
	if (CarriedBall)
	{
		CarriedBall->Drop();
	}

	if (HasAuthority())
	{
		ReportDeath(LastHitBy.Get(), LastHitCauser.Get());
	}

	Super::Die();
}

void ABRCharacter::FellOutOfWorld(const UDamageType& DmgType)
{
	if (HasAuthority() && !IsDead())
	{
		ReportDeath(nullptr, nullptr);
	}

	Super::FellOutOfWorld(DmgType);
}

void ABRCharacter::ReportDeath(AController* Killer, AActor* DamageCauser)
{
	if (bDeathReported)
	{
		return;
	}
	bDeathReported = true;

	if (ABRGameMode* GM = GetWorld()->GetAuthGameMode<ABRGameMode>())
	{
		GM->OnPlayerKilled(this, Killer, DamageCauser);
	}
}

float ABRCharacter::TakeDamage(float Damage, FDamageEvent const& DamageEvent, AController* EventInstigator, AActor* DamageCauser)
{
	if (!HasAuthority())
	{
		return 0.0f;
	}

	const ABRGameState* GS = GetWorld()->GetGameState<ABRGameState>();
	const bool bFriendlyFire = GS && GS->GetRules().bFriendlyFire;

	// teammates can't hurt each other unless friendly fire is on (you can always hurt yourself)
	if (!bFriendlyFire && EventInstigator && EventInstigator != GetController())
	{
		if (ABRPlayerState* InstigatorPS = EventInstigator->GetPlayerState<ABRPlayerState>())
		{
			if (InstigatorPS->GetTeam() == GetTeam())
			{
				return 0.0f;
			}
		}
	}

	// global damage multiplier (e.g. for a one-hit-kill mutator)
	if (GS)
	{
		Damage *= GS->GetTuning().DamageScale;
	}

	// remember who hit us for the kill feed (only hits that can actually hurt)
	if (!IsDead() && Damage > 0.0f)
	{
		LastHitBy = EventInstigator;
		LastHitCauser = DamageCauser;
	}

	// a killing beam or teleport blows the body apart
	if (!IsDead() && Damage >= GetCurrentHP() && (Cast<ABRBeamWeapon>(DamageCauser) || Cast<ABRDiscLauncher>(DamageCauser)))
	{
		bGibbed = true;
		FVector From = DamageCauser->GetActorLocation();
		if (EventInstigator && EventInstigator->GetPawn())
		{
			From = EventInstigator->GetPawn()->GetActorLocation();
		}
		GibDirection = (GetActorLocation() - From).GetSafeNormal();
	}

	return Super::TakeDamage(Damage, DamageEvent, EventInstigator, DamageCauser);
}

void ABRCharacter::ApplyTuning(const FBRGameplayTuning& Tuning)
{
	UCharacterMovementComponent* Move = GetCharacterMovement();
	Move->GravityScale = BaseGravityScale * Tuning.GravityScale;
	Move->AirControl = Tuning.AirControl;
	if (BaseWalkSpeed > 0.0f)
	{
		Move->MaxWalkSpeed = BaseWalkSpeed * Tuning.WalkSpeedScale;
	}
	JumpMaxCount = Tuning.MaxJumps;
}

bool ABRCharacter::CanPickUpBall() const
{
	return !IsDead() && CarriedBall == nullptr && GetTeam() != BRTeam::None;
}

void ABRCharacter::NoteRoute(FName Route)
{
	if (RouteStartTime >= 0.0f && !Route.IsNone() && (RouteTrail.Num() == 0 || RouteTrail.Last() != Route))
	{
		RouteTrail.Add(Route);
	}
}

FString ABRCharacter::GetRouteReport() const
{
	if (RouteStartTime < 0.0f)
	{
		return FString();
	}
	TArray<FString> Names;
	for (const FName& Route : RouteTrail)
	{
		Names.Add(Route.ToString());
	}
	return FString::Printf(TEXT("%s, %.1f s"), Names.Num() ? *FString::Join(Names, TEXT(" > ")) : TEXT("(no route tags)"), GetWorld()->GetTimeSeconds() - RouteStartTime);
}

void ABRCharacter::SetCarriedBall(ABRBall* Ball)
{
	CarriedBall = Ball;

	if (!HasAuthority())
	{
		return;
	}

	// route timer starts on every pickup
	if (Ball)
	{
		RouteStartTime = GetWorld()->GetTimeSeconds();
		RouteTrail.Reset();
	}

	// stop shooting whatever was in hand
	HandleStopFiring();

	if (Ball)
	{
		// swap to the ball launcher, which can only fire the ball
		if (!BallLauncher)
		{
			TSubclassOf<AShooterWeapon> LauncherClass;
			if (ABRGameMode* GM = GetWorld()->GetAuthGameMode<ABRGameMode>())
			{
				LauncherClass = GM->GetBallLauncherClass();
			}

			if (LauncherClass)
			{
				FActorSpawnParameters SpawnParams;
				SpawnParams.Owner = this;
				SpawnParams.Instigator = this;
				SpawnParams.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
				BallLauncher = GetWorld()->SpawnActor<AShooterWeapon>(LauncherClass, GetActorTransform(), SpawnParams);
				if (BallLauncher)
				{
					BallLauncher->DeactivateWeapon();
				}
			}
		}

		if (BallLauncher && CurrentWeapon != BallLauncher)
		{
			WeaponBeforeBall = CurrentWeapon;
			EquipWeapon(BallLauncher);
		}
		else if (!BallLauncher && CurrentWeapon)
		{
			// no launcher set up: just put the gun away
			CurrentWeapon->DeactivateWeapon();
		}
	}
	else
	{
		// back to the gun we had
		if (WeaponBeforeBall && !IsDead())
		{
			EquipWeapon(WeaponBeforeBall);
		}
		else if (BallLauncher && CurrentWeapon == BallLauncher)
		{
			BallLauncher->DeactivateWeapon();
			CurrentWeapon = nullptr;
		}
		WeaponBeforeBall = nullptr;
	}
}

void ABRCharacter::OnRep_CarriedBall()
{
	// nothing yet; the weapon swap replicates through CurrentWeapon
}

void ABRCharacter::RefreshBodyColors()
{
	USkeletalMeshComponent* Body = GetMesh();
	const ABRPlayerState* PS = GetPlayerState<ABRPlayerState>();
	if (!Body || !PS || GetNetMode() == NM_DedicatedServer)
	{
		return;
	}

	const uint8 Team = PS->GetTeam();
	const int32 Accent = PS->GetAccentColorIndex();
	if (Team == AppliedColorTeam && Accent == AppliedAccent)
	{
		return;
	}
	AppliedColorTeam = Team;
	AppliedAccent = Accent;

	// mannequin slots: 0 = head and legs, 1 = torso; both have a "Paint Tint" colour
	static const FName PaintTint(TEXT("Paint Tint"));
	for (int32 Slot = 0; Slot < Body->GetNumMaterials(); ++Slot)
	{
		UMaterialInstanceDynamic* MID = Body->CreateDynamicMaterialInstance(Slot);
		if (MID)
		{
			MID->SetVectorParameterValue(PaintTint, Slot == 1 ? BRTeam::GetColor(Team) : BRPalette::GetColor(Accent));
		}
	}
}

void ABRCharacter::DoAim(float Yaw, float Pitch)
{
	const UBRGameInstance* GI = GetGameInstance<UBRGameInstance>();
	if (GI && GI->GetSettings())
	{
		const FBRControlSettings& Controls = GI->GetSettings()->Controls;
		Yaw *= Controls.MouseSensitivity;
		Pitch *= Controls.MouseSensitivity * (Controls.bInvertY ? -1.0f : 1.0f);
	}

	Super::DoAim(Yaw, Pitch);
}

void ABRCharacter::NotifyControllerChanged()
{
	Super::NotifyControllerChanged();

	const UBRGameInstance* GI = GetGameInstance<UBRGameInstance>();
	if (IsLocallyControlled() && GetFirstPersonCameraComponent() && GI && GI->GetSettings())
	{
		GetFirstPersonCameraComponent()->SetFieldOfView(FMath::Clamp(GI->GetSettings()->Controls.FieldOfView, 70.0f, 120.0f));
	}
}

// ---------------------------------------------------------------- Passing

bool ABRCharacter::IsPassKeyHeld() const
{
	const APlayerController* PC = Cast<APlayerController>(GetController());
	if (!PC || !TeleportAction)
	{
		return false;
	}
	const ULocalPlayer* LP = PC->GetLocalPlayer();
	const UEnhancedInputLocalPlayerSubsystem* Subsystem = LP ? LP->GetSubsystem<UEnhancedInputLocalPlayerSubsystem>() : nullptr;
	if (!Subsystem)
	{
		return false;
	}
	for (const FKey& Key : Subsystem->QueryKeysMappedToAction(TeleportAction))
	{
		if (PC->IsInputKeyDown(Key))
		{
			return true;
		}
	}
	return false;
}

bool ABRCharacter::CanPassTo(const ABRCharacter* Target, const FVector& From) const
{
	if (!Target || Target == this || Target->IsDead() || Target->GetTeam() != GetTeam() || GetTeam() == BRTeam::None)
	{
		return false;
	}

	const FVector To = Target->GetActorLocation() + FVector(0.0f, 0.0f, 30.0f);
	if (FVector::DistSquared(From, To) > FMath::Square(PassMaxRange))
	{
		return false;
	}

	FCollisionQueryParams Params(SCENE_QUERY_STAT(BRPassSight), false, this);
	Params.AddIgnoredActor(Target);
	if (CarriedBall)
	{
		Params.AddIgnoredActor(CarriedBall);
	}
	return !GetWorld()->LineTraceTestByChannel(From, To, ECC_Visibility, Params);
}

ABRCharacter* ABRCharacter::FindPassTarget(ABRCharacter* Current) const
{
	const FVector Eye = GetPawnViewLocation();
	const FVector Aim = GetBaseAimRotation().Vector();

	auto AngleTo = [&](const ABRCharacter* C)
	{
		const FVector Dir = (C->GetActorLocation() + FVector(0.0f, 0.0f, 30.0f) - Eye).GetSafeNormal();
		return FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(FVector::DotProduct(Aim, Dir), -1.0f, 1.0f)));
	};

	// keep the current lock while it holds, so it doesn't flicker between teammates
	if (Current && AngleTo(Current) <= PassKeepAngle && CanPassTo(Current, Eye))
	{
		return Current;
	}

	ABRCharacter* Best = nullptr;
	float BestAngle = PassLockAngle;
	for (TActorIterator<ABRCharacter> It(GetWorld()); It; ++It)
	{
		ABRCharacter* C = *It;
		if (C == this || C->GetTeam() != GetTeam())
		{
			continue;
		}
		const float Angle = AngleTo(C);
		if (Angle <= BestAngle && CanPassTo(C, Eye))
		{
			Best = C;
			BestAngle = Angle;
		}
	}
	return Best;
}

void ABRCharacter::UpdatePassAim()
{
	const bool bWant = CarriedBall && !IsDead() && IsPassKeyHeld();
	ABRCharacter* NewTarget = bWant ? FindPassTarget(LocalPassTarget.Get()) : nullptr;
	bPassAiming = bWant;

	if (NewTarget != LocalPassTarget.Get())
	{
		LocalPassTarget = NewTarget;
		ServerSetPassTarget(NewTarget);
	}
}

void ABRCharacter::ServerSetPassTarget_Implementation(ABRCharacter* Target)
{
	ServerPassTarget = Target;
}
