# openD3 on the openQ4 engine: rebase record

This is the working record of openD3's move onto the current openQ4 engine. It
states what was done, what has been verified and how, and what is still open.
Update it when any of that changes; it is the place a future upstream sync
starts from.

## Where openD3 came from

- openD3 forked from openQ4 `abb9a688` (2026-02-18) and carried six commits of
  Doom 3 adaptation on that snapshot. The fork tree was byte-identical to that
  openQ4 commit apart from 42 stripped Quake 4 asset files.
- The game library lived in a companion repository, `openD3-GameLibs`, and was
  synchronised into `src/game` by script.
- openQ4 then gained about 2,350 commits: the renderer module split with the
  modern OpenGL and native Vulkan backends, shadow mapping, the SDL3 platform
  layer, the hardened savegame framework, the content pack pipeline and
  in-tree game sources.

The pre-rebase tree, including the uncommitted work that was on `main` at the
time, is preserved on the branch `pre-oq4-rebase` and is the first parent of
the rebase merge.

## How the rebase was done

The branch history, oldest first:

1. **Merge openQ4** through `55bbe166a`, taking the upstream tree unchanged.
   openQ4's history is now part of openD3's, so later syncs are ordinary
   merges of `openq4-upstream/main`. The latest sync merged upstream through
   `7001a61a5` (2026-12-14, 110 first-parent / 116 total commits after
   `c9723740e`). It brought the CORE-08 to CORE-13 loading and streaming work
   (shared `idJobSystem` parallel-for, parallel AAS and surface workers, early
   DDS prefetch, fast entity-only `.map` parsing under `com_fastMapParse` wired
   into both `src/game` and `src/d3xp`, lock-free mmap PK4 reads under
   `fs_mmapPacks`, `.oqgc` v2 async pipeline and single-pass image hashing,
   Vulkan transfer queue and double-buffered staging ring, async pipeline
   warmup, full GL shadow binary caching, parallel startup decls, retained-UI
   document caching, progressive mip streaming, unified sound/image residency
   accounting and cross-level LRU retention), modern GL sealed-stream corridor
   and bind/copy churn cuts, projected shadow handedness and apex near-clip
   fixes, blue-noise Vogel-disk shadow PCF (`r_shadowMapFilterMode 3`,
   `r_shadowMapPointFilterMode 2`, REN-17), adaptive shadow-map resolution
   tiers and VRAM auto-budgeting (`r_shadowMapAdaptiveResolution`, REN-18),
   Vulkan authored material, internal HDR, state-cache, diagnostics and HDR
   calibration/SMAA parity (VK-04 to VK-08) and Vulkan RT-07 to RT-14 updates
   (anti-lag, light grid, radiance cache, 1440p scaling, PCSS, Halton-jittered
   RT TAAU, RT-lit translucent particles and GPU phase profiling), 64-bit PK4 /
   Zip64 container support, JPEG screenshots (`r_screenshotFormat 2`) and Q50
   JPEG save thumbnails, international scancode bindings (`K_SC_*`), Shift+Esc
   console, keyboard grab, `m_invertLook`, 26-color text editor and overhauled
   console autocomplete, UserStorage Phase 1 & 2 (media routing, portable mode,
   `paths`, `clearCache`, `capture_notice.rui` and native folder picker), Phase
   3 sparse VR vs flatscreen settings profile (`openD3_vr.cfg`), the Windows
   SDL3 WGL pixel-format/context patch and GDI Generic GL diagnostics, the
   Apple iOS/iPadOS/visionOS platform layer and static Vulkan renderer mode,
   the AAS leaf-merge crash fix (`964b9a998`), and the 5–12 December hardening
   and correctness round (`c5cc2b3fe`). The sync before it merged upstream
   through `dd7c826e5` (2026-12-07), and then `c9723740e`, whose two commits change
   only upstream's release notes, which openD3 does not carry. It brought
   optional Vulkan hardware ray tracing
   (`r_rayTracing`, RT-01 to RT-07), opt-in shape-preserving MD5 mesh
   refinement (`r_md5Subdivision`, REN-14), a two-layer vertex-colour PBR blend, MSAA, SSAO and
   HDR resolve fixes for PBR materials, refined volumetric light and fog,
   `r_forceAmbient` as a real ambient light, a retained console panel
   (`guis/console.rui` now ships in `baseod3`), touch operation of world screens, openQ4-ios's fixes for every
   platform (Vulkan following Wayland resizes, a case-recovery listing
   cache), level memory released on disconnect and map change, menu
   pointer and transition polish, combat CPU and GPU savings (FPS-08), the
   RADV fixes for portal skies and `gl_FragDepth`, and several hardening
   and optimisation rounds across idLib, the framework, networking, sound,
   collision, AAS, BSE, both GUI systems and both renderers. The one before
   it, through `85c34e0c5` (2026-11-29), brought HDR10 and scRGB display output on Vulkan (a
   preview, `r_hdrOutput`), volumetric light in fog volumes, depth of field
   (`r_depthOfField`), stereoscopic 3D without a headset (`r_stereo3D`),
   shadow-map work (sunlight that softens with the caster's distance,
   cascades that keep their scale while the view turns, the static world
   cast from a light's prelight volume, layered Vulkan point-shadow cubes,
   shadow caches kept per render world, fixes from a GL and Vulkan audit),
   static vertex, index and shadow-volume streams kept resident on Vulkan,
   the Vulkan render thread overlapping again, mirrors clipped at their
   plane as Doom 3 does, BC7 normal maps that keep X in alpha, PK4 members
   inflated with zlib-ng, reused PK4 read handles and level-load caches
   written off the load thread, the original game's sample-repeat
   upsampling (`s_retailUpsampling`), a 23rd-order sinc resampler and
   headphone HRTF off unless chosen, video capture (`recordVideo`),
   controller aim assist, gyro and an on-screen keyboard, an HTTPS
   server-list fallback (`net_serverListUrl`), engine-side bans, mutes and
   an admin log (aim assist, the Doom 3 on-screen keyboard and `bans.cfg`
   enforcement have since been wired in; see the [roadmap](roadmap.md)), retained GUIs in saves that survive an edited document,
   a Low preset without shadows, integrated GPUs detected as Low, a
   `fatal.log` on Windows, and VR session work. The one before it, through
   `d3056567a` (2026-11-21), brought HBAO and GTAO beside SSAO (`r_ssaoMethod`) with
   SSAO filtered so it no longer dithers, shadowed volumetric haze, parallax
   occlusion mapping for PBR height maps, one loading-frame pacer for the
   start-up and level loading screens (`LoadingFramePacer`,
   `common->LoadingCheckpoint`), a map change from the start-up screen
   handed straight to the loading screen, the level's first view drawn
   unseen before the hand-over, the start autosave written on the storage
   worker, texture reloads limited to the images a setting reaches, spread
   across frames and decoded on worker threads, and cheaper retained UI
   events. The one before it, through
   `b1f6ed617` (2026-11-21), brought one GLSL program per shader source with
   unchanged uniforms skipped, sixteen `shaderTexture`s per GLSL stage, and
   the retained runtime's frame savings (no layout pass at rest beside
   settings controls, lists, fields and scrollbars; sliding vectors
   compiled at cached phases; a vector's alike paths drawn as one
   geometry). The one before that, through
   `966d8ae6f` (2026-11-20), brought cascaded outdoor shadow maps on Quality and
   Ultra, a per-receiver normal offset for distant lights' shadows, layered
   OpenGL point-shadow cubes, BC6H (HDR) textures and more texture-pack
   formats, a pak found in two search roots mounted once, particle, decal
   and reverb savings (FPS-08), and upstream's own fix for
   surface GUI winding. The one before it, through `65305957d` (2026-11-18),
   brought PNG textures and screenshots, BC7 decoding and texture-pack bump
   rebuilds, render demos in checked blocks with keyframes, network protocol
   2.42 and its netcode fixes, the in-game updater, PCSS-lite soft shadows on
   the modern OpenGL path, self-shadowing characters under shadow maps,
   light-interaction and collision bookkeeping cuts, VR body and controller
   work, and retained interface warming. Before those, the syncs through
   `f3b2f9583` (2026-11-14) and `7c74cd712` (2026-11-11) brought the
   shadow-mapping fixes (FPS-03, REN-01).
2. **Remove the Quake 4 game library and content.** `src/game` and
   `src/mpgame` (Quake 4 SDK), the SDK licence and the Quake 4 runtime content
   leave the tree. The engine-side content moves to `content/baseod3`.
3. **Import the Doom 3 game library with its history.** `src/game` (base game)
   and `src/d3xp` (Resurrection of Evil) come from `openD3-GameLibs` `c450f9c`
   at their existing paths; that repository's history is a parent of the
   import commit. See [game-source-provenance.md](game-source-provenance.md).
4. **Transplant openPREY's engine layer.** openPREY already carried, on openQ4
   `b4d3fd700`, the engine work a Doom 3-lineage game needs: the unified
   in-tree game module build, Doom 3 particle and FX declarations,
   `idRenderModelPrt`, the Doom 3 `.proc` header, AAS 1.07, the collision
   world fallbacks, `idBitMsg` helpers, `idSoundEmitter` reference sounds, ARB
   interaction stages and the game API bridging in the session and async
   layers. That delta was applied by three-way merge, unedited, as its own
   commit.
5. **Convert that layer from Prey to Doom 3** and get the tree building,
   running and staging. The sections below describe the result.

## Engine/game contract

- **One define marks the difference from upstream.** `OPEND3` is set for every
  target. It guards the engine sites where Doom 3's game API or file formats
  differ from openQ4's Quake 4 ones: the AAS file version (1.07), the map
  geometry CRC (Doom 3 does not hash `model` key/values), the Quake 4 game
  services BSE and the async layer would otherwise call, Quake 4-only
  precaches, the Quake 4 language-archive check, Doom 3's own render
  demo layout (`OPEND3_RENDERDEMO_DOOM3_LAST_VERSION`, versions 1 and 2),
  the collision models a map change leaves behind (Doom 3's game frees
  none, so `LoadMap` releases the previous map's) and sample names with a
  dotted base (`rocket_launcher_reload.st.wav` loading the retail
  `rocket_launcher_reload.st.ogg`).
- **The game API is Doom 3's**, `GAME_API_VERSION` 8, defined in
  `src/game/Game.h`. The engine includes that header. Call sites pass Doom 3's
  arguments (`ServerClientConnect` with the guid, `ClientPrediction` with
  `lastPredictFrame`). `src/framework/Doom3GameCompat.h` answers the Quake 4
  game services upstream's retained screens and ban list ask for.
- **Gate D9.** Bots, multi-view and network demos, voice chat, the rcon admin
  page and the repeater need game API calls Doom 3 does not have. Their entry
  points are compiled but inert and carry `OPEND3-GATED(D9)` markers (upstream's
  repeater is itself only stubs). Re-enabling one is game API design work.
- **Collision handles.** Doom 3 game code uses integer collision handles (0 is
  the world). `idCollisionModelManager` provides them as inline overloads over
  the engine's pointer interface, so the vtable matches upstream.
- **Decl parsing.** The engine parses decls through the three-argument
  `Parse( text, length, noCaching )`. Game-side decl classes must implement
  it; `idDeclModelDef` forwards it to its two-argument parser.
- **Shutdown order.** The engine destroys game-owned decls after
  `idGame::Shutdown` returns. The game releases model-def animation references
  in `Shutdown`, before its animation manager goes away.
- **BSE** stays compiled and linked, as in openPREY, but nothing drives it:
  Doom 3 uses its own particle and FX declarations.

## Game modules

| Module | Source | Defines | State |
| --- | --- | --- | --- |
| `game_<arch>` | `src/game` | | Builds, loads and runs |
| `game-d3xp_<arch>` | `src/d3xp` | `_D3XP`, `CTF` | Builds, loads and initialises; not played |

`src/d3xp` was imported in id's GPL form. The 64-bit and engine-ABI port that
`src/game` already carried was applied to it by three-way merge per file
(base: id's GPL `neo/game`; incoming: the ported `src/game`; target:
`src/d3xp`). `Anim_Import.cpp`, `SaveGame.cpp` and `PlayerView.cpp` were
resolved by hand. A fix that applies to both games goes into both trees.

The engine selects `game-d3xp` when `d3xp` is `fs_game` or `fs_game_base`.
`d3xp` is an official game directory: it needs no `mod.json`, its retail
`game0x.pk4` binary packs are left out of the search path like the base
game's, and the module is loaded from `baseod3/`. The engine's own expansion
switch, `ID_ALLOW_D3XP`, is on.

## Verified

Windows x64, `debugoptimized`, MSVC 19.50, 2026-11-11, against the Steam
release of Doom 3 (1.3.1 packs):

- Configure, compile, link and stage of the client, the dedicated server, the
  OpenGL and Vulkan renderer modules and both game modules.
- `vk_shader_header_pin` passes after the Vulkan SPIR-V headers were
  regenerated from the merged shader sources.
- Startup finds the Steam install without `fs_basepath`, validates
  `pak000`–`pak004` by checksum and leaves `game00`–`game03` out of the search
  path.
- `game/mars_city1` loads in single player (1,969 entities), plays the intro
  cinematic with its in-world GUIs and remote camera views, writes its
  autosave and exits cleanly, on OpenGL. The same map loads and renders on the
  native Vulkan renderer (`r_renderApi vulkan`).
- The stock main menu path starts and plays the intro video.
- Both consoles carry Doom 3's colours, seen over the main menu: the in-game
  console draws cyan text, prompt, version and rule on opaque black, and the
  Win32 system console draws the same cyan on a dark slate taken from the
  menus' dialog plate. The completion popup, text selection and the SDL system
  console on Linux and macOS take the same palette but were not looked at.
- GUI and console text is drawn from the five reconstructed TrueType faces by
  default ([font system](ttf-font-system.md)). At startup the engine loads
  `fonts/english.ttf`, `an.ttf`, `bank.ttf`, `micro.ttf` and `bigchars.ttf`
  from `baseod3/pak0.pk4`, fits each face's 12, 24 and 48 point slots to the
  retail `.dat` metrics and rebuilds the console sheet. Captured at 2560x1440
  on OpenGL: the main menu, and the HUD on `game/alphalabs1` (loaded with
  `devmap`, 2,106 entities). `tools/tests/ttf_font_integrity.py` passes.
- Wide and tall screens ([layout](widescreen-layout.md)): with the layout
  patches in `baseod3/pak0.pk4`, captured on OpenGL at 4:3 (1280x960, unchanged
  from the stock layout), 16:9 (2560x1440), 21:9 (2400x1028) and 4:5
  (1024x1280). The main menu and its Options, New Game, Load Game,
  Multiplayer (Create Server), Credits and Exit screens (driven with
  `opend3_guiAction`) reach both screen edges at 21:9 and stay centred
  vertically at 4:5 with no parked panel in view. The HUD on
  `game/alphalabs1` sits in the screen corners at 16:9 and 21:9. The PDA,
  opened there with `give pda` and `impulse 19`, keeps its 4:3 canvas over the
  softened view, also on Vulkan at 1920x1080. The loading screens
  (`alphalabs1`, `generic`), the death screen, the multiplayer HUD, the
  scoreboard and the game-over screen were shown with `testGUI` at 21:9 and,
  for the loading screen and multiplayer HUD, at 4:5. On 20 November 2026, on
  Vulkan at 1680x720, 1280x720, 960x1280 and 720x1280: the HUD's health,
  armour and ammunition counts on `game/alphalabs1` and the multiplayer HUD's
  on `game/mp/d3dm1` sit in their frames at the two tall shapes (they slid
  out sideways before the shear pivot followed screen alignment), the
  message line ("Game Saved") starts at the left edge, and the in-game
  multiplayer menu's line about Escape, stock and retained, sits in the
  bottom-left corner. On OpenGL at the same four shapes the stock message
  box's dim covers the whole screen. The main menu's grid
  continues across the canvas edge at 16:9 with every fifth line brighter, in
  step on both sides, and above and below it at 4:5. With the profile in
  `.home` (a borderless 2560x1440 window, 150% display scaling) on OpenGL and
  Vulkan, the menu's arrow is drawn at 32 units with its tip within 2 px of the
  real pointer at the centre, the corners and the left expansion; with the
  window unfocused, only the system pointer shows. On OpenGL with the real
  pointer moved over each in turn, MULTIPLAYER, LOAD GAME (straight after
  MULTIPLAYER), NEW GAME, OPTIONS, MODS and EXIT each light up under the arrow
  with their own tooltip, and so do CONTROLS and GAME OPTIONS in the opened
  Options list.
- Shadow maps (`r_useShadowMap 1`, with `r_shadowMapPointLights 1`) on
  OpenGL and Vulkan, after the `7c74cd712` sync. Captured from the starting
  view of `mc_underground`, `alphalabs1`, `delta2a`, `hell1`, `recycling1` and
  `site3` with shadow maps and with stencil shadows. The pictures match, and no
  log reports a shadow-map error. Frozen with `g_stopTime 1` and measured, the
  mapped and stencil pictures of `alphalabs1` differ in about 5,000 of 3.7
  million pixels on both backends (the contact edges of the soft shadows),
  `hell1` in 0 (OpenGL) and 182 (Vulkan), and no mapped pixel is brighter than
  the unshadowed picture. Before the specular fix below, OpenGL differed in
  311,739 pixels there.
- Shadow maps again after the `f3b2f9583` sync, on the same six starting views
  on OpenGL and Vulkan, against the build before the sync (`6a720672f`). Each
  launch freezes one frame (`+g_stopTime 1`, view weapon hidden, mouse off)
  and captures it mapped, stencilled, unshadowed and mapped again. On
  `mc_underground`, `alphalabs1` and `recycling1` the merged build's mapped
  and stencil pictures differ in the same pixels as before the sync, by more
  than 8 levels in 28,843, 6,867 and 29,947 of 3.7 million (Vulkan; OpenGL
  within 120 of those), along the soft shadows' contact edges; on Vulkan its
  mapped `mc_underground` and `recycling1` frames are identical to the old
  build's. `hell1`'s mapped, stencil and unshadowed frames are identical on
  both backends. `delta2a` and `site3` keep animated lights while frozen, so
  their frames differ between two mapped captures as much as between mapped
  and stencil, before the sync and after. The old build marked `hell1`'s
  lights with nothing to cast for the stencil fallback 30 times (OpenGL) and
  6 times (Vulkan) in one launch; the merged build marks none, in any capture.
  With time running, `mc_underground` and `alphalabs4`, whose lights swing on
  binds, render mapped on both backends with no shadow-map error or fallback.
- No stencil shadows under shadow maps (2026-11-22). A temporary hook logged
  every stencil volume draw while `r_useShadowMap` was 1 (OpenGL
  `RB_StencilShadowPass`, Vulkan `VK_StencilShadowPass`). Each of 27
  campaign maps, `mars_city1` to `cpuboss`, ran on both backends: about
  900 frames from the start, with god mode, `give all`, the flashlight raised,
  a zombie and an imp spawned beside the player and noclip on. With point
  lights mapped and subview policy 0 the hook logged nothing on either
  backend. With `r_shadowMapPointLights 0` (Enhanced's old value) it logged
  92 draws on `alphalabs1`'s start on each. `delta2a`'s bathroom mirror with
  the flashlight drew no stencil under subview policy 0 or 1. Applying
  Enhanced to a profile holding `r_shadowMapPointLights 0` sets it to 1, and
  the preset self-test passes.
- The same hook, with two more that logged a light drawn unshadowed for a
  missing map (OpenGL `RB_ShadowMapRunPass`, Vulkan's receiver pass) and a
  remote camera view, on a tour of each of the 27 maps on both backends: 16
  places spread over the map, chosen from where players, monsters, items and
  path corners stand, four headings each, with the flashlight raised. It
  found three causes, now fixed: Vulkan's scratch cube pool was full (85 cubes;
  one view inside `alphalabs3` needed 92), two empty surfaces of `hell1`'s
  `guardianroom.lwo` sent seven lights to stencil on both backends, and
  Vulkan drew stencil for the optional ownership of a light whose other
  ownership had to be mapped (a spot in `hellhole`). After the fixes no view
  inside a map drew a stencil volume or an unshadowed light on either
  backend. Some places lie outside the playable space, where Doom 3 shows
  every area (300 to 555 lights in one view): there Vulkan's 256-light table
  overflows and lights go unshadowed for a frame, then stencil. Players
  never stand there. The `alphalabs2` security console, driven through its
  own `setkeyval` commands, showed three cameras' live views on both
  backends with no stencil or unshadowed light; the mirrors of `delta2a` and
  `delta3` likewise. On each of `d3dm1` to `d3dm5` a listen server and a
  second client (OpenGL and Vulkan in both roles across the five) ran with
  the server's player moved in front of the client, so the client drew
  another player under shadow maps: neither logged a stencil volume or an
  unshadowed light. Not covered: Resurrection of Evil
  (this machine has no `d3xp/pak000.pk4`), combat beyond spawned monsters
  standing by, the cinematics.
- After the `65305957d` sync (2026-11-18), on the staged build: configure,
  compile and stage of every target; `vk_shader_header_pin` passes.
  `game/mars_city1` loads on OpenGL (1,969 entities), runs its intro, saves
  and loads back into the cinematic. Its log carries the same set of warnings
  as the build before the sync run with the same commands, and no error.
  `game/alphalabs1` loads and draws with its HUD on Vulkan (2,106 entities).
  A listen server on `game/mp/d3dm1` (`spawnServer`, Deathmatch) spawns 887
  entities and shows the warmup HUD. The retained title (`ui_retained 1`)
  draws as before. Not run: a remote client against a server (network
  protocol 2.42), the updater, texture packs, PNG textures, the expansion, and
  upstream's native tests (`build_native_tests`).
- In-world GUIs after that sync. Upstream's mirrored-model winding
  (`1a09a52a2`) turned the front face for any space with a reflecting model
  matrix, and a surface GUI's matrix through its texture axes is one, so the
  merged build drew `mars_city1`'s Traffic Monitoring Station and console
  screens black on OpenGL. A surface GUI's space now winds by its host's
  reflection alone (`R_SpaceWindsReflected` in `tr_local.h`, used by
  `RB_SetSurfaceWinding` and the Vulkan `VK_Exec_SurfaceMirrored`). Captured
  on OpenGL and Vulkan: the station screen during the intro and the control
  room's consoles after a save and load draw as before the sync, the text
  reads the right way round, and the OpenGL log has the same warnings as the
  build before the sync.
- After the `966d8ae6f` sync (2026-11-20), on the staged build: configure,
  compile and stage of every target, and `vk_shader_header_pin` passes on the
  regenerated headers. `game/mars_city1` loads on OpenGL and Vulkan (1,969
  entities), saves and loads, and draws the Traffic Monitoring Station and
  the control room's consoles. Its OpenGL log has the same warnings as the
  pre-sync build run the same way, and no log has an error. `game/alphalabs1`
  draws with its HUD on Vulkan, and with `r_useShadowMap 1` and
  `r_shadowMapPointLights 1` on OpenGL and Vulkan with no shadow warning. A
  `game/mp/d3dm1` listen server spawns 887 entities and shows the warmup HUD,
  and the retained title draws as before. Not run: the new outdoor cascades
  (no outdoor map was captured), BC6H textures, texture packs and a remote
  client.
- After the `b1f6ed617` sync (2026-11-21), on the staged build: compile and
  stage of every target. At 1280x720 `game/alphalabs1` draws with its HUD
  on OpenGL, and a `game/mp/d3dm1` listen server draws the world and HUD on
  OpenGL and Vulkan and the death screen on OpenGL. The retained title and
  its pages draw as before (`docs/dev/ui/retained-menus.md`, second
  refinement round), and the start-up screen draws in about 120 draws a
  frame where it took about 240. Logs have no error. Not run: shadow maps,
  `mars_city1`, saves, and Resurrection of Evil.
- After the `d3056567a` sync (2026-11-21), on the staged build at 1280x720:
  compile and stage of every target, and `vk_shader_header_pin` passes on
  the regenerated headers. `game/mars_city1` loads on OpenGL (1,969
  entities), draws the Traffic Monitoring Station, saves and loads.
  `game/alphalabs1`, started with `map`, draws with its HUD on OpenGL and
  Vulkan and writes its start autosave through the storage worker; with
  `r_ssao 1`, `r_ssaoMethod` 0, 1 and 2 (SSAO, HBAO, GTAO) each change the
  picture on both renderers. With `ui_retained 1`, `+map game/alphalabs1`
  at launch goes from the start-up screen to the loading screen and into the
  level on Vulkan, and at the title `opend3_system open` is accepted
  (`result=1`) and the SYSTEM page draws. A `game/mp/d3dm1` listen server
  draws the world and HUD on Vulkan (887 entities), and the dedicated server
  spawns the same map with `si_map` and `spawnServer`. Logs have no error;
  the warnings are the known retail ones. Not run: shadow maps, volumetric
  haze and parallax occlusion (no stock Doom 3 content uses them), texture
  reloads from the settings, and Resurrection of Evil.
- After the `85c34e0c5` sync (2026-11-29), on the staged build at
  1280x720: configure, compile and stage of every target, and
  `vk_shader_header_pin` passes on the regenerated headers. On OpenGL,
  `game/mars_city1` loads (1,969 entities), draws the Traffic Monitoring
  Station, saves and loads back, and `game/alphalabs1` draws with its HUD
  (2,106 entities), with and without `r_depthOfField`. Run with the same
  command line, the pre-sync build logs the same 27 distinct warnings (the
  merged build's generated-image keys carry upstream's BC7 normal-map
  suffix). On Vulkan, `game/alphalabs1` and a `game/mp/d3dm1` listen server
  (887 entities) load and are captured. Started minimized, a Vulkan level
  loads its 1,975 images after the swapchain fix (before it, none). The
  dedicated server spawns `game/mp/d3dm1` with `si_map` and `spawnServer`
  with the same seven warnings as the pre-sync build. Logs have no error.
  The first launch builds the modern GL shader library at start-up, which
  took 23 s on a cold driver cache; level loads were faster than the
  pre-sync build's (`mars_city1` 4.2 s against 6.2 s). Not run: HDR output,
  volumetric fog, stereo 3D, video capture, controllers, VR, the server
  list and moderation, upstream's native tests (`build_native_tests`), a
  remote client, and Resurrection of Evil.
- After the `dd7c826e5` sync (2026-12-07), on the staged build at 1280x720
  with `ui_retained 1`: configure, compile and stage of every target, and
  `vk_shader_header_pin` passes on the regenerated headers. On OpenGL,
  `game/alphalabs1` loads with its AAS (2,106 entities), draws the airlock
  with its HUD, saves, loads back and disconnects; the log has no error.
  The same run on Vulkan draws the same pictures before the save and after
  the load, and logs the same distinct warnings plus one, given three times
  at start-up (the frame vertex ring of open item 4). Neither log warns any
  more that the start-up screen's preview model could not be loaded (the
  `RenderWindow` fix). The dedicated server, headless,
  spawns `game/mp/d3dm1` (887 entities) with the same seven distinct
  warnings as before the sync. The `checks` profile passes (381 checks),
  and the native suite (`push` profile) passes all 218 tests, the five new
  ones included. Not run: ray tracing, MD5 refinement, the retained console
  (no `guis/console.rui`), touch, a remote client and Resurrection of Evil.
- After the `7001a61a5` sync (2026-12-14), on the staged Windows x64
  `debugoptimized` build (MSVC 19.50, NVIDIA GeForce RTX 4060 Laptop GPU,
  driver 591.74 / Vulkan 1.4.325) at 1280x720 with `r_fullscreen 0` and
  `ui_retained 1`, against the Steam Doom 3 install: configure (after
  re-extracting `subprojects/SDL3-3.4.18` with upstream's WGL pixel-format
  patch), compile and stage of every target (`openD3-client_x64.exe`,
  `openD3-ded_x64.exe`, `openD3-updater_x64.exe`, `renderer-gl_x64.dll`,
  `renderer-vk_x64.dll`, `game_x64.dll`, `game-d3xp_x64.dll`, `pak0.pk4`,
  `pak2.pk4`, `opend3-xr-test-runtime.dll`). All three Vulkan shader pin checks
  pass on the five regenerated SPIR-V headers, `build_doom3_menus.py --check`
  passes, and `rebrand_upstream.py --check` finds zero path or identifier
  collisions (only the intentional `openQ4Config` sibling-port check in
  `startup_language_override.py`). The `checks` profile passes 396/396 checks,
  the Meson native suite (`push` profile, `builddir-tests`) passes all 236
  tests (including the 18 new tests), the `runtime` profile passes 4/4
  (`windows_dedicated_server_smoke` x64 on `game/mp/d3dm1`, `controller_runtime`
  all 7 scenarios on `game/alphalabs1`, `audio_asset_inventory` 593 speech
  shaders, `audio_dialogue_coverage` 0 gaps), and `suite_inventory` passes
  (400 checks, 21 pending, 653 files). Live windowed runs on both OpenGL and
  Vulkan draw the retained Doom 3 title menu, report UserStorage directories
  through `paths`, load `game/mars_city1` with `com_fastMapParse 1` and draw
  the intro and Traffic Monitoring Station in-world GUI, and load
  `game/alphalabs1` with its AAS (zero `.cm`/`.aas` CRC mismatches after the
  `mapfile.cpp` `#ifndef OPEND3` fix, no `"AAS"` HUD badge) under
  `r_useShadowMap 1`, `r_shadowMapPointLights 1`, Vogel-disk PCF
  (`r_shadowMapFilterMode 3`, `r_shadowMapPointFilterMode 2`) and adaptive
  shadow resolution (`r_shadowMapAdaptiveResolution 1`). Interactive JPEG
  screenshots (`r_screenshotFormat 2`) write valid JPEGs and load
  `guis/hud/capture_notice.rui`; `saveGame` writes a JPEG save thumbnail and
  `loadGame` restores cleanly followed by `disconnect`. On Vulkan, startup
  merges 15 async pre-warmed pipelines in 88 ms, translates Doom 3 ARB stages
  (`heatHazeWithMaskAndVertex.vfp`, `colorProcess.vfp`), and spawns a
  `game/mp/d3dm1` listen server cleanly. Logs have zero errors; Vulkan startup
  still logs two `frame vertex ring overflow` warnings while slots 0 and 1
  auto-grow from 16 MiB to 64 MiB on the first two startup frames (open item 4),
  with zero overflows thereafter. Not run: Vulkan hardware ray tracing
  (`r_rayTracing`), MD5 refinement (`r_md5Subdivision`), HDR display output
  (`r_hdrOutput`), VR headset / OpenXR, Apple iOS/iPadOS/visionOS builds,
  Linux/macOS/Android builds, a remote multiplayer client, and Resurrection of
  Evil maps (`game-d3xp_x64.dll` was compiled and staged, not played).
- The game library's loading checkpoints and indexed script immediates
  (2026-11-21), on OpenGL at the staged build's default window, `ui_retained
  1`, `+map game/alphalabs1` at launch, seven runs before the change and
  seven after (`com_loadingFrameTrace` 1 or 2). With `g_disasm 1` the
  disassembly of the compiled scripts is byte for byte the same as before.
  `doom_main.script` compiles in 345-570 ms instead of 537-701 ms with the
  start-up screen drawing (216 ms with `ui_retained 0`). Before, the stall
  sampler found start-up gaps of 46-77 ms with the script compiler or its
  includes on the stack (`idCompiler::GetImmediate`, `idProgram::GetDefList`,
  `idParser::Directive_include`); after, those gaps are 44-50 ms, the
  start-up pacer's own cadence (intervals p50 about 43 ms). `INITIALIZATION_PRESENTATION maxGapMsec`
  stays 130-290 ms in most runs either way, because it is set by the
  start-up screen's first vector tessellation and first present (127-409 ms,
  retained interface and driver), not by the game; in the runs where that
  falls before the window it was 57 ms before and 50-51 ms after. The
  start-up took 2,061 ms on average instead of 2,189 ms. The level load's
  gaps did not change (max 96-208 ms after, 83-128 ms before, the same
  spread): on `alphalabs1` no gap over 25 ms has script or animation code on
  the stack before or after, and the longest are the game's first hidden
  frames (`idPhysics_AF::Evaluate`) and the driver at the hand-off. The logs
  have the same 75 warning lines before and after and no error.
  Resurrection of Evil's module carries the same change and was built, not run.
- Stock specular follows Doom 3 on every path. `r_correctspecular` and
  `r_normalizebumpmap` default to 0 (they came from Prey at 1), and the OpenGL
  ARB path passes the specular constant unscaled, as id's `draw_arb2.cpp`
  does, because Doom 3's `interaction.vfp` doubles the specular map itself.
  This was measured against the shadow-map and Vulkan pictures above, not
  against retail Doom 3.
- The player's own shadow, in first person. With a light spawned behind the
  player, the body, head and held weapon cast their shadow on the surface in
  front: in single player on `mc_underground` (`g_showPlayerShadow` now
  defaults to 1; 0 removes the shadow) and in a `d3dm1` deathmatch listen
  server, each on OpenGL and Vulkan, with stencil shadows and with shadow
  maps. The shadow-map report confirms that the test light was shadow-mapped
  in each case, with the player's models among its casters.
- The dedicated server spawns `game/mp/d3dm1` (887 entities).
- The test set ([Testing openD3](testing.md), roadmap QA-02, 2026-11-29).
  Each of the 789 Python scripts inherited from openQ4 was run against
  openD3: 379 tested Quake 4 or Prey content, upstream's game library or
  removed features and were retired, and of the 410 kept, 163 were adapted;
  13 wait for other roadmap items. `tools/validation/opend3_validate.py
  checks` runs the 381 source and contract checks, which pass on a configured
  and built tree. The native suite (`-Dbuild_native_tests=true`) configures
  again, and its 209 tests pass in a `debugoptimized` build run through
  `meson_setup.ps1`. The `runtime` profile passes on the staged build against
  the Steam install: the dedicated server loads `game/mp/d3dm1` headless and
  quits cleanly, the two asset checks read Doom 3's 593 speech shaders, and
  one hidden-window client on `game/alphalabs1` passes every scenario of
  `controller_runtime.py`: openD3's four button layouts and both resets,
  controller hand-over, twin devices, the battery notices, the stick turn
  rates (157.7 and 159.1 degrees a second at full stick in two runs, against
  157.5; the Dynamic preset 356.3 and 361.9, against 357.5), the gyro
  (quarter turns within 1.5 degrees) and the pause when the pad in use is
  lost. The turn-rate and gyro figures
  are measured against real time, so they need a machine with no other
  client running.
- The VS Code tasks and launches. The default build task compiles `builddir`
  and fast-stages `.install`. Run with their own arguments and an isolated
  `fs_savepath`, these launches load their map and exit cleanly on the given
  renderer: `mars_city1` load-and-quit (OpenGL), `comm1` (Vulkan) and the
  `d3dm1` deathmatch listen server (OpenGL). `tools/tests/vscode_fast_build.py`
  passes.
- The "Bake Light Grids (All MP)" task (`bakeLightGrids all-mp`) bakes Doom
  3's five `game/mp/` maps as deathmatch maps in one batch on OpenGL, writes a
  `.lightgridpack` for each and exits cleanly. A later `d3dm3` listen server
  loads its pack from the save path and draws with it. The bake still warns,
  for every map, that another copy of the pack comes first; none exists, and
  the warning is the bake's own read-back check failing (see "Open items").
- `+set fs_game d3xp` mounts the expansion directory, loads `game-d3xp_x64`
  and initialises the game. On the test machine, which has only the
  expansion's patch pack, startup then stops with a parse error in the
  expansion's `guis/mainmenu.gui`.
- With `+set ui_retained 1` the retained title, single-player pause and
  message box present in place of the stock ones, in the vector design of the
  [visual design specification](ui-visual-design.md): the title at 4:3, 16:9,
  21:9 and in a tall window; the difficulty list, from which MARINE loads
  `game/mars_city1`; the exit and quit-game dialogs; the pause over that game
  and its return; the hand-off to the stock options list and credits and
  back; the Load Game and Save Game pages, from which a game in
  `game/alphalabs1` was saved, saved over and deleted; and the options list
  with its CONTROLS, GAME OPTIONS and SYSTEM pages, on which a key was bound,
  two game settings changed and vertical sync was applied through the
  settings service, and the DEFAULTS dialog, whose YES put a changed game
  setting and an unbound key back to their defaults; the mods panel and the
  credits page; and the multiplayer
  list and Game Browser, from which a client joined a dedicated server of the
  same build on the same machine as far as the map load and the player's
  spawn; and the Create Server page, from which a LAN deathmatch server was
  started on `game/mp/d3dm3` with the name, limits and warmup set on the
  page; and the Multiplayer Settings panel, on which the data rate, Always
  Run, the player's name and skin were changed and read back from the
  written config; and the death screen, from which a killed player
  restarted the map, opened the Load Game page and returned to the title;
  and the level loading screen over the stock pictures of `alphalabs1`,
  `admin` and `d3dm1`, at 4:3, 16:9 and 21:9; and the in-game multiplayer
  menu on a local server, from which a player set ready, spectated,
  changed team, said a line of team chat, changed name and skin, bound a
  key, called a frag limit vote that passed, and disconnected, and whose
  System tab opened the SYSTEM page over the game, where vertical sync was
  applied; and the hell level's and the first level's loading screens on
  `hell1` and `mars_city1`; and, in stills taken mid-motion, the menus'
  choreography: the nav band standing aside and dimming, sub-lists and
  pages closing, the top bar's slide, the hint's wipe, the bindings' row
  flash and the grid lighting under the pointer; and the same screens in a
  720x1280 window, where the retained furniture goes to the top and bottom
  edges; and the start-up screen, shown through `testGUI` at seven shapes
  from 32:9 to 9:16 and traced through a real start-up, and the same
  screen standing in for the fallback loading screen on
  `testmaps/test_box`, with the planet's fires drawn on the turning globe;
  and (29 November) the session's stand-in frame between start-up and that
  level's loading screen, which had drawn the stock launch picture and now
  draws the start-up screen on, seen in window grabs of a `+devmap` start.
  [Retained Doom 3 menus](ui/retained-menus.md) lists each check and
  what was not seen. From the merge of 18 November until 20 November the
  settings service refused the retained SYSTEM page (upstream's catalog
  gained `r_shadowMapCharacterSelfShadow`) and the stock page stood in;
  the generator now checks the page against the engine's schema.
- Level pictures (2026-11-20, `ui_retained 1`). `FindMapScreenshot` looked
  for Quake 4's `gfx/guis/loadscreens/<map>.tga`, found nothing in Doom 3's
  packs and fell back to the generic picture, so the stock and retained
  Create Server and the Game Browser showed the start-up planet for every
  map. Under `OPEND3` it looks for Doom 3's `guis/assets/splash/<map>.tga`,
  as Doom 3 does; Create Server on `game/mp/d3dm1` now shows Tomiko
  Reactor's own picture. The Game Browser, a saved game without its own
  shot and the stock pages were not looked at.
- openD3 levelshots (2026-11-20, OpenGL, `ui_retained 0`). Twenty-five level
  pictures are recaptured at the recovered retail camera with shadow maps and
  their wide and tall tiles, in the client-only `baseod3/pak2.pk4`
  ([levelshot capture](levelshot-capture.md)). With it staged,
  `FindMapScreenshot` returns `guis/assets/levelshots/<map>`, and the level
  loading screens of `game/alphalabs2`, `game/delta3` and `game/cpu`, held at
  press-to-continue, show the new picture at 1024x768 and the picture composed
  from the tiles at 1680x720 and 720x1280, with the bars, title and
  description in place. The other loading screens, the menus' level pictures
  and Vulkan were not looked at. Glass in off-axis views (levelshot tiles)
  refracts correctly after the heat-haze vertex-program rewrite in
  `draw_arb2.cpp`; ordinary views were not compared before and after.
- Saving and loading in the same build (2026-11-14, OpenGL, console
  `saveGame` and `loadGame`, an isolated `fs_savepath`). On `game/alphalabs1`
  (`devmap`), with `god`, `noclip` and `give all` set, the player moved with
  `setviewpos` and a `monster_zombie_fat` spawned: after moving away and
  loading, `getviewpos` reports the saved position and yaw, and captures taken
  before the save and five seconds after the load show the same view, the
  zombie still advancing and the same armour, health and ammunition on the
  HUD. The game ran ten more seconds and quit cleanly, and the load logs only
  the warnings an ordinary load of the map does. The same save loads from the
  main menu of a fresh process. A save made 500 frames into the opening
  cinematic of `game/mars_city1` loads back into the cinematic. Before these
  fixes no save loaded; see "Savegames are not stamped" under "Open items".
- Saves that cannot be loaded. A save with one byte changed, one cut to half
  its length and a missing one are each refused before the running map is
  touched, and play continues. Two saves damaged inside the game's payload and
  given a matching integrity trailer by hand, one naming an unknown class and
  one with 64 bytes overwritten halfway, each end with "could not restore
  saved state" and the LOAD FAILED message at the main menu, and a good save
  then loads in the same process.
- Performance presets and the startup system check, 2026-11-21, OpenGL,
  windowed 1280x720 and 720x1280, a profile saved against an older preset
  system (`com_performancePresetCheck` stale, `com_performancePreset low`).
  A plain start opens the check before the main menu: the stock
  `guis/presetcheck.gui` with `ui_retained 0`, `guis/menu/presetcheck.rui`
  over the stock screen's stars and Mars with `ui_retained 1`. Both show the
  detected GPU, memory, threads and display, the ladder with Low outlined and
  Enhanced lit, Enhanced's scale and frame cap, and OPTIONS > SYSTEM in the
  footer. KEEP CURRENT records the version and keeps Low; APPLY RECOMMENDED
  applies Enhanced (15 settings), restarts the renderer and sound and opens
  the main menu; Back records nothing, and the next start asks again. The
  stock System page's High Quality button applies Balanced and lights High,
  and its hardware scan applies the recommendation. The retained SYSTEM page
  steps Video Quality Low, Medium, High (Low, Performance, Balanced), and
  APPLY CHANGES with KEEP saves Balanced.
- Volume follows Doom 3 (2026-11-22). A fresh profile starts at full volume
  (`s_volume_dB 0`, `s_volume 1`, as retail's `DoomConfig.cfg`), with
  `s_quadraticFalloff 1` and the music scale at unity, since Doom 3 has no
  music volume. A profile still on the old -6 dB master and music pairs moves
  to 0 dB once (audio migration step 3). Quake 4's speaker attenuation, which
  cut every spatialized sound but the weapon and item channels by 3.7 dB, is
  gone with `s_speakerFraction` and `s_radioChatterFraction`. Shader volumes
  are no longer clamped at +10 dB (56 retail shaders ask for more), and
  `leadinVolume` is read in dB, as Doom 3 reads it. On `game/mars_city1`
  with `s_soundDistances` during the intro, all 106 live channels carry
  exactly the shader volume times the quadratic falloff. The game converts
  its dB values to the engine's linear scale in three places: an entity's
  `s_volume` (where 0 still means the shader's volume), `SetSoundVolume`
  (bouncing moveables, ragdolls and projectiles, which Doom 3 played at
  0 to +1 dB in place of the shader's volume) and the heartbeat. Those three
  were checked by reading the code, not in play. Doom 3's software mixer
  panning (`s_globalFraction`, `s_dotbias2`, `s_minVolume2`) is not
  replicated, since OpenAL pans, and neither is RoE's slow-motion distance
  scaling (`s_slowAttenuate`).
- Sixteen-player multiplayer, 2026-11-23, Vulkan, windowed. `si_maxPlayers`
  takes 1 to 16 in both games (`MP_MAX_PLAYERS`, 8 by default; Doom 3 took
  1 to 4 and Resurrection of Evil 1 to 8). A dedicated server on
  `game/mp/d3dm1` (deathmatch, 16 seats, LAN, loopback) took 15 clients run
  on the same machine: they joined, spawned and suicided on cue, and three
  timed out while the others were starting (two rejoined), which was not
  looked into further. One client's HUD rank list then showed the leader
  (1 frag), two players level on 0 and its own box framed, numbered
  1, 2, 2, 2, as the server log's frags say. Four telefrags in that match
  came from joining players sent to spawn points idle players stood on;
  `SpawnSpotChoices` (both games) now keeps the choice to free points, which
  was checked by reading the code, not rerun in play. The client that
  spectated saw "Spectating" without the scoreboard, so the scoreboard has
  not been seen with game data: openD3's `guis/scoreboard.gui`
  (`tools/ui/build_doom3_scoreboard.py`) was checked with `testGUI` and
  made-up state at 16:9 with 4, 8, 12 and 16 seats, Team DM at 16, and its
  opening, against the retail board at 4 seats, which it matches but for the
  player count in the title row; the HUD's rank list likewise, crowded
  (1, 2, 2, 9 with the last box framed) and with four players (Doom 3's,
  unnumbered). Create Server's Max Players: the retained page took 12, saved
  to the config, and refused 30; the stock page showed 12 and the log
  confirmed `mainmenu.layout`'s patch reached its field. Not shown: the
  listen-server warning (`#str_100625`, now in all twelve string tables),
  Team DM, Tourney and Last Man with many players, and anything in
  Resurrection of Evil.
- Fixes from the comparison with upstream (2026-11-29, staged build, OpenGL,
  windowed, one profile per run under `.tmp/`):
  - `+set fs_game_base nosuchbase` logs "Ignoring fs_game_base 'nosuchbase':
    missing mod.json", and the profile writes to `baseod3`. `fs_game_base` is
    held to `fs_game`'s check again; the check was lost when The Awakening's
    `7926e2a42`, which had moved it, was reversed.
  - `campaignSelect doom3` selects the campaign without reloading the engine
    (`CAMPAIGN_SELECTED id=doom3 gameDir=baseod3 module=game`). It compared
    the active module with upstream's `game_sp`, which openD3 never loads, so
    every call reloaded, its own continuation included.
  - Render demos are version 15: an entity record keeps Doom 3's
    `weaponDepthHack`, which the writer had commented out, so a played demo's
    view weapon keeps its squashed depth range. A 400-frame demo recorded on
    `game/alphalabs1` read back as v15, and `timeDemoQuit` rendered all 400
    frames. The weapon itself was not looked at. Version 14 and earlier read
    as before, without the flag.
  - Stepping back in a paused render demo seeks to the previous frame's own
    time, upstream's general half of `e20144d74`, lost when that retail-demo
    commit was reversed. `demoStep -1` logged a seek that reached frame 198;
    the frame it stepped from is not logged.
  - Checked by reading the code only: the server relays other players'
    commands by reading `clientInPVS` as the bytes Doom 3's game writes. Read
    as 32-bit words, players in slots 8 to 15 were never relayed, so other
    clients predicted them from stale commands; no game with more than eight
    players has been run since. `opend3://` links compared 11 characters
    (openPREY's `openprey://`) with the 9 of `opend3://`, so every link was
    refused; no link has been opened since.
- Doom 3 rules that the openPREY transplant had replaced (2026-11-29, same
  build and settings):
  - Choice values are drawn left-aligned again, as Doom 3 and upstream force
    them: retail GUIs set `textalign` on 50 of their 67 choiceDefs from when
    it did nothing. Seen on the stock System Options page at 1280x720:
    "640x480", "No", "Stereo" and "On" start right after their labels.
  - Window text is drawn in `foreColor`, not `hoverColor` under the
    pointer, so the menus' own hover fades show again. Not seen: it needs
    the pointer over a menu.
  - `DECAL_MACRO` is Doom 3's (polygon offset, discrete, decal sort, no
    shadows). Prey's version, which still serves `DECAL_ALPHATEST_MACRO`,
    `SCORCH_MACRO` and `OVERLAY_MACRO`, forced translucent coverage, so 113
    of retail Doom 3's 242 macro decals, the lit ones, skipped the depth fill
    and took light without stencil shadows. Not looked at in a level.
  - Create Server's rate presets are Doom 3's 8000, 9500 and 10500 and
    upstream's 25600 for the highest, in place of openPREY's 12000 to 32000.
    Checked by reading the code.
  - The client carries the start-up splash and console logo again
    (`IDB_BITMAP_LOGO`, `assets/splash/doom3_splash.bmp`, 768,040 bytes,
    found in the staged executable's resources), and Meson stages the
    bitmap on other platforms. The splash was not captured.
  - `timeDemoQuit` of an `.mvd` warns "Can't time 'nothing.mvd':
    multi-view demos are disabled for Doom 3's game API" and quits, where it
    failed silently and left the run waiting.
- Retail render demos, 2026-11-29, staged build, windowed at 1280x720, one
  profile per run under `.tmp/`:
  - `timeDemoQuit demo1` plays the retail `demos/demo1.demo`
    (`game/mc_underground`, 2,148 frames) to its end and quits: "2148 frames
    rendered in 22.4 seconds = 96.0 fps" on OpenGL, 21.2 s and 101.5 fps on
    Vulkan, with a fresh profile's settings. The demo logged no warning. A
    Vulkan screenshot taken partway shows Energy Processing with the HUD
    (64 armour, 84 health), the flashlight on and an imp throwing fire.
    Rerun on OpenGL after merging `fca445865` (Doom 3's `DECAL_MACRO` among
    it), the same run took 33.2 seconds, 64.7 fps; whether that is the
    decals or other load on the machine was not looked into.
  - `playDemo shot_demo001` and `playDemo shot_demo002` each hold their one
    frame (OpenGL, `screenshot`): the Mars City Hangar (`mars_city1`) with
    the HUD at 100 health and a marine by the crates, and the B2 Material
    Transfer Lift (`caverns1`) with two cacodemons, the HUD's health, armour
    and ammunition, and the view shotgun. The shotgun is black: the only
    light in that recording that reaches the player is a fog light.
  - Doom 3's own demos are v1 (Doom 3 1.0 and 1.1: no `DS_VERSION`, and the
    retail files have no magic either) or v2 (1.2 and later), and keep id's
    layouts, now read wherever a version is at most
    `OPEND3_RENDERDEMO_DOOM3_LAST_VERSION` (`Session.h`): entity and light
    records with Doom 3's 12 shader parms (the engine keeps 13), the
    reference sound's emitter index after the names, `weaponDepthHack`, and
    in v2 `timeGroup` and `xrayIndex`; the sound world's `SCMD_STATE` as Doom
    3's savegame wrote it; and Doom 3's listener, update and modify records
    (no velocity, six parms with the volume in dB). The state rebuilds each
    emitter with its place and overrides and starts its looping sounds
    again; a one-shot sound caught halfway is not restarted. Before the
    engine work, a script read all three files with id's layout to their
    last byte.
  - openD3's own render demos still play: a 900-frame recording on
    `game/alphalabs1` read back as v15, and `timeDemoQuit` rendered all 900
    frames and quit.
  - The frame keeps its shape on screens that are not 4:3 (2026-11-29,
    OpenGL, `ui_retained 1`). The recorded 2D, laid out for 640x480, had
    stretched across 16:9: `GuiModel.cpp` now draws a Doom 3 demo's
    full-screen surfaces (the damage vignette, double vision, the armour
    effect) full-screen, keeps the crosshair centred and docks every other
    surface to the nearer edge at its own shape, as openD3's live HUD layout
    does; `ui_widescreenLayouts 0` centres the 4:3 HUD and
    `ui_aspectCorrection 0` stretches it, as for the stock HUD. The recorded
    view, framed with Doom 3's 4:3 fields of view, keeps its vertical one
    and widens the horizontal one as `idGameLocal::CalcFov` does (the
    reverse where the screen is taller than 4:3). Seen at 1280x720 on
    `shot_demo001`, `shot_demo002` and demo1 partway, and at 600x900 on
    `shot_demo002`: the panels sit in the corners like the live HUD on
    `alphalabs1`, the crosshair is round, and the cacodemons keep their
    shape, where the tall window had squeezed them. Every surface the three
    retail demos draw lies wholly in the screen's left or right half, the
    middle third or across the whole width, which is what the docking reads;
    a recording with a full-screen GUI such as the PDA was not at hand.
- The retained interface as the default for launches (2026-11-29, OpenGL,
  1280x720, `ui_retained 1`): a map load on `game/alphalabs1` logs the same
  47 distinct warnings as with `ui_retained 0`; before, it added the missing
  Remastered HUD document, the missing HUD artwork for `guis/hud.gui` and
  `guis/cursor.gui`, and five images upstream's retained HUD precaches.
  The HUD drawn is the stock one with openD3's wide layout.
  - Not checked: sound during `playDemo` (a timedemo is muted; its sound
    commands were all read without a warning); the 26 frames of demo1 that
    record Doom 3's double vision (crop, render, capture `_scratch`, uncrop),
    which playback replays as Doom 3's did, before the frame's scene is
    drawn; and a Doom 3 1.2 or later recording, since none was at hand. Such
    a file starts with Doom 3's magic, `DOOM 3 RDEMO`, which `DemoFile.cpp`
    now accepts with Doom 3's compression schemes 0 to 3.
- The weapon wheel ([weapon-wheel.md](weapon-wheel.md)), 2026-11-29, on the
  staged build of its branch, Vulkan, a 1280x720 window, `ui_retained 0`
  `s_noSound 1`, `g_weaponWheelDebug 1`; input from a virtual controller
  (`virtualController`, LB held for the wheel) and the engine's synthetic
  mouse (`in_presentationViewProbe`):
  - Doom 3, `game/alphalabs1` after `give all`: the wheel put each of the
    player definition's weapons on its point by name. Holding LB opened it;
    captures mid-opening, unlit and lit show the inverted pentagram burning in
    over the level, the retail icons, ammunition, chalk for none and the ring
    on the weapon in hand. Pointing the stick at point 6 lit the plasma gun and
    releasing took it (the plasma gun was then in hand). With LB held, 1,600
    counts of mouse motion through the ordinary mouse path lit the machine gun
    and took it, and `getviewpos` read yaw 90.0 before, during and after: the
    view held still. A 60 ms tap took the soul cube (impulse 9). The world ran
    at 0.30 while the wheel was open and at 1.00 after each close. The same
    run on the build merged with `448562047`, with `ui_retained 1` (now the
    launch default), gave the same log and the same picture.
  - Multiplayer, a listen server on `game/mp/d3dm1` (deathmatch, loopback) and
    one client: the server's own player took the rocket launcher; the client
    took its fists, which went to the server as `EVENT_WEAPONWHEEL` and came
    back in the snapshot (the client then had the fists in hand). Neither
    slowed its world. Captures from both were looked at. The client's wheel
    loads its icons at the client's spawn, after its level load, so they join
    the "non pre-cached" warnings its HUD and view effects already give there.
  - Resurrection of Evil: after the 85c34e0c5 sync `game-d3xp_x64` did not
    load at all (`idSysLocal::DLL_GetFileName` had lost openD3's `game-`
    prefix and looked for `game-d3xp_x64x64.dll`); restored. With only the
    expansion's patch pack on this machine, its module was run on
    `game/alphalabs1` from a base folder holding Doom 3's `base` and an empty
    `d3xp`, with a temporary stand-in for RoE's player layout (grabber,
    double-barrel and artifact inheriting Doom 3's fists, shotgun and soul
    cube, at RoE's slot numbers, with its `weapontoggle0` and `weapontoggle3`).
    The wheel put them on their points by name; it took the double-barrel and
    then its partner the shotgun, the grabber and then the fists, and the
    artifact; the world slowed and recovered each time; the expansion's
    weapons without a known icon showed their names. Without the stand-in
    the module drops the map at once in its own HUD code (`Unknown weapon in
    decl 'weapon_bloodstone_passive'`). The expansion's first run re-executes
    `default.cfg` (`g_xp_bind_run_once`), whose `unbindall` had removed
    openD3's defaults (the wheel's Q and LB); it now runs
    `opend3_defaults.cfg` after it.
  - Not covered: a physical keyboard, mouse or controller; B and Escape to
    cancel; the mouse wheel's step; reduced motion; OpenGL; screen shapes
    other than 16:9; the sounds (not heard; their samples are in the retail
    packs); Resurrection of Evil with its own content.
  - The second round (2026-11-29, same settings, `ui_retained 1`, one client):
    the HUD-style wheel, now the default, built its ten cells from white
    flashes clockwise and lit the plasma gun's; with `g_weaponWheelPentagram
    1` the next opening drew the smaller, lighter pentagram; both took their
    weapon. Each opening logged "depth of field", and the captures show the
    corridor well out of focus behind the wheel with the view weapon sharp
    (the lens request; the engine's wheel mode had barely blurred it). With
    `r_depthOfField 0` both logged "soft focus" and the captures show the
    view softened by the nine-tap copy, the weapon included; the first try,
    one tap of a 128x64 copy, looked blocky. The crosshair was hidden while a
    wheel showed. Not run again: multiplayer, Resurrection of Evil's tree.
  - The offset (2026-11-29, one client, 1280x720): with `ui_weaponWheelOffset`
    at its default 27 both wheels drew to the right of the centre, whole and on
    screen, with the crosshair showing; with 0 the HUD wheel was centred.
    Both took their weapons. Not looked at: other screen shapes, where the
    clamp holds the wheel on screen.
  - The retained documents (2026-11-29, one client, Vulkan, 1280x720,
    `ui_retained 1`, `ui_hudLayout` 1): both wheel documents loaded inside the
    level load ("parse prefetched", 14 ms and 9 ms) once the prefetch named
    them; before, the first opening parsed the pentagram's on the spot in
    839 ms and loaded its images then. With the HUD layout at 1 each wheel
    drew from its document, to the right at the default offset: the HUD
    style's ten vector cells, icons, ammunition, pips and readout plate with
    the shotgun lit, and the pentagram's circle, strokes, nodes, sigil and
    readout with the plasma gun lit; setting `ui_hudLayout 0` mid-hold
    switched each to its stock GUI, and the captures match apart from the
    vector strokes' glow. `ui_weaponWheelOffset 0` mid-hold re-centred the
    pentagram's document. The first attempt was refused with "State ID is
    reserved by the GUI source contract: name"; the readout's weapon name is
    now `gui::title`. The pips' smaller size and the lit cell's dimmer box
    were set after the run (and seen in the cursor dot's runs below). Not covered: the
    sigil's turning direction, multiplayer, Resurrection of Evil's tree, the
    Minimal layout (`ui_hudLayout 2`) and other screen shapes. The virtual
    controller's left bumper did not reach the wheel in two of the runs; the
    run that drew both styles bound the wheel to JOY1 to JOY6 in its script.
  - The cursor dot (2026-11-29, two runs of one client, same settings, the
    wheel bound to the bumpers in the script): in both styles and both
    presentations (the retained documents and, with `ui_hudLayout 0`, the
    stock GUIs) the dot showed dim at the centre on opening, ran to the rim
    with the synthetic mouse (`in_presentationViewProbe`) and lit the machine
    gun and the BFG, and sat half way out at a half push of the stick (the
    soul cube lit). In the first run a released stick left the dot where the
    stick last pointed, which looked like the neighbouring weapon; in the
    second it settled on the lit point (the grenades) in both styles. The
    smaller pips and dimmer lit cell set after the previous run were seen
    here. Not covered: a physical mouse or stick, the mouse wheel's step
    moving the dot, reduced motion.
  - Mouse input and clipping as openQ4's wheel (2026-11-29, one client,
    same settings, `sensitivity 20`): the cursor now reads the usercmd's raw
    mouse counts. `in_presentationViewProbe` reached them only after it was
    made to advance the running counts a real mouse advances (`MouseProbe` in
    `UsercmdGen.cpp`, an `OPEND3` site). About 6,000 counts to the right held
    the HUD wheel's dot on its cells' outer edge (225 px from the centre at
    720p, 150 units) with the machine gun lit; 100 counts back brought it to
    63 units at once (60 expected), so none of the overshoot was kept. The
    pentagram did the same leftwards: the dot held on the circle (about 123
    units) with the BFG lit, and came back to 43 units (34 expected; the
    probe's timing is a frame either way). The raised view sensitivity made
    no difference. Not covered: a physical mouse, vertical motion and
    inverted pitch (the probe moves sideways only), the mouse wheel's step
    keeping the cursor's reach.
- Controller layouts (2026-11-29; the buttons are listed under "Controllers"
  in `docs/user/client-settings.md`). Classic is now `opend3_defaults.cfg`'s
  controller binds; Bumper Jumper and the one-handed left and right layouts
  are `controller_layout_<name>.cfg`, written for Doom 3. Three test runs of
  the staged client on OpenGL in a 1280x720 window that was never
  activated, `ui_retained 1`, `s_noSound 1`, `g_debugWeapon 1`, each with
  no saved settings in its `fs_savepath`: `+devmap game/alphalabs1
  +waitMsec 22000 +exec <cfg>`, with input from a virtual Xbox controller
  (`virtualController`) and state read with `getviewpos`, the weapon
  states, `bind` and `ui_retainedStatus`:
  - A fresh profile starts in Classic (`in_joystickLayout 1`,
    `controllerLayout` answers "classic") with every Classic button bound.
    After `give all` and the machine gun: the right trigger fired (six
    `Fire` states in two pulls), X reloaded (`Reload`), the left stick
    walked 136 units in 0.7 s, the right stick turned the view from yaw 90
    to 34.3, A jumped (view height 164 to 209) and B crouched (164 to 128).
    Y took the chaingun, D-pad left the machine gun back, the right bumper
    the flashlight and a second press the machine gun again; the left
    bumper opened the weapon wheel (the world slowed to 0.30 and recovered
    on release); the left trigger held zoom (captured beside the same view
    unzoomed); Menu opened the retained pause menu, four times out of four.
    View closed the PDA that `give pda` opened with its first-use tip, and
    opened and closed it again. With View held, the context layer gave A
    `savegame quick`; the save itself was not seen, because a context
    command is appended to the command buffer, where the test's own script
    reached `quit` first.
  - Each preset applied and reported its number (2, 3, 4), its binds and
    its settings: the one-handed layouts set `in_toggleCrouch 1`, the left
    one `in_joystickSouthpaw 1`, and choosing Classic afterwards put all
    three settings back to `0`. Bumper Jumper's left bumper jumped (164 to
    210). One-handed left fired from the left trigger, walked forward 136
    units on the left bumper, turned with the left stick (yaw 90 to 36.1)
    and opened the pause menu from View, which is bound to `togglemenu`
    (newly honoured by `idSessionLocal::ProcessEvent`). One-handed right
    walked forward on the right bumper and crouched and stood with two
    presses of B.
  - Rebinding one button showed Custom (`0`). `resetController` after the
    one-handed left layout restored Classic, the stick swap and the toggle
    and left a changed keyboard bind alone. The retained title's DEFAULTS
    (YES) after unbinding the right trigger, the left bumper and Q put all
    three back; before, the menus' resets ran `default.cfg` alone, whose
    `unbindall` dropped openD3's defaults. The fallback for a missing
    layout file had the same gap and now restores Classic (not run).
  - The PDA with a controller (`idPlayer::RouteGuiStick` in both game
    trees; one more run like the above, with `gui_debug 1` to print the
    PDA's cursor position): `give pda` opened the PDA with its first-use
    tip and the cursor at (-107, 0), the left edge of a 16:9 screen in the
    PDA's 640x480 units. The right stick at 0.6 for one second took it to
    (75, 0) and the right trigger then dismissed the tip, which takes
    clicks from 10 s after it opens. The stick at 0.5 down for 0.7 s took
    the cursor to (75, 70), and the right trigger there opened USER EMAIL:
    the inbox and the first email were shown. After View closed the PDA
    and the stick turned the view from yaw 90 to 4.9, View opened it again
    with the cursor still at (75, 70). The cursor itself is not drawn in
    these captures: the PDA is a menu GUI, which draws no cursor while the
    window has no focus.
  - Not covered: a physical controller; navigating or leaving the menus
    with the controller (B closed the pause menu in two of five tries; the
    retained menus refuse input while the window has no focus, which
    these runs never gave it, so the misses were not judged); the run
    button (see the next item); multiplayer; Vulkan; Resurrection of
    Evil, whose bindings use the same impulses but whose `default.cfg` was
    not at hand.
- Running and Always Run (2026-11-29). `in_alwaysRun` now applies only in
  multiplayer, as id's `UsercmdGen.cpp` had it: `IsRunButtonActive` and
  `InitCurrent` test `idAsyncNetwork::IsActive()` at two `OPEND3` sites,
  and the CVar's help says "only in MP". Its default stays `1`. That value
  now matters only in multiplayer, where Doom 3 left the choice to the
  Multiplayer settings page (Always Run, `#str_04102`, which openD3's
  retained and stock pages both show), and the controller's default look
  speed (PAD-02) is still derived from it. Upstream's
  `MigrateLegacyRunDefaults`, which turned a saved `in_alwaysRun 0` into
  `1` once for Quake 4's footstep-authored run animations, is compiled
  out with its `in_runDefaultMigrated` flag: in Doom 3 a saved `0` is the
  player's choice. Two runs of the staged client on OpenGL in a 1280x720
  window that was never activated, `ui_retained 1`, `s_noSound 1`, with
  no saved settings: `+devmap game/alphalabs1 +waitMsec 22000 +exec
  <cfg>`. Each measured leg pushed a virtual Xbox controller's left stick
  (`virtualController`) fully forward for 700 ms, then waited 500 ms for
  the player to stop, and did the same backwards. The run button was
  Classic's left-stick click (`_speed`). Positions came from `getviewpos`
  and game time from `sys.getTime()` through `script`. The second run's
  figures, each leg 1.0 to 1.3 s of game time:
  - Single player: a fresh profile reads `in_alwaysRun 1`, and
    `in_runDefaultMigrated` no longer exists. The stick alone walked 98
    and 100 units. With the click held the player ran 161 units, and a
    forward leg that stopped at 138 met something at the same spot as the
    layouts run's 136 (y 935.7). After 26 s of walking back and forth the
    click still ran 161 and 164 units. After 26 s of running back and
    forth with it held, it gave 108 and 113, against 98 and 85 for
    walking straight afterwards; after 6 s standing still it ran 161
    again. Doom 3's player runs at 220 units a second for 20 of its 24 s
    of stamina and then slows to the 140 of a walk (`idPlayer::AdjustSpeed`,
    the player definition's `pm_` keys), so the run button now runs,
    walking spends no stamina, and running does.
  - Multiplayer: a listen server on `game/mp/d3dm1` (Deathmatch, in
    warmup), started by `spawnServer` from the same script. The stick
    alone ran 204 and 199 units, and with the click held the player
    walked 116 and 114 (the first run; the second run's spawn point put a
    step and a slope in the way, and gave 186 and 152 against 75 and 114).
  - The first run's three legs after the running shuttle came out at
    about half length, which was not explained: that window had been
    minimized from outside once, and its mouse was live (the view turned
    2 degrees). The second run added the game-time stamps and
    `in_mouse 0`, and was not minimized.
  - Not covered: Shift and the other keyboard paths (the same `_speed`
    button, but no key was pressed); the turn keys, which in single
    player now turn faster only while the run button is held, as in
    Doom 3; `in_toggleRun`; Resurrection of Evil, whose player runs and
    spends stamina by the same code; the Android touch controls'
    always-run switch, which sets `in_alwaysRun` and so now changes only
    multiplayer.

- The campaign through its level changes (roadmap PLAY-01, 2026-11-29),
  on the staged build of its branch: OpenGL, a 1280x720 window parked
  beyond the desktop and never activated, OpenAL's null device,
  `ui_retained 1`, `com_maxfps 60`, a fresh profile in its own
  `fs_savepath`. One launch of `tools/tests/campaign_runtime.py` took
  Doom 3's 27 maps from `+map game/mars_city1` to the end of the game in
  1,350 s and quit cleanly; no log line is an error. The chain is each
  map's `target_endlevel` `nextMap` (`hellhole`'s has `endOfGame`), the
  order of `docs/user/campaigns.md`. The game ran each map's config as the
  map started or a save was restored (`opend3_mapExec`), and the configs
  used openD3's own helper commands, `opend3_*` in `gamesys/SysCmds.cpp`
  of both game trees (none read or copied from upstream's game). The run
  did not walk the levels or play their scripted events between start and
  exit, kept god mode on, and gave weapons with `give`:
  - How each level was left. `opend3_exit` traces the map's
    `target_endlevel` back through the entities that target it to the
    panel or trigger that fires it, and stands the player there (in front
    of a panel in noclip, as `nextGUI` does). On 22 maps the attack button
    then pressed the exit panel and the level ended: `mars_city1`,
    `mars_city2`, `admin`, `alphalabs1` to `alphalabs4`, `enpro`,
    `commoutside`, `comm1`, `recycling1`, `recycling2`, `monorail`,
    `delta1`, `delta2b`, `delta3`, `hell1`, `delta5`, `cpu`, `cpuboss`,
    `site3` and `caverns1`. On three, the press did not end the level
    within 12 s and the panel's own command (`activate`, what its button
    sends) did: `mc_underground`, whose panel is a light that only switches
    on after the scripted invasion; `delta2a`, whose teleporter panel then
    ran its teleporter sequence; and `caverns2`. On `delta4` the player was
    put in the exit trigger (`trigger_once_2`) and the level ended 10 s
    later; in play the deaths of its two hell knights count down to that
    trigger, but they take no damage while hidden and were left alone.
    `hellhole` ended as the game does: the Cyberdemon's death started the
    ending (its death, the ending camera, the credits camera), the credits
    were skipped at game time 99.7 s, as Escape would, and the game
    disconnected to the main menu. No level needed the fallback `map`
    command. In an earlier run `delta2a`'s teleporter sequence outlasted a
    15 s wait, the fallback started `delta2b` with a fresh player, and the
    wait became 40 s.
  - What the level changes carried. `give all` on `mars_city1` gave the
    arsenal and armour, and both reached every level up to `delta4` with
    the ammunition topped up (`give ammo`). `hell1`'s own
    `target_removeweapons` left the fists, the soul cube and the PDA, as
    the map intends; the run skips the pickups that follow, so `delta5`
    gave the weapons back. Every level wrote its level-start autosave, and
    at each map change the collision manager released the previous map's
    models (see the fix below).
  - The opening and the PDA. `mars_city1`'s intro cinematic played to its
    end (game time 96 s) and was not skipped; later openings were skipped
    after 4 s. The player was then moved onto the welcome video disc
    (`item_videocd_18`, picked up by touch) and the security desk's PDA was
    triggered (`trigger player_pda`). The PDA opened with its first-use
    tip, and `opend3_pda` clicked its 640x480 canvas as the mouse would:
    the tip away, VIDEO DISKS (the page opened, `PDVideo::visible` 1), the
    first video and PLAY, which sent `updatePDA2 ; playpdavideo`. Captures
    4 s apart show two different frames of "Welcome to Mars Research
    Facility One" in the video window. USER EMAIL then showed the inbox and
    Director Banks's welcome message. The PDA also held the Marine Command
    Briefing disc the personal PDA brings.
  - Combat. A fight ran on 25 maps (not on `mars_city1`, a no-weapons map,
    nor on `mc_underground`, whose weapons stay disabled until its
    invasion), and on 23 of them the log shows hits or deaths in play;
    nothing reached the player on `caverns1` and `caverns2`.
    `opend3_wakeHostiles` activated the four nearest hostile monsters still
    waiting for their trigger, as that trigger would (hidden ones teleport
    in), the engine's `spawn` put an imp and a fat zombie in front of the
    player, and for 16 s `opend3_autoFight` turned the player to the
    nearest hostile in sight and held attack, with the chaingun where the
    player had one. The combat log (`opend3_logCombat`) recorded 62 moves
    toward the player (`to_enemy`, `to_attack_position`) with each
    monster's position as it came, 66 hits on the player (imp fireballs
    and claws, zombie bullets and fists; damage 0 under god mode) and 60
    deaths in play, 58 of them to the player's fire: 45 spawned monsters
    and 13 of the maps' own. `opend3_killHostiles` then killed the rest
    within range through the damage path, 474 in all, so their deaths ran
    as in play, death targets included; Sabaoth died that way on `cpuboss`.
    The Guardian (`hell1`) and the Cyberdemon (`hellhole`) take no damage
    from the player's weapons and were killed outright (`force`): the
    Guardian's death switched `hell1`'s teleporter panel on, and the
    Cyberdemon's started the ending.
  - Saves across a level change. On `mc_underground` a console save
    (`saveGame`) was made; at the end of the next level, `mars_city2`,
    `loadGame` restored it (position (3848 -1216 232), yaw -180, health
    100, armour 125 and the thirteen weapons, as saved), the restored
    level was left through its exit again, and `mars_city2` was played a
    second time. In the same way `alphalabs1`'s level-start autosave
    (`Autosave_game_alphalabs1`) loaded from the end of `alphalabs2`, at
    the start position (-668 800 96) with the arsenal it was written with.
  - Fixed on the way, each an `OPEND3` site: the collision manager kept
    every level's models (Doom 3's game frees none at a map change, since
    id's `LoadMap` freed the previous map's, and never gives back the
    reference each clip model's `LoadModel` takes), so the 2,048-slot table
    ran out on the fourth map ("LoadModel: no free slots" going from
    `mars_city2` to `admin`); `LoadMap` of a new map now releases the
    previous map's references and purges the unused models, and each
    release left 0 of 570 to 803 slots in use. Sample names with a dotted
    base lost their sound: `player_rocketlauncher_reload`'s
    `rocket_launcher_reload.st.wav` (the retail file is `….st.ogg`) and
    `admin`'s `arm_1.5s.wav` and two like it played the default, because
    the loader took the dotted part for the extension; it now also tries
    the name with `.ogg` and `.wav` appended, as Doom 3 swapped only the
    last extension, and the warnings are gone. The chapter list named
    `game/communications` for `game/comm1`.
  - The warnings, 1,289 lines of 368 kinds, triaged: 291 kinds are
    openQ4's "Loading non pre-cached … decl" (the sounds and decls Doom 3's
    map scripts start by name at run time, which id's engine loaded on
    demand without a word); the Quake 4 menu images (at every level load),
    `guisounds`, `#str_107240`, `s_driver` and `r_showSkel` are open item 4;
    the retail data's own are 35 images and 7 sounds its packs lack or
    misname (`inner1` for `inner_1.ogg`, `soiund/xian/pulse`), a missing
    model, two GUI keys naming entities, an unknown classname on
    `mars_city2`, `af_pose` missing for three marines, 11 cinematic actors
    without AAS, `map_commoutside.script` triggering an `$end_level` the
    map lacks and `delta4` calling a `map_delta4::d4_fadesounds` no script
    defines; the run's own are two moveables falling out of the world (drops
    of monsters killed in their closets), monsters that could not reach their path corners and the helpers'
    lookups of `damage_triggerhurt_1000` and `ammo_types`. The `}` image of
    open item 13 appears once per process, at the first level change.
  - Not covered: walking the levels, their mid-level scripts, keycards
    and lifts, fights without god mode, mid-level cinematics played
    through, the PDA's audio logs and objectives, quicksaves and loading
    from the menus, Vulkan, Resurrection of Evil.

That is all that has been run. In particular, nothing here is evidence for:
playing the campaign's levels through by hand (the campaign run moved the
player to each exit and kept god mode on), their mid-level scripted events,
the PDA's audio logs and objectives, fighting between players in
multiplayer, Linux, macOS, Android, ARM64 or VR. The TrueType text was not compared
screen by screen with the bitmap path, and was not checked on Vulkan, in the
PDA, on in-world screens or in a language other than English. The wide and
tall layouts were not checked in a multiplayer match, with the HUD's
objective, inventory and pickup notices showing, on the message boxes, intro
and credits as the game raises them, or in Resurrection of Evil. Saves were
loaded only in the states listed above: not from the menus, not a quicksave,
not during combat or with projectiles in flight, not on Vulkan and
not in Resurrection of Evil, whose module carries the same fixes but has not
run a map.

- Bind prompts in the retained menus (2026-11-29, OpenGL, 1280x720): the
  hint line's SELECT, BACK, CLEAR, DELETE and REFRESH prompts follow mouse,
  keyboard and a simulated controller (`testPromptDevice`, `in_promptStyle`,
  `in_swapConfirmBack`), and a click on BACK closes CONTROLS
  (`docs/dev/ui/retained-menus.md`, Verified). No physical controller.
- Brush models touching an area plane (2026-12-08, OpenGL, hidden window):
  `listRenderEntityDefs` on a `game/mp/d3dm4` listen server. The staged
  build of 29 November placed the floor `nkd_func_static_441` (-768 0 -160)
  in no area; with the renderer change taken from openPR06 it is in one,
  with two light interactions. Two `airtank.lwo` models at (-1127 -631 96)
  and (-1143 -631 96) are in no area on either build, and neither log has an
  error. The floor was not looked
  at on screen, and Vulkan was not run.
- Engine, game-library and retained-menu parity round (2026-12-14, staged
  `.install/openD3-client_x64.exe`, OpenGL and Vulkan, windowed 1280x720,
  `r_fullscreen 0`, `ui_retained 1`, isolated `fs_savepath`, plus
  `openD3-ded_x64.exe +set fs_game d3xp`):
  - Automated suite: all 236 native tests in `builddir-tests` pass (`236/236`),
    all 399 Python source/contract checks pass (`399/399`, including newly
    promoted `server_browser_contract.py`,
    `material_constant_registers_contract.py` and
    `renderer_gles_symbol_closure.py`, reducing pending checks from 21 to 18),
    and all 4 runtime checks pass (`windows_dedicated_server_smoke`,
    `controller_runtime`, `audio_asset_inventory`, `audio_dialogue_coverage`).
  - Engine fixes and startup warning cleanup: `ChatWindow.cpp` uses Doom 3's
    `fonts/bank` and a slate/cyan vector plate under `OPEND3` (zero missing
    `gfx/guis/mainmenu/screen`/`tooltip_edge`/`tooltip_mid` warnings);
    `r_showSkel` matches range `0..3` in both `src/game` and `src/d3xp` (zero
    CVar mismatch warnings); 208 missing engine/UI/browser strings (including
    `#str_107240` and `#str_104350`) are populated across all 12
    `*_opend3.lang` tables (zero unknown-string warnings);
    `vk_GuiExecutor.cpp` starts the vertex ring at 48 MiB on large-BAR GPUs
    under `OPEND3` (zero `frame vertex ring overflow` warnings on startup);
    `ServerScan.cpp` maps Doom 3's five game types (`Deathmatch`, `Tourney`,
    `Team DM`, `Last Man`, `CTF`) and match limits (`si_captureLimit` /
    `si_fragLimit`); `R_MaterialConstantRegistersSelfTest` passes both in the
    contract harness and live via `rendererPBRMaterialSelfTest` on OpenGL and
    Vulkan; `gles_Backend.cpp` provides the ARB startup/input stubs;
    `SND_IsMusicSamplePath` classifies Doom 3's `sound/ed/music/`,
    `sound/xian/music/` and `music_*` sample paths; `KeyInput.cpp` drops Quake
    4's `buymenu` and `_voicechat` context actions under `OPEND3`; and
    `opend3_profile_steamdeck.cfg` removes Quake 4's six `pm_*` CVars and adds
    `ui_retainedTextScale 1.25`.
  - Game-side parity (`src/game/` and `src/d3xp/`, `GAME_API_VERSION` kept at
    8): `g_inCinematicState` mirrors `idGameLocal::inCinematic` and drives
    `Doom3Game_InCinematic()` — confirmed reading `1` during `game/mars_city1`'s
    opening cinematic and `0` in `game/alphalabs1` gameplay on both renderers;
    `g_fov` (archived, 60–130), `g_viewKick` (0–1) and `g_screenShake` (0–1)
    are wired into `PlayerView.cpp` and verified on `game/alphalabs1` at
    `g_fov 105` with Vogel-disk PCF (`r_shadowMapFilterMode 3`,
    `r_shadowMapPointFilterMode 2`) on both OpenGL and Vulkan; and
    `openD3-ded_x64.exe +set fs_game d3xp` verifies all new CVars and
    `r_showSkel` register cleanly in `game-d3xp_x64.dll` with zero warnings.
    Weapon-fire rumble/trigger pulses, directional damage haptics and per-frame
    controller state (`ControllerRumblePulse`, `ControllerTriggerPulse`,
    `ControllerDirectionalPulse`, `ControllerSetPlayerState`) are wired into
    `Player.cpp` and `PlayerView.cpp` in both trees and build cleanly; physical
    controller haptics/adaptive triggers were not felt on hardware.
  - Upgraded Doom 3 retained menus and On-Screen Keyboard (17 generated
    documents, inspected visually in 1280x720 captures on both OpenGL and
    Vulkan): `SYSTEM` exposes all five tabs (`VIDEO`, `LIGHTING`,
    `POST-PROCESSING`, `EXPERIMENTAL`, `AUDIO`) covering renderer, window mode,
    screen size, refresh, FPS cap, VSync, render scale, brightness, AA,
    shadow maps, point shadows, shadow filter (Hard/PCF/PCSS/Vogel PCF),
    shadow resolution, character self-shadows, specular, bump, anisotropy, AO
    (Off/SSAO/HBAO/GTAO), bloom, motion blur, DoF, HDR output/peak/paper white,
    stereo 3D, adaptive shadow budget, ray tracing, MD5 refinement, volumetrics,
    SSR, SSGI, dynamic resolution, GPU skinning, and full audio mix (Master/Music/Voice,
    Reverse, EAX Reverb, HRTF, Speakers, Original Game Sound); `GAME OPTIONS`
    adds `GAMEPLAY` (Player Name, FOV, Player Shadow, HUD/Gun/Reload/Switch/Decals,
    View Kick, Screen Shake, Dialogue Subtitles) and `FILES & STORAGE`
    (screenshot format/naming/clipboard/notice/sound plus the UserStorage Phase 2
    `storageModal` with live paths, cache size, Clear Cache and seven folder
    buttons); `CONTROLS` adds `MOUSE` and `CONTROLLER` tabs alongside all 43
    bindings; `LOAD GAME` and `SAVE GAME` add `Open Folder` buttons gated on
    `*.canOpenFolder`; and `guis/menu/keyboard.rui` presents in Doom 3's
    slate/cyan vector design when editing `game_name` with `ui_onScreenKeyboard 2`,
    reporting `ON_SCREEN_KEYBOARD shown=1` and typing characters into the field
    on both OpenGL and Vulkan.
  - Not covered in this pass: physical controller hardware (rumble, adaptive
    triggers, OSK navigation from a physical pad), interactive native folder
    picker clicks (`SDL_ShowOpenFolderDialog`), 21:9/tall aspect checks of the
    new menu tabs, listening to Doom 3 EAX reverb on speakers against dhewm3,
    and Resurrection of Evil maps (still no full RoE install on this machine).
- Round 3 parity pass (2026-12-14, Windows x64, `debugoptimized`, MSVC 19.50,
  `r_fullscreen 0`, `ui_retained 1`, OpenGL and Vulkan at 1280x720):
  - Fixed the two remaining Android host defects (`PackageStorage.java` no
    longer requires unshipped `pak1.pk4`; `openD3Activity.java` adds
    `headsetBuild()` / `isHeadsetBuild()` and Quest headset orientation and
    launch-argument handling) and promoted `tools/tests/android_build.py` from
    `PENDING_TESTS` to `python_checks` (17/17 unit tests OK; 400 passing
    Python checks, 17 pending).
  - Cleaned remaining `QA-04` Quake 4/Prey leftovers under `OPEND3`: gated
    `PREY_RETAIL_IMAGE_ALIASES` and `PREY_RETAIL_KNOWN_MISSING_IMAGES` off in
    `Image_load.cpp`; gated `ui_hitscanTint_idx`, `roadhouseCompleted`,
    `wicked` and `casino` writes off in `Session_menu.cpp`; updated
    `ArenaCampaign.cpp` to match `game`/`game-d3xp` modules; updated
    `RetainedPauseShot` (`Session.cpp`) and `Session_menu.cpp` to resolve Doom 3
    `guis/assets/splash/<map>` levelshots and fall back to
    `guis/assets/blankLevelShot` instead of Quake 4's
    `gfx/guis/loadscreens/generic`; cleaned Prey wording in `snd_system.cpp`
    and `Session_demo.cpp`; and rebranded `#str_41584`, `#str_41585`,
    `#str_42028`, `#str_42760` and `#str_231552` to Doom 3 / Resurrection of
    Evil across all 12 `*_opend3.lang` tables.
  - Added clean GPLv3 game-side parity identically in both `src/game/` and
    `src/d3xp/` (`GAME_API_VERSION` remains 8):
    - Late Look (`in_presentationView`): `Session.cpp` bridges
      `usercmdGen->GetPresentationViewAngles()` via internal read-only CVars
      (`in_presentationViewValid/Yaw/Pitch`), and `PlayerView.cpp` applies the
      presentation yaw/pitch delta to the drawn camera and first-person weapon
      render entity without mutating simulation state, saves or demos. Verified
      live in `game/alphalabs1` with `in_presentationView 1` and
      `in_presentationViewProbe 300` (`"in_presentationViewValid" is:"1"`) on
      both OpenGL and Vulkan.
    - Controller Aim Assist (`GAME-05`, `PAD-03`): `Player.cpp` calls the
      engine's `ControllerAimAssist.h` math (`AimAssistSlowdown`,
      `UpdateAimAssistFollow`) against live visible hostile `idAI` (and MP
      opponents only when `si_aimAssist > 0`, plus `guiSlow` on world screens)
      and resets `in_aimAssistSlow/Yaw/Pitch` on map shutdown and camera locks.
      Verified compiling, running without warnings with `in_aimAssist 2` in
      `game/alphalabs1`, and resetting cleanly; physical controller feel on
      hardware was not tested.
    - Benchmarking harness commands (`GFX-03`): added `benchmarkViewSweep
      <degrees> <durationMs> | stop`, `g_autoExecAfterMapLoad`,
      `g_autoExecAfterMapLoadDelayMs` and optional pitch/roll arguments on
      `setviewpos` in `gamesys/SysCmds.cpp` in both game trees. Verified
      `benchmarkViewSweep 180 900` logging `benchmarkViewSweep: complete, 180.0
      degrees over ... ms` on both OpenGL and Vulkan, and CVar registration in
      `openD3-ded_x64.exe +set fs_game d3xp` with zero warnings.
  - Shipped two new Doom 3 retained documents (19 generated documents total,
    inspected visually in 1280x720 captures on both OpenGL and Vulkan):
    - Live Doom 3 subtitles overlay (`guis/hud/subtitles.rui`, `GAME-09`):
      generated by `tools/ui/doom3_menu_subtitles.py` in Doom 3's chamfered
      slate/cyan style, loaded by `Session.cpp` when `ui_retained 1`, driven
      each frame from `soundSystem->GetSoundWorldFromId(SOUNDWORLD_GAME)->GetSubtitles()`,
      `ShowSubtitle()` and the `testSubtitle` preview command, respecting
      `ui_subtitles`, `ui_subtitleScale`, `ui_subtitleBackground`,
      `ui_subtitleSpeakers` and `ui_subtitleUntranscribed` (all five exposed on
      a new `GAME OPTIONS -> SUBTITLES` tab). Verified live over
      `game/alphalabs1` on both OpenGL and Vulkan.
    - Doom 3 retained Demo Library (`guis/menu/demos.rui`, `MENU-07`):
      generated by `tools/ui/doom3_menu_demos.py`, opened from `title.rui`'s
      expanded 4-item `MULTIPLAYER` sub-list (`DEMOS`) or the `demoMenu`
      command, wired to `PublishRetainedDemosPage` / `HandleRetainedDemosRequest`,
      with five filter chips (`All`, `Multi-view`, `Render`, `Legacy`,
      `Incomplete`), Doom 3 map levelshots, `PLAY`/`REFRESH`/`DELETE`/`Open
      Folder` (`demos.canOpenFolder`, re-enabled in `user_storage_phase2.py`),
      and a bottom-notched `BACK` bar. Verified live on both OpenGL and Vulkan
      after recording a real `r3_alphalabs1.demo` in `game/alphalabs1`
      (displaying Alpha Labs Sector 1's `guis/assets/splash/alphalabs1`
      levelshot, `CAMPAIGN DEMO`, `PLAYABLE`, and `DOOM 3 / LEVELS: 1`).
    - Added `Late Look` (`in_presentationView`) to `CONTROLS -> MOUSE` and
      `Aim Assist` (`in_aimAssist`: Off/Low/Standard/High) to `CONTROLS ->
      CONTROLLER`.
  - Light-grid bake readback (`GFX-06`): ran `bakeLightGrids force limit8
    bounce1 size32 samples32 grid ( 256 256 256 )` on `game/mp/d3dm1` under
    Vulkan (77 valid probes across 28 areas, 8.68 s); wrote
    `maps/game/mp/d3dm1.lightgridpack` (84 chunks, 0.10 MB) and completed with
    zero `"another copy comes first"` warning thanks to `CreateOSPath`'s
    `looseDirectoryExists` cache invalidation.
  - Native and Python suites: 236/236 native tests in `builddir-tests` OK, all
    400 Python checks in `opend3_validate.py checks` passing, and all 4 runtime
    checks in `opend3_validate.py runtime` passing.
  - Not covered in this pass: physical controller testing of aim assist and
    haptics, interactive `demosPlay` playback controls overlay, community Doom 3
    caption packs, full Doom 3 `performance_suite.py` scenarios/budgets, and
    Resurrection of Evil gameplay maps.
- **2026-12-14, Round 4 parity pass (Retained Doom 3 Console, Stamped Cross-Build
  Savegames, High-FPS Presentation Interpolation, Pause Playtime Feed, Server
  Ban List, and `QA-04` polish):**
  - Retained Doom 3 pull-down console (`guis/console.rui`, `MENU-08`, 20th
    generated Doom 3 retained document): created `tools/ui/doom3_menu_console.py`
    generating `content/baseod3/pak0/guis/console.rui` following upstream
    openQ4's retained console structure (keeping
    `src/framework/ConsolePresentation.h` unchanged: 44-row `16 dp` scrollable
    log, `30 dp` header band with `CONSOLE` title and version, slim
    hover-expanding scrollbars, unread-lines chip, `32 dp` chamfered edit trough
    with trailing on-screen keyboard toggle, docked 8-row autocomplete card with
    flex metadata footer, and 4-row top-leading notify stack) in Doom 3's visual
    identity (`docs/dev/ui-visual-design.md` sections 4, 5 and 6): obsidian-slate
    glass body with subtle `plate.sheen`, `45°` bottom-left chamfer, Doom 3
    glowing `plate.outline` (`#99CCFF`) hairline rail + `console.rule`
    (`#00FFFF`) inner accent + `chrome.glow` falloff, modern CLI monospace
    `mono` (`content/baseod3/pak0/fonts/mono.ttf`, static decomposed `Roboto Mono`
    under SIL OFL 1.1 with `LICENSES/RobotoMono-OFL.txt`, registered in
    `src/ui/RetainedUI.cpp` and verified by `ttf_font_integrity.py` across all 6
    faces), `english`/`bank` header typography, cyan `]` prompt, cyan
    insert/overstrike caret, `well.select` (`#4C8580`) selection bands, `#00FFFF`
    match highlights, `#99CCCC` default values, and `#FFBF66` (`text.data`)
    modified values. Tuned `Con_RetainedColour` (`C_COLOR_CONSOLE` = `0x00FFFF`)
    under `OPEND3`, fixed `idConsoleLocal::Print` to terminate colour escapes in
    `printHistory` with `S_COLOR_DEFAULT` so `RebuildBufferFromHistory()` never
    bleeds `^1` warning red across subsequent lines on rewrap, measured the
    actual `countBuf` width before computing `maxMetaChars` alongside a flex
    `text-overflow: ellipsis` footer so helper descriptions never scissor at the
    right edge, adapted `tools/tests/console_presentation_contract.py` to Doom
    3's `doom3_menu_console` and `doom3_menu_keyboard` generators, and promoted
    it to passing in `opend3_validate.py` (`401` checks, `16` pending). Verified
    live on both OpenGL and Vulkan at 1280x720 over the main menu and
    `game/alphalabs1` with autocomplete popups, helper footer, cursor, and
    notify lines.
  - Stamped, versioned, checksummed cross-build savegames (`GAME-02`, open item
    2): implemented clean original GPLv3 stamped v5 headers (`OQ4S`,
    `OPEND3_SAVEGAME_PORTABLE_VERSION` = 5, `BUILD_NUMBER`, source hash/count,
    host wire ABI) and 5-int trailing footers (`OQ4F`, version 1, exact byte
    offset, object count, sync count) in `SaveGame.h` / `SaveGame.cpp` across
    both `src/game/` and `src/d3xp/`, retaining legacy unstamped `BUILD_NUMBER`
    restore fallback and strengthening `tools/tests/savegame_v3_contract.py`.
    Verified live on `game/alphalabs1` on both OpenGL and Vulkan: inspected the
    binary `OQ4S` / `OQ4F` / `OQ4I` layout (2494 objects/syncs, `windows-msvcabi-x64-le-raw1`),
    loaded `r4_stamped.save` directly, patched a clone's `payloadBuild` to
    `BUILD_NUMBER - 5` with recomputed CRC-32 (`r4_crossbuild.save`) and
    verified clean cross-build restore, and flipped one payload byte
    (`r4_corrupt.save`) and verified refusal before map teardown
    (`failed its integrity check`).
  - High-framerate presentation interpolation (`GAME-01`): wired
    `opend3::PresentationClock` in `src/framework/Session.cpp` right before
    `game->Draw()` to publish fractional sub-tick `com_presentationAlpha`
    (`0..1`, frozen on menus/demos/`g_stopTime`), added archived `g_interpolate`
    (default `1`, allowlisted in `UserInterfaceRetained.cpp`, exposed as
    `Frame Interpolation` `#str_235161` on `GAME OPTIONS -> GAMEPLAY`), and
    interpolated camera origin/axis (`idVec3::Lerp` + `idQuat::Slerp`), view
    weapon, and moving active world entities (using a stack-local
    `renderEntity_t` copy with `< 128`-unit teleport guard so authoritative
    simulation/save/demo/MP state is never mutated) in `Entity.h/.cpp`,
    `Player.h/.cpp`, `Game_local.cpp`, and `PlayerView.cpp` across both
    `src/game/` and `src/d3xp/`. Verified live at `com_maxfps 144` with Late
    Look on `game/alphalabs1` on both OpenGL (`com_presentationAlpha=0.75366`)
    and Vulkan (`com_presentationAlpha=0.7452`) with zero errors.
  - Retained screen feed (`GAME-04`) and persistent server ban list (`GAME-08`):
    tracked active single-player `missionPlayMsec` / `totalPlayBaseSeconds` in
    both game trees (persisted via `persistentPlayerInfo[0]`, published to
    read-only `g_missionPlaySeconds` / `g_totalPlaySeconds`) and wired
    `Doom3GameCompat.h::Doom3Game_HandleMainMenuCommands` for
    `"retainedPauseState"` and `"retainedLevelImages"`. Implemented a persistent
    `bans.cfg` server ban list (`addBan`, `removeBan`, `listBans`) in
    `Session.cpp` feeding `Doom3Game_PopulateBanList` and
    `Doom3Game_RemoveGuidFromBanList`. Verified live on OpenGL, Vulkan, and
    `openD3-ded_x64.exe +set fs_game d3xp` (0 warnings).
  - `QA-04` warning cleanup: replaced remaining Quake 4
    `gfx/guis/loadscreens/generic` fallbacks in `Session.cpp`,
    `Session_menu.cpp`, `FileSystem.cpp` and `Common.cpp` with
    `guis/assets/blankLevelShot` under `OPEND3`, updated `Session_SkillName()`
    under `OPEND3` to use Doom 3's skill keys (`#str_04089`–`#str_04095`),
    eliminating `#str_200015` pause warnings, and fixed a stale `"Prey"` comment
    in `SaveGameReleases.h`.
  - Native, Python and runtime suites: 236/236 native tests in `builddir-tests`
    OK (including `opend3-ui-document-files` across all 20 generated `.rui`
    documents), all 401 Python checks in `opend3_validate.py checks` passing,
    and all 4 runtime checks in `opend3_validate.py runtime` passing (all 7
    `controller_runtime.py` scenarios passing with zero `#str_200015` warnings).
  - Not covered in this pass: skeletal joint interpolation (entities interpolate
    root origin/axis), remote security-camera subview interpolation, live
    two-client ban-enforcement testing, interactive pause-menu playtime visual
    layout inspection, and Resurrection of Evil campaign maps.
- **2026-12-14, Shipped Doom 3 normal-map DDS gating (`image_useNormalCompression`):**
  - Root cause: Doom 3's retail `base/pak001.pk4` ships precompressed `RXGB` and
    `DXT1` normal maps alongside full uncompressed `.tga` sources (`pak004.pk4`,
    `pak002.pk4`), which retail Doom 3 skips whenever `image_useNormalCompression`
    is `0` (High and Ultra). Loading the shipped `RXGB` `addnormals(...)` cache
    for `textures/base_door/jumbodoor` produced visible 4x4 block stepping along
    the angled door bevels in `game/alphalabs1` under Doom 3's specular ramp.
  - Fix (marked `OPEND3`): added `R_ResolvePreferredDDSImageSourceForUsage()` in
    `src/imagetools/Image_files.cpp` (with `bumpUsage` tracked on
    `idImageFileTape::resolve_t` in `src/imagetools/ImageTools.h`) so shipped
    (`FS_FILE_ORIGIN_SHIPPED`) DXT1/DXT5/RXGB normal maps are skipped when
    `usage == TD_BUMP` and `image_useNormalCompression == 0`, while leaving
    user-added `dds/` packs (`FS_FILE_ORIGIN_ADDED`) and BC7 packs eligible;
    propagated `TD_BUMP` into recursive `heightmap`, `addnormals`, and
    `smoothnormals` calls in `src/imagetools/Image_program.cpp` and
    `R_LoadImageInternal` so nested `*_local` inputs also skip shipped DXT
    caches; extended `R_RetailProgramInputReplaced` to honour loose/mod input
    overrides against shipped `dds/` program caches; routed `PredictDirectDDSPayload`,
    `ActuallyLoadImage`, and `Reload` in `src/renderer/Image_load.cpp` through
    the usage-aware resolver; and recorded `useNormalCompression` in
    `idImage::reductionKey_t` (`src/renderer/Image.h`, `Image_load.cpp`) so live
    `image_useNormalCompression` changes reload bump maps cleanly.
  - Verified live on `game/alphalabs1` (1280x720 windowed, `ui_retained 1`,
    `image_usePrecompressedTextures 1`, `image_useNormalCompression 0`) on both
    OpenGL and Vulkan: `addnormals(...jumbodoor_local...)` and
    `jumbodoorguts_local` load as uncompressed `RGBA8` while `jumbodoor_d` and
    `jumbodoor_s` stay `DXT1`, angled door bevels render cleanly without block
    stepping on both backends (with `r_useShadowMap 1` and `0`) and zero
    renderer/image warnings; live `image_useNormalCompression 0 -> 2 -> 0`
    toggle reloads bump maps between `RGBA8` and `DXT5`; warm-cache reload writes
    zero `.bimage` files; and a synthetic user-added `dds/` pack
    (`FS_FILE_ORIGIN_ADDED`) still loads compressed `DXT5` bump textures while
    shipped `pak001.pk4` normal maps remain skipped.
  - Automated checks: added `test_doom3_shipped_normal_maps_follow_normal_compression()`
    to `tools/tests/renderer_picmip_policy.py` (pass), `suite_inventory.py`
    (pass), 236/236 native tests in `builddir-tests` OK, and all renderer, image,
    filesystem and preset checks passing in `opend3_validate.py checks` (394/401
    passing in a dirty concurrent tree; the 7 unrelated `ui_*` /
    `native_input_driver.py` failures were concurrent working-tree drift and
    20-way `clang++` compile timeouts).

- Reworked Single Player menu tree and Doom 3 Chapters page (2026-12-14):
  - Replaced the title screen's direct `NEW GAME` nav button with `SINGLE PLAYER`
    (`#str_42000`), opening a Doom 3 UAC sub-list (`CONTINUE` when a save exists
    via `menu_continue`, `NEW GAME` unfolding the bridged `LEVEL OF DIFFICULTY`
    flyout beside it, and `CHAPTERS` opening `guis/menu/chapters.rui`).
  - Added `tools/ui/doom3_menu_chapters.py` generating `content/baseod3/pak0/guis/menu/chapters.rui`
    in Doom 3's slate/cyan page plate language: all 27 Doom 3 campaign levels in
    campaign order under `LEVEL` and `STATUS` (`Autosave` / `Fresh start` /
    `Locked`), unlock progress counter (`chapter.progress`), levelshot preview,
    chamfered details card, fresh-start `DIFFICULTY` stepper (respecting
    `g_nightmare`, disabled when a chapter loads from its start autosave),
    `START CHAPTER` and bottom-notched `BACK` bar returning to the title with
    `SINGLE PLAYER` open on `CHAPTERS` (`returnFromChapters`).
  - Wired `RetainedChaptersPage()`, `ReturnRetainedChapters()`, `campaignChapters`
    handoff, `campaignChaptersBack` 250 ms `pageLeave`, prefetch/warm tables,
    `chapter.saved`/`chapter.progress` state, and `RetainedPauseShot` levelshot
    priority (`FindMapScreenshot` before retail `guis/assets/splash/`, with
    `mars_city1` falling back to Mars City's levelshot before `blankLevelShot`)
    in `src/framework/Session_local.h`, `Session.cpp` and `Session_menu.cpp`.
  - Verified live windowed on OpenGL (`ui_retained 1`, `r_fullscreen 0`) at
    1280x720, 1024x768 (4:3) and 720x1280 (portrait) across both a fresh profile
    (2-row `SINGLE PLAYER`, cascading `LEVEL OF DIFFICULTY`, `CHAPTERS` `1 / 27`
    with Mars City levelshot and `MARINE` -> `VETERAN` stepper, Back restoring
    `SINGLE PLAYER` on `CHAPTERS`) and a progressed profile (`ui_chaptersDoom3
    1023`, `g_nightmare 1`): starting `05 Alpha Labs Sector 1` from `CHAPTERS`
    loaded `game/alphalabs1` into play and wrote `Autosave game/alphalabs1`;
    reopening the title presented the 3-row `SINGLE PLAYER` list (`CONTINUE`,
    `NEW GAME`, `CHAPTERS`), unlocked `NIGHTMARE`, and distinguished cyan
    `Autosave` rows (difficulty disabled) from `Fresh start` rows (`09 EnPro
    Plant`, difficulty enabled). Not verified: Vulkan, Resurrection of Evil,
    controller/touch input, or non-English languages.
  - Automated checks: `build_doom3_menus.py --check`, `campaign_chapters.py`
    (extended to pin `chapters.rui`, `title.rui` SP tree and session wiring),
    and `suite_inventory.py` pass.

- Optimization, correctness, UI and test-promotion round (2026-12-15), on the
  staged Windows x64 `debugoptimized` build at 1280x720 windowed
  (`r_fullscreen 0`, `ui_retained 1`) against the Steam Doom 3 install:
  - **Game & RoE parity (`src/game`, `src/d3xp`)**: fixed `FreeModelDef`
    interpolation reset, orthonormal axis interpolation (`ApplyInterpolation`),
    first-person weapon light presentation transforms, `PlayerView` immediate
    post-scene transform restore (`interpolatedEntities`) and MP snapshot
    interpolation, wired live SP/listen-server `Doom3_UpdateControllerAimAssist`
    with cached CVars and `activeEntities`/clients pruning, aligned
    `ClientPredictionThink` `isNewFrame`, throttled sub-tick `DrawHUD()`, fixed
    `d3xp` SP playtime (`USERCMD_MSEC`), `TestHugeTranslation` `ENTITYNUM_WORLD`,
    `Clip::Contents` mask propagation, `SaveGame::CreateObjects` bounds check,
    `d3xp` `FastEventQueue` material serialization, `d3xp` `MP_HUD_RANKS`
    loop, and world-weapon `noSelfShadow = true` in both trees.
  - **Engine, renderer, sound & filesystem**: fixed `DeclPDA` default
    definitions (eliminating `Couldn't load image: } : }#__0200`), enforced
    `OpenD3_IsGuidBanned` before `ServerAllowClient` in `AsyncServer.cpp`,
    fixed `StartPlayingRenderDemo` fallback loading GUI (eliminating
    `guis/loading/generic.gui` warnings), registered read-only `s_driver`
    placeholder on non-Linux under `OPEND3`, deferred controller `_impulse19`
    PDA toggle until unconsumed release (`KeyInput.cpp`, `UsercmdGen.cpp`),
    mirrored `OPEND3` Vulkan adaptive scratch point-cube growth in
    `vk_ShadowMap.cpp`, pre-filled invariant particle quad indices and replaced
    unbounded `_alloca16` in `Model_prt.cpp`/`tr_deform.cpp`/`Model_md5.cpp`/
    `ModelDecal.cpp`, skipped unused light/view distance `sqrtf` via
    `idMaterial::UsesDistance()`, added `guis/assets/` implicit `nopicmip`,
    buffered `tr_font.cpp` `.dat` reads and parallelized `tr_fontTTF.cpp` glyph
    blocks, wired pak-member content stamps for `reloadModels` and `reloadGuis`,
    hardened `FileSystem.cpp` locking and atomics, and gated remaining Quake 4
    and Prey fallbacks across `DeclEntityDef.cpp`, `Image_load.cpp`,
    `AL_SoundSample.cpp`, `RetainedHud.cpp`, `UserInterfaceRetained.cpp`,
    `Session_menu.cpp`, `NumberControlView.cpp`, and `LevelEditorViews.cpp`.
  - **Retained UI, startup VRAM & localization**: implemented zero-copy
    `Node::Paths()` symbol sharing, generator-side timeline deduplication,
    automatic symbol interning, and compact JSON across all 21 `.rui` documents
    (total `.rui` size reduced from 15.43 MB to 7.91 MB, -48.7%;
    `initialization.rui` down to 301 KB with 12 timelines); redesigned
    `initialization.rui`'s stray hexagons in `tools/ui/doom3_menu_init.py`
    into a restrained, well-spaced diagonal stream of translucent anti-aliased
    hex glass plates plus three subtle Mars terminator facets (replacing 85
    overlapping multi-smeared wireframe prisms and horizontal streaks), grouped
    blinking cells into 5 core + 2 offscreen flank groups, merged core backdrop
    clouds/gaps/strips into one draw call, replaced the stroked honeycomb with
    disjoint filled hollow-hex lattice strips (with portrait-only caps), and
    added retained-vector viewport/scissor culling (`VectorElement.cpp`),
    shared indexed vertices for non-AA solid fills, and an exact polar radial
    disc mesh (`Vector.cpp`), cutting live Vulkan startup submission from
    564k–607k vertices/frame (~38.85 MiB) to 105.6k–106.3k vertices/frame at
    1280×720 (-82.5%, 68–77 draws, 5–8 layers) and 177.9k–178.6k at 2560×1440
    with zero `frame vertex ring overflow` auto-grows and zero validation
    errors (also verified visually on OpenGL 16:9, 21:9, and 9:16 portrait);
    added the UAC Mission Status & Playtime telemetry card on `pause.rui`
    (verified on OpenGL and Vulkan); fixed `demos.rui` bridge clearance,
    `createserver.rui` scrollbar gutter, `joingame.rui` status/notice strip and
    active sort bar, `presetcheck.rui` modal prompt placement and
    `#str_232020`/`#str_232021` printf format mismatch across all 12 language
    tables, `system.rui` `Enhanced` (`#str_232028`) step and window-mode
    predicate, and synchronized all 12 `*_opend3.lang` tables to 2,017
    identical keys (0 missing, 0 extra).
  - **Live & automated verification**: 404/404 `checks` profile checks pass
    (400/404 on the full parallel run plus the 4 fixed contract checks
    `release_tooling_safety.py`, `pure_expanded_loadscreen_contract.py`,
    `untrusted_file_bounds.py`, and `renderer_picmip_policy.py` verified
    immediately after), 236/236 Meson native tests pass
    (`builddir-tests`, including zero-copy symbol sharing in
    `RetainedUiTest.cpp`); `runtime` profile passes 4/4 (`windows_dedicated_server_smoke`,
    `controller_runtime` all 7 scenarios, `audio_asset_inventory`,
    `audio_dialogue_coverage`); live windowed OpenGL and Vulkan runs across
    `alphalabs1`, `mars_city1`, `hell1`, and the refined menu screens produced
    zero engine errors, zero Vulkan validation layer errors (`r_vkValidation 1`),
    zero vertex-ring overflows, and zero `}` image / `s_driver` /
    `guis/loading/generic.gui` warnings; live Xbox virtual controller `View+A`
    executed Quick Save without opening the PDA; dedicated server `+set fs_game d3xp`
    loaded `game-d3xp_x64.dll` and executed `addBan`/`listBans`/`removeBan`
    cleanly; promoted `performance_cvar_defaults.py` (959 CVars),
    `renderer_budget_contract.py` (16 Doom 3 per-map budgets), and
    `renderer_vulkan_shadow_compatibility.py` into `checks` (`suite_inventory.py`:
    408 checks, 11 pending).
- Reworked startup splash artwork and fiery red sweeping scroller (2026-12-15),
  on the staged Windows x64 client (`openD3-client_x64.exe`, `+set r_fullscreen 0
  +set ui_retained 1 +quit`):
  - Replaced `assets/splash/doom3_splash.bmp` with a 512×384 24-bit BMP
    (589,878 bytes, matching `POSIX_SPLASH_WIDTH`/`POSIX_SPLASH_HEIGHT` and
    `SYS_SPLASH_FRAME_REF_WIDTH`/`SYS_SPLASH_FRAME_REF_HEIGHT` 1:1) featuring
    the official beveled `DOOM³` wordmark over the fiery demonic pentagram seal
    against a dark obsidian and crimson smoke ground.
  - Replaced the inherited Quake 4 three-tab activity bar in
    `src/sys/sys_splash_frame.h`, `src/sys/win32/win_syscon.cpp`,
    `src/sys/posix/posix_syscon.cpp`, and `src/sys/sys_public.h` with a
    shared ~60 Hz dynamic-length fiery red sweeping scroller along the bottom
    strip (scorched-iron UAC conduit channel with ribs, furnace nodes,
    incommensurate chasing crimson filament, trailing hot embers, upward heat
    bloom, and warm ember-ash `ENGINE_VERSION` label), composited via a
    dedicated Win32 DIB worker thread and an SDL3 streaming RGBA texture on
    POSIX/macOS.
  - Verified live by capturing 9 sequential 512×384 frames from the running
    `openD3 Splash` window across a full sweep with zero log warnings/errors
    (`exit=0`) and passing `macos_sdl3_backend_guard.py`,
    `system_console_presentation.py`, `sdl3_multidisplay_windowing.py`,
    `linux_dedicated_stock_map_smoke_contract.py`, `macos_metal_bridge.py`, and
    `suite_inventory.py`.

## Open items

Listed roughly by how much they block a player. The [roadmap](roadmap.md)
plans the work that closes them, with the gaps against upstream, in order
and with what counts as done.

1. **Resurrection of Evil is unverified.** The expansion mounts and its
   module initialises, but no map of its own has been loaded: the machine this
   was done on has no complete RoE data, and with the patch pack alone the
   expansion's main menu fails to parse. (Its module has run a Doom 3 map
   only with a stand-in player definition; see the weapon wheel under
   "Verified".) That needs repeating with a full install before
   deciding whether it is a GUI parser gap. The renderer carries
   `renderEntity_t::xrayIndex` only so the game compiles (no rendering effect),
   while `idSoundWorldLocal::SetSlowmo(bool)` now resets `slowmoSpeed = 1.0f`
   when deactivated (untested on RoE maps). The expansion seats 16 players like
   the base game, but its own `guis/scoreboard.gui` and
   `guis/ctfscoreboard.gui`, which its packs put ahead of `baseod3`, were
   made for its 8 and may not show them all; no RoE board has been looked at.
2. **Savegames are now stamped, versioned and cross-build compatible (2026-12-14,
   `GAME-02`).** Both `src/game/gamesys/SaveGame.cpp` and
   `src/d3xp/gamesys/SaveGame.cpp` now write clean original GPLv3 stamped v5
   headers (`OQ4S`, `OPEND3_SAVEGAME_PORTABLE_VERSION` = 5, `BUILD_NUMBER`,
   source hash/count, host wire ABI) and 5-int trailing footers (`OQ4F`, version
   1, exact byte offset, object count, sync count) alongside `Session.cpp`'s
   `OQ4I` CRC-32 integrity trailer, while retaining legacy unstamped
   `BUILD_NUMBER` restore fallback. Verified live on `game/alphalabs1` (same
   build, patched cross-build `BUILD_NUMBER - 5`, and single-byte corruption
   refusal before map teardown; see "Verified").

   Still open: cross-platform portable save encoding (`OPEND3_SAVEGAME_GAME_RECORDS_ARE_PORTABLE`
   stays `false` because Doom 3's game records still write native-layout structs
   and bitfields, so saves are cross-build within the same host wire ABI rather
   than cross-OS/architecture). Only the 64-bit casts reached by tested states
   or code audits have been fixed; untested entity classes may still hold more.
3. **Engine features with no stock Doom 3 content.** Kept deliberately,
   because custom content and mods could use them: BSE effects, MD5R models,
   light grids, the retained RmlUi interface, the Arena ladder (it loads only
   when a package ships its campaign file), and the extensions that came with
   the openPREY layer (glow stages, extra material keywords and deforms, GUI
   window types, subtitles, loading music, the libogg/libvorbis decode
   fallback). Many of their comments still describe Quake 4 or Prey content.
   Handling tied to one retail product was removed: the Awakening expansion's
   campaign, content checks and substitutions, the Quake 4 savegame names and
   the Prey data blocks formerly behind `HUMANHEAD`, and the stretching of
   Quake 4's message dimmer and Tourney warm-up bar, which layout patches
   replace. The chapter list and the campaign commands now name Doom 3's maps.
   `PREY_RETAIL_IMAGE_ALIASES` / `PREY_RETAIL_KNOWN_MISSING_IMAGES`
   (`Image_load.cpp`), Prey/Quake 4 menu state flags (`Session_menu.cpp`),
   `ArenaCampaign.cpp` module names and Quake 4 generic levelshot/campaign
   strings were cleaned under `OPEND3` on 2026-12-14, followed on 2026-12-15 by
   `DeclEntityDef.cpp` Prey energy-node compatibility, `Image_load.cpp` Quake 4
   fallbacks, `AL_SoundSample.cpp` `splash_big` fallback, `RetainedHud.cpp` and
   `UserInterfaceRetained.cpp` Quake 4 HUD routes/gameplay documents,
   `Session_menu.cpp` Quake 4 menu prefetches and `ui_hitscanTint`, and
   `NumberControlView.cpp` / `LevelEditorViews.cpp` font names. Still to go
   through: the Quake 4 language-pack listing and macOS launcher Prey wording.
4. **Startup warnings still to clear** (Procedure 1 in `AGENTS.md`): the
   remaining warnings on a stock map load are retail content issues (`guisounds`
   entity typo in retail maps, retail missing/misnamed assets) plus openQ4's
   "Loading non pre-cached … decl" notices for map-script decls loaded on
   demand. Cleared on 2026-12-14 and 2026-12-15: `ChatWindow.cpp`'s missing
   Quake 4 menu images, the `r_showSkel` CVar range mismatch, missing
   `#str_107240` / `#str_104350` and active engine localization keys,
   `#str_200015` pause skill warnings, remaining `gfx/guis/loadscreens/generic`
   fallbacks, `DeclPDA` `Couldn't load image: } : }#__0200` warnings,
   `StartPlayingRenderDemo` `guis/loading/generic.gui` warnings, stock menu
   `Unknown cvar 's_driver'` warnings on Windows/macOS, and Vulkan's startup
   `frame vertex ring overflow` auto-grows (`initialization.rui` vertices
   reduced -82.5% to 105.6k–106.3k/frame at 720p, staying well inside the
   48 MiB initial ring).
5. **The retained interface has twenty-one Doom 3 documents.** The start-up
   screen, the system check, the pull-down console (`guis/console.rui`), the
   on-screen keyboard (`guis/menu/keyboard.rui`),
   the Demo Library (`guis/menu/demos.rui`), the live dialogue subtitles
   overlay (`guis/hud/subtitles.rui`), the title, the single-player pause (with
   live UAC mission status and playtime card), the
   message box, the death screen's choices, the level loading screens'
   furniture, the in-game multiplayer menu, and the Chapters, Load Game, Save Game,
   Controls (bindings + Mouse with Late Look + Controller with Aim Assist),
   Game Options (Gameplay with Frame Interpolation + Files & Storage with
   UserStorage Phase 2 modal + Subtitles), System (Video, Lighting,
   Post-Processing, Experimental, Audio),
   Credits, Game Browser and Create Server pages, with the Mods and Multiplayer
   Settings panels in the title, are built to the
   [visual design specification](ui-visual-design.md) and present with
   `ui_retained 1` ([retained Doom 3 menus](ui/retained-menus.md)), the
   default, which launches and the generated launch configurations now pin
   (2026-11-29). Every other page and the HUD (outside subtitles) have none: the
   pages without a document are the stock ones, reached from the retained home,
   and the HUD is the stock one. openD3 ships no retained HUD artwork or
   Remastered HUD documents, so under `OPEND3` the retained HUD no longer warns
   at every map load that they are missing, nor precaches upstream's HUD images.
6. **Packaging and release tooling is inherited and unadapted.** The tests
   now test openD3 ([Testing openD3](testing.md); see "Verified"), but
   coverage that upstream had on Quake 4 content was retired with its
   scripts rather than rebuilt for Doom 3: renderer qualification and capture
   runs on maps (GFX-02), the PBR laboratory, performance (GFX-03), Linux,
   macOS and Android lanes (PLAT-01 to PLAT-03), and multiplayer, bot and VR
   runtime smokes. 11 scripts are pending, each on a named roadmap item. The
   packager, installer and release verifiers still name Quake 4 and Prey layers
   (`content_pack_release_tests.py` fails on them) and have not been run; of
   the release tooling only the documentation side has
   (`generate_release_docs.py` and `docs_link_integrity.py`).
7. **No CI.** openQ4's GitHub workflows were removed rather than left to fail;
   they need rebuilding for openD3.
8. **Player guides are a first pass.** openQ4's documentation was removed
   because it describes Quake 4. `docs/user/` now holds five guides laid out
   like openQ4's (getting started, release status, client settings, campaigns
   and server setup). They state only what "Verified" covers and must follow
   it when it changes. openQ4's display, input, gameplay and rendering guides
   have no openD3 counterpart, because none of those features has been checked
   with Doom 3. The README has no screenshots yet. The rest of the
   documentation follows openQ4's layout: `BUILDING.md` and `TECHNICAL.md`
   take its sections, `docs/dev/` has the [source layout](source-layout.md)
   and [unreleased release notes](releases/unreleased.md), and
   `assets/release/README.html` (the package home page) and
   `assets/docs/README.html` (the project overview) are drawn in Doom 3's
   front-end menu style with openD3's TrueType faces, as is the generated
   documentation site.
9. **The light-grid bake readback warning is resolved (2026-12-14).**
   `idFileSystemLocal::CreateOSPath` now invalidates the `looseDirectoryExists`
   cache when creating directories for newly written outputs, so
   `LightGrid_BakeLoadsNextTime` reads back a freshly baked `.lightgridpack`
   without reporting `"another copy comes first"` (verified on `game/mp/d3dm1`
   under Vulkan; see "Verified").
10. **Shadow-map follow-ups.**
    - The performance presets are openQ4's but for one `OPEND3` value
      (2026-11-22): **Enhanced** (the one startup picked on the test machine)
      shadow-maps point lights too, where upstream leaves them on stencil
      shadows. Every tier that turns shadow maps on now maps every light.
      Upstream budgeted Enhanced for 144 Hz on Quake 4 content with point
      lights on stencil, and their cube maps were its largest cost; Enhanced
      has not been re-timed on Doom 3 since.
    - Subviews (mirrors, security monitors) render shadow maps like the main
      view under `OPEND3` (`r_shadowMapSubviewPolicy 0`, moved from the old
      default 1 once per profile). Upstream's policy 1 may draw stencil volumes
      in a subview on a cache miss; on `delta2a`'s bathroom mirror, with the
      flashlight on, it did not (the subview shares the main view's elided
      volumes, which forces a map), so the change is a safeguard rather than
      a fix for a seen fallback.
    - Stencil fallbacks that remain: a light whose map fails to render or
      sample (render, mask or resource failure, a full atlas, a Vulkan cube
      pool that video memory cannot grow) and receivers the map pass cannot
      shade keep stencil shadows rather than none, and
      `r_shadowMapPointLights 0`, `r_shadowMapSubviewPolicy 1`/`2` and
      `r_shadowMapMaxUpdatesPerView` above 0 still choose stencil when set by
      hand. Such a light, whose volumes were left out because a map was
      expected, draws unshadowed for the frame it fails.
    - Vulkan's scratch cube pool can now grow past `r_shadowMapPointCacheMegs`
      while the device-local heap stays under 80% of its budget, up to 512
      cubes (512 faces: about 6 MiB each). Unused cubes go back after five
      seconds. Tour views that saw most of a map, some of them from outside
      it, held 220 to 310 cubes.
      Not measured: the frame time of such views, and behaviour on a card
      with less video memory than the test machine's 8 GB.
    - Upstream's startup system check, which offers the detected preset when
      the preset table changes, runs with Doom 3 screens of openD3's own
      (see "Verified"). Not checked: Vulkan, a controller, a language
      other than English, and pointer or keyboard input on either screen
      (the answers were given through `performancePresetCheck` and the
      retained Back event).
    - Stale profiles keep old values: a config written before these defaults
      changed still holds `g_showPlayerShadow 0` and `r_correctspecular 1`,
      `r_normalizebumpmap 1`. There is no config migration.
    - On OpenGL, setting `r_correctspecular 1` or `r_normalizebumpmap 1`
      changes only the GLSL and Vulkan paths: the ARB program cannot follow
      them, so mapped and stencil pictures differ again.
    - OpenGL and Vulkan `hell1` starting view now match under shadow maps
      (measured mean abs diff 0.0398 across 1280x720, 36 pixels > 8 diff) and
      stencil shadows; full 27-map Vulkan contact-sheet sweep remains open.
    - Not covered: Resurrection of Evil, moving lights compared against
      stencil (they have only been seen rendering, with time running),
      cascaded shadow maps (`r_shadowMapCSM`).
11. **A minimized Vulkan window draws nothing.** Since the `85c34e0c5`
    sync a level loaded with the window minimized loads its images, but no
    frame is opened until the window is restored, so a screenshot or the
    PDA objective picture taken meanwhile fails; the pre-sync build drew
    and captured. Upstream's HDR output asks for a new swapchain at every
    display-state change and a zero extent cannot have one.
12. **The master server address is Quake 4's.** `IDNET_HOST`
    (`src/framework/licensee.h`) is `q4master.idsoftware.com`, as upstream
    has it. That server answers: an internet server started from the menu
    on 2026-11-14 sent it a heartbeat and answered its info request. Which
    master openD3 should announce to and browse is undecided.
13. **Gaps left by the comparison with upstream** (2026-11-29, against
    `6247f644c`, read from the code; the fixes it led to are under
    "Verified").
    - Merged since, by the `dd7c826e5` sync (roadmap SYNC-01): openQ4-ios's
      fixes for every platform, server lists from every configured master,
      the save-layout rule for trees without git history, and the
      settings allow-list for upstream's Experimental tab (SSR, SSGI,
      froxel volumetrics, dynamic resolution, GPU skinning, ray tracing,
      MD5 refinement) — now exposed on `SYSTEM -> EXPERIMENTAL` (2026-12-14).
    - Inert without game support, beyond gate D9: VR hands, weapon and body.
      `Doom3Game_InCinematic()` (`g_inCinematicState`), controller aim assist
      (`in_aimAssist*`), Late Look (`in_presentationView`), high-FPS
      presentation interpolation (`g_interpolate` + `com_presentationAlpha`),
      stamped cross-build savegames (`OQ4S`/`OQ4F`), SP pause playtime &
      levelshot feed (`GAME-04`), persistent `bans.cfg` server ban list
      (`GAME-08`), live subtitles (`guis/hud/subtitles.rui`), the retained Demo
      Library (`guis/menu/demos.rui`), and the retained Doom 3 pull-down
      console (`guis/console.rui`) are now wired across engine and both Doom 3
      game trees (2026-12-14).
    - Settings with no menu: VR, touch and video capture still have no Doom 3
      menu rows (SYSTEM, GAME OPTIONS and CONTROLS now expose renderer, display,
      shadow/lighting, post-processing, HDR, stereo 3D, experimental previews,
      audio mix, FOV/comfort, Files & Storage, Subtitles, mouse with Late Look,
      and controller with Aim Assist; 2026-12-14).
    - Demos: there are no network or multi-view demo commands (gate D9), and
      no dedicated playback-controls overlay in `baseod3`; the retained Demo
      Library (`guis/menu/demos.rui`, opened from `MULTIPLAYER -> DEMOS` or
      `demoMenu`) now browses, filters, plays and deletes recorded Doom 3 demos
      (2026-12-14). The retail render demos play (see "Verified"). `timeDemoQuit`
      of a render demo that stops at its first frame, as the retail demo1 did
      before the Doom 3 reader, leaves the run waiting, as upstream's does.
      (The `guis/loading/generic.gui` and `}` image warnings were fixed on
      2026-12-15 in `Session.cpp` and `DeclPDA.cpp`.)
    - `r_renderApi best` means OpenGL on desktop, where upstream means
      Vulkan; the reason given is Prey's ARB interaction stages and a plan
      document that does not exist. Which default openD3 wants is undecided.
    - Closed smaller items: the fallback screen draws `initialization.rui`
      (2026-11-29), and `reloadModels` / `reloadGuis` now compare pak-member
      content stamps via `ReadFileContentStamp` (2026-12-15).
14. **Controllers past the button layouts** (2026-11-29; closed 2026-12-15).
    - Quake 4's `buymenu` and `_voicechat` context actions were removed under
      `OPEND3` in `KeyInput.cpp` (2026-12-14, MENU-09).
    - On 2026-12-15, `KeyInput.cpp` and `UsercmdGen.cpp` (`OPEND3`) deferred
      controller `_impulse19` (PDA toggle) on press until release when no
      campaign context action (`View+A` quick save, `View+X` quick load) was
      consumed while held. Verified live on `game/alphalabs1` (View+South saves
      without opening the PDA) and via `controller_runtime.py`,
      `key_bind_presentation.py`, and `ui_retained_input.py`.

15. **Defects the test pass found** (2026-11-29, QA-02; all closed 2026-12-14).
    All four original test-pass defects are now fixed and promoted to passing in
    `checks` ([Testing openD3](testing.md)):
    - `PackageStorage.java` no longer requires unshipped `pak1.pk4`, and
      `openD3Activity.java` implements `headsetBuild()` / `isHeadsetBuild()`
      for Quest headset builds (`android_build.py` passes 17/17).
    - `ServerScan.cpp` (`OPEND3`) filters and labels Doom 3's five game types
      (`Deathmatch`, `Tourney`, `Team DM`, `Last Man`, `CTF`) with localized
      strings across all 12 tables and maps `si_captureLimit` / `si_fragLimit`
      (`server_browser_contract.py` passes).
    - `R_MaterialConstantRegistersSelfTest` in `Material.cpp` matches
      `ParseTerm`'s varying registers (`material_constant_registers_contract.py`
      and live `rendererPBRMaterialSelfTest` pass).
    - `gles_Backend.cpp` provides the `R_ARBProgramUsesInteractionInputs` and
      `R_LoadARBProgramsForStartup` stubs (`renderer_gles_symbol_closure.py`
      passes).
    - Fixed in the same pass: the uncompiled GLEW mirror
      (`src/external/glew/glew.c`) kept upstream's loader names, the Turkish
      and Ukrainian string tables lacked ten strings the `d8aacfccc` merge
      added to the others, and a Russian string carried a semicolon (a
      choice-list separator) the English has not.
    - Fixed by the `dd7c826e5` sync: the shadow-map shaders that the
      `d8aacfccc` sync did not bring into `content/baseod3/pak0/glprogs`
      (`dof.fs` and `dof.vs` were missing, and `shadow_point_interaction.fs`
      did not declare the `uShadowSunPenumbra` uniform the engine sets).
      `renderer_vulkan_shadow_compatibility.py` was adapted to openD3 and
      promoted to passing in `checks` on 2026-12-15.

## Naming

The project name is openD3 everywhere, in what users see and in the source:
binaries, window titles, config and log names, environment variables and
macros (`OPEND3_*`), functions (`openD3_*`), generated headers, Meson
variables, content file names (`*_opend3`) and the dependency patches. The
runtime directory is `baseod3`. The only places upstream's name appears are
prose about the upstream project, its repository URLs and the
`openq4-upstream` remote.

`tools/build/rebrand_upstream.py` performs the rename. It
maps `openQ4`/`OpenQ4` to `openD3`, `OPENQ4` to `OPEND3`, `openq4` to `opend3`
and `baseoq4` to `baseod3`, in file contents and in paths, and reports
collisions with `--check`. It also rewrites prose that is about the upstream
project ("built on the openQ4 engine") outside its list of skipped files: in
`assets/`, `docs/` and `tools/assets/` it did so on the `7c74cd712` sync.
After running it, keep its changes only in the files the merge brought in and
restore the rest.

## Syncing with upstream

Because openD3 renames upstream's identifiers, a plain merge conflicts on
every line upstream touched that carries its name. Merge in upstream's naming
instead:

```
git fetch openq4-upstream
git switch -c sync/upstream
git merge openq4-upstream/main        # resolve as described below
python tools/build/rebrand_upstream.py --check
python tools/build/rebrand_upstream.py
```

Expect conflicts wherever both sides changed a renamed line; taking upstream's
text for such a line and letting the script rename it afterwards is usually
right. Delete the extracted dependency folders under `subprojects/` and
reconfigure if the dependency patches changed.

Keep openD3's side for `src/game`, `src/d3xp`, `content/baseod3`, the openD3
identity and the `OPEND3` sites. Never take `src/mpgame`, upstream's `src/game`
or `content/baseoq4`. Where new upstream engine code calls a Quake 4-only
`idGame` method, adapt it to Doom 3's API or gate it as D9. Regenerate the
Vulkan SPIR-V headers if both sides touched the shader sources, then rebuild
and repeat the checks under "Verified".

Upstream also lands Quake 4 game features in engine files: the session, the
file system, the user-command buttons, the retained adapter and the engine
string tables. On the `f3b2f9583` sync these were The Awakening as a mod base
(`7926e2a42`), the multiplayer buy card (`eb6b5d399`), the Classic ruleset and
its grappling-hook button (`2a36515de`, `3ddce1949`) and Instagib
(`26c58d1cf`). Where they merge cleanly they arrive unnoticed, so after
resolving, reverse those commits' engine hunks (rebranded) and grep the engine
for their symbols (`FS_AwakeningActive`, `q4xbase`, `RETAINED_MP_BUY`,
`BUTTON_HOOK`, `Instagib`). A three-way merge of each conflicted file against
the rebranded base and upstream side (`git merge-file` on the converted
blobs) leaves only the real conflicts.

On the `65305957d` sync the Quake 4 features were The Awakening's pause menu
and settings-page family (`6b6c48a1f`, `ac1ea4b50`) and its levelshot sets
(`5ead3e6dd`), the multiplayer modifier layer and presets (`8bd169759`,
`1308a18fe`), the map database's settings hook (`0210f852a`, which calls a
Quake 4-only `idGame::ValidateServerSettings`) and the smart weapon switch's
`ui_autoSwitch` migration (`5afbc3e88`; Doom 3's `ui_autoSwitch` is a switch).
Their engine hunks were reversed, rebranded, with `git apply -R --3way`. The
sync also dropped upstream's new tests for the Quake 4 game library (the
enhanced-physics, live-event, HUD-catalog and clip fast-path checks). The
in-game updater arrived with upstream's release-signing key, which signs
openQ4's releases: openD3 empties it (`src/updater/UpdateSigningKey.h`), so an
update check can only open the release page.

On the `966d8ae6f` sync the Quake 4 feature was switching between Quake 4
and The Awakening in place (`ca16875ce`): its engine side remounts the game
directories under the running engine and calls `FS_AwakeningActive` and the
Quake 4 game API. Every file it touched was rebuilt as openD3's side plus
upstream's other changes: a three-way merge of upstream's file against the
commit's own before and after drops the commit, and a second three-way merge
of that, rebranded, against openD3's file brings in the rest. The Russian
gameplay tables it added for Quake 4 (`d724454c6`) stay out, and openD3 keeps
its Russian engine strings, which upstream moved into those tables. Upstream's
surface-GUI winding fix (`966d8ae6f`) matches openD3's `62c9773c6`; the
merge takes upstream's wording. Both sides had touched the Vulkan shader
sources, so the SPIR-V headers were regenerated with the commands
`vk_shader_header_pin.py` prints.

On the `b1f6ed617` sync the Quake 4 features were the restructured
multiplayer menus (`3f3665233`: an in-match Audio route, more vote fields,
the multiplayer HUD's settings) and the weapon order dialog (`a1bd952bc`).
Their only engine hunks were in the session and the retained adapter's verb
and setting tables, so `src/framework/Session.cpp` and `Session_menu.cpp`
keep openD3's side and the adapter drops those verbs and CVars. Git's rename
detection carried the settings-tree and multiplayer strings from
`content/baseoq4`'s language tables into openD3's; `content/baseod3` keeps
openD3's side. No shader source changed.

On the `d3056567a` sync no Quake 4 feature reached the engine, but rename
detection carried upstream's Quake 4 game changes (the medic's combat stance,
an indexed lookup of script immediates, `common->LoadingCheckpoint` calls in
the script compiler and the model parser) into `src/game` and `src/d3xp`;
both trees keep openD3's side, and the new medic test stays out. Those are
SDK-licensed code. openD3's game library got its own GPL equivalent
afterwards, written from its own sources: `common->LoadingCheckpoint` after
each definition the script compiler finishes, after each script file is read
and before it is compiled, and after each animation `idAnimManager::GetAnim`
loads, and script immediates found through a hash of type and value instead
of a walk over all of them (`idCompiler::FindImmediate`), in both trees; the
"Verified" section has the measurements. The Ambient Occlusion choice adds `r_ssaoMethod` to the
settings service's catalog, so `tools/ui/doom3_menu_system.py` declares it
and `system.rui` was regenerated; openD3's SYSTEM page shows no ambient
occlusion row, so upstream's two new strings (`#str_232633`, `#str_232634`)
are not taken. `content/baseod3/pak0/glprogs/ssao.fs` takes upstream's new
OpenGL kernels. The stock Display page's `gui_set_sys_ao` sync in
`Session_menu.cpp` arrived with it and does nothing for Doom 3's menus.
openD3 does not keep upstream's new developer documents (loading
presentation, parallax occlusion, retained event costs) or the multiplayer
guide. The only real conflicts after the converted three-way merge were
`Image_load.cpp` (openD3's Prey alias table beside upstream's new include)
and `tr_fontTTF.cpp`, where upstream's parallel glyph rasterizer now passes
openD3's `verticalScale`. Both sides had touched the Vulkan shader sources;
the SPIR-V headers were regenerated after the rebrand, which renames the
parallax functions inside `pbr_direct.glsl`.

On the `85c34e0c5` sync (261 upstream commits) the merge was built by a
script: `git merge -s ours --no-commit openq4-upstream/main`, then for every
path upstream changed outside the game trees and `content/baseoq4`, a
three-way merge of openD3's file against the rebranded base and the
rebranded upstream file. Upstream's side had the Quake 4-only commits
reversed first, by a three-way merge of each touched file against the
commit's own before and after: retail Quake 4 render and network demo
playback (`fc8d7af97`, `1fa16d268`, `e20144d74`; `RetailNetDemo.*` and
`RenderWorld_demo_retail.cpp` stay out) and Quake 4's volume ranges
(`e2c580b29`), which would undo openD3's Doom 3 levels. A hand-written
resolver must match the `=======` marker line exactly: Doom 3's
`====================` comment banners start the same way.

Upstream folded its two game libraries into one module (CORE-07, game API
64 with `gameImport_t::mode`). openD3 keeps its own module loader in
`Common.cpp` (`game` and `game-d3xp`), its Doom 3 `gameImport_t` and its
`meson.build` game targets; upstream's other `meson.build` changes, zlib-ng
among them, are taken. `idSysLocal::DLL_GetFileName` (`sys_local.cpp`) must
keep openD3's `game-` prefix beside upstream's `game_`: this sync dropped it,
and `game-d3xp_x64` then went unfound until the weapon wheel's work restored
it. The session and retained adapter keep openD3's side
for upstream's Quake 4 multiplayer additions (the MP-12, MP-14, MP-16 and
MP-18 votes, the server presets and weapon arenas, the weapon order dialog,
Player Identity and the multiplayer HUD's settings) and for the server
browser's modifier names. In `tools/` the conflicts took upstream's side,
whose single `game_<arch>` naming matches openD3's base module, except
`content_packs.json` (no `pak3`), `game_source_inventory.py` and
`generate_savegame_compat_header.py`. Upstream's new tests of its Quake 4
game library (identity, moderation, autoaction, the wrist HUD, the
Awakening, the retail demos) stay out; `tools/master/opend3_master.py`,
which `net_serverListUrl`'s help names, comes in.

Adaptations on that sync: `RENDER_API_VERSION` is 41, upstream's 37-40
numbered on from openD3's 37. `idNetworkSystem::GetClientAddress` stays
non-virtual like the other engine-only helpers. The multi-view demo stubs
behind gate D9 gained upstream's new client-view recording, timedemo and
thumbnail entry points. The presets' shadow levels replace their old
columns, so `LowShadowMapPointLights` (`OPEND3`) maps point lights in the
low level, Enhanced's. Upstream's step 3 of the audio-default migration
(HRTF off) is step 4 after openD3's volume step. The first-launch offer to
play in VR is not made under `OPEND3` (`Session_vr.cpp`): Doom 3's game API
has no VR hooks. `doom3_menu_system.py` declares `r_depthOfField`, which the
settings catalog now has, and `system.rui` is regenerated; openD3 shows no
depth-of-field row, so its label is not taken. The language tables take
upstream's translations of ten engine strings openD3's screens can show
(`#str_232640`, `#str_232700`, `#str_232701`, `#str_232769`, `#str_232770`,
`#str_233504`, `#str_233509`-`#str_233512`), and a new start-up message
uses Doom 3's `#str_04351` for Quake 4's `#str_104351`. The new `zlib-ng`
wrap's archives were copied from openQ4's `subprojects/packagecache`.

The merged build skipped every level image when a Vulkan level loaded with
the window minimized: upstream's HDR output asks for a new swapchain when
the display's HDR state changes, a minimize changes it, and the recreation
at a zero extent was recorded as a failed one, which
`R_RendererDeviceAwaitsRestart` reads as a lost device. Upstream has the
same code. `VK_Device_RecreateSwapchain` now checks the extent before it
opens the presentation change scope; this belongs upstream too.

Reversing a Quake 4 commit whole can drop a general fix it carried. The
`fs_game_base` check, which The Awakening's `7926e2a42` had moved, and the
render-demo step back of `e20144d74` were lost that way; both were restored
on 2026-11-29. Read a reversed commit's hunks before dropping all of them.
openD3 numbers its render-demo versions on from upstream's 14: version 15
keeps `weaponDepthHack`. A merge that brings upstream's own version 15 must
renumber one side. Versions 1 and 2 are Doom 3's own layout: a merge that
changes upstream's pre-v6 readers in `RenderWorld_demo.cpp` or the sound
commands in `snd_world.cpp` must keep the sites that compare a version with
`OPEND3_RENDERDEMO_DOOM3_LAST_VERSION`, and `timeDemoQuit demo1` checks them.

On the `dd7c826e5` sync (171 upstream commits) the merge was built by the
same script. The Quake 4-only commits reversed on upstream's side were Horde
and its monster navigation (`16748f23b`, `5df9151ce`, `d89bcd194`,
`40065e9bd`, `b077a0a14`, `1b4c18b79`; `aasEnsure` and
`Compiler_SetOutputOverride` stay out), the Create Server and multiplayer
Preferences menus (`570233333`, `f70ef1aec`, `0f7fdf523`, `4d48f6275`,
`808736d1a`), the match polish and auto-join (`475e524ac`), Next Game
(`42a4a0a49`), the announcer and Score Plums (`11f0b0063`, `66f9ab2a8`) and
an Awakening GUI revision for saves (`0ca9c54d2`). Every hunk of the Horde
commit in shared engine files was read first; none carried a general fix.
Upstream's network protocol 2.43 (`8031c2d1c`) numbers those Quake 4 game
messages, so openD3 stays on 2.42. Taken although Quake 4's multiplayer
prompted them, because custom content can use them: the sound-shader flags
`SSF_LOCAL_ONLY`, `SSF_NO_CAPTION`, `SSF_MP_ANNOUNCER` and `SSF_MP_AMBIENT`
with `s_announcerVolume` and `s_mpAmbientVolume`, `readyup` bound like
`_impulse17`, and `centerview` mapped to Doom 3's `_impulse18`. Upstream's
hardening of `idCompressor_Huffman` calls the `InputExhausted` that the
reversed `e20144d74` had added, so `Compressor.h` and `Compressor.cpp` take
upstream's files whole. Upstream stopped copying a decl file into an idStr;
openD3's lexer-walked slice of each declaration (`DeclManager.cpp`) now
reads the loaded text.

Adaptations on that sync: BSE's new `game->IsMultiplayer()` calls (particle
gravity bounds, the particle and segment local-only checks) are behind
`OPEND3` as single-player, since Doom 3's API has no such call (gate D3).
`ModelDecal.cpp` is upstream's decal cache with Doom 3's fade rebuilt over
it: a decal lives `stayTime + fadeTime` and fades from its start colour to
its end colour. Upstream's hoisted shadow suppression and portal fog use
`R_EffectiveViewIDForSubview()` and the two-argument shader sound emitter,
and `tr_light.cpp` still sets `SHADERPARM_DISTANCE` on every light. The
sound emitter keeps its fade hold beside upstream's 64-bit fade arithmetic.
`RENDER_API_VERSION` stays 41: upstream's renderer and game API headers did
not change in this range. `Model_prt.cpp` and `ChoiceWindow.cpp` keep
openD3's side. Of the conflicted tests, those that check the ABI number or
the Doom 3 game library keep openD3's side, and those that check merged
engine code take upstream's. New tests taken: the native console
presentation, MD5 refinement, OS listing cache, screen touch and Vulkan
window reconcile tests. The console presentation contract, MD5 refinement
and Vulkan ray-tracing scripts are kept pending ([Testing openD3](testing.md)):
the first imports upstream's keyboard generator, which reads Quake 4's game
headers, and the other two drive Quake 4 maps. Left out: the disconnect teardown smoke (it needs
`mp_round_remote_smoke.py` and Quake 4's maps) and the unnumbered-build save
test (it reads the Quake 4 game library's `SaveGame.cpp`; openD3's game does
not read a layout build). The console's retained panel needs
`guis/console.rui`, which `baseod3` lacks, so the classic console stays.
Both sides had touched the Vulkan shader sources; the regenerated SPIR-V
headers changed in `gui_shaders`, `hdr_domain`, `pbr_blend`,
`pbr_blend_hdr`, `post_shaders`, `rt_shaders` and `volumetric`. The merge
renamed upstream's names as it went, so `rebrand_upstream.py --check`
found nothing new to rename; the upstream names left in the tree are the
same as before the merge.

What the build, the checks and the runs found on that sync, and the fixes:

- `Session.cpp` now calls `idGameEdit::FlushUnusedAnims` as a level is
  purged. Doom 3's API has no such call and its game flushes unused
  animations itself when a map loads, so the call is behind `OPEND3`.
  `AsyncClient.cpp`'s new `ResetRconGuiStatus` call is gate D9, and the
  level purge no longer releases the Quake 4 Buy, Awakening and multiplayer
  Preferences menus, whose commits were reversed.
- AAS. Upstream's `idAASFileLocal::ValidateReferences` (`13cb975a6`)
  bounded every cluster's `firstPortal`. Doom 3's compiler leaves the
  reserved cluster 0's unset with no portals (49737384 in
  `alphalabs1.aas48`), so every stock file was refused and no monster had
  navigation. The check now reads `firstPortal` only for a cluster with
  portals. Applied by a script to the 46 AAS files of the Steam install:
  all 46 fail upstream's check and all pass the fixed one. Upstream's check
  is the stricter, so its own files pass too; the fix belongs upstream.
- The retained start-up screen lost its planet. Upstream's
  `idRenderWindow::PreRender` now builds its model through `gameEdit`,
  which does not exist before the game module loads. Under `OPEND3`, a
  render window without an animation builds a bare entity from the model
  when `gameEdit` is absent, as before.
- `content/baseod3/pak0/glprogs` was merged three-way against the closest
  upstream base: `bloom*.fs`, `material_interaction.fs`, `shadow_interaction.*`,
  `shadow_point_interaction.fs` (which now declares `uShadowSunPenumbra`),
  `smaa_*.fs` and `ssao.fs`, with openD3's stock-specular site kept, and
  `dof.fs` and `dof.vs` added. `postprocess_opend3.mtr` follows upstream's
  SMAA targets (`_postProcessAlbedo0` and `_postProcessAlbedo1`). This
  closes the shader gap of open item 15.
- openD3's Doom 3 particle deform (`R_ParticleDeform`) materialises a packed
  mesh into the stack-or-heap scratch (`OPEND3_ALLOC16_SCRATCH`), as
  upstream's new hardening contract asks of every such site.
- Tests. Upstream's new code broke fixtures that its own tests still
  carried: `audio_streaming.py` needed the voice's `streamUnderrun` and an
  `alcGetCurrentContext` stub, and `audio_mod_reverb.py` looked for code
  that the cached reference distance and the single distance measure
  reworded. Both are unchanged from upstream's, so they fail against
  upstream's own code too. Stubs that duplicate a function now taken from
  production were removed (`loading_wipe_capture_crop_contract.py`,
  `ui_session_test_gui.py`, `NativeInputDriverSupport.inc`), and the
  bit-message generator no longer asks for `idBitMsgDelta::BaseBits`,
  which belongs to the Quake 4 retail demo reader openD3 removed.

`rebrand_upstream.py` has no `--help`: any argument other than `--check`
runs it for real. Besides the files below, it renames openD3's own
`Session_ShowOpenD3Levelshot` in `src/framework/Session.cpp`; restore it.

On the `7001a61a5` sync (110 first-parent / 116 total upstream commits from
`c9723740e..7001a61a5`), the filtered three-way merge excluded Quake 4-only
Awakening MVD mounting (`6b1b120f4`) and Horde (`4da5cd593`, keeping the
general `FlushCreateServerDrafts` fix in `Session_menu.cpp`), preserved
`src/game`, `src/d3xp`, `content/baseod3` and openD3 docs, and merged
`content/baseod3/pak0/glprogs`. `RENDER_API_VERSION` stepped from 41 to 43
(staying one ahead of upstream's 42); `GAME_API_VERSION` stays 8. Five
regenerated Vulkan SPIR-V headers updated (`gui_shaders_spv.h`,
`hdr_domain_spv.h`, `pbr_blend_spv.h`, `pbr_blend_hdr_spv.h`,
`rt_shaders_spv.h`). `subprojects/SDL3-3.4.18` was removed before configuring
so Meson re-extracted it with upstream's new
`sdl3/wgl-pixel-format-context.patch`.

Adaptations and bugs found on the `7001a61a5` sync:

- **Modern GL sealed-stream specular.** Upstream's sealed-stream refactor in
  `ModernGLExecutor.cpp` uploaded 15 `vec4` program parameters and omitted
  `primitive.params[15]`, which carries openD3's Doom 3 stock-specular
  `specularParms`. `ModernGLExecutor.cpp` now copies `sealedPrim.specularParms`
  into `primitive.params[15]` and uploads 16 `vec4`s, keeping Doom 3 specular
  parity with `draw_arb2.cpp` and Vulkan's `stock_specular.glsl`.
- **CORE-09 `com_fastMapParse` and Doom 3 geometry-only CRC.** Entity-only
  `.map` parsing was wired into both `src/game/Game_local.cpp` and
  `src/d3xp/Game_local.cpp`. Live Doom 3 verification caught that upstream's
  `FastMapTextScanner::ParseAllEntities` and `idMapEntity::ParseEntitiesOnly`
  in `src/idlib/mapfile.cpp` hashed `StringCRC(model)` into the geometry CRC
  without `#ifndef OPEND3`, disagreeing with Doom 3's geometry-only
  `idMapEntity::GetGeometryCRC()`. That made every retail `.cm` and `.aas`
  appear out of date on map load (`"AAS"` HUD badge and missing navigation).
  Both sites are now guarded with `#ifndef OPEND3`, and
  `tools/tests/core09_fast_map_contract.py` compiles and pins CRC parity with
  `-DOPEND3`.
- **Framework and storage `OPEND3` sites.** Added Doom 3 cyan palette constants
  (`kConsolePopupHighlightColor`, `kConsolePopupMetaColor`,
  `kConsoleGhostTextColor`) to the `OPEND3` block in `Console.cpp`; removed
  Awakening remount references from `DeclManager.cpp::AdoptPreParsed` and
  restored layer helpers (`DeclLayer_IsModDir`, `DeclLayer_DirHoldsFile`);
  restored `deferredWarnings` declaration and flush in `FileSystem.cpp` outside
  the dropped Awakening block; kept `OPEND3-GATED(D9)` rcon revocation gates in
  `AsyncClient.cpp`; kept `net_masterCustom` defaulting to `""` under `OPEND3`
  in `AsyncNetwork.cpp` and `licensee.h` so openD3 does not query Quake 4's
  community master; and set `OPEND3_EXPANSION_GAMEDIR` to `"d3xp"` with
  `FS_AwakeningActive()` gated off in `UserStorage.cpp`.
- **Localization and runtime content.** Synced 86 new engine-facing strings and
  the updated `#str_231776` (`TGA;PNG;JPG`) across all 12
  `content/baseod3/pak0/strings/*_opend3.lang` tables, added 12 rebranded
  `*_mobile.lang` tables (`#str_235001`–`#str_235003`), added
  `content/baseod3/pak0/opend3_profile_ios.cfg`, and added
  `content/baseod3/pak0/guis/hud/capture_notice.rui` (rebranded to
  `opend3.capture_notice` and using Doom 3's shipped `bank` font instead of
  Quake 4's `lowpixel`).
- **Tests.** Wired 14 new upstream contract tests into `python_checks` in
  `tools/validation/opend3_validate.py` and added 5 hardware/Quake 4-map
  runtime qualification harnesses (`renderer_shadow_adaptive_tiers.py`,
  `renderer_shadow_vogel_pcf.py`, `renderer_vk07_diagnostics_capture.py`,
  `renderer_vulkan_hdr_combinations.py`, `renderer_vulkan_material_parity.py`)
  to `PENDING_TESTS`. Adapted `apple_mobile_build_contract.py`,
  `renderer_vulkan_vk08_contract.py`, `user_storage_phase2.py`,
  `idstr_last_color_code.py`, `renderer_classic_world_ambient_domain.py`,
  `openxr_vr_contract.py`, `renderer_mp_flat_items.py`,
  `module_only_render_geo_lifecycle.py`, `tools/build/verify_apple_bundle.py`
  (`pak0.pk4` instead of Awakening's pack) and
  `tools/tests/native/UiPlayerSetupRequestTest.cpp` (`force_model` instead of
  Quake 4's `model_marine`/`model_strogg`).

The script also rewrites openD3's own prose in `docs/` and `assets/` and a
few tools that the merge did not touch, and the legacy `openq4-ui` format
names in `src/ui/retained`: restore those, and comments about upstream's own
packages.

When testing from the command line, remember that every `+set` is applied at
startup wherever it stands on the line. A setting meant to change later in the
command sequence (`g_stopTime 1` after a `waitMsec`) is written `+g_stopTime 1`.
