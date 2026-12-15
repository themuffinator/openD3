#!/usr/bin/env python3
"""openD3's retained start-up screen, which is also the fallback level
loading screen.

Section 10.15 of docs/dev/ui-visual-design.md: the stock start-up screen is
one picture (guis/assets/splash/launch) with a status line. The picture is
taken apart here and each element rebuilt on its own, back to front, with
the picture's own measures (fitted against the installed picture):

    space        the band's dark teal, with glowing clouds and darker gaps
                 where the picture has them, lighter horizontal strips, and
                 thin light lines that run across everything, the planet too
    stars        a seeded field of warm specks
    planet       Mars as the main menu has it: its model
                 (models/wipes/planet2.lwo) under the menu's light turned to
                 come from the leading side, and the menu's lit-crescent
                 highlight turned to match, turning slowly (the engine gives
                 the document a clock, in seconds on screen), with a red
                 rim on its night limb
    fire         the night side's fires, on the ground: the planet drawn a
                 second time under a skin of Doom 3's own lava fissures and
                 embers, gathered into patches and lowlands over the whole
                 globe (skins/ and materials/startup_opend3.*), turning with
                 it and shown only where it is in shade, the more the deeper
    honeycomb    the fine grid: pointy-topped cells of side 10.4 u, every
                 edge drawn once, so neighbouring cells share their lines;
                 soft teal lines over near-black cells, as the picture's
    cells        cells and small clusters of that grid that light and fade at
                 random, drawn on the grid's own lines
    loose hexes  restrained translucent hexagonal glass plates that drift off
                 the grid from the planet's lower trailing limb toward the
                 upper trailing edge, with a soft parallax shadow face and a
                 crisp cyan rim, pulsing gently in three groups; three wide,
                 quiet flat-topped facets softly frame Mars's terminator
    letterbox    the black bars and their cyan rules
    id mark      the one bitmap: the mark's block cropped from the installed
                 picture (a logo is a bitmap exception, section 6)
    status       the start-up status line, BigChars small cells

The engine presents guis/loading/initialization.rui while it starts
(RetainedUI_DrawInitialization): it raises onInit, then onEnter once the
first frame is on screen, sets `message` and `step` and raises stepChanged
as start-up moves on, and sets `clock` each frame. The stock loading screen
for a level with no screen of its own (guis/map/loading.gui) is the same
picture without the status line, so the session presents this document for
it too (idSessionLocal::SelectRetainedLoadingGui): no message, onEnter when
the load begins, and `clock` each frame.

Layout: the letterbox's opening is 68.75 % of the view's height, as in the
picture, on any view; on a view taller than 4:3 it grows with the height to
at most BAND_MAX u, so a portrait screen sees the whole planet. The opening
is centred and the bars fill the rest. Everything in the opening is placed on
the centred canvas, measured from the opening's middle; the honeycomb, the
stars, the clouds and the stream run on to the view's edges at any width up
to 32:9; the rules run edge to edge; the id mark keeps its distance from the
trailing edge and its place across the opening's bottom edge; the status
line sits under the opening.

build_doom3_menus.py writes the document.
"""

from __future__ import annotations

import math
import random

from doom3_menu_kit import (
    FULL, NO_POINTER, U, Document, absolute, colour, font, group, held, keyword, label, length, number, picture,
    rgb, track, transform, vector,
)

PLACEHOLDER = "#str_04339"   # OK: the engine supplies the text
LAUNCH = "guis/assets/splash/launch"
HIGHLIGHT = "guis/assets/mainmenu/marshighlight"

# The stock picture's measures, in canvas u (640 x 480).
BAND_TOP, BAND_BOTTOM = 75.0, 405.0          # the letterbox opening
BAND_H = BAND_BOTTOM - BAND_TOP
BAND_SHARE = BAND_H / 480                     # of the view's height
BAND_MAX = 520.0                              # u: the tallest opening, on a portrait view
REACH_TOP, REACH_BOTTOM = 240 - BAND_MAX / 2, 240 + BAND_MAX / 2
PLANET_X, PLANET_Y, PLANET_R = 234.0, 240.0, 190.0
ID_BLOCK = (507.5, 336.3, 98.8, 115.0)       # the id mark's block in the picture
STATUS_GAP = 5.0                              # u: the status line under the opening

# Tokens, sampled from the picture.
RULE = "#2F92AC"
BASE = "#02080B"
CLOUD = "#127089"
LINE = "#16707E"
LIT = "#4FC4E0"
PLATE = "#2A9CBC"
STATUS = "#00CFF0"

# The honeycomb: pointy-topped cells, fitted to the picture. Cell (0, 0)'s
# centre is at (GRID_X, GRID_Y); odd rows sit half a cell to the trailing side.
SIDE = 10.4
CELL_W = math.sqrt(3) * SIDE
ROW_H = 1.5 * SIDE
GRID_X, GRID_Y = 1.75, 21.25
FIELD_W = 1800.0             # u: wide enough for a 32:9 view, centred on the canvas
FIELD_LEFT, FIELD_RIGHT = 320 - FIELD_W / 2, 320 + FIELD_W / 2
FIELD_TOP, FIELD_BOTTOM = REACH_TOP - 12, REACH_BOTTOM + 12

# Core 16:9 horizontal reach (canvas u): artwork strictly outside this span is
# split into flank nodes so the renderer culls it on 4:3 and 16:9 views while
# keeping full 21:9 and 32:9 coverage.
CORE_LEFT, CORE_RIGHT = -110.0, 750.0


# -------------------------------------------------------------------- geometry
#
# Shapes are built in canvas u and placed by piece(), which gives each its own
# small vector node on the centred canvas.

def poly_path(ident: str, polys: list, *, fill=None, stroke_paint=None, width: float = 0.0, closed: bool = True,
              blend: str | None = None, minimum: float = 1, smooth: bool = True) -> dict:
    """One path of many polygons or polylines, in canvas u."""
    commands = []
    for poly in polys:
        for index, (x, y) in enumerate(poly):
            commands.append({"id": f"p{len(commands)}", "op": "line" if index else "move", "points": [[x, y]]})
        if closed:
            commands.append({"id": f"p{len(commands)}", "op": "close"})
    result = {"id": ident, "commands": commands}
    if fill is not None:
        result["fill"] = fill
    if stroke_paint is not None:
        result["stroke"] = {"paint": stroke_paint, "widthDp": round(U * width, 3), "minimumPixels": minimum, "join": "miter", "cap": "butt"}
    if blend:
        result["blend"] = blend
    if not smooth:
        # Triangles rather than per-pixel coverage: for fills whose edges an
        # anti-aliased outline covers.
        result["antialias"] = False
    return result


def flat(value: list) -> dict:
    return {"type": "solid", "color": colour(value)}


def checked(stops: list) -> list:
    """Gradient stops, which the runtime refuses (and with them the whole
    document) unless their positions increase strictly from 0 to 1."""
    places = [a for a, _c in stops]
    if places[0] < 0 or places[-1] > 1 or any(b <= a for a, b in zip(places, places[1:])):
        raise ValueError(f"gradient stops at {places}")
    return [{"at": a, "color": colour(c)} for a, c in stops]


def ramp(start: tuple, end: tuple, stops: list) -> dict:
    return {"type": "linear", "from": list(start), "to": list(end), "stops": checked(stops)}


def glow(centre: tuple, reach: float, stops: list) -> dict:
    return {"type": "radial", "from": list(centre), "to": [centre[0] + reach, centre[1]], "stops": checked(stops)}


def _paint_points(paint: dict):
    if paint and paint.get("type") in ("linear", "radial"):
        yield paint, "from"
        yield paint, "to"


def piece(ident: str, paths: list, pad: float = 2.0, bounds: tuple | None = None, *, doc: Document | None = None,
          symbol: str | None = None, **more) -> dict:
    """A vector just large enough for `paths` (canvas u), on the centred
    canvas: a piece that is animated on its own is its own small node. With
    `symbol`, the paths become the document's symbol of that name, which
    other nodes can draw at other places (placed())."""
    points = [p for item in paths for command in item["commands"] for p in command.get("points", ())]
    if bounds is None:
        x0, y0 = min(x for x, _ in points) - pad, min(y for _, y in points) - pad
        x1, y1 = max(x for x, _ in points) + pad, max(y for _, y in points) + pad
    else:
        x0, y0, x1, y1 = bounds
    local = lambda x, y: [round(U * (x - x0), 1), round(U * (y - y0), 1)]
    for item in paths:
        for command in item["commands"]:
            if "points" in command:
                command["points"] = [local(x, y) for x, y in command["points"]]
        for paint in (item.get("fill"), (item.get("stroke") or {}).get("paint")):
            for owner, key in _paint_points(paint):
                owner[key] = local(*owner[key])
    if symbol:
        doc.symbols[symbol] = paths
        return placed(ident, symbol, (x0, y0, x1, y1), **more)
    return vector(ident, place(x0, y0, x1 - x0, y1 - y0, **more), paths)


def placed(ident: str, symbol: str, bounds: tuple, dx: float = 0.0, dy: float = 0.0, **more) -> dict:
    """A vector node drawing the symbol `symbol`, made for `bounds` (canvas u),
    moved `(dx, dy)` u along."""
    x0, y0, x1, y1 = bounds
    return {"id": ident, "type": "vector", "properties": place(x0 + dx, y0 + dy, x1 - x0, y1 - y0, **more), "symbol": symbol}


def place(x: float, y: float, w: float, h: float, **more) -> dict:
    """A box in canvas u on the centred canvas."""
    return {"position": keyword("absolute"), "left": length(50, "%"), "margin-left": length(round(U * (x - 320), 2)),
            "top": length(round(U * y, 2)), "width": length(round(U * w, 2)), "height": length(round(U * h, 2)), **NO_POINTER, **more}


def circle(cx: float, cy: float, r: float, start: float = 0, end: float = 360, steps: int = 96) -> list:
    """Points on a circle, angles in degrees anticlockwise from the trailing
    side as seen on screen (y grows downward)."""
    count = max(2, int(steps * abs(end - start) / 360))
    return [(round(cx + r * math.cos(math.radians(start + (end - start) * i / count)), 2),
             round(cy - r * math.sin(math.radians(start + (end - start) * i / count)), 2)) for i in range(count + 1)]


def cell_centre(column: int, row: int) -> tuple:
    return (GRID_X + CELL_W * (column + (0.5 if row % 2 else 0.0)), GRID_Y + ROW_H * row)


def corners(column: int, row: int, side: float = SIDE) -> list:
    """A cell's corners clockwise from its top: top, upper trailing, lower
    trailing, bottom, lower leading, upper leading."""
    x, y = cell_centre(column, row)
    h = math.sqrt(3) * side / 2
    return [(x, y - side), (x + h, y - side / 2), (x + h, y + side / 2), (x, y + side), (x - h, y + side / 2), (x - h, y - side / 2)]


def neighbours(column: int, row: int) -> list:
    shift = 1 if row % 2 else 0
    return [(column - 1, row), (column + 1, row), (column - 1 + shift, row - 1), (column + shift, row - 1),
            (column - 1 + shift, row + 1), (column + shift, row + 1)]


def edge_key(a: tuple, b: tuple) -> tuple:
    a, b = (round(a[0], 2), round(a[1], 2)), (round(b[0], 2), round(b[1], 2))
    return (a, b) if a <= b else (b, a)


def grid_range() -> tuple:
    columns = range(int((FIELD_LEFT - GRID_X) / CELL_W) - 1, int((FIELD_RIGHT - GRID_X) / CELL_W) + 2)
    rows = range(int((FIELD_TOP - GRID_Y) / ROW_H) - 1, int((FIELD_BOTTOM - GRID_Y) / ROW_H) + 2)
    return columns, rows


def pulse(rng: random.Random, low: float, high: float, period: int, beats: int) -> list:
    """Opacity keys for one loop of `period` ms: rest at a level of its own
    and move to another and back `beats` times, at moments of its own. The
    loop ends where it starts."""
    rest = round(rng.uniform(low, high), 3)
    keys = [(0, number(rest))]
    cursor = 0
    for _beat in range(beats):
        room = period - cursor - 700
        if room < 900:
            break
        start = cursor + rng.randint(200, max(201, room - 600))
        rise, fall = rng.randint(350, 900), rng.randint(500, 1300)
        if start + rise + fall >= period - 100:
            break
        peak = round(rng.uniform(low, high), 3)
        keys += [(start, number(rest)), (start + rise, number(peak)), (start + rise + fall, number(rest))]
        cursor = start + rise + fall
    keys.append((period, number(rest)))
    return keys


def blink(rng: random.Random, period: int, peak: float) -> list:
    """Dark most of the loop, lit once at a moment of its own."""
    start = rng.randint(100, period - 2300)
    rise, hold, fall = rng.randint(250, 600), rng.randint(80, 500), rng.randint(600, 1300)
    end = max(start + rise + hold + 100, min(period - 50, start + rise + hold + fall))
    return [(0, number(0)), (start, number(0)), (start + rise, number(peak)), (start + rise + hold, number(peak)), (end, number(0)),
            (period, number(0))]


# ----------------------------------------------------------------- the layers

def space(rng: random.Random) -> list:
    """The band's dark teal: glowing clouds where the picture is lighter
    (left of the planet, along the stream, top trailing), darker gaps
    between, and lighter horizontal strips. Core clouds, gaps and strips
    merge into one static vector node (25 paths >= MergedGeometryPaths -> one
    draw call), while far ultrawide flanks sit in their own nodes so 4:3 and
    16:9 views cull them completely."""
    clouds = [  # (x, y, reach, alpha): light
        (10, 200, 125, 0.75), (70, 125, 85, 0.35), (-60, 300, 110, 0.35), (610, 112, 95, 0.55), (540, 205, 95, 0.40),
        (470, 290, 105, 0.42), (410, 365, 80, 0.30), (680, 150, 110, 0.30), (330, 60, 120, 0.22), (140, 440, 120, 0.25),
        (-230, 170, 160, 0.40), (-420, 300, 170, 0.35), (-560, 140, 130, 0.30), (840, 260, 170, 0.38), (1010, 140, 150, 0.32),
        (1150, 320, 140, 0.30), (520, 460, 120, 0.22), (560, 10, 130, 0.25),
    ]
    gaps = [(40, 330, 85, 0.60), (585, 262, 80, 0.7), (470, 125, 55, 0.5), (640, 330, 75, 0.6), (-150, 90, 110, 0.45), (520, 380, 60, 0.45),
            (930, 300, 120, 0.40), (-330, 360, 120, 0.40)]
    left_paths, right_paths, core_paths = [], [], []
    for index, (x, y, reach, alpha) in enumerate(clouds):
        x, y = x + rng.uniform(-6, 6), y + rng.uniform(-6, 6)
        box = [(x - reach, y - reach), (x + reach, y - reach), (x + reach, y + reach), (x - reach, y + reach)]
        paint = glow((x, y), reach, [(0, rgb(CLOUD, alpha * 0.5)), (0.45, rgb(CLOUD, alpha * 0.28)), (1, rgb(CLOUD, 0))])
        # Outer box boundary already fades to alpha 0, so per-pixel AA slicing is invisible.
        path = poly_path(f"c{index}", [box], fill=paint, smooth=False)
        if x + reach < CORE_LEFT:
            left_paths.append(path)
        elif x - reach > CORE_RIGHT:
            right_paths.append(path)
        else:
            core_paths.append(path)
    for index, (x, y, reach, alpha) in enumerate(gaps):
        box = [(x - reach, y - reach), (x + reach, y - reach), (x + reach, y + reach), (x - reach, y + reach)]
        paint = glow((x, y), reach, [(0, [0, 0, 0, alpha]), (0.5, [0, 0, 0, alpha * 0.6]), (1, [0, 0, 0, 0])])
        path = poly_path(f"g{index}", [box], fill=paint, smooth=False)
        if x + reach < CORE_LEFT:
            left_paths.append(path)
        elif x - reach > CORE_RIGHT:
            right_paths.append(path)
        else:
            core_paths.append(path)

    def strip(ident: str, top: float, bottom: float, alpha: float, tint: str = "#5A7480") -> dict:
        edge = min(5.0, (bottom - top) * 0.4)
        span = bottom - top
        shape = [(FIELD_LEFT, top), (FIELD_RIGHT, top), (FIELD_RIGHT, bottom), (FIELD_LEFT, bottom)]
        paint = ramp((0, top), (0, bottom), [(0, rgb(tint, 0)), (round(edge / span, 3), rgb(tint, alpha)),
                                             (round(1 - edge / span, 3), rgb(tint, alpha)), (1, rgb(tint, 0))])
        return poly_path(ident, [shape], fill=paint, smooth=False)

    def glint(ident: str, y: float, alpha: float) -> dict:
        shape = [(FIELD_LEFT, y), (FIELD_RIGHT, y), (FIELD_RIGHT, y + 0.9), (FIELD_LEFT, y + 0.9)]
        stops, x = [], FIELD_LEFT
        while x < FIELD_RIGHT - 20:
            stops.append((round((x - FIELD_LEFT) / FIELD_W, 4), rgb("#7FD0E4", round(alpha * rng.choice((0, 0.3, 0.7, 1.0)), 3))))
            x += rng.uniform(60, 200)
        stops.append((1, rgb("#7FD0E4", 0)))
        return poly_path(ident, [shape], fill=ramp((FIELD_LEFT, 0), (FIELD_RIGHT, 0), stops), blend="additive", smooth=False)

    core_paths += [strip("s0", 91, 108, 0.16), strip("s1", 245, 252, 0.10), strip("s2", 363, 401, 0.11),
                   strip("s3", 176, 205, 0.06, CLOUD)]
    nodes = []
    if left_paths:
        nodes.append(piece("init-space-left", left_paths, pad=0))
    if right_paths:
        nodes.append(piece("init-space-right", right_paths, pad=0))
    nodes.append(piece("init-space-core", core_paths, pad=0))
    # The picture's thin light lines run across everything, the planet too.
    glints = piece("init-glints", [glint("g0", 83, 0.10), glint("g1", 253, 0.16), glint("g2", 270, 0.12), glint("g3", 374, 0.12),
                                   glint("g4", 162, 0.08)], bounds=(FIELD_LEFT, 78, FIELD_RIGHT, 380))
    return nodes, glints


STAR_TILE = FIELD_W / 5


def stars(doc: Document, rng: random.Random) -> list:
    """A field of stars: warm specks under 1.5 u, most of them faint. One
    tile of them, a fifth of the field wide, is a symbol drawn five times
    across it, each copy turned another way so no two look alike. They hold
    still: a twinkle would put the whole tile through a composition layer
    every frame."""
    by_paint: dict = {}
    star_tiers = (("#E8A060", 0.40), ("#E8A060", 0.40), ("#E8A060", 0.72), ("#E8A060", 0.72), ("#F0D4A8", 0.92))
    for _index in range(220):
        x, y = rng.uniform(FIELD_LEFT, FIELD_LEFT + STAR_TILE), rng.uniform(FIELD_TOP, FIELD_BOTTOM)
        size = rng.choice((0.7, 0.8, 0.9, 0.9, 1.1, 1.4))
        tint, alpha = rng.choice(star_tiers)
        by_paint.setdefault((tint, alpha), []).append([(x, y), (x + size, y), (x + size, y + size), (x, y + size)])
    bounds = (FIELD_LEFT, FIELD_TOP, FIELD_LEFT + STAR_TILE, FIELD_BOTTOM)
    paths = [poly_path(f"s{n}", shapes, fill=flat(rgb(tint, alpha)), smooth=False) for n, ((tint, alpha), shapes) in enumerate(sorted(by_paint.items()))]
    piece("init-stars", paths, bounds=bounds, doc=doc, symbol="init-stars")
    flips = ((1, 1), (-1, 1), (1, -1), (-1, -1), (-1, 1))
    return [placed(f"init-stars-{tile}", "init-stars", bounds, dx=tile * STAR_TILE, transform=transform(sx=sx, sy=sy))
            for tile, (sx, sy) in enumerate(flips)]


def planet(doc: Document) -> list:
    """Mars as the main menu has it (guis/mainmenu.gui, MarsRender and
    MarsHighlight): its model, models/wipes/planet2.lwo (the bump-mapped
    surface under a drifting dust shell), under one white light placed as
    the menu places it, a quarter-turn round so it comes from the leading
    side as in the start-up picture, and the menu's lit-crescent highlight,
    guis/assets/mainmenu/marshighlight, added over it at the menu's 0.7,
    turned the same quarter. The planet turns a third of a degree a second;
    a thin red rim lies on its night limb, as the picture has it."""
    doc.state["clock"] = {"type": "number", "initial": 0}
    size = 2 * PLANET_R + 20
    # The menu's light, relative to the planet's centre: 48 toward the
    # camera, 151 to the side (the menu has it above) and 10 along.
    model = {"id": "init-planet", "type": "model",
             "properties": place(PLANET_X - size / 2, PLANET_Y - size / 2, size, size),
             "scene": {"parts": [{"model": "models/wipes/planet2.lwo"}],
                       # The model is a sphere of radius 23.7 standing on its origin: lowered by its
                       # radius it turns about its own centre, and from 72.5 away under a 40 degree
                       # view it fills the node but for 10 u all round.
                       "origin": [0, 0, -23.9], "rotation": [0, {"op": "+", "args": [40, {"op": "*", "args": [{"state": "clock"}, 0.33]}]}, 0],
                       "camera": [-72.5, 0, 0], "fov": 40,
                       "lights": [{"origin": list(LIGHT), "colour": [1, 1, 1]}]}}
    # The model's render fills its square box: only its disc shows.
    centre = U * size / 2
    model["mask"] = {"paths": [{"id": "disc", "commands": [
        {"id": f"p{i}", "op": "line" if i else "move", "points": [[round(centre + U * (x - PLANET_X), 2), round(centre + U * (y - PLANET_Y), 2)]]}
        for i, (x, y) in enumerate(circle(PLANET_X, PLANET_Y, PLANET_R + 0.8, steps=96))] + [{"id": "close", "op": "close"}],
        "fill": {"type": "solid", "color": colour([1, 1, 1, 1])}}]}
    # The highlight: in its 256-texel picture the disc is centred at
    # (128, 126.5) with a radius of 123.7, lit along its top. Scaled to the
    # planet and turned a quarter anticlockwise, its lit edge leads, and its
    # disc's centre lies 2.3 u to the leading side of the picture's.
    across = 256 * PLANET_R / 123.7
    shift = 1.5 * across / 256
    highlight = picture("init-planet-highlight", HIGHLIGHT, {
        **place(PLANET_X + shift - across / 2, PLANET_Y - across / 2, across, across), "image-blend": keyword("additive"),
        "image-color": colour([0.85, 0.85, 0.85, 1]), "transform": {"type": "transform", "unit": "dp", "value": [0, 0, 1, 1, -90]}})
    top, bottom = (PLANET_X, PLANET_Y - PLANET_R), (PLANET_X, PLANET_Y + PLANET_R)
    taper = lambda tint, alpha: ramp(top, bottom, [(0, rgb(tint, 0)), (0.18, rgb(tint, alpha)), (0.62, rgb(tint, alpha)),
                                                   (0.92, rgb(tint, alpha * 0.4)), (1, rgb(tint, 0))])
    rim = poly_path("rim", [circle(PLANET_X, PLANET_Y, PLANET_R - 4, -78, 78)], closed=False,
                    stroke_paint=taper("#B84A3C", 0.2), width=7, blend="additive")
    rim_edge = poly_path("rim-edge", [circle(PLANET_X, PLANET_Y, PLANET_R - 1.2, -70, 70)], closed=False,
                         stroke_paint=taper("#E85A3C", 0.26), width=1.4, blend="additive")
    return [model, highlight, piece("init-planet-rim", [rim, rim_edge], pad=2)]


# The planet's light, from its centre, in the menu's place turned a quarter
# round (see planet()), and as seen from the camera: x to the trailing side,
# y up, z toward the camera.
LIGHT = (-48.0, 151.0, 10.0)
_reach = math.sqrt(sum(v * v for v in LIGHT))
LIGHT_SCREEN = (-LIGHT[1] / _reach, LIGHT[2] / _reach, -LIGHT[0] / _reach)
# Where the fires show: from nothing where the ground's lighting N.L is
# FIRE_FROM to full where it is FIRE_FULL, smoothly.
FIRE_FROM, FIRE_FULL = 0.12, -0.42


def lit(sx: float, sy: float) -> float:
    """N.L at a point of the disc, (sx, sy) in planet radii from its centre,
    x to the trailing side and y up (the view is nearly orthographic)."""
    lx, ly, lz = LIGHT_SCREEN
    return lx * sx + ly * sy + lz * math.sqrt(max(0.0, 1 - sx * sx - sy * sy))


def shaded(level: float, rows: int = 72) -> list:
    """The part of the disc where N.L is below `level`, in canvas u: on each
    row it runs from where N.L falls through `level` to the trailing limb
    (N.L falls monotonically toward that limb wherever it is that low)."""
    leading, trailing = [], []
    for k in range(rows + 1):
        sy = 1 - 2 * k / rows
        width = math.sqrt(max(0.0, 1 - sy * sy))
        if width < 1e-3 or lit(width, sy) >= level:
            continue
        low, high = -width, width
        if lit(low, sy) < level:
            cross = low
        else:
            for _step in range(40):
                mid = (low + high) / 2
                low, high = (mid, high) if lit(mid, sy) >= level else (low, mid)
            cross = high
        leading.append((PLANET_X + PLANET_R * cross, PLANET_Y - PLANET_R * sy))
        trailing.append((PLANET_X + PLANET_R * width, PLANET_Y - PLANET_R * sy))
    return leading + trailing[::-1]


def fire(doc: Document) -> list:
    """The night side's fires, on the ground itself. The planet is drawn a
    second time, turning with the first, under the skin
    opend3/startup/planetfire (materials/startup_opend3.mtr): Doom 3's own
    lava fissures and embers, gathered into patches over the whole globe and
    into its dark lowlands, flickering, and added to the planet as light. A
    mask lets that drawing through only where the planet is in shade, and
    the more the deeper the shade, so the fires never burn on the lit side,
    and turn out of the light and into it as the planet turns."""
    size = 2 * PLANET_R + 20
    centre = U * size / 2
    node = {"id": "init-fire", "type": "model",
            "properties": place(PLANET_X - size / 2, PLANET_Y - size / 2, size, size),
            "scene": {"parts": [{"model": "models/wipes/planet2.lwo", "skin": "opend3/startup/planetfire"}],
                      "origin": [0, 0, -23.9], "rotation": [0, {"op": "+", "args": [40, {"op": "*", "args": [{"state": "clock"}, 0.33]}]}, 0],
                      "camera": [-72.5, 0, 0], "fov": 40}}
    # Nested regions of deepening shade, each adding opacity so that the
    # whole reaches smoothstep(FIRE_FROM, FIRE_FULL) of N.L at its edge.
    local = lambda x, y: [round(centre + U * (x - PLANET_X), 1), round(centre + U * (y - PLANET_Y), 1)]
    paths, before = [], 0.0
    steps = 10
    for k in range(1, steps + 1):
        level = FIRE_FROM + (FIRE_FULL - FIRE_FROM) * k / steps
        t = (k / steps) ** 2 * (3 - 2 * k / steps)
        alpha = 1.0 if t >= 0.999 else 1 - (1 - t) / (1 - before)
        before = t
        region = shaded(level, rows=36)
        if len(region) < 3:
            continue
        paths.append({"id": f"shade{k}", "commands": [{"id": f"p{i}", "op": "line" if i else "move", "points": [local(*pt)]}
                                                       for i, pt in enumerate(region)] + [{"id": "close", "op": "close"}],
                      "fill": {"type": "solid", "color": colour([1, 1, 1, round(alpha, 4)])}, "antialias": False})
    node["mask"] = {"paths": paths}
    return [node]


def honeycomb(doc: Document) -> list:
    """The fine grid. Each strip is authored directly as a single filled
    lattice polygon: the strip's outer zigzag perimeter (CW) with every cell's
    inner hexagon (radius SIDE - width / sqrt(3), CCW) punched out as a hole.
    Neighbouring cells share the exact 1.4 u web with exact 120-degree miter
    junctions and zero self-intersections, cutting tessellation from ~121k
    vertices and ~600 ms down to ~10k vertices and a few milliseconds while
    qualifying as a localMesh symbol. Split vertically into the landscape band
    (rows 3..25) and portrait-only top/bottom caps (rows -4..2 and 26..32,
    sharing one cap symbol); offscreen strips and portrait caps are culled
    against the active viewport/scissor."""
    columns, rows = grid_range()
    first = columns[0]
    strip_cols = 6
    line_w = 1.4
    inner_side = SIDE - line_w / math.sqrt(3)

    def strip_lattice(col_start: int, row_slice: list) -> tuple:
        # Cancel all internal shared cell edges (CW directed); what remains is
        # the exact single outer perimeter loop of this strip.
        directed = {}
        holes = []
        pt_key = lambda p: (round(p[0], 3), round(p[1], 3))
        for column in range(col_start, col_start + strip_cols):
            for row in row_slice:
                outer = corners(column, row, SIDE)
                for k in range(6):
                    a, b = outer[k], outer[(k + 1) % 6]
                    ka, kb = pt_key(a), pt_key(b)
                    if (kb, ka) in directed:
                        del directed[(kb, ka)]
                    else:
                        directed[(ka, kb)] = (a, b)
                # Inner hole in opposite (CCW) winding.
                holes.append(corners(column, row, inner_side)[::-1])
        next_edge = {ka: (kb, a, b) for (ka, kb), (a, b) in directed.items()}
        start = next(iter(next_edge))
        perimeter = []
        cur = start
        while True:
            nxt, a, _b = next_edge[cur]
            perimeter.append(a)
            cur = nxt
            if cur == start:
                break
        if len(perimeter) != len(directed):
            raise ValueError(f"honeycomb strip perimeter split ({len(perimeter)} != {len(directed)})")
        x0 = cell_centre(col_start, 0)[0] - CELL_W / 2 - 1.5
        bounds = (x0, GRID_Y + ROW_H * row_slice[0] - SIDE - 1.5, x0 + (strip_cols + 0.5) * CELL_W + 3, GRID_Y + ROW_H * row_slice[-1] + SIDE + 1.5)
        return [perimeter, *holes], bounds

    rows_mid = [r for r in rows if 3 <= r <= 25]
    rows_top = [r for r in rows if r < 3]
    rows_bot = [r for r in rows if r > 25]
    mid_polys, mid_bounds = strip_lattice(first, rows_mid)
    mid_core = poly_path("cells", mid_polys, fill=flat(rgb(LINE, 0.3)), blend="additive", smooth=False)
    nodes = [piece("init-honeycomb-0", [mid_core], bounds=mid_bounds, doc=doc, symbol="init-honeycomb")]
    count = math.ceil(len(columns) / strip_cols)
    nodes += [placed(f"init-honeycomb-{index}", "init-honeycomb", mid_bounds, dx=strip_cols * CELL_W * index) for index in range(1, count)]
    # Portrait top/bottom extensions (active only when opening > 330 u, where
    # view width <= 640 u): rows_top (-4..2) and rows_bot (26..32) share the
    # same 7-row parity, so one symbol serves both caps.
    cap_first = int((-80 - GRID_X) / CELL_W) - 1
    cap_count = math.ceil((int((720 - GRID_X) / CELL_W) + 2 - cap_first) / strip_cols)
    cap_polys, cap_bounds = strip_lattice(cap_first, rows_top)
    cap_core = poly_path("cells", cap_polys, fill=flat(rgb(LINE, 0.3)), blend="additive", smooth=False)
    nodes.append(piece("init-honeycomb-top-0", [cap_core], bounds=cap_bounds, doc=doc, symbol="init-honeycomb-cap"))
    nodes += [placed(f"init-honeycomb-top-{index}", "init-honeycomb-cap", cap_bounds, dx=strip_cols * CELL_W * index)
              for index in range(1, cap_count)]
    cap_dy = (rows_bot[0] - rows_top[0]) * ROW_H
    nodes += [placed(f"init-honeycomb-bot-{index}", "init-honeycomb-cap", cap_bounds, dx=strip_cols * CELL_W * index, dy=cap_dy)
              for index in range(cap_count)]
    return nodes


def lit_cells(doc: Document, rng: random.Random) -> list:
    """Cells of the fine grid that light and fade, alone or a few together:
    each lights its cells' faces and the edges round them, which are the
    grid's own lines. Clusters are grouped into five staggered core groups
    (plus two offscreen ultrawide flank groups culled on 4:3/16:9) so at
    most one or two blinking composition layers open at any instant."""
    columns, rows = grid_range()
    core_bands = [(-105, 95), (95, 315), (315, 525), (525, 745)]
    flank_left = [(c, r) for c in columns for r in rows
                  if -740 < cell_centre(c, r)[0] < CORE_LEFT - 24 and BAND_TOP + 16 < cell_centre(c, r)[1] < BAND_BOTTOM - 16]
    flank_right = [(c, r) for c in columns for r in rows
                   if CORE_RIGHT + 24 < cell_centre(c, r)[0] < 1380 and BAND_TOP + 16 < cell_centre(c, r)[1] < BAND_BOTTOM - 16]
    band_pools = [
        [(c, r) for c in columns for r in rows
         if lo <= cell_centre(c, r)[0] < hi and BAND_TOP + 16 < cell_centre(c, r)[1] < BAND_BOTTOM - 16]
        for lo, hi in core_bands
    ]

    def build_group(ident: str, seeds: list, period: int, peak: float) -> dict:
        faces, outline, inner = [], [], []
        for column, row in seeds:
            cells = {(column, row)}
            for _grow in range(rng.choice((0, 0, 1, 1, 2))):
                cells.add(rng.choice(neighbours(*rng.choice(sorted(cells)))))
            counts: dict = {}
            for cell in cells:
                ring = corners(*cell)
                for k in range(6):
                    key = edge_key(ring[k], ring[(k + 1) % 6])
                    counts[key] = counts.get(key, 0) + 1
            faces.extend(corners(*cell) for cell in sorted(cells))
            outline.extend(list(key) for key, count in counts.items() if count == 1)
            inner.extend(list(key) for key, count in counts.items() if count > 1)
        # Matches honeycomb and loose_hexes (smooth=False): start-up keeps no
        # raster cache, so non-AA avoids coverage overhead per blinking cluster.
        paths = [poly_path("face", faces, fill=flat(rgb(LIT, 0.13)), blend="additive", smooth=False),
                 poly_path("edge", outline, stroke_paint=flat(rgb(LIT, 0.50)), width=0.9, closed=False, blend="additive", smooth=False)]
        if inner:
            paths.append(poly_path("inner", inner, stroke_paint=flat(rgb(LIT, 0.20)), width=0.8, closed=False, blend="additive", smooth=False))
        doc.timeline(f"{ident}.blink", period, [track(ident, "opacity", blink(rng, period, peak))], iterations=0)
        return piece(ident, paths, opacity=number(0))

    nodes = []
    # Five staggered core groups: each picks 3 non-adjacent horizontal bands so
    # simultaneous flashes stay far apart across the screen.
    core_periods = (5400, 6700, 7900, 9100, 10400)
    for index, period in enumerate(core_periods):
        chosen_bands = [(index + offset) % len(band_pools) for offset in (0, 1, 2)]
        seeds = [rng.choice(band_pools[b]) for b in chosen_bands]
        nodes.append(build_group(f"init-cells-{index}", seeds, period, round(rng.uniform(0.55, 0.90), 3)))
    # Two ultrawide flank groups (culled on 4:3 and 16:9).
    nodes.append(build_group("init-cells-flank-l", rng.sample(flank_left, 4), 7100, 0.72))
    nodes.append(build_group("init-cells-flank-r", rng.sample(flank_right, 4), 8300, 0.72))
    return nodes


def plate(cx: float, cy: float, side: float, depth: tuple, tilt: tuple) -> tuple:
    """A tilted hexagonal glass plate and its subtly offset depth shadow face,
    projected flat. `tilt` is (yaw, pitch, roll) in degrees."""
    yaw, pitch, roll = (math.radians(a) for a in tilt)
    face = []
    for k in range(6):
        angle = math.radians(60 * k) + roll
        x, y, z = side * math.cos(angle), side * math.sin(angle), 0.0
        x, z = x * math.cos(yaw), x * math.sin(yaw)                       # turn about the vertical
        y, z = y * math.cos(pitch) - z * math.sin(pitch), y * math.sin(pitch) + z * math.cos(pitch)
        face.append((round(cx + x, 2), round(cy + y, 2)))
    back = [(round(x + depth[0], 2), round(y + depth[1], 2)) for x, y in face]
    return face, back


def loose_hexes(doc: Document, rng: random.Random) -> list:
    """The loose hexes: restrained, well-spaced translucent holographic glass
    plates drifting off the grid from Mars's lower trailing limb toward the
    upper trailing edge, plus three wide, whisper-soft flat-topped facets
    framing the planet's terminator and quiet flank accents for 16:9,
    ultrawide and portrait openings."""
    # Curated placements: (x, y, side, weight, group_key, tilt)
    # Kept intentionally spaced so additive edges never stack into a noisy blob,
    # and kept clear of the id mark at x=[507..606], y=[336..451].
    stream_dir = (0.74, -0.67)
    specs = [
        # Right-side rising drift: lower-right emergence (4 plates, clear of Mars's crimson limb)
        (422, 342, 20, 0.85, 0, (28, -9, 5)),
        (458, 298, 25, 0.88, 1, (31, -8, 4)),
        (486, 276, 17, 0.85, 2, (26, -11, 7)),
        (462, 230, 14, 0.60, 0, (24, -7, 2)),
        # Mid-corridor bridge (leaving deliberate dark breathing room)
        (542, 214, 20, 0.85, 2, (30, -9, 5)),
        (518, 152, 15, 0.60, 1, (25, -8, 3)),
        # Upper-right ascending drift (5 plates)
        (594, 158, 24, 0.88, 0, (32, -10, 6)),
        (626, 132, 18, 0.85, 2, (28, -8, 4)),
        (670, 172, 17, 0.60, 1, (26, -9, 3)),
        (566, 98, 16, 0.60, 1, (29, -7, 5)),
        (706, 114, 21, 0.60, 0, (27, -8, 4)),
        # Quiet left-side counterpoint (4 plates left of Mars in 16:9)
        (-52, 168, 21, 0.60, 2, (24, -6, 3)),
        (-8, 268, 16, 0.60, 0, (22, -7, 2)),
        (30, 118, 18, 0.60, 1, (25, -6, 4)),
        (-74, 318, 15, 0.60, 1, (21, -5, 2)),
        # Three quiet flat-topped glass facets softly framing Mars's terminator
        (272, 148, 50, 0.72, "still", (8, -2, 0)),
        (206, 304, 46, 0.72, "still", (6, 2, 0)),
        (334, 204, 42, 0.72, "still", (10, -2, 0)),
        # Far ultrawide flanks (strictly outside CORE_LEFT..CORE_RIGHT -> culled on 4:3/16:9)
        (-190, 195, 21, 0.60, "flank-l", (25, -7, 3)),
        (-290, 280, 18, 0.60, "flank-l", (23, -6, 2)),
        (-395, 155, 22, 0.60, "flank-l", (26, -8, 4)),
        (-490, 245, 17, 0.60, "flank-l", (22, -6, 2)),
        (820, 215, 22, 0.60, "flank-r", (29, -8, 4)),
        (910, 145, 19, 0.60, "flank-r", (27, -7, 3)),
        (1010, 265, 23, 0.60, "flank-r", (30, -9, 5)),
        (1110, 175, 18, 0.60, "flank-r", (25, -7, 3)),
        # Portrait vertical margins (strictly outside BAND_TOP..BAND_BOTTOM -> culled on landscape)
        (372, 26, 18, 0.60, "cap-t", (26, -7, 4)),
        (515, 34, 16, 0.60, "cap-t", (28, -8, 3)),
        (145, 452, 19, 0.60, "cap-b", (24, -6, 3)),
        (465, 456, 17, 0.60, "cap-b", (27, -7, 4)),
    ]

    shapes: dict = {}

    def add(group_key, part: str, level: float, polys: list) -> None:
        shapes.setdefault(group_key, {}).setdefault((part, level), []).extend(polys)

    for x, y, side, weight, group_key, tilt in specs:
        large = group_key == "still"
        depth = (stream_dir[0] * side * 0.24, stream_dir[1] * side * 0.24)
        face, back = plate(x, y, side, depth, tilt)
        # Quantize into two clean opacity tiers (0.60 quiet, 0.88 hero) to keep
        # path/draw count lean while preserving visual depth hierarchy.
        level = 0.72 if large else (0.88 if weight >= 0.75 else 0.60)
        if large:
            add(group_key, "face-large", level, [face])
        else:
            add(group_key, "back", level, [back])
            add(group_key, "face", level, [face])

    nodes = []
    periods = (5800, 7600, 9200)
    for key, parts in sorted(shapes.items(), key=lambda item: str(item[0])):
        paths = []
        for (part, level), polys in sorted(parts.items()):
            a = lambda alpha: round(alpha * level, 3)
            name = f"{part}-{int(level * 100)}"
            if part == "back":
                # Soft offset parallax shadow fill only (no noisy double-wireframe edges).
                paths.append(poly_path(name, polys, fill=flat(rgb(PLATE, a(0.042))), blend="additive", smooth=False))
            elif part == "face-large":
                paths += [poly_path(f"{name}-fill", polys, fill=flat(rgb(PLATE, a(0.045))), blend="additive", smooth=False),
                          poly_path(f"{name}-edge", polys, stroke_paint=flat(rgb(LIT, a(0.17))), width=0.85, blend="additive", smooth=True)]
            else:
                paths += [poly_path(f"{name}-fill", polys, fill=flat(rgb(PLATE, a(0.085))), blend="additive", smooth=False),
                          poly_path(f"{name}-edge", polys, stroke_paint=flat(rgb(LIT, a(0.26))), width=0.9, blend="additive", smooth=True)]
        ident = f"init-hexes-{key}"
        if isinstance(key, str):
            nodes.append(piece(ident, paths))
            continue
        nodes.append(piece(ident, paths, opacity=number(1)))
        period = periods[key]
        doc.timeline(f"{ident}.pulse", period, [track(ident, "opacity", pulse(rng, 0.62, 1.0, period, 2))], iterations=0)
    return nodes


def rules() -> list:
    """The letterbox's rules: a cyan line on the opening's edge that fades
    into it over 8 u, as in the picture. They run edge to edge."""
    w = {"fraction": 1}

    def rule(ident: str, at_top: bool) -> dict:
        lit, clear = rgb(RULE, 0.55), rgb(RULE, 0)
        if at_top:
            fade = [(0, U * 1.2), (w, U * 1.2), (w, U * 9), (0, U * 9)]
            paint = {"type": "linear", "from": [0, U * 1.2], "to": [0, U * 9], "stops": [{"at": 0, "color": colour(lit)}, {"at": 1, "color": colour(clear)}]}
            line = [(0, 0), (w, 0), (w, U * 1.4), (0, U * 1.4)]
            props = {**absolute(left=0, top=0, height=U * 9)}
        else:
            fade = [(0, 0), (w, 0), (w, U * 7.8), (0, U * 7.8)]
            paint = {"type": "linear", "from": [0, U * 7.8], "to": [0, 0], "stops": [{"at": 0, "color": colour(lit)}, {"at": 1, "color": colour(clear)}]}
            line = [(0, U * 7.6), (w, U * 7.6), (w, U * 9), (0, U * 9)]
            props = {**absolute(left=0, bottom=0, height=U * 9)}
        shape = lambda name, points, fill: {"id": name, "commands": [{"id": f"p{i}", "op": "line" if i else "move", "points": [list(p)]}
                                                                    for i, p in enumerate(points)] + [{"id": "close", "op": "close"}],
                                            "fill": fill, "antialias": False}
        return vector(ident, {**props, "width": length(100, "%"), **NO_POINTER},
                      [shape("glow", fade, paint), shape("rule", line, flat(rgb(RULE)))])

    return [rule("init-rule-top", True), rule("init-rule-bottom", False)]


def id_mark() -> dict:
    """The id mark, the picture's one piece that stays a bitmap: its block
    cropped from the installed picture, at its distance from the trailing
    edge and across the opening's bottom edge as in the picture."""
    x, y, w, h = ID_BLOCK
    whole = picture("init-id-picture", LAUNCH, {**absolute(left=-U * x, top=-U * y, width=U * 640, height=U * 480), **NO_POINTER})
    return group("init-id", {**absolute(right=U * (640 - x - w), bottom=-U * (y + h - BAND_BOTTOM), width=U * w, height=U * h),
                             "overflow": keyword("hidden"), **NO_POINTER}, [whole])


# -------------------------------------------------------------------- the scene

def initialization_document() -> dict:
    """The start-up screen: the stock picture's elements rebuilt one by one
    behind the status line, with the planet turning, the fires flickering,
    the cells lighting and the loose hexes pulsing each on its own. The
    document is black, with the letterbox's opening centred in it."""
    doc = Document("opend3.initialization")
    doc.state.update({"message": {"type": "string", "initial": ""}, "step": {"type": "number", "initial": 0}})
    rng = random.Random(20261121)
    backdrop, glints = space(rng)
    canvas = group("init-canvas", {**absolute(left=0, top=0, height=720), "top": length(50, "%"), "margin-top": length(-360),
                                   "width": length(100, "%"), **NO_POINTER}, [
        *backdrop,
        *stars(doc, rng),
        *planet(doc),
        *fire(doc),
        glints,
        *honeycomb(doc),
        *lit_cells(doc, rng),
        *loose_hexes(doc, rng),
    ])
    band = group("init-band", {**FULL, "overflow": keyword("hidden"), "background-color": colour(rgb(BASE)), **NO_POINTER}, [canvas])
    # The status line under the opening: BigChars small cells (8 x 16 u),
    # which are the face's cells at half their width.
    status = label("init-status", PLACEHOLDER, {
        **absolute(left=0, height=U * 16), "top": length(100, "%"), "margin-top": length(U * STATUS_GAP), "width": length(100, "%"),
        "font-family": font("bigchars"), "font-size": length(U * 16), "line-height": length(U * 16), "color": colour(rgb(STATUS)),
        "text-align": keyword("center"), "white-space": keyword("nowrap"), "transform": transform(sx=0.5), **NO_POINTER})
    doc.bind("init-status.text", "init-status", "text", {"state": "message"})
    # The opening: its share of the view's height, up to BAND_MAX u, centred
    # by the column it stands in.
    frame = group("init-frame", {"position": keyword("relative"), "width": length(100, "%"), "height": length(round(100 * BAND_SHARE, 4), "%"),
                                 "max-height": length(U * BAND_MAX), "flex-shrink": number(0), **NO_POINTER, "opacity": number(0)},
                  [band, *rules(), id_mark(), status])
    root = group("screen", {**FULL, "display": keyword("flex"), "flex-direction": keyword("column"), "justify-content": keyword("center"),
                            "background-color": colour([0, 0, 0, 1]), "font-family": font("bigchars"), "font-size": length(18),
                            "color": colour([1, 1, 1, 1])}, [frame])
    loops = [timeline["id"] for timeline in doc.timelines if timeline.get("iterations") == 0]
    # The picture arrives out of black in 400 ms; each step of start-up
    # lights the status line white for a moment (the menus' flash).
    doc.timeline("initEnter", 400, [track("init-frame", "opacity", held([(0, number(0)), (400, number(1))]))])
    doc.timeline("initStep", 250, [track("init-status", "color", held([(0, colour([1, 1, 1, 1])), (250, colour(rgb(STATUS)))]))])
    doc.events["onInit"] = [{"op": "setState", "values": {"step": 0}}]
    doc.events["onEnter"] = [{"op": "playTimeline", "timeline": "initEnter"}, *[{"op": "playTimeline", "timeline": loop} for loop in loops]]
    doc.events["stepChanged"] = [{"op": "playTimeline", "timeline": "initStep"}]
    return doc.build(root)
