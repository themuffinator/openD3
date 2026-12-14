# Unreleased openD3 development changes

These changes belong to the development tree. openD3 has **no release yet**;
the first will be 0.0.1. This file collects material for that release's notes,
with no date promised, in the layout of openQ4's release notes. Each claim here
is limited to what the [rebase record](../doom3-rebase.md#verified) covers. See
[release status](../../user/release-status.md) for the player view.

## Highlights

- **Doom 3 on the current openQ4 engine.** openD3 moved off its older engine
  onto openQ4, keeping Doom 3's GPL game library in this repository. The
  [rebase record](../doom3-rebase.md) describes how.
- **Finds and checks your game files.** Startup finds a Steam install of Doom 3
  without `fs_basepath`, validates `pak000`–`pak004` by checksum and leaves the
  retail game-binary packs out of the search path.
- **The first campaign map runs.** `game/mars_city1` loads, plays its opening
  cinematic with working in-world screens and remote camera views, writes its
  autosave and exits cleanly.
- **OpenGL and Vulkan.** The same map renders on the default OpenGL renderer
  and on the native Vulkan renderer (`+set r_renderApi vulkan`).
- **Doom 3's own menus and consoles.** The stock main menu starts and plays the
  intro video, and both consoles carry Doom 3's colours.
- **Wide and tall screens.** The stock menus, HUDs and loading screens reach
  the screen edges at any aspect: frames and bars stretch, docked pieces move
  to the edges, panels stay centred. The PDA keeps its 4:3 screen over a
  softened view of the world. No retail GUI script is shipped: small layout
  patches name the windows ([layout](../widescreen-layout.md)).
- **Level loading pictures for any screen shape.** Twenty-five of Doom 3's thirty level
  pictures are recaptured from the retail camera on the shipped maps, at
  1024 with shadow maps, with side, top and bottom tiles, so a wide or tall
  loading screen shows more of the level instead of a crop. They ship in the
  client-only `pak2.pk4` ([levelshot capture](../levelshot-capture.md)).
- **Dedicated server.** `openD3-ded_x64` spawns `game/mp/d3dm1`.
- **Your own shadow, and shadow maps that match.** In first person your body,
  head and weapon cast a shadow, in single player (`g_showPlayerShadow`, now on
  by default) and in multiplayer. Shadow maps (`r_useShadowMap 1`) draw the
  same lighting as stencil shadows on OpenGL and Vulkan.
- **Resurrection of Evil module.** `src/d3xp` builds `game-d3xp_<arch>`, which
  `+set fs_game d3xp` loads and initialises. No expansion map has been run.

## Upgrade Notes

- There is no earlier openD3 release to upgrade from. Builds from the
  pre-rebase tree do not share saves or configs with this one.
- Saves load only in the build that wrote them. A damaged save is refused
  with a message instead of being loaded.
- `ui_retained 1` is the default and presents nineteen Doom 3 retained
  documents (`+set ui_retained 0` selects the stock menus throughout).
- Only Windows x64 has been built and run.
- A settings file written by an earlier build keeps `g_showPlayerShadow 0`,
  `r_correctspecular 1` and `r_normalizebumpmap 1`. Set the new defaults
  (1, 0, 0) by hand to get the player shadow and Doom 3's specular.

## Change Log

- Remove the Quake 4 game library and content, and preserve the pre-rebase
  openD3 tree in history.
- Transplant openPREY's Doom 3-lineage engine layer and convert it to Doom 3:
  map, AAS and collision formats, particle and FX declarations, the game API
  bridge.
- Build the Doom 3 game module from `src/game` and run Doom 3 on the rebased
  engine.
- Build Resurrection of Evil as a second game module from `src/d3xp`.
- Rename openQ4 identifiers to openD3 throughout and remove handling that
  existed only for Quake 4 or Prey content.
- Give the in-game and system consoles Doom 3's colours.
- Document openD3: README, building and technical references, player guides,
  the rebase record and game source provenance, laid out like openQ4's.
- Add the openD3 banner and the packaged HTML readmes.
- Add GUI layout patches (`guis/layouts/*.layout`), the `screenstretchx`/`y`,
  `canvasclip` and `softfocus` window properties, and wide and tall layouts for
  the main menu, HUDs, PDA, loading screens and full-screen GUIs. Remove the
  hard-coded Quake 4 message dimmer and Tourney bar stretching.
- Continue the main menu's grid across wide and tall screens
  (`screenrepeatx`/`y`), its brighter fifth lines in step, let the menu cursor
  reach the whole screen whatever GUI drew last, draw it at Doom 3's 32 units,
  and leave it out while the window lacks focus, when the system pointer
  shows instead. Buttons inside a stretched menu container now take the
  pointer where they are drawn; they had answered a whole expansion to the
  left.
- Add the Doom 3 retained pull-down console (`guis/console.rui`, expanding the
  generated Doom 3 retained suite to 20 documents), following upstream openQ4's
  retained console structure (header band, 44-row `16 dp` scrollable log, slim
  scrollbars, unread-lines chip, chamfered edit trough with trailing OSK toggle,
  docked 8-row autocomplete card with flex metadata footer, and compact notify
  stack) in Doom 3's visual identity (dark obsidian-slate glass body with
  glowing `#99CCFF`/`#00FFFF` hairline rail, modern CLI monospace `mono`
  (`Roboto Mono`, SIL OFL 1.1) log/input/completions/footer text, `english`/`bank`
  header typography, cyan `]` prompt, cyan insert/overstrike caret, `well.select`
  and `#FFBF66` modified-CVar accents), fix console history replay colour bleed
  on rewrap and autocomplete footer right-edge clipping, and promote
  `console_presentation_contract.py` to passing (`401` checks, `16` pending).
- Write stamped, versioned, cross-build `OQ4S`/`OQ4F` savegame payloads across
  both `src/game/` and `src/d3xp/` (`GAME-02`) alongside `Session.cpp`'s `OQ4I`
  CRC-32 trailer, preserving legacy unstamped savegame restore fallback.
- Add high-framerate presentation interpolation (`g_interpolate` driven by
  `opend3::PresentationClock` / `com_presentationAlpha`, exposed on
  `GAME OPTIONS -> GAMEPLAY`) for camera, view weapon and moving active entities
  across both `src/game/` and `src/d3xp/` (`GAME-01`), live SP playtime &
  levelshot feeds (`GAME-04`), persistent `bans.cfg` server ban list
  (`addBan`/`removeBan`/`listBans`, `GAME-08`), and Doom 3 skill/loadscreen
  fallback cleanup (`#str_04089`–`#str_04095`, `guis/assets/blankLevelShot`).
- Add the Doom 3 retained Demo Library (`guis/menu/demos.rui`, opened from
  `MULTIPLAYER -> DEMOS` or `demoMenu`) and live two-line dialogue subtitles
  overlay (`guis/hud/subtitles.rui` + `GAME OPTIONS -> SUBTITLES`), expanding
  the generated Doom 3 retained suite to 19 documents.
- Add controller aim assist (`GAME-05` / `PAD-03`, exposed on `CONTROLS ->
  CONTROLLER`), Late Look presentation-view rotation (`in_presentationView`,
  exposed on `CONTROLS -> MOUSE`), and `benchmarkViewSweep` /
  `g_autoExecAfterMapLoad` / 6-argument `setviewpos` identically across both
  `src/game/` and `src/d3xp/`.
- Fix the remaining Android host defects (`PackageStorage.java`,
  `openD3Activity.java` Quest headset support; `android_build.py` promoted to
  passing) and clean remaining Quake 4/Prey image aliases, menu state flags,
  levelshot fallbacks, `ArenaCampaign.cpp` module checks, and campaign strings.
- Expand the Doom 3 retained menus (`SYSTEM` 5-tab display/lighting/post-fx/experimental/audio,
  `GAME OPTIONS` gameplay + UserStorage Phase 2 `FILES & STORAGE` modal,
  `CONTROLS` Mouse + Controller tabs, `LOAD GAME` / `SAVE GAME` Open Folder
  buttons) and add the Doom 3 retained On-Screen Keyboard (`guis/menu/keyboard.rui`).
- Wire live cinematic reporting (`g_inCinematicState` -> `Doom3Game_InCinematic`),
  archived `g_fov` (60–130), `g_viewKick` and `g_screenShake` comfort scaling,
  and native controller weapon/damage haptics and adaptive-trigger state across
  both `src/game/` and `src/d3xp/`.
- Fix Doom 3 Game Browser game types (`ServerScan.cpp`), `R_MaterialConstantRegistersSelfTest`,
  GLES ARB stubs, Doom 3 music path classification (`SND_IsMusicSamplePath`),
  `ChatWindow` missing Quake 4 menu images, `r_showSkel` CVar range parity,
  Quake 4 `buymenu`/`_voicechat` controller binds, Steam Deck profile cleanup,
  Vulkan large-BAR startup vertex-ring sizing, and 208 localized strings across
  all 12 `*_opend3.lang` tables.
- The VS Code compile task reconfigures `builddir` when source files are
  added or removed.
- Add the first retained Doom 3 menus, behind `ui_retained 1`: the title screen
  with its difficulty list and exit dialog, the single-player pause, the
  engine message box, the death screen's choices, the level loading screens'
  furniture, the in-game multiplayer menu but for its System page, the options
  list and the Load Game, Save Game,
  Controls, Game Options, System, Mods, Credits, Game Browser, Create Server
  and Multiplayer Settings pages, drawn
  as vector
  furniture over the stock menu's scene and generated by
  `tools/ui/build_doom3_menus.py`. Pages without a document
  are still the stock ones, reached from the retained home.
- Start a server from the Create Server page as the page's Server Type and
  Dedicated rows say. The session read two Quake 4 CVars that openD3 does not
  have, so a menu-created server was always an internet listen server; it now
  reads the menu's own `server_type` and `dedicated` state, as Doom 3 did.
- Show Doom 3's blank level shot for a save without a picture on the stock
  Load Game page, which named a Quake 4 image.
- Merge openQ4 through `7c74cd712`, with its shadow-mapping fixes.
- Merge openQ4 through `f3b2f9583`, with its later shadow-mapping fixes: a
  light with nothing to cast no longer cycles through the stencil fallback,
  moving lights skip stencil volumes they do not draw, Vulkan keeps one
  resident map for both ownerships of a light, and the shared interaction
  domain draws every shadow-map form. Quake 4's multiplayer buy card, Classic
  ruleset, Instagib and The Awakening campaign support stay out of the engine.
- Merge openQ4 through `65305957d`: PNG textures and screenshots, BC7
  texture-pack inputs, block-format render demos with keyframes, network
  protocol 2.42, the in-game updater (with no release key, so it can only
  point at the release page), PCSS-lite soft shadows on the modern OpenGL
  path, characters shadowing themselves under shadow maps, and faster
  light-interaction and collision bookkeeping. The Awakening's menus and
  levelshots, the multiplayer modifiers and presets, the map database hook
  and the smart weapon switch stay out of the engine.
- Draw in-world GUIs again after that sync. Upstream's handling of mirrored
  models turned the front face for every surface placed by a reflection, and
  the matrix that lays a GUI on its surface through the texture axes is one,
  so OpenGL culled every in-world screen (the Vulkan passes use the same
  test). A surface GUI now turns
  only when the surface carrying it is itself mirrored.
- Add `baseod3/pak2.pk4`, the loadscreen pack: recaptures of twenty-five level
  pictures with their wide and tall tiles, found first by
  `FindMapScreenshot` and shown by each level's own loading screen, and the
  tools that recover the retail cameras and capture them
  (`tools/assets/levelshots/`).
- Refract correctly through glass in off-axis views: Doom 3's heat-haze
  vertex programs assumed a symmetric projection and smeared levelshot tiles
  (and VR eyes); the OpenGL backend corrects the line as it loads them.
- Merge openQ4 through `966d8ae6f`: cascaded outdoor shadow maps on Quality
  and Ultra, steadier shadows from distant lights, layered OpenGL point-shadow
  cubes, BC6H textures and more texture-pack formats, each pak mounted once
  when two search roots hold it, and cheaper particles, decals and reverb. Quake 4's in-place switch to The Awakening and its
  Russian gameplay tables stay out.
- Merge openQ4 through `b1f6ed617`: one GLSL program per shader source, sixteen
  shader textures per GLSL stage, and retained menus that skip their layout
  pass at rest and batch a vector's paths. Quake 4's restructured multiplayer
  menus and weapon order dialog stay out.
- Keep the retained settings and list pages from laying out every frame for
  their edge glow's flicker, and open the retained SYSTEM page without probing
  the Vulkan module for a GPU list it does not show (up to several seconds
  of one frame on OpenGL).
- Give the server browser's status strings to every language table, match
  the start-up screen's steps to Doom 3's messages, and stop priming Quake 4's
  main menu montage: a run that opens the server browser logged about 265
  warnings and now logs 7.
- Show upstream's startup system check, which offers the detected
  performance preset when the presets have changed, on Doom 3 screens of
  openD3's own: the stock `guis/presetcheck.gui` from the retail menu's stars,
  Mars and message-box art, and a retained `guis/menu/presetcheck.rui`.
- Make the retained SYSTEM page's Video Quality apply the same presets as the
  stock page's buttons: Medium is Performance and High is Balanced (they were
  Balanced and Quality).
- Default `g_showPlayerShadow` to 1 in both game modules.
- Shade stock specular as Doom 3 does: `r_correctspecular` and
  `r_normalizebumpmap` default to 0, and the OpenGL ARB path no longer doubles
  the specular constant that Doom 3's `interaction.vfp` doubles itself.
- Make saved games load: fix the 64-bit read of a script object's size and
  of a queued event's trace, read the GUI state inside a save in the encoding
  it was written in, check every save against its integrity trailer before
  loading it, and return to the menu instead of crashing when a restore
  fails.
- Play and time the render demos that ship with Doom 3: `timeDemo demo1`,
  Doom 3's standard benchmark, runs to its end, and `playDemo shot_demo001`
  and `shot_demo002` show their frames. Doom 3's own demo layout (versions 1
  and 2) is read beside openD3's. On a screen that is not 4:3 their HUD keeps
  its shape in the corners and their view widens to the screen.
- Launch with the retained interface, openD3's default: the guides, `AGENTS.md`
  and the generated VS Code launch configurations no longer pass
  `ui_retained 0`, and a retained launch no longer warns at every map that
  upstream's retained HUD documents are missing.
- Merge openQ4 through `c9723740e`: opt-in Vulkan hardware ray tracing
  (`r_rayTracing`) and MD5 mesh refinement (`r_md5Subdivision`), neither
  tried on Doom 3 yet; PBR, MSAA, SSAO and volumetric fixes; level memory
  released on disconnect and map change; and hardening and optimisation
  rounds across the engine. Quake 4's Horde, multiplayer Create Server and
  Preferences menus, match polish, announcer and Score Plums stay out, and
  the network protocol stays 2.42. Upstream's new AAS validation refused
  every Doom 3 navigation file; it now accepts them. The shadow-map and depth
  of field shaders that the previous sync missed are merged.
- Draw a brush model that meets its room along only one face. The renderer
  left such a model out of every room, so it was invisible though it still
  blocked you: in `game/mp/d3dm4` the floor `nkd_func_static_441` showed
  black where you stand. From openPR06, thanks to Zekken01.
- Merge openQ4 through `7001a61a5`: CORE-08 to CORE-13 parallel level loading
  and streaming (shared parallel-for job system, entity-only `.map` parsing
  under `com_fastMapParse` wired into both `src/game` and `src/d3xp` with Doom
  3's geometry-only CRC preserved, lock-free mmap PK4 reads, `.oqgc` v2 async
  cache and Vulkan transfer queue / async pipeline warmup, progressive mip
  streaming and residency accounting); blue-noise Vogel-disk shadow PCF
  (`r_shadowMapFilterMode 3`) and adaptive shadow-map resolution tiers with
  VRAM auto-budgeting (`r_shadowMapAdaptiveResolution`); Vulkan authored
  material, internal HDR, state-cache, diagnostics and RT updates (hardware ray
  tracing and HDR display output not yet tried on Doom 3); Zip64 PK4 support,
  JPEG screenshots (`r_screenshotFormat 2`) with `capture_notice.rui` and JPEG
  save thumbnails; international scancode bindings, Shift+Esc console,
  `m_invertLook`, 26-color text editor and console autocomplete overhaul;
  UserStorage Phase 1 & 2 (`paths`, `clearCache`, portable mode and media
  routing) and sparse VR config profiles; the Windows SDL3 WGL
  pixel-format/context patch; the Apple iOS/iPadOS/visionOS platform layer; the
  AAS leaf-merge crash fix; and the December hardening round. Quake 4's
  Awakening MVD mounting, Horde mode and community master default stay out.
