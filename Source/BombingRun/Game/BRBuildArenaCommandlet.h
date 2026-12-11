// Builds the grey-box arena map from the layout written in code, without opening the editor window.
//
// Run (editor closed):
//   UnrealEditor-Cmd.exe BombingRun.uproject -run=BRBuildArena -nullrhi -unattended
// Optional: -Map=/Game/BombingRun/Maps/Lvl_BRGreybox

#pragma once

#include "CoreMinimal.h"
#include "Commandlets/Commandlet.h"
#include "BRBuildArenaCommandlet.generated.h"

UCLASS()
class BOMBINGRUN_API UBRBuildArenaCommandlet : public UCommandlet
{
	GENERATED_BODY()

public:

	UBRBuildArenaCommandlet();

	virtual int32 Main(const FString& Params) override;
};
