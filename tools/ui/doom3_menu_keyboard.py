#!/usr/bin/env python3
"""openD3's retained Doom 3 On-Screen Keyboard (guis/menu/keyboard.rui).

Roadmap MENU-01 (upstream PAD-05): presents a Doom 3 cyan/slate vector keyboard
over whichever retained screen holds an open text or number field edit
(idSessionLocal::UpdateOnScreenKeyboard, PublishOnScreenKeyboard,
HandleOnScreenKeyboardRequest).

Uses Doom 3's visual design tokens (plate.dialog, plate.outline, chrome.glow,
well.select, FACE_BANK) and binds all 44 character keys (osk.key0..43), function
row (SHIFT, layer, SPACE, caret left/right, DELETE, DONE) and console row
(COMPLETE, history older/newer, log page up/down) to the session's OSK verbs.

build_doom3_menus.py writes the document.
"""

from __future__ import annotations

from doom3_menu_kit import (
    CANVAS_H, CANVAS_W, FACE_BANK, FULL, NO_POINTER, Document, absolute, colour, group, hairline, keyword, label,
    length, number, outset, outset_box, path, pinned, rgb, solid, stroke, token, typeface, vector,
)
from doom3_menu_pages import PLACEHOLDER

COLUMNS, ROWS = 11, 4
KEYS = COLUMNS * ROWS
KEY_W, KEY_H, GAP = 50.0, 38.0, 4.0       # dp
PAD = 12.0                                 # dp
INNER_W = COLUMNS * KEY_W + (COLUMNS - 1) * GAP
PANEL_W = INNER_W + 2 * PAD
PANEL_H = (ROWS + 1) * KEY_H + ROWS * GAP + 2 * PAD
CONSOLE_H = PANEL_H + KEY_H + GAP
MARGIN = 20.0
CUT = 12.0
FIRST_FOCUS = 2 * COLUMNS + 5

SPACE, DONE, SHIFT, DELETE = "#str_232771", "#str_232772", "#str_232773", "#str_232774"
COMPLETE = "#str_233605"

FUNCTIONS = (
    ("shift", "oskShift", 86.0, SHIFT, "onSectionPrevious"),
    ("layer", "oskLayer", 70.0, None, "onSectionNext"),
    ("space", "oskSpace", 120.0, SPACE, "onTertiary"),
    ("left", "oskLeft", 50.0, None, "onTabPrevious"),
    ("right", "oskRight", 50.0, None, "onTabNext"),
    ("delete", "oskBackspace", 100.0, DELETE, "onSecondary"),
    ("done", "oskDone", 90.0, DONE, "onMenuButton"),
)
assert abs(sum(w for _i, _v, w, _k, _e in FUNCTIONS) + (len(FUNCTIONS) - 1) * GAP - INNER_W) < 0.01

CONSOLE_KEYS = (
    ("complete", "oskComplete", 182.0, COMPLETE, "onLeftStick", None),
    ("older", "oskOlder", 98.0, None, "onRightStick", (False, 1)),
    ("newer", "oskNewer", 98.0, None, None, (True, 1)),
    ("pageup", "oskPageUp", 98.0, None, None, (False, 2)),
    ("pagedown", "oskPageDown", 98.0, None, None, (True, 2)),
)
assert abs(sum(k[2] for k in CONSOLE_KEYS) + (len(CONSOLE_KEYS) - 1) * GAP - INNER_W) < 0.01


def _key_shape(width: float, height: float, cut: float = 6.0) -> list:
    return [(0, 0), (width - cut, 0), (width, cut), (width, height), (0, height)]


def _panel_shape(width: float, height: float) -> list:
    return [(CUT, 0), (width - CUT, 0), (width, CUT), (width, height - CUT),
            (width - CUT, height), (CUT, height), (0, height - CUT), (0, CUT)]


def _key_label(ident: str, text_key: str, width: float, size: float) -> dict:
    return label(f"{ident}-label", text_key, {
        **absolute(left=0, top=0, width=width, height=KEY_H),
        **typeface(FACE_BANK, size / 72.0, KEY_H / 1.5, token("text.action"), "center"),
        "display": keyword("block"), "white-space": keyword("pre"), "overflow": keyword("hidden"), **NO_POINTER,
    })


def _arrow(ident: str, width: float, forward: bool) -> dict:
    mid_x, mid_y, reach = width / 2, KEY_H / 2, 6.0
    tip = mid_x + (reach / 2 if forward else -reach / 2)
    tail = mid_x - (reach / 2 if forward else -reach / 2)
    return vector(f"{ident}-arrow", {**absolute(left=0, top=0, width=width, height=KEY_H), **NO_POINTER}, [
        path("chevron", [(tail, mid_y - reach), (tip, mid_y), (tail, mid_y + reach)], closed=False,
             stroke=stroke(solid(token("text.action")), 2, minimum=1))])


def _chevrons(ident: str, width: float, down: bool, count: int) -> dict:
    mid_x, mid_y, reach = width / 2, KEY_H / 2, 5.0
    offsets = (0.0,) if count == 1 else (-3.5, 3.5)
    paths = []
    for idx, off in enumerate(offsets):
        y = mid_y + off
        tip = y + (reach / 2 if down else -reach / 2)
        tail = y - (reach / 2 if down else -reach / 2)
        paths.append(path(f"c{idx}", [(mid_x - reach, tail), (mid_x, tip), (mid_x + reach, tail)], closed=False,
                          stroke=stroke(solid(token("text.action")), 2, minimum=1)))
    return vector(f"{ident}-arrow", {**absolute(left=0, top=0, width=width, height=KEY_H), **NO_POINTER}, paths)


def _enter_arrow(ident: str, width: float) -> dict:
    mid, reach = width / 2, 11.0
    top, foot = KEY_H / 2 - 6, KEY_H / 2 + 4
    return vector(f"{ident}-enter", {**absolute(left=0, top=0, width=width, height=KEY_H), "display": keyword("none"), **NO_POINTER}, [
        path("stem", [(mid + reach, top), (mid + reach, foot), (mid - reach, foot)], closed=False,
             stroke=stroke(solid(token("text.action")), 2, minimum=1)),
        path("head", [(mid - reach + 5, foot - 4), (mid - reach, foot), (mid - reach + 5, foot + 4)], closed=False,
             stroke=stroke(solid(token("text.action")), 2, minimum=1)),
    ])


def _key_button(doc: Document, ident: str, left: float, top: float, width: float, parts: list, control: dict,
                worded: bool = True, selectable: bool = False) -> dict:
    shape = _key_shape(width, KEY_H)
    base = vector(f"{ident}-base", {**FULL, **NO_POINTER, "opacity": number(1)}, [
        path("fill", shape, fill=solid(rgb("#000000", 0.58))),
        path("rim", shape, stroke=stroke(solid(token("chrome.line", 0.45)), 1.0, minimum=1)),
    ])
    hot = vector(f"{ident}-hot", {**outset_box(), **NO_POINTER, "opacity": number(0)}, [
        path("fill", outset(shape), fill=solid(token("well.select", 0.55))),
        *hairline("line", outset(shape), "#99CCE6"),
    ])
    flash = vector(f"{ident}-flash", {**outset_box(), **NO_POINTER, "opacity": number(0)}, [
        path("fill", outset(shape), fill=solid(rgb("#FFFFFF", 0.22))),
        *hairline("line", outset(shape), "#FFFFFF"),
    ])
    plates = [base, hot, flash]
    if selectable:
        sel = vector(f"{ident}-selected", {**FULL, **NO_POINTER, "display": keyword("none")}, [
            path("fill", shape, fill=solid(token("well.select", 0.72))),
            path("rim", shape, stroke=stroke(solid(token("plate.outline")), 1.5, minimum=1)),
        ])
        plates.insert(1, sel)
    entries = [
        (f"{ident}-hot", "opacity", {"default": number(0), "hover": number(1)}, 60, 140),
        (f"{ident}-flash", "opacity", {"default": number(0), "hover": number(0), "pressed": number(1)}, 40, 120),
    ]
    if worded:
        entries.append((f"{ident}-label", "color", {"default": colour(token("text.action")),
                                                    "hover": colour(token("text.active")),
                                                    "disabled": colour(token("text.dim"))}, 60, 140))
    ids = doc.states(ident, entries)
    return group(ident, {**absolute(left=left, top=top, width=width, height=KEY_H), "opacity": number(1)},
                 [*plates, *parts], control={"role": "button", **control, "states": ids})


def keyboard_document() -> dict:
    """Build guis/menu/keyboard.rui in Doom 3's slate/cyan aesthetic."""
    doc = Document("opend3.keyboard")
    doc.state.update({
        "osk.pick": {"type": "number", "initial": -1},
        "osk.shift": {"type": "boolean", "initial": False},
        "osk.top": {"type": "boolean", "initial": False},
        "osk.layerName": {"type": "string", "initial": ""},
        "osk.console": {"type": "boolean", "initial": False},
    })
    console = {"state": "osk.console"}
    doc.session("oskKey", "oskKey")

    children = []
    for index in range(KEYS):
        ident, state = f"osk-key-{index}", f"osk.key{index}"
        doc.state[state] = {"type": "string", "initial": ""}
        doc.events[f"oskKey{index}"] = [{"op": "setState", "values": {"osk.pick": index}},
                                        {"op": "action", "action": "oskKey"}]
        row, col = divmod(index, COLUMNS)
        text_node = _key_label(ident, PLACEHOLDER, KEY_W, 18)
        doc.bind(f"{ident}-label.text", f"{ident}-label", "text", {"state": state})
        children.append(_key_button(doc, ident, PAD + col * (KEY_W + GAP), PAD + row * (KEY_H + GAP), KEY_W,
                                    [text_node], {"label": PLACEHOLDER, "event": f"oskKey{index}"}))

    left = PAD
    func_top = PAD + ROWS * (KEY_H + GAP)
    for ident_suffix, verb, width, text_key, shortcut in FUNCTIONS:
        ident = f"osk-{ident_suffix}"
        doc.session(verb, verb)
        doc.events[f"{verb}Pressed"] = [{"op": "action", "action": verb}]
        doc.events[shortcut] = [{"op": "action", "action": verb}]
        if ident_suffix in ("left", "right"):
            parts = [_arrow(ident, width, ident_suffix == "right")]
            worded = False
        elif ident_suffix == "layer":
            lbl = _key_label(ident, PLACEHOLDER, width, 13)
            doc.bind(f"{ident}-label.text", f"{ident}-label", "text", {"state": "osk.layerName"})
            parts = [lbl]
            worded = True
        elif ident_suffix == "done":
            lbl = _key_label(ident, text_key, width, 13)
            doc.bind(f"{ident}-label.display", f"{ident}-label", "display", {"op": "select", "args": [console, "none", "block"]})
            ent = _enter_arrow(ident, width)
            doc.bind(f"{ident}-enter.display", f"{ident}-enter", "display", {"op": "select", "args": [console, "block", "none"]})
            parts = [lbl, ent]
            worded = True
        else:
            parts = [_key_label(ident, text_key, width, 13)]
            worded = True
        children.append(_key_button(doc, ident, left, func_top, width, parts,
                                    {"label": text_key or PLACEHOLDER, "event": f"{verb}Pressed"},
                                    worded=worded, selectable=(ident_suffix == "shift")))
        left += width + GAP

    doc.bind("osk-shift-selected.display", "osk-shift-selected", "display",
             {"op": "select", "args": [{"state": "osk.shift"}, "block", "none"]})

    # Console row, visible only while typing into the pull-down console.
    left = PAD
    con_top = func_top + KEY_H + GAP
    con_children = []
    for ident_suffix, verb, width, text_key, shortcut, arrow_shape in CONSOLE_KEYS:
        ident = f"osk-{ident_suffix}"
        doc.session(verb, verb)
        doc.events[f"{verb}Pressed"] = [{"op": "action", "action": verb}]
        if shortcut:
            doc.events[shortcut] = [{"op": "if", "condition": console, "then": [{"op": "action", "action": verb}]}]
        parts = [_chevrons(ident, width, *arrow_shape)] if arrow_shape else [_key_label(ident, text_key, width, 13)]
        con_children.append(_key_button(doc, ident, left, con_top, width, parts,
                                        {"label": text_key or PLACEHOLDER, "event": f"{verb}Pressed"},
                                        worded=(arrow_shape is None)))
        left += width + GAP
    console_row = group("osk-console-row", {**FULL, "display": keyword("none")}, con_children)
    doc.bind("osk-console-row.display", "osk-console-row", "display", {"op": "select", "args": [console, "block", "none"]})

    doc.session("oskCancel", "oskCancel")
    doc.events["onBack"] = [{"op": "action", "action": "oskCancel"}]
    doc.events["onActivate"] = [{"op": "focus", "control": f"osk-key-{FIRST_FOCUS}"}]

    def _plate_vec(ident: str, height: float, shown: bool) -> dict:
        pts = _panel_shape(PANEL_W, height)
        return vector(ident, {**absolute(left=0, top=0, width=PANEL_W, height=height), **NO_POINTER,
                              "display": keyword("block" if shown else "none")}, [
            path("body", pts, fill=solid(token("plate.dialog", 0.94))),
            path("edge", pts, stroke=stroke(solid(token("plate.outline", 0.72)), 1.5, minimum=1)),
        ])

    plate_std = _plate_vec("osk-plate", PANEL_H, True)
    plate_con = _plate_vec("osk-plate-console", CONSOLE_H, False)
    doc.bind("osk-plate.display", "osk-plate", "display", {"op": "select", "args": [console, "none", "block"]})
    doc.bind("osk-plate-console.display", "osk-plate-console", "display", {"op": "select", "args": [console, "block", "none"]})

    foot = round(CANVAS_H - PANEL_H - MARGIN, 3)
    console_foot = round(CANVAS_H - CONSOLE_H - MARGIN, 3)
    panel = group("osk-panel", {
        **absolute(left=round((CANVAS_W - PANEL_W) / 2, 3), top=foot, width=PANEL_W, height=PANEL_H),
    }, [plate_std, plate_con, *children, console_row])
    doc.bind("osk-panel.top", "osk-panel", "top", {"op": "select", "args": [{"state": "osk.top"}, MARGIN,
                                                    {"op": "select", "args": [console, console_foot, foot]}]})
    doc.bind("osk-panel.height", "osk-panel", "height", {"op": "select", "args": [console, CONSOLE_H, PANEL_H]})

    # Pin the 720 dp keyboard band to the bottom of the viewport so portrait/tall
    # views never float the on-screen keyboard mid-screen.
    canvas = group("canvas", {**absolute(top=0, width=CANVAS_W, height=CANVAS_H), "left": length(50, "%"),
                              "margin-left": length(-CANVAS_W / 2)}, [panel])
    band = group("stage-low", pinned("bottom"), [canvas])
    root = group("root", {**FULL, "overflow": keyword("hidden")}, [band])
    return doc.build(root)
