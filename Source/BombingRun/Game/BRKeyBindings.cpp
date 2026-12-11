#include "BRKeyBindings.h"
#include "InputAction.h"
#include "InputMappingContext.h"

UInputMappingContext* BRKeyBindings::MakeRebound(UInputMappingContext* Original, const TMap<FString, FKey>& Overrides, UObject* Outer)
{
	if (!Original || Overrides.Num() == 0)
	{
		return Original;
	}

	UInputMappingContext* Copy = nullptr;
	const int32 Num = Original->GetMappings().Num();
	for (int32 i = 0; i < Num; ++i)
	{
		const FEnhancedActionKeyMapping& Mapping = Original->GetMappings()[i];
		if (!Mapping.Action)
		{
			continue;
		}

		const FKey* NewKey = Overrides.Find(MakeId(Mapping.Action->GetName(), Mapping.Key));
		if (NewKey && NewKey->IsValid() && *NewKey != Mapping.Key)
		{
			if (!Copy)
			{
				Copy = DuplicateObject<UInputMappingContext>(Original, Outer);
			}
			Copy->GetMapping(i).Key = *NewKey;
		}
	}

	return Copy ? Copy : Original;
}
