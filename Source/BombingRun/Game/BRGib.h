// A chunk of a player blown apart by an instagib beam or a teleport. Local effect only.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "BRGib.generated.h"

class UStaticMeshComponent;

enum class EBRGibShape : uint8
{
	Head,
	Torso,
	Limb
};

UCLASS()
class BOMBINGRUN_API ABRGib : public AActor
{
	GENERATED_BODY()

	UPROPERTY(VisibleAnywhere, Category="Components")
	TObjectPtr<UStaticMeshComponent> Mesh;

public:
	ABRGib();

	/** Spawns one piece spanning From..To and flings it away from Center */
	static ABRGib* SpawnPiece(AActor* Source, EBRGibShape Shape, const FVector& From, const FVector& To, const FLinearColor& Color, const FVector& Center, const FVector& Push);
};
