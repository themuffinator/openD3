#!/usr/bin/env python3
"""Pin the campaign chapters: Doom 3's levels in campaign order and SP menu tree.

Every level of the campaign is a chapter in campaign order; a level start
records it as reached, a start autosave on disk counts too, and starting a
chapter loads that autosave or starts the level fresh. The console lists and
starts them (campaignChapters, campaignChapter <number>), the engine keeps
the campaign page verbs, and openD3's retained title and Chapters pages
(guis/menu/title.rui, guis/menu/chapters.rui) expose the Single Player tree
(SINGLE PLAYER -> CONTINUE / NEW GAME -> LEVEL OF DIFFICULTY / CHAPTERS).
The order must match the level table in docs/user/campaigns.md.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from filesystem_case_segments import function_body

ROOT = Path(__file__).resolve().parents[2]

# Doom 3's levels in nextMap order (docs/user/campaigns.md, "Levels").
DOOM3 = [
    ("game/mars_city1", ""), ("game/mc_underground", ""), ("game/mars_city2", ""), ("game/admin", ""),
    ("game/alphalabs1", ""), ("game/alphalabs2", ""), ("game/alphalabs3", ""), ("game/alphalabs4", ""),
    ("game/enpro", ""), ("game/commoutside", ""), ("game/comm1", ""), ("game/recycling1", ""),
    ("game/recycling2", ""), ("game/monorail", ""), ("game/delta1", ""), ("game/delta2a", ""),
    ("game/delta2b", ""), ("game/delta3", ""), ("game/delta4", ""), ("game/hell1", ""),
    ("game/delta5", ""), ("game/cpu", ""), ("game/cpuboss", ""), ("game/site3", ""),
    ("game/caverns1", ""), ("game/caverns2", ""), ("game/hellhole", ""),
]
STRINGS = [f"#str_{key}" for key in (*range(231280, 231290), 231551)]
LANGUAGES = ("english", "french", "german", "italian", "spanish", "brazilian", "polish", "russian", "ukrainian",
             "czech", "hungarian", "turkish")


def read(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")


def require(text: str, needle: str, what: str) -> None:
    if needle not in text:
        raise AssertionError(f"{what}: missing {needle!r}")


def table(source: str, name: str) -> list[tuple[str, str]]:
    start = source.index(f"static const sessionChapter_t {name}[] = {{")
    body = source[start:source.index("};", start)]
    return re.findall(r'\{ "([^"]+)", "([^"]*)" \}', body)


def main() -> int:
    session = read("src/framework/Session.cpp")
    menu = read("src/framework/Session_menu.cpp")

    # The chapters, in campaign order, and the same order the player guide gives.
    if table(session, "SESSION_DOOM3_CHAPTERS") != DOOM3:
        raise AssertionError("the Doom 3 chapters must follow the campaign's nextMap order")
    if re.search(r"static const sessionChapter_t SESSION_(?!DOOM3_)\w+_CHAPTERS\[\]", session):
        raise AssertionError("a chapter table for another campaign is back in Session.cpp")
    guide_levels = re.findall(r"^\| [^|]+ \| `(game/[a-z0-9_]+)` \|$", read("docs/user/campaigns.md"), re.M)
    if guide_levels != [name for name, _ in DOOM3]:
        raise AssertionError(f"docs/user/campaigns.md lists the levels {guide_levels}, not the chapters' order")
    # Each chapter is one bit of an integer cvar.
    if len(DOOM3) > 31:
        raise AssertionError("the chapter mask holds at most 31 chapters")
    require(session, 'static idCVar ui_chaptersDoom3( "ui_chaptersDoom3", "1", CVAR_GUI | CVAR_ARCHIVE | CVAR_INTEGER | CVAR_NOCHEAT,',
            "the campaign keeps its chapters in its archived configuration")
    require(function_body(session, "static idCVar &Session_CampaignChapterMask("), "return ui_chaptersDoom3;",
            "the chapter mask")

    # Reaching a level records it; devmap and multiplayer do not.
    move = function_body(session, "void idSessionLocal::MoveToNewMap(")
    if not move.index("SaveGame( NULL, ST_AUTO );") < move.index("RecordCampaignChapter();") < move.index("SetGUI( NULL, NULL );"):
        raise AssertionError("a level start records its chapter after its start autosave")
    record = function_body(session, "void idSessionLocal::RecordCampaignChapter(")
    require(record, 'if ( IsMultiplayer() || mapSpawnData.serverInfo.GetBool( "devmap" ) ) {', "devmap and multiplayer starts")
    # A start autosave on disk counts, and the unlock outlives it.
    reached = function_body(session, "static int Session_CampaignChaptersReached(")
    require(reached, "reached |= 1 << i;", "a start autosave unlocks its chapter")
    require(reached, "mask.SetInteger( reached );", "the autosave's unlock is recorded")
    require(reached, "if ( !slots[j].Icmp( slot ) ) {", "saves match without case")

    # A chapter starts from its autosave, else fresh with its devmap arsenal,
    # then writes that autosave and plays on normally.
    start = function_body(session, "bool idSessionLocal::StartCampaignChapter(")
    if not start.index("LoadGame( saves[chapter].c_str() )") < start.index(
            "StartNewGame( chapters[chapter].map, chapter > 0, chapters[chapter].entityFilter );"):
        raise AssertionError("a chapter tries its autosave before a fresh start")
    require(start, '!( reached & ( 1 << chapter ) )', "a locked chapter is refused")
    fresh = start[start.index("StartNewGame( chapters[chapter].map"):]
    if not fresh.index('mapSpawnData.serverInfo.Delete( "devmap" );') < fresh.index("SaveGame( NULL, ST_AUTO );") < fresh.index(
            "RecordCampaignChapter();"):
        raise AssertionError("a fresh chapter drops devmap, then writes its autosave and is reached")
    for command in ('"campaignChapters", Session_CampaignChapters_f', '"campaignChapter", Session_CampaignChapter_f'):
        require(session, command, "the console lists and starts chapters")

    # Both campaign pages share one set of verbs.
    handler = function_body(menu, "static void Session_HandleCampaignPageRequest(")
    for verb in ("campaignSkillBack", "campaignSkillStart", "campaignChapterStart", "campaignChapterSelect", "campaignSkillTurbo",
                 "campaignChaptersBack"):
        require(handler, f'!idStr::Icmp( request, "{verb}" )', "the campaign page's verbs")
    require(handler, 'retained ? "chapter.selected" : "chapters_sel_0"', "both pages name the chosen chapter")
    stock = function_body(menu, "bool idSessionLocal::HandleStockCampaignCommand(")
    require(stock, "Session_HandleCampaignPageRequest( *this, gui, command, false );", "the stock page's commands")
    require(menu, "Session_HandleCampaignPageRequest( *this, gui, request, true );", "the retained page's requests")
    allowlist = read("src/ui/UserInterfaceRetained.cpp")
    require(allowlist, '"campaignChapterSelect","campaignChapterStart"', "the retained page may request the chapters' verbs")
    require(allowlist, '"campaignNew","campaignChapters"', "Campaign may open NEW GAME and CHAPTERS")
    require(allowlist, '"campaignChaptersBack"', "CHAPTERS may climb back")

    select = function_body(session, "static void Session_CampaignSelect_f(")
    require(select, '"chapters"', "an engine reload into a campaign continues onto its CHAPTERS")

    # Every new text in every shipped language.
    for language in LANGUAGES:
        strings = read(f"content/baseod3/pak0/strings/{language}_opend3.lang")
        for key in STRINGS:
            require(strings, f'\t"{key}"\t"', f"{language}_opend3.lang")

    # Retained Doom 3 Chapters page and reworked Single Player title tree.
    def load_rui(relative: str) -> dict:
        lines = [line for line in read(relative).splitlines() if not line.lstrip().startswith("//")]
        return json.loads("\n".join(lines))

    def collect_ids(node: dict, out: set[str]) -> None:
        if "id" in node:
            out.add(node["id"])
        for child in node.get("children", ()):
            collect_ids(child, out)

    chapters_doc = load_rui("content/baseod3/pak0/guis/menu/chapters.rui")
    if chapters_doc.get("id") != "opend3.chapters":
        raise AssertionError("chapters.rui must have id opend3.chapters")
    for key in ("chapter.count", "chapter.first", "chapter.selected", "chapter.pick", "chapter.open",
                "chapter.saved", "chapter.progress", "chapter.shot", "chapter.name", "chapter.detail",
                "skill", "nightmare"):
        if key not in chapters_doc.get("state", {}):
            raise AssertionError(f"chapters.rui missing state {key!r}")
    chapter_cmds = {a.get("arguments", {}).get("command") for a in chapters_doc.get("actions", {}).values()}
    for cmd in ("campaignChapterSelect", "campaignChapterStart", "campaignChaptersBack",
                "campaignSkill0", "campaignSkill1", "campaignSkill2", "campaignSkill3"):
        if cmd not in chapter_cmds:
            raise AssertionError(f"chapters.rui missing session action {cmd!r}")
    chapter_ids: set[str] = set()
    collect_ids(chapters_doc["root"], chapter_ids)
    for ident in ("row-0", "row-26", "row-31", "chapter_skill", "chapter_start", "chapter-shot", "chapter-progress"):
        if ident not in chapter_ids:
            raise AssertionError(f"chapters.rui missing node {ident!r}")

    title_doc = load_rui("content/baseod3/pak0/guis/menu/title.rui")
    title_ids: set[str] = set()
    collect_ids(title_doc["root"], title_ids)
    for ident in ("nav_first", "sp-list", "sp_continue", "sp_newgame", "sp_chapters", "ng-list", "ng-bridge",
                  "ng_skill0", "ng_skill1", "ng_skill2", "ng_skill3", "ng_skill3_locked"):
        if ident not in title_ids:
            raise AssertionError(f"title.rui missing SP menu tree node {ident!r}")
    for event_name in ("spOpen", "spClose", "spToggle", "spHide", "returnFromChapters",
                       "newGameOpen", "newGameClose", "newGameToggle", "chaptersGo", "continueGo"):
        if event_name not in title_doc.get("events", {}):
            raise AssertionError(f"title.rui missing SP event {event_name!r}")
    title_cmds = {a.get("arguments", {}).get("command") for a in title_doc.get("actions", {}).values()}
    for cmd in ("continue", "campaignChapters", "newGame0", "newGame1", "newGame2", "newGame3"):
        if cmd not in title_cmds:
            raise AssertionError(f"title.rui missing SP session action {cmd!r}")

    # Engine publishes chapter.saved/chapter.progress and wires chapters.rui into the title.
    publish = function_body(session, "void idSessionLocal::PublishCampaignChapters(")
    require(publish, '"chapter.saved"', "PublishCampaignChapters publishes chapter.saved")
    require(publish, '"chapter.progress"', "PublishCampaignChapters publishes chapter.progress")
    require(menu, "RetainedChaptersPage()", "Session_menu caches and loads chapters.rui")
    require(menu, "ReturnRetainedChapters()", "Session_menu returns from chapters.rui to the title SP menu")
    require(menu, '"returnFromChapters"', "closing chapters.rui restores the title SP sub-list")

    print("campaign_chapters: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
