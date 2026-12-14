// Copyright (C) 2026 DarkMatter Productions. GPL-3.0-or-later.
#pragma once

#include <stdbool.h>

#ifdef __cplusplus
extern "C" {
#endif

// Configure AVAudioSession and observe interruptions, route changes, and
// secondary-audio ducking. Smooth gain glides drive openD3's non-archived
// Sys_SetHostAudioDuckGain() without mutating archived s_volume.
void openD3_Apple_AudioInit(void);
void openD3_Apple_AudioTickFrame(float dtSeconds);
void openD3_Apple_AudioSetMixWithOthers(bool mixWithOthers);
bool openD3_Apple_AudioGetMixWithOthers(void);
bool openD3_Apple_AudioIsInterrupted(void);
void openD3_Apple_AudioSetBackgrounded(bool backgrounded);

#ifdef __cplusplus
}
#endif
