# openD3 development roadmap

> **Development status:** openD3 has no release yet. This plan follows the
> current source. What has been run, and how, is in the
> [rebase record](doom3-rebase.md) under "Verified"; nothing here claims more.

This is openD3's plan for closing the gaps between what the openQ4 engine
offers and what a Doom 3 or Resurrection of Evil player can actually use. The
items come from two comparisons with upstream on 29 November 2026: a
file-by-file comparison of the engine trees, and a pass over every category
of upstream's own roadmap against openD3's code. At the time openD3 had last
merged upstream at `85c34e0c5`, and `openq4-upstream/main` was `5440073e8`.

The [rebase record](doom3-rebase.md)'s "Open items" stay the record of what
is open and why; this page says what to do about it, in what order, and what
counts as done. When an item closes, its evidence goes into "Verified" and
the item is removed here.

## How items work

Each item has an ID, a priority and a kind.

- **Priority.** **P0** is evidence and safety: without it other work cannot
  be judged. **P1** is a gap a Doom 3 player meets in the intended product.
  **P2** is broader functionality. **P3** is optional, done when there is
  demand.
- **Kind.**
  - *Merge*: upstream engine work that arrives with the next sync.
  - *Reach*: the engine already has it, but a Doom 3 player cannot use it:
    no menu row, no document, or nothing on the game side calls it.
  - *Game*: upstream built it in its game library, which is under the Quake 4
    SDK licence and must never be copied. openD3 needs its own GPL code in
    `src/game` and `src/d3xp`, and sometimes a change to the game API.
  - *Process*: tests, CI, packaging and release work.

Upstream's work-item IDs (`PAD-05`, `MP-18` and so on) are given where an
item follows one of upstream's, so its acceptance can be read in upstream's
roadmap.

## Overview

| Category | Items | Main remaining work |
| --- | ---: | --- |
| [Upstream sync (SYNC)](#upstream-sync) | 0 | The next merge |
| [Play evidence (PLAY)](#play-evidence) | 2 | Resurrection of Evil, a real match |
| [Game library and API (GAME)](#game-library-and-api) | 7 | Skeletal/subview interpolation, remaining engine services, gate D9 |
| [Interface and settings (MENU)](#interface-and-settings) | 4 | Retained HUD, remaining stock pages, playback controls, follow-ups |
| [Rendering and performance (GFX)](#rendering-and-performance) | 6 | Doom 3 measurement scenarios, Vulkan on Doom 3, the default renderer |
| [Platforms and release (PLAT)](#platforms-and-release) | 6 | Linux and Steam Deck, a first release, the master server |
| [Tooling and documentation (QA)](#tooling-and-documentation) | 4 | CI, the start-up warnings, the last Quake 4 and Prey handling, guides |

## Priorities and sequence

1. **Evidence first** (P0): CI (QA-01) running the [test set](testing.md),
   and Doom 3 measurement scenarios (GFX-03).
2. **Gaps a player meets** (P1): Resurrection of Evil in play (PLAY-02), a real
   multiplayer match (PLAY-03), Linux and the Steam Deck (PLAT-01), clearing
   remaining startup warnings (QA-03), and choosing the master server (PLAT-05).
3. **Broader functionality** (P2): the game-side services the engine already
   asks for, Vulkan qualification, the remaining interface.
4. **Optional** (P3): bots, VR, splitscreen and enhanced physics.

Upstream syncs (SYNC) continue throughout; each one is checked against
"Verified" before it lands.

## Upstream sync

No sync is open. The latest merged upstream through `7001a61a5`
(2026-12-14); the rebase record lists what it brought and "Verified" what was
checked. The next one follows "Syncing with upstream" there.

## Play evidence

- **PLAY-02** Play Resurrection of Evil. *P1.* Open item 1. Done when, with a
  complete RoE install, the expansion's menu parses and its maps are played:
  the grabber, the artifact's slow motion, and the 16-seat scoreboards in
  its own `scoreboard.gui` and `ctfscoreboard.gui`. The renderer's
  `xrayIndex` and the sound world's `SetSlowmo` exist only so the expansion
  compiles; make them work or record why not.
- **PLAY-03** Play a real multiplayer match. *P1; upstream MP-01.* Done when
  two clients fight a Deathmatch or Tourney match on `d3dm1` through to its
  end, and an RoE CTF match is played after PLAY-02.

## Game library and API

These need openD3's own GPL code in `src/game` and `src/d3xp`; some need new
`idGame` calls and a `GAME_API_VERSION` step.

- **GAME-01** Skeletal and remote-view interpolation follow-up. *P2, Game;
  upstream HF-02 to HF-06.* Late look (`in_presentationView`, exposed on
  `CONTROLS -> MOUSE`) and sub-tick presentation interpolation (`g_interpolate`
  driven by `opend3::PresentationClock` / `com_presentationAlpha`, exposed on
  `GAME OPTIONS -> GAMEPLAY`, interpolating camera origin/axis, view weapon,
  and moving active entity transforms via a non-mutating `renderEntity_t` copy
  without affecting saves, demos or network play) landed across both `src/game`
  and `src/d3xp` (2026-12-14). Remaining follow-up: skeletal animation joint
  interpolation and remote security-camera subview interpolation. (`GAME-02`
  stamped v5 cross-build `OQ4S`/`OQ4F` savegames closed 2026-12-14 across both
  game trees; cross-OS/architecture portable record encoding remains P3.)
- **GAME-04** Retained screen feed follow-up. *P3, Game.* Live SP mission and
  total playtime (`g_missionPlaySeconds`, `g_totalPlaySeconds` persisted in
  `persistentPlayerInfo`) and Doom 3 levelshot precaching (`retainedLevelImages`)
  now feed `Doom3GameCompat.h::Doom3Game_HandleMainMenuCommands` (2026-12-14).
  Remaining: structured PDA objectives list on the pause screen and multiplayer
  server roster on the loading screen. (`GAME-03` closed 2026-12-14:
  `g_inCinematicState` in both game trees now feeds `Doom3Game_InCinematic()`.)
- **GAME-06** Verify controller haptics and aim assist on hardware. *P2, Game;
  upstream PAD-03, PAD-08.* Weapon-fire rumble/trigger pulses
  (`ControllerRumblePulse`, `ControllerTriggerPulse`), directional damage
  haptics (`ControllerDirectionalPulse`), per-frame adaptive-trigger state
  (`ControllerSetPlayerState`), and controller aim assist (`GAME-05`,
  `ControllerAimAssist.h` slowdown/follow targeting exposed on `CONTROLS ->
  CONTROLLER`) are now wired in `Player.cpp` and `PlayerView.cpp` across both
  `src/game` and `src/d3xp` (2026-12-14); physical-controller feel verification
  remains open. (`GAME-07` comfort CVars — archived `g_fov`, `g_viewKick`,
  `g_screenShake` — and `GAME-09` live retained subtitles overlay
  `guis/hud/subtitles.rui` + `GAME OPTIONS -> SUBTITLES` tab closed 2026-12-14;
  community Doom 3 caption packs and a Last Weapon impulse remain optional P3.)
- **GAME-08** Server moderation follow-up. *P2, Game; upstream MP-18.*
  Persistent GUID ban storage (`bans.cfg`, `addBan`, `removeBan`, `listBans`)
  now feeds `Doom3Game_PopulateBanList` / `Doom3Game_RemoveGuidFromBanList`
  (2026-12-14) and `OpenD3_IsGuidBanned` is enforced in `AsyncServer.cpp`
  before `ServerAllowClient` (2026-12-15). Remaining: live text mutes, chat
  flood limiting, name policy, and audit logging during multiplayer matches.
- **GAME-10** The features behind gate D9. *Game.* Voice chat (*P2*): the
  microphone capture works but nothing sends or plays it. Multi-view and
  network demos (*P2*): no command exists. Bots (*P3*): need a GPL bot AI
  written from scratch. The rcon admin page (*P3*). Each needs the `idGame`
  calls "Engine/game contract" lists.
- **GAME-11** VR hands, weapon and body. *P3, Game; upstream VR.* Doom 3's game
  API has no VR hooks, so the first-launch VR offer is not made.
- **GAME-12** Optional game features. *P3, Game.* Enhanced physics (upstream
  PHYS, off by default there), lag compensation (MP-07), objective markers
  for RoE's CTF (MP-15) and splitscreen (MP-25: Doom 3's API has one local
  player).

## Interface and settings

openD3's menus are generated by `tools/ui/doom3_menu_*.py`. On 2026-12-14,
`MENU-01` (Doom 3 retained on-screen keyboard `guis/menu/keyboard.rui`),
`MENU-02`/`MENU-03` (FOV, comfort scales, mouse & controller tabs, UserStorage
Phase 2 modal and folder buttons), `MENU-04` (5-tab `SYSTEM` covering display, renderer, shadow/lighting,
post-processing, HDR, stereo 3D, experimental previews and full audio mix),
`MENU-07` (Doom 3 retained Demo Library `guis/menu/demos.rui` reachable from
`MULTIPLAYER -> DEMOS` and `demoMenu`), retained Doom 3 pull-down console
(`guis/console.rui` with `console_presentation_contract.py` promoted to
passing), live subtitles
(`guis/hud/subtitles.rui` + `GAME OPTIONS -> SUBTITLES`), and `MENU-09`
(dropping Quake 4 `buymenu` and `_voicechat` context actions) landed and were
verified on OpenGL and Vulkan. Remaining interface work:

- **MENU-05** Listen-test Doom 3 EAX reverb. *P2, Reach; upstream AUD-01,
  AUD-04, AUD-06.* `SND_IsMusicSamplePath` now classifies Doom 3's
  `sound/ed/music/`, `sound/xian/music/` and `music_*` tracks and `SYSTEM ->
  AUDIO` exposes Music, Voice, EAX Reverb, HRTF, Speakers and Original Game
  Sound (2026-12-14); listening to Doom 3's 31 base and 20 RoE `efxs/*.efx`
  reverb zones against dhewm3 remains open.
- **MENU-06** Retained HUD documents. *P2, Reach.* Open item 5: outside the
  retained subtitles overlay (`guis/hud/subtitles.rui`), the HUD is the stock
  one, so retained HUD settings (`ui_hudScale`, `ui_reducedFlashing`) do
  nothing.
- **MENU-08** Remaining stock pages and demo playback controls. *P2, Reach.*
  Open item 5 lists which pages have no retained document; `guis/console.rui`
  now ships with `console_presentation_contract.py` passing (2026-12-14), while
  a dedicated interactive demo playback-controls overlay remains unshipped.
- **MENU-10** Controller-only OSK and ultrawide/tall menu sweeps. *P2.* Verify
  `guis/menu/keyboard.rui` end-to-end from a physical controller across save
  naming, player name and server password, plus 21:9/tall checks of the new
  tabs and interactive `SDL_ShowOpenFolderDialog` clicks.

## Rendering and performance

- **GFX-01** Choose the default renderer. *P1, decision.* `r_renderApi best`
  means OpenGL on desktop, where upstream means Vulkan, for a reason (Prey's
  ARB interaction stages) that does not apply to Doom 3. Decide on GFX-02's
  evidence.
- **GFX-02** Qualify Vulkan on Doom 3 content. *P2 (P1 if Vulkan becomes the
  default); upstream VK-01, VK-04.* Validation-layer runs (`r_vkValidation 1`)
  are now clean on `mars_city1`, `alphalabs1` and `hell1` and `hell1` matches
  OpenGL under shadow maps and stencil (2026-12-15); `colorProcess.vfp` (7
  retail materials) goes only through the generic ARB translation, and the
  OpenGL path has no GPU context-reset recovery (upstream REL-03). Done when
  every map is swept on both renderers with validation layers clean and the
  contact sheets match.
- **GFX-03** Measure Doom 3. *P0, Game and Process; upstream FPS-01, FPS-09.*
  Clean GPLv3 `g_autoExecAfterMapLoad`, `g_autoExecAfterMapLoadDelayMs`,
  `benchmarkViewSweep` and 6-argument `setviewpos` exist in both `src/game`
  and `src/d3xp` (2026-12-14), and `performance_cvar_defaults.py` (959 CVars),
  `renderer_budget_contract.py` (16 Doom 3 per-map budgets) and
  `renderer_vulkan_shadow_compatibility.py` are promoted to passing in `checks`
  (2026-12-15). Done when Doom 3 scenarios are declared in
  `tools/tests/performance_suite.py` and timed on one reference machine so the
  presets (Enhanced maps point lights for Doom 3 and was never re-timed), the
  Steam Deck and the integrated-GPU ceilings are measured on Doom 3.
- **GFX-04** Draw while a Vulkan window is minimized. *P2.* Open item 11.
- **GFX-05** Shadow-map follow-ups. *P2.* Open item 10. (`GFX-06` light-grid
  bake readback warning closed 2026-12-14; verified on `game/mp/d3dm1`.)
- **GFX-07** Upstream's experimental renderer features on Doom 3. *P3, Reach;
  upstream REN-14, RT-01 to RT-07.* The `dd7c826e5` sync brought
  shape-preserving MD5 mesh refinement (`r_md5Subdivision`) and Vulkan
  hardware ray tracing (`r_rayTracing`), both off by default and neither
  run on Doom 3. Their runtime scripts, `renderer_md5_refinement.py` and
  `renderer_vulkan_ray_tracing.py`, drive Quake 4 maps and are pending. Done
  when the scripts run Doom 3 scenes (an MD5 character close up, lit rooms
  on `alphalabs1` and `mars_city1`) on both renderers, or the features are
  recorded as unsupported on Doom 3 content.

## Platforms and release

- **PLAT-01** Linux x64 and the Steam Deck. *P1, Process; upstream PLAT-01.*
  Only Windows x64 has been built. `opend3_profile_steamdeck.cfg` has been
  cleaned of Quake 4's six `pm_*` CVars and now sets `ui_retainedTextScale
  1.25` (2026-12-14); the Deck's Performance ceiling still comes from Quake 4
  measurements. Done when openD3 builds, stages and finds Doom 3 in a Linux
  Steam library, and runs `mars_city1` and `d3dm1` on both renderers.
- **PLAT-02** macOS arm64 and Linux ARM64. *P2.*
- **PLAT-03** Adapt or remove the Android host. *P2; upstream AND-01, AND-03.*
  `renderer_gles_symbol_closure.py` and `android_build.py` (17/17 checks,
  `PackageStorage.java` and `openD3Activity.java` Quest headset support fixed
  2026-12-14) now pass in `checks`. The host still checks Quake 4's pak CRCs
  (`RetailData.java`), loads `quake4` from a `q4base` folder, uses Quake 4's
  icon and packs no `game-d3xp` module. The Quake 4 checks go by the project's
  rule; a qualified APK that reaches `mars_city1` is P3.
- **PLAT-04** Prepare the first release. *P1 before 0.1, Process; upstream
  REL-01 to REL-04, PKG-06.* The packager and installer have not been run
  for openD3, upstream's release-qualification tooling was not kept, the
  updater's signing key is empty and `content_packs.json` cites a document
  that does not exist. Done when a frozen package passes a Doom 3 matrix
  (the campaign, the multiplayer maps, saves, demos, a clean install) and
  the supported platforms are stated.
- **PLAT-05** Choose the master server. *P1, decision.* Open item 12.
- **PLAT-06** Run the map compilers on Doom 3 maps. *P2; upstream CORE-05,
  TOOL-01 to TOOL-04.* Done when one single-player map and `d3dm1` are
  rebuilt with dmap and runAAS (AAS 1.07), compared with retail, and AI
  navigates the result; `runAASTactical` is Quake 4's and is gated or
  dropped.

## Tooling and documentation

- **QA-01** CI. *P0, Process.* Open item 7: openQ4's workflows were removed.
  The entry point is ready ([Testing openD3](testing.md)):
  `opend3_validate.py checks` runs on a configured tree with Python,
  `clang++`, a JDK and the Vulkan SDK's `glslangValidator`, and can be split
  across jobs with `--python-shard`; `push` adds the native suite; `runtime`
  needs a Doom 3 install, so it belongs on a machine that has one. Done when
  every push runs `checks` and the native suite, and the pending tests join
  as their items close.
- **QA-03** Clear remaining start-up warnings. *P1.* Open item 4: `ChatWindow`
  missing Quake 4 images, `r_showSkel` range mismatch, missing `#str_107240` /
  `#str_104350` keys, `DeclPDA` `}` image warnings, `StartPlayingRenderDemo`
  `guis/loading/generic.gui` warnings, `s_driver` warnings on Windows/macOS,
  and Vulkan startup vertex-ring overflows were cleared (2026-12-14 to
  2026-12-15); retail content warnings (`guisounds`) and map-script "non
  pre-cached decl" notices remain.
- **QA-04** Remove the remaining Quake 4 and Prey handling. *P2.* Open item 3:
  `PREY_RETAIL_IMAGE_ALIASES` / `PREY_RETAIL_KNOWN_MISSING_IMAGES`, Prey/Quake 4
  menu state writes and prefetches in `Session_menu.cpp` (including
  `ui_hitscanTint`), `DeclEntityDef.cpp` Prey energy-node defaults,
  `Image_load.cpp` / `AL_SoundSample.cpp` Quake 4 fallbacks, `RetainedHud.cpp`
  and `UserInterfaceRetained.cpp` Quake 4 HUD routes/gameplay documents,
  `NumberControlView.cpp` / `LevelEditorViews.cpp` font names,
  `ArenaCampaign.cpp` module names, `RetainedPauseShot` generic levelshots and
  `#str_41584`/`#str_41585` campaign strings were cleaned on 2026-12-14 and
  2026-12-15. Remaining: the Quake 4 language-pack listing, the Prey subtitle
  table behind `listSubtitles`, and Prey wording in the macOS launcher.
  (Game Browser game types and material constant registers closed 2026-12-14.)
- **QA-05** Player guides. *P2.* Open item 8: display, input, gameplay and
  rendering guides once their features are checked with Doom 3.
