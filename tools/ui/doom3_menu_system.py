#!/usr/bin/env python3
"""openD3's retained SYSTEM page (roadmap MENU-04, MENU-05).

Section 9.3 of docs/dev/ui-visual-design.md: five Doom 3 category tabs on the
slate options plate (VIDEO, LIGHTING, POST FX, EXPERIMENTAL, AUDIO), exposing
the full openQ4-lineage renderer, shadow-map, post-processing, HDR, ray tracing
and audio controls in Doom 3's visual language.

Settings in SystemSettingsHost::Catalog() edit the service's transactional draft
(settings.system.begin / edit / apply, with Keep/Revert confirmation after
display changes and Discard confirmation on Back). Immediate previews (HDR
output, ray tracing, MD5 refinement, SSR/SSGI/volumetrics/dynamic resolution/
GPU skinning, stereo 3D, adaptive shadow budget) and audio mix sliders apply
through settings.player.set.

build_doom3_menus.py writes the document.
"""

from __future__ import annotations

import re
from pathlib import Path

import system_display_catalog
from doom3_menu_kit import (
    FACE_BANK, FACE_DEFAULT, FULL, NO_POINTER, U, Document, add_tab_cycle_events, absolute, box, colour, dialog, group,
    keyword, label, length, number, path, rgb, solid, stroke, token, typeface, vector, walk,
)
from doom3_menu_options import BRIDGE, FLAIRS, apply_bar, row_label, row_plate, slider_row, value_states
from doom3_menu_pages import PLACEHOLDER, WHOLE, page_frame, page_shell, title_and_rule

# The settings service's catalog (SystemSettingsHost::Schema()): each
# setting's draft and baseline state, its type and initial value.
CATALOG = {
    **{key: ("string", "") for key in ("com_performancePreset", "r_renderer", "r_rendererBenchmarkPreset", "r_renderApi", "r_renderDevice")},
    **{key: ("boolean", False) for key in (
        "r_bloom", "r_borderless", "r_crt", "r_fullscreen", "r_fullscreenDesktop", "r_hdrToneMap", "r_lightGridPreload", "r_shadows",
        "r_skipBump", "r_skipSky", "r_skipSpecular", "r_ssao", "r_useLightGrid", "ui_aspectCorrection", "image_downSize",
        "image_downSizeBump", "image_downSizeSpecular", "image_ignoreHighQuality", "image_writeGeneratedImages", "r_motionBlur",
        "r_shadowMapCSM", "r_shadowMapProjectedCSM", "r_shadowMapCascadeStabilize", "r_motionBlurObjectVectors",
        "r_shadowMapHashedAlpha", "r_shadowMapTranslucentReceivers", "r_useShadowMap", "s_useEAXReverb",
        "r_shadowMapCharacterSelfShadow", "r_depthOfField")},
    **{key: ("boolean", True) for key in ("r_shadowMapPointLights", "r_hdrSceneTarget")},
    **{key: ("number", 0) for key in (
        "r_brightness", "r_customHeight", "r_customWidth", "r_displayRefresh", "r_forceAmbient", "r_mode", "r_multiSamples",
        "r_multiScreen", "r_postAA", "r_screen", "r_screenFraction", "r_swapInterval", "r_windowHeight", "r_windowWidth",
        "com_machineSpec", "com_maxfps", "image_anisotropy", "image_downSizeBumpLimit", "image_downSizeLimit",
        "image_downSizeSpecularLimit", "image_usePrecompressedTextures", "r_rendererUploadFrameBuffers", "r_rendererUploadMegs",
        "r_shadowMapMaxUpdatesPerView", "r_shadowMapCascadeCount", "r_shadowMapPointFilterMode", "image_picmip", "r_shadowMapSize",
        "s_maxEmitterChannels", "s_maxSoundsPerShader", "s_numberOfSpeakers", "r_ssaoMethod")},
    "r_shadowMapPointSize": ("number", 512), "r_shadowMapFilterTaps": ("number", 9), "r_shadowMapPointFilterTaps": ("number", 9),
    "r_shadowMapFilterMode": ("number", 2), "r_shadowMapAtlasSize": ("number", 4096), "r_ssaoSamples": ("number", 20),
    "r_bloomMipCount": ("number", 5), "r_motionBlurSamples": ("number", 8), "ui_retainedScale": ("number", 1),
    "ui_retainedTextScale": ("number", 1),
}
RENDER_SLOTS = 32
MODE_SLOTS = system_display_catalog.MODE_SLOTS
REFRESH_SLOTS = system_display_catalog.REFRESH_SLOTS

QUALITIES = (
    ("low", "#str_02149"),
    ("performance", "#str_02148"),
    ("balanced", "#str_02147"),
    ("enhanced", "#str_232028"),
    ("ultra", "#str_04078"),
)
# Five-tier quality ladder matching QUALITIES and presetcheck.rui.
PRESET_STEPS = (
    ("low", "#str_02149"),
    ("performance", "#str_02148"),
    ("balanced", "#str_02147"),
    ("enhanced", "#str_232028"),
    ("ultra", "#str_04078"),
)

STR = {
    "title": "#str_00183", "apply": "#str_04062", "apply.hint": "#str_04074",
    "yes": "#str_00836", "no": "#str_00837", "off": "#str_00641", "auto": "#str_229914",
    "keep.title": "#str_229993", "keep": "#str_229994", "revert": "#str_229995", "retry": "#str_229996",
    "discard.title": "#str_42934", "discard": "#str_42935", "keep.editing": "#str_229999", "ready": "#str_230007",
    # Tabs
    "tab.video": "#str_235118", "tab.lighting": "#str_232546", "tab.postfx": "#str_232547",
    "tab.experimental": "#str_233584", "tab.audio": "#str_229901",
    # Video rows
    "quality": "#str_02146", "renderer": "#str_235155", "opengl": "#str_235123", "vulkan": "#str_235124",
    "windowmode": "#str_232926", "windowed": "#str_235128", "borderless": "#str_235129", "fullscreen": "#str_02154",
    "exclusive": "#str_235130", "size": "#str_02153", "refresh": "#str_229945", "framecap": "#str_232548",
    "unlimited": "#str_235125", "vsync": "#str_04126", "renderscale": "#str_41091", "brightness": "#str_02155",
    "aa": "#str_04128",
    # Lighting rows
    "shadows": "#str_04123", "shadowmaps": "#str_235103", "pointshadows": "#str_235104",
    "shadowfilter": "#str_235105", "hard": "#str_235106", "pcf": "#str_235107", "pcss": "#str_235108", "vogel": "#str_235152",
    "shadowres": "#str_235109", "selfshadow": "#str_232513", "specular": "#str_04124", "bump": "#str_04125",
    "anisotropy": "#str_232550",
    # Post FX rows
    "ao": "#str_232633", "ssao": "#str_235131", "hbao": "#str_235132", "gtao": "#str_235133",
    "bloom": "#str_41082", "motionblur": "#str_232553", "dof": "#str_232914",
    "hdroutput": "#str_233574", "hdrpeak": "#str_233575", "hdrpaper": "#str_233576",
    "stereo3d": "#str_232921", "sbs": "#str_235148", "tb": "#str_235149", "anaglyph": "#str_235150", "interlaced": "#str_235151",
    # Experimental rows
    "raytracing": "#str_234117", "hybrid": "#str_235134", "pathtraced": "#str_235135",
    "md5subdiv": "#str_234128", "medium": "#str_235136", "high": "#str_235137",
    "volumetrics": "#str_233587", "ssr": "#str_233590", "ssgi": "#str_233591",
    "dynres": "#str_233592", "gpuskin": "#str_233595", "exp.note": "#str_233596",
    # Audio rows
    "volume": "#str_02163", "music": "#str_235110", "voice": "#str_235111", "reverse": "#str_02161",
    "reverb": "#str_235112", "hrtf": "#str_235113", "speakers": "#str_235114", "stereo": "#str_235115",
    "surround": "#str_235116", "retailupsample": "#str_233572",
}

# Unified wide options plate matching CONTROLS (161..628 u) so tabs and rows sit cleanly.
SYSTEM_PLATE = [(183, 26), (596, 26), (628, 58), (628, 365), (606, 387), (490, 387), (475, 372), (292, 372), (277, 387), (193, 387),
                (161, 355), (161, 48)]
ROW_LEFT = 128.0
ROW_W = 322.0
PITCH = 24.0


def st(key: str) -> dict:
    return {"state": key}


def op(name: str, *args) -> dict:
    return {"op": name, "args": list(args)}


def no(term) -> dict:
    return op("!", term)


def both(*terms) -> dict:
    result = terms[0]
    for term in terms[1:]:
        result = op("&&", result, term)
    return result


EDITABLE = both(st("settings.open"), op("==", st("settings.phase"), 1), no(st("settings.busy")), no(st("settings.confirmationVisible")),
                no(st("page.discardVisible")))

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_SOURCES = {
    "catalog": ROOT / "src/ui/application/SystemSettingsHost.cpp",
    "service": ROOT / "src/ui/SettingsService.cpp",
    "render": ROOT / "src/ui/RenderingSettings.cpp",
    "display": ROOT / "src/ui/application/SystemDisplay.h",
    "devices": ROOT / "src/renderer/RendererDeviceCatalog.h",
}
SCHEMA_TYPES = {"0": "number", "1": "boolean", "2": "string", "Number": "number", "Boolean": "boolean", "String": "string"}


def engine_schema() -> dict:
    text = {name: path.read_text(encoding="utf-8", errors="replace") for name, path in SCHEMA_SOURCES.items()}
    catalog = text["catalog"]
    catalog = catalog[catalog.index("& SystemSettingsHost::Catalog() {"):]
    catalog = catalog[:catalog.index("\n}\n")]
    schema = {}
    for kind, key in re.findall(r"\b(String|Boolean|Number)\(\"([A-Za-z_0-9]+)\"", catalog):
        schema[f"settings.draft.{key}"] = schema[f"settings.baseline.{key}"] = SCHEMA_TYPES[kind]
    for source in ("service", "render"):
        for key, kind in re.findall(r'\{"(settings\.[A-Za-z_0-9.]+)",([012])\}', text[source]):
            schema[key] = SCHEMA_TYPES[kind]
    slots = dict(re.findall(r"(SystemDisplay\w+Slots) = (\d+)", text["display"]))
    for index in range(int(slots["SystemDisplayDeviceSlots"])):
        schema[f"settings.display.{index}.label"] = "string"
    for name, constant in (("mode", "SystemDisplayModeSlots"), ("refresh", "SystemDisplayRefreshSlots")):
        for index in range(int(slots[constant])):
            schema[f"settings.display.{name}.{index}.label"] = "string"
    devices = int(re.search(r"RENDER_DEVICE_LIMIT = (\d+)", text["devices"]).group(1))
    for index in range(devices):
        schema[f"settings.render.{index}.label"], schema[f"settings.render.{index}.usable"] = "string", "boolean"
    return schema


def check_schema(state: dict) -> None:
    engine = engine_schema()
    missing = sorted(key for key in engine if key not in state)
    mistyped = sorted(key for key, kind in engine.items() if key in state and state[key]["type"] != kind)
    if missing or mistyped:
        raise ValueError("the SYSTEM page would be refused: the settings service's schema has "
                         f"{missing[:8]} undeclared and {mistyped[:8]} of another type; update CATALOG or page_state "
                         "in tools/ui/doom3_menu_system.py")


def page_state() -> dict:
    state = {}
    for key, (kind, initial) in CATALOG.items():
        state[f"settings.draft.{key}"] = {"type": kind, "initial": initial}
        state[f"settings.baseline.{key}"] = {"type": kind, "initial": initial}
    for key in ("open", "dirty", "busy", "canApply", "canConfirm", "canRevert", "canRetry", "confirmationVisible", "msaaAvailable"):
        state[f"settings.{key}"] = {"type": "boolean", "initial": False}
    state.update({
        "settings.phase": {"type": "number", "initial": 0}, "settings.remaining": {"type": "number", "initial": 0},
        "settings.request": {"type": "string", "initial": ""}, "settings.message": {"type": "string", "initial": STR["ready"]},
        "page.discardVisible": {"type": "boolean", "initial": False},
        "system.tab": {"type": "number", "initial": 0},
    })
    for key in ("committed", "mapLoaded", "consumed", "effective", "pending"):
        state[f"settings.lightGrid.{key}"] = {"type": "boolean", "initial": False}
    for key in ("available", "fallback"):
        state[f"settings.renderer.{key}"] = {"type": "boolean", "initial": False}
    state["settings.msaa.clamped"] = {"type": "boolean", "initial": False}
    state["settings.msaa.status"] = {"type": "string", "initial": ""}
    state.update(system_display_catalog.keys())
    render = {"catalog": "string", "count": "number", "selected": "number", "active": "string", "pending": "boolean",
              "autoDetect": "boolean", "canRestart": "boolean", "canChoose": "boolean", "vulkan": "boolean", "gl": "boolean",
              "gles": "boolean", "notice": "string", "backend": "string"}
    for index in range(RENDER_SLOTS):
        render[f"{index}.label"], render[f"{index}.usable"] = "string", "boolean"
    for key, kind in render.items():
        initial = {"string": "", "boolean": False, "number": -1 if key == "selected" else 0}[kind]
        state[f"settings.render.{key}"] = {"type": kind, "initial": initial}
    check_schema(state)
    return state


def system_tab(doc: Document, index: int, key: str) -> dict:
    ident = f"system_tab_{index}"
    chosen = op("==", st("system.tab"), index)
    hot = vector(f"{ident}-hot", {**FULL, **NO_POINTER, "opacity": number(0)}, [path("plate", WHOLE, fill=solid(token("chrome.line", 0.3)))])
    idle = label(f"{ident}-label", key, {**FULL, **typeface(FACE_DEFAULT, 0.20, 14, token("text.action"), "right"), **NO_POINTER})
    open_label = label(f"{ident}-open", key, {**FULL, **typeface(FACE_DEFAULT, 0.20, 14, token("text.active"), "right"), **NO_POINTER,
                                              "display": keyword("none")})
    doc.bind(f"{ident}-open.display", f"{ident}-open", "display", op("select", chosen, "block", "none"))
    ids = doc.states(ident, [
        (f"{ident}-hot", "opacity", {"default": number(0), "hover": number(1)}, 200, 400),
        (f"{ident}-label", "color", {"default": colour(token("text.action")), "hover": colour(token("text.active"))}, 200, 200),
    ])
    doc.events[f"systemTab{index}"] = [{"op": "setState", "values": {"system.tab": index}}, {"op": "action", "action": "soundForward"}]
    return group(ident, box(0, 46 + 22 * index, 120, 14), [hot, idle, open_label],
                 control={"role": "button", "label": key, "event": f"systemTab{index}", "states": ids})


def step_row(doc: Document, ident: str, key: str, top: float, values: list, program: list, enabled) -> dict:
    nodes = []
    for suffix, text_key, shown in values:
        node = label(f"{ident}-{suffix}", text_key or PLACEHOLDER, {**box(218, 0, 98, 16), **typeface(FACE_BANK, 0.25, 16, token("text.value")),
                                                                    **NO_POINTER, "display": keyword("none"), "overflow": keyword("hidden")})
        doc.bind(f"{ident}-{suffix}.display", f"{ident}-{suffix}", "display", op("select", shown, "block", "none"))
        nodes.append(node)
    doc.events[f"{ident}Step"] = program
    ids = value_states(doc, ident, tuple(node["id"] for node in nodes))
    if enabled is not True:
        doc.bind(f"{ident}.enabled", ident, "enabled", enabled)
    return group(ident, box(ROW_LEFT, top, ROW_W, 16), [row_plate(ident, ROW_W), row_label(ident, key, 4, 204, "right"), *nodes],
                 control={"role": "button", "label": key, "event": f"{ident}Step", "states": ids})


def edit(doc: Document, name: str, values: dict) -> dict:
    doc.actions[name] = {"operation": "settings.system.edit", "arguments": values}
    return {"op": "action", "action": name}


def player_set(doc: Document, name: str, cvar: str, value) -> dict:
    doc.actions[name] = {"operation": "settings.player.set", "arguments": {"cvar": cvar, "value": value}}
    return {"op": "action", "action": name}


def flag_row(doc: Document, ident: str, key: str, top: float, setting: str, inverse: bool = False) -> dict:
    draft = st(f"settings.draft.{setting}")
    shown = no(draft) if inverse else draft
    program = [{"op": "if", "condition": draft, "then": [edit(doc, f"{ident}Clear", {setting: False})],
                "else": [edit(doc, f"{ident}Set", {setting: True})]}]
    return step_row(doc, ident, key, top, [("yes", STR["yes"], shown), ("no", STR["no"], no(shown))], program, EDITABLE)


def player_flag_row(doc: Document, ident: str, key: str, top: float, cvar: str, initial: bool = False) -> dict:
    doc.state[f"cvar.{cvar}"] = {"type": "boolean", "initial": initial, "cvar": cvar}
    val = st(f"cvar.{cvar}")
    program = [{"op": "if", "condition": val, "then": [player_set(doc, f"{ident}Off", cvar, False)],
                "else": [player_set(doc, f"{ident}On", cvar, True)]}]
    return step_row(doc, ident, key, top, [("yes", STR["yes"], val), ("no", STR["no"], no(val))], program, True)


def player_enum_row(doc: Document, ident: str, key: str, top: float, cvar: str, choices: list[tuple], initial=0) -> dict:
    doc.state[f"cvar.{cvar}"] = {"type": "number", "initial": initial, "cvar": cvar}
    val = st(f"cvar.{cvar}")
    chain = [player_set(doc, f"{ident}V0", cvar, choices[0][0])]
    for idx in range(len(choices) - 2, -1, -1):
        nxt = choices[idx + 1][0]
        chain = [{"op": "if", "condition": op("==", val, choices[idx][0]),
                  "then": [player_set(doc, f"{ident}V{idx + 1}", cvar, nxt)], "else": chain}]
    values = [(f"v{i}", lbl, op("==", val, v)) for i, (v, lbl) in enumerate(choices)]
    return step_row(doc, ident, key, top, values, chain, True)


def draft_enum_row(doc: Document, ident: str, key: str, top: float, setting: str, choices: list[tuple]) -> dict:
    draft = st(f"settings.draft.{setting}")
    chain = [edit(doc, f"{ident}V0", {setting: choices[0][0]})]
    for idx in range(len(choices) - 2, -1, -1):
        nxt = choices[idx + 1][0]
        chain = [{"op": "if", "condition": op("==", draft, choices[idx][0]),
                  "then": [edit(doc, f"{ident}V{idx + 1}", {setting: nxt})], "else": chain}]
    known = None
    for v, _lbl in choices:
        known = op("==", draft, v) if known is None else op("||", known, op("==", draft, v))
    values = [(f"v{i}", lbl, op("==", draft, v)) for i, (v, lbl) in enumerate(choices)] + [("other", None, no(known))]
    row = step_row(doc, ident, key, top, values, chain, EDITABLE)
    doc.bind(f"{ident}-other.text", f"{ident}-other", "text", {"op": "numberText", "args": [draft], "decimals": 0})
    return row


def system_slider_row(doc: Document, ident: str, key: str, top: float, cvar: str, state: str,
                      minimum: float, maximum: float, step: float, decimals: int) -> dict:
    return slider_row(doc, ident, key, top, cvar, state, minimum, maximum, step, decimals, left=ROW_LEFT, width=ROW_W)


def label_tree(prefix: str, index: dict, low: int, high: int):
    if low == high:
        return st(f"{prefix}.{low}.label")
    middle = (low + high) // 2
    return op("select", op("<=", index, middle), label_tree(prefix, index, low, middle), label_tree(prefix, index, middle + 1, high))


def system_document() -> dict:
    doc = Document("opend3.system")
    doc.state.update(page_state())
    doc.actions.update({
        "begin": {"operation": "settings.system.begin", "arguments": {}},
        "apply": {"operation": "settings.system.apply", "arguments": {}},
        "cancel": {"operation": "settings.system.cancel", "arguments": {}},
        "dismiss": {"operation": "ui.dismiss", "arguments": {}},
        "keep": {"operation": "settings.system.confirm", "arguments": {"request": st("settings.request")}},
        "revert": {"operation": "settings.system.revert", "arguments": {"request": st("settings.request")}},
        "retry": {"operation": "settings.system.retry", "arguments": {"request": st("settings.request")}},
        "modeNext": {"operation": "settings.system.displayMode", "arguments": {
            "index": op("%", op("+", st("settings.display.mode.selected"), 1), op("max", st("settings.display.mode.optionCount"), 1)),
            "catalog": st("settings.display.catalog")}},
        "refreshNext": {"operation": "settings.system.displayRefresh", "arguments": {
            "index": op("%", op("+", st("settings.display.refresh.selected"), 1), op("max", st("settings.display.refresh.optionCount"), 1)),
            "catalog": st("settings.display.catalog")}},
    })
    for name in ("soundForward", "soundBack"):
        doc.session(name)

    content = [*title_and_rule("system", STR["title"], 448)]
    tabs = (STR["tab.video"], STR["tab.lighting"], STR["tab.postfx"], STR["tab.experimental"], STR["tab.audio"])
    for idx, heading in enumerate(tabs):
        content.append(system_tab(doc, idx, heading))

    # ------------------------------------------------------------ Tab 0: VIDEO
    t0 = []
    top = 42.0

    # Video Quality preset
    preset = st("settings.draft.com_performancePreset")
    for name, _key in PRESET_STEPS:
        doc.actions[f"preset.{name}"] = {"operation": "settings.system.preset", "arguments": {"name": name}}
    chain = [{"op": "action", "action": "preset.low"}]
    for idx in range(len(PRESET_STEPS) - 2, -1, -1):
        chain = [{"op": "if", "condition": op("==", preset, PRESET_STEPS[idx][0]),
                  "then": [{"op": "action", "action": f"preset.{PRESET_STEPS[idx + 1][0]}"}], "else": chain}]
    known = None
    for name, _key in PRESET_STEPS:
        known = op("==", preset, name) if known is None else op("||", known, op("==", preset, name))
    quality = step_row(doc, "system_quality", STR["quality"], top,
                       [(name, key, op("==", preset, name)) for name, key in PRESET_STEPS] + [("custom", None, no(known))],
                       chain, EDITABLE)
    doc.bind("system_quality-custom.text", "system_quality-custom", "text", preset)
    t0.append(quality)

    # Renderer API (Auto / OpenGL / Vulkan)
    api = st("settings.draft.r_renderApi")
    api_chain = [
        {"op": "if", "condition": op("==", api, "best"), "then": [edit(doc, "apiGl", {"r_renderApi": "gl"})],
         "else": [{"op": "if", "condition": op("==", api, "gl"), "then": [edit(doc, "apiVk", {"r_renderApi": "vulkan"})],
                   "else": [edit(doc, "apiBest", {"r_renderApi": "best"})]}]},
    ]
    t0.append(step_row(doc, "system_renderer", STR["renderer"], top + PITCH, [
        ("best", STR["auto"], op("==", api, "best")),
        ("gl", STR["opengl"], op("||", op("==", api, "gl"), op("==", api, "gl-module"))),
        ("vk", STR["vulkan"], op("==", api, "vulkan")),
        ("other", None, both(no(op("==", api, "best")), no(op("==", api, "gl")), no(op("==", api, "gl-module")), no(op("==", api, "vulkan")))),
    ], api_chain, EDITABLE))
    doc.bind("system_renderer-other.text", "system_renderer-other", "text", api)

    # Window Mode (Windowed / Borderless / Fullscreen / Exclusive)
    # Fullscreen takes precedence over borderless when fullscreenDesktop is off,
    # ensuring no (fs && bdl && !fsd) combination renders blank.
    fs = st("settings.draft.r_fullscreen")
    fsd = st("settings.draft.r_fullscreenDesktop")
    bdl = st("settings.draft.r_borderless")
    is_win = both(no(fs), no(bdl))
    is_bdl = both(no(fs), bdl)
    is_fs_desk = both(fs, fsd)
    is_fs_excl = both(fs, no(fsd))
    win_chain = [
        {"op": "if", "condition": is_win, "then": [edit(doc, "wmBdl", {"r_fullscreen": False, "r_borderless": True, "r_fullscreenDesktop": False})],
         "else": [{"op": "if", "condition": is_bdl, "then": [edit(doc, "wmFsDesk", {"r_fullscreen": True, "r_borderless": False, "r_fullscreenDesktop": True})],
                   "else": [{"op": "if", "condition": is_fs_desk, "then": [edit(doc, "wmFsExcl", {"r_fullscreen": True, "r_borderless": False, "r_fullscreenDesktop": False})],
                             "else": [edit(doc, "wmWin", {"r_fullscreen": False, "r_borderless": False, "r_fullscreenDesktop": False})]}]}]},
    ]
    t0.append(step_row(doc, "system_windowmode", STR["windowmode"], top + 2 * PITCH, [
        ("win", STR["windowed"], is_win),
        ("bdl", STR["borderless"], is_bdl),
        ("fsd", STR["fullscreen"], is_fs_desk),
        ("fse", STR["exclusive"], is_fs_excl),
    ], win_chain, EDITABLE))

    # Screen Size
    listed = both(st("settings.display.available"), fs, no(fsd), op(">", st("settings.display.mode.optionCount"), 0))
    size = step_row(doc, "system_size", STR["size"], top + 3 * PITCH, [("mode", None, listed), ("width", None, no(listed))],
                    [{"op": "action", "action": "modeNext"}], both(EDITABLE, listed))
    doc.bind("system_size-mode.text", "system_size-mode", "text",
             label_tree("settings.display.mode", st("settings.display.mode.selected"), 0, MODE_SLOTS - 1))
    doc.bind("system_size-width.text", "system_size-width", "text",
             {"op": "numberText", "args": [st("settings.draft.r_windowWidth")], "decimals": 0})
    height_node = label("system_size-height", PLACEHOLDER, {**box(266, 0, 52, 16), **typeface(FACE_BANK, 0.25, 16, token("text.value")),
                                                            **NO_POINTER, "display": keyword("none")})
    cross = vector("system_size-cross", {**box(258, 6, 4, 4), **NO_POINTER, "display": keyword("none")}, [
        path("a", [(0, 0), ({"fraction": 1}, {"fraction": 1})], closed=False, stroke=stroke(solid(token("text.value")), 1.2)),
        path("b", [({"fraction": 1}, 0), (0, {"fraction": 1})], closed=False, stroke=stroke(solid(token("text.value")), 1.2))])
    doc.bind("system_size-cross.display", "system_size-cross", "display", op("select", listed, "none", "block"))
    doc.bind("system_size-height.display", "system_size-height", "display", op("select", listed, "none", "block"))
    doc.bind("system_size-height.text", "system_size-height", "text",
             {"op": "numberText", "args": [st("settings.draft.r_windowHeight")], "decimals": 0})
    size["children"] += [height_node, cross]
    t0.append(size)

    # Refresh Rate
    ref_listed = both(listed, op(">", st("settings.display.refresh.optionCount"), 0))
    refresh = step_row(doc, "system_refresh", STR["refresh"], top + 4 * PITCH,
                       [("rate", None, ref_listed), ("auto", STR["auto"], no(ref_listed))],
                       [{"op": "action", "action": "refreshNext"}], both(EDITABLE, ref_listed))
    doc.bind("system_refresh-rate.text", "system_refresh-rate", "text",
             label_tree("settings.display.refresh", st("settings.display.refresh.selected"), 0, REFRESH_SLOTS - 1))
    t0.append(refresh)

    # Frame Rate Cap
    fps = st("settings.draft.com_maxfps")
    fps_steps = (0, 60, 120, 144, 165, 240)
    fps_chain = [edit(doc, "fps0", {"com_maxfps": 0})]
    for idx in range(len(fps_steps) - 2, -1, -1):
        nxt = fps_steps[idx + 1]
        fps_chain = [{"op": "if", "condition": op("==", fps, fps_steps[idx]), "then": [edit(doc, f"fps{nxt}", {"com_maxfps": nxt})], "else": fps_chain}]
    fps_row = step_row(doc, "system_framecap", STR["framecap"], top + 5 * PITCH,
                       [("unlim", STR["unlimited"], op("==", fps, 0)), ("num", None, op("!=", fps, 0))], fps_chain, EDITABLE)
    doc.bind("system_framecap-num.text", "system_framecap-num", "text", {"op": "numberText", "args": [fps], "decimals": 0})
    t0.append(fps_row)

    # Vertical Sync
    sync = st("settings.draft.r_swapInterval")
    t0.append(step_row(doc, "system_vsync", STR["vsync"], top + 6 * PITCH,
                       [("yes", STR["yes"], op("!=", sync, 0)), ("no", STR["no"], op("==", sync, 0))],
                       [{"op": "if", "condition": op("==", sync, 0), "then": [edit(doc, "vsyncOn", {"r_swapInterval": 1})],
                         "else": [edit(doc, "vsyncOff", {"r_swapInterval": 0})]}], EDITABLE))

    # Render Scale
    scale = st("settings.draft.r_screenFraction")
    scale_steps = (50, 75, 85, 100, 125, 150)
    scale_chain = [edit(doc, "scale50", {"r_screenFraction": 50})]
    for idx in range(len(scale_steps) - 2, -1, -1):
        nxt = scale_steps[idx + 1]
        scale_chain = [{"op": "if", "condition": op("==", scale, scale_steps[idx]),
                        "then": [edit(doc, f"scale{nxt}", {"r_screenFraction": nxt})], "else": scale_chain}]
    scale_row = step_row(doc, "system_renderscale", STR["renderscale"], top + 7 * PITCH, [("num", None, True)], scale_chain, EDITABLE)
    doc.bind("system_renderscale-num.text", "system_renderscale-num", "text", {"op": "numberText", "args": [scale], "decimals": 0})
    t0.append(scale_row)

    # Brightness
    brightness = system_slider_row(doc, "system_brightness", STR["brightness"], top + 8 * PITCH, "r_brightness",
                                   "settings.draft.r_brightness", 0.5, 2.0, 0.1, 1)
    doc.actions["system_brightnessSet"] = {"input": "number", "operation": "settings.system.edit", "arguments": {"r_brightness": {"input": "value"}}}
    doc.bind("system_brightness.enabled", "system_brightness", "enabled", EDITABLE)
    t0.append(brightness)

    # Antialiasing
    samples = st("settings.draft.r_multiSamples")
    aa_chain = [edit(doc, "aa0", {"r_multiSamples": 0})]
    for val, nxt in ((4, 8), (2, 4), (0, 2)):
        aa_chain = [{"op": "if", "condition": op("==", samples, val), "then": [edit(doc, f"aa{nxt}", {"r_multiSamples": nxt})], "else": aa_chain}]
    aa = step_row(doc, "system_aa", STR["aa"], top + 9 * PITCH,
                  [("off", STR["off"], op("==", samples, 0)), ("count", None, op("!=", samples, 0))], aa_chain,
                  both(EDITABLE, st("settings.msaaAvailable")))
    doc.bind("system_aa-count.text", "system_aa-count", "text", {"op": "numberText", "args": [samples], "decimals": 0})
    t0.append(aa)

    # --------------------------------------------------------- Tab 1: LIGHTING
    t1 = [
        flag_row(doc, "system_shadows", STR["shadows"], top, "r_shadows"),
        flag_row(doc, "system_shadowmaps", STR["shadowmaps"], top + PITCH, "r_useShadowMap"),
        flag_row(doc, "system_pointshadows", STR["pointshadows"], top + 2 * PITCH, "r_shadowMapPointLights"),
    ]
    # Shadow Filter (Hard / PCF / PCSS / Vogel PCF) — sets projected & point filter together
    fmode = st("settings.draft.r_shadowMapFilterMode")
    fchain = [
        {"op": "if", "condition": op("==", fmode, 0), "then": [edit(doc, "sf1", {"r_shadowMapFilterMode": 1, "r_shadowMapPointFilterMode": 1})],
         "else": [{"op": "if", "condition": op("==", fmode, 1), "then": [edit(doc, "sf2", {"r_shadowMapFilterMode": 2, "r_shadowMapPointFilterMode": 1})],
                   "else": [{"op": "if", "condition": op("==", fmode, 2), "then": [edit(doc, "sf3", {"r_shadowMapFilterMode": 3, "r_shadowMapPointFilterMode": 2})],
                             "else": [edit(doc, "sf0", {"r_shadowMapFilterMode": 0, "r_shadowMapPointFilterMode": 0})]}]}]},
    ]
    t1.append(step_row(doc, "system_shadowfilter", STR["shadowfilter"], top + 3 * PITCH, [
        ("hard", STR["hard"], op("==", fmode, 0)),
        ("pcf", STR["pcf"], op("==", fmode, 1)),
        ("pcss", STR["pcss"], op("==", fmode, 2)),
        ("vogel", STR["vogel"], op("==", fmode, 3)),
    ], fchain, EDITABLE))

    # Shadow Resolution (512 / 1024 / 2048 / 4096)
    sres = st("settings.draft.r_shadowMapSize")
    sres_steps = (512, 1024, 2048, 4096)
    sres_chain = [edit(doc, "sres512", {"r_shadowMapSize": 512})]
    for idx in range(len(sres_steps) - 2, -1, -1):
        nxt = sres_steps[idx + 1]
        sres_chain = [{"op": "if", "condition": op("==", sres, sres_steps[idx]),
                       "then": [edit(doc, f"sres{nxt}", {"r_shadowMapSize": nxt})], "else": sres_chain}]
    sres_row = step_row(doc, "system_shadowres", STR["shadowres"], top + 4 * PITCH, [("num", None, True)], sres_chain, EDITABLE)
    doc.bind("system_shadowres-num.text", "system_shadowres-num", "text", {"op": "numberText", "args": [sres], "decimals": 0})
    t1.append(sres_row)

    t1.append(flag_row(doc, "system_selfshadow", STR["selfshadow"], top + 5 * PITCH, "r_shadowMapCharacterSelfShadow"))
    t1.append(flag_row(doc, "system_specular", STR["specular"], top + 6 * PITCH, "r_skipSpecular", inverse=True))
    t1.append(flag_row(doc, "system_bump", STR["bump"], top + 7 * PITCH, "r_skipBump", inverse=True))

    # Anisotropic Filtering (Off=1 / 2 / 4 / 8 / 16)
    aniso = st("settings.draft.image_anisotropy")
    aniso_steps = (1, 2, 4, 8, 16)
    aniso_chain = [edit(doc, "aniso1", {"image_anisotropy": 1})]
    for idx in range(len(aniso_steps) - 2, -1, -1):
        nxt = aniso_steps[idx + 1]
        aniso_chain = [{"op": "if", "condition": op("==", aniso, aniso_steps[idx]),
                        "then": [edit(doc, f"aniso{nxt}", {"image_anisotropy": nxt})], "else": aniso_chain}]
    aniso_row = step_row(doc, "system_aniso", STR["anisotropy"], top + 8 * PITCH,
                         [("off", STR["off"], op("<=", aniso, 1)), ("num", None, op(">", aniso, 1))], aniso_chain, EDITABLE)
    doc.bind("system_aniso-num.text", "system_aniso-num", "text", {"op": "numberText", "args": [aniso], "decimals": 0})
    t1.append(aniso_row)

    # ---------------------------------------------------------- Tab 2: POST FX
    # Ambient Occlusion (Off / SSAO / HBAO / GTAO)
    ao_on = st("settings.draft.r_ssao")
    ao_m = st("settings.draft.r_ssaoMethod")
    ao_chain = [
        {"op": "if", "condition": no(ao_on), "then": [edit(doc, "aoSsao", {"r_ssao": True, "r_ssaoMethod": 0})],
         "else": [{"op": "if", "condition": op("==", ao_m, 0), "then": [edit(doc, "aoHbao", {"r_ssao": True, "r_ssaoMethod": 1})],
                   "else": [{"op": "if", "condition": op("==", ao_m, 1), "then": [edit(doc, "aoGtao", {"r_ssao": True, "r_ssaoMethod": 2})],
                             "else": [edit(doc, "aoOff", {"r_ssao": False, "r_ssaoMethod": 0})]}]}]},
    ]
    t2 = [
        step_row(doc, "system_ao", STR["ao"], top, [
            ("off", STR["off"], no(ao_on)),
            ("ssao", STR["ssao"], both(ao_on, op("==", ao_m, 0))),
            ("hbao", STR["hbao"], both(ao_on, op("==", ao_m, 1))),
            ("gtao", STR["gtao"], both(ao_on, op(">=", ao_m, 2))),
        ], ao_chain, EDITABLE),
        flag_row(doc, "system_bloom", STR["bloom"], top + PITCH, "r_bloom"),
        flag_row(doc, "system_motionblur", STR["motionblur"], top + 2 * PITCH, "r_motionBlur"),
        flag_row(doc, "system_dof", STR["dof"], top + 3 * PITCH, "r_depthOfField"),
        player_enum_row(doc, "system_hdroutput", STR["hdroutput"], top + 4 * PITCH, "r_hdrOutput",
                        [(0, STR["off"]), (1, STR["yes"])], initial=0),
    ]
    # HDR Peak Brightness (0=Auto, 400, 600, 800, 1000, 1500, 2000, 4000)
    doc.state["cvar.r_hdrOutputPeak"] = {"type": "number", "initial": 0, "cvar": "r_hdrOutputPeak"}
    hp = st("cvar.r_hdrOutputPeak")
    hp_steps = (0, 400, 600, 800, 1000, 1500, 2000, 4000)
    hp_chain = [player_set(doc, "hp0", "r_hdrOutputPeak", 0)]
    for idx in range(len(hp_steps) - 2, -1, -1):
        nxt = hp_steps[idx + 1]
        hp_chain = [{"op": "if", "condition": op("==", hp, hp_steps[idx]),
                     "then": [player_set(doc, f"hp{nxt}", "r_hdrOutputPeak", nxt)], "else": hp_chain}]
    hp_row = step_row(doc, "system_hdrpeak", STR["hdrpeak"], top + 5 * PITCH,
                      [("auto", STR["auto"], op("==", hp, 0)), ("num", None, op("!=", hp, 0))], hp_chain, True)
    doc.bind("system_hdrpeak-num.text", "system_hdrpeak-num", "text", {"op": "numberText", "args": [hp], "decimals": 0})
    t2.append(hp_row)

    # HDR Paper White (0=Auto, 80, 120, 160, 200, 250, 300, 400)
    doc.state["cvar.r_hdrOutputPaperWhite"] = {"type": "number", "initial": 0, "cvar": "r_hdrOutputPaperWhite"}
    hw = st("cvar.r_hdrOutputPaperWhite")
    hw_steps = (0, 80, 120, 160, 200, 250, 300, 400)
    hw_chain = [player_set(doc, "hw0", "r_hdrOutputPaperWhite", 0)]
    for idx in range(len(hw_steps) - 2, -1, -1):
        nxt = hw_steps[idx + 1]
        hw_chain = [{"op": "if", "condition": op("==", hw, hw_steps[idx]),
                     "then": [player_set(doc, f"hw{nxt}", "r_hdrOutputPaperWhite", nxt)], "else": hw_chain}]
    hw_row = step_row(doc, "system_hdrpaper", STR["hdrpaper"], top + 6 * PITCH,
                      [("auto", STR["auto"], op("==", hw, 0)), ("num", None, op("!=", hw, 0))], hw_chain, True)
    doc.bind("system_hdrpaper-num.text", "system_hdrpaper-num", "text", {"op": "numberText", "args": [hw], "decimals": 0})
    t2.append(hw_row)

    t2.append(player_enum_row(doc, "system_stereo3d", STR["stereo3d"], top + 7 * PITCH, "r_stereo3D",
                              [(0, STR["off"]), (1, STR["sbs"]), (3, STR["tb"]), (4, STR["anaglyph"]), (5, STR["interlaced"])], initial=0))
    t2.append(player_flag_row(doc, "system_adaptive", "#str_235158", top + 8 * PITCH, "r_shadowMapAdaptiveResolution", initial=True))

    # ----------------------------------------------------- Tab 3: EXPERIMENTAL
    t3 = [
        player_enum_row(doc, "system_raytracing", STR["raytracing"], top, "r_rayTracing",
                        [(0, STR["off"]), (1, STR["hybrid"]), (2, STR["pathtraced"])], initial=0),
        player_enum_row(doc, "system_md5subdiv", STR["md5subdiv"], top + PITCH, "r_md5Subdivision",
                        [(0, STR["off"]), (1, STR["medium"]), (2, STR["high"])], initial=0),
        player_flag_row(doc, "system_volumetrics", STR["volumetrics"], top + 2 * PITCH, "r_rendererFroxelVolumetrics"),
        player_flag_row(doc, "system_ssr", STR["ssr"], top + 3 * PITCH, "r_rendererSSR"),
        player_flag_row(doc, "system_ssgi", STR["ssgi"], top + 4 * PITCH, "r_rendererSSGI"),
        player_flag_row(doc, "system_dynres", STR["dynres"], top + 5 * PITCH, "r_rendererDynamicResolution"),
        player_flag_row(doc, "system_gpuskin", STR["gpuskin"], top + 6 * PITCH, "r_gpuSkinning"),
        label("system-exp-note", STR["exp.note"], {**box(ROW_LEFT, top + 7 * PITCH + 6, ROW_W, 50),
                                                   **typeface(FACE_BANK, 0.22, 12, token("text.dim"), "left"),
                                                   "white-space": keyword("normal"), **NO_POINTER}),
    ]

    # ------------------------------------------------------------ Tab 4: AUDIO
    doc.state["cvar.s_volume_dB"] = {"type": "number", "initial": -6, "cvar": "s_volume_dB"}
    doc.state["cvar.s_musicVolume"] = {"type": "number", "initial": 1, "cvar": "s_musicVolume"}
    doc.state["cvar.s_dialogueVolume"] = {"type": "number", "initial": 1, "cvar": "s_dialogueVolume"}
    t4 = [
        system_slider_row(doc, "system_volume", STR["volume"], top, "s_volume_dB", "cvar.s_volume_dB", -40, 0, 1, 0),
        system_slider_row(doc, "system_music", STR["music"], top + PITCH, "s_musicVolume", "cvar.s_musicVolume", 0, 1, 0.05, 2),
        system_slider_row(doc, "system_voice", STR["voice"], top + 2 * PITCH, "s_dialogueVolume", "cvar.s_dialogueVolume", 0, 1, 0.05, 2),
        player_flag_row(doc, "system_reverse", STR["reverse"], top + 3 * PITCH, "s_reverse"),
        flag_row(doc, "system_reverb", STR["reverb"], top + 4 * PITCH, "s_useEAXReverb"),
        player_enum_row(doc, "system_hrtf", STR["hrtf"], top + 5 * PITCH, "s_openALHRTF",
                        [(0, STR["auto"]), (1, STR["off"]), (2, STR["yes"])], initial=1),
        draft_enum_row(doc, "system_speakers", STR["speakers"], top + 6 * PITCH, "s_numberOfSpeakers",
                       [(0, STR["auto"]), (2, STR["stereo"]), (6, STR["surround"])]),
        player_flag_row(doc, "system_retailupsample", STR["retailupsample"], top + 7 * PITCH, "s_retailUpsampling"),
    ]

    for idx, rows in enumerate((t0, t1, t2, t3, t4)):
        holder = group(f"system-rows-{idx}", {**absolute(left=0, top=0, height=0), "width": length(100, "%"),
                                              "display": keyword("block" if idx == 0 else "none")}, rows)
        doc.bind(f"system-rows-{idx}.display", f"system-rows-{idx}", "display", op("select", op("==", st("system.tab"), idx), "block", "none"))
        content.append(holder)

    # Service status line
    status = label("system-status", STR["ready"], {**box(128, 306, ROW_W, 28), **typeface(FACE_BANK, 0.24, 12, token("text.dim"), "center"),
                                                   **NO_POINTER, "overflow": keyword("hidden"), "white-space": keyword("normal")})
    doc.bind("system-status.text", "system-status", "text", st("settings.message"))
    content.append(status)

    # APPLY CHANGES bar in the plate's notch
    doc.events["apply"] = [{"op": "if", "condition": st("settings.canApply"), "then": [{"op": "action", "action": "apply"}]}]
    bar = apply_bar(doc, STR["apply"], 267, STR["apply.hint"], "apply")
    doc.bind("page_apply.enabled", "page_apply", "enabled", both(st("settings.canApply"), no(st("settings.confirmationVisible"))))

    # Display keep/revert confirmation dialog
    remaining = label("confirmModal-remaining", PLACEHOLDER, {**box(30, 60, 300, 20), **typeface(FACE_BANK, 0.25, 20, token("text.value"), "center")})
    doc.bind("confirmModal-remaining.text", "confirmModal-remaining", "text", {"op": "numberText", "args": [st("settings.remaining")], "decimals": 0})
    doc.events["confirmationBack"] = [{"op": "if", "condition": st("settings.canRevert"), "then": [{"op": "action", "action": "revert"}]}]
    confirm = dialog(doc, "confirmModal", STR["keep.title"], STR["keep.title"], [
        ("settings_keep", STR["keep"], 20, "keep", None, None), ("settings_retry", STR["retry"], 134, "retry", None, None),
        ("settings_revert", STR["revert"], 248, "revert", None, None)], initial="settings_revert", back="confirmationBack",
        animate=False, contents=[remaining], button_face=FACE_BANK)
    doc.bind("settings_keep.enabled", "settings_keep", "enabled", st("settings.canConfirm"))
    doc.bind("settings_revert.enabled", "settings_revert", "enabled", st("settings.canRevert"))
    nodes = {node["id"]: node for node in walk(confirm)}
    nodes["settings_retry"]["properties"]["display"] = keyword("none")
    doc.bind("settings_retry.display", "settings_retry", "display", op("select", st("settings.canRetry"), "block", "none"))

    # Discard changes dialog
    question = label("discardModal-body", STR["discard.title"], {**box(30, 44, 300, 30), **typeface(FACE_BANK, 0.25, 15, token("text.active")),
                                                                 "white-space": keyword("normal")})
    discard = dialog(doc, "discardModal", STR["title"], STR["discard.title"], [
        ("discard_yes", STR["discard"], 44, None, "discard", None), ("discard_no", STR["keep.editing"], 196, None, "continueEditing", None)],
        initial="discard_no", back="continueEditing", animate=False, contents=[question], button_width=124.0, button_face=FACE_BANK)
    for ident, shown in (("confirmModal", st("settings.confirmationVisible")),
                         ("discardModal", both(st("page.discardVisible"), no(st("settings.confirmationVisible"))))):
        doc.bindings = [binding for binding in doc.bindings if binding["id"] not in (f"{ident}.display", f"{ident}-contents.display")]
        doc.bind(f"{ident}.display", ident, "display", op("select", shown, "block", "none"))
        nodes = {node["id"]: node for node in walk(confirm if ident == "confirmModal" else discard)}
        nodes[f"{ident}-contents"]["properties"]["display"] = keyword("block")
        for event in (f"{ident}Show", f"{ident}Hide"):
            doc.events.pop(event, None)
        for key in (f"{ident}.visible", f"{ident}.contents"):
            doc.state.pop(key, None)
    hide = {"op": "setState", "values": {"page.discardVisible": False}}
    doc.events["continueEditing"] = [hide, {"op": "action", "action": "soundBack"}]
    doc.events["discard"] = [{"op": "if", "condition": both(st("page.discardVisible"), no(st("settings.busy"))),
                              "then": [{"op": "action", "action": "cancel"}, hide, {"op": "call", "event": "pageClose"}]}]
    idle = both(no(st("settings.busy")), op("||", op("==", st("settings.phase"), 0), op("==", st("settings.phase"), 1)))
    doc.events["onBack"] = [{"op": "if", "condition": st("page.discardVisible"), "then": [{"op": "call", "event": "continueEditing"}], "else": [
        {"op": "if", "condition": idle, "then": [
            {"op": "if", "condition": st("settings.dirty"), "then": [{"op": "setState", "values": {"page.discardVisible": True}},
                                                                      {"op": "action", "action": "soundForward"}],
             "else": [{"op": "action", "action": "cancel"}, {"op": "call", "event": "pageClose"}]}]}]}]

    add_tab_cycle_events(doc, "system.tab", [(idx, f"systemTab{idx}") for idx in range(5)],
                         guard=both(no(st("settings.confirmationVisible")), no(st("page.discardVisible"))))
    document = page_frame(doc, page_shell(doc, SYSTEM_PLATE, BRIDGE, FLAIRS), content, bar, [confirm, discard], on_canvas=True,
                          content_box=(165, 30, 456, 370), back="dismiss", initial_focus="system_tab_0")
    document["events"]["onActivate"] = [{"op": "action", "action": "begin"}, {"op": "setState", "values": {"page.discardVisible": False}},
                                        *document["events"]["onActivate"]]
    doc.state["page.ingame"] = {"type": "boolean", "initial": False}
    for node in walk(document["root"]):
        if node["id"] in ("plate-bridge", "plate-bridge-flash", "plate-flair", "plate-flair-flash", "edge-glow", "hint-line"):
            node["properties"]["display"] = keyword("block")
            doc.bind(f"{node['id']}.display", node["id"], "display", op("select", st("page.ingame"), "none", "block"))
    shape = [(483, 397) if point == (475, 372) else (284, 397) if point == (292, 372) else point for point in SYSTEM_PLATE]
    xs, ys = [x for x, _ in shape], [y for _, y in shape]
    backing = vector("plate-ingame", {**box(min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)), **NO_POINTER, "display": keyword("none")},
                     [path("backing", [(U * (x - min(xs)), U * (y - min(ys))) for x, y in shape], fill=solid(rgb("#000000", 0.6)))])
    doc.bind("plate-ingame.display", "plate-ingame", "display", op("select", both(st("page.ingame"), st("page.shown")), "block", "none"))
    canvas = next(node for node in walk(document["root"]) if node["id"] == "canvas")
    canvas["children"].insert(next(index for index, node in enumerate(canvas["children"]) if node["id"] == "plate-body"), backing)
    return document
