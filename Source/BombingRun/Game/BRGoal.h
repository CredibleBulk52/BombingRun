// A team's goal. The OTHER team scores by running the ball in or throwing it through.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "BRTypes.h"
#include "BRGoal.generated.h"

class USphereComponent;
class UStaticMeshComponent;
class UTextRenderComponent;

UCLASS()
class BOMBINGRUN_API ABRGoal : public AActor
{
	GENERATED_BODY()

	/** The scoring zone */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Components", meta=(AllowPrivateAccess="true"))
	TObjectPtr<USphereComponent> ScoringZone;

	/** A hoop so players can see the goal */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Components", meta=(AllowPrivateAccess="true"))
	TObjectPtr<UStaticMeshComponent> Hoop;

	/** Solid glowing ring around the hoop: shots that miss the middle bounce off it */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Components", meta=(AllowPrivateAccess="true"))
	TArray<TObjectPtr<UStaticMeshComponent>> RimSegments;

	/** Floating label */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Components", meta=(AllowPrivateAccess="true"))
	TObjectPtr<UTextRenderComponent> Label;

protected:

	/** The team that defends this goal (0 = Red, 1 = Blue) */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Goal", meta=(ClampMin=0, ClampMax=1))
	uint8 DefendingTeam = 0;

public:

	ABRGoal();

	virtual void OnConstruction(const FTransform& Transform) override;

	uint8 GetDefendingTeam() const { return DefendingTeam; }

	/** For map building tools: set before the goal finishes spawning */
	void SetDefendingTeam(uint8 Team) { DefendingTeam = Team; }

protected:

	virtual void BeginPlay() override;

	UFUNCTION()
	void OnZoneOverlap(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);
};
