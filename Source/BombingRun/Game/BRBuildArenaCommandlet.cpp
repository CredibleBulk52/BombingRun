#include "BRBuildArenaCommandlet.h"
#include "BombingRun.h"

#if WITH_EDITOR
#include "BRArenaActors.h"
#include "BRBall.h"
#include "BRGoal.h"
#include "BRTypes.h"
#include "Components/LightComponent.h"
#include "Engine/CollisionProfile.h"
#include "Components/PointLightComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/PointLight.h"
#include "Engine/LevelStreamingAlwaysLoaded.h"
#include "Engine/SkyLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/PlayerStart.h"
#include "GameFramework/WorldSettings.h"
#include "EngineUtils.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "UObject/Package.h"
#include "UObject/SavePackage.h"
#endif

UBRBuildArenaCommandlet::UBRBuildArenaCommandlet()
{
	IsClient = false;
	IsServer = false;
	IsEditor = true;
	LogToConsole = true;
}

#if WITH_EDITOR

/*
 * THE LAYOUT
 *
 * Everything is written for the BLUE base, which sits at +X. The red base is the same thing turned
 * 180 degrees around the centre (x, y) -> (-x, -y), so both teams get exactly the same map.
 * Units are cm. Floors: midfield 0, "mid level" (ledges, bridges, upper hallway, balconies) 400,
 * roof 2000, goal room floor and lower tunnel -800.
 *
 * Solid geometry is made by filling and carving a 1 m grid, then merging it into as few boxes as possible.
 */
namespace BRArena
{
	const FVector GridMin(-11800.0f, -6000.0f, -1400.0f);
	const FVector GridMax(11800.0f, 6000.0f, 4000.0f);
	constexpr float Cell = 100.0f;

	/** Turns blue-side coordinates into red-side ones when bRed is set */
	struct FSide
	{
		bool bRed = false;
		/** The layout is written small and stretched sideways by this much (heights stay the same) */
		static constexpr float Scale = 1.25f;

		FVector P(const FVector& V) const
		{
			// stretch, snap to the 1 m grid, then turn for the red side
			const float X = FMath::RoundToFloat(V.X * Scale / 100.0f) * 100.0f;
			const float Y = FMath::RoundToFloat(V.Y * Scale / 100.0f) * 100.0f;
			return bRed ? FVector(-X, -Y, V.Z) : FVector(X, Y, V.Z);
		}
		float Yaw(float InYaw) const { return bRed ? InYaw + 180.0f : InYaw; }
		uint8 Team() const { return bRed ? BRTeam::Red : BRTeam::Blue; }
		FName Tag() const { return bRed ? FName("Red") : FName("Blue"); }
	};

	struct FGrid
	{
		int32 NX = 0, NY = 0, NZ = 0;
		TArray<uint8> Solid;

		FGrid()
		{
			NX = FMath::RoundToInt((GridMax.X - GridMin.X) / Cell);
			NY = FMath::RoundToInt((GridMax.Y - GridMin.Y) / Cell);
			NZ = FMath::RoundToInt((GridMax.Z - GridMin.Z) / Cell);
			Solid.SetNumZeroed(NX * NY * NZ);
		}

		int32 Index(int32 X, int32 Y, int32 Z) const { return X + NX * (Y + NY * Z); }

		/** Marks the solid cells inside a box as "under hand-placed art": they still collide but are not drawn */
		void MarkArt(const FBox& Region)
		{
			const FIntVector Lo = ToCell(Region.Min);
			const FIntVector Hi = ToCell(Region.Max);
			for (int32 Z = Lo.Z; Z < Hi.Z; ++Z)
				for (int32 Y = Lo.Y; Y < Hi.Y; ++Y)
					for (int32 X = Lo.X; X < Hi.X; ++X)
						if (Solid[Index(X, Y, Z)]) Solid[Index(X, Y, Z)] = 2;
		}

		/** Solid cell? Anything outside the grid counts as open air */
		bool IsSolid(int32 X, int32 Y, int32 Z) const
		{
			return X >= 0 && Y >= 0 && Z >= 0 && X < NX && Y < NY && Z < NZ && Solid[Index(X, Y, Z)] != 0;
		}
		FVector CellMin(int32 X, int32 Y, int32 Z) const { return GridMin + FVector(X, Y, Z) * Cell; }

		FIntVector ToCell(const FVector& P) const
		{
			return FIntVector(
				FMath::Clamp(FMath::RoundToInt((P.X - GridMin.X) / Cell), 0, NX),
				FMath::Clamp(FMath::RoundToInt((P.Y - GridMin.Y) / Cell), 0, NY),
				FMath::Clamp(FMath::RoundToInt((P.Z - GridMin.Z) / Cell), 0, NZ));
		}

		void Set(const FVector& A, const FVector& B, uint8 Value)
		{
			const FIntVector Lo = ToCell(A.ComponentMin(B));
			const FIntVector Hi = ToCell(A.ComponentMax(B));
			for (int32 Z = Lo.Z; Z < Hi.Z; ++Z)
				for (int32 Y = Lo.Y; Y < Hi.Y; ++Y)
					for (int32 X = Lo.X; X < Hi.X; ++X)
						Solid[Index(X, Y, Z)] = Value;
		}

		/** Merges solid cells into boxes (min, max corners in cm) */
		void MakeBoxes(TArray<TPair<FVector, FVector>>& OutBoxes, TArray<uint8>* OutValues = nullptr) const
		{
			TArray<uint8> Done;
			Done.SetNumZeroed(Solid.Num());
			uint8 V = 0;   // only cells of the same kind merge (1 = normal, 2 = under hand-placed art)
			auto Free = [&](int32 X, int32 Y, int32 Z) { const int32 I = Index(X, Y, Z); return Solid[I] == V && !Done[I]; };

			for (int32 Z = 0; Z < NZ; ++Z)
			for (int32 Y = 0; Y < NY; ++Y)
			for (int32 X = 0; X < NX; ++X)
			{
				V = Solid[Index(X, Y, Z)];
				if (!V || !Free(X, Y, Z))
				{
					continue;
				}
				int32 EX = X;
				while (EX + 1 < NX && Free(EX + 1, Y, Z)) { ++EX; }

				int32 EY = Y;
				for (;;)
				{
					if (EY + 1 >= NY) break;
					bool bRow = true;
					for (int32 I = X; I <= EX && bRow; ++I) { bRow = Free(I, EY + 1, Z); }
					if (!bRow) break;
					++EY;
				}

				int32 EZ = Z;
				for (;;)
				{
					if (EZ + 1 >= NZ) break;
					bool bSlab = true;
					for (int32 J = Y; J <= EY && bSlab; ++J)
						for (int32 I = X; I <= EX && bSlab; ++I)
							bSlab = Free(I, J, EZ + 1);
					if (!bSlab) break;
					++EZ;
				}

				for (int32 K = Z; K <= EZ; ++K)
					for (int32 J = Y; J <= EY; ++J)
						for (int32 I = X; I <= EX; ++I)
							Done[Index(I, J, K)] = 1;

				OutBoxes.Add(TPair<FVector, FVector>(
					GridMin + FVector(X, Y, Z) * Cell,
					GridMin + FVector(EX + 1, EY + 1, EZ + 1) * Cell));
				if (OutValues) OutValues->Add(V);
			}
		}
	};

	/** Step 1: solid shapes */
	void Fills(FGrid& G, const FSide& S)
	{
		auto F = [&](float X0, float Y0, float Z0, float X1, float Y1, float Z1) { G.Set(S.P(FVector(X0, Y0, Z0)), S.P(FVector(X1, Y1, Z1)), 1); };

		// --- midfield (the red pass fills the other half). No outer walls: the arena floats, and falling off is lethal.
		F(-3200, -2800, -1400,   3200,  2800,     0);   // courtyard floor
		F(-3200,  2800, -1400,   3200,  3600, -1300);   // bottom of the side pit
		F(-3200,  3600,   300,   3200,  3760,   400);   // narrow side catwalk (rail added in PlaceSide)
		F(-2000,  3600, -1400,  -1840,  3760,   300);   // catwalk supports
		F( 2000,  3600, -1400,   2160,  3760,   300);
		F( 1200,  2000,     0,   1600,  2400,   400);   // cover blocks
		// upper-route entry building: runs out from the south tower towards midfield; its roof is a deck
		// joined by a short bridge to the floating platform (the red side's, mirrored), which it now holds up
		F( 1000, -2500,     0,   2200, -1700,   900);   // entry building (tunnel carved through it)
		F(  600, -2300,   800,   1000, -1700,   900);   // bridge from its roof to the floating platform
		F( -600,  1700,   800,    600,  2300,   900);   // floating platform over the side

		// --- approach to the base: an open-top corridor whose thick walls are walkways at mid level
		// upper route: a solid block beside the canyon, reached by the ramp inside the south tower
		F( 1800, -1700,     0,   3200,  -250,   900);   // solid block; the winding upper hallway is carved through it
		F( 1800,  -350,     0,   3200,  -250,   300);   // solid canyon wall under the balcony edge
		F( 1800,   250,     0,   3200,  1500,   400);   // walkway / corridor wall (to the mid hall door); canyon is now 5 m wide

		// --- base exterior
		F( 3200, -2800, -1400,   9000,  4400,  2000);   // base block (rooms are carved out of it)
		F( 2600,  2800, -1400,   3200,  4400,   400);   // landing in front of the side corridor door
		F( 3200, -4400, -1400,   6000, -2800,   400);   // jump-pad yard
		F( 6000, -4400, -1400,   9000, -2800,  2000);   // solid behind the yard
		// ---- tower complex screening the base front: players approach from midfield, so the roof
		// can't be reached with one straight jump; you go round, over or through the towers
		F( 2200, -2600,     0,   3200, -1700,  3400);   // south tower (34 m)
		F( 2200,  1700,     0,   3200,  2600,  3000);   // north tower (30 m)
		F( 2400, -1700,  2600,   3000,  1700,  2800);   // high gantry between the towers, over the entrance
		F( 3200, -2800,  2000,   3400,  -800,  2700);   // roof-edge parapet with a gap in the middle
		F( 3200,   800,  2000,   3400,  4400,  2700);
		// roof: cover to fight from, and a little beside the drop-in hole
		F( 4000,  1600,  2000,   4600,  2200,  2400);
		F( 6400,  -700,  2000,   6700,   700,  2300);
		F( 8600, -2200,  2000,   8800, -1200,  2400);
		F( 8600,  1200,  2000,   8800,  2200,  2400);
	}

	/** Step 2: rooms and corridors */
	void Carves(FGrid& G, const FSide& S)
	{
		auto C = [&](float X0, float Y0, float Z0, float X1, float Y1, float Z1) { G.Set(S.P(FVector(X0, Y0, Z0)), S.P(FVector(X1, Y1, Z1)), 0); };

		// goal room: a deep lethal pit; you can only stand on the catwalks and the goal island (added in step 3)
		C( 6000, -2600, -1400,   8800,  2600,  1900);
		C( 7300,  -800,  1900,   8500,   800,  2000);   // roof hole above the goal island
		// inside the south tower: ground-level door facing midfield, a ramp up, and an exit onto the balcony
		C( 2300, -2500,     0,   3100, -1800,  1000);   // tower interior
		C( 1000, -2400,     0,   2300, -1900,   600);   // entry tunnel from midfield into the tower
		C( 2900, -1800,   400,   3100, -1700,  1100);   // exit from the tower into the winding hallway
		// winding hallway (3.75 m wide, 4 m tall): back towards midfield, a turn, then on to the upper door
		C( 2000, -1700,   400,   3100, -1400,   800);
		C( 2000, -1400,   400,   2300,  -800,   800);
		C( 2000, -1100,   400,   3200,  -800,   800);

		// ground level: central door -> foyer (with a pillar) -> narrow T-junction
		C( 3200,  -250,     0,   3400,   250,   700);   // central door (end of the narrow open-top canyon)
		C( 3400,  -500,     0,   4800,   500,   900);   // foyer
		C( 4800, -2400,     0,   5200,  2000,   300);   // T-junction corridor: low and narrow
		//   left end of the T: switchback stairs down to the lower catwalk level
		C( 5200, -2600,  -500,   5900, -1200,   300);   // stair shaft (two flights side by side, see the ramps)
		C( 5600, -1200,  -500,   5900, -1000,   300);   // flat floor at the bottom of the second flight
		C( 5900, -1200,  -500,   6000, -1000,  -200);   // low passage into the goal room (3 m tall)
		//   right end of the T: stairs up into the side corridor
		C( 4800,  2000,     0,   5200,  2800,  1200);

		// mid level: two doors either side of the corridor
		C( 3200, -1500,   400,   5600,  -700,  1200);   // upper hallway (fast route)...
		C( 5300, -2000,   400,   6000, -1200,  1200);   //   ...jogging right before it reaches the upper catwalk
		C( 4400, -2500,   400,   5200, -1700,  2000);   // jump-pad shaft up to the roof
		C( 4400, -1700,   400,   5200, -1500,  1200);   //   ...its opening off the upper hallway
		C( 3200,   700,   400,   4400,  1500,  1200);   // mid hall
		C( 3600,  1500,   400,   4400,  2800,  1200);   //   ...turning into the side corridor
		C( 4400,   700,   400,   5800,  1500,  1200);   //   ...and carrying on deeper, a quicker way to the side entry
		C( 5500,  1500,   400,   5800,  2800,  1200);
		C( 3200,  2800,   400,   7200,  3600,  1200);   // side corridor (flank), with its own outside door
		C( 6100,  2600,   400,   6300,  2800,  1200);   //   ...a narrow chokepoint onto the upper catwalk
	}

	/** Step 3: things that sit inside carved rooms */
	void InnerFills(FGrid& G, const FSide& S)
	{
		auto F = [&](float X0, float Y0, float Z0, float X1, float Y1, float Z1) { G.Set(S.P(FVector(X0, Y0, Z0)), S.P(FVector(X1, Y1, Z1)), 1); };
		auto C = [&](float X0, float Y0, float Z0, float X1, float Y1, float Z1) { G.Set(S.P(FVector(X0, Y0, Z0)), S.P(FVector(X1, Y1, Z1)), 0); };

		F( 4000,  -100,     0,   4200,   100,   900);   // foyer pillar
		F( 3200, -1500,   800,   3300,  -700,  1200);   // close the top of the old upper door above the winding hallway
		F( 4700,  -500,     0,   4800,   500,   900);   // wall closing the far end of the foyer...
		C( 4700,  -150,     0,   4800,   150,   300);   //   ...with a small door into the T-junction (full T-junction height)

		// the upper front deck is closed in: a wall along its inner edge, up to the ceiling, with one
		// window in front of the goal (the only place the goal can be shot at from the upper level)
		// and a doorway at each end onto the side catwalks
		F( 6500, -2600,   400,   6600,  2600,  1900);
		C( 6500,  -750,   400,   6600,   750,  1100);   // shooting opening, floor level (an archway later), 7 m tall
		F( 6000, -2600,  1300,   6500,  2600,  1900);   // lower ceiling (9 m) over the enclosed upper deck

		// the lower level is closed in too: a wall at the inner edge of the lower front catwalk,
		// with an archway straight across from the goal and openings at the sides for the stairs
		F( 6400, -2600,  -500,   6500,  2600,   300);
		C( 6400,  -600,  -500,   6500,   600,   100);   // lower archway (6 m tall)
		C( 6400, -2600,  -500,   6500, -1700,   200);   // side openings to the stairs and side catwalks
		C( 6400,  1700,  -500,   6500,  2600,   200);
		C( 6500, -2600,   400,   6600, -2300,  1100);   // doorways to the side catwalks
		C( 6500,  2300,   400,   6600,  2600,  1100);
		F( 5200, -2600,  -500,   5900, -2200,  -200);   // stair landing between the two flights
		F( 5520, -2200,  -500,   5600, -1200,   300);   // wall between the two flights

		F( 6000, -2600, -1400,   8800,  2600, -1300);   // pit bottom (under the lethal zone)

		// lower catwalk ring (walk height -500), all the way round, including behind the goal
		F( 6000, -2600,  -600,   6400,  2600,  -500);   // front
		F( 8300, -2600,  -600,   8800,  2600,  -500);   // behind the goal
		F( 6400, -2600,  -600,   8300, -2100,  -500);   // sides
		F( 6400,  2100,  -600,   8300,  2600,  -500);

		// upper catwalk ring (walk height 400), narrower and against the walls
		F( 6000, -2600,   300,   6600,  2600,   400);   // front (upper hallway arrives here: the shooting window)
		F( 6600, -2600,   300,   8800, -2300,   400);   // sides
		F( 6600,  2300,   300,   8800,  2600,   400);
		F( 8500, -2300,   300,   8800,  2300,   400);   // behind the goal
		F( 7900, -2600,   300,   8300, -1700,   400);   // landings at the top of the side stairs
		F( 7900,  1700,   300,   8300,  2600,   400);

		F( 2900, -2500,     0,   3100, -1800,   400);   // landing at the top of the tower ramp

		// the goal island: a thin stem with a wide cap (you can't jump up to it from below),
		// level with the upper catwalk and joined to the back of it by a narrow walkway (see PlaceSide)
		F( 7700,  -200, -1300,   8100,   200,   100);   // stem
		F( 7500,  -500,   100,   8300,   500,   400);   // cap
	}

	class FBuilder
	{
	public:
		UWorld* World = nullptr;
		UStaticMesh* Cube = nullptr;
		UStaticMesh* Cylinder = nullptr;
		UMaterialInterface* GridMaterial = nullptr;

		/** Sky foundry materials (fall back to the grey grid when one is missing) */
		UMaterialInterface* MatStructure = nullptr;
		UMaterialInterface* MatCladding = nullptr;
		UMaterialInterface* MatConcrete = nullptr;
		UMaterialInterface* MatTread = nullptr;
		UMaterialInterface* MatTrim = nullptr;
		UMaterialInterface* MatStripe = nullptr;
		/** Plain dark metal for blocks hidden behind kit panels */
		UMaterialInterface* MatBacking = nullptr;
		UMaterialInterface* Or(UMaterialInterface* M) const { return M ? M : GridMaterial; }

		/** Picks a surface for a grid block from its shape and where it is (the layout is the same
		 *  for both bases, so work in the blue base's unscaled layout coordinates) */
		UMaterialInterface* PickBlockMaterial(const FVector& Min, const FVector& Max) const
		{
			const FVector Size = Max - Min;
			const FVector C = (Min + Max) * 0.5f;
			const float X = (C.X < 0.0f ? -C.X : C.X) / FSide::Scale;
			const float Y = (C.X < 0.0f ? -C.Y : C.Y) / FSide::Scale;
			if (Max.Z <= -1200.0f) return Or(MatConcrete);                                       // pit floors, deep foundations
			if (Size.Z <= 150.0f && FMath::Max(Size.X, Size.Y) >= 200.0f) return Or(MatTread);   // thin decks and catwalks
			if (Size.X <= 300.0f && Size.Y <= 300.0f && Size.Z >= 300.0f) return Or(MatTrim);    // posts, legs and supports
			const bool bTower = X >= 2200.0f && X <= 3200.0f && FMath::Abs(Y) >= 1700.0f && FMath::Abs(Y) <= 2600.0f;
			const bool bEntry = X >= 1000.0f && X <= 2200.0f && Y >= -2500.0f && Y <= -1700.0f;
			const bool bGantry = X >= 2400.0f && X <= 3000.0f && Min.Z >= 2500.0f;
			if (bTower || bEntry || bGantry) return Or(MatCladding);
			return Or(MatStructure);
		}
		int32 Count = 0;
		/** Where kit panels cover the blocks */
		FBox SkinnedRegion = FBox(ForceInit);

		/** Every ramp placed, for the join check written next to the layout list */
		struct FRampInfo { FString Label; FVector Low; FVector High; float Width; };
		TArray<FRampInfo> Ramps;

		template <typename T>
		T* Spawn(const FVector& Location, const FRotator& Rotation, const FName Folder, const FString& Label)
		{
			FActorSpawnParameters Params;
			Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
			Params.bDeferConstruction = true;
			T* Actor = World->SpawnActor<T>(T::StaticClass(), Location, Rotation, Params);
			if (Actor)
			{
				Actor->SetFolderPath(Folder);
				Actor->SetActorLabel(Label);
				++Count;
			}
			return Actor;
		}

		template <typename T>
		void Finish(T* Actor, const FVector& Location, const FRotator& Rotation)
		{
			if (Actor)
			{
				Actor->FinishSpawning(FTransform(Rotation, Location));
			}
		}

		AStaticMeshActor* Mesh(UStaticMesh* InMesh, const FVector& Center, const FRotator& Rotation, const FVector& Scale, const FName Folder, const FString& Label, UMaterialInterface* Material = nullptr)
		{
			AStaticMeshActor* Actor = Spawn<AStaticMeshActor>(Center, Rotation, Folder, Label);
			Finish(Actor, Center, Rotation);
			if (Actor)
			{
				UStaticMeshComponent* Comp = Actor->GetStaticMeshComponent();
				Comp->SetMobility(EComponentMobility::Static);
				Comp->SetStaticMesh(InMesh);
				if (Material) Comp->SetMaterial(0, Material);
					else if (InMesh == Cube || InMesh == Cylinder) Comp->SetMaterial(0, GridMaterial);   // kit meshes keep their own materials
				Actor->SetActorScale3D(Scale);
			}
			return Actor;
		}

		/** A block that collides but is not drawn: hand-placed art covers it */
		void HiddenBox(const FVector& Min, const FVector& Max)
		{
			AStaticMeshActor* A = Mesh(Cube, (Min + Max) * 0.5f, FRotator::ZeroRotator, (Max - Min) / 100.0f, FName("Blockout/UnderArt"), FString::Printf(TEXT("ArtBlock_%d"), Count), Or(MatBacking));
			if (A)
			{
				A->GetStaticMeshComponent()->SetVisibility(false);
				A->GetStaticMeshComponent()->SetCastShadow(false);
				A->SetActorHiddenInGame(true);
			}
		}

		void Box(const FVector& Min, const FVector& Max, const FName Folder)
		{
			// blocks under kit panels go dark, so any gap or recess in the panels reads as shadow
			UMaterialInterface* M = SkinnedRegion.Intersect(FBox(Min, Max)) ? Or(MatBacking) : PickBlockMaterial(Min, Max);
			Mesh(Cube, (Min + Max) * 0.5f, FRotator::ZeroRotator, (Max - Min) / 100.0f, Folder, FString::Printf(TEXT("Block_%d"), Count), M);
		}

		/** Decoration only: no collision, so trims and pipes can never snag a player */
		AStaticMeshActor* Deco(UStaticMesh* InMesh, const FVector& Center, const FRotator& Rotation, const FVector& Scale, UMaterialInterface* Material, const FString& Label)
		{
			AStaticMeshActor* Actor = Mesh(InMesh, Center, Rotation, Scale, FName("Dressing"), Label, Material);
			if (Actor)
			{
				Actor->GetStaticMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
				Actor->GetStaticMeshComponent()->SetCollisionProfileName(UCollisionProfile::NoCollision_ProfileName);
			}
			return Actor;
		}
		void DecoBox(const FVector& Min, const FVector& Max, UMaterialInterface* Material, const FString& Label)
		{
			const FVector Lo = Min.ComponentMin(Max), Hi = Min.ComponentMax(Max);
			Deco(Cube, (Lo + Hi) * 0.5f, FRotator::ZeroRotator, (Hi - Lo) / 100.0f, Material, Label);
		}
		/** A horizontal pipe from A to B */
		void Pipe(const FVector& A, const FVector& B, float Radius, UMaterialInterface* Material, const FString& Label)
		{
			const FVector Along = B - A;
			const FRotator Rotation = Along.Rotation() + FRotator(-90.0f, 0.0f, 0.0f);
			Deco(Cylinder, (A + B) * 0.5f, Rotation, FVector(Radius / 50.0f, Radius / 50.0f, Along.Size() / 100.0f), Material, Label);
		}

		/** A sloped slab whose top surface runs from Low to High (centre line of each end) */
		/** FilledToZ: if set, the slab is thick enough to reach down to that floor height everywhere,
		 *  so there is no open gap under the ramp (a solid wedge instead of a thin floating slab) */
		void Ramp(const FVector& Low, const FVector& High, float Width, const FString& Label, TOptional<float> FilledToZ = TOptional<float>())
		{
			const float Thickness = FilledToZ.IsSet() ? FMath::Max(100.0f, High.Z - FilledToZ.GetValue() + 50.0f) : 100.0f;
			const FVector Along = High - Low;
			const FRotator Rotation = FRotationMatrix::MakeFromXZ(Along, FVector::UpVector).Rotator();
			const FVector Up = Rotation.RotateVector(FVector::UpVector);
			// the slab runs 40 cm past the low end (buried in the floor there) but stops exactly at the
			// high end, so it never leaves a lip sticking up above the floor it climbs onto
			const float Extra = 40.0f;
			const FVector Dir = Along.GetSafeNormal();
			const FVector Center = (Low + High) * 0.5f - Dir * (Extra * 0.5f) - Up * (Thickness * 0.5f);
			Mesh(Cube, Center, Rotation, FVector((Along.Size() + Extra) / 100.0f, Width / 100.0f, Thickness / 100.0f), FName("Blockout/Ramps"), Label, Or(MatTread));
			Ramps.Add({ Label, Low, High, Width });
		}

		/** A thin waist-high wall from A to B (both at floor height) */
		void Rail(const FVector& A, const FVector& B, float Height, const FString& Label)
		{
			const FVector Along = B - A;
			const FRotator Rotation = Along.Rotation();
			Mesh(Cube, (A + B) * 0.5f + FVector(0.0f, 0.0f, Height * 0.5f), Rotation, FVector(Along.Size() / 100.0f, 0.15f, Height / 100.0f), FName("Blockout/Rails"), Label, Or(MatTrim));
		}

		/** Upright cylinder from Bottom to Bottom + Height */
		void Column(const FVector& Bottom, float Radius, float Height, const FString& Label)
		{
			Mesh(Cylinder, Bottom + FVector(0.0f, 0.0f, Height * 0.5f), FRotator::ZeroRotator, FVector(Radius / 50.0f, Radius / 50.0f, Height / 100.0f), FName("Blockout/Columns"), Label, Or(MatTrim));
		}

		/** Invisible box that records which route a player took (for the route timer) */
		void RouteTag(const FVector& Min, const FVector& Max, const FName Route, const FString& Label)
		{
			const FVector Center = (Min + Max) * 0.5f;
			ABRRouteTag* Actor = Spawn<ABRRouteTag>(Center, FRotator::ZeroRotator, FName("Gameplay/RouteTags"), Label);
			if (Actor)
			{
				Actor->Size = (Max - Min).GetAbs();
				Actor->RouteName = Route;
			}
			Finish(Actor, Center, FRotator::ZeroRotator);
		}

		void Hazard(const FVector& Min, const FVector& Max, const FString& Label)
		{
			const FVector Center = (Min + Max) * 0.5f;
			ABRHazardVolume* Actor = Spawn<ABRHazardVolume>(Center, FRotator::ZeroRotator, FName("Gameplay/Hazards"), Label);
			if (Actor)
			{
				Actor->Size = (Max - Min).GetAbs();
			}
			Finish(Actor, Center, FRotator::ZeroRotator);
		}

		/** Jump pad sitting on Floor that lands players on Landing */
		void Pad(const FVector& Floor, const FVector& Landing, const FString& Label, float ArcHeight = 300.0f)
		{
			const FVector Location = Floor + FVector(0.0f, 0.0f, 60.0f);
			ABRJumpPad* Actor = Spawn<ABRJumpPad>(Location, FRotator::ZeroRotator, FName("Gameplay/JumpPads"), Label);
			if (Actor)
			{
				Actor->Target = Landing - Location;
				Actor->ArcHeight = ArcHeight;
			}
			Finish(Actor, Location, FRotator::ZeroRotator);
		}

		void Glow(const FVector& Center, const FVector& Size, const FLinearColor& Color, const FString& Label)
		{
			ABRGlowBox* Actor = Spawn<ABRGlowBox>(Center, FRotator::ZeroRotator, FName("Gameplay/Markers"), Label);
			if (Actor)
			{
				Actor->Color = Color;
				Actor->SetActorScale3D(Size / 100.0f);
			}
			Finish(Actor, Center, FRotator::ZeroRotator);
			if (Actor)
			{
				Actor->SetActorScale3D(Size / 100.0f);
			}
		}

		void Light(const FVector& Location, float Intensity, float Radius, const FString& Label)
		{
			APointLight* Actor = Spawn<APointLight>(Location, FRotator::ZeroRotator, FName("Lighting"), Label);
			Finish(Actor, Location, FRotator::ZeroRotator);
			if (Actor)
			{
				UPointLightComponent* LightComp = Cast<UPointLightComponent>(Actor->GetLightComponent());
				LightComp->SetMobility(EComponentMobility::Movable);
				LightComp->SetIntensityUnits(ELightUnits::Unitless);
				LightComp->SetIntensity(Intensity);
				LightComp->SetAttenuationRadius(Radius);
				LightComp->SetCastShadows(false);
			}
		}
	};

	/** Gameplay pieces, lights and extra shapes for one side */
	void PlaceSide(FBuilder& B, const FSide& S)
	{
		const FString Team = S.bRed ? TEXT("Red") : TEXT("Blue");
		const FLinearColor Color = BRTeam::GetColor(S.Team());
		auto L = [&](const TCHAR* Name) { return FString::Printf(TEXT("%s_%s"), *Team, Name); };
		auto W = [](float Width) { return Width * FSide::Scale; };

		// Ramps that fill a corridor or doorway exactly: the edges go through the same snapping as
		// the walls, so there are no slivers between a ramp's side and the wall beside it.
		// RampX climbs along X from X0 (at Z0) to X1 (at Z1) and spans Y0..Y1; RampY is the same along Y.
		auto RampX = [&](float X0, float X1, float Z0, float Z1, float Y0, float Y1, const TCHAR* Name, TOptional<float> FilledToZ = TOptional<float>())
		{
			const FVector A = S.P(FVector(X0, Y0, Z0)), Bp = S.P(FVector(X1, Y1, Z1));
			const float MidY = (A.Y + Bp.Y) * 0.5f;
			B.Ramp(FVector(A.X, MidY, Z0), FVector(Bp.X, MidY, Z1), FMath::Abs(Bp.Y - A.Y) - 2.0f, L(Name), FilledToZ);   // 1 cm inset each side: no flicker where the ramp side meets the wall
		};
		auto RampY = [&](float Y0, float Y1, float Z0, float Z1, float X0, float X1, const TCHAR* Name, TOptional<float> FilledToZ = TOptional<float>())
		{
			const FVector A = S.P(FVector(X0, Y0, Z0)), Bp = S.P(FVector(X1, Y1, Z1));
			const float MidX = (A.X + Bp.X) * 0.5f;
			B.Ramp(FVector(MidX, A.Y, Z0), FVector(MidX, Bp.Y, Z1), FMath::Abs(Bp.X - A.X) - 2.0f, L(Name), FilledToZ);
		};

		// ramps up onto the corridor walkways from the midfield
		RampX(1000, 1800, 0, 400, 250, 1500, TEXT("WalkwayRamp_B"), 0.0f);

		// switchback stairs down from the T-junction, and stairs up into the side corridor
		RampY(-2200, -1200, -200, 0, 5200, 5520, TEXT("Stairs_Flight1"), -500.0f);
		RampY(-1200, -2200, -500, -200, 5600, 5900, TEXT("Stairs_Flight2"), -500.0f);
		RampY(2000, 2800, 0, 400, 4800, 5200, TEXT("Stairs_ToSideCorridor"), 0.0f);

		// tower ramp: door (ground) up to the landing at balcony height, then out onto the balcony
		RampX(2300, 2900, 0, 400, -2500, -1800, TEXT("TowerRamp"), 0.0f);

		// light and a yellow strip inside the winding hallway
		B.Light(S.P(FVector(2150, -1100, 700)), 4000.0f, 1500.0f, L(TEXT("Light_WindingHall")));
		B.Glow(S.P(FVector(2600, -805, 750)), FVector(W(1000), 10, 40), FLinearColor(1.0f, 0.8f, 0.1f), L(TEXT("Route_WindingHall")));

		// narrow walkway from the catwalk behind the goal onto the goal island
		B.Ramp(S.P(FVector(8300, 0, 400)), S.P(FVector(8500, 0, 400)), 120.0f, L(TEXT("GoalWalkway")));

		// goal room side stairs: lower catwalk up to the upper catwalk
		RampX(6400, 7900, -500, 400, -2100, -1700, TEXT("GoalRoomStairs_A"));
		RampX(6400, 7900, -500, 400, 1700, 2100, TEXT("GoalRoomStairs_B"));

		// rail along the outer edge of the side catwalk
		B.Rail(S.P(FVector(-3200, 3740, 400)), S.P(FVector(3200, 3740, 400)), 110.0f, L(TEXT("SideCatwalkRail")));

		// stepping stones across the side pit
		for (float X : { -1600.0f, 0.0f, 1600.0f })
		{
			B.Column(S.P(FVector(X, 3200, -1300)), W(200), 1300.0f, L(*FString::Printf(TEXT("SteppingStone_%d"), int32(X))));
		}

		// lethal zones
		B.Hazard(S.P(FVector(-3200, 2800, -1300)), S.P(FVector(3200, 3600, -600)), L(TEXT("SidePit")));
		B.Hazard(S.P(FVector(6000, -2600, -1300)), S.P(FVector(8800, 2600, -1000)), L(TEXT("GoalRoomPit")));

		// route tags for the route timer
		B.RouteTag(S.P(FVector(3400, -500, 0)), S.P(FVector(3800, 500, 900)), FName("Lower"), L(TEXT("Route_Lower")));
		B.RouteTag(S.P(FVector(4000, -1500, 400)), S.P(FVector(4400, -700, 1200)), FName("Upper"), L(TEXT("Route_Upper")));
		B.RouteTag(S.P(FVector(3200, 700, 400)), S.P(FVector(3600, 1500, 1200)), FName("MidHall"), L(TEXT("Route_MidHall")));
		B.RouteTag(S.P(FVector(4000, 2800, 400)), S.P(FVector(4400, 3600, 1200)), FName("Side"), L(TEXT("Route_Side")));
		B.RouteTag(S.P(FVector(5900, -1200, -500)), S.P(FVector(6000, -1000, -200)), FName("Crawlway"), L(TEXT("Route_Crawlway")));
		B.RouteTag(S.P(FVector(3200, -2800, 2000)), S.P(FVector(9000, 4400, 3000)), FName("Roof"), L(TEXT("Route_Roof")));
		// one tag at every way into the goal room, so every run gets named
		B.RouteTag(S.P(FVector(5800, -2000, 400)), S.P(FVector(6000, -1200, 1200)), FName("UpperEntry"), L(TEXT("Route_UpperEntry")));
		B.RouteTag(S.P(FVector(6100, 2600, 400)), S.P(FVector(6300, 2800, 1200)), FName("SideEntry"), L(TEXT("Route_SideEntry")));
		B.RouteTag(S.P(FVector(7300, -800, 1500)), S.P(FVector(8500, 800, 1900)), FName("RoofHole"), L(TEXT("Route_RoofHole")));
		B.RouteTag(S.P(FVector(2200, -2600, 2600)), S.P(FVector(3200, 2600, 3600)), FName("Towers"), L(TEXT("Route_Towers")));

		// jump pads

		// two ways up from inside the base (the front is screened by the tower complex)
		// the yard pad throws you high over the base wall to land right beside the drop-in hole
		B.Pad(S.P(FVector(5600, -3600, 400)), S.P(FVector(7100, -1100, 2000)), L(TEXT("Pad_YardToRoof")), 1100.0f);
		B.Pad(S.P(FVector(4800, -2100, 400)), S.P(FVector(5700, -2100, 2000)), L(TEXT("Pad_ShaftToRoof")));

		// smoke stacks on the roof, between the towers and the drop-in hole
		B.Column(S.P(FVector(3900, -1400, 2000)), W(250), 1600.0f, L(TEXT("Stack_A")));
		B.Column(S.P(FVector(3900, 1400, 2000)), W(250), 1300.0f, L(TEXT("Stack_B")));
		B.Column(S.P(FVector(4900, 0, 2000)), W(300), 1900.0f, L(TEXT("Stack_C")));
		B.Column(S.P(FVector(6800, -2000, 2000)), W(200), 1000.0f, L(TEXT("Stack_D")));
		B.Column(S.P(FVector(6800, 2000, 2000)), W(200), 1000.0f, L(TEXT("Stack_E")));

		// the goal this team defends: above the goal island, facing the front catwalk
		{
			const FVector Location = S.P(FVector(7900, 0, 800));
			const FRotator Rotation(0.0f, S.Yaw(90.0f), 0.0f);
			ABRGoal* Goal = B.Spawn<ABRGoal>(Location, Rotation, FName("Gameplay"), L(TEXT("Goal")));
			if (Goal)
			{
				Goal->SetDefendingTeam(S.Team());
			}
			B.Finish(Goal, Location, Rotation);
		}

		// player starts on the upper catwalk, facing out of the base
		const FVector Starts[] = {
			FVector(6300, -1800, 500), FVector(6300, -900, 500), FVector(6300, 900, 500), FVector(6300, 1800, 500),
			FVector(7300, -2450, 500), FVector(7300, 2450, 500), FVector(8650, -1200, 500), FVector(8650, 1200, 500) };
		int32 Index = 0;
		for (const FVector& Start : Starts)
		{
			const FVector Location = S.P(Start);
			const FRotator Rotation(0.0f, S.Yaw(180.0f), 0.0f);
			APlayerStart* PS = B.Spawn<APlayerStart>(Location, Rotation, FName("Gameplay/PlayerStarts"), L(*FString::Printf(TEXT("Start_%d"), Index++)));
			if (PS)
			{
				PS->PlayerStartTag = S.Tag();
			}
			B.Finish(PS, Location, Rotation);
		}

		// team-colour markers so you can tell which base you are looking at
		B.Glow(S.P(FVector(3195, 0, 1300)), FVector(10, W(1000), 500), Color, L(TEXT("Banner_Front")));
		B.Glow(S.P(FVector(8795, 0, 1500)), FVector(10, W(1600), 300), Color, L(TEXT("Banner_GoalRoom")));

		// route colours: yellow = upper (fast), cyan = lower (stairs, crawlway), purple = side corridor
		const FLinearColor Upper(1.0f, 0.8f, 0.1f), Lower(0.1f, 0.9f, 1.0f), Side(0.7f, 0.2f, 1.0f);
		B.Glow(S.P(FVector(995, -2150, 700)), FVector(10, W(500), 80), Upper, L(TEXT("Route_TowerDoor")));
		// the floating platform this side's entry building ties into gets a column under it
		B.Column(S.P(FVector(0, -2000, 0)), W(200), 800.0f, L(TEXT("FloatingPlatformColumn")));
		B.Glow(S.P(FVector(4300, -1495, 1100)), FVector(W(1800), 10, 60), Upper, L(TEXT("Route_UpperHall")));
		B.Glow(S.P(FVector(5650, -1995, 1100)), FVector(W(700), 10, 60), Upper, L(TEXT("Route_UpperHallJog")));
		B.Glow(S.P(FVector(3195, 0, 800)), FVector(10, W(500), 80), Lower, L(TEXT("Route_CentralDoor")));
		B.Glow(S.P(FVector(5195, -700, 250)), FVector(10, W(1400), 40), Lower, L(TEXT("Route_TJunction")));
		B.Glow(S.P(FVector(5950, -995, -250)), FVector(W(100), 10, 40), Lower, L(TEXT("Route_Crawlway")));
		B.Glow(S.P(FVector(3195, 1100, 1250)), FVector(10, W(800), 80), Side, L(TEXT("Route_MidDoor")));
		B.Glow(S.P(FVector(3195, 3200, 1300)), FVector(10, W(800), 80), Side, L(TEXT("Route_SideDoor")));
		B.Glow(S.P(FVector(5200, 3595, 1100)), FVector(W(3600), 10, 60), Side, L(TEXT("Route_SideCorridor")));

		// lights inside the base
		B.Light(S.P(FVector(7400, 0, 1500)), 20000.0f, 6000.0f, L(TEXT("Light_GoalRoom")));
		B.Light(S.P(FVector(7200, 0, -200)), 8000.0f, 4000.0f, L(TEXT("Light_GoalCatwalks")));
		B.Light(S.P(FVector(4100, 0, 700)), 8000.0f, 2500.0f, L(TEXT("Light_Foyer")));
		B.Light(S.P(FVector(5000, -1000, 250)), 5000.0f, 2000.0f, L(TEXT("Light_TJunction")));
		B.Light(S.P(FVector(5450, -1900, 0)), 5000.0f, 2000.0f, L(TEXT("Light_Stairs")));
		B.Light(S.P(FVector(4600, -1100, 1000)), 6000.0f, 2500.0f, L(TEXT("Light_UpperHall")));
		B.Light(S.P(FVector(3800, 1100, 1000)), 6000.0f, 2500.0f, L(TEXT("Light_MidHall")));
		B.Light(S.P(FVector(5200, 3200, 1000)), 6000.0f, 2500.0f, L(TEXT("Light_SideCorridor")));
	}

	void PlaceShared(FBuilder& B)
	{
		// raised round platform in the middle, with the ball on top
		B.Column(FVector(0, 0, 0), 700.0f * FSide::Scale, 250.0f, TEXT("CentrePlatform"));

		// the arena has no outer walls: a wide lethal sea far below catches anyone who falls off
		B.Hazard(FVector(-15000, -11000, -2600), FVector(15000, 11000, -1500), TEXT("FallZone"));
		{
			const FVector Location(0, 0, 330);
			ABRBall* Ball = B.Spawn<ABRBall>(Location, FRotator::ZeroRotator, FName("Gameplay"), TEXT("Ball"));
			B.Finish(Ball, Location, FRotator::ZeroRotator);
		}

		// sun, sky and haze
		{
			// a lower, warm afternoon sun so walls get long shadows and one side of each corridor glows
			const FRotator SunRotation(-32.0f, -40.0f, 0.0f);
			ADirectionalLight* Sun = B.Spawn<ADirectionalLight>(FVector(0, 0, 3000), SunRotation, FName("Lighting"), TEXT("Sun"));
			B.Finish(Sun, FVector(0, 0, 3000), SunRotation);
			if (Sun)
			{
				Sun->GetLightComponent()->SetMobility(EComponentMobility::Movable);
				Sun->GetLightComponent()->SetIntensity(5.0f);
				Sun->GetLightComponent()->SetLightColor(FLinearColor(1.0f, 0.82f, 0.64f));
			}
		}
		{
			ASkyAtmosphere* Sky = B.Spawn<ASkyAtmosphere>(FVector::ZeroVector, FRotator::ZeroRotator, FName("Lighting"), TEXT("SkyAtmosphere"));
			B.Finish(Sky, FVector::ZeroVector, FRotator::ZeroRotator);
		}
		{
			ASkyLight* SkyLight = B.Spawn<ASkyLight>(FVector(0, 0, 3200), FRotator::ZeroRotator, FName("Lighting"), TEXT("SkyLight"));
			B.Finish(SkyLight, FVector(0, 0, 3200), FRotator::ZeroRotator);
			if (SkyLight)
			{
				USkyLightComponent* Comp = SkyLight->GetLightComponent();
				Comp->SetMobility(EComponentMobility::Movable);
				Comp->bRealTimeCapture = true;
				Comp->SetIntensity(0.8f);
			}
		}
		{
			AExponentialHeightFog* Fog = B.Spawn<AExponentialHeightFog>(FVector(0, 0, -1000), FRotator::ZeroRotator, FName("Lighting"), TEXT("HeightFog"));
			B.Finish(Fog, FVector(0, 0, -1000), FRotator::ZeroRotator);
			if (Fog)
			{
				// thin warm haze: far things fade, so the arena feels big and high up
				UExponentialHeightFogComponent* FogComp = Fog->GetComponent();
				FogComp->SetFogDensity(0.03f);
				FogComp->SetFogHeightFalloff(0.08f);
				FogComp->SetFogInscatteringColor(FLinearColor(0.35f, 0.22f, 0.14f));
			}
		}
		{
			// colour and camera settings for the whole map
			APostProcessVolume* Post = B.Spawn<APostProcessVolume>(FVector::ZeroVector, FRotator::ZeroRotator, FName("Lighting"), TEXT("PostProcess"));
			B.Finish(Post, FVector::ZeroVector, FRotator::ZeroRotator);
			if (Post)
			{
				Post->bUnbound = true;
				FPostProcessSettings& P = Post->Settings;
				P.bOverride_BloomIntensity = true;          P.BloomIntensity = 0.8f;
				P.bOverride_VignetteIntensity = true;       P.VignetteIntensity = 0.4f;
				P.bOverride_ColorContrast = true;           P.ColorContrast = FVector4(1.08f, 1.08f, 1.08f, 1.0f);
				P.bOverride_ColorSaturation = true;         P.ColorSaturation = FVector4(1.0f, 0.97f, 0.93f, 1.0f);
				P.bOverride_AutoExposureMinBrightness = true; P.AutoExposureMinBrightness = 0.3f;
				P.bOverride_AutoExposureMaxBrightness = true; P.AutoExposureMaxBrightness = 3.0f;
			}
		}
	}
}

namespace BRArena
{
	/** Art pass, first sample: the base entrance (canyon, central door, tower door).
	 *  Coordinates are the blue base's unscaled layout, like Fills/Carves, but NOT snapped to the grid,
	 *  so thin trims stay thin. Everything here is decoration with no collision. */
	void PlaceDressing(FBuilder& B, const FSide& S)
	{
		const FString Team = S.bRed ? TEXT("Red") : TEXT("Blue");
		auto L = [&](const FString& Name) { return FString::Printf(TEXT("%s_Deco_%s"), *Team, *Name); };
		auto Q = [&](float X, float Y, float Z)
		{
			const FVector W(X * FSide::Scale, Y * FSide::Scale, Z);
			return S.bRed ? FVector(-W.X, -W.Y, W.Z) : W;
		};
		auto Box = [&](float X0, float Y0, float Z0, float X1, float Y1, float Z1, UMaterialInterface* M, const FString& Name)
		{
			B.DecoBox(Q(X0, Y0, Z0), Q(X1, Y1, Z1), B.Or(M), L(Name));
		};
		const float Inset = 8.0f;   // how far trims stand off a wall face (unscaled, ~10 cm in the world)

		// --- the canyon: south wall face at Y -250 (9 m tall), north wall face at Y +250 (4 m tall) ---
		for (int32 i = 0; i < 5; ++i)
		{
			const float X = 1900.0f + i * 300.0f;
			// vertical steel ribs
			Box(X - 14, -250, 0, X + 14, -250 + Inset * 2, 900, B.MatTrim, FString::Printf(TEXT("CanyonRibS_%d"), i));
			Box(X - 14, 250 - Inset * 2, 0, X + 14, 250, 400, B.MatTrim, FString::Printf(TEXT("CanyonRibN_%d"), i));
		}
		// kick plates along the floor and cap bands along the top edges
		Box(1800, -250, 0, 3200, -250 + Inset, 45, B.MatTrim, TEXT("CanyonKickS"));
		Box(1800, 250 - Inset, 0, 3200, 250, 45, B.MatTrim, TEXT("CanyonKickN"));
		Box(1800, -250, 860, 3200, -250 + Inset, 900, B.MatTrim, TEXT("CanyonCapS"));
		Box(1800, 250 - Inset, 365, 3200, 250, 400, B.MatTrim, TEXT("CanyonCapN"));
		// a mid-height rail band on the tall south wall
		Box(1800, -250, 420, 3200, -250 + Inset, 450, B.MatTrim, TEXT("CanyonBandS"));

		// pipes along the south wall, held on brackets
		B.Pipe(Q(1800, -250 + 30, 620), Q(3200, -250 + 30, 620), 14.0f, B.Or(B.MatTrim), L(TEXT("CanyonPipeA")));
		B.Pipe(Q(1800, -250 + 30, 680), Q(3200, -250 + 30, 680), 9.0f, B.Or(B.MatCladding), L(TEXT("CanyonPipeB")));
		for (int32 i = 0; i < 4; ++i)
		{
			const float X = 2050.0f + i * 300.0f;
			Box(X - 6, -250, 595, X + 6, -250 + 45, 700, B.MatTrim, FString::Printf(TEXT("PipeBracket_%d"), i));
		}

		// wall lamps between the ribs on the south wall, with warm light
		for (int32 i = 0; i < 2; ++i)
		{
			const float X = 2200.0f + i * 600.0f;
			Box(X - 40, -250, 520, X + 40, -250 + 22, 545, B.MatTrim, FString::Printf(TEXT("LampHood_%d"), i));
			B.Glow(Q(X, -250 + 12, 510), FVector(80.0f, 18.0f, 10.0f), FLinearColor(1.0f, 0.55f, 0.2f), L(FString::Printf(TEXT("LampGlow_%d"), i)));
			B.Light(Q(X, -250 + 80, 480), 2500.0f, 900.0f, L(FString::Printf(TEXT("LampLight_%d"), i)));
		}

		// --- central door into the base (opening X 3200, Y -250..250, Z 0..700) ---
		Box(3200 - Inset * 3, -250, 700, 3200, 250, 790, B.MatStripe, TEXT("CentralDoorLintel"));
		Box(3200 - Inset * 3, -250, 790, 3200, 250, 820, B.MatTrim, TEXT("CentralDoorLintelCap"));
		Box(3110, -250, 0, 3200, 250, 2, B.MatStripe, TEXT("CentralDoorThreshold"));

		// --- tower entry door (opening X 1000, Y -2400..-1900, Z 0..600) ---
		Box(1000 - Inset * 3, -2440, 0, 1000, -2400, 640, B.MatTrim, TEXT("TowerDoorPostA"));
		Box(1000 - Inset * 3, -1900, 0, 1000, -1860, 640, B.MatTrim, TEXT("TowerDoorPostB"));
		Box(1000 - Inset * 3, -2440, 600, 1000, -1860, 680, B.MatStripe, TEXT("TowerDoorLintel"));
		Box(910, -2400, 0, 1000, -1900, 2, B.MatStripe, TEXT("TowerDoorThreshold"));

		// --- towers: corner posts and floor bands break up the big clad boxes ---
		const float TowerBands[] = { 900.0f, 1800.0f, 2600.0f };
		for (const float Z : TowerBands)
		{
			Box(2200, -2600 - Inset, Z, 3200, -2600, Z + 40, B.MatTrim, FString::Printf(TEXT("TowerBandS_%d"), (int32)Z));
			Box(2200, 2600, Z, 3200, 2600 + Inset, Z + 40, B.MatTrim, FString::Printf(TEXT("TowerBandN_%d"), (int32)Z));
			Box(2200 - Inset, -2600 - Inset, Z, 2200, -1700, Z + 40, B.MatTrim, FString::Printf(TEXT("TowerBandSFront_%d"), (int32)Z));
			Box(2200 - Inset, 1700, Z, 2200, 2600 + Inset, Z + 40, B.MatTrim, FString::Printf(TEXT("TowerBandNFront_%d"), (int32)Z));
		}
		Box(2200 - Inset * 2, -2600 - Inset * 2, 0, 2200 + 20, -2600 + 20, 3400, B.MatTrim, TEXT("TowerCornerS"));
		Box(2200 - Inset * 2, 2600 - 20, 0, 2200 + 20, 2600 + Inset * 2, 3000, B.MatTrim, TEXT("TowerCornerN"));
	}

	/** Kit pieces used to skin the grid blocks (Modular Scifi Mechanic Base) */
	struct FKit
	{
		/** Full wall panels: about 4 m wide and 4 m tall, pivot at the bottom centre, detailed face toward +Y */
		TArray<UStaticMesh*> Walls;
		/** A narrower panel for runs of 1-2 m */
		UStaticMesh* WallNarrow = nullptr;
		/** 2 m x 2 m floor plate */
		UStaticMesh* Floor = nullptr;
		bool IsValid() const { return Walls.Num() > 0 && WallNarrow && Floor; }
	};

	/** Covers the exposed faces of the grid inside Region with kit panels. The blocks stay underneath
	 *  and do all the colliding; the panels are decoration with no collision, sitting just proud of the
	 *  block faces so their detail reads but they can never snag a player. */
	void PlaceSkin(FBuilder& B, const FGrid& G, const FKit& Kit, const FBox& Region, const FString& Prefix)
	{
		const float Gap = 2.0f;   // how far the front of a panel stands off the block face
		auto InRegion = [&](int32 X, int32 Y, int32 Z)
		{
			return Region.IsInside(G.CellMin(X, Y, Z) + FVector(Cell * 0.5f));
		};
		auto Hash = [](int32 A, int32 B2, int32 C) { return (uint32)(A * 73856093) ^ (uint32)(B2 * 19349663) ^ (uint32)(C * 83492791); };

		int32 Panels = 0, Plates = 0;

		// --- walls: one pass per facing direction ---
		struct FDir { int32 DX, DY; float Yaw; };
		const FDir Dirs[] = { { 1, 0, -90.0f }, { -1, 0, 90.0f }, { 0, 1, 0.0f }, { 0, -1, 180.0f } };
		for (const FDir& D : Dirs)
		{
			const bool bAlongY = D.DX != 0;          // a wall facing X runs along Y
			const int32 NU = bAlongY ? G.NY : G.NX;  // cells along the wall
			const int32 NP = bAlongY ? G.NX : G.NY;  // planes
			TArray<uint8> Mask;
			for (int32 P = 0; P < NP; ++P)
			{
				Mask.SetNumZeroed(NU * G.NZ);
				bool bAny = false;
				for (int32 Z = 0; Z < G.NZ; ++Z)
					for (int32 U = 0; U < NU; ++U)
					{
						const int32 X = bAlongY ? P : U, Y = bAlongY ? U : P;
						if (G.IsSolid(X, Y, Z) && !G.IsSolid(X + D.DX, Y + D.DY, Z) && InRegion(X, Y, Z))
						{
							Mask[U + NU * Z] = 1;
							bAny = true;
						}
					}
				if (!bAny) continue;

				for (int32 Z = 0; Z < G.NZ; ++Z)
					for (int32 U = 0; U < NU; ++U)
					{
						if (!Mask[U + NU * Z]) continue;
						int32 W = 1;
						while (W < 4 && U + W < NU && Mask[U + W + NU * Z]) ++W;
						int32 H = 1;
						for (; H < 4 && Z + H < G.NZ; ++H)
						{
							bool bRow = true;
							for (int32 I = 0; I < W && bRow; ++I) bRow = Mask[U + I + NU * (Z + H)] != 0;
							if (!bRow) break;
						}
						for (int32 K = 0; K < H; ++K)
							for (int32 I = 0; I < W; ++I)
								Mask[U + I + NU * (Z + K)] = 0;

						UStaticMesh* M = W >= 3 ? Kit.Walls[Hash(U / 4, Z / 4, P) % Kit.Walls.Num()] : Kit.WallNarrow;
						const FBox MB = M->GetBoundingBox();
						const FVector MS = MB.GetSize();
						const float SX = W * Cell / MS.X;
						const float SZ = H * Cell / MS.Z;

						// the face plane, the middle of the run and the bottom of it, in world space
						const int32 X0 = bAlongY ? P : U, Y0 = bAlongY ? U : P;
						const FVector C0 = G.CellMin(X0, Y0, Z);
						const FVector T = bAlongY ? FVector(0, 1, 0) : FVector(1, 0, 0);
						const float Face = bAlongY ? C0.X + (D.DX > 0 ? Cell : 0.0f) : C0.Y + (D.DY > 0 ? Cell : 0.0f);
						const float Mid = (bAlongY ? C0.Y : C0.X) + W * Cell * 0.5f;

						const FRotator Rot(0.0f, D.Yaw, 0.0f);
						const FVector LocalX = Rot.RotateVector(FVector(1, 0, 0));
						FVector Loc = T * Mid + FVector(0, 0, C0.Z - MB.Min.Z * SZ);
						Loc -= LocalX * (MB.GetCenter().X * SX);
						// on the normal axis: the panel's main surface sits Gap in front of the block face. The kit's
						// panels are about 50 cm from the pivot to their main surface (measured), with frames and
						// greebles standing up to ~13 cm proud of that
						const float Surface = FMath::Min(MB.Max.Y, 50.0f);
						if (bAlongY) Loc.X = Face + D.DX * (Gap - Surface); else Loc.Y = Face + D.DY * (Gap - Surface);

						B.Deco(M, Loc, Rot, FVector(SX, 1.0f, SZ), nullptr, FString::Printf(TEXT("%s_Wall_%d"), *Prefix, Panels++));
					}
			}
		}

		// --- floors: plates on every exposed top face ---
		{
			const FBox FB = Kit.Floor->GetBoundingBox();
			const FVector FS = FB.GetSize();
			TArray<uint8> Mask;
			for (int32 Z = 0; Z < G.NZ; ++Z)
			{
				Mask.SetNumZeroed(G.NX * G.NY);
				bool bAny = false;
				for (int32 Y = 0; Y < G.NY; ++Y)
					for (int32 X = 0; X < G.NX; ++X)
						if (G.IsSolid(X, Y, Z) && !G.IsSolid(X, Y, Z + 1) && InRegion(X, Y, Z))
						{
							Mask[X + G.NX * Y] = 1;
							bAny = true;
						}
				if (!bAny) continue;

				for (int32 Y = 0; Y < G.NY; ++Y)
					for (int32 X = 0; X < G.NX; ++X)
					{
						if (!Mask[X + G.NX * Y]) continue;
						const int32 WX = (X + 1 < G.NX && Mask[X + 1 + G.NX * Y]) ? 2 : 1;
						bool bTwoY = Y + 1 < G.NY;
						for (int32 I = 0; I < WX && bTwoY; ++I) bTwoY = Mask[X + I + G.NX * (Y + 1)] != 0;
						const int32 WY = bTwoY ? 2 : 1;
						for (int32 J = 0; J < WY; ++J)
							for (int32 I = 0; I < WX; ++I)
								Mask[X + I + G.NX * (Y + J)] = 0;

						const FVector C0 = G.CellMin(X, Y, Z);
						const float SX = WX * Cell / FS.X, SY = WY * Cell / FS.Y;
						const float Top = C0.Z + Cell;
						const FVector Loc(
							C0.X + WX * Cell * 0.5f - FB.GetCenter().X * SX,
							C0.Y + WY * Cell * 0.5f - FB.GetCenter().Y * SY,
							Top + 1.0f - FB.Max.Z);
						B.Deco(Kit.Floor, Loc, FRotator::ZeroRotator, FVector(SX, SY, 1.0f), nullptr, FString::Printf(TEXT("%s_Floor_%d"), *Prefix, Plates++));
					}
			}
		}

		UE_LOG(LogBombingRun, Display, TEXT("BRBuildArena: skin %s: %d wall panels, %d floor plates"), *Prefix, Panels, Plates);
	}
}

int32 UBRBuildArenaCommandlet::Main(const FString& Params)
{
	using namespace BRArena;

	FString MapPath = TEXT("/Game/BombingRun/Maps/Lvl_BRGreybox");
	FParse::Value(*Params, TEXT("Map="), MapPath);

	UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
	UStaticMesh* Cylinder = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	UMaterialInterface* GridMaterial = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LevelPrototyping/Materials/MI_PrototypeGrid_Gray.MI_PrototypeGrid_Gray"));
	UClass* GameModeClass = LoadClass<AGameModeBase>(nullptr, TEXT("/Game/BombingRun/Blueprints/BP_BRGameMode.BP_BRGameMode_C"));
	if (!Cube || !Cylinder || !GridMaterial || !GameModeClass)
	{
		UE_LOG(LogBombingRun, Error, TEXT("BRBuildArena: could not load meshes, grid material or BP_BRGameMode"));
		return 1;
	}

	// build the solid shape on the grid
	FGrid Grid;
	const FSide Blue{ false };
	const FSide Red{ true };
	Fills(Grid, Blue);       Fills(Grid, Red);
	Carves(Grid, Blue);      Carves(Grid, Red);
	InnerFills(Grid, Blue);  InnerFills(Grid, Red);

	// areas dressed by hand in the art level (Lvl_BRGreybox_Art): their blocks collide but are not drawn.
	// Blue base coordinates as built (already stretched); the red copy is turned 180 degrees.
	const FBox ArtRegions[] = {
		// entrance canyon: the open corridor plus 2 m into each side wall, up to the 9 m wall top
		FBox(FVector(2300.0f, -500.0f, 0.0f), FVector(4000.0f, 500.0f, 900.0f)),
	};
	for (const FBox& R : ArtRegions)
	{
		Grid.MarkArt(R);
		Grid.MarkArt(FBox(FVector(-R.Max.X, -R.Max.Y, R.Min.Z), FVector(-R.Min.X, -R.Min.Y, R.Max.Z)));
	}

	TArray<TPair<FVector, FVector>> Boxes;
	TArray<uint8> BoxKinds;
	Grid.MakeBoxes(Boxes, &BoxKinds);

	// a brand new map package (replaces the file if it exists)
	UPackage* Package = CreatePackage(*MapPath);
	Package->SetPackageFlags(PKG_ContainsMap);
	Package->MarkAsFullyLoaded(); // brand new contents, so it is safe to overwrite an existing file
	const FName WorldName(*FPackageName::GetLongPackageAssetName(MapPath));
	UWorld* World = UWorld::CreateWorld(EWorldType::Editor, false, WorldName, Package, false);
	World->SetFlags(RF_Public | RF_Standalone);

	AWorldSettings* Settings = World->GetWorldSettings();
	Settings->DefaultGameMode = GameModeClass;
	Settings->bEnableWorldBoundsChecks = true;
	Settings->KillZ = -4000.0f;

	FBuilder Builder;
	Builder.World = World;
	Builder.Cube = Cube;
	Builder.Cylinder = Cylinder;
	Builder.GridMaterial = GridMaterial;
	{
		auto LoadMat = [](const TCHAR* Name) -> UMaterialInterface*
		{
			const FString Path = FString::Printf(TEXT("/Game/BombingRun/Materials/Foundry/%s.%s"), Name, Name);
			UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, *Path);
			if (!M) UE_LOG(LogBombingRun, Warning, TEXT("BRBuildArena: missing material %s, using the grey grid"), *Path);
			return M;
		};
		Builder.MatStructure = LoadMat(TEXT("MI_Foundry_Structure"));
		Builder.MatCladding = LoadMat(TEXT("MI_Foundry_Cladding"));
		Builder.MatConcrete = LoadMat(TEXT("MI_Foundry_Concrete"));
		Builder.MatTread = LoadMat(TEXT("MI_Foundry_Tread"));
		Builder.MatTrim = LoadMat(TEXT("MI_Foundry_Trim"));
		Builder.MatStripe = LoadMat(TEXT("M_BRHazardStripe"));
	}

	// art sample: the blue base entrance canyon gets kit panels; elsewhere is still the material test
	const FBox SkinRegion(FVector(1500.0f, -900.0f, -100.0f), FVector(4200.0f, 900.0f, 1200.0f));
	FKit Kit;
	{
		const TCHAR* Root = TEXT("/Game/Modular_Scifi_Mechanic_Base/Mesh/SM/SRTUCTURE/");
		auto LoadKit = [Root](const TCHAR* Name) -> UStaticMesh*
		{
			const FString Leaf = FPaths::GetCleanFilename(Name);
			UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("%s%s.%s"), Root, Name, *Leaf));
			if (!M) UE_LOG(LogBombingRun, Warning, TEXT("BRBuildArena: missing kit mesh %s"), Name);
			return M;
		};
		// the plain panel three times so it is the most common, with the detailed ones mixed in
		for (const TCHAR* Name : { TEXT("WALL/SM_WALL_09"), TEXT("WALL/SM_WALL_09"), TEXT("WALL/SM_WALL_09"), TEXT("WALL/SM_WALL_07"), TEXT("WALL/SM_WALL_13"), TEXT("WALL/SM_WALL_08_DISPLAY") })
		{
			if (UStaticMesh* M = LoadKit(Name)) Kit.Walls.Add(M);
		}
		Kit.WallNarrow = LoadKit(TEXT("WALL/SM_WALL_11"));
		Kit.Floor = LoadKit(TEXT("FLOOR/SM_FLOOR_01"));
		Builder.MatBacking = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Modular_Scifi_Mechanic_Base/Material/MI/MI_Metal_01.MI_Metal_01"));
	}

	for (int32 i = 0; i < Boxes.Num(); ++i)
	{
		if (BoxKinds[i] == 2) Builder.HiddenBox(Boxes[i].Key, Boxes[i].Value);
		else Builder.Box(Boxes[i].Key, Boxes[i].Value, FName("Blockout/Blocks"));
	}
	PlaceShared(Builder);
	PlaceSide(Builder, Blue);
	PlaceSide(Builder, Red);
	// the hand-placed art lives in its own level so rebuilding the layout never touches it
	{
		const FString ArtMap = MapPath + TEXT("_Art");
		if (FPackageName::DoesPackageExist(ArtMap))
		{
			ULevelStreamingAlwaysLoaded* Art = NewObject<ULevelStreamingAlwaysLoaded>(World, NAME_None, RF_NoFlags);
			Art->SetWorldAssetByPackageName(FName(*ArtMap));
			World->AddStreamingLevel(Art);
			UE_LOG(LogBombingRun, Display, TEXT("BRBuildArena: linked art level %s"), *ArtMap);
		}
	}

	UE_LOG(LogBombingRun, Display, TEXT("BRBuildArena: %d blocks, %d actors in total"), Boxes.Num(), Builder.Count);

	// write a plain list of every piece's bounds (for drawing a preview picture of the layout)
	{
		FString Csv = TEXT("Kind,Label,MinX,MinY,MinZ,MaxX,MaxY,MaxZ\n");
		for (TActorIterator<AActor> It(World); It; ++It)
		{
			FString Kind;
			if (It->IsA<AStaticMeshActor>()) Kind = TEXT("Solid");
			else if (It->IsA<ABRHazardVolume>()) Kind = TEXT("Hazard");
			else if (It->IsA<ABRJumpPad>()) Kind = TEXT("Pad");
			else if (It->IsA<APlayerStart>()) Kind = TEXT("Start");
			else if (It->IsA<ABRGoal>()) Kind = TEXT("Goal");
			else if (It->IsA<ABRBall>()) Kind = TEXT("Ball");
			else continue;
			FBox Bounds = Kind == TEXT("Hazard")
				? FBox::BuildAABB(It->GetActorLocation(), Cast<ABRHazardVolume>(*It)->Size * 0.5f)
				: It->GetComponentsBoundingBox(true);
			if (Kind == TEXT("Start") || Kind == TEXT("Goal") || Kind == TEXT("Ball") || !Bounds.IsValid)
			{
				Bounds = FBox::BuildAABB(It->GetActorLocation(), FVector(50.0f));
			}
			FString Extra;
			if (const ABRJumpPad* Pad = Cast<ABRJumpPad>(*It))
			{
				const FVector T = Pad->GetActorTransform().TransformPosition(Pad->Target);
				Extra = FString::Printf(TEXT(",%.0f,%.0f,%.0f"), T.X, T.Y, T.Z);
			}
			Csv += FString::Printf(TEXT("%s,%s,%.0f,%.0f,%.0f,%.0f,%.0f,%.0f%s\n"), *Kind, *It->GetActorLabel(),
				Bounds.Min.X, Bounds.Min.Y, Bounds.Min.Z, Bounds.Max.X, Bounds.Max.Y, Bounds.Max.Z, *Extra);
		}
		FFileHelper::SaveStringToFile(Csv, *(FPaths::ProjectSavedDir() / TEXT("BRArenaLayout.csv")));

		FString RampCsv = TEXT("Label,LowX,LowY,LowZ,HighX,HighY,HighZ,Width\n");
		for (const FBuilder::FRampInfo& Ramp : Builder.Ramps)
		{
			RampCsv += FString::Printf(TEXT("%s,%.0f,%.0f,%.0f,%.0f,%.0f,%.0f,%.0f\n"), *Ramp.Label,
				Ramp.Low.X, Ramp.Low.Y, Ramp.Low.Z, Ramp.High.X, Ramp.High.Y, Ramp.High.Z, Ramp.Width);
		}
		FFileHelper::SaveStringToFile(RampCsv, *(FPaths::ProjectSavedDir() / TEXT("BRArenaRamps.csv")));
	}

	const FString Filename = FPackageName::LongPackageNameToFilename(MapPath, FPackageName::GetMapPackageExtension());
	FSavePackageArgs SaveArgs;
	SaveArgs.TopLevelFlags = RF_Public | RF_Standalone;
	const bool bSaved = UPackage::SavePackage(Package, World, *Filename, SaveArgs);

	World->DestroyWorld(false);

	if (!bSaved)
	{
		UE_LOG(LogBombingRun, Error, TEXT("BRBuildArena: failed to save %s"), *Filename);
		return 1;
	}
	UE_LOG(LogBombingRun, Display, TEXT("BRBuildArena: saved %s"), *Filename);
	return 0;
}

#else

int32 UBRBuildArenaCommandlet::Main(const FString& Params)
{
	return 1;
}

#endif
