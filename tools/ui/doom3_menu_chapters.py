#!/usr/bin/env python3
"""openD3's retained Doom 3 Chapters (level selection) page (guis/menu/chapters.rui).

Built in Doom 3's slate/cyan Load Game plate language (doom3_menu_pages.py):
every campaign level in campaign order under LEVEL and STATUS columns, locked
levels recessed and disabled, unlocked levels showing Autosave or Fresh start,
a 4:3 levelshot preview and chamfered details card, a fresh-start difficulty
stepper (respecting g_nightmare), START CHAPTER, and a bottom-notched BACK bar
returning to the title's SINGLE PLAYER menu.

Wires directly to idSessionLocal's PublishCampaignChapters and
Session_HandleCampaignPageRequest in src/framework/Session.cpp and
src/framework/Session_menu.cpp.

build_doom3_menus.py writes the document.
"""

from __future__ import annotations

from doom3_menu_kit import (
    FACE_AN, FACE_BANK, FACE_DEFAULT, FULL, NO_POINTER, U, Document, box, colour, group, item_outline, keyword,
    label, length, number, path, picture, rgb, solid, stroke, token, typeface, vector,
)
from doom3_menu_options import apply_bar, row_plate
from doom3_menu_pages import (
    EDGE, PLACEHOLDER, ROW_H, WHOLE, glow_button, page_frame, page_shell, row_parts, scroll_bar, title_and_rule,
)
from doom3_menu_prompts import STANDARD

CHAPTER_ROWS = 32   # matches openQ4's CHAPTER_ROWS; Doom 3's campaign has 27 levels
LIST_W = 334.0      # u: viewport width beside the 16 u scrollbar inside the 354 u well
SIDE_X = 366.0      # u: trailing preview/detail column leading edge
SIDE_W = 156.0      # u: generous width for levelshot, name, wrapped detail and difficulty stepper

# Load plate with a centered bottom notch for the BACK bar (same notch geometry as DEMOS).
CHAPTERS_PLATE = [
    (72, 45), (554, 45), (586, 77), (586, 182), (578, 190), (578, 356), (556, 378),
    (412, 378), (397, 363), (239, 363), (224, 378), (82, 378), (50, 346), (50, 67),
]
# Leading-side bridge meeting SINGLE PLAYER (nav_first) clear of the centered BACK bar.
CHAPTERS_BRIDGE = [(53, 380), (222, 380), (206, 396), (190, 396), (174, 412), (85, 412)]
CHAPTERS_FLAIRS = [
    [(580, 191), (587, 184), (587, 265), (580, 272)],
    [(426, 380), (546, 380), (539, 387), (419, 387)],
]

STR = {
    "chapters": "#str_231280",
    "chapters.hint": "#str_231576",
    "level": "#str_231281",
    "status": "#str_231282",
    "start.chapter": "#str_231289",
    "back": "#str_230045",
    "difficulty": "#str_42009",
    "skill0": "#str_04089",
    "skill1": "#str_04091",
    "skill2": "#str_04093",
    "skill3": "#str_04095",
}


def _chapter_row(doc: Document, index: int) -> dict:
    """One campaign level row: numbered level name at the leading edge and
    status (Autosave / Fresh start / Locked) right-aligned at the trailing edge.
    Locked rows are dimmed and disabled; Accept on an unlocked row selects it,
    and Accept on the already-selected row starts the chapter."""
    ident, key = f"row-{index}", f"chapter.row{index}"
    doc.state[f"{key}.name"] = {"type": "string", "initial": ""}
    doc.state[f"{key}.location"] = {"type": "string", "initial": ""}
    doc.state[f"{key}.open"] = {"type": "boolean", "initial": False}
    doc.state[f"{key}.saved"] = {"type": "boolean", "initial": False}

    cell = {"overflow": keyword("hidden"), **NO_POINTER}
    name = label(f"{ident}-name", PLACEHOLDER, {
        **box(4, 0, 240, ROW_H), **typeface(FACE_AN, 0.24, ROW_H, rgb("#FFFFFF", 0.8)), **cell,
    })
    status = label(f"{ident}-location", PLACEHOLDER, {
        **box(246, 0, LIST_W - 250, ROW_H), **typeface(FACE_BANK, 0.22, ROW_H, token("text.value"), "right"), **cell,
    })
    doc.bind(f"{ident}-name.text", f"{ident}-name", "text", {"state": f"{key}.name"})
    doc.bind(f"{ident}-location.text", f"{ident}-location", "text", {"state": f"{key}.location"})

    is_open = {"state": f"{key}.open"}
    is_saved = {"state": f"{key}.saved"}
    # Status colour follows availability directly (no state timeline on this node).
    doc.bind(f"{ident}-location.color", f"{ident}-location", "color", [
        {"op": "select", "args": [is_open, 0.6, 1.0]},
        {"op": "select", "args": [is_open, {"op": "select", "args": [is_saved, 1.0, 0.8]}, 1.0]},
        {"op": "select", "args": [is_open, {"op": "select", "args": [is_saved, 1.0, 0.8]}, 1.0]},
        {"op": "select", "args": [is_open, 1.0, 0.38]},
    ])

    chapter_idx = {"op": "+", "args": [{"state": "chapter.first"}, index]}
    is_selected = {"op": "==", "args": [{"state": "chapter.selected"}, chapter_idx]}
    doc.bind(f"{ident}.display", ident, "display",
             {"op": "select", "args": [{"op": "<", "args": [chapter_idx, {"state": "chapter.count"}]}, "block", "none"]})
    doc.bind(f"{ident}.enabled", ident, "enabled", is_open)
    doc.bind(f"{ident}-selected.display", f"{ident}-selected", "display",
             {"op": "select", "args": [is_selected, "block", "none"]})

    event = f"chapterRow{index}"
    doc.events[event] = [
        {"op": "if", "condition": is_selected,
         "then": [{"op": "action", "action": "chapterStart"}],
         "else": [{"op": "setState", "values": {"chapter.pick": index}},
                  {"op": "action", "action": "select"},
                  {"op": "action", "action": "soundForward"}]},
    ]
    plates, ids = row_parts(doc, ident, (f"{ident}-name",))
    return group(ident, {"position": keyword("relative"), "display": keyword("none"), "width": length(U * LIST_W),
                         "height": length(U * ROW_H), "flex-shrink": number(0)},
                 [*plates, name, status],
                 control={"role": "button", "label": PLACEHOLDER, "event": event, "states": ids})


def _skill_stepper(doc: Document) -> dict:
    """Compact Doom 3 difficulty stepper for fresh chapter starts (no start
    autosave). Disabled while the selected chapter starts from its autosave,
    which restores the difficulty the player reached it with."""
    ident = "chapter_skill"
    width = SIDE_W
    skill = {"state": "skill"}
    doc.events["chapterSkillStep"] = [
        {"op": "if", "condition": {"op": "==", "args": [skill, 0]},
         "then": [{"op": "action", "action": "skill1"}, {"op": "action", "action": "soundForward"}],
         "else": [{"op": "if", "condition": {"op": "==", "args": [skill, 1]},
                   "then": [{"op": "action", "action": "skill2"}, {"op": "action", "action": "soundForward"}],
                   "else": [{"op": "if", "condition": {"op": "&&", "args": [{"op": "==", "args": [skill, 2]}, {"state": "nightmare"}]},
                             "then": [{"op": "action", "action": "skill3"}, {"op": "action", "action": "soundForward"}],
                             "else": [{"op": "action", "action": "skill0"}, {"op": "action", "action": "soundForward"}]}]}]},
    ]
    plate = row_plate(ident, width)
    hot = vector(f"{ident}-hot", {**FULL, **NO_POINTER, "opacity": number(0)}, [
        path("hot", item_outline(width, 16), fill=solid(token("well.select", 0.35))),
    ])
    lbl = label(f"{ident}-label", STR["difficulty"], {
        **box(6, 0, 74, 16), **typeface(FACE_BANK, 0.19, 16, token("text.active")), "overflow": keyword("hidden"), **NO_POINTER,
    })
    values = []
    face = typeface(FACE_BANK, 0.20, 16, token("text.action"), "right")
    for idx, key in enumerate((STR["skill0"], STR["skill1"], STR["skill2"], STR["skill3"])):
        node = label(f"{ident}-v{idx}", key, {
            **box(80, 0, width - 86, 16), **face, "display": keyword("none"), "overflow": keyword("hidden"), **NO_POINTER,
        })
        doc.bind(f"{ident}-v{idx}.display", f"{ident}-v{idx}", "display",
                 {"op": "select", "args": [{"op": "==", "args": [skill, idx]}, "block", "none"]})
        values.append(node)
    ids = doc.states(ident, [
        (f"{ident}-hot", "opacity", {"default": number(0), "hover": number(1), "disabled": number(0)}, 100, 200),
        (f"{ident}-label", "color", {"default": colour(token("text.active")), "hover": colour(token("text.active")),
                                     "disabled": colour(token("text.dim"))}, 100, 200),
        *[(node["id"], "color", {"default": colour(token("text.action")), "hover": colour(token("text.active")),
                                 "disabled": colour(token("text.dim"))}, 80, 150) for node in values],
    ])
    can_step = {"op": "&&", "args": [{"state": "chapter.open"}, {"op": "!", "args": [{"state": "chapter.saved"}]}]}
    doc.bind(f"{ident}.enabled", ident, "enabled", can_step)
    return group(ident, box(SIDE_X, 253, width, 16), [plate, hot, lbl, *values],
                 control={"role": "button", "label": STR["difficulty"], "event": "chapterSkillStep", "states": ids})


def chapters_document() -> dict:
    """The Doom 3 Chapters (level selection) page over the title screen."""
    doc = Document("opend3.chapters")
    doc.state.update({
        "chapter.count": {"type": "number", "initial": 0},
        "chapter.first": {"type": "number", "initial": 0},
        "chapter.selected": {"type": "number", "initial": -1},
        "chapter.pick": {"type": "number", "initial": -1},
        "chapter.open": {"type": "boolean", "initial": False},
        "chapter.saved": {"type": "boolean", "initial": False},
        "chapter.progress": {"type": "string", "initial": ""},
        "chapter.shot": {"type": "string", "initial": ""},
        "chapter.name": {"type": "string", "initial": ""},
        "chapter.detail": {"type": "string", "initial": ""},
        "skill": {"type": "number", "initial": 1},
        "nightmare": {"type": "boolean", "initial": False, "cvar": "g_nightmare"},
    })
    for action, command in (
        ("select", "campaignChapterSelect"),
        ("chapterStart", "campaignChapterStart"),
        ("back", "campaignChaptersBack"),
        ("skill0", "campaignSkill0"),
        ("skill1", "campaignSkill1"),
        ("skill2", "campaignSkill2"),
        ("skill3", "campaignSkill3"),
        ("soundForward", "soundForward"),
        ("soundBack", "soundBack"),
    ):
        doc.session(action, command)

    # Header: CHAPTERS title, right-aligned unlock counter (e.g. "1 / 27"), and title rule.
    progress = label("chapter-progress", PLACEHOLDER, {
        **box(378, 7, 137, 14), **typeface(FACE_BANK, 0.24, 14, token("text.value"), "right"), **NO_POINTER,
    })
    doc.bind("chapter-progress.text", "chapter-progress", "text", {"state": "chapter.progress"})
    content = [*title_and_rule("chapter", STR["chapters"], 510), progress]

    # Left column: LEVEL / STATUS column captions, dark well, scrolling 32-row viewport, scrollbar.
    content += [
        label("chapter-caption-level", STR["level"], {
            **box(7, 36, 240, 12), **typeface(FACE_BANK, 0.25, 12, token("text.value")), **NO_POINTER,
        }),
        label("chapter-caption-status", STR["status"], {
            **box(250, 36, 90, 12), **typeface(FACE_BANK, 0.25, 12, token("text.value"), "right"), **NO_POINTER,
        }),
    ]
    well = vector("chapter-well", {**box(5, 50, 354, 240), **NO_POINTER}, [
        path("well", WHOLE, fill=solid(token("well.list"))),
        path("border", EDGE, stroke=stroke(solid(token("rule.hair")), U, minimum=1)),
    ])
    rows = [_chapter_row(doc, index) for index in range(CHAPTER_ROWS)]
    column = group("chapter-rows", {"position": keyword("relative"), "display": keyword("flex"),
                                    "flex-direction": keyword("column"), "width": length(U * LIST_W)}, rows)
    viewport = group("chapter-list", {**box(7, 54, LIST_W, 232), "overflow": keyword("auto")}, [column])
    bar = scroll_bar(doc, "chapter_scroll", "chapter-list", box(342, 52, 16, 236), STR["chapters"])

    # Right sidebar: levelshot preview, chamfered details box, fresh-start difficulty, START CHAPTER.
    shot = picture("chapter-shot", "", {**box(SIDE_X, 50, SIDE_W, 98), **NO_POINTER}, fit="cover")
    doc.bind("chapter-shot.image", "chapter-shot", "image", {"state": "chapter.shot"})
    shot_frame = vector("chapter-shot-frame", {**box(SIDE_X, 50, SIDE_W, 98), **NO_POINTER}, [
        path("frame", EDGE, stroke=stroke(solid(token("rule.shot")), U, minimum=1)),
    ])
    details_box = vector("chapter-details-box", {**box(SIDE_X, 148, SIDE_W, 100), **NO_POINTER}, [
        path("box", [(0, 0), (U * (SIDE_W - 9), 0), (U * SIDE_W, U * 9), (U * SIDE_W, U * 91),
                     (U * (SIDE_W - 9), U * 100), (0, U * 100)],
             fill=solid(token("rule.group"))),
    ])
    chapter_name = label("chapter-name", PLACEHOLDER, {
        **box(SIDE_X + 6, 152, SIDE_W - 12, 15), **typeface(FACE_AN, 0.24, 15, token("text.active")),
        "overflow": keyword("hidden"), "text-overflow": keyword("ellipsis"), **NO_POINTER,
    })
    detail_rule = vector("chapter-detail-rule", {**box(SIDE_X + 6, 169, SIDE_W - 12, 1), **NO_POINTER}, [
        path("rule", WHOLE, fill=solid(token("rule.title"))),
    ])
    chapter_detail = label("chapter-detail", PLACEHOLDER, {
        **box(SIDE_X + 6, 173, SIDE_W - 12, 71), **typeface(FACE_BANK, 0.185, 10.5, token("text.value")),
        "white-space": keyword("normal"), "overflow": keyword("hidden"), **NO_POINTER,
    })
    doc.bind("chapter-name.text", "chapter-name", "text", {"state": "chapter.name"})
    doc.bind("chapter-detail.text", "chapter-detail", "text", {"state": "chapter.detail"})

    skill_row = _skill_stepper(doc)
    start_btn = glow_button(doc, "chapter_start", STR["start.chapter"], SIDE_X, 274, width=SIDE_W,
                            action="chapterStart", hint=STR["chapters.hint"], scale=0.22)
    doc.bind("chapter_start.enabled", "chapter_start", "enabled", {"state": "chapter.open"})

    content += [well, viewport, bar, shot, shot_frame, details_box, chapter_name, detail_rule,
                chapter_detail, skill_row, start_btn]

    doc.events["onBack"] = [{"op": "call", "event": "pageClose"}]
    owner = apply_bar(doc, STR["back"], 202, STR["chapters.hint"])
    shell = page_shell(doc, CHAPTERS_PLATE, CHAPTERS_BRIDGE, CHAPTERS_FLAIRS)
    # Focus the selected chapter row once the plate has unfolded and content appears.
    doc.events["pageShown"].append({"op": "focus", "control": "row-0"})
    for index in range(1, CHAPTER_ROWS):
        doc.events["pageShown"].append({
            "op": "if",
            "condition": {"op": "==", "args": [{"state": "chapter.selected"}, index]},
            "then": [{"op": "focus", "control": f"row-{index}"}],
        })
    return page_frame(doc, shell, content, owner, [], on_canvas=True, back="back", prompts=STANDARD)
