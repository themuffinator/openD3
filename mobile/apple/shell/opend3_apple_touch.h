// Copyright (C) 2026 DarkMatter Productions. GPL-3.0-or-later.
#pragma once

#include <stdbool.h>

#ifdef __OBJC__
@class UIWindow;
UIWindow *openD3_Apple_GameWindow(void);
#endif

#ifdef __cplusplus
extern "C" {
#endif

// Distinct view tag for visionOS 3D blackout curtain when immersive stereo is active.
#define OPEND3_APPLE_CURTAIN_TAG 0x4f513344

// Touch action bit indices matching UsercmdGen.cpp / TouchInput.h (8 buttons).
#define OPEND3_TOUCH_BIT_ATTACK        (1u << 0)
#define OPEND3_TOUCH_BIT_ZOOM          (1u << 1)
#define OPEND3_TOUCH_BIT_JUMP          (1u << 2)
#define OPEND3_TOUCH_BIT_CROUCH        (1u << 3)
#define OPEND3_TOUCH_BIT_SPEED         (1u << 4)
#define OPEND3_TOUCH_BIT_STRAFE        (1u << 5)
#define OPEND3_TOUCH_BIT_WEAPON_WHEEL  (1u << 6)
#define OPEND3_TOUCH_BIT_SCORES        (1u << 7)

// Build the UIKit touch overlay above SDL's Metal view. Call after common->Init().
void openD3_Apple_TouchSetup(void);

// Called each frame on the engine thread before common->Frame().
void openD3_Apple_TouchFrame(void);

// Re-apply opacity / always-show / gyro settings after changes in the settings sheet.
void openD3_Apple_TouchRefreshAppearance(void);

// Bring overlay back to front after SDL view/surface recreation.
void openD3_Apple_TouchReassertFront(void);

// Force overlay visibility (-1 = automatic, 0 = hidden, 1 = visible).
void openD3_Apple_TouchSetOverrideVisible(int mode);

// Publish current chrome/safe-area clearance to openD3's retained HUD.
void openD3_Apple_PublishTouchHudInsets(void);

#ifdef __cplusplus
}
#endif
