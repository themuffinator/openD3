// Copyright (C) 2026 DarkMatter Productions. GPL-3.0-or-later.
#pragma once

#ifdef __cplusplus
extern "C" {
#endif

// Toggle visionOS world-locked stereo 3D panel mode (1 = enter, 0 = exit).
void openD3_Vision3D_Set(int on);
int openD3_Vision3D_IsOn(void);

// Lifecycle callbacks from SwiftUI and the compositor thread.
void openD3_Vision3D_SpaceOpened(void);
void openD3_Vision3D_Finalize(void);
void openD3_Vision3D_ImmersiveEnded(void);

// Engine teardown deferral hook (referenced weakly by src/framework/Common.cpp).
int openD3_Vision3D_HoldRendererTeardown(void);

// Diagnostics recorded from openD3CompositorConfiguration and spatial audio setup.
void openD3_Vision3D_NoteLayoutCaps(int dedicated, int layered, int shared,
									int supportsFov, int wantFov, int fovEnabled);
void openD3_Vision3D_NoteSpatialAudio(int state);

#ifdef __cplusplus
}
#endif
