// Copyright (C) 2026 DarkMatter Productions. GPL-3.0-or-later.
#pragma once

#include <stdbool.h>

#ifdef __cplusplus
extern "C" {
#endif

// Cached Documents directory path inside the iOS / visionOS app sandbox.
const char *openD3_Apple_DocumentsPath(void);

// Retail 1.4.2 asset classification values mirroring opend3::apple::RetailAssetState.
typedef enum opend3AppleAssetState_e {
	OPEND3_APPLE_ASSET_EMPTY = 0,
	OPEND3_APPLE_ASSET_UNPATCHED_10 = 1,
	OPEND3_APPLE_ASSET_INCOMPLETE = 2,
	OPEND3_APPLE_ASSET_CASE_COLLISION = 3,
	OPEND3_APPLE_ASSET_READY = 4,
} opend3AppleAssetState_t;

typedef struct opend3AppleAssetReport_s {
	opend3AppleAssetState_t state;
	int						foundOfficialPaks;
	int						requiredOfficialPaks;
	bool					hasLanguageZpak;
	char					missingSummary[512];
	char					collisionSummary[256];
} opend3AppleAssetReport_t;

// Runs first-run onboarding if Documents/q4base does not have all 22 retail
// Quake 4 1.4.2 paks, and appends validated mod startup arguments to ioArgc/ioArgv.
bool openD3_Apple_WaitForOnboarding(int *ioArgc, char ***ioArgv);

// Startup loading overlay shown while the engine boots and dismissed on first
// menu/continue presentation.
void openD3_Apple_ShowStartupLoadingOverlay(void);
void openD3_Apple_DismissStartupLoadingOverlay(void);
// Engine hook, declared weak in src/framework/Common.cpp with this signature:
// true when the post-load continue gate opens, false when it closes.
void openD3_Apple_OnLoadingContinueActive(bool active);

#ifdef __cplusplus
}
#endif
