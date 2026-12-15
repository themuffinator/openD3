#!/usr/bin/env python3
"""openD3's retained Doom 3 live subtitles overlay (guis/hud/subtitles.rui, roadmap GAME-09).

Two-line accessible dialogue caption plate in Doom 3's UAC slate/cyan style,
anchored bottom-centre above Doom 3's HUD strip so it never obscures health,
armour or weapon counters on 4:3, 16:10, 16:9 or ultrawide displays.

The session populates its state each frame from
soundSystem->GetSoundWorldFromId(SOUNDWORLD_GAME)->GetSubtitles(), plus any
ShowSubtitle() call or testSubtitle preview cue, respecting ui_subtitles,
ui_subtitleScale, ui_subtitleBackground, ui_subtitleSpeakers and
ui_subtitleUntranscribed.

build_doom3_menus.py writes the document.
"""

from __future__ import annotations

from doom3_menu_kit import (
    FACE_AN, FACE_BANK, FULL, NO_POINTER, Document, absolute, colour, font, group, keyword, label, length, number,
    path, pinned, rgb, solid, stroke, token, vector,
)

PLACEHOLDER = "#str_231308"
PANEL_W = 840.0
BOTTOM_Y = 612.0   # dp on 720 dp canvas: cleanly above Doom 3's bottom HUD bar


def subtitles_document() -> dict:
    doc = Document("opend3.subtitles")
    doc.state.update({
        "sub.visible": {"type": "boolean", "initial": False},
        "sub.lines": {"type": "number", "initial": 1},
        "sub.background": {"type": "number", "initial": 0.6},
        "sub.size": {"type": "number", "initial": 18},
        "sub.pitch": {"type": "number", "initial": 26},
        "sub.indent0": {"type": "number", "initial": 0},
        "sub.indent1": {"type": "number", "initial": 0},
        "sub.speaker0": {"type": "string", "initial": ""},
        "sub.line0": {"type": "string", "initial": ""},
        "sub.speaker1": {"type": "string", "initial": ""},
        "sub.line1": {"type": "string", "initial": ""},
    })

    def st(name: str) -> dict:
        return {"state": name}

    def op(name: str, *args) -> dict:
        return {"op": name, "args": list(args)}

    # Doom 3 UAC chamfered slate backing with subtle cyan hairline rim.
    cut = 10.0
    plate_shape = [
        (cut, 0), ({"fraction": 1, "dp": 0}, 0),
        ({"fraction": 1, "dp": 0}, {"fraction": 1, "dp": -cut}),
        ({"fraction": 1, "dp": -cut}, {"fraction": 1, "dp": 0}),
        (0, {"fraction": 1, "dp": 0}), (0, cut),
    ]
    rim_shape = [
        (cut, 0.75), ({"fraction": 1, "dp": -0.75}, 0.75),
        ({"fraction": 1, "dp": -0.75}, {"fraction": 1, "dp": -cut}),
        ({"fraction": 1, "dp": -cut}, {"fraction": 1, "dp": -0.75}),
        (0.75, {"fraction": 1, "dp": -0.75}), (0.75, cut),
    ]
    back = vector("sub-back", {**FULL, **NO_POINTER, "opacity": number(0.6)}, [
        path("fill", plate_shape, fill=solid(rgb("#071118", 1.0))),
        path("rim", rim_shape, stroke=stroke(solid(token("plate.outline", 0.55)), 1.2, minimum=1)),
    ])
    doc.bind("sub-back.opacity", "sub-back", "opacity", st("sub.background"))

    rows = []
    for row in range(2):
        indent = st(f"sub.indent{row}")
        row_top = op("+", 8, op("*", row, st("sub.pitch")))
        row_shown = {"op": ">", "args": [st("sub.lines"), 1]} if row == 1 else True

        spk_id = f"sub-speaker{row}"
        spk_props = {
            **absolute(left=16, top=8 + 26 * row, width=0, height=26),
            "font-family": font(FACE_BANK),
            "font-size": length(16.2),
            "line-height": length(26),
            "color": colour(token("text.action")),
            "white-space": keyword("nowrap"),
            "overflow": keyword("hidden"),
            "display": keyword("none"),
            **NO_POINTER,
        }
        spk_node = label(spk_id, PLACEHOLDER, spk_props)
        doc.bind(f"{spk_id}.text", spk_id, "text", st(f"sub.speaker{row}"))
        doc.bind(f"{spk_id}.font-size", spk_id, "font-size", op("*", st("sub.size"), 0.9))
        doc.bind(f"{spk_id}.line-height", spk_id, "line-height", st("sub.pitch"))
        doc.bind(f"{spk_id}.top", spk_id, "top", row_top)
        doc.bind(f"{spk_id}.height", spk_id, "height", st("sub.pitch"))
        doc.bind(f"{spk_id}.width", spk_id, "width", indent)
        spk_cond = op("&&", row_shown, op(">", indent, 0)) if row == 1 else op(">", indent, 0)
        doc.bind(f"{spk_id}.display", spk_id, "display", op("select", spk_cond, "block", "none"))

        txt_id = f"sub-line{row}"
        txt_props = {
            **absolute(left=16, top=8 + 26 * row, width=PANEL_W - 32, height=26),
            "font-family": font(FACE_AN),
            "font-size": length(18),
            "line-height": length(26),
            "color": colour(token("text.active")),
            "white-space": keyword("nowrap"),
            "overflow": keyword("hidden"),
            "display": keyword("block" if row == 0 else "none"),
            **NO_POINTER,
        }
        txt_node = label(txt_id, PLACEHOLDER, txt_props)
        doc.bind(f"{txt_id}.text", txt_id, "text", st(f"sub.line{row}"))
        doc.bind(f"{txt_id}.font-size", txt_id, "font-size", st("sub.size"))
        doc.bind(f"{txt_id}.line-height", txt_id, "line-height", st("sub.pitch"))
        doc.bind(f"{txt_id}.top", txt_id, "top", row_top)
        doc.bind(f"{txt_id}.height", txt_id, "height", st("sub.pitch"))
        doc.bind(f"{txt_id}.left", txt_id, "left", op("+", 16, indent))
        doc.bind(f"{txt_id}.width", txt_id, "width", op("-", PANEL_W - 32, indent))
        if row == 1:
            doc.bind(f"{txt_id}.display", txt_id, "display", op("select", row_shown, "block", "none"))

        rows.extend((spk_node, txt_node))

    panel_h = op("+", 16, op("*", st("sub.lines"), st("sub.pitch")))
    panel_props = {
        "position": keyword("absolute"),
        "left": length(50, "%"),
        "margin-left": length(-PANEL_W / 2),
        "top": length(BOTTOM_Y - 42),
        "width": length(PANEL_W),
        "height": length(42),
        "display": keyword("none"),
        **NO_POINTER,
    }
    panel = group("sub-panel", panel_props, [back, *rows])
    doc.bind("sub-panel.top", "sub-panel", "top", op("-", BOTTOM_Y, panel_h))
    doc.bind("sub-panel.height", "sub-panel", "height", panel_h)
    doc.bind("sub-panel.display", "sub-panel", "display", op("select", st("sub.visible"), "block", "none"))

    # Pin the 720 dp subtitle band to the bottom edge so subtitles stay anchored
    # above Doom 3's HUD strip on both widescreen and tall/portrait views.
    band = group("stage-low", {**pinned("bottom"), **NO_POINTER}, [panel])
    root = group("screen", {**FULL, **NO_POINTER, "font-family": font(FACE_AN), "font-size": length(18),
                            "color": colour(token("text.active"))}, [band])
    return doc.build(root)
