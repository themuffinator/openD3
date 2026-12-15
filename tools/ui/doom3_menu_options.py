#!/usr/bin/env python3
"""openD3's retained CONTROLS and GAME OPTIONS pages (roadmap MENU-02, MENU-03, UserStorage Phase 2).

Sections 6.6, 6.7 and 9.3 of docs/dev/ui-visual-design.md: settings sit on
black row plates with one chamfered corner; a label is right-aligned to a
gutter and its value is bare text that steps on a click; the one drawn input
is the slider, a ticked ruler with a 4 x 8 u thumb. Each page's plate carries
its apply bar in a notch.

CONTROLS preserves Doom 3's 43 key bindings across its four binding categories
(MOVEMENT, WEAPONS, ATTACK/LOOK, OTHER) and adds MOUSE and CONTROLLER tabs.
GAME OPTIONS offers GAMEPLAY (FOV, player shadow, comfort view kick & screen
shake, auto-skip cinematics, stock toggles) and FILES & STORAGE (screenshot
format TGA/PNG/JPG, capture options, and the UserStorage Phase 2 modal with
native folder pickers, cache clearing and direct folder shortcuts).

build_doom3_menus.py writes the documents.
"""

from __future__ import annotations

from doom3_menu_kit import (
    FACE_BANK, FACE_DEFAULT, FULL, NO_POINTER, U, Document, add_tab_cycle_events, absolute, box, colour, dialog, group,
    item_outline, keyword, label, length, nav_button, number, path, rgb, solid, stroke, token, track, typeface, vector,
)
from doom3_menu_pages import EDGE, PLACEHOLDER, WHOLE, glow_button, name_field, page_frame, page_shell, title_and_rule
from doom3_menu_prompts import KEY_DEL, STANDARD, VERB_CLEAR

STR = {
    "controls": "#str_02164", "game": "#str_02129", "apply": "#str_04062", "controls.apply.hint": "#str_04063",
    "game.apply.hint": "#str_04073", "action": "#str_02098", "keys": "#str_02099", "waiting": "#str_07000",
    "yes": "#str_00836", "no": "#str_00837", "off": "#str_00641",
    "done": "#str_232772", "browse": "#str_235126", "open": "#str_234165",
    "tab.mouse": "#str_231777", "tab.controller": "#str_229924",
    "tab.gameplay": "#str_235117", "tab.storage": "#str_234200", "tab.subtitles": "#str_232554",
    "low": "#str_235160", "standard": "#str_231980", "high": "#str_235137",
    "invert.v": "#str_235120", "invert.h": "#str_235121", "invert.both": "#str_235122",
    "layout.custom": "#str_233303", "layout.classic": "#str_235144", "layout.bumper": "#str_235145",
    "layout.left": "#str_235146", "layout.right": "#str_235147",
    "fmt.tga": "#str_235138", "fmt.png": "#str_235139", "fmt.jpg": "#str_235140",
    "storage.pictures": "#str_235141", "storage.savefolder": "#str_235142", "storage.videos": "#str_235143",
    "storage.custom": "#str_233303",
}

# The stock page's four categories and their rows: (label, binding).
# BINDINGS matches RETAINED_CONTROLS_BINDINGS in src/framework/Session_menu.cpp in exact order.
CATEGORIES = (
    ("#str_02091", (("#str_02100", "_forward"), ("#str_02101", "_back"), ("#str_02102", "_moveLeft"), ("#str_02103", "_moveRight"),
                    ("#str_02104", "_moveUp"), ("#str_02105", "_moveDown"), ("#str_02106", "_left"), ("#str_02107", "_right"),
                    ("#str_02108", "_strafe"), ("#str_02109", "_speed"))),
    ("#str_02092", (("#str_00242", "_impulse1"), ("#str_00243", "_impulse2"), ("#str_01378", "_impulse3"), ("#str_01421", "_impulse4"),
                    ("#str_01422", "_impulse5"), ("#str_01423", "_impulse6"), ("#str_02110", "_impulse7"), ("#str_00249", "_impulse8"),
                    ("#str_02111", "_impulse9"), ("#str_01425", "_impulse10"), ("#str_02021", "_impulse0"), ("#str_02024", "_impulse11"))),
    ("#str_02094", (("#str_02112", "_attack"), ("#str_02113", "_impulse15"), ("#str_02114", "_impulse14"), ("#str_02115", "_impulse13"),
                    ("#str_02116", "_lookUp"), ("#str_02117", "_lookDown"), ("#str_02118", "_mlook"), ("#str_02119", "_impulse18"),
                    ("#str_02120", "_zoom"), ("#str_04066", "_impulse19"))),
    ("#str_04064", (("#str_04067", "savegame quick"), ("#str_04068", "loadgame quick"), ("#str_04069", "screenshot"),
                    ("#str_02068", "clientMessageMode"), ("#str_02122", "clientMessageMode 1"), ("#str_04070", "_impulse20"),
                    ("#str_02125", "_impulse22"), ("#str_02126", "_impulse17"), ("#str_02127", "_impulse28"), ("#str_02128", "_impulse29"),
                    ("#str_04071", "clientDropWeapon"))),
)
BINDINGS = tuple(binding for _heading, rows in CATEGORIES for _label, binding in rows)

CONTROLS_PLATE = [(183, 46), (596, 46), (628, 78), (628, 365), (606, 387), (490, 387), (475, 372), (292, 372), (277, 387), (193, 387),
                  (161, 355), (161, 68)]
GAME_PLATE = [(183, 46), (596, 46), (628, 78), (628, 365), (606, 387), (490, 387), (475, 372), (292, 372), (277, 387), (193, 387),
              (161, 355), (161, 68)]
BRIDGE = [(136, 389), (202, 389), (218, 405), (152, 405)]
FLAIRS = [[(152, 215), (159, 208), (159, 271), (152, 271)], [(215, 389), (227, 389), (234, 396), (208, 396)]]


def row_plate(ident: str, width: float) -> dict:
    rim = [(U * 1, U * 1), (U * (width - 5.4), U * 1), (U * (width - 1), U * 5.4), (U * (width - 1), U * 15), (U * 1, U * 15)]
    return vector(f"{ident}-plate", {**FULL, **NO_POINTER}, [
        path("plate", item_outline(width, 16), fill=solid(rgb("#000000", 0.6))),
        path("rim", rim, stroke=stroke(solid(rgb("#000000", 0.33)), U * 2, minimum=1))])


def row_label(ident: str, key: str, left: float, width: float, align: str) -> dict:
    return label(f"{ident}-label", key, {**box(left, 0, width, 16), **typeface(FACE_BANK, 0.25, 16, token("text.active"), align),
                                         "overflow": keyword("hidden"), **NO_POINTER})


def value_states(doc: Document, ident: str, nodes: tuple) -> dict:
    rest, lit = colour(token("text.value")), colour(token("text.active"))
    return doc.states(ident, [(node, "color", {"default": rest, "hover": lit, "disabled": colour(token("text.dim"))}, 50, 100) for node in nodes])


def choice_row(doc: Document, ident: str, key: str, top: float, cvar: str, on_value, off_value, is_on: dict,
               left: float = 20.0, width: float = 300.0) -> dict:
    for name, value in (("On", on_value), ("Off", off_value)):
        doc.actions[f"{ident}{name}"] = {"operation": "settings.player.set", "arguments": {"cvar": cvar, "value": value}}
    doc.events[f"{ident}Step"] = [{"op": "if", "condition": is_on, "then": [{"op": "action", "action": f"{ident}Off"}],
                                   "else": [{"op": "action", "action": f"{ident}On"}]}]
    face = typeface(FACE_BANK, 0.25, 16, token("text.value"))
    val_x = width - 102.0
    yes = label(f"{ident}-yes", STR["yes"], {**box(val_x, 0, 96, 16), **face, **NO_POINTER, "display": keyword("none")})
    no = label(f"{ident}-no", STR["no"], {**box(val_x, 0, 96, 16), **face, **NO_POINTER, "display": keyword("block")})
    doc.bind(f"{ident}-yes.display", f"{ident}-yes", "display", {"op": "select", "args": [is_on, "block", "none"]})
    doc.bind(f"{ident}-no.display", f"{ident}-no", "display", {"op": "select", "args": [is_on, "none", "block"]})
    ids = value_states(doc, ident, (f"{ident}-yes", f"{ident}-no"))
    return group(ident, box(left, top, width, 16), [row_plate(ident, width), row_label(ident, key, 4, val_x - 20.0, "right"), yes, no],
                 control={"role": "button", "label": key, "event": f"{ident}Step", "states": ids})


def enum_row(doc: Document, ident: str, key: str, top: float, cvar: str, choices: list[tuple], initial=0,
             left: float = 130.0, width: float = 320.0) -> dict:
    doc.state[f"cvar.{cvar}"] = {"type": "number", "initial": initial, "cvar": cvar}
    val = {"state": f"cvar.{cvar}"}
    chain = [{"op": "action", "action": f"{ident}V0"}]
    doc.actions[f"{ident}V0"] = {"operation": "settings.player.set", "arguments": {"cvar": cvar, "value": choices[0][0]}}
    for idx in range(len(choices) - 2, -1, -1):
        nxt = choices[idx + 1][0]
        doc.actions[f"{ident}V{idx + 1}"] = {"operation": "settings.player.set", "arguments": {"cvar": cvar, "value": nxt}}
        chain = [{"op": "if", "condition": {"op": "==", "args": [val, choices[idx][0]]},
                  "then": [{"op": "action", "action": f"{ident}V{idx + 1}"}], "else": chain}]
    doc.events[f"{ident}Step"] = chain
    val_x = width - 122.0
    face = typeface(FACE_BANK, 0.25, 16, token("text.value"))
    nodes = []
    for i, (v, text_key) in enumerate(choices):
        node = label(f"{ident}-v{i}", text_key or PLACEHOLDER, {**box(val_x, 0, 116, 16), **face, **NO_POINTER,
                                                                "display": keyword("none"), "overflow": keyword("hidden")})
        doc.bind(f"{ident}-v{i}.display", f"{ident}-v{i}", "display",
                 {"op": "select", "args": [{"op": "==", "args": [val, v]}, "block", "none"]})
        nodes.append(node)
    ids = value_states(doc, ident, tuple(n["id"] for n in nodes))
    return group(ident, box(left, top, width, 16), [row_plate(ident, width), row_label(ident, key, 4, val_x - 16.0, "right"), *nodes],
                 control={"role": "button", "label": key, "event": f"{ident}Step", "states": ids})


def slider_row(doc: Document, ident: str, key: str, top: float, cvar: str, state: str, minimum: float, maximum: float, step: float,
               decimals: int, left: float = 20.0, width: float = 300.0) -> dict:
    doc.actions[f"{ident}Set"] = {"operation": "settings.player.set", "input": "number",
                                  "arguments": {"cvar": cvar, "value": {"input": "value"}}}
    ruler = token("text.value", 0.5)
    ticks = [path("base", [(0, U * 8.5), (U * 71, U * 8.5), (U * 71, U * 9), (0, U * 9)], fill=solid(token("text.value", 0.2)))]
    for index in range(8):
        x, height = 10 * index, 2 + index
        ticks.append(path(f"major{index}", [(U * x, U * (9 - height)), (U * (x + 1), U * (9 - height)), (U * (x + 1), U * 9), (U * x, U * 9)],
                          fill=solid(ruler)))
        if index < 7:
            ticks.append(path(f"minor{index}", [(U * (x + 5), U * 6.5), (U * (x + 6), U * 6.5), (U * (x + 6), U * 9), (U * (x + 5), U * 9)],
                              fill=solid(token("text.value", 0.15))))
    thumb_ink = vector(f"{ident}-thumb-ink", {**FULL, **NO_POINTER}, [
        path("centre", WHOLE, fill=solid([1, 1, 1, 0.4])),
        path("outline", [(0.75, 0.75), ({"fraction": 1, "dp": -0.75}, 0.75), ({"fraction": 1, "dp": -0.75}, {"fraction": 1, "dp": -0.75}),
                         (0.75, {"fraction": 1, "dp": -0.75})], stroke=stroke(solid([1, 1, 1, 1]), U, minimum=1))])
    track_x = width - 118.0
    track_node = group(f"{ident}-track", box(track_x, 3.5, 71, 9), [
        vector(f"{ident}-ruler", {**FULL, **NO_POINTER}, ticks),
        group(f"{ident}-fill", absolute(left=0, top=0, width=0, height=U * 9)),
        group(f"{ident}-thumb", absolute(left=0, top=U * 0.5, width=U * 4, height=U * 8), [thumb_ink])])
    value = label(f"{ident}-value", PLACEHOLDER, {**box(track_x + 76.0, 0, 38, 16), **typeface(FACE_BANK, 0.25, 16, token("text.value"), "right"),
                                                  **NO_POINTER})
    ids = value_states(doc, ident, (f"{ident}-value",))
    return group(ident, box(left, top, width, 16), [row_plate(ident, width), row_label(ident, key, 4, track_x - 14.0, "right"), track_node, value],
                 control={"role": "slider", "label": key, "action": f"{ident}Set", "value": {"state": state}, "states": ids,
                          "minimum": minimum, "maximum": maximum, "step": step, "decimals": decimals, "orientation": "horizontal",
                          "parts": {"track": f"{ident}-track", "fill": f"{ident}-fill", "thumb": f"{ident}-thumb", "value": f"{ident}-value"}})


def apply_bar(doc: Document, key: str, cell_left: float, hint: str, event: str = "pageClose") -> dict:
    band = [(U * 26, U * 6), (U * 207, U * 6), (U * 226, U * 27), (U * 7, U * 27)]
    inset = [(U * 29, U * 8), (U * 204, U * 8), (U * 219, U * 25), (U * 14, U * 25)]
    return nav_button(doc, "page_apply", key, box(cell_left, 369, 233, 32), event=event, hint=hint, band=band, inset=inset)


# ------------------------------------------------------------------- CONTROLS

def bind_row(doc: Document, row: int, key: str, top: float) -> dict:
    ident, state = f"controls_bind_{row}", f"controls.{row}.keys"
    doc.state[state] = {"type": "string", "initial": "", "keyBinding": BINDINGS[row]}
    waiting = {"op": "==", "args": [{"state": "controls.capture"}, row]}
    keys = label(f"{ident}-keys", PLACEHOLDER, {**box(121, 0, 195, 16), **typeface(FACE_BANK, 0.25, 16, token("text.value")), "overflow": keyword("hidden"),
                                                **NO_POINTER, "display": keyword("block")})
    doc.bind(f"{ident}-keys.text", f"{ident}-keys", "text", {"state": state})
    doc.bind(f"{ident}-keys.display", f"{ident}-keys", "display", {"op": "select", "args": [waiting, "none", "block"]})
    asking = label(f"{ident}-waiting", STR["waiting"], {**box(121, 0, 195, 16), **typeface(FACE_BANK, 0.25, 16, token("text.active")), **NO_POINTER,
                                                         "display": keyword("none")})
    doc.bind(f"{ident}-waiting.display", f"{ident}-waiting", "display", {"op": "select", "args": [waiting, "block", "none"]})
    ids = value_states(doc, ident, (f"{ident}-keys",))
    return group(ident, box(130, top, 320, 16), [row_plate(ident, 320), row_label(ident, key, 6, 112, "left"), keys, asking],
                 control={"role": "button", "label": key, "action": "controlsBind", "states": ids})


def category_tab(doc: Document, prefix: str, state_key: str, index: int, key: str, flash_timeline: bool = False) -> dict:
    ident = f"{prefix}_tab_{index}"
    chosen = {"op": "==", "args": [{"state": state_key}, index]}
    hot = vector(f"{ident}-hot", {**FULL, **NO_POINTER, "opacity": number(0)}, [path("plate", WHOLE, fill=solid(token("chrome.line", 0.3)))])
    idle = label(f"{ident}-label", key, {**FULL, **typeface(FACE_DEFAULT, 0.20, 14, token("text.action"), "right"), **NO_POINTER})
    open_label = label(f"{ident}-open", key, {**FULL, **typeface(FACE_DEFAULT, 0.20, 14, token("text.active"), "right"), **NO_POINTER,
                                               "display": keyword("none")})
    doc.bind(f"{ident}-open.display", f"{ident}-open", "display", {"op": "select", "args": [chosen, "block", "none"]})
    ids = doc.states(ident, [
        (f"{ident}-hot", "opacity", {"default": number(0), "hover": number(1)}, 200, 400),
        (f"{ident}-label", "color", {"default": colour(token("text.action")), "hover": colour(token("text.active"))}, 200, 200),
    ])
    ev = [{"op": "setState", "values": {state_key: index}}, {"op": "action", "action": "soundForward"}]
    if flash_timeline:
        ev.append({"op": "playTimeline", "timeline": f"controlsFlash{index}"})
    doc.events[f"{prefix}Tab{index}"] = ev
    return group(ident, box(0, 50 + 20 * index, 122, 14), [hot, idle, open_label],
                 control={"role": "button", "label": key, "event": f"{prefix}Tab{index}", "states": ids})


def controls_document() -> dict:
    """The CONTROLS page: four stock binding tabs plus MOUSE and CONTROLLER tabs."""
    doc = Document("opend3.controls")
    doc.state.update({"controls.capture": {"type": "number", "initial": -1}, "controls.touchLayout": {"type": "boolean", "initial": False},
                      "controls.tab": {"type": "number", "initial": 0}})
    for verb in ("controlsBind", "controlsClear", "controlsBack", "soundForward"):
        doc.session(verb)
    content = [*title_and_rule("controls", STR["controls"], 448)]
    is_bind_tab = {"op": "<", "args": [{"state": "controls.tab"}, len(CATEGORIES)]}
    cap_act = label("controls-caption-action", STR["action"], {**box(136, 34, 110, 12), **typeface(FACE_BANK, 0.25, 12, token("text.value")), **NO_POINTER, "display": keyword("block")})
    cap_key = label("controls-caption-keys", STR["keys"], {**box(251, 34, 195, 12), **typeface(FACE_BANK, 0.25, 12, token("text.value")), **NO_POINTER, "display": keyword("block")})
    doc.bind("controls-caption-action.display", "controls-caption-action", "display", {"op": "select", "args": [is_bind_tab, "block", "none"]})
    doc.bind("controls-caption-keys.display", "controls-caption-keys", "display", {"op": "select", "args": [is_bind_tab, "block", "none"]})
    content += [cap_act, cap_key]

    row = 0
    for index, (heading, rows) in enumerate(CATEGORIES):
        content.append(category_tab(doc, "controls", "controls.tab", index, heading, flash_timeline=True))
        built = []
        for position, (key, _binding) in enumerate(rows):
            built.append(bind_row(doc, row, key, 48 + 23 * position))
            row += 1
        holder = group(f"controls-rows-{index}", {**absolute(left=0, top=0, height=0), "width": length(100, "%"), "display": keyword("none")}, built)
        doc.bind(f"controls-rows-{index}.display", f"controls-rows-{index}", "display",
                 {"op": "select", "args": [{"op": "==", "args": [{"state": "controls.tab"}, index]}, "block", "none"]})
        content.append(holder)

    # Tab 4: MOUSE
    content.append(category_tab(doc, "controls", "controls.tab", 4, STR["tab.mouse"]))
    for cvar, init in (("sensitivity", 5), ("m_smooth", 1), ("m_filter", 0), ("cl_mouseAccel", 0)):
        doc.state[f"cvar.{cvar}"] = {"type": "number", "initial": init, "cvar": cvar}
    for cvar in ("in_freeLook", "in_toggleCrouch", "in_toggleZoom", "in_alwaysRun", "in_presentationView"):
        doc.state[f"cvar.{cvar}"] = {"type": "boolean", "initial": False, "cvar": cvar}
    mouse_rows = [
        enum_row(doc, "ctrl_invert", "#str_229933", 48, "m_invertLook",
                 [(0, STR["off"]), (1, STR["invert.v"]), (2, STR["invert.h"]), (3, STR["invert.both"])], initial=0),
        slider_row(doc, "ctrl_sens", "#str_02140", 48 + 23 * 1, "sensitivity", "cvar.sensitivity", 1, 30, 0.5, 1, left=130, width=320),
        slider_row(doc, "ctrl_smooth", "#str_02139", 48 + 23 * 2, "m_smooth", "cvar.m_smooth", 1, 8, 1, 0, left=130, width=320),
        slider_row(doc, "ctrl_filter", "#str_229937", 48 + 23 * 3, "m_filter", "cvar.m_filter", 0, 16, 1, 0, left=130, width=320),
        slider_row(doc, "ctrl_accel", "#str_229938", 48 + 23 * 4, "cl_mouseAccel", "cvar.cl_mouseAccel", 0, 2, 0.05, 2, left=130, width=320),
        choice_row(doc, "ctrl_freelook", "#str_02141", 48 + 23 * 5, "in_freeLook", True, False, {"state": "cvar.in_freeLook"}, left=130, width=320),
        choice_row(doc, "ctrl_togglecrouch", "#str_232745", 48 + 23 * 6, "in_toggleCrouch", True, False, {"state": "cvar.in_toggleCrouch"}, left=130, width=320),
        choice_row(doc, "ctrl_togglezoom", "#str_02120", 48 + 23 * 7, "in_toggleZoom", True, False, {"state": "cvar.in_toggleZoom"}, left=130, width=320),
        choice_row(doc, "ctrl_alwaysrun", "#str_232746", 48 + 23 * 8, "in_alwaysRun", True, False, {"state": "cvar.in_alwaysRun"}, left=130, width=320),
        choice_row(doc, "ctrl_latelook", "#str_235159", 48 + 23 * 9, "in_presentationView", True, False, {"state": "cvar.in_presentationView"}, left=130, width=320),
    ]
    mouse_holder = group("controls-rows-4", {**absolute(left=0, top=0, height=0), "width": length(100, "%"), "display": keyword("none")}, mouse_rows)
    doc.bind("controls-rows-4.display", "controls-rows-4", "display",
             {"op": "select", "args": [{"op": "==", "args": [{"state": "controls.tab"}, 4]}, "block", "none"]})
    content.append(mouse_holder)

    # Tab 5: CONTROLLER
    content.append(category_tab(doc, "controls", "controls.tab", 5, STR["tab.controller"]))
    for cvar, init in (("in_joystickLookSensitivity", 1.0), ("in_joystickLookDeadZone", 0.15), ("in_joystickRumbleScale", 1.0), ("in_gyroSensitivity", 0.5)):
        doc.state[f"cvar.{cvar}"] = {"type": "number", "initial": init, "cvar": cvar}
    for cvar, init in (("in_joystick", True), ("in_joystickInvertLook", False), ("in_joystickRumble", True),
                       ("in_joystickAdaptiveTriggers", True), ("in_gyro", False)):
        doc.state[f"cvar.{cvar}"] = {"type": "boolean", "initial": init, "cvar": cvar}
    pad_rows = [
        choice_row(doc, "pad_enable", "#str_229925", 48, "in_joystick", True, False, {"state": "cvar.in_joystick"}, left=130, width=320),
        enum_row(doc, "pad_layout", "#str_232742", 48 + 23 * 1, "in_joystickLayout", [
            (0, STR["layout.custom"]), (1, STR["layout.classic"]), (2, STR["layout.bumper"]),
            (3, STR["layout.left"]), (4, STR["layout.right"]),
        ], initial=1),
        slider_row(doc, "pad_sens", "#str_229931", 48 + 23 * 2, "in_joystickLookSensitivity", "cvar.in_joystickLookSensitivity", 0.2, 4.0, 0.1, 1, left=130, width=320),
        slider_row(doc, "pad_deadzone", "#str_232714", 48 + 23 * 3, "in_joystickLookDeadZone", "cvar.in_joystickLookDeadZone", 0.0, 0.5, 0.02, 2, left=130, width=320),
        choice_row(doc, "pad_invert", "#str_229933", 48 + 23 * 4, "in_joystickInvertLook", True, False, {"state": "cvar.in_joystickInvertLook"}, left=130, width=320),
        choice_row(doc, "pad_rumble", "#str_229928", 48 + 23 * 5, "in_joystickRumble", True, False, {"state": "cvar.in_joystickRumble"}, left=130, width=320),
        slider_row(doc, "pad_rumblescale", "#str_229929", 48 + 23 * 6, "in_joystickRumbleScale", "cvar.in_joystickRumbleScale", 0.0, 2.0, 0.1, 1, left=130, width=320),
        choice_row(doc, "pad_triggers", "#str_232737", 48 + 23 * 7, "in_joystickAdaptiveTriggers", True, False, {"state": "cvar.in_joystickAdaptiveTriggers"}, left=130, width=320),
        choice_row(doc, "pad_gyro", "#str_229964", 48 + 23 * 8, "in_gyro", True, False, {"state": "cvar.in_gyro"}, left=130, width=320),
        slider_row(doc, "pad_gyrosens", "#str_229965", 48 + 23 * 9, "in_gyroSensitivity", "cvar.in_gyroSensitivity", 0.1, 4.0, 0.1, 1, left=130, width=320),
        enum_row(doc, "pad_aimassist", "#str_232712", 48 + 23 * 10, "in_aimAssist", [
            (0, STR["off"]), (1, STR["low"]), (2, STR["standard"]), (3, STR["high"]),
        ], initial=0),
    ]
    pad_holder = group("controls-rows-5", {**absolute(left=0, top=0, height=0), "width": length(100, "%"), "display": keyword("none")}, pad_rows)
    doc.bind("controls-rows-5.display", "controls-rows-5", "display",
             {"op": "select", "args": [{"op": "==", "args": [{"state": "controls.tab"}, 5]}, "block", "none"]})
    content.append(pad_holder)

    # Row flash sweep for binding categories
    longest = max(len(rows) for _heading, rows in CATEGORIES)
    for position in range(longest):
        content.append(vector(f"controls-flash-{position}", {**box(130, 48 + 23 * position, 320, 16), **NO_POINTER, "opacity": number(0)},
                              [path("flash", item_outline(320, 16), fill=solid(rgb("#FFFFFF", 0.15)))]))
    for index, (_heading, rows) in enumerate(CATEGORIES):
        tracks = []
        for position in range(longest):
            at = 20 * position
            lit = [(at + 2, number(1)), (at + 250, number(0))] if position < len(rows) else []
            tracks.append(track(f"controls-flash-{position}", "opacity", [(0, number(0)), (1, number(0)), *lit, (500, number(0))]))
        doc.timeline(f"controlsFlash{index}", 500, tracks)

    doc.events["onSecondary"] = [{"op": "if", "condition": is_bind_tab, "then": [{"op": "action", "action": "controlsClear"}]}]
    doc.events["onBack"] = [{"op": "call", "event": "pageClose"}]
    add_tab_cycle_events(doc, "controls.tab", [(idx, f"controlsTab{idx}") for idx in range(6)])
    bar = apply_bar(doc, STR["apply"], 267, STR["controls.apply.hint"])
    return page_frame(doc, page_shell(doc, CONTROLS_PLATE, BRIDGE, FLAIRS), content, bar, [], on_canvas=True, content_box=(165, 50, 456, 350),
                      prompts=[*STANDARD, ("secondary", VERB_CLEAR, {"key": KEY_DEL, "when": is_bind_tab})],
                      back="controlsBack", initial_focus="controls_tab_0")


# --------------------------------------------------------------- GAME OPTIONS

def _storage_modal(doc: Document) -> dict:
    """UserStorage Phase 2 Files & Storage modal in Doom 3's dialog style."""
    for verb in ("storageBrowseScreenshots", "storageBrowseVideos", "storageClearCache",
                 "storageOpenScreenshots", "storageOpenVideos", "storageOpenSaves",
                 "storageOpenDemos", "storageOpenConfig", "storageOpenLogs", "storageOpenCrashes"):
        doc.session(verb, verb)
    doc.actions["storageScreenshotMode"] = {"operation": "session.menuValue", "input": "number", "arguments": {
        "command": "storageScreenshotMode", "value": {"input": "value"},
    }}
    doc.actions["storageVideoMode"] = {"operation": "session.menuValue", "input": "number", "arguments": {
        "command": "storageVideoMode", "value": {"input": "value"},
    }}

    def mode_row(ident: str, key: str, top: float, state_key: str, action: str, list_key: str) -> dict:
        row_h = 18.0
        opt_nodes, opt_specs = [], []
        for idx in range(3):
            oid = f"{ident}-option-{idx}"
            hi = vector(f"{oid}-highlight", {**FULL, "display": keyword("none"), **NO_POINTER},
                        [path("bg", WHOLE, fill=solid(token("well.select", 0.55)))])
            sel = vector(f"{oid}-selected", {**box(2, 5, 4, 8), "display": keyword("none"), **NO_POINTER},
                         [path("mark", WHOLE, fill=solid(token("plate.outline")))])
            lbl = label(f"{oid}-label", PLACEHOLDER, {**box(10, 0, 128, row_h), **typeface(FACE_BANK, 0.22, row_h, token("text.active")),
                                                      "overflow": keyword("hidden"), **NO_POINTER})
            opt_nodes.append(group(oid, {"position": keyword("relative"), "display": keyword("block"),
                                         "width": length(U * 142), "height": length(U * row_h), "flex-shrink": number(0)},
                                   [hi, sel, lbl]))
            opt_specs.append({"id": oid, "node": oid, "label": list_key, "labelIndex": idx, "value": idx,
                              "parts": {"label": f"{oid}-label", "selected": f"{oid}-selected", "highlight": f"{oid}-highlight"}})
        content_box = group(f"{ident}-content", {"position": keyword("absolute"), "left": length(0), "top": length(0),
                                                 "width": length(U * 142), "display": keyword("flex"), "flex-direction": keyword("column")},
                            opt_nodes)
        viewport = group(f"{ident}-viewport", {**absolute(left=0, top=0, width=U * 142, height=U * (row_h * 3)), "overflow": keyword("hidden")},
                         [content_box])
        popup_bg = vector(f"{ident}-popup-bg", {**FULL, **NO_POINTER}, [
            path("fill", WHOLE, fill=solid(token("plate.dialog", 0.96))),
            path("rim", EDGE, stroke=stroke(solid(token("plate.outline", 0.75)), 1.0, minimum=1)),
        ])
        popup = group(f"{ident}-popup", {**absolute(left=0, top=0, width=U * 142, height=U * (row_h * 3)), "display": keyword("none")},
                      [popup_bg, viewport])
        val = label(f"{ident}-value", PLACEHOLDER, {**box(156, 0, 158, 16), **typeface(FACE_BANK, 0.22, 16, token("text.value")),
                                                    "overflow": keyword("hidden"), **NO_POINTER})
        ids = value_states(doc, ident, (f"{ident}-value",))
        return group(ident, box(20, top, 320, 16), [row_plate(ident, 320), row_label(ident, key, 4, 144, "right"), val, popup],
                     control={"role": "choice", "label": key, "action": action, "value": {"state": state_key}, "states": ids,
                              "visibleRows": 3, "placementBounds": "screen", "options": opt_specs,
                              "parts": {"popup": f"{ident}-popup", "viewport": f"{ident}-viewport",
                                        "content": f"{ident}-content", "value": f"{ident}-value"}})

    def info_action_row(ident: str, key: str, top: float, value_state: str, action: str, enabled_state: str | None = None) -> dict:
        val = label(f"{ident}-val", PLACEHOLDER, {**box(156, 0, 158, 16), **typeface(FACE_BANK, 0.21, 16, token("text.value")),
                                                  "overflow": keyword("hidden"), **NO_POINTER})
        doc.bind(f"{ident}-val.text", f"{ident}-val", "text", {"state": value_state})
        ids = value_states(doc, ident, (f"{ident}-val",))
        if enabled_state:
            doc.bind(f"{ident}.enabled", ident, "enabled", {"state": enabled_state})
        return group(ident, box(20, top, 320, 16), [row_plate(ident, 320), row_label(ident, key, 4, 144, "right"), val],
                     control={"role": "button", "label": key, "action": action, "states": ids})

    summary = label("storage-summary", PLACEHOLDER, {**box(20, 32, 320, 14), **typeface(FACE_BANK, 0.22, 14, token("text.dim"), "center"),
                                                     "overflow": keyword("hidden"), **NO_POINTER})
    doc.bind("storage-summary.text", "storage-summary", "text", {"state": "storage.summary"})

    rows = [
        summary,
        mode_row("storage_screenshotmode", "#str_234210", 50, "storage.screenshotMode", "storageScreenshotMode", "#str_234211"),
        info_action_row("storage_screenshotbrowse", "#str_234212", 70, "storage.screenshotPathShort", "storageBrowseScreenshots", "storage.canBrowse"),
        mode_row("storage_videomode", "#str_234213", 90, "storage.videoMode", "storageVideoMode", "#str_234214"),
        info_action_row("storage_videobrowse", "#str_234215", 110, "storage.videoPathShort", "storageBrowseVideos", "storage.canBrowse"),
        info_action_row("storage_clearcache", "#str_234223", 132, "storage.cacheSize", "storageClearCache"),
    ]

    # Direct Open Folder buttons in a compact 2-column grid (visible when storage.canOpenFolder is true)
    folders = (
        ("storage_openscreenshots", "#str_234216", "storageOpenScreenshots"),
        ("storage_openvideos", "#str_234217", "storageOpenVideos"),
        ("storage_opensaves", "#str_234218", "storageOpenSaves"),
        ("storage_opendemos", "#str_234219", "storageOpenDemos"),
        ("storage_openconfig", "#str_234220", "storageOpenConfig"),
        ("storage_openlogs", "#str_234221", "storageOpenLogs"),
        ("storage_opencrashes", "#str_234222", "storageOpenCrashes"),
    )
    folder_btns = []
    for idx, (ident, key, verb) in enumerate(folders):
        col, row_i = idx % 2, idx // 2
        btn = glow_button(doc, ident, key, 20 + col * 164, 158 + row_i * 21, width=156.0, action=verb, face=FACE_BANK, scale=0.18)
        folder_btns.append(btn)
    folder_group = group("storage-open-folders", {**FULL, "display": keyword("none")}, folder_btns)
    doc.bind("storage-open-folders.display", "storage-open-folders", "display",
             {"op": "select", "args": [{"state": "storage.canOpenFolder"}, "block", "none"]})
    rows.append(folder_group)

    doc.events["storageClose"] = [{"op": "call", "event": "storageModalHide"}, {"op": "action", "action": "soundBack"}]
    doc.events["storageOpen"] = [{"op": "action", "action": "soundForward"}, {"op": "call", "event": "storageModalShow"}]
    return dialog(doc, "storageModal", STR["tab.storage"], STR["tab.storage"], [
        ("storage_done", STR["done"], 130, None, "storageClose", None)],
        initial="storage_done", back="storageClose", height=288.0, contents=rows, button_width=100.0, button_face=FACE_BANK)


def game_options_document() -> dict:
    """The GAME OPTIONS page: GAMEPLAY and FILES & STORAGE tabs with UserStorage Phase 2 modal."""
    doc = Document("opend3.gameoptions")
    doc.state.update({
        "game.name": {"type": "string", "initial": ""},
        "game.tab": {"type": "number", "initial": 0},
        "ui.numberDraftsPending": {"type": "boolean", "initial": False},
        # UserStorage Phase 2 published states (Session_PublishRetainedStorage)
        "storage.modeLabel": {"type": "string", "initial": "#str_234207"},
        "storage.summary": {"type": "string", "initial": ""},
        "storage.screenshotMode": {"type": "number", "initial": 0},
        "storage.screenshotPathShort": {"type": "string", "initial": ""},
        "storage.videoMode": {"type": "number", "initial": 0},
        "storage.videoPathShort": {"type": "string", "initial": ""},
        "storage.cacheSize": {"type": "string", "initial": ""},
        "storage.canOpenFolder": {"type": "boolean", "initial": False},
        "storage.canBrowse": {"type": "boolean", "initial": False},
        "vrProfile.active": {"type": "boolean", "initial": False},
        "vrProfile.statusLabel": {"type": "string", "initial": "#str_234250"},
    })
    for verb in ("gameBack", "gameName", "soundForward", "soundBack"):
        doc.session(verb)
    doc.actions["rename"] = {"input": "string", "operation": "ui.state.set",
                             "arguments": {"key": "game.name", "value": {"input": "value"}, "event": "nameEntered"}}
    doc.events["nameEntered"] = [{"op": "action", "action": "gameName"}]

    def flag(ident: str, key: str, top: float, cvar: str, initial: bool = False) -> dict:
        doc.state[f"cvar.{cvar}"] = {"type": "boolean", "initial": initial, "cvar": cvar}
        return choice_row(doc, ident, key, top, cvar, True, False, {"state": f"cvar.{cvar}"}, left=130, width=320)

    doc.state["cvar.g_fov"] = {"type": "number", "initial": 90, "cvar": "g_fov"}
    doc.state["cvar.g_viewKick"] = {"type": "number", "initial": 1, "cvar": "g_viewKick"}
    doc.state["cvar.g_screenShake"] = {"type": "number", "initial": 1, "cvar": "g_screenShake"}
    doc.state["cvar.ui_subtitleScale"] = {"type": "number", "initial": 1.0, "cvar": "ui_subtitleScale"}
    doc.state["cvar.ui_subtitleBackground"] = {"type": "number", "initial": 0.6, "cvar": "ui_subtitleBackground"}

    content = [
        *title_and_rule("game", STR["game"], 448),
        category_tab(doc, "game", "game.tab", 0, STR["tab.gameplay"]),
        category_tab(doc, "game", "game.tab", 1, STR["tab.storage"]),
        category_tab(doc, "game", "game.tab", 2, STR["tab.subtitles"]),
    ]

    # Tab 0: GAMEPLAY
    name_row = group("game_name-row", box(130, 42, 320, 16), [
        row_plate("game_name-row", 320), row_label("game_name-row", "#str_02193", 4, 178, "right"),
        name_field(doc, "game_name", box(198, 0, 114, 16), "game.name", "rename", 32)])
    t0 = [
        name_row,
        slider_row(doc, "game_fov", "#str_235101", 42 + 23 * 1, "g_fov", "cvar.g_fov", 60, 130, 1, 0, left=130, width=320),
        flag("game_playershadow", "#str_235102", 42 + 23 * 2, "g_showPlayerShadow", initial=True),
        flag("game_hud", "#str_02136", 42 + 23 * 3, "g_showHud", initial=True),
        flag("game_gun", "#str_02137", 42 + 23 * 4, "ui_showGun", initial=True),
        flag("game_reload", "#str_02134", 42 + 23 * 5, "ui_autoReload", initial=True),
        flag("game_switch", "#str_02135", 42 + 23 * 6, "ui_autoSwitch", initial=True),
        flag("game_decals", "#str_02132", 42 + 23 * 7, "g_decals", initial=True),
        slider_row(doc, "game_viewkick", "#str_231773", 42 + 23 * 8, "g_viewKick", "cvar.g_viewKick", 0, 1, 0.05, 2, left=130, width=320),
        slider_row(doc, "game_screenshake", "#str_231774", 42 + 23 * 9, "g_screenShake", "cvar.g_screenShake", 0, 1, 0.05, 2, left=130, width=320),
        flag("game_interpolate", "#str_235161", 42 + 23 * 10, "g_interpolate", initial=True),
    ]
    h0 = group("game-rows-0", {**absolute(left=0, top=0, height=0), "width": length(100, "%"), "display": keyword("block")}, t0)
    doc.bind("game-rows-0.display", "game-rows-0", "display",
             {"op": "select", "args": [{"op": "==", "args": [{"state": "game.tab"}, 0]}, "block", "none"]})
    content.append(h0)

    # Tab 1: FILES & STORAGE
    storage_summary = label("game-storage-summary", PLACEHOLDER, {**box(130, 42, 320, 16), **typeface(FACE_BANK, 0.22, 16, token("text.dim"), "left"),
                                                                  "overflow": keyword("hidden"), **NO_POINTER})
    doc.bind("game-storage-summary.text", "game-storage-summary", "text", {"state": "storage.summary"})
    storage_open_btn = group("game_storage", box(130, 42 + 23 * 6 + 6, 320, 16), [
        row_plate("game_storage", 320), row_label("game_storage", "#str_234206", 4, 194, "right"),
        label("game_storage-val", STR["open"], {**box(210, 0, 102, 16), **typeface(FACE_BANK, 0.25, 16, token("text.value")), **NO_POINTER}),
    ], control={"role": "button", "label": "#str_234206", "event": "storageOpen",
                "states": value_states(doc, "game_storage", ("game_storage-val",))})
    t1 = [
        storage_summary,
        enum_row(doc, "game_screenshotformat", "#str_231775", 42 + 23 * 1, "r_screenshotFormat",
                 [(0, STR["fmt.tga"]), (1, STR["fmt.png"]), (2, STR["fmt.jpg"])], initial=1),
        enum_row(doc, "game_screenshotnaming", "#str_234201", 42 + 23 * 2, "r_screenshotNaming",
                 [(0, "#str_235156"), (1, "#str_235157")], initial=0),
        flag("game_screenshotclipboard", "#str_234203", 42 + 23 * 3, "r_screenshotCopyClipboard", initial=False),
        flag("game_screenshotnotice", "#str_234204", 42 + 23 * 4, "r_screenshotNotice", initial=True),
        flag("game_screenshotsound", "#str_234205", 42 + 23 * 5, "r_screenshotSound", initial=True),
        storage_open_btn,
    ]
    h1 = group("game-rows-1", {**absolute(left=0, top=0, height=0), "width": length(100, "%"), "display": keyword("none")}, t1)
    doc.bind("game-rows-1.display", "game-rows-1", "display",
             {"op": "select", "args": [{"op": "==", "args": [{"state": "game.tab"}, 1]}, "block", "none"]})
    content.append(h1)

    # Tab 2: SUBTITLES
    t2 = [
        flag("game_subtitles", "#str_231308", 42, "ui_subtitles", initial=False),
        slider_row(doc, "game_subscale", "#str_231309", 42 + 23 * 1, "ui_subtitleScale", "cvar.ui_subtitleScale", 1.0, 2.0, 0.1, 1, left=130, width=320),
        slider_row(doc, "game_subback", "#str_231310", 42 + 23 * 2, "ui_subtitleBackground", "cvar.ui_subtitleBackground", 0.0, 1.0, 0.05, 2, left=130, width=320),
        flag("game_subspeakers", "#str_231311", 42 + 23 * 3, "ui_subtitleSpeakers", initial=True),
        flag("game_subuntranscribed", "#str_231313", 42 + 23 * 4, "ui_subtitleUntranscribed", initial=False),
    ]
    h2 = group("game-rows-2", {**absolute(left=0, top=0, height=0), "width": length(100, "%"), "display": keyword("none")}, t2)
    doc.bind("game-rows-2.display", "game-rows-2", "display",
             {"op": "select", "args": [{"op": "==", "args": [{"state": "game.tab"}, 2]}, "block", "none"]})
    content.append(h2)

    storage_modal = _storage_modal(doc)

    doc.events["onBack"] = [{"op": "if", "condition": {"state": "storageModal.visible"},
                             "then": [{"op": "call", "event": "storageClose"}],
                             "else": [{"op": "call", "event": "pageClose"}]}]
    add_tab_cycle_events(doc, "game.tab", [(idx, f"gameTab{idx}") for idx in range(3)],
                         guard={"op": "!", "args": [{"state": "storageModal.visible"}]})
    bar = apply_bar(doc, STR["apply"], 267, STR["game.apply.hint"])
    return page_frame(doc, page_shell(doc, GAME_PLATE, BRIDGE, FLAIRS), content, bar, [storage_modal], on_canvas=True,
                      content_box=(165, 50, 456, 350), back="gameBack", initial_focus="game_tab_0")
