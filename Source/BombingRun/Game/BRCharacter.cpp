#include "BRCharacter.h"
#include "BRBall.h"
#include "BRGameMode.h"
#include "BRGameState.h"
#include "BRPlayerState.h"
#include "ShooterWeapon.h"
#include "Components/TextRenderComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/Controller.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/DamageEvents.h"
#include "Engine/World.h"
#include "Net/UnrealNetwork.h"

ABRCharacter::ABRCharacter()
{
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
}

void ABRCharacter::BeginPlay()
{
	Super::BeginPlay();

	BaseGravityScale = GetCharacterMovement()->GravityScale;

	// pick up the current gameplay tuning (works on server and clients)
	if (ABRGameState* GS = GetWorld()->GetGameState<ABRGameState>())
	{
		ApplyTuning(GS->GetTuning());
	}

	// everyone starts armed
	if (HasAuthority() && DefaultWeaponClass)
	{
		AddWeaponClass(DefaultWeaponClass);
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

void ABRCharacter::HandleStartFiring()
{
	// runs on the server
	if (CarriedBall)
	{
		CarriedBall->Throw();
		return;
	}

	Super::HandleStartFiring();
}

void ABRCharacter::Die()
{
	// let go of the ball before anything else
	if (CarriedBall)
	{
		CarriedBall->Drop();
	}

	Super::Die();
}

float ABRCharacter::TakeDamage(float Damage, FDamageEvent const& DamageEvent, AController* EventInstigator, AActor* DamageCauser)
{
	if (!HasAuthority())
	{
		return 0.0f;
	}

	// no friendly fire (but you can still hurt yourself)
	if (EventInstigator && EventInstigator != GetController())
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
	if (ABRGameState* GS = GetWorld()->GetGameState<ABRGameState>())
	{
		Damage *= GS->GetTuning().DamageScale;
	}

	return Super::TakeDamage(Damage, DamageEvent, EventInstigator, DamageCauser);
}

void ABRCharacter::ApplyTuning(const FBRGameplayTuning& Tuning)
{
	UCharacterMovementComponent* Move = GetCharacterMovement();
	Move->GravityScale = BaseGravityScale * Tuning.GravityScale;
	Move->AirControl = Tuning.AirControl;
	JumpMaxCount = Tuning.MaxJumps;
}

bool ABRCharacter::CanPickUpBall() const
{
	return !IsDead() && CarriedBall == nullptr && GetTeam() != BRTeam::None;
}

void ABRCharacter::SetCarriedBall(ABRBall* Ball)
{
	CarriedBall = Ball;

	// the carrier can't shoot: put the gun away while holding the ball
	if (HasAuthority())
	{
		HandleStopFiring();
	}

	OnRep_CarriedBall();
}

void ABRCharacter::OnRep_CarriedBall()
{
	// hide the weapon while carrying (CurrentWeapon replicates its hidden state from the server,
	// this just makes it instant for everyone)
	if (CurrentWeapon)
	{
		CurrentWeapon->SetActorHiddenInGame(CarriedBall != nullptr);
	}
}
