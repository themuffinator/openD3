// Copyright (C) 2026 DarkMatter Productions. GPL-3.0-or-later.
#pragma once

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef struct opend3AppleMetrics_s {
	uint64_t	framesCompleted;
	uint64_t	availableMemoryBytes;
	int			thermalState; // 0=nominal, 1=fair, 2=serious, 3=critical
	double		lastFrameMs;
} opend3AppleMetrics_t;

void openD3_Apple_MetricsInit(void);
void openD3_Apple_MetricsRecordFrame(double frameMs);
void openD3_Apple_MetricsSnapshot(opend3AppleMetrics_t *out);

#ifdef __cplusplus
}
#endif
