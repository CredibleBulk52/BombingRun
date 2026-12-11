#include "BRGib.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"

ABRGib::ABRGib()
{
	bReplicates = false;
	InitialLifeSpan = 8.0f;

	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	Mesh->SetCollisionProfileName(UCollisionProfile::PhysicsActor_ProfileName);
	Mesh->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore);
	Mesh->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	Mesh->SetCollisionResponseToChannel(ECC_GameTraceChannel1, ECR_Ignore);
	Mesh->SetCastShadow(false);
	Mesh->SetMobility(EComponentMobility::Movable);
	RootComponent = Mesh;
}

ABRGib* ABRGib::SpawnPiece(AActor* Source, EBRGibShape Shape, const FVector& From, const FVector& To, const FLinearColor& Color, const FVector& Center, const FVector& Push)
{
	UWorld* World = Source ? Source->GetWorld() : nullptr;
	if (!World)
	{
		return nullptr;
	}

	const FVector Mid = (From + To) * 0.5f;
	const FVector Axis = To - From;
	const float Length = FMath::Max(Axis.Size(), 20.0f);

	// engine basic shapes are 100 units across
	const TCHAR* MeshPath = TEXT("/Engine/BasicShapes/Cylinder.Cylinder");
	FVector Scale(0.13f, 0.13f, Length / 100.0f);
	if (Shape == EBRGibShape::Head)
	{
		MeshPath = TEXT("/Engine/BasicShapes/Sphere.Sphere");
		Scale = FVector(0.24f);
	}
	else if (Shape == EBRGibShape::Torso)
	{
		MeshPath = TEXT("/Engine/BasicShapes/Cube.Cube");
		Scale = FVector(0.24f, 0.36f, Length / 100.0f);
	}

	UStaticMesh* ShapeMesh = LoadObject<UStaticMesh>(nullptr, MeshPath);
	if (!ShapeMesh)
	{
		return nullptr;
	}

	const FRotator Rot = Shape == EBRGibShape::Head ? FRotator::ZeroRotator : FRotationMatrix::MakeFromZ(Axis.GetSafeNormal()).Rotator();

	FActorSpawnParameters Params;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	ABRGib* Gib = World->SpawnActor<ABRGib>(ABRGib::StaticClass(), FTransform(Rot, Mid, Scale), Params);
	if (!Gib)
	{
		return nullptr;
	}

	Gib->Mesh->SetStaticMesh(ShapeMesh);
	if (UMaterialInstanceDynamic* MID = Gib->Mesh->CreateDynamicMaterialInstance(0))
	{
		MID->SetVectorParameterValue(FName("Color"), Color);
	}

	Gib->Mesh->SetSimulatePhysics(true);

	// burst outward from the middle of the body, plus the shot's push and a hop
	FVector Out = (Mid - Center);
	Out.Z = 0.0f;
	Out = Out.GetSafeNormal() * FMath::FRandRange(250.0f, 450.0f);
	const FVector Velocity = Out + Push + FVector(0.0f, 0.0f, FMath::FRandRange(300.0f, 550.0f));
	Gib->Mesh->SetPhysicsLinearVelocity(Velocity);
	Gib->Mesh->SetPhysicsAngularVelocityInDegrees(FMath::VRand() * FMath::FRandRange(200.0f, 600.0f));

	return Gib;
}
