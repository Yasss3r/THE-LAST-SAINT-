"""
THE LAST SAINT - first-pass level generator.

For each level this script:
  1. draws 5 art layers (sky, far, mid, terrain, foreground) as PNGs,
  2. writes the Godot scene (.tscn): parallax layers, collision, lights,
     particles, spawn points and exits to the neighbouring levels.

The level's platform list is the single source of truth: the same rectangles
are drawn in the art and become collision shapes, so they always match.

Run from the project root:   python tools/level_gen/build_levels.py
"""
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).parent))
from pix import (blob_hole, Layer, vgrad, fog, clouds, dead_tree, gravestone, column, brick_wall,  # noqa: E402
                 round_arch, stained_glass, sigil, skull, grass, candle, stalactites, hexc)

ROOT = Path(__file__).resolve().parents[2]
W, H, GROUND = 1600, 360, 320
SCALES = {"far": 0.25, "mid": 0.55, "fore": 1.2}


def layer_w(scale):
    return int(640 + (W - 640) * scale)


# ---------------------------------------------------------------------------
# Level definitions. blocks = solid stone/earth rising from the floor:
# (x, top_y, width). Rises stay <= 40 px so every block can be jumped onto.
# enemies = x positions of Hollow Pilgrims standing on the floor (kept off the blocks).
# ---------------------------------------------------------------------------
LEVELS = [
    dict(id="mass_grave", node="MassGrave", title="The Mass Grave",
         blocks=[(300, 300, 140), (620, 284, 110), (1060, 304, 220), (1380, 292, 90)],
         floats=[(760, 250, 70)],
         enemies=[530, 900],
         modulate=(0.86, 0.9, 0.9)),
    dict(id="hall_of_embers", node="HallOfEmbers", title="Hall of Embers",
         blocks=[(380, 298, 120), (760, 288, 80), (1150, 302, 160), (1440, 286, 90)],
         floats=[(560, 254, 64)],
         enemies=[650, 1000],
         modulate=(0.62, 0.6, 0.7)),
    dict(id="chapel_of_saints", node="ChapelOfSaints", title="Chapel of the Coloured Saints",
         blocks=[(160, 290, 56), (560, 306, 480), (620, 292, 360), (700, 278, 200), (1384, 290, 56)],
         floats=[],
         enemies=[400, 1200],
         modulate=(0.55, 0.55, 0.62)),
    dict(id="ossuary_hollow", node="OssuaryHollow", title="The Ossuary Hollow",
         blocks=[(250, 300, 100), (520, 288, 140), (900, 298, 90), (1150, 284, 120), (1400, 302, 110)],
         floats=[(700, 252, 60)],
         enemies=[420, 780, 1060],
         modulate=(0.66, 0.58, 0.56)),
    dict(id="withered_altar", node="WitheredAltar", title="The Withered Altar",
         blocks=[(300, 298, 70), (640, 306, 320), (690, 292, 220), (740, 278, 120), (1300, 300, 90)],
         floats=[],
         enemies=[500, 1150],
         modulate=(0.92, 0.84, 0.78)),
]


def block_rects(lv):
    rects = [(x, y, w, GROUND - y) for x, y, w in lv["blocks"]]
    rects += [(x, y, w, 10) for x, y, w in lv["floats"]]
    return rects


# ---------------------------------------------------------------------------
# Shared terrain painter: floor + blocks in a given material
# ---------------------------------------------------------------------------
def paint_ground(t, lv, mat, seed):
    rng = random.Random(seed)
    # floor body: darker as it goes down, with stone texture
    vgrad(t, [mat["lip"], mat["body"], mat["body"], mat["deep"]], y0=GROUND, y1=H)
    for _ in range(W // 6):
        x, y = rng.randint(0, W), rng.randint(GROUND + 4, H)
        t.rect(x, y, x + rng.randint(2, 6), y + 1, rng.choice([mat["deep"], mat["body2"]]))
    t.rect(0, GROUND, W, GROUND, mat["top"])                                     # lit top edge
    for x, y, w, h in block_rects(lv):
        floating = h == 10 and (x, y, w) in [tuple(f) for f in lv["floats"]]
        bottom = y + h if floating else GROUND
        if mat.get("bricks"):
            brick_wall(t, x, y, x + w - 1, bottom, [mat["body"], mat["body2"], mat["lip"]],
                       mat["deep"], seed + x, bw=10, bh=6)
        else:
            vgrad(t, [mat["lip"], mat["body"], mat["deep"]], y0=y, y1=bottom + 1, x0=x, x1=x + w)
            for _ in range(w * (bottom - y) // 40):
                px, py = rng.randint(x, x + w - 1), rng.randint(y + 2, bottom)
                t.px(px, py, mat["body2"])
        t.rect(x, y, x + w - 1, y, mat["top"])                                   # lit top
        t.rect(x, y + 1, x, bottom, mat["top"])                                  # lit left side
        t.rect(x + w - 1, y + 1, x + w - 1, bottom, mat["deep"])                 # shadow side
        if floating:
            t.rect(x, bottom, x + w - 1, bottom, "#0b0a0d")


def new_layers():
    return dict(sky=Layer(640, H), far=Layer(layer_w(SCALES["far"]), H),
                mid=Layer(layer_w(SCALES["mid"]), H), terrain=Layer(W, H),
                fore=Layer(layer_w(SCALES["fore"]), H))


# ---------------------------------------------------------------------------
# 1. THE MASS GRAVE - misty teal graveyard, dead trees, autumn grass
# ---------------------------------------------------------------------------
def draw_mass_grave(lv):
    L = new_layers()
    sky, far, mid, t, fg = L["sky"], L["far"], L["mid"], L["terrain"], L["fore"]
    vgrad(sky, ["#24333a", "#33494c", "#4d6866", "#7a9690", "#a3b8ae"], 0, H)
    clouds(sky, "#3c5455", 10, 150, seed=11, coverage=0.58)
    clouds(sky, "#5c7774", 60, 210, seed=12, coverage=0.62)

    # far: hill line with distant trees and graves, washed out by mist
    far.poly([(0, 262)] + [(x, 250 + 8 * ((x * 7919) % 13) / 13) for x in range(0, far.w + 40, 40)]
             + [(far.w, H), (0, H)], "#5b7672")
    rng = random.Random(3)
    for x in range(20, far.w, 70):
        dead_tree(far, x + rng.randint(-15, 15), 262, rng.randint(70, 120), "#56716d", seed=x, width=2)
    for x in range(10, far.w, 41):
        gravestone(far, x + rng.randint(-12, 12), 256 + rng.randint(-2, 4), rng.choice(["round", "cross", "celtic"]),
                   "#5f7a76", "#6f8a84", "#536c68", seed=x, scale=0.6)
    fog(far, "#97ada4", 270, 70, 0.9, seed=4)

    # mid: closer trees, crosses and the burial mound line
    mid.poly([(0, 296)] + [(x, 286 + 10 * ((x * 104729) % 17) / 17) for x in range(0, mid.w + 30, 30)]
             + [(mid.w, H), (0, H)], "#2f4244")
    for x in range(60, mid.w, 160):
        dead_tree(mid, x + rng.randint(-30, 30), 292, rng.randint(120, 190), "#2a3b3d", seed=x + 7,
                  width=4, lean=rng.uniform(-0.3, 0.3))
    x = 10
    while x < mid.w:
        gravestone(mid, x, 292 + rng.randint(-3, 2), rng.choice(["round", "cross", "monument", "celtic", "round"]),
                   "#3c5050", "#4a6060", "#2f4040", seed=x + 3, scale=rng.uniform(0.6, 1.2))
        x += rng.choice((14, 22, 35, 50, 70))
    fog(mid, "#8aa39b", 292, 60, 0.8, seed=5)

    # terrain: earth, burial mounds, graves and the big dead tree
    mat = dict(top="#6b6a44", lip="#4a4632", body="#33302a", body2="#3f3a30", deep="#1d1b19")
    deco = Layer(W, H)
    dead_tree(deco, 120, GROUND, 230, "#211d1b", seed=99, width=7, depth=6, lean=0.25, spread=0.9)
    dead_tree(deco, 1500, GROUND, 200, "#211d1b", seed=98, width=6, depth=6, lean=-0.3)
    for x in range(90, W - 60, 46):
        if any(bx - 6 < x < bx + bw + 6 for bx, _, bw in lv["blocks"]):
            continue
        gravestone(deco, x + rng.randint(-10, 10), GROUND, rng.choice(["round", "cross", "celtic", "round"]),
                   "#5d6a64", "#8a968c", "#3a4440", seed=x, scale=rng.uniform(0.9, 1.3))
    gravestone(deco, 675, 284, "monument", "#5d6a64", "#8a968c", "#3a4440", seed=1, scale=1.2)
    gravestone(deco, 1170, 304, "celtic", "#5d6a64", "#8a968c", "#3a4440", seed=2, scale=1.2)
    for cx in (540, 1330):                                                          # candles at graves
        candle(deco, cx, GROUND, "#d9cfb8", "#a0967e", "#f0c060")
        candle(deco, cx + 4, GROUND, "#d9cfb8", "#a0967e", "#f0c060", h=4)
    deco.outline()
    paint_ground(t, lv, mat, seed=21)
    t.paste(deco)
    grass(t, 0, W, GROUND, ["#b0602a", "#c98a3a", "#8a6a2a", "#6b6a44"], seed=31, density=0.85, max_h=7)
    for x in range(0, W, 37):                                                       # tall orange clumps
        grass(t, x, x + rng.randint(6, 18), GROUND, ["#c98a3a", "#d9a04a", "#b0602a"], seed=x + 5,
              density=0.9, max_h=11)
    for x, y, w in lv["blocks"] + lv["floats"]:
        grass(t, x, x + w, y, ["#b0602a", "#c98a3a", "#8a6a2a"], seed=x, density=0.5, max_h=3)

    # foreground: dark grass and a hanging branch
    grass(fg, 0, fg.w, H, ["#141316", "#1b1a1e"], seed=41, density=0.9, max_h=14)
    dead_tree(fg, fg.w - 60, H + 10, 300, "#0e0d10", seed=42, width=9, depth=5, lean=-0.5)
    return L, dict(
        lights=[(542, 312, "#f0a040", 0.8, 0.7, "flicker"), (1332, 312, "#f0a040", 0.8, 0.7, "flicker"),
                (800, 60, "#a8c4bc", 0.35, 8.0, "pulse")],
        particles=[("leaves", (W / 2, -10))],
    )


# ---------------------------------------------------------------------------
# 2. HALL OF EMBERS - ruined colonnade, braziers, cold blue windows
# ---------------------------------------------------------------------------
def draw_hall_of_embers(lv):
    L = new_layers()
    sky, far, mid, t, fg = L["sky"], L["far"], L["mid"], L["terrain"], L["fore"]
    # outside, seen through the windows: cold blue night with dead trees
    vgrad(sky, ["#2b4466", "#3d5f87", "#5f86b0", "#86a9c9"], 0, H)
    for x in range(0, 640, 55):
        dead_tree(sky, x + 10, 300, 160, "#22344c", seed=x, width=3)

    # far: the back wall, with round-arched windows cut out (transparent)
    brick_wall(far, 0, 0, far.w, H, ["#2b2535", "#332c40", "#2f283b"], "#1d1824", seed=7, bw=14, bh=7)
    a = far.arr()
    for cx in range(90, far.w, 190):
        hole = Layer(far.w, H)
        round_arch(hole, cx, 120, 32, 250, "#ffffff")
        m = hole.arr()[:, :, 3] > 0
        a[m] = (0, 0, 0, 0)
    far.set_arr(a)
    for cx in range(90, far.w, 190):                                    # window frames
        far.ring(cx, 120, 33, "#4f4560")
        far.rect(cx - 34, 120, cx - 33, 250, "#4f4560")
        far.rect(cx + 33, 120, cx + 34, 250, "#4f4560")
        far.rect(cx - 36, 250, cx + 36, 254, "#5c5070")
    far.tint("#1f1a27", 0.25)

    # mid: colonnade of ivory columns with arches between them
    rng = random.Random(8)
    for cx in range(40, mid.w, 150):
        column(mid, cx, 70, 300, 14, "#6f6a66", "#8f8a82", "#4a4552", broken=rng.random() < 0.25, seed=cx)
        mid.ring(cx + 75, 70, 75, "#3f3750")
    mid.rect(0, 296, mid.w, H, "#221d2b")
    mid.tint("#2a2435", 0.35)
    fog(mid, "#3a3350", 310, 50, 0.5, seed=9)

    mat = dict(top="#6b5f80", lip="#4f4560", body="#3a3346", body2="#433a52", deep="#1d1824", bricks=True)
    paint_ground(t, lv, mat, seed=22)
    deco = Layer(W, H)
    for cx in (240, 640, 980, 1330):                                        # front columns
        column(deco, cx, 40, GROUND, 18, "#9a958c", "#c9c2b0", "#5f5a58", broken=cx in (640, 1330), seed=cx)
    bx = 800                                                                 # brazier on its altar block
    deco.poly([(bx - 12, 280), (bx + 12, 280), (bx + 8, 286), (bx - 8, 286)], "#3b3346")
    deco.rect(bx - 13, 278, bx + 13, 280, "#6b5f80")
    deco.rect(bx - 2, 286, bx + 2, 288, "#2b2535")
    for fx in (520, 1290):                                                   # standing braziers
        deco.rect(fx - 1, GROUND - 22, fx + 1, GROUND, "#2b2535")
        deco.rect(fx - 5, GROUND - 2, fx + 5, GROUND, "#2b2535")
        deco.poly([(fx - 8, GROUND - 28), (fx + 8, GROUND - 28), (fx + 5, GROUND - 22), (fx - 5, GROUND - 22)],
                  "#3b3346")
        deco.rect(fx - 9, GROUND - 30, fx + 9, GROUND - 28, "#6b5f80")
    for sx in (460, 1210, 1480):                                             # skull and bone piles
        for i in range(7):
            skull(deco, sx + (i % 4) * 5 - 8, GROUND - 5 - (i // 4) * 4, "#cfc6b0", "#9a917e")
    deco.outline()
    t.paste(deco)
    # foreground: hanging chains and rubble
    for x in range(100, fg.w, 260):
        for y in range(0, 60 + (x % 50), 3):
            fg.px(x, y, "#141316")
            fg.px(x + (1 if (y // 3) % 2 else 0), y + 1, "#141316")
    grass(fg, 0, fg.w, H, ["#141316"], seed=43, density=0.35, max_h=6)
    return L, dict(
        lights=[(800, 270, "#ff9a3c", 1.4, 3.2, "flicker"), (520, 285, "#ff9a3c", 1.2, 2.6, "flicker"),
                (1290, 285, "#ff9a3c", 1.2, 2.6, "flicker"), (240, 60, "#6f94c2", 0.4, 4.0, "pulse"),
                (1330, 60, "#6f94c2", 0.4, 4.0, "pulse")],
        particles=[("fire", (800, 278)), ("embers", (800, 270)), ("fire", (520, GROUND - 30)),
                   ("fire", (1290, GROUND - 30)), ("embers", (1290, GROUND - 36)), ("dust", (W / 2, 180))],
    )


# ---------------------------------------------------------------------------
# 3. CHAPEL OF THE COLOURED SAINTS - stained glass, golden sigil, altar
# ---------------------------------------------------------------------------
def draw_chapel(lv):
    L = new_layers()
    sky, far, mid, t, fg = L["sky"], L["far"], L["mid"], L["terrain"], L["fore"]
    vgrad(sky, ["#0f1113", "#171b1d", "#1e2426"], 0, H)
    for cx in range(0, far.w, 120):                                         # far vault ribs
        far.ring(cx, 200, 150, "#262d2d")
        far.ring(cx + 60, 200, 150, "#232a2a")
    for cx in range(40, mid.w, 210):                                        # mid pillars
        mid.rect(cx - 10, 0, cx + 10, H, "#2b3231")
        mid.rect(cx - 10, 0, cx - 9, H, "#3b4442")
    fog(mid, "#2f3836", 330, 60, 0.5, seed=13)

    # terrain: the chapel wall right behind the player
    brick_wall(t, 0, 40, W, GROUND, ["#3b4240", "#424a47", "#373e3c"], "#262c2b", seed=17, bw=16, bh=8)
    t.rect(0, 30, W, 40, "#55605a")
    t.rect(0, 40, W, 41, "#262c2b")
    windows = [(230, ["#5a3418", "#a8632a", "#e0a050"]), (450, ["#3d0f13", "#8e2a2e", "#c8544e"]),
               (1080, ["#1c3352", "#3e6ea0", "#7fb0dc"]), (1300, ["#143a22", "#3f8a5a", "#7fc89a"])]
    for wx, glass in windows:
        t.rect(wx - 3, 66, wx + 70, 262, "#2a302e")                          # deep window recess
        stained_glass(t, wx, 70, 68, 190, glass, seed=wx)
        t.rect(wx - 4, 262, wx + 72, 266, "#55605a")                          # sill
    sigil(t, 800, 150, 34, "#8a6a2a", "#3b3020", "#f0d070")
    mat = dict(top="#8a968c", lip="#5c6660", body="#454d4a", body2="#4c5551", deep="#262c2b", bricks=True)
    paint_ground(t, lv, mat, seed=23)
    deco = Layer(W, H)
    deco.rect(770, 262, 830, 278, "#5c6660")                                 # altar
    deco.rect(766, 260, 834, 262, "#8a968c")
    for cx in (776, 782, 818, 824):
        candle(deco, cx, 260, "#d9cfb8", "#a0967e", "#f7e0a0", h=5)
    for sx in (188, 1412):                                                   # hooded saint statues
        deco.poly([(sx - 9, 290), (sx + 9, 290), (sx + 6, 250), (sx - 6, 250)], "#6e7a74")
        deco.ellipse(sx - 6, 238, sx + 6, 252, "#6e7a74")
        deco.ellipse(sx - 3, 242, sx + 3, 250, "#2a302e")                      # hollow hood
        deco.rect(sx - 7, 252, sx - 6, 288, "#8a968c")
        deco.poly([(sx - 4, 262), (sx + 4, 262), (sx, 270)], "#55605a")        # praying hands
    deco.outline()
    t.paste(deco)
    # foreground: a black pillar on the right, like the reference
    fg.rect(fg.w - 420, 0, fg.w - 390, H, "#0e0d10")
    fg.rect(fg.w - 425, 0, fg.w - 385, 18, "#0e0d10")
    grass(fg, 0, fg.w, H, ["#141316"], seed=44, density=0.3, max_h=5)
    win_lights = [(wx + 34, 160, glass[1], 0.8, 3.0, "pulse") for wx, glass in windows]
    return L, dict(
        lights=win_lights + [(800, 150, "#f0c860", 1.5, 3.5, "pulse"), (800, 252, "#f7c060", 0.7, 1.0, "flicker")],
        particles=[("dust", (W / 2, 180)), ("holy", (800, 150))],
    )


# ---------------------------------------------------------------------------
# 4. THE OSSUARY HOLLOW - cave crypt opening onto an amber dead forest
# ---------------------------------------------------------------------------
def draw_ossuary(lv):
    L = new_layers()
    sky, far, mid, t, fg = L["sky"], L["far"], L["mid"], L["terrain"], L["fore"]
    vgrad(sky, ["#6e4a2e", "#a8763e", "#d9a35a", "#f0d08a", "#d9a35a"], 0, H)
    rng = random.Random(14)
    for x in range(0, far.w, 26):                                            # forest of tall trunks
        h = rng.randint(200, 330)
        far.rect(x, H - h, x + rng.randint(4, 8), H, rng.choice(["#8a6a44", "#7a5a3a", "#94744c"]))
    for x in range(13, far.w, 52):
        dead_tree(far, x, H, rng.randint(240, 340), "#7a5a3a", seed=x, width=3, depth=4, spread=0.5)
    for x in range(10, far.w, 40):
        gravestone(far, x, 300, rng.choice(["round", "monument", "cross"]), "#6a4e34", "#7a5c3e", "#5a4230",
                   seed=x, scale=0.9)
    fog(far, "#e0b878", 250, 160, 0.6, seed=15)

    # mid: cave walls with large openings
    mid.rect(0, 0, mid.w, H, "#3a2a2c")
    a = mid.arr()
    for cx, w, top in [(120, 170, 70), (430, 220, 50), (760, 200, 80), (1040, 180, 60)]:
        m = blob_hole(mid.w, H, cx, top, w // 2, w, seed=cx, rough=0.22)
        a[m] = (0, 0, 0, 0)
    mid.set_arr(a)
    rim = Layer(mid.w, H)
    rim.img = mid.img.copy()
    mid.outline("#a8763e")                                                   # amber rim light on openings
    stalactites(mid, 0, mid.w, 0, ["#3a2a2c", "#2e2124"], seed=16, max_len=60)
    mid.rect(0, 300, mid.w, H, "#2a1f22")

    mat = dict(top="#7a5c46", lip="#5a4436", body="#3b2d2a", body2="#443430", deep="#1c1518")
    paint_ground(t, lv, mat, seed=24)
    deco = Layer(W, H)
    for sx in (180, 470, 1010, 1290):                                       # skull piles + candles
        for i in range(9):
            skull(deco, sx + (i % 5) * 5 - 12, GROUND - 5 - (i // 5) * 4, "#d9cfb8", "#a0967e")
        for k in range(3):
            candle(deco, sx + 16 + k * 4, GROUND, "#d9cfb8", "#a0967e", "#f0c060", h=4 + k * 2)
    for sx in (370, 1260):                                                   # small tombs
        gravestone(deco, sx, GROUND, "monument", "#5a4a44", "#7a6a5e", "#3a2e2a", seed=sx, scale=0.9)
    deco.poly([(830, GROUND), (850, GROUND), (846, 262), (834, 262)], "#4e4440")     # hooded mourner
    deco.ellipse(832, 248, 848, 266, "#4e4440")
    deco.ellipse(836, 253, 844, 263, "#1c1518")
    deco.outline()
    t.paste(deco)
    stalactites(fg, 0, fg.w, 0, ["#120f12", "#18131a"], seed=45, max_len=70, density=0.05)
    for x in range(30, fg.w, 180):                                           # hanging roots
        for y in range(0, 50 + (x % 60)):
            fg.px(x + int(3 * __import__("math").sin(y / 6)), y, "#120f12")
    grass(fg, 0, fg.w, H, ["#120f12"], seed=46, density=0.5, max_h=8)
    return L, dict(
        lights=[(sx + 20, 310, "#f0a040", 0.9, 0.8, "flicker") for sx in (180, 470, 1010, 1290)]
               + [(400, 120, "#f0c070", 0.5, 6.0, "pulse"), (1100, 120, "#f0c070", 0.5, 6.0, "pulse")],
        particles=[("dust_amber", (W / 2, 180))],
    )


# ---------------------------------------------------------------------------
# 5. THE WITHERED ALTAR - twisted tree holding a carved sigil stone
# ---------------------------------------------------------------------------
def draw_withered_altar(lv):
    L = new_layers()
    sky, far, mid, t, fg = L["sky"], L["far"], L["mid"], L["terrain"], L["fore"]
    vgrad(sky, ["#4a2a1e", "#7a4426", "#b0642e", "#d9893e", "#e8a75a"], 0, H)
    sky.ellipse(220, 20, 420, 220, None, outline="#f0b868")                   # great pale halo
    sky.ellipse(232, 32, 408, 208, None, outline="#e8a75a")
    clouds(sky, "#8a4e2a", 120, 260, seed=18, coverage=0.6)
    # far: ruined walls with arches
    rng = random.Random(19)
    x = 0
    while x < far.w:
        w = rng.randint(60, 140)
        top = rng.randint(130, 220)
        far.rect(x, top, x + w, H, "#7a4a2e")
        if w > 90:
            round_arch(far, x + w // 2, top + 40, 16, top + 90, "#b0642e")
        x += w + rng.randint(20, 70)
    fog(far, "#d08a48", 280, 90, 0.6, seed=20)
    # mid: tall columns and broken pillars
    for cx in range(50, mid.w, 140):
        column(mid, cx, 40, 310, 16, "#4e4a3a", "#625e4a", "#3a3628", broken=rng.random() < 0.4, seed=cx)
    mid.tint("#5a3a24", 0.3)

    mat = dict(top="#8a866a", lip="#6a6648", body="#4a4632", body2="#545038", deep="#262418", bricks=True)
    paint_ground(t, lv, mat, seed=25)
    deco = Layer(W, H)
    # the twisted tree: several intertwined strands rising from the altar
    base_y, top_y, cx = 278, 70, 800
    import math
    for k in range(4):
        pts = []
        for i in range(0, 41):
            y = base_y - (base_y - top_y) * i / 40
            x = cx + 9 * math.sin(i / 5 + k * 1.6) * (1 - i / 60)
            pts.append((x, y))
        for a_, b_ in zip(pts, pts[1:]):
            deco.line(a_, b_, ["#2a2218", "#3a2e20", "#33281c", "#2e2419"][k], 9 - k)
    for k, ang in enumerate((0.15, 0.5, 2.6, 3.0)):                         # roots gripping the altar
        rx = cx + math.cos(ang) * 60
        deco.line((cx, base_y - 4), (rx, base_y + 2), "#2a2218", 4)
        deco.line((rx, base_y + 2), (rx + math.cos(ang) * 20, 292), "#2a2218", 2)
    for i, ang in enumerate((-2.6, -2.2, -0.9, -0.5, -1.6)):
        dead_tree(deco, cx + math.cos(ang) * 10, top_y + 40 + i * 6, 170, "#2a2218", seed=200 + i,
                  width=5, depth=6, lean=math.cos(ang) * 1.1, spread=0.85)
    # carved sigil stone held in the branches
    deco.ellipse(cx - 28, top_y - 28, cx + 28, top_y + 28, "#6a6a5a")
    deco.ring(cx, top_y, 24, "#4a4a3a")
    deco.ring(cx, top_y, 14, "#4a4a3a")
    skull(deco, cx - 2, top_y - 3, "#8a8a6a", "#5a5a4a", hole="#262418")
    for sx in (200, 470, 1100, 1450):
        column(deco, sx, 120 + (sx % 60), GROUND, 16, "#6a6a52", "#8a8a6a", "#4a4a3a", broken=True, seed=sx)
    for sx in (560, 1020, 1200):
        gravestone(deco, sx, GROUND, "round", "#6a6a52", "#8a8a6a", "#4a4a3a", seed=sx, scale=1.2)
    deco.outline()
    t.paste(deco)
    for x in range(0, W, 9):                                                  # ember specks on the floor
        if rng.random() < 0.3:
            t.px(x, GROUND + rng.randint(1, 3), "#e07a2a")
    fg.rect(0, 0, 26, H, "#0e0d10")                                          # dark framing columns
    fg.rect(fg.w - 26, 0, fg.w, H, "#0e0d10")
    grass(fg, 0, fg.w, H, ["#0e0d10"], seed=47, density=0.5, max_h=7)
    return L, dict(
        lights=[(800, 70, "#f0c860", 0.9, 2.5, "pulse"), (800, 270, "#ff8a3c", 0.6, 4.0, "flicker")],
        particles=[("embers_wide", (W / 2, GROUND))],
    )


DRAW = {"mass_grave": draw_mass_grave, "hall_of_embers": draw_hall_of_embers,
        "chapel_of_saints": draw_chapel, "ossuary_hollow": draw_ossuary,
        "withered_altar": draw_withered_altar}


# ---------------------------------------------------------------------------
# Godot scene writer
# ---------------------------------------------------------------------------
def col(h, a=1.0):
    r, g, b, _ = hexc(h)
    return f"Color({r / 255:.3f}, {g / 255:.3f}, {b / 255:.3f}, {a})"


PARTICLES = {
    # name: (amount, lifetime, extents, direction, spread, gravity, vel_min, vel_max, ramp colours, preprocess)
    "leaves": (16, 9.0, (W / 2, 4), (-0.4, 1), 30, (0, 6), 6, 14, ["#c98a3a", "#b0602a", "#8a6a2a"], 9),
    "fire": (22, 0.7, (6, 1), (0, -1), 18, (0, -40), 8, 18, ["#f7e0a0", "#f2b046", "#e07a2a", "#962a2e"], 0),
    "embers": (10, 3.5, (10, 2), (0, -1), 40, (0, -10), 4, 12, ["#f2b046", "#e07a2a"], 2),
    "dust": (30, 10.0, (W / 2, 150), (1, 0), 180, (0, 0), 1, 3, ["#cfc6b0"], 10),
    "dust_amber": (30, 10.0, (W / 2, 150), (1, 0), 180, (0, -1), 1, 3, ["#f0d08a"], 10),
    "holy": (14, 3.0, (30, 30), (0, -1), 180, (0, -4), 2, 6, ["#f7e7a0", "#f0c860"], 3),
    "embers_wide": (26, 6.0, (W / 2, 4), (0, -1), 30, (0, -6), 6, 14, ["#f2b046", "#e07a2a", "#962a2e"], 6),
}


def write_scene(lv, extras, tex_paths):
    lid = lv["id"]
    idx = [l["id"] for l in LEVELS].index(lid)
    prev_lv = LEVELS[idx - 1]["id"] if idx > 0 else None
    next_lv = LEVELS[idx + 1]["id"] if idx < len(LEVELS) - 1 else None
    ext, sub, nodes = [], [], []

    def add_ext(kind, path):
        rid = f"{len(ext) + 1}_{Path(path).stem}"
        ext.append(f'[ext_resource type="{kind}" path="{path}" id="{rid}"]')
        return rid

    r_level = add_ext("Script", "res://scenes/levels/level.gd")
    r_player = add_ext("PackedScene", "res://scenes/actors/player/player.tscn")
    r_exit = add_ext("PackedScene", "res://scenes/objects/level_exit.tscn")
    r_flicker = add_ext("Script", "res://scripts/components/flicker_light.gd")
    r_pilgrim = add_ext("PackedScene", "res://scenes/actors/enemies/hollow_pilgrim/hollow_pilgrim.tscn")
    r_tex = {k: add_ext("Texture2D", p) for k, p in tex_paths.items()}

    sub.append('[sub_resource type="Gradient" id="Gradient_light"]\noffsets = PackedFloat32Array(0, 0.35, 1)\n'
               'colors = PackedColorArray(1, 1, 1, 1, 1, 1, 1, 0.45, 1, 1, 1, 0)')
    sub.append('[sub_resource type="GradientTexture2D" id="LightTex"]\ngradient = SubResource("Gradient_light")\n'
               'width = 128\nheight = 128\nfill = 1\nfill_from = Vector2(0.5, 0.5)\nfill_to = Vector2(0.5, 0)')

    m = lv["modulate"]
    nodes.append(f'[node name="{lv["node"]}" type="Node2D"]\nscript = ExtResource("{r_level}")\n'
                 f'level_title = "{lv["title"]}"\nlevel_size = Vector2i({W}, {H})')
    nodes.append(f'[node name="CanvasModulate" type="CanvasModulate" parent="."]\n'
                 f'color = Color({m[0]}, {m[1]}, {m[2]}, 1)')
    for name, key, scale in (("Sky", "sky", 0.0), ("Far", "far", SCALES["far"]), ("Mid", "mid", SCALES["mid"])):
        nodes.append(f'[node name="{name}" type="Parallax2D" parent="."]\nscroll_scale = Vector2({scale}, 1)')
        nodes.append(f'[node name="Sprite" type="Sprite2D" parent="{name}"]\n'
                     f'texture = ExtResource("{r_tex[key]}")\ncentered = false')
    nodes.append(f'[node name="Terrain" type="Sprite2D" parent="."]\ntexture = ExtResource("{r_tex["terrain"]}")\n'
                 'centered = false')

    # collision: floor, invisible boundary walls, blocks
    nodes.append('[node name="Geometry" type="Node2D" parent="."]')
    shapes = {}

    def body(name, cx, cy, w, h):
        key = (w, h)
        if key not in shapes:
            sid = f"Shape_{w}x{h}"
            shapes[key] = sid
            sub.append(f'[sub_resource type="RectangleShape2D" id="{sid}"]\nsize = Vector2({w}, {h})')
        nodes.append(f'[node name="{name}" type="StaticBody2D" parent="Geometry"]\n'
                     f'position = Vector2({cx}, {cy})\ncollision_mask = 0')
        nodes.append(f'[node name="CollisionShape2D" type="CollisionShape2D" parent="Geometry/{name}"]\n'
                     f'shape = SubResource("{shapes[key]}")')

    body("Floor", W / 2, GROUND + 20, W, 40)
    body("WallLeft", -8, H / 2, 16, H * 2)
    body("WallRight", W + 8, H / 2, 16, H * 2)
    for i, (x, y, w, h) in enumerate(block_rects(lv)):
        body(f"Block{i}", x + w / 2, y + h / 2, w, h)

    nodes.append('[node name="Lights" type="Node2D" parent="."]')
    for i, (x, y, c, energy, scale, mode) in enumerate(extras["lights"]):
        strength, speed = (0.25, 1.0) if mode == "flicker" else (0.15, 0.6)
        nodes.append(f'[node name="Light{i}" type="PointLight2D" parent="Lights"]\nposition = Vector2({x}, {y})\n'
                     f'color = {col(c)}\nenergy = {energy}\ntexture = SubResource("LightTex")\n'
                     f'texture_scale = {scale}\nscript = ExtResource("{r_flicker}")\n'
                     f'mode = {0 if mode == "flicker" else 1}\nstrength = {strength}\nspeed = {speed}')

    nodes.append('[node name="Effects" type="Node2D" parent="."]')
    for i, (pname, (px, py)) in enumerate(extras["particles"]):
        amount, life, ext_xy, dirv, spread, grav, vmin, vmax, ramp, pre = PARTICLES[pname]
        gid = f"Gradient_p{i}"
        stops = [(0.0, ramp[0], 0.0)] + [((k + 1) / (len(ramp) + 1), c, 0.9) for k, c in enumerate(ramp)] \
            + [(1.0, ramp[-1], 0.0)]
        sub.append(f'[sub_resource type="Gradient" id="{gid}"]\n'
                   f'offsets = PackedFloat32Array({", ".join(f"{o:.3f}" for o, _, _ in stops)})\n'
                   f'colors = PackedColorArray({", ".join(col(c, a)[6:-1] for _, c, a in stops)})')
        nodes.append(f'[node name="{pname.title().replace("_", "")}{i}" type="CPUParticles2D" parent="Effects"]\n'
                     f'position = Vector2({px}, {py})\namount = {amount}\nlifetime = {life}\n'
                     f'preprocess = {pre}\nemission_shape = 3\n'
                     f'emission_rect_extents = Vector2({ext_xy[0]}, {ext_xy[1]})\n'
                     f'direction = Vector2({dirv[0]}, {dirv[1]})\nspread = {spread}\n'
                     f'gravity = Vector2({grav[0]}, {grav[1]})\n'
                     f'initial_velocity_min = {vmin}\ninitial_velocity_max = {vmax}\n'
                     f'scale_amount_max = 2.0\ncolor_ramp = SubResource("{gid}")')

    nodes.append('[node name="Enemies" type="Node2D" parent="."]')
    for i, x in enumerate(lv.get("enemies", [])):
        nodes.append(f'[node name="HollowPilgrim{i}" parent="Enemies" instance=ExtResource("{r_pilgrim}")]\n'
                     f'position = Vector2({x}, {GROUND})')

    nodes.append(f'[node name="Player" parent="." instance=ExtResource("{r_player}")]\n'
                 f'position = Vector2(40, {GROUND})')
    nodes.append(f'[node name="Foreground" type="Parallax2D" parent="."]\nscroll_scale = Vector2({SCALES["fore"]}, 1)')
    nodes.append(f'[node name="Sprite" type="Sprite2D" parent="Foreground"]\n'
                 f'texture = ExtResource("{r_tex["fore"]}")\ncentered = false')

    nodes.append('[node name="Spawns" type="Node2D" parent="."]')
    nodes.append(f'[node name="left" type="Marker2D" parent="Spawns"]\nposition = Vector2(40, {GROUND})')
    nodes.append(f'[node name="right" type="Marker2D" parent="Spawns"]\nposition = Vector2({W - 40}, {GROUND})')

    nodes.append('[node name="Exits" type="Node2D" parent="."]')
    if prev_lv:
        nodes.append(f'[node name="ExitLeft" parent="Exits" instance=ExtResource("{r_exit}")]\n'
                     f'position = Vector2(4, {H / 2})\n'
                     f'target_level = "res://scenes/levels/{prev_lv}/{prev_lv}.tscn"\ntarget_spawn = &"right"')
    if next_lv:
        nodes.append(f'[node name="ExitRight" parent="Exits" instance=ExtResource("{r_exit}")]\n'
                     f'position = Vector2({W - 4}, {H / 2})\n'
                     f'target_level = "res://scenes/levels/{next_lv}/{next_lv}.tscn"\ntarget_spawn = &"left"')

    text = (f"[gd_scene load_steps={len(ext) + len(sub) + 1} format=3]\n\n"
            + "\n".join(ext) + "\n\n" + "\n\n".join(sub) + "\n\n" + "\n\n".join(nodes) + "\n")
    out = ROOT / f"scenes/levels/{lid}/{lid}.tscn"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8", newline="\n")


def build(only=None):
    for lv in LEVELS:
        if only and lv["id"] != only:
            continue
        layers, extras = DRAW[lv["id"]](lv)
        art_dir = ROOT / f"assets/art/environments/{lv['id']}"
        art_dir.mkdir(parents=True, exist_ok=True)
        tex = {}
        for key, layer in layers.items():
            p = art_dir / f"{lv['id']}_{key}.png"
            layer.save(p)
            tex[key] = f"res://assets/art/environments/{lv['id']}/{p.name}"
        write_scene(lv, extras, tex)
        print("built", lv["id"])


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else None)
