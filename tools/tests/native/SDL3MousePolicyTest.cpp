// Copyright (C) 2026 DarkMatter Productions

#include "src/sys/sdl3/SDL3MousePolicy.h"

#include <cstdio>

static int failures = 0;

static void Expect( bool condition, const char *name ) {
	if ( !condition ) {
		std::fprintf( stderr, "FAIL: %s\n", name );
		++failures;
	}
}

using opend3::sdl3::EvaluateMousePolicy;
using opend3::sdl3::MousePolicyDecision;
using opend3::sdl3::MousePolicyInput;

static MousePolicyInput BaseActiveWindow( bool fullscreen ) {
	MousePolicyInput in{};
	in.ownsSystemPointer = true;
	in.activeApp = true;
	in.fullscreen = fullscreen;
	in.pointerInsideWindow = true;
	return in;
}

int main() {
	// 1. Live gameplay grabs mouse and hides cursor once captured.
	{
		MousePolicyInput in = BaseActiveWindow( false );
		const MousePolicyDecision beforeCapture = EvaluateMousePolicy( in );
		Expect( beforeCapture.shouldGrab, "windowed gameplay requests grab" );
		in.mouseCaptured = true;
		const MousePolicyDecision captured = EvaluateMousePolicy( in );
		Expect( captured.shouldGrab && captured.shouldHideCursor, "windowed gameplay captured hides cursor" );

		MousePolicyInput fs = BaseActiveWindow( true );
		fs.mouseReleased = true; // fullscreen gameplay ignores stale windowed release
		Expect( EvaluateMousePolicy( fs ).shouldGrab, "fullscreen gameplay grabs even if mouseReleased was set" );
	}

	// 2. Non-interactive level loads and init screens disable grab and hide cursor (windowed & fullscreen).
	for ( int fsIndex = 0; fsIndex < 2; ++fsIndex ) {
		const bool fullscreen = ( fsIndex != 0 );
		MousePolicyInput in = BaseActiveWindow( fullscreen );
		in.loadingOrInitScreen = true;
		const MousePolicyDecision d = EvaluateMousePolicy( in );
		Expect( !d.shouldGrab, fullscreen ? "fullscreen loading/init disables grab" : "windowed loading/init disables grab" );
		Expect( d.shouldHideCursor, fullscreen ? "fullscreen loading/init hides cursor" : "windowed loading/init hides cursor while pointer inside" );
	}

	// 3. Windowed loading/init restores OS cursor when pointer leaves window or window loses focus.
	{
		MousePolicyInput outside = BaseActiveWindow( false );
		outside.loadingOrInitScreen = true;
		outside.pointerInsideWindow = false;
		const MousePolicyDecision dOut = EvaluateMousePolicy( outside );
		Expect( !dOut.shouldGrab && !dOut.shouldHideCursor, "windowed loading/init shows cursor when pointer outside window" );

		MousePolicyInput unfocused = BaseActiveWindow( false );
		unfocused.loadingOrInitScreen = true;
		unfocused.activeApp = false;
		const MousePolicyDecision dUnfocus = EvaluateMousePolicy( unfocused );
		Expect( !dUnfocus.shouldGrab && !dUnfocus.shouldHideCursor, "windowed loading/init shows cursor when unfocused" );

		MousePolicyInput fsUnfocused = BaseActiveWindow( true );
		fsUnfocused.loadingOrInitScreen = true;
		fsUnfocused.activeApp = false;
		const MousePolicyDecision dFsUnfocus = EvaluateMousePolicy( fsUnfocused );
		Expect( !dFsUnfocus.shouldGrab && !dFsUnfocus.shouldHideCursor, "fullscreen loading/init shows cursor when unfocused" );
	}

	// 4. Hidden / minimized / in_mouse=0 windows never grab or hide the host cursor during loading/init.
	{
		MousePolicyInput hidden = BaseActiveWindow( false );
		hidden.ownsSystemPointer = false;
		hidden.loadingOrInitScreen = true;
		const MousePolicyDecision d = EvaluateMousePolicy( hidden );
		Expect( !d.shouldGrab && !d.shouldHideCursor, "hidden/disabled-pointer window during loading/init never hides desktop cursor" );
	}

	// 5. Interactive GUI / MessageBox / System Check / Console during loading or init takes precedence.
	{
		MousePolicyInput dialog = BaseActiveWindow( false );
		dialog.loadingOrInitScreen = true;
		dialog.routeMenuMouse = true;
		const MousePolicyDecision d = EvaluateMousePolicy( dialog );
		Expect( !d.shouldGrab && d.shouldHideCursor, "interactive GUI during loading/init routes menu mouse without grab and hides OS cursor for GUI cursor" );

		MousePolicyInput preview = dialog;
		preview.retainedPreviewOpen = true;
		const MousePolicyDecision dPreview = EvaluateMousePolicy( preview );
		Expect( !dPreview.shouldGrab && !dPreview.shouldHideCursor, "RetainedUI preview during loading/init shows OS cursor" );
	}

	// 6. Editor active during loading or init keeps OS cursor visible and ungrabbed.
	{
		MousePolicyInput editor = BaseActiveWindow( false );
		editor.loadingOrInitScreen = true;
		editor.editorActive = true;
		const MousePolicyDecision d = EvaluateMousePolicy( editor );
		Expect( !d.shouldGrab && !d.shouldHideCursor, "editor active during loading/init disables grab and shows OS cursor" );
	}

	// 7. Transitioning out of loading/init into gameplay re-enables mouse grab.
	{
		MousePolicyInput in = BaseActiveWindow( false );
		in.loadingOrInitScreen = true;
		Expect( !EvaluateMousePolicy( in ).shouldGrab, "loading phase does not grab" );
		in.loadingOrInitScreen = false;
		Expect( EvaluateMousePolicy( in ).shouldGrab, "gameplay after loading re-enables grab" );
	}

	// 8. Exhaustive invariants across all 2^12 = 4096 input combinations.
	for ( unsigned mask = 0; mask < ( 1u << 12 ); ++mask ) {
		MousePolicyInput in{};
		in.ownsSystemPointer   = ( mask & ( 1u << 0 ) ) != 0;
		in.activeApp           = ( mask & ( 1u << 1 ) ) != 0;
		in.fullscreen          = ( mask & ( 1u << 2 ) ) != 0;
		in.pointerInsideWindow = ( mask & ( 1u << 3 ) ) != 0;
		in.mouseCaptured       = ( mask & ( 1u << 4 ) ) != 0;
		in.mouseReleased       = ( mask & ( 1u << 5 ) ) != 0;
		in.movingWindow        = ( mask & ( 1u << 6 ) ) != 0;
		in.printScreenReleased = ( mask & ( 1u << 7 ) ) != 0;
		in.routeMenuMouse      = ( mask & ( 1u << 8 ) ) != 0;
		in.retainedPreviewOpen = ( mask & ( 1u << 9 ) ) != 0;
		in.loadingOrInitScreen = ( mask & ( 1u << 10 ) ) != 0;
		in.editorActive        = ( mask & ( 1u << 11 ) ) != 0;

		const MousePolicyDecision d = EvaluateMousePolicy( in );
		if ( in.loadingOrInitScreen || in.routeMenuMouse || in.editorActive || !in.activeApp ||
			 !in.ownsSystemPointer || in.printScreenReleased ) {
			Expect( !d.shouldGrab, "invariant: non-gameplay/inactive state never grabs" );
		}
		if ( in.mouseCaptured ) {
			Expect( d.shouldHideCursor, "invariant: captured mouse always hides cursor" );
		}
		if ( !in.mouseCaptured && ( !in.activeApp || ( !in.fullscreen && !in.pointerInsideWindow ) ) ) {
			Expect( !d.shouldHideCursor, "invariant: unfocused or outside windowed cursor is never hidden" );
		}
		if ( !in.mouseCaptured && !in.routeMenuMouse && in.editorActive ) {
			Expect( !d.shouldHideCursor, "invariant: editor shows OS cursor when not routing menu mouse" );
		}
	}

	if ( failures != 0 ) {
		std::fprintf( stderr, "SDL3MousePolicyTest: %d failure(s)\n", failures );
		return 1;
	}
	std::printf( "SDL3MousePolicyTest: all checks passed\n" );
	return 0;
}
