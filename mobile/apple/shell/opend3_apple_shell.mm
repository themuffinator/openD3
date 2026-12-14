// Copyright (C) 2026 DarkMatter Productions. GPL-3.0-or-later.
/*
 * Apple mobile (iOS, iPadOS, visionOS) app shell coordinator.
 *
 * Bridges pure C++ policy logic in src/sys/macos/AppleMobileCore.h to the
 * Objective-C shell modules and implements the weak engine lifecycle hooks
 * declared in src/sys/macos/macos_sdl3_main.cpp.
 */
#import <Foundation/Foundation.h>
#import <UIKit/UIKit.h>
#import "../compat/opend3_apple_compat.h"

#include "../../../src/sys/macos/AppleMobileCore.h"
#include "../../../src/sys/macos/AppleTouchBridge.h"
#include "opend3_apple_audio.h"
#include "opend3_apple_blackbox.h"
#include "opend3_apple_bridge.h"
#include "opend3_apple_metrics.h"
#include "opend3_apple_mods.h"
#include "opend3_apple_mvkenv.h"
#include "opend3_apple_onboarding.h"
#include "opend3_apple_settings.h"
#include "opend3_apple_touch.h"
#include "opend3_apple_url.h"

#include <atomic>
#include <cstdio>
#include <cstring>
#include <dlfcn.h>
#include <exception>
#include <string>
#include <time.h>
#include <typeinfo>
#include <vector>

namespace {

std::atomic<bool> g_appPaused{ false };
std::atomic<bool> g_firstFramePresented{ false };
double g_lastFrameTimestamp = 0.0;

double MonotonicSeconds(void) {
	struct timespec ts;
	clock_gettime(CLOCK_MONOTONIC, &ts);
	return static_cast<double>(ts.tv_sec) + static_cast<double>(ts.tv_nsec) * 1e-9;
}

void InstallMemoryPressureObserver(void) {
	dispatch_queue_t q = dispatch_queue_create("com.darkmatter.opend3.mempressure", DISPATCH_QUEUE_SERIAL);
	dispatch_source_t src = dispatch_source_create(
		DISPATCH_SOURCE_TYPE_MEMORYPRESSURE,
		0,
		DISPATCH_MEMORYPRESSURE_WARN | DISPATCH_MEMORYPRESSURE_CRITICAL,
		q);
	if (src == nullptr) {
		return;
	}
	dispatch_source_set_event_handler(src, ^{
		const unsigned long flags = dispatch_source_get_data(src);
		openD3_Apple_BlackBoxLog("memory pressure: %s",
								 (flags & DISPATCH_MEMORYPRESSURE_CRITICAL) ? "CRITICAL" : "warning");
	});
	dispatch_resume(src);
	CFRetain((CFTypeRef)src);
}

void openD3_Apple_TerminateHandler(void) {
	try {
		const std::exception_ptr current = std::current_exception();
		if (current) {
			std::rethrow_exception(current);
		} else {
			openD3_Apple_BlackBoxLog("std::terminate invoked with no active exception");
		}
	} catch (const std::exception &ex) {
		openD3_Apple_BlackBoxLog("std::terminate C++ exception %s: %s", typeid(ex).name(), ex.what());
	} catch (...) {
		openD3_Apple_BlackBoxLog("std::terminate unknown C++ exception");
	}
	std::abort();
}

void ProbeUnifiedGameModule(void) {
	@autoreleasepool {
		// CORE-07 unified game module: Frameworks/game_arm64.dylib exports GetGameAPI.
		NSString *fwPath = [NSBundle.mainBundle.privateFrameworksPath
			stringByAppendingPathComponent:@"game_arm64.dylib"];
		void *handle = dlopen(fwPath.fileSystemRepresentation, RTLD_NOW | RTLD_LOCAL);
		if (handle != nullptr) {
			const bool hasEntry = (dlsym(handle, "GetGameAPI") != nullptr);
			openD3_Apple_BlackBoxLog("amfi probe: game_arm64.dylib OK (GetGameAPI=%s)",
									 hasEntry ? "present" : "MISSING");
			dlclose(handle);
		} else {
			const char *err = dlerror();
			openD3_Apple_BlackBoxLog("amfi probe: game_arm64.dylib unavailable (%s)",
									 err ? err : "unknown");
		}
	}
}

void InstallAppLifecycleObservers(void) {
	@autoreleasepool {
		NSNotificationCenter *nc = NSNotificationCenter.defaultCenter;
		[nc addObserverForName:UIApplicationWillResignActiveNotification
						object:nil
						 queue:NSOperationQueue.mainQueue
					usingBlock:^(NSNotification *note) {
						(void)note;
						g_appPaused.store(true, std::memory_order_release);
						openD3_Apple_AudioSetBackgrounded(true);
						openD3_Apple_BlackBoxLog("lifecycle: will resign active");
					}];
		[nc addObserverForName:UIApplicationDidEnterBackgroundNotification
						object:nil
						 queue:NSOperationQueue.mainQueue
					usingBlock:^(NSNotification *note) {
						(void)note;
						g_appPaused.store(true, std::memory_order_release);
						openD3_Apple_AudioSetBackgrounded(true);
						openD3_Apple_BlackBoxLog("lifecycle: did enter background");
					}];
		[nc addObserverForName:UIApplicationDidBecomeActiveNotification
						object:nil
						 queue:NSOperationQueue.mainQueue
					usingBlock:^(NSNotification *note) {
						(void)note;
						g_appPaused.store(false, std::memory_order_release);
						openD3_Apple_AudioSetBackgrounded(false);
						openD3_Apple_BlackBoxLog("lifecycle: did become active");
					}];
	}
}

} // namespace

__attribute__((constructor))
static void openD3_Apple_ShellPreMainInit(void) {
	openD3_Apple_BlackBoxInit();
	std::set_terminate(&openD3_Apple_TerminateHandler);
	InstallMemoryPressureObserver();
	openD3_Apple_BlackBoxLog("shell: pre-main init (mvk.env=%s)", openD3_Apple_MvkEnvApplied());
	ProbeUnifiedGameModule();
}

// ---------------------------------------------------------------------------
// C bridges to src/sys/macos/AppleMobileCore.h
// ---------------------------------------------------------------------------

extern "C" int openD3_Apple_CoreIsAllowedMvkEnvKey(const char *key) {
	if (key == nullptr) {
		return 0;
	}
	return opend3::apple::IsAllowedMvkEnvKey(key) ? 1 : 0;
}

extern "C" void openD3_Apple_CoreClassifyQ4Base(
	const char *const *fileNames,
	int fileCount,
	opend3AppleAssetReport_t *outReport) {
	if (outReport == nullptr) {
		return;
	}
	std::vector<std::string> names;
	if (fileNames != nullptr && fileCount > 0) {
		names.reserve(static_cast<std::size_t>(fileCount));
		for (int i = 0; i < fileCount; ++i) {
			if (fileNames[i] != nullptr) {
				names.emplace_back(fileNames[i]);
			}
		}
	}
	const opend3::apple::RetailAssetReport report = opend3::apple::ClassifyRetailQ4BaseFiles(names);
	outReport->state = static_cast<opend3AppleAssetState_t>(report.state);
	outReport->foundOfficialPaks = report.foundOfficialPaks;
	outReport->requiredOfficialPaks = report.requiredOfficialPaks;
	outReport->hasLanguageZpak = report.hasLanguageZpak;

	std::string missing;
	for (std::size_t i = 0; i < report.missingPaks.size() && i < 6; ++i) {
		if (!missing.empty()) {
			missing += ", ";
		}
		missing += report.missingPaks[i];
	}
	if (report.missingPaks.size() > 6) {
		missing += ", ...";
	}
	std::snprintf(outReport->missingSummary, sizeof(outReport->missingSummary), "%s", missing.c_str());

	std::string collisions;
	for (std::size_t i = 0; i < report.collidingNames.size() && i < 4; ++i) {
		if (!collisions.empty()) {
			collisions += ", ";
		}
		collisions += report.collidingNames[i];
	}
	std::snprintf(outReport->collisionSummary, sizeof(outReport->collisionSummary), "%s", collisions.c_str());
}

extern "C" int openD3_Apple_CoreValidateModDir(
	const char *dirName,
	const char *const *entries,
	int entryCount) {
	if (dirName == nullptr) {
		return static_cast<int>(opend3::apple::ModValidationResult::InvalidName);
	}
	std::vector<std::string> list;
	if (entries != nullptr && entryCount > 0) {
		list.reserve(static_cast<std::size_t>(entryCount));
		for (int i = 0; i < entryCount; ++i) {
			if (entries[i] != nullptr) {
				list.emplace_back(entries[i]);
			}
		}
	}
	return static_cast<int>(opend3::apple::ValidateDataOnlyModDirectory(dirName, list));
}

extern "C" int openD3_Apple_CoreParseURL(const char *url, char *outArg, size_t outArgSize) {
	if (outArg != nullptr && outArgSize > 0) {
		outArg[0] = '\0';
	}
	if (url == nullptr) {
		return static_cast<int>(opend3::apple::DeepLinkKind::Invalid);
	}
	const opend3::apple::DeepLinkAction action = opend3::apple::ParseDeepLinkURL(url);
	if (outArg != nullptr && outArgSize > 0 && !action.argument.empty()) {
		std::snprintf(outArg, outArgSize, "%s", action.argument.c_str());
	}
	return static_cast<int>(action.kind);
}

extern "C" void openD3_Apple_CoreFloatingStick(
	float originX, float originY, float curX, float curY, float maxRadius, float deadzone,
	float *outSide, float *outForward) {
	const opend3::apple::TouchStickAxes axes =
		opend3::apple::ComputeFloatingStick(originX, originY, curX, curY, maxRadius, deadzone);
	if (outSide != nullptr) {
		*outSide = axes.side;
	}
	if (outForward != nullptr) {
		*outForward = axes.forward;
	}
}

extern "C" void openD3_Apple_CoreTouchLook(
	float dx, float dy, float sensDegPer100Pt, bool invertY,
	float *outYaw, float *outPitch) {
	const opend3::apple::LookAnglesDelta look =
		opend3::apple::ComputeTouchLookDegrees(dx, dy, sensDegPer100Pt, invertY);
	if (outYaw != nullptr) {
		*outYaw = look.yawDegrees;
	}
	if (outPitch != nullptr) {
		*outPitch = look.pitchDegrees;
	}
}

extern "C" void openD3_Apple_CoreGyroLook(
	float yawRadSec, float pitchRadSec, float dt, float sens, float deadzoneDegSec, bool invertY,
	float *outYaw, float *outPitch) {
	const opend3::apple::LookAnglesDelta look =
		opend3::apple::ComputeGyroLookDegrees(yawRadSec, pitchRadSec, dt, sens, deadzoneDegSec, invertY);
	if (outYaw != nullptr) {
		*outYaw = look.yawDegrees;
	}
	if (outPitch != nullptr) {
		*outPitch = look.pitchDegrees;
	}
}

extern "C" void openD3_Apple_CoreTapNDC(
	float xPt, float yPt, float widthPt, float heightPt,
	float *outNdcX, float *outNdcY) {
	const opend3::apple::ScreenTapNDC ndc =
		opend3::apple::ViewPointToScreenTapNDC(xPt, yPt, widthPt, heightPt);
	if (outNdcX != nullptr) {
		*outNdcX = ndc.x;
	}
	if (outNdcY != nullptr) {
		*outNdcY = ndc.y;
	}
}

extern "C" void openD3_Apple_CoreHudInsets(
	float safeTopPt, float chromeBottomPt, float safeBottomPt, float thumbDeckTopPt, float viewHeightPt,
	float *outTopPt, float *outBottomEdgePt) {
	const opend3::apple::TouchHudInsets insets =
		opend3::apple::ComputeTouchHudInsets(safeTopPt, chromeBottomPt, safeBottomPt, thumbDeckTopPt, viewHeightPt);
	if (outTopPt != nullptr) {
		*outTopPt = insets.topWindowPoints;
	}
	if (outBottomEdgePt != nullptr) {
		*outBottomEdgePt = insets.bottomEdgeWindowPoints;
	}
}

// ---------------------------------------------------------------------------
// Engine lifecycle hooks (weakly referenced by src/sys/macos/macos_sdl3_main.cpp)
// ---------------------------------------------------------------------------

extern "C" void openD3_Apple_OnEngineThreadStarted(void) {
	openD3_Apple_BlackBoxLog("shell: engine thread adopted and running");
	g_lastFrameTimestamp = MonotonicSeconds();
}

extern "C" void openD3_Apple_MainReady(void) {
	InstallAppLifecycleObservers();
	openD3_Apple_AudioInit();
	openD3_Apple_MetricsInit();
	openD3_Apple_SettingsApply();
	openD3_Apple_TouchSetup();
	openD3_Apple_BridgeStart();
	openD3_Apple_MarkEngineReadyForURLs();
	openD3_Apple_BlackBoxLog("shell: main ready");
}

extern "C" bool openD3_Apple_ShouldPauseFrameLoop(void) {
	return g_appPaused.load(std::memory_order_acquire);
}

// The engine pthread has no run loop to drain autorelease pools, so each hook
// drains its own; without one, objects the frameworks autorelease here would
// pile up until the thread exits.
extern "C" void openD3_Apple_PreFrame(void) {
	@autoreleasepool {
		const double now = MonotonicSeconds();
		const float dt = g_lastFrameTimestamp > 0.0 ? static_cast<float>(now - g_lastFrameTimestamp) : (1.0f / 60.0f);
		g_lastFrameTimestamp = now;

		openD3_Apple_AudioTickFrame(dt);
		openD3_Apple_TouchFrame();
		openD3_Apple_DrainPendingURLs();
		openD3_Apple_DrainConsoleCommands();
	}
}

extern "C" void openD3_Apple_PostFrame(void) {
	@autoreleasepool {
		const double now = MonotonicSeconds();
		const double frameMs = g_lastFrameTimestamp > 0.0 ? (now - g_lastFrameTimestamp) * 1000.0 : 0.0;
		openD3_Apple_MetricsRecordFrame(frameMs);

		if (!g_firstFramePresented.exchange(true, std::memory_order_acq_rel)) {
			openD3_Apple_DismissStartupLoadingOverlay();
		}
	}
}
