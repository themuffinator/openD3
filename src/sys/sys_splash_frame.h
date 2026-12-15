// Copyright (C) 2026 DarkMatter Productions. GPL-3.0-or-later.

#ifndef __SYS_SPLASH_FRAME_H__
#define __SYS_SPLASH_FRAME_H__

#include <math.h>
#include <stdint.h>

/*
The startup splash's activity scroller runs along the bottom of
assets/splash/doom3_splash.bmp (512x384): a dark scorched-iron UAC conduit
channel with segmented ribs and furnace nodes, a fiery crimson heat bloom cast
upward onto the obsidian backdrop, and a dynamic-length fiery red hellfire
wave accompanied by an incommensurate chasing crimson filament and trailing
velocity-stretched embers. Both the Windows (GDI DIB) and POSIX/macOS (SDL3)
splashes compose from this header so every platform stays visually identical.
*/

static const int SYS_SPLASH_FRAME_REF_WIDTH = 512;
static const int SYS_SPLASH_FRAME_REF_HEIGHT = 384;

// The composited strip along the bottom edge, in reference pixels:
//   rows 364..372 : fiery red heat reflection cast onto the backdrop above the rail
//   row  373      : top scorched-iron conduit rail
//   rows 374..382 : recessed dark conduit channel (9 px tall)
//   row  383      : bottom dark bevel lip
static const int SYS_SPLASH_STRIP_TOP = 364;
static const int SYS_SPLASH_STRIP_HEIGHT = SYS_SPLASH_FRAME_REF_HEIGHT - SYS_SPLASH_STRIP_TOP;

// Name and version label (ENGINE_VERSION) in the bottom-right corner, sitting
// cleanly above the scroller strip in warm ember-ash over the dark obsidian ground.
static const int SYS_SPLASH_LABEL_RIGHT = 504;
static const int SYS_SPLASH_LABEL_BOTTOM = 360;
static const int SYS_SPLASH_LABEL_HEIGHT = 12;	// Windows font cell height
static const unsigned char SYS_SPLASH_LABEL_RGB[3] = { 222, 178, 162 };

static inline float Sys_SplashClamp01( float v ) {
	return v < 0.0f ? 0.0f : ( v > 1.0f ? 1.0f : v );
}

static inline float Sys_SplashSmoothstep( float edge0, float edge1, float x ) {
	const float t = Sys_SplashClamp01( ( x - edge0 ) / ( edge1 - edge0 ) );
	return t * t * ( 3.0f - 2.0f * t );
}

static inline unsigned char Sys_SplashByte( float v ) {
	const float c = v < 0.0f ? 0.0f : ( v > 255.0f ? 255.0f : v );
	return static_cast<unsigned char>( c + 0.5f );
}

struct sysSplashWaveState_t {
	float head;
	float tail;
	float length;
	float shimmer;
	float phase;
};

/*
==================
Sys_SplashEvaluateWave

Evaluates one elastic sweeping wave in reference columns. Head and tail follow
separate strictly-increasing eased curves whose separation varies both across
each sweep (compact on entry, elongated mid-sweep, snapping tight on exit) and
from sweep to sweep via irrational-ratio harmonics so successive passes stay
organic rather than robotic.
==================
*/
static inline sysSplashWaveState_t Sys_SplashEvaluateWave(
	float elapsedSec,
	float periodSec,
	float phaseOffset,
	float minLength,
	float minGapMix,
	float maxGapMix,
	float seed
) {
	const float shifted = elapsedSec / periodSec + phaseOffset;
	const float cycle = floorf( shifted );
	const float p = shifted - cycle;

	// Golden-angle harmonics give each sweep a distinct stretch and curve bias.
	const float hA = 0.5f + 0.5f * sinf( cycle * 2.3999632f + seed );
	const float hB = 0.5f + 0.5f * sinf( cycle * 1.1730941f + seed * 2.3f + 1.4f );
	const float stretch = 0.65f * hA + 0.35f * hB;
	const float gapMix = minGapMix + ( maxGapMix - minGapMix ) * stretch;

	const float asym = 0.24f * sinf( cycle * 1.7182818f + seed * 1.7f );
	const float expHead = 1.88f + asym;
	const float expTail = 1.88f - asym * 0.7f;

	const float headCurve = 1.0f - powf( 1.0f - p, expHead );
	const float tailBase = powf( p, expTail );
	const float tailCurve = headCurve * ( 1.0f - gapMix ) + tailBase * gapMix;

	const float startX = -28.0f;
	const float travel = static_cast<float>( SYS_SPLASH_FRAME_REF_WIDTH ) + 64.0f;

	sysSplashWaveState_t state;
	state.head = startX + headCurve * travel;
	state.tail = startX + tailCurve * travel - minLength;
	state.length = state.head - state.tail;
	if ( state.length < 1.0f ) {
		state.length = 1.0f;
	}
	state.shimmer = 0.90f + 0.10f * sinf( elapsedSec * 21.0f + seed * 3.1f );
	state.phase = p;
	return state;
}

/*
==================
Sys_SplashCompositeStrip

Composites the bottom fiery red scroller strip into a width x stripHeight
32-bit pixel buffer (top-down). When basePixels is non-NULL, the scroller is
alpha-blended over basePixels (opaque output, ideal for Win32 BitBlt). When
basePixels is NULL, straight-alpha pixels are written directly (ideal for SDL3
blended textures). Set bgraOrder=true for Win32 BGRA DIBs, false for SDL RGBA32.
==================
*/
static inline void Sys_SplashCompositeStrip(
	const uint8_t *basePixels,
	uint8_t *outPixels,
	int width,
	int stripHeight,
	float elapsedSec,
	bool bgraOrder
) {
	if ( outPixels == NULL || width <= 0 || stripHeight <= 0 ) {
		return;
	}
	if ( elapsedSec < 0.0f ) {
		elapsedSec = 0.0f;
	}

	const float fadeIn = Sys_SplashSmoothstep( 0.0f, 0.16f, elapsedSec );

	// Primary dynamic-length fiery crimson-red surge (~1.82 s period, 24..265 px span)
	const sysSplashWaveState_t mainWave = Sys_SplashEvaluateWave(
		elapsedSec, 1.82f, 0.06f, 24.0f, 0.22f, 0.88f, 0.40f );

	// Secondary chasing ember filament on an incommensurate period (~2.53 s) so
	// the two waves periodically overtake and superpose in a molten flare
	const sysSplashWaveState_t echoWave = Sys_SplashEvaluateWave(
		elapsedSec, 2.53f, 0.54f, 14.0f, 0.12f, 0.40f, 2.75f );

	// Three velocity-stretched fiery embers trailing behind the primary wake
	float moteX[3];
	float moteStrength[3];
	for ( int m = 0; m < 3; ++m ) {
		const float lag = 12.0f + m * 15.0f + 7.0f * sinf( elapsedSec * ( 4.5f + m * 1.4f ) + m * 2.1f );
		moteX[m] = mainWave.tail - lag;
		const float pulse = 0.52f + 0.48f * sinf( elapsedSec * ( 7.8f + m * 2.5f ) + m * 1.9f );
		const float env = Sys_SplashSmoothstep( 0.04f, 0.20f, mainWave.phase ) *
			( 1.0f - Sys_SplashSmoothstep( 0.78f, 0.98f, mainWave.phase ) );
		moteStrength[m] = ( 0.68f - m * 0.16f ) * pulse * env;
	}

	// Slow ambient furnace smolder so the conduit feels hot between passes
	const float ambientBreath = 0.55f + 0.45f * sinf( elapsedSec * 2.3f );

	const float invW = static_cast<float>( SYS_SPLASH_FRAME_REF_WIDTH ) / static_cast<float>( width );
	const float invH = static_cast<float>( SYS_SPLASH_STRIP_HEIGHT ) / static_cast<float>( stripHeight );

	// Reference vertical zones inside [0, SYS_SPLASH_STRIP_HEIGHT):
	//   0.0 .. 9.0  : crimson heat reflection spill above the rail
	//   9.0 .. 10.0 : top scorched-iron conduit rail
	//  10.0 .. 19.0 : dark recessed UAC conduit channel (center at 14.5)
	//  19.0 .. 20.0 : bottom bevel lip
	const float railY = 9.0f;
	const float channelTop = 10.0f;
	const float channelBottom = 19.0f;
	const float channelMid = 14.5f;
	const float channelHalf = 4.5f;

	for ( int py = 0; py < stripHeight; ++py ) {
		const float ry = ( static_cast<float>( py ) + 0.5f ) * invH;
		const bool inSpill = ( ry < railY );
		const bool inRail = ( ry >= railY && ry < channelTop );
		const bool inChannel = ( ry >= channelTop && ry < channelBottom );
		const bool inBottomLip = ( ry >= channelBottom );

		// Forward-angled flame slash shear across the channel height (~48 deg)
		const float dy = ry - channelMid;
		const float normDy = inChannel ? fabsf( dy ) / channelHalf : 1.0f;
		const float slantOffset = inChannel ? ( -dy * 1.10f ) : ( inRail ? 5.2f : ( inBottomLip ? -5.2f : 0.0f ) );
		const float coreProfile = inChannel ? expf( -normDy * normDy * 3.8f ) : 0.0f;
		const float bodyProfile = inChannel ? ( 1.0f - 0.34f * normDy * normDy ) : 0.0f;
		const float echoVert = inChannel ? expf( -normDy * normDy * 6.5f ) : 0.0f;
		const float spillFalloff = inSpill ? powf( Sys_SplashClamp01( ry / railY ), 2.30f ) : 0.0f;

		const int rowBase = py * width * 4;
		for ( int px = 0; px < width; ++px ) {
			const float rx = ( static_cast<float>( px ) + 0.5f ) * invW;

			// Evaluate primary fiery wave at sheared horizontal coordinate
			const float mx = rx - slantOffset;
			float mainMask = 0.0f;
			float mainU = 0.0f;
			if ( mx >= mainWave.tail - 18.0f && mx <= mainWave.head + 10.0f ) {
				mainU = Sys_SplashClamp01( ( mx - mainWave.tail ) / mainWave.length );
				const float tailFade = Sys_SplashSmoothstep( mainWave.tail - 16.0f, mainWave.tail + mainWave.length * 0.38f, mx );
				const float headEdge = 1.0f - Sys_SplashSmoothstep( mainWave.head - 1.4f, mainWave.head + 2.4f, mx );
				mainMask = tailFade * headEdge;
			}

			// Dual-frequency turbulent flame flicker traveling along the beam
			const float flameRipple = 0.87f
				+ 0.08f * sinf( rx * 0.130f - elapsedSec * 16.0f )
				+ 0.05f * sinf( rx * 0.285f - elapsedSec * 23.5f + dy * 0.45f );
			const float mainEnergy = mainMask * ( 0.28f + 0.72f * powf( mainU, 0.85f ) ) * flameRipple * mainWave.shimmer;

			// Incandescent fiery orange-gold leading edge blade
			const float headDist = fabsf( mx - mainWave.head );
			const float headSpark = expf( -( headDist * headDist ) / 18.0f ) * mainWave.shimmer;

			// Secondary chasing crimson filament
			const float ex = rx - slantOffset * 0.75f;
			float echoMask = 0.0f;
			float echoU = 0.0f;
			if ( ex >= echoWave.tail - 10.0f && ex <= echoWave.head + 6.0f ) {
				echoU = Sys_SplashClamp01( ( ex - echoWave.tail ) / echoWave.length );
				const float eTail = Sys_SplashSmoothstep( echoWave.tail - 9.0f, echoWave.tail + echoWave.length * 0.42f, ex );
				const float eHead = 1.0f - Sys_SplashSmoothstep( echoWave.head - 1.2f, echoWave.head + 2.2f, ex );
				echoMask = eTail * eHead;
			}
			const float echoEnergy = echoMask * ( 0.25f + 0.75f * echoU ) * 0.76f;
			const float echoTipDist = fabsf( ex - echoWave.head );
			const float echoTip = expf( -( echoTipDist * echoTipDist ) / 11.0f ) * 0.65f;

			// Trailing velocity-stretched fiery embers behind the primary wake
			float moteEnergy = 0.0f;
			for ( int m = 0; m < 3; ++m ) {
				const float dm = rx - moteX[m];
				if ( dm > -14.0f && dm < 6.0f ) {
					const float sigma = dm < 0.0f ? 28.0f : 5.5f;
					moteEnergy += expf( -( dm * dm ) / sigma ) * moteStrength[m];
				}
			}

			// Combined local excitation (superposition boosts when waves intersect)
			const float superpose = mainEnergy * echoEnergy * 1.45f;
			const float totalExcite = Sys_SplashClamp01( mainEnergy + echoEnergy * 0.65f + headSpark * 0.85f + superpose );

			float r = 0.0f;
			float g = 0.0f;
			float b = 0.0f;
			float a = 0.0f;

			if ( inSpill ) {
				// Fiery red-crimson heat glow blooming upward onto the dark obsidian backdrop
				const float beamSpill =
					Sys_SplashClamp01( mainEnergy * 0.92f + headSpark * 1.00f + echoEnergy * 0.52f + moteEnergy * 0.34f );
				const float halo = beamSpill * spillFalloff;
				if ( halo > 0.002f ) {
					const float hot = Sys_SplashClamp01( headSpark * 0.76f + superpose );
					r = 216.0f + 39.0f * hot;
					g = 24.0f + 98.0f * hot;
					b = 6.0f + 34.0f * hot;
					a = ( 0.035f * spillFalloff * ambientBreath + 0.44f * halo ) * fadeIn;
				} else {
					a = 0.035f * spillFalloff * ambientBreath * fadeIn;
					r = 112.0f;
					g = 12.0f;
					b = 6.0f;
				}
			} else if ( inRail ) {
				// Crisp 1 px top scorched-iron rail that glows molten red-orange over the beam
				const float lit = Sys_SplashClamp01( totalExcite * 1.15f );
				r = 66.0f + 189.0f * lit;
				g = 26.0f + 114.0f * lit;
				b = 22.0f + 44.0f * lit;
				a = ( 0.80f + 0.19f * lit ) * fadeIn;
			} else if ( inBottomLip ) {
				// Bottom bevel lip catching crimson specular reflection
				const float lit = Sys_SplashClamp01( totalExcite * 0.90f );
				r = 18.0f + 210.0f * lit;
				g = 6.0f + 42.0f * lit;
				b = 5.0f + 12.0f * lit;
				a = ( 0.92f + 0.07f * lit ) * fadeIn;
			} else {
				// Recessed dark scorched-iron conduit channel (rows 374..382)
				const float wallShade = 1.0f - 0.42f * normDy * normDy;
				r = 16.0f * wallShade;
				g = 6.0f * wallShade;
				b = 5.0f * wallShade;

				// Subtle ambient deep-crimson furnace shimmer in the resting channel
				const float ambientWave = 0.5f + 0.5f * sinf( rx * 0.024f - elapsedSec * 1.9f );
				const float amb = ( 0.045f + 0.055f * ambientWave * ambientBreath ) * bodyProfile;
				r += 118.0f * amb;
				g += 14.0f * amb;
				b += 5.0f * amb;

				// Subtle conduit cell divider ribs every 16 px and furnace nodes every 64 px
				const float cellPhase = fmodf( rx, 16.0f );
				const float isDivider = ( cellPhase < 1.0f || cellPhase > 15.0f ) ? 1.0f : 0.0f;
				const float nodePhase = fmodf( rx + 32.0f, 64.0f ) - 32.0f;
				const float nodeDistSq = nodePhase * nodePhase * 0.55f + dy * dy * 1.6f;
				const float nodeShape = expf( -nodeDistSq * 0.42f );

				// Primary fiery red ramp: blood crimson -> hellfire red -> blazing fiery orange
				const float fireMix = Sys_SplashSmoothstep( 0.06f, 0.74f, mainU );
				const float moltenMix = Sys_SplashSmoothstep( 0.66f, 0.99f, mainU );
				const float mR = ( 136.0f + 104.0f * fireMix + 15.0f * moltenMix );
				const float mG = ( 10.0f + 38.0f * fireMix + 96.0f * moltenMix );
				const float mB = ( 4.0f + 6.0f * fireMix + 28.0f * moltenMix );

				const float mIntensity = mainEnergy * bodyProfile;
				r += mR * mIntensity;
				g += mG * mIntensity;
				b += mB * mIntensity;

				// Searing molten inner plasma core along the channel centerline
				const float coreBoost = ( mainEnergy * ( 0.45f + 0.55f * mainU ) + headSpark * 0.95f ) * coreProfile;
				r += 255.0f * coreBoost;
				g += 118.0f * coreBoost;
				b += 26.0f * coreBoost;

				// Incandescent hot leading-edge slanted blade highlight
				const float blade = headSpark * ( 0.55f + 0.45f * coreProfile );
				r += 255.0f * blade;
				g += 186.0f * blade;
				b += 78.0f * blade;

				// Secondary intense scarlet-crimson chasing filament
				const float eInt = ( echoEnergy * echoVert + echoTip * coreProfile * 0.75f );
				r += 238.0f * eInt;
				g += 34.0f * eInt;
				b += 8.0f * eInt;

				// Additive superposition molten flare when the two waves cross
				if ( superpose > 0.01f ) {
					const float flare = superpose * ( 0.45f + 0.55f * coreProfile );
					r += 255.0f * flare;
					g += 152.0f * flare;
					b += 46.0f * flare;
				}

				// Trailing velocity-stretched hot embers (tight glowing sparks)
				if ( moteEnergy > 0.01f ) {
					const float mGlow = moteEnergy * echoVert;
					r += 252.0f * mGlow;
					g += 88.0f * mGlow;
					b += 18.0f * mGlow;
				}

				// Conduit cell divider etching (subtle UAC physical vent ribs)
				if ( isDivider > 0.5f ) {
					const float etch = 0.72f + 0.14f * headSpark;
					r *= etch;
					g *= etch;
					b *= etch;
				}

				// Furnace energy node pip that flares crimson-orange as fire passes across it
				if ( nodeShape > 0.02f ) {
					const float nodeLit = 0.16f + 1.10f * totalExcite;
					r += 236.0f * nodeShape * nodeLit;
					g += 58.0f * nodeShape * nodeLit;
					b += 14.0f * nodeShape * nodeLit;
				}

				// Crisp edge vignette at far left & right (6 px) so the conduit feels framed
				const float edgeFade = Sys_SplashSmoothstep( 0.0f, 6.0f, rx ) *
					Sys_SplashSmoothstep( 0.0f, 6.0f, static_cast<float>( SYS_SPLASH_FRAME_REF_WIDTH ) - rx );
				const float frameDim = 0.58f + 0.42f * edgeFade;
				r *= frameDim;
				g *= frameDim;
				b *= frameDim;

				a = ( 0.88f + 0.11f * totalExcite ) * fadeIn;
			}

			const int idx = rowBase + px * 4;
			const float clampedA = Sys_SplashClamp01( a );
			const float clampedR = r > 255.0f ? 255.0f : ( r < 0.0f ? 0.0f : r );
			const float clampedG = g > 255.0f ? 255.0f : ( g < 0.0f ? 0.0f : g );
			const float clampedB = b > 255.0f ? 255.0f : ( b < 0.0f ? 0.0f : b );

			if ( basePixels != NULL ) {
				const float invA = 1.0f - clampedA;
				const float baseB = static_cast<float>( bgraOrder ? basePixels[idx + 0] : basePixels[idx + 2] );
				const float baseG = static_cast<float>( basePixels[idx + 1] );
				const float baseR = static_cast<float>( bgraOrder ? basePixels[idx + 2] : basePixels[idx + 0] );

				const unsigned char outR = Sys_SplashByte( baseR * invA + clampedR * clampedA );
				const unsigned char outG = Sys_SplashByte( baseG * invA + clampedG * clampedA );
				const unsigned char outB = Sys_SplashByte( baseB * invA + clampedB * clampedA );

				if ( bgraOrder ) {
					outPixels[idx + 0] = outB;
					outPixels[idx + 1] = outG;
					outPixels[idx + 2] = outR;
					outPixels[idx + 3] = 255;
				} else {
					outPixels[idx + 0] = outR;
					outPixels[idx + 1] = outG;
					outPixels[idx + 2] = outB;
					outPixels[idx + 3] = 255;
				}
			} else {
				const unsigned char outR = Sys_SplashByte( clampedR );
				const unsigned char outG = Sys_SplashByte( clampedG );
				const unsigned char outB = Sys_SplashByte( clampedB );
				const unsigned char outA = Sys_SplashByte( clampedA * 255.0f );
				if ( bgraOrder ) {
					outPixels[idx + 0] = outB;
					outPixels[idx + 1] = outG;
					outPixels[idx + 2] = outR;
					outPixels[idx + 3] = outA;
				} else {
					outPixels[idx + 0] = outR;
					outPixels[idx + 1] = outG;
					outPixels[idx + 2] = outB;
					outPixels[idx + 3] = outA;
				}
			}
		}
	}
}

#endif // !__SYS_SPLASH_FRAME_H__
