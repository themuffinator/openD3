/*
 * opend3_apple_compat.h — UIKit compatibility helpers shared between iOS/iPadOS
 * and visionOS shells.
 *
 * Always test TARGET_OS_VISION before TARGET_OS_IPHONE because visionOS sets both.
 */
#pragma once

#import <UIKit/UIKit.h>
#include <TargetConditionals.h>

static inline UIWindowScene *openD3_Apple_ActiveWindowScene(void) {
	for (UIScene *s in UIApplication.sharedApplication.connectedScenes) {
		if ([s isKindOfClass:UIWindowScene.class] &&
			s.activationState == UISceneActivationStateForegroundActive) {
			return (UIWindowScene *)s;
		}
	}
	for (UIScene *s in UIApplication.sharedApplication.connectedScenes) {
		if ([s isKindOfClass:UIWindowScene.class]) {
			return (UIWindowScene *)s;
		}
	}
	return nil;
}

static inline CGFloat openD3_Apple_NativeScaleForView(UIView *view) {
#if TARGET_OS_VISION
	UIWindowScene *ws = view.window.windowScene ?: openD3_Apple_ActiveWindowScene();
	CGFloat s = ws ? ws.traitCollection.displayScale : 0.0;
	return s > 0.0 ? s : 2.0;
#else
	return (view.window != nil) ? view.window.screen.nativeScale
								: UIScreen.mainScreen.nativeScale;
#endif
}

static inline float openD3_Apple_MaxFramesPerSecond(void) {
#if TARGET_OS_VISION
	return 90.0f;
#else
	return (float)UIScreen.mainScreen.maximumFramesPerSecond;
#endif
}

#define OPEND3_HAPTIC_LIGHT  0
#define OPEND3_HAPTIC_MEDIUM 1

static inline void openD3_Apple_HapticImpact(int style) {
#if TARGET_OS_VISION
	(void)style;
#else
	[[[UIImpactFeedbackGenerator alloc]
		initWithStyle:(UIImpactFeedbackStyle)style] impactOccurred];
#endif
}

static inline void openD3_Apple_SetButtonTitle(UIButton *button, NSString *title) {
	if (button == nil) {
		return;
	}
	[button setTitle:title forState:UIControlStateNormal];
#if TARGET_OS_VISION
	UIFont *font = button.titleLabel.font;
	NSAttributedString *attributed = [[NSAttributedString alloc]
		initWithString:(title ?: @"")
			attributes:(font != nil ? @{ NSFontAttributeName : font } : @{})];
	UIButtonConfiguration *cfg = button.configuration;
	if (cfg == nil) {
		cfg = [UIButtonConfiguration plainButtonConfiguration];
		cfg.contentInsets = NSDirectionalEdgeInsetsZero;
	}
	cfg.attributedTitle = attributed;
	button.configuration = cfg;
#endif
}

#if TARGET_OS_VISION
#define OPEND3_HAVE_GYRO 0
#define OPEND3_HAVE_INTERFACE_ORIENTATION 0
#else
#define OPEND3_HAVE_GYRO 1
#define OPEND3_HAVE_INTERFACE_ORIENTATION 1
#endif
