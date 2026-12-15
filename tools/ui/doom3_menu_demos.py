#!/usr/bin/env python3
"""openD3's retained Doom 3 Demo Library page (guis/menu/demos.rui, roadmap MENU-07).

Built in Doom 3's slate/cyan Load Game plate language (doom3_menu_pages.py):
filter strip (All, Multi-view, Render, Legacy, Incomplete), 64-row scrollable
demo library with name/map/date/duration columns, levelshot or demo thumbnail
preview, format/status/detail card, PLAY / REFRESH / DELETE / Open Folder
actions, delete confirmation modal, and Back return to the Doom 3 title home.

Wires directly to idSessionLocal's PublishRetainedDemosPage and
HandleRetainedDemosRequest in src/framework/Session_menu.cpp.

build_doom3_menus.py writes the document.
"""

from __future__ import annotations

from doom3_menu_kit import (
    FACE_AN, FACE_BANK, FACE_DEFAULT, FULL, NO_POINTER, U, Document, add_tab_cycle_events, box, colour, dialog, group,
    keyword, label, length, number, path, picture, rgb, solid, stroke, token, typeface, vector,
)
from doom3_menu_options import apply_bar
from doom3_menu_pages import (
    EDGE, LIST_W, PLACEHOLDER, ROW_H, ROWS, WHOLE, glow_button,
    page_frame, page_shell, pager_row, row_parts, scroll_bar, title_and_rule,
)
from doom3_menu_prompts import STANDARD, VERB_DELETE

# Load plate with a centered bottom notch for the BACK bar (same notch style as CHAPTERS / CONTROLS).
DEMOS_PLATE = [
    (72, 45), (554, 45), (586, 77), (586, 182), (578, 190), (578, 356), (556, 378),
    (412, 378), (397, 363), (239, 363), (224, 378), (82, 378), (50, 346), (50, 67),
]
# Trailing-side bridge meeting MULTIPLAYER (nav_third) cleanly clear of the centered BACK bar.
DEMOS_BRIDGE = [(434, 380), (546, 380), (530, 396), (514, 396), (498, 412), (442, 412)]
DEMOS_FLAIRS = [
    [(580, 191), (587, 184), (587, 265), (580, 272)],
    [(104, 380), (210, 380), (217, 387), (111, 387)],
]

STR = {
    "title": "#str_41500",
    "back": "#str_230045",
    "all": "#str_41502",
    "mvd": "#str_41503",
    "render": "#str_41504",
    "legacy": "#str_41505",
    "incomplete": "#str_41506",
    "col.name": "#str_231530",
    "col.map": "#str_42013",
    "col.date": "#str_41557",
    "col.duration": "#str_231531",
    "play": "#str_231523",
    "refresh": "#str_231536",
    "delete": "#str_231521",
    "open.folder": "#str_234156",
    "delete.title": "#str_41556",
    "no": "#str_00837",
    "empty": "#str_231114",
    "empty.text": "#str_231115",
    "empty.filtered": "#str_231118",
    "clear.filters": "#str_231422",
    "newer": "#str_231116",
    "older": "#str_231117",
    "hint": "#str_231556",
}

# Column offsets inside the 388 u viewport (name, map, date, length).
COLUMNS = (
    ("name", STR["col.name"], 2.0, 134.0),
    ("map", STR["col.map"], 140.0, 114.0),
    ("date", STR["col.date"], 258.0, 74.0),
    ("length", STR["col.duration"], 334.0, 52.0),
)

FILTERS = (
    ("demo_filter_all", STR["all"], 0, 52.0),
    ("demo_filter_mvd", STR["mvd"], 1, 88.0),
    ("demo_filter_render", STR["render"], 2, 74.0),
    ("demo_filter_legacy", STR["legacy"], 3, 74.0),
    ("demo_filter_incomplete", STR["incomplete"], 4, 98.0),
)


def _filter_chip(doc: Document, ident: str, key: str, index: int, left: float, width: float) -> dict:
    chosen = {"op": "==", "args": [{"state": "demos.filter"}, index]}
    plate = vector(f"{ident}-plate", {**FULL, **NO_POINTER}, [
        path("bg", WHOLE, fill=solid(token("well.list"))),
        path("rim", EDGE, stroke=stroke(solid(token("chrome.line", 0.45)), 1.0, minimum=1)),
    ])
    active_bg = vector(f"{ident}-active", {**FULL, **NO_POINTER, "display": keyword("none")}, [
        path("bg", WHOLE, fill=solid(token("well.select", 0.75))),
        path("rim", EDGE, stroke=stroke(solid(token("plate.outline", 0.9)), 1.0, minimum=1)),
    ])
    hot = vector(f"{ident}-hot", {**FULL, **NO_POINTER, "opacity": number(0)}, [
        path("bg", WHOLE, fill=solid(token("chrome.line", 0.25))),
    ])
    txt = label(f"{ident}-label", key, {**box(2, 0, width - 4, 14), **typeface(FACE_BANK, 0.20, 14, token("text.value"), "center"),
                                        "overflow": keyword("hidden"), **NO_POINTER})
    doc.bind(f"{ident}-active.display", f"{ident}-active", "display", {"op": "select", "args": [chosen, "block", "none"]})
    doc.events[f"demoFilter{index}"] = [
        {"op": "setState", "values": {"demos.filter": index}},
        {"op": "action", "action": "filter"},
        {"op": "action", "action": "soundForward"},
    ]
    ids = doc.states(ident, [
        (f"{ident}-hot", "opacity", {"default": number(0), "hover": number(1)}, 100, 200),
        (f"{ident}-label", "color", {"default": colour(token("text.value")), "hover": colour(token("text.active"))}, 80, 150),
    ])
    return group(ident, box(left, 29, width, 14), [plate, active_bg, hot, txt],
                 control={"role": "button", "label": key, "event": f"demoFilter{index}", "states": ids})


def _demo_row(doc: Document, index: int) -> dict:
    ident, key = f"row-{index}", f"demos.row{index}"
    cell_props = {"overflow": keyword("hidden"), **NO_POINTER}
    cells = []
    text_ids = []
    for col, _hdr, x, w in COLUMNS:
        doc.state[f"{key}.{col}"] = {"type": "string", "initial": ""}
        cid = f"{ident}-{col}"
        tint = rgb("#FFFFFF", 0.9) if col == "name" else token("text.value")
        align = "right" if col == "length" else "left"
        cells.append(label(cid, PLACEHOLDER, {**box(x, 0, w, ROW_H), **typeface(FACE_AN, 0.22, ROW_H, tint, align), **cell_props}))
        doc.bind(f"{cid}.text", cid, "text", {"state": f"{key}.{col}"})
        text_ids.append(cid)

    demo_idx = {"op": "+", "args": [{"state": "demos.first"}, index]}
    is_selected = {"op": "==", "args": [{"state": "demos.selected"}, demo_idx]}
    doc.bind(f"{ident}.display", ident, "display",
             {"op": "select", "args": [{"op": "<", "args": [demo_idx, {"state": "demos.count"}]}, "block", "none"]})
    doc.bind(f"{ident}-selected.display", f"{ident}-selected", "display",
             {"op": "select", "args": [is_selected, "block", "none"]})

    event = f"demosRow{index}"
    doc.events[event] = [
        {"op": "if", "condition": is_selected,
         "then": [{"op": "if", "condition": {"state": "demos.canPlay"}, "then": [{"op": "action", "action": "play"}]}],
         "else": [{"op": "setState", "values": {"demos.pick": index}}, {"op": "action", "action": "select"}]},
    ]
    plates, ids = row_parts(doc, ident, tuple(text_ids))
    return group(ident, {"position": keyword("relative"), "display": keyword("none"), "width": length(U * LIST_W),
                         "height": length(U * ROW_H), "flex-shrink": number(0)},
                 [*plates, *cells],
                 control={"role": "button", "label": PLACEHOLDER, "event": event, "states": ids})


def demos_document() -> dict:
    doc = Document("opend3.demos")
    doc.state.update({
        "demos.count": {"type": "number", "initial": 0},
        "demos.first": {"type": "number", "initial": 0},
        "demos.selected": {"type": "number", "initial": -1},
        "demos.pick": {"type": "number", "initial": -1},
        "demos.filter": {"type": "number", "initial": 0},
        "demos.shot": {"type": "string", "initial": ""},
        "demos.kind": {"type": "string", "initial": ""},
        "demos.status": {"type": "string", "initial": ""},
        "demos.detail": {"type": "string", "initial": ""},
        "demos.playable": {"type": "boolean", "initial": False},
        "demos.canPlay": {"type": "boolean", "initial": False},
        "demos.canDelete": {"type": "boolean", "initial": False},
        "demos.error": {"type": "string", "initial": ""},
        "demos.confirm": {"type": "string", "initial": ""},
        "demos.canOpenFolder": {"type": "boolean", "initial": False},
    })
    for action, command in (
        ("back", "demosBack"),
        ("select", "demosSelect"),
        ("play", "demosPlay"),
        ("delete", "demosDelete"),
        ("refresh", "demosRefresh"),
        ("filter", "demosFilter"),
        ("newer", "demosNewer"),
        ("older", "demosOlder"),
        ("openFolder", "demosOpenFolder"),
    ):
        doc.session(action, command)
    doc.session("soundForward")
    doc.session("soundBack")

    content = [*title_and_rule("demos", STR["title"], 510)]

    # Filter strip across the top of the list well.
    fx = 5.0
    for ident, key, idx, width in FILTERS:
        content.append(_filter_chip(doc, ident, key, idx, fx, width))
        fx += width + 6.0

    # Column captions.
    for col, hdr, x, w in COLUMNS:
        align = "right" if col == "length" else "left"
        content.append(label(f"demos-caption-{col}", hdr,
                             {**box(7 + x, 46, w, 12), **typeface(FACE_BANK, 0.22, 12, token("text.value"), align), **NO_POINTER}))

    # List well + scrolling viewport + scroll bar + empty/filtered state.
    well = vector("demos-well", {**box(5, 59, 410, 231), **NO_POINTER}, [
        path("well", WHOLE, fill=solid(token("well.list"))),
        path("border", EDGE, stroke=stroke(solid(token("rule.hair")), U, minimum=1)),
    ])
    first, count = {"state": "demos.first"}, {"state": "demos.count"}
    rows = [
        pager_row(doc, "row-newer", STR["newer"], "newer", {"op": ">", "args": [first, 0]}),
        *[_demo_row(doc, i) for i in range(ROWS)],
        pager_row(doc, "row-older", STR["older"], "older", {"op": "<", "args": [{"op": "+", "args": [first, ROWS]}, count]}),
    ]
    column = group("demos-rows", {"position": keyword("relative"), "display": keyword("flex"), "flex-direction": keyword("column"),
                                  "width": length(U * LIST_W)}, rows)
    viewport = group("demos-list", {**box(7, 62, LIST_W, 224), "overflow": keyword("auto")}, [column])
    bar = scroll_bar(doc, "demos_scroll", "demos-list", box(398, 61, 16, 227), STR["title"])

    filtered = {"op": "!=", "args": [{"state": "demos.filter"}, 0]}
    empty_all = label("demos-empty-all", STR["empty.text"], {**box(30, 22, LIST_W - 60, 36),
                                                             **typeface(FACE_BANK, 0.23, 14, token("text.dim"), "center"),
                                                             "white-space": keyword("normal"), "display": keyword("block"), **NO_POINTER})
    empty_flt = label("demos-empty-flt", STR["empty.filtered"], {**box(30, 22, LIST_W - 60, 28),
                                                                 **typeface(FACE_BANK, 0.23, 14, token("text.dim"), "center"),
                                                                 "white-space": keyword("normal"), "display": keyword("none"), **NO_POINTER})
    clear_btn = glow_button(doc, "demos_clearfilter", STR["clear.filters"], (LIST_W - 120) / 2, 56, width=120.0,
                            event="demoFilter0", face=FACE_BANK, scale=0.20)
    clear_btn["properties"]["display"] = keyword("none")
    doc.bind("demos-empty-all.display", "demos-empty-all", "display", {"op": "select", "args": [filtered, "none", "block"]})
    doc.bind("demos-empty-flt.display", "demos-empty-flt", "display", {"op": "select", "args": [filtered, "block", "none"]})
    doc.bind("demos_clearfilter.display", "demos_clearfilter", "display", {"op": "select", "args": [filtered, "block", "none"]})
    empty = group("demos-empty", {**box(7, 120, LIST_W, 88), "display": keyword("none")}, [
        label("demos-empty-heading", STR["empty"], {**box(0, 0, LIST_W, 16), **typeface(FACE_DEFAULT, 0.25, 16, token("text.dim"), "center"),
                                                    **NO_POINTER}),
        empty_all, empty_flt, clear_btn,
    ])
    doc.bind("demos-empty.display", "demos-empty", "display", {"op": "select", "args": [{"op": "==", "args": [count, 0]}, "block", "none"]})
    doc.events["pagedOlder"] = [{"op": "focus", "control": "row-0"}]
    doc.events["pagedNewer"] = [{"op": "focus", "control": f"row-{ROWS - 1}"}]

    # Trailing sidebar: thumbnail/levelshot, metadata box, PLAY / REFRESH / DELETE / Open Folder.
    shot = picture("demo-shot", "", {**box(422, 50, 105, 79), **NO_POINTER}, fit="cover")
    doc.bind("demo-shot.image", "demo-shot", "image", {"state": "demos.shot"})
    shot_frame = vector("demo-shot-frame", {**box(422, 50, 105, 79), **NO_POINTER}, [
        path("frame", EDGE, stroke=stroke(solid(token("rule.shot")), U, minimum=1)),
    ])
    error_overlay = group("demo-error", {**box(423, 96, 103, 32), "display": keyword("none"),
                                         "background-color": colour([0, 0, 0, 0.82]), **NO_POINTER}, [
        label("demo-error-text", PLACEHOLDER, {**box(3, 1, 97, 30), **typeface(FACE_BANK, 0.19, 10, token("text.data")),
                                               "white-space": keyword("normal"), "overflow": keyword("hidden")}),
    ])
    doc.bind("demo-error.display", "demo-error", "display",
             {"op": "select", "args": [{"op": "!=", "args": [{"state": "demos.error"}, ""]}, "block", "none"]})
    doc.bind("demo-error-text.text", "demo-error-text", "text", {"state": "demos.error"})

    details_box = vector("demo-details-box", {**box(422, 129, 105, 92), **NO_POINTER}, [
        path("box", [(0, 0), (U * 96, 0), (U * 105, U * 9), (U * 105, U * 83), (U * 96, U * 92), (0, U * 92)],
             fill=solid(token("rule.group"))),
    ])
    kind_lbl = label("demo-kind", PLACEHOLDER, {**box(425, 134, 99, 13), **typeface(FACE_BANK, 0.22, 13, token("text.active")),
                                                "overflow": keyword("hidden"), **NO_POINTER})
    status_lbl = label("demo-status", PLACEHOLDER, {**box(425, 149, 99, 13), **typeface(FACE_BANK, 0.21, 13, token("text.action")),
                                                    "overflow": keyword("hidden"), **NO_POINTER})
    detail_lbl = label("demo-detail", PLACEHOLDER, {**box(425, 165, 99, 52), **typeface(FACE_BANK, 0.19, 12, token("text.value")),
                                                    "white-space": keyword("normal"), "overflow": keyword("hidden"), **NO_POINTER})
    doc.bind("demo-kind.text", "demo-kind", "text", {"state": "demos.kind"})
    doc.bind("demo-status.text", "demo-status", "text", {"state": "demos.status"})
    doc.bind("demo-detail.text", "demo-detail", "text", {"state": "demos.detail"})
    doc.bind("demo-status.color", "demo-status", "color", [
        {"op": "select", "args": [{"state": "demos.playable"}, 0.6, 1.0]},
        {"op": "select", "args": [{"state": "demos.playable"}, 1.0, 0.749]},
        {"op": "select", "args": [{"state": "demos.playable"}, 1.0, 0.4]},
        1.0,
    ])

    play_btn = glow_button(doc, "demo_play", STR["play"], 422, 226, action="play", hint=STR["play"])
    refresh_btn = glow_button(doc, "demo_refresh", STR["refresh"], 422, 248, action="refresh", hint=STR["refresh"])
    delete_btn = glow_button(doc, "demo_delete", STR["delete"], 422, 270, event="deleteAsk", hint=STR["delete"])
    folder_btn = glow_button(doc, "demo_openfolder", STR["open.folder"], 422, 292, action="openFolder", hint=STR["open.folder"])
    folder_btn["properties"]["display"] = keyword("none")
    doc.bind("demo_play.enabled", "demo_play", "enabled", {"state": "demos.canPlay"})
    doc.bind("demo_delete.enabled", "demo_delete", "enabled", {"state": "demos.canDelete"})
    doc.bind("demo_openfolder.display", "demo_openfolder", "display",
             {"op": "select", "args": [{"state": "demos.canOpenFolder"}, "block", "none"]})

    content += [well, viewport, bar, empty, shot, shot_frame, error_overlay, details_box,
                kind_lbl, status_lbl, detail_lbl, play_btn, refresh_btn, delete_btn, folder_btn]

    # Delete confirmation modal showing the session's formatted demos.confirm prompt.
    question = label("deleteModal-body", PLACEHOLDER, {**box(30, 44, 300, 48), **typeface(FACE_BANK, 0.24, 16, token("text.active")),
                                                       "white-space": keyword("normal")})
    doc.bind("deleteModal-body.text", "deleteModal-body", "text", {"state": "demos.confirm"})
    delete_modal = dialog(doc, "deleteModal", STR["delete.title"], PLACEHOLDER, [
        ("delete_yes", STR["delete"], 61, None, "deleteConfirm", None),
        ("delete_no", STR["no"], 210, None, "deleteCancel", None),
    ], initial="delete_no", back="deleteCancel", contents=[question])
    doc.events["deleteAsk"] = [{"op": "action", "action": "soundForward"}, {"op": "call", "event": "deleteModalShow"}]
    doc.events["deleteCancel"] = [{"op": "action", "action": "soundBack"}, {"op": "call", "event": "deleteModalHide"}]
    doc.events["deleteConfirm"] = [{"op": "action", "action": "delete"}, {"op": "call", "event": "deleteModalHide"}]

    can_del = {"state": "demos.canDelete"}
    doc.events["onSecondary"] = [{"op": "if", "condition": {"op": "&&", "args": [can_del, {"op": "!", "args": [{"state": "deleteModal.visible"}]}]},
                                  "then": [{"op": "call", "event": "deleteAsk"}]}]
    add_tab_cycle_events(doc, "demos.filter", [(idx, f"demoFilter{idx}") for _id, _k, idx, _w in FILTERS],
                         guard={"op": "!", "args": [{"state": "deleteModal.visible"}]})
    doc.events["onBack"] = [{"op": "if", "condition": {"state": "deleteModal.visible"},
                             "then": [{"op": "call", "event": "deleteCancel"}],
                             "else": [{"op": "call", "event": "pageClose"}]}]

    owner = apply_bar(doc, STR["back"], 202, STR["hint"])
    return page_frame(doc, page_shell(doc, DEMOS_PLATE, DEMOS_BRIDGE, DEMOS_FLAIRS), content, owner, [delete_modal],
                      on_canvas=True, back="back", prompts=[*STANDARD, ("secondary", VERB_DELETE, {"when": can_del})],
                      initial_focus="demo_filter_all")
