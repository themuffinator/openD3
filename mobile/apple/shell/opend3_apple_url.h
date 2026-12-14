// Copyright (C) 2026 DarkMatter Productions. GPL-3.0-or-later.
#pragma once

#ifdef __cplusplus
extern "C" {
#endif

// Install iOS UIApplicationDelegate / UISceneDelegate URL hooks before main().
void openD3_Apple_InstallURLHandler(void);

// Parse and enqueue an opend3:// deep link (safe allowlist via AppleMobileCore.h).
void openD3_Apple_HandleURL(const char *urlStr);

// Drain validated commands onto the engine command queue once init completes.
void openD3_Apple_DrainPendingURLs(void);

// Mark engine startup complete so queued deep links may execute.
void openD3_Apple_MarkEngineReadyForURLs(void);

// Print active delegate hook diagnostic information.
void openD3_Apple_ReportURLHandler(void);

#ifdef __cplusplus
}
#endif
