// Copyright (C) 2026 DarkMatter Productions
#ifndef __SDL3_MOUSE_POLICY_H__
#define __SDL3_MOUSE_POLICY_H__

/*
Pure mouse-capture and host-cursor visibility policy for the SDL3 backend
(sdl3_backend.cpp).

During non-interactive level loads and init/startup screens, mouse grab is
disabled (both windowed and fullscreen) and the host OS cursor is hidden while
the window is active and focused (or the pointer is inside it). Whenever an
interactive GUI, modal dialog, console, or editor needs the mouse during those
phases, menu routing or editor mode takes precedence and re-enables mouse use.
*/
namespace opend3::sdl3 {

struct MousePolicyInput {
	bool ownsSystemPointer = false;      // window exists, in_mouse enabled, not hidden/minimized
	bool activeApp = false;              // window has focus / app is foreground
	bool fullscreen = false;             // window is fullscreen
	bool pointerInsideWindow = false;    // pointer is inside the game window
	bool mouseCaptured = false;          // mouse is currently grabbed / relative mode active
	bool mouseReleased = false;          // explicit release requested (win32.mouseReleased)
	bool movingWindow = false;           // user is dragging the window
	bool printScreenReleased = false;    // temporary Win32 PrintScreen focus release
	bool routeMenuMouse = false;         // interactive GUI or console is routing the mouse
	bool retainedPreviewOpen = false;    // RetainedUI preview is open without console
	bool loadingOrInitScreen = false;    // non-interactive level load or init/startup screen
	bool editorActive = false;           // an in-process editor/tool owns the cursor
};

struct MousePolicyDecision {
	bool shouldGrab = false;
	bool shouldHideCursor = false;
};

constexpr MousePolicyDecision EvaluateMousePolicy( const MousePolicyInput &in ) noexcept {
	MousePolicyDecision out{};

	bool grab = true;
	if ( in.printScreenReleased || !in.ownsSystemPointer || in.routeMenuMouse || !in.activeApp ||
		 in.editorActive || in.loadingOrInitScreen ) {
		grab = false;
	}
	if ( !in.fullscreen ) {
		if ( in.mouseReleased || in.movingWindow ) {
			grab = false;
		}
	}
	out.shouldGrab = grab;

	if ( in.mouseCaptured ) {
		out.shouldHideCursor = true;
	} else if ( in.routeMenuMouse && in.activeApp && ( in.fullscreen || in.pointerInsideWindow ) &&
				!in.retainedPreviewOpen ) {
		out.shouldHideCursor = true;
	} else if ( !in.routeMenuMouse && in.loadingOrInitScreen && !in.editorActive &&
				in.ownsSystemPointer && in.activeApp && ( in.fullscreen || in.pointerInsideWindow ) ) {
		out.shouldHideCursor = true;
	} else {
		out.shouldHideCursor = false;
	}

	return out;
}

} // namespace opend3::sdl3

#endif /* !__SDL3_MOUSE_POLICY_H__ */
