// Copyright (C) 2026 DarkMatter Productions. GPL-3.0-or-later.
/*
 * UIKit host view controller that boots the openD3 engine under visionOS's
 * SwiftUI @main App entry point (OPEND3_SWIFT_MAIN=1).
 *
 * Adapted from rebelancap/openD3-ios.
 */
#import "opend3_host_view_controller.h"

#import <GameController/GameController.h>
#include <unistd.h>

#import "../shell/opend3_apple_blackbox.h"

extern void SDL_SetMainReady(void);
extern int openD3_Apple_InitAndStartEngine(int argc, char **argv);
extern void openD3_SetEngineRunning(_Bool running);

static BOOL g_opend3VisionBooted = NO;

@interface openD3HostViewController ()
@property (nonatomic, assign) BOOL geometryLocked;
@end

@implementation openD3HostViewController

- (void)loadView {
	self.view = [[UIView alloc] initWithFrame:CGRectZero];
	self.view.backgroundColor = UIColor.blackColor;
}

- (void)viewDidAppear:(BOOL)animated {
	[super viewDidAppear:animated];
	[self lockWindowAspect];

	if (g_opend3VisionBooted) {
		return;
	}
	g_opend3VisionBooted = YES;

	// Boot one run-loop hop after viewDidAppear so the foreground UIWindowScene
	// is active when SDL_CreateWindow queries it.
	dispatch_async(dispatch_get_main_queue(), ^{
		const char *bundlePath = NSBundle.mainBundle.bundlePath.fileSystemRepresentation;
		if (bundlePath != NULL && chdir(bundlePath) == 0) {
			openD3_Apple_BlackBoxLog("visionOS: chdir -> %s", bundlePath);
		} else {
			openD3_Apple_BlackBoxLog("visionOS: chdir to app bundle failed");
		}

		SDL_SetMainReady();
		static char fallbackArg0[] = "openD3";
		char *arg0 = (char *)NSBundle.mainBundle.executablePath.fileSystemRepresentation;
		if (arg0 == NULL || arg0[0] == '\0') {
			arg0 = fallbackArg0;
		}
		char *argv[] = { arg0, NULL };
		const int rc = openD3_Apple_InitAndStartEngine(1, argv);
		openD3_Apple_BlackBoxLog("visionOS: engine started (rc=%d)", rc);
		if (rc == 0) {
			openD3_SetEngineRunning(true);
		}
		[self reportGameControllerInteraction];
	});
}

- (void)lockWindowAspect {
	if (self.geometryLocked) {
		return;
	}
	UIWindowScene *ws = self.view.window.windowScene;
	if (ws == nil) {
		return;
	}
	self.geometryLocked = YES;

	UIWindowSceneGeometryPreferencesVision *geo =
		[[UIWindowSceneGeometryPreferencesVision alloc] init];
	geo.resizingRestrictions = UIWindowSceneResizingRestrictionsUniform;
	[ws requestGeometryUpdateWithPreferences:geo errorHandler:^(NSError *error) {
		openD3_Apple_BlackBoxLog("visionOS: uniform aspect lock refused: %s",
								 error.localizedDescription.UTF8String);
	}];
}

- (void)reportGameControllerInteraction {
	dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (int64_t)(3.0 * NSEC_PER_SEC)),
				   dispatch_get_main_queue(), ^{
		int interactions = 0;
		for (UIScene *scene in UIApplication.sharedApplication.connectedScenes) {
			if (![scene isKindOfClass:UIWindowScene.class]) {
				continue;
			}
			for (UIWindow *w in ((UIWindowScene *)scene).windows) {
				for (id<UIInteraction> i in w.interactions) {
					if ([i isKindOfClass:GCEventInteraction.class]) {
						interactions++;
					}
				}
			}
		}
		openD3_Apple_BlackBoxLog("visionOS: GCEventInteraction count=%d controllers=%lu",
								 interactions, (unsigned long)GCController.controllers.count);
	});
}

@end
