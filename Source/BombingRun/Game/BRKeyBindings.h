// The keys players can rebind in Settings > Key Bindings, and how saved changes are put into the input setup.

#pragma once

#include "CoreMinimal.h"
#include "InputCoreTypes.h"

class UInputMappingContext;
class UObject;

namespace BRKeyBindings
{
	struct FBindableKey
	{
		/** Input action asset name, e.g. IA_Jump */
		FString Action;
		/** The key it has in the shipped input setup; together with Action this names the binding */
		FKey DefaultKey;
		FText Label;
	};

	/** Every keyboard/mouse binding that can be changed, in the order shown in the menu */
	inline const TArray<FBindableKey>& GetBindableKeys()
	{
		static const TArray<FBindableKey> Keys = {
			{ TEXT("IA_Move"), EKeys::W, NSLOCTEXT("BRKeys", "Forward", "Move forward") },
			{ TEXT("IA_Move"), EKeys::S, NSLOCTEXT("BRKeys", "Back", "Move back") },
			{ TEXT("IA_Move"), EKeys::A, NSLOCTEXT("BRKeys", "Left", "Move left") },
			{ TEXT("IA_Move"), EKeys::D, NSLOCTEXT("BRKeys", "Right", "Move right") },
			{ TEXT("IA_Jump"), EKeys::SpaceBar, NSLOCTEXT("BRKeys", "Jump", "Jump") },
			{ TEXT("IA_Shoot"), EKeys::LeftMouseButton, NSLOCTEXT("BRKeys", "Shoot", "Fire / throw ball") },
			{ TEXT("IA_DiscView"), EKeys::RightMouseButton, NSLOCTEXT("BRKeys", "DiscView", "Disc camera") },
			{ TEXT("IA_SwapWeapon"), EKeys::Q, NSLOCTEXT("BRKeys", "Swap", "Switch weapon") },
			{ TEXT("IA_SwapWeapon"), EKeys::LeftShift, NSLOCTEXT("BRKeys", "Swap2", "Switch weapon (2nd key)") },
			{ TEXT("IA_SwapWeapon"), EKeys::MouseScrollUp, NSLOCTEXT("BRKeys", "SwapUp", "Switch weapon (wheel up)") },
			{ TEXT("IA_SwapWeapon"), EKeys::MouseScrollDown, NSLOCTEXT("BRKeys", "SwapDown", "Switch weapon (wheel down)") },
			{ TEXT("IA_Move"), EKeys::Up, NSLOCTEXT("BRKeys", "ForwardAlt", "Move forward (arrow)") },
			{ TEXT("IA_Move"), EKeys::Down, NSLOCTEXT("BRKeys", "BackAlt", "Move back (arrow)") },
			{ TEXT("IA_Move"), EKeys::Left, NSLOCTEXT("BRKeys", "LeftAlt", "Move left (arrow)") },
			{ TEXT("IA_Move"), EKeys::Right, NSLOCTEXT("BRKeys", "RightAlt", "Move right (arrow)") },
		};
		return Keys;
	}

	inline FString MakeId(const FString& Action, const FKey& DefaultKey)
	{
		return Action + TEXT("|") + DefaultKey.GetFName().ToString();
	}

	/**
	 *  Returns a copy of the mapping context with the player's rebound keys swapped in,
	 *  or the original if nothing in it was changed.
	 */
	UInputMappingContext* MakeRebound(UInputMappingContext* Original, const TMap<FString, FKey>& Overrides, UObject* Outer);
}
