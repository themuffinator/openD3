#!/usr/bin/env python3
"""openD3's retained Doom 3 pull-down console (guis/console.rui, roadmap MENU-08).

The console keeps its own model and input (src/framework/Console.cpp):
scrollback, edit line, history, autocomplete and text selection. This document
presents them in Doom 3's UAC obsidian-slate and cyan palette using the shipped
Doom 3 fonts (``an``, ``bank`` and ``english``). Each frame the console is down
it publishes what shows as state and reads back the laid-out boxes
(UI_RetainedNodeRect) and text carets (UI_RetainedTextCarets), keeping mouse
hit-testing and selection aligned with the rendered glyphs at every resolution.

``tools/tests/console_presentation_contract.py`` pins the slot counts and
metrics here to ``src/framework/ConsolePresentation.h`` and ``Console.cpp``.
``build_doom3_menus.py`` writes ``content/baseod3/pak0/guis/console.rui``.
"""
from __future__ import annotations

from doom3_menu_kit import (
    FACE_AN, FACE_BANK, FACE_DEFAULT, NO_POINTER, Document, absolute, colour, font, group, keyword, label, length,
    number, path, rgb, solid, stroke, token, vector,
)
from doom3_menu_pages import PLACEHOLDER

# Figures pinned to src/framework/ConsolePresentation.h and Console.cpp by
# tools/tests/console_presentation_contract.py.
ROWS = 44                 # log rows: fills a full-height console at 720 dp
SEGMENTS = 4              # coloured runs per row; trailing text shares the last run
NOTIFY_ROWS = 4           # Console.cpp NUM_CON_TIMES
COMPLETION_ROWS = 8       # Console.cpp CON_COMPLETION_MAX_VISIBLE
ROW_H = 16.0              # dp: one log row
LOG_FONT = 13.0
INPUT_FONT = 14.0
HEADER_H = 30.0           # dp: title band
FIELD_H = 32.0            # dp: edit-line input field
FIELD_GAP = 8.0           # dp: vertical margin above and below the field
FOOTER_H = FIELD_H + 2 * FIELD_GAP
SIDE = 20.0               # dp: horizontal inset from safe-area edges
SCROLL_W = 10.0           # dp: scrollbar lane along the log's trailing edge
COMP_ROW_H = 20.0         # dp: one autocomplete row
COMP_PAD = 4.0            # dp: autocomplete card inset above and below rows
COMP_FOOTER_H = 22.0      # dp: autocomplete card metadata footer bar
COMP_DEFAULT_X = SIDE + 22.0  # dp: default left anchor aligned with edit text start
CUT = 12.0                # dp: 45-degree UAC chamfer cut at the leading foot
RULER = 100.0             # dp: ruler box side for pixel-to-dp conversion

TITLE = "#str_233604"     # CONSOLE

# Doom 3 UAC obsidian-slate + cyan console palette (derived from doom3_menu_kit TOKENS).
BODY_TOP = [0.02, 0.035, 0.052, 0.95]
BODY_BOTTOM = [0.035, 0.06, 0.088, 0.92]
RAIL = token("plate.outline", 0.85)       # #99CCFF crisp UAC rail
RIM = token("chrome.glow", 0.34)          # #80B2CC soft drop glow under the rail
RIM_CLEAR = token("chrome.glow", 0.0)
ACCENT = token("text.action")             # #99FFFF luminous UAC cyan
ACCENT_DATA = token("text.data")          # #FFBF66 warm UAC amber (hits & modified CVars)
VALUE = token("text.value")               # #99CCCC cool teal-cyan (defaults & counts)
TEXT_TITLE = token("text.action", 0.82)
TEXT_TERTIARY = token("text.value", 0.72)
TEXT_META = rgb("#B4D4E6", 0.94)
INSET = rgb("#060C12", 0.94)
COMP_BACKING = rgb("#070F18", 0.98)
COMP_FOOTER_BG = rgb("#04090F", 0.98)
SELECTION = rgb("#4C98B8", 0.45)
RULE = token("plate.outline", 0.14)
CLEAR = [0.0, 0.0, 0.0, 0.0]
DEFAULT_LOG_COLOUR = 0xCBE6F5


def _state(name: str) -> dict:
    return {"state": name}


def _op(name: str, *args) -> dict:
    return {"op": name, "args": list(args)}


def _shown(condition) -> dict:
    return _op("select", condition, "block", "none")


def _packed_colour(state: str, alpha: float) -> list:
    """Unpack a 0xRRGGBB number into four normalised RGBA components."""
    value = _state(state)
    red = _op("floor", _op("/", value, 65536))
    green = _op("-", _op("floor", _op("/", value, 256)), _op("*", red, 256))
    blue = _op("-", value, _op("*", _op("floor", _op("/", value, 256)), 256))
    return [_op("/", red, 255), _op("/", green, 255), _op("/", blue, 255), alpha]


def _console_face(face: str, size_dp: float, line_dp: float, tint: list[float], align: str = "left") -> dict:
    return {
        "font-family": font(face),
        "font-size": length(size_dp),
        "line-height": length(line_dp),
        "color": colour(tint),
        "text-align": keyword(align),
        "white-space": keyword("pre"),
    }


def _declare(doc: Document, name: str, kind: str, initial) -> str:
    doc.state[name] = {"type": kind, "initial": initial}
    return name


def _bound_text(doc: Document, ident: str, state: str, props: dict) -> dict:
    node = label(ident, PLACEHOLDER, props)
    doc.bind(f"{ident}.text", ident, "text", _state(state))
    return node


def _flex_row(ident: str, children: list, props: dict) -> dict:
    return group(ident, {
        "display": keyword("flex"),
        "flex-direction": keyword("row"),
        "align-items": keyword("flex-start"),
        **props,
    }, children)


def _segments(doc: Document, prefix: str, state: str, size: float, line: float) -> list:
    """Coloured runs for one log or notify row: <state>s<j> text, <state>c<j> colour."""
    runs = []
    for j in range(SEGMENTS):
        ident = f"{prefix}-s{j}"
        _declare(doc, f"{state}s{j}", "string", "")
        _declare(doc, f"{state}c{j}", "number", DEFAULT_LOG_COLOUR)
        run = _bound_text(doc, ident, f"{state}s{j}", {
            **_console_face(FACE_AN, size, line, [1, 1, 1, 0.92]),
            "display": keyword("block"),
            "flex-shrink": number(0),
            **NO_POINTER,
        })
        doc.bind(f"{ident}.color", ident, "color", _packed_colour(f"{state}c{j}", 0.94))
        runs.append(run)
    return runs


def _log_rows(doc: Document) -> dict:
    """ROWS log lines rising from the bottom (row 0 = newest visible line)."""
    _declare(doc, "con.scroll", "number", 0)
    rows = []
    for i in range(ROWS):
        ident, state = f"con-row-{i}", f"con.r{i}"
        _declare(doc, f"{state}sl", "number", 0)
        _declare(doc, f"{state}sw", "number", 0)
        band = group(f"{ident}-sel", {
            **absolute(left=0, top=1, width=0, height=ROW_H - 2),
            "display": keyword("none"),
            "background-color": colour(SELECTION),
            **NO_POINTER,
        })
        doc.bind(f"{ident}-sel.left", f"{ident}-sel", "left", _state(f"{state}sl"))
        doc.bind(f"{ident}-sel.width", f"{ident}-sel", "width", _state(f"{state}sw"))
        doc.bind(f"{ident}-sel.display", f"{ident}-sel", "display", _shown(_op(">", _state(f"{state}sw"), 0)))
        text = _flex_row(f"{ident}-text", _segments(doc, ident, state, LOG_FONT, ROW_H), {
            **absolute(left=0, top=0, height=ROW_H),
            "width": length(100, "%"),
            **NO_POINTER,
        })
        rows.append(group(ident, {
            **absolute(left=0, bottom=i * ROW_H, height=ROW_H),
            "width": length(100, "%"),
            **NO_POINTER,
        }, [band, text]))
    stack = group("con-rows", {
        **absolute(left=0, bottom=0, height=ROWS * ROW_H),
        "width": length(100, "%"),
        **NO_POINTER,
    }, rows)
    doc.bind("con-rows.bottom", "con-rows", "bottom", _op("-", 0, _state("con.scroll")))
    measure = label("con-measure", PLACEHOLDER, {
        **absolute(left=0, top=0, width=1, height=ROW_H),
        **_console_face(FACE_AN, LOG_FONT, ROW_H, CLEAR),
        "opacity": number(0),
        **NO_POINTER,
    })
    return group("con-log", {
        **absolute(left=SIDE, right=SIDE + SCROLL_W, top=HEADER_H + 4, bottom=FOOTER_H + 2),
        "overflow": keyword("hidden"),
        **NO_POINTER,
    }, [stack, measure])


def _scrollbar(doc: Document, ident: str, prefix: str, props: dict) -> dict:
    """Thin cyan scrollbar that expands smoothly on pointer hover."""
    for key, initial in (("top", 0), ("size", 100), ("hover", 0)):
        _declare(doc, f"{prefix}{key}", "number", initial)
    _declare(doc, f"{prefix}shown", "boolean", False)
    hover = _state(f"{prefix}hover")
    track = group(f"{ident}-track", {
        **absolute(right=0, top=0, width=2),
        "height": length(100, "%"),
        "background-color": colour(token("plate.outline", 0.12)),
        **NO_POINTER,
    })
    doc.bind(f"{ident}-track.width", f"{ident}-track", "width", _op("+", 2, _op("*", hover, 3)))
    thumb = group(f"{ident}-thumb", {
        **absolute(right=0, width=2),
        "top": length(0, "%"),
        "height": length(100, "%"),
        "background-color": colour(RAIL),
        "opacity": number(0.68),
        **NO_POINTER,
    })
    doc.bind(f"{ident}-thumb.top", f"{ident}-thumb", "top", _state(f"{prefix}top"))
    doc.bind(f"{ident}-thumb.height", f"{ident}-thumb", "height", _state(f"{prefix}size"))
    doc.bind(f"{ident}-thumb.width", f"{ident}-thumb", "width", _op("+", 2, _op("*", hover, 3)))
    doc.bind(f"{ident}-thumb.opacity", f"{ident}-thumb", "opacity", _op("+", 0.68, _op("*", hover, 0.3)))
    node = group(ident, {**props, "display": keyword("none"), **NO_POINTER}, [track, thumb])
    doc.bind(f"{ident}.display", ident, "display", _shown(_state(f"{prefix}shown")))
    return node


def _below_chip(doc: Document) -> dict:
    """Unread-lines indicator chip at the log's trailing foot when scrolled back."""
    _declare(doc, "con.below", "number", 0)
    chevron = vector("con-below-arrow", {**absolute(left=8, top=7, width=8, height=6), **NO_POINTER}, [
        path("chevron", [(0, 0), (4, 5), (8, 0)], closed=False, stroke=stroke(solid(ACCENT), 1.5, minimum=1)),
    ])
    count = label("con-below-count", PLACEHOLDER, {
        **absolute(left=22, top=0, height=20),
        **_console_face(FACE_BANK, 12.0, 20.0, token("text.action", 0.92)),
        **NO_POINTER,
    })
    doc.bind("con-below-count.text", "con-below-count", "text", _op("numberText", _state("con.below")))
    chip = group("con-below", {
        **absolute(right=SIDE + SCROLL_W + 6, bottom=FOOTER_H + 8, width=68, height=20),
        "background-color": colour(COMP_BACKING),
        "border-width": length(1),
        "border-color": colour(token("plate.outline", 0.65)),
        "display": keyword("none"),
        **NO_POINTER,
    }, [chevron, count])
    doc.bind("con-below.display", "con-below", "display", _shown(_op(">", _state("con.below"), 0)))
    return chip


def _keyboard_key(doc: Document) -> dict:
    """On-screen keyboard toggle button docked at the edit field's trailing end."""
    lit = _state("con.keys")
    tint = token("text.action")
    parts = [path("body", [(1, 3), (19, 3), (19, 14), (1, 14)], stroke=stroke(solid(tint), 1.5, minimum=1))]
    for row, (y, count) in enumerate(((6, 5), (9, 5))):
        for column in range(count):
            x = 3.5 + column * 3.2
            parts.append(path(f"k{row}{column}", [(x, y), (x + 1.6, y), (x + 1.6, y + 1.4), (x, y + 1.4)], fill=solid(tint)))
    parts.append(path("space", [(6, 12), (14, 12)], closed=False, stroke=stroke(solid(tint), 1.2, minimum=1)))
    glyph = vector("con-keys-glyph", {
        **absolute(left=6, top=7, width=20, height=17),
        "opacity": number(0.55),
        **NO_POINTER,
    }, parts)
    doc.bind("con-keys-glyph.opacity", "con-keys-glyph", "opacity",
             _op("select", lit, 1, _op("select", _state("con.keysHot"), 0.85, 0.5)))
    band = group("con-keys-lit", {
        **absolute(left=4, top=FIELD_H - 5, width=24, height=2),
        "background-color": colour(ACCENT),
        "display": keyword("none"),
        **NO_POINTER,
    })
    doc.bind("con-keys-lit.display", "con-keys-lit", "display", _shown(lit))
    return group("con-keys", {**absolute(right=4, top=0, width=32, height=FIELD_H), **NO_POINTER}, [glyph, band])


def _edit_line(doc: Document) -> dict:
    """Command input field: chamfered trough, cyan prompt, selection, caret, ghost hint and OSK toggle."""
    for name in ("con.inBefore", "con.inSel", "con.inAfter", "con.inGhost"):
        _declare(doc, name, "string", "")
    for name, initial in (("con.caretStart", False), ("con.caretEnd", True), ("con.caretOn", True), ("con.overstrike", False),
                          ("con.focusInput", True), ("con.keys", False), ("con.keysHot", False)):
        _declare(doc, name, "boolean", initial)
    entry = {
        **_console_face(FACE_AN, INPUT_FONT, FIELD_H, [1, 1, 1, 0.96]),
        "display": keyword("block"),
        "flex-shrink": number(0),
        **NO_POINTER,
    }
    before = _bound_text(doc, "con-in-before", "con.inBefore", entry)
    selected = _bound_text(doc, "con-in-sel", "con.inSel", {**entry, "background-color": colour(SELECTION)})
    after = _bound_text(doc, "con-in-after", "con.inAfter", entry)
    ghost = _bound_text(doc, "con-in-ghost", "con.inGhost", {**entry, "color": colour(token("text.value", 0.42))})
    advance = round(0.62 * INPUT_FONT, 3)
    carets = []
    for ident, state in (("con-caret-a", "con.caretStart"), ("con-caret-b", "con.caretEnd")):
        bar = group(f"{ident}-bar", {
            **absolute(left=0, top=(FIELD_H - 18) / 2, width=2, height=18),
            "background-color": colour(ACCENT),
            **NO_POINTER,
        })
        overstrike = _state("con.overstrike")
        doc.bind(f"{ident}-bar.width", f"{ident}-bar", "width", _op("select", overstrike, advance, 2))
        doc.bind(f"{ident}-bar.height", f"{ident}-bar", "height", _op("select", overstrike, 2, 18))
        doc.bind(f"{ident}-bar.top", f"{ident}-bar", "top", _op("select", overstrike, (FIELD_H + 18) / 2 - 2, (FIELD_H - 18) / 2))
        at = group(ident, {
            "position": keyword("relative"),
            "display": keyword("none"),
            "width": length(0),
            "height": length(FIELD_H),
            "flex-shrink": number(0),
            **NO_POINTER,
        }, [bar])
        doc.bind(f"{ident}.display", ident, "display", _shown(_op("&&", _state(state), _state("con.caretOn"))))
        carets.append(at)
    line = _flex_row("con-in-line", [before, carets[0], selected, carets[1], after, ghost], {
        **absolute(left=0, top=0, height=FIELD_H),
        "width": length(4000),
        **NO_POINTER,
    })
    measure = label("con-in-measure", PLACEHOLDER, {
        **absolute(left=0, top=0, width=1, height=FIELD_H),
        **_console_face(FACE_AN, INPUT_FONT, FIELD_H, CLEAR),
        "opacity": number(0),
        **NO_POINTER,
    })
    view = group("con-in-view", {
        **absolute(left=30, right=44, top=0, height=FIELD_H),
        "overflow": keyword("hidden"),
        **NO_POINTER,
    }, [line, measure])
    focus = _state("con.focusInput")
    trough = vector("con-field-trough", {
        **absolute(left=0, top=0),
        "width": length(100, "%"),
        "height": length(100, "%"),
        **NO_POINTER,
    }, [path("fill", [(0, 0), ({"fraction": 1, "dp": -6}, 0), ({"fraction": 1}, 6),
                      ({"fraction": 1}, {"fraction": 1}), (6, {"fraction": 1}),
                      (0, {"fraction": 1, "dp": -6})], fill=solid(INSET))])
    frame = vector("con-field-frame", {
        **absolute(left=0, top=0),
        "width": length(100, "%"),
        "height": length(100, "%"),
        "opacity": number(0.85),
        **NO_POINTER,
    }, [path("frame", [(0.5, 0.5), ({"fraction": 1, "dp": -6}, 0.5), ({"fraction": 1, "dp": -0.5}, 6),
                       ({"fraction": 1, "dp": -0.5}, {"fraction": 1, "dp": -0.5}),
                       (6, {"fraction": 1, "dp": -0.5}), (0.5, {"fraction": 1, "dp": -6})],
             stroke=stroke(solid(token("plate.outline")), 1, minimum=1))])
    doc.bind("con-field-frame.opacity", "con-field-frame", "opacity", _op("select", focus, 0.85, 0.28))
    prompt = vector("con-prompt", {**absolute(left=11, top=(FIELD_H - 12) / 2, width=8, height=12), **NO_POINTER}, [
        path("chevron", [(1, 1), (7, 6), (1, 11)], closed=False, stroke=stroke(solid(ACCENT), 2, minimum=1)),
    ])
    keys = _keyboard_key(doc)
    return group("con-field", {
        **absolute(left=SIDE, right=SIDE, bottom=FIELD_GAP, height=FIELD_H),
        **NO_POINTER,
    }, [trough, frame, prompt, view, keys])


def _completion(doc: Document) -> dict:
    """Autocomplete popup over the edit line: COMPLETION_ROWS matches + metadata footer."""
    for name, initial in (("con.compX", COMP_DEFAULT_X), ("con.compW", 240), ("con.compH", 0),
                          ("con.compSel", -1), ("con.compHover", -1)):
        _declare(doc, name, "number", initial)
    for name, initial in (("con.comp", False), ("con.compFooter", False)):
        _declare(doc, name, "boolean", initial)
    for name in ("con.compMeta", "con.compCount"):
        _declare(doc, name, "string", "")
    run_base = {
        **_console_face(FACE_AN, LOG_FONT, COMP_ROW_H, [1, 1, 1, 0.92]),
        "display": keyword("block"),
        "flex-shrink": number(0),
        **NO_POINTER,
    }
    hit_style = {**run_base, "color": colour(ACCENT)}
    rows = []
    for i in range(COMPLETION_ROWS):
        ident, state = f"con-comp-row-{i}", f"con.cm{i}"
        for suffix in ("n", "h", "t", "v"):
            _declare(doc, f"{state}{suffix}", "string", "")
        _declare(doc, f"{state}m", "boolean", False)
        hover = group(f"{ident}-hover", {
            **absolute(left=0, top=0, height=COMP_ROW_H),
            "width": length(100, "%"),
            "background-color": colour(token("plate.outline", 0.12)),
            "display": keyword("none"),
            **NO_POINTER,
        })
        doc.bind(f"{ident}-hover.display", f"{ident}-hover", "display",
                 _shown(_op("&&", _op("==", _state("con.compHover"), i), _op("!=", _state("con.compSel"), i))))
        band = group(f"{ident}-sel", {
            **absolute(left=0, top=0, height=COMP_ROW_H),
            "width": length(100, "%"),
            "background-color": colour(SELECTION),
            "display": keyword("none"),
            **NO_POINTER,
        })
        doc.bind(f"{ident}-sel.display", f"{ident}-sel", "display", _shown(_op("==", _state("con.compSel"), i)))
        name = _bound_text(doc, f"{ident}-name", f"{state}n", run_base)
        hit = _bound_text(doc, f"{ident}-hit", f"{state}h", hit_style)
        tail = _bound_text(doc, f"{ident}-tail", f"{state}t", run_base)
        label_row = _flex_row(f"{ident}-label", [name, hit, tail], {
            **absolute(left=10, top=0, height=COMP_ROW_H),
            **NO_POINTER,
        })
        value = _bound_text(doc, f"{ident}-value", f"{state}v", {
            **absolute(right=14, top=0, height=COMP_ROW_H),
            **_console_face(FACE_AN, LOG_FONT, COMP_ROW_H, token("text.value", 0.85), "right"),
            **NO_POINTER,
        })
        modified = _state(f"{state}m")
        doc.bind(f"{ident}-value.color", f"{ident}-value", "color",
                 [_op("select", modified, c, v) for c, v in zip(ACCENT_DATA, token("text.value", 0.85))])
        rows.append(group(ident, {
            **absolute(left=0, top=COMP_PAD + i * COMP_ROW_H, height=COMP_ROW_H),
            "width": length(100, "%"),
            **NO_POINTER,
        }, [hover, band, label_row, value]))
    backing = group("con-comp-backing", {
        **absolute(left=0, top=0),
        "width": length(100, "%"),
        "height": length(100, "%"),
        "background-color": colour(COMP_BACKING),
        "border-width": length(1),
        "border-color": colour(RAIL),
        "box-sizing": keyword("border-box"),
        **NO_POINTER,
    })
    marker = vector("con-comp-marker", {**absolute(right=0, top=0, width=8, height=8), **NO_POINTER}, [
        path("marker", [(0, 0), (8, 0), (8, 8)], fill=solid(token("text.action", 0.9))),
    ])
    bar = _scrollbar(doc, "con-comp-scroll", "con.cs", {
        **absolute(right=4, top=COMP_PAD + 2, bottom=COMP_PAD + 2, width=5),
    })
    doc.bind("con-comp-scroll.bottom", "con-comp-scroll", "bottom",
             _op("select", _state("con.compFooter"), COMP_FOOTER_H + COMP_PAD + 2, COMP_PAD + 2))
    footer_rule = group("con-comp-footer-rule", {
        **absolute(left=1, right=1, top=0, height=1),
        "background-color": colour(RULE),
        **NO_POINTER,
    })
    footer_meta = _bound_text(doc, "con-comp-meta", "con.compMeta", {
        **absolute(left=10, right=74, top=1, height=COMP_FOOTER_H - 1),
        **_console_face(FACE_AN, 11.5, COMP_FOOTER_H - 1, TEXT_META),
        "overflow": keyword("hidden"),
        **NO_POINTER,
    })
    footer_count = _bound_text(doc, "con-comp-count", "con.compCount", {
        **absolute(right=10, top=1, height=COMP_FOOTER_H - 1),
        **_console_face(FACE_BANK, 11.0, COMP_FOOTER_H - 1, token("text.value", 0.85), "right"),
        **NO_POINTER,
    })
    footer = group("con-comp-footer", {
        **absolute(left=1, right=1, bottom=1, height=COMP_FOOTER_H),
        "background-color": colour(COMP_FOOTER_BG),
        "display": keyword("none"),
        **NO_POINTER,
    }, [footer_rule, footer_meta, footer_count])
    doc.bind("con-comp-footer.display", "con-comp-footer", "display", _shown(_state("con.compFooter")))
    card = group("con-comp", {
        **absolute(left=COMP_DEFAULT_X, bottom=FOOTER_H - FIELD_GAP + 4, width=240, height=0),
        "display": keyword("none"),
        "overflow": keyword("hidden"),
        **NO_POINTER,
    }, [backing, marker, *rows, bar, footer])
    doc.bind("con-comp.left", "con-comp", "left", _state("con.compX"))
    doc.bind("con-comp.width", "con-comp", "width", _state("con.compW"))
    doc.bind("con-comp.height", "con-comp", "height", _state("con.compH"))
    doc.bind("con-comp.display", "con-comp", "display", _shown(_state("con.comp")))
    return card


def _panel(doc: Document) -> dict:
    """The dropped console panel: con.panelH dp tall, positioned at con.top."""
    _declare(doc, "con.panelH", "number", 360)
    _declare(doc, "con.top", "number", 0)
    _declare(doc, "con.version", "string", "")
    far = 1400.0
    body = [(-far, -far), ({"fraction": 1, "dp": far}, -far), ({"fraction": 1, "dp": far}, {"fraction": 1}),
            (CUT, {"fraction": 1}), (0, {"fraction": 1, "dp": -CUT}), (-far, {"fraction": 1, "dp": -CUT})]
    rail = [({"fraction": 1, "dp": far}, {"fraction": 1, "dp": -0.5}), (CUT, {"fraction": 1, "dp": -0.5}),
            (0, {"fraction": 1, "dp": -CUT}), (-far, {"fraction": 1, "dp": -CUT})]
    rim = [({"fraction": 1, "dp": far}, {"fraction": 1}), (CUT, {"fraction": 1}), (CUT + 18, {"fraction": 1, "dp": 18}),
           ({"fraction": 1, "dp": far}, {"fraction": 1, "dp": 18})]
    backing = vector("con-backing", {
        **absolute(left=0, top=0),
        "width": length(100, "%"),
        "height": length(100, "%"),
        **NO_POINTER,
    }, [
        path("glow", rim, fill={"type": "linear", "from": [0, {"fraction": 1}], "to": [0, {"fraction": 1, "dp": 18}],
                                "stops": [{"at": 0, "color": colour(RIM)}, {"at": 1, "color": colour(RIM_CLEAR)}]}),
        path("fill", body, fill={"type": "linear", "from": [0, 0], "to": [0, {"fraction": 1}],
                                 "stops": [{"at": 0, "color": colour(BODY_TOP)}, {"at": 1, "color": colour(BODY_BOTTOM)}]}),
        path("rail", rail, closed=False, stroke=stroke(solid(RAIL), 1.5, minimum=1)),
    ])
    title = label("con-title", TITLE, {
        **absolute(left=SIDE, top=5, height=22),
        **_console_face(FACE_DEFAULT, 16.0, 22.0, TEXT_TITLE),
        **NO_POINTER,
    })
    marker = vector("con-title-marker", {**absolute(left=SIDE - 12, top=11, width=7, height=7), **NO_POINTER}, [
        path("marker", [(0, 0), (7, 0), (7, 7)], fill=solid(token("text.action", 0.9))),
    ])
    version = _bound_text(doc, "con-version", "con.version", {
        **absolute(right=SIDE, top=7, height=20),
        **_console_face(FACE_BANK, 12.0, 20.0, TEXT_TERTIARY, "right"),
        **NO_POINTER,
    })
    rule = group("con-rule", {
        **absolute(left=SIDE, right=SIDE, top=HEADER_H, height=1),
        "background-color": colour(RULE),
        **NO_POINTER,
    })
    bar = _scrollbar(doc, "con-scroll", "con.ls", {
        **absolute(right=SIDE, top=HEADER_H + 6, bottom=FOOTER_H + 4, width=SCROLL_W),
    })
    node = group("con-panel", {
        **absolute(left=0, top=0, height=360),
        "width": length(100, "%"),
        "display": keyword("none"),
        **NO_POINTER,
    }, [backing, marker, title, version, rule, _log_rows(doc), bar, _below_chip(doc), _edit_line(doc), _completion(doc)])
    doc.bind("con-panel.height", "con-panel", "height", _state("con.panelH"))
    doc.bind("con-panel.top", "con-panel", "top", _state("con.top"))
    doc.bind("con-panel.display", "con-panel", "display", _shown(_state("con.open")))
    return node


def _notify(doc: Document) -> dict:
    """Transient console notify lines at the view's top while the panel is closed."""
    rows = []
    for i in range(NOTIFY_ROWS):
        ident, state = f"con-note-{i}", f"con.n{i}"
        _declare(doc, f"{state}on", "boolean", False)
        row = _flex_row(ident, _segments(doc, ident, state, LOG_FONT, 18), {
            "position": keyword("relative"),
            "display": keyword("none"),
            "height": length(18),
            "padding-left": length(6),
            "padding-right": length(6),
            "background-color": colour(rgb("#050B11", 0.65)),
            "margin-bottom": length(2),
            **NO_POINTER,
        })
        doc.bind(f"{ident}.display", ident, "display", _op("select", _state(f"{state}on"), "flex", "none"))
        rows.append(row)
    return group("con-notify", {
        **absolute(left=SIDE - 6, top=10),
        "display": keyword("flex"),
        "flex-direction": keyword("column"),
        "align-items": keyword("flex-start"),
        **NO_POINTER,
    }, rows)


def console_document() -> dict:
    """Build guis/console.rui in Doom 3's UAC slate/cyan design."""
    doc = Document("opend3.console")
    _declare(doc, "con.open", "boolean", False)
    ruler = group("con-ruler", {**absolute(left=0, top=0, width=RULER, height=RULER), **NO_POINTER})
    root = group("screen", {
        **absolute(left=0, top=0),
        "width": length(100, "%"),
        "height": length(100, "%"),
        "font-family": font(FACE_AN),
        "font-size": length(LOG_FONT),
        "color": colour([1, 1, 1, 0.92]),
        **NO_POINTER,
    }, [ruler, _notify(doc), _panel(doc)])
    return doc.build(root)
