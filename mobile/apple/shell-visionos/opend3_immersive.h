// Copyright (C) 2026 DarkMatter Productions. GPL-3.0-or-later.
#pragma once

#import <CompositorServices/CompositorServices.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef struct opend3ImmersiveStats_s {
	int			frames;
	int			consumedPairs;
	int			withheldDrawables;
	int			invalidated;
	int			views;
	int			rateMaps;
	int			dedicatedLayout;
	int			foveatedLayered;
	int			drawableWidth;
	int			drawableHeight;
	int			panelWidth;
	int			panelHeight;
	float		dimSetting;
} opend3ImmersiveStats_t;

extern volatile int opend3_immStop;
extern volatile int opend3_immRunning;

// Entry point spawned on a dedicated render thread by SwiftUI's CompositorLayer.
void openD3_Immersive_Run(cp_layer_renderer_t layer_renderer);

// World-locked panel placement & surroundings dimming controls.
void openD3_Immersive_SetPanel(float distMeters, float halfWidthMeters, float halfHeightMeters);
void openD3_Immersive_SetHeight(float heightMeters);
void openD3_Immersive_GetPanel(float *distMeters, float *halfWidthMeters,
							   float *halfHeightMeters, float *heightMeters);
void openD3_Immersive_SetDim(float dim01);
float openD3_Immersive_GetDim(void);
void openD3_Immersive_Recenter(void);
void openD3_Immersive_GetStats(opend3ImmersiveStats_t *out);

#ifdef __cplusplus
}
#endif
