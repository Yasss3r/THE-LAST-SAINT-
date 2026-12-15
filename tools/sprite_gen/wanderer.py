"""
THE LAST SAINT - first-pass sprite generator for the Wanderer.

Draws the protagonist from simple parts (a tiny "rig"), so every frame of every
animation uses the same proportions and palette. These are FIRST-PASS sprites:
consistent and readable, meant to be refined by hand in a pixel editor later.

Run from the project root:
    python tools/sprite_gen/wanderer.py
Outputs:
    assets/art/characters/player/wanderer_sheet.png    (the game uses this)
    docs/previews/wanderer_preview.png                 (enlarged, for review)
    assets/art/characters/player/wanderer_frames.tres  (Godot SpriteFrames: the animations)
"""
from math import sin, cos, pi
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
SHEET_OUT = ROOT / "assets/art/characters/player/wanderer_sheet.png"
PREVIEW_OUT = ROOT / "docs/previews/wanderer_preview.png"
FRAMES_OUT = ROOT / "assets/art/characters/player/wanderer_frames.tres"
SHEET_RES = "res://assets/art/characters/player/wanderer_sheet.png"

FRAME = 64          # each frame is 64x64; feet touch the bottom row
CX = 32             # horizontal center of the body

# ---------------------------------------------------------------------------
# Palette (see docs/ART_DIRECTION.md). Every color is a shade of the six bases.
# ---------------------------------------------------------------------------
C = {
    "outline":   (11, 10, 13),
    # cold blue-gray ramp: the haori (jacket)
    "cloth_0":   (24, 28, 34),
    "cloth_1":   (35, 42, 50),
    "cloth_2":   (58, 69, 80),
    "cloth_3":   (86, 100, 112),
    # charcoal ramp: the hakama (trousers) and hair
    "char_0":    (27, 26, 33),
    "char_1":    (40, 39, 49),
    "char_2":    (62, 61, 76),
    "rim":       (92, 106, 120),
    # dirty ivory ramp: skin, bone beads
    "ivory_0":   (110, 102, 88),
    "ivory_1":   (160, 150, 128),
    "ivory_2":   (217, 207, 184),
    # dark crimson ramp: scarf, sash, hilt wrap
    "crim_0":    (52, 13, 17),
    "crim_1":    (107, 26, 31),
    "crim_2":    (150, 42, 46),
    # muted gold ramp: the Last Vow, fittings, straw highlights
    "gold_0":    (90, 74, 46),
    "gold_1":    (168, 137, 74),
    "gold_2":    (216, 191, 122),
    "gold_3":    (240, 226, 168),
    # weathered straw (gold pushed toward charcoal): the kasa hat
    "straw_0":   (44, 38, 30),
    "straw_1":   (70, 60, 44),
    "straw_2":   (100, 85, 58),
    # steel
    "steel_1":   (120, 132, 142),
    "steel_2":   (200, 208, 214),
}


class Canvas:
    def __init__(self):
        self.img = Image.new("RGBA", (FRAME, FRAME), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def px(self, x, y, col):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < FRAME and 0 <= y < FRAME:
            self.img.putpixel((x, y), C[col] + (255,))

    def poly(self, pts, col):
        self.d.polygon([(round(x), round(y)) for x, y in pts], fill=C[col] + (255,))

    def line(self, a, b, col, width=1):
        self.d.line([(round(a[0]), round(a[1])), (round(b[0]), round(b[1]))],
                    fill=C[col] + (255,), width=width)

    def rect(self, x0, y0, x1, y1, col):
        self.d.rectangle([round(x0), round(y0), round(x1), round(y1)], fill=C[col] + (255,))

    def outline(self):
        """Add a 1px dark outline around the silhouette (4-neighbourhood)."""
        src = self.img.copy()
        w, h = src.size
        for y in range(h):
            for x in range(w):
                if src.getpixel((x, y))[3] != 0:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and src.getpixel((nx, ny))[3] != 0:
                        self.img.putpixel((x, y), C["outline"] + (255,))
                        break


# ---------------------------------------------------------------------------
# Pose: every animation frame is just a set of numbers fed to draw_wanderer().
# ---------------------------------------------------------------------------
def pose(**kw):
    p = dict(
        ux=0, uy=0,            # upper-body offset (lean forward / bob down)
        head_x=0,              # extra forward offset of head + hat
        front_foot=(36, 61),   # where the front leg's hem ends
        back_foot=(28, 61),
        front_lift=0, back_lift=0,
        flare=0,               # extra hakama width at the hem
        arm_swing=0,           # front sleeve swing (+ forward)
        scarf_angle=0.15,      # slope of the scarf tail (+ = droops down)
        scarf_phase=0.0,
        scarf_len=11,
        hair_sway=0,
        mantle=1,              # how far the torn mantle trails behind
        mantle_lift=0,         # + lifts the mantle hem (falling / dashing)
        glow=1,                # 0..2 brightness of the Last Vow
        sword="sheathed",      # sheathed | low
    )
    p.update(kw)
    return p


def draw_leg(cv, hip, foot, top_w, bot_w, col, pleat, foot_col_on=True, lift=0, rim=False):
    hx, hy = hip
    fx, fy = foot
    fy -= lift
    cv.poly([(hx - top_w / 2, hy), (hx + top_w / 2, hy),
             (fx + bot_w / 2, fy), (fx - bot_w / 2, fy)], col)
    cv.line(((hx + fx) / 2, hy + 3), (fx, fy - 1), pleat)
    if rim:
        cv.line((hx - top_w / 2, hy + 1), (fx - bot_w / 2 + 1, fy - 1), "rim")
    # tattered hem: knock out one pixel
    cv.img.putpixel((int(fx - bot_w / 2) + 1, int(fy)), (0, 0, 0, 0)) if 0 <= fy < FRAME else None
    if foot_col_on:
        # wrapped foot + straw sandal
        cv.rect(fx - 1, fy + 1, fx + 2, fy + 1, "ivory_0")
        cv.rect(fx - 1, fy + 2, fx + 3, fy + 2, "straw_1")


def draw_scarf(cv, x0, y0, p):
    """Tattered crimson scarf trailing behind the neck."""
    n = p["scarf_len"]
    for k in range(n):
        x = x0 - k
        y = y0 + k * p["scarf_angle"] + 1.2 * sin(p["scarf_phase"] + k * 0.7) * (k / n)
        if k < n * 0.55:
            cv.px(x, y, "crim_1")
            cv.px(x, y + 1, "crim_0")
        elif k % 3 != 2:  # torn gaps near the end
            cv.px(x, y, "crim_1")


def draw_mantle(cv, ux, uy, p):
    """Torn mantle over the back: the gothic layer over the samurai."""
    t, lift = p["mantle"], p["mantle_lift"]
    top_l, top_r = (CX - 5 + ux, 31 + uy), (CX + ux, 31 + uy)
    hem_y = 45 + uy - lift
    x_front, x_back = CX - 2 + ux, CX - 6 + ux - t
    pts = [top_r, (x_front + 1, 36 + uy)]
    n = 5
    for i in range(n + 1):           # ragged strips: long, short, long...
        x = x_front + (x_back - x_front) * i / n
        y = hem_y - (i * lift * 0.6 / n) + (3 if i % 2 == 0 else 0)
        pts.append((x, y))
    pts.append((x_back + 1, 35 + uy - lift * 0.3))
    pts.append(top_l)
    cv.poly(pts, "cloth_0")
    cv.line(top_l, top_r, "cloth_3")                               # lit shoulder
    cv.line(top_l, (x_back + 1, 35 + uy - lift * 0.3), "rim")      # lit back edge
    for i in range(1, n, 2):                                       # tear lines
        x = x_front + (x_back - x_front) * i / n
        cv.line((x, 39 + uy - lift * 0.4), (x, hem_y - 1 - i * lift * 0.6 / n), "outline")

def draw_wanderer(p):
    cv = Canvas()
    ux, uy = p["ux"], p["uy"]
    hx = ux + p["head_x"]
    hip_y = 44 + uy

    # --- behind the body -------------------------------------------------
    draw_scarf(cv, CX - 3 + hx, 31 + uy, p)
    # long hair tied low, falling behind
    for i, (x, y) in enumerate([(28, 26), (27, 27), (27, 28), (26, 29), (26, 30), (26, 31)]):
        cv.px(x + hx + (p["hair_sway"] if i > 2 else 0), y + uy, "char_1")
    # back sleeve
    cv.poly([(CX - 5 + ux, 32 + uy), (CX - 2 + ux, 32 + uy),
             (CX - 3 + ux, 41 + uy), (CX - 7 + ux, 40 + uy)], "cloth_0")
    # back leg
    draw_leg(cv, (CX - 1 + ux * 0.5, hip_y), p["back_foot"], 7, 8 + p["flare"],
             "char_0", "outline", lift=p["back_lift"], rim=True)
    # scabbard (worn on the far hip, so it sits behind the body)
    if p["sword"] == "sheathed":
        a, b = (CX + 2 + ux, 43 + uy), (CX - 14 + ux, 47 + uy)
        cv.line(a, b, "crim_0", 2)
        cv.px(b[0], b[1], "gold_1")
        cv.px(b[0], b[1] + 1, "gold_0")

    # --- body ------------------------------------------------------------
    # haori: wide shoulders narrowing to the waist
    cv.poly([(CX - 5 + ux, 32 + uy), (CX + 5 + ux, 32 + uy),
             (CX + 4 + ux, 42 + uy), (CX - 4 + ux, 42 + uy)], "cloth_1")
    # light from the top-left on the back/shoulder
    cv.poly([(CX - 5 + ux, 32 + uy), (CX - 2 + ux, 32 + uy),
             (CX - 3 + ux, 38 + uy), (CX - 4 + ux, 38 + uy)], "cloth_2")
    cv.px(CX - 4 + ux, 32 + uy, "cloth_3")
    # inner kimono collar (ivory V)
    cv.line((CX + ux, 32 + uy), (CX + 2 + ux, 36 + uy), "ivory_0")
    cv.line((CX + 3 + ux, 32 + uy), (CX + 2 + ux, 35 + uy), "ivory_1")
    draw_mantle(cv, ux, uy, p)
    # crimson obi sash + frayed tails behind
    cv.rect(CX - 4 + ux, 42 + uy, CX + 4 + ux, 43 + uy, "crim_1")
    cv.line((CX - 4 + ux, 42 + uy), (CX + 4 + ux, 42 + uy), "crim_2")
    cv.line((CX - 5 + ux, 44 + uy), (CX - 6 + ux, 47 + uy), "crim_0")

    # --- front -----------------------------------------------------------
    draw_leg(cv, (CX + 1 + ux * 0.5, hip_y), p["front_foot"], 7, 8 + p["flare"],
             "char_1", "char_0", lift=p["front_lift"])
    cv.line((CX - 3 + ux, hip_y + 1), (CX + 3 + ux, hip_y + 1), "char_2")  # waist fold highlight

    # katana hilt, angled forward from the hip
    if p["sword"] == "sheathed":
        cv.px(CX + 4 + ux, 42 + uy, "gold_1")                  # tsuba (guard)
        cv.line((CX + 5 + ux, 41 + uy), (CX + 8 + ux, 39 + uy), "crim_1")
        cv.px(CX + 9 + ux, 39 + uy, "gold_0")                  # pommel cap
    elif p["sword"] == "low":                                  # held low behind while dashing
        cv.line((CX + 3 + ux, 42 + uy), (CX - 10 + ux, 46 + uy), "crim_0", 2)

    # front sleeve + hand
    s = p["arm_swing"]
    cv.poly([(CX + 2 + ux, 32 + uy), (CX + 5 + ux, 32 + uy),
             (CX + 6 + ux + s, 39 + uy), (CX + 2 + ux + s, 40 + uy)], "cloth_2")
    cv.line((CX + 2 + ux + s, 40 + uy), (CX + 6 + ux + s, 39 + uy), "cloth_0")
    cv.rect(CX + 5 + ux + s, 40 + uy, CX + 6 + ux + s, 41 + uy, "ivory_1")

    # THE LAST VOW: a cross-shaped relic fused into his chest; drawn last so it
    # shines through the sleeve
    glow = ["gold_1", "gold_2", "gold_3"][p["glow"]]
    arm = ["gold_0", "gold_1", "gold_2"][p["glow"]]
    gx, gy = CX + 1 + ux, 36 + uy
    cv.px(gx, gy - 1, arm)
    cv.px(gx - 1, gy, arm)
    cv.px(gx + 1, gy, arm)
    cv.px(gx, gy + 1, arm)
    cv.px(gx, gy + 2, "gold_0")
    cv.px(gx, gy, glow)

    # --- head --------------------------------------------------------------
    cv.rect(CX + hx, 30 + uy, CX + 1 + hx, 31 + uy, "ivory_0")       # neck
    cv.rect(CX - 1 + hx, 25 + uy, CX + 3 + hx, 29 + uy, "ivory_0")   # face in shadow
    cv.rect(CX - 1 + hx, 25 + uy, CX + 3 + hx, 26 + uy, "char_1")    # hat shadow over the eyes
    cv.px(CX + 3 + hx, 29 + uy, "ivory_1")                           # lit chin
    cv.px(CX + 2 + hx, 26 + uy, "ivory_2")                           # eye glint in the shadow
    cv.rect(CX - 2 + hx, 25 + uy, CX - 1 + hx, 28 + uy, "char_1")    # hair at the temple
    # scarf wrap at the neck
    cv.rect(CX - 2 + hx, 30 + uy, CX + 2 + hx, 31 + uy, "crim_1")
    cv.line((CX - 2 + hx, 30 + uy), (CX + 2 + hx, 30 + uy), "crim_2")

    # --- kasa hat: wide cone, weathered straw, one torn notch ----------------
    rows = [(18, 1), (19, 3), (20, 5), (21, 7), (22, 9), (23, 11), (24, 12)]
    for y, half in rows:
        y += uy
        for x in range(CX - half + hx, CX + half + 1 + hx):
            rel = (x - (CX + hx)) / max(half, 1)
            if y - uy == 24:
                col = "straw_0"                    # shadowed underside
            elif rel < -0.35:
                col = "straw_2"                    # lit side
            elif rel < 0.4:
                col = "straw_1"
            else:
                col = "straw_0"
            if (x + y) % 4 == 0 and y - uy in (20, 22) and rel < 0.4:
                col = "gold_0"                     # woven texture
            cv.px(x, y, col)
    cv.px(CX - 1 + hx, 19 + uy, "gold_1")         # highlight near the apex
    cv.img.putpixel((CX + 11 + hx, 23 + uy), (0, 0, 0, 0))   # torn notch
    cv.img.putpixel((CX + 12 + hx, 24 + uy), (0, 0, 0, 0))

    cv.outline()
    return cv.img


# ---------------------------------------------------------------------------
# Animations
# ---------------------------------------------------------------------------
def anim_idle():
    frames = []
    for i in range(6):
        t = i / 6
        breathe = 1 if i in (2, 3, 4) else 0
        frames.append(draw_wanderer(pose(
            uy=breathe,
            scarf_phase=2 * pi * t, scarf_angle=0.35,
            hair_sway=-1 if i in (3, 4) else 0,
            glow=[0, 1, 2, 2, 1, 0][i], mantle=0 + (i in (3, 4)),
            front_foot=(36, 61), back_foot=(28, 61))))
    return frames


def anim_run():
    frames = []
    for i in range(8):
        t = 2 * pi * i / 8
        fx, bx = 9 * -cos(t), 9 * cos(t)
        flift = max(0.0, 4 * sin(t))
        blift = max(0.0, 4 * -sin(t))
        bob = 1 if abs(cos(t)) > 0.7 else 0
        frames.append(draw_wanderer(pose(
            ux=1, uy=bob, head_x=1,
            front_foot=(CX + 1 + fx, 61), back_foot=(CX - 1 + bx, 61),
            front_lift=round(flift), back_lift=round(blift),
            arm_swing=round(-2 * cos(t)),
            scarf_angle=-0.05, scarf_phase=t * 2, scarf_len=13,
            hair_sway=-1, glow=1, mantle=2 + (i % 2), mantle_lift=1 + (i % 2))))
    return frames


def anim_jump():
    return [
        draw_wanderer(pose(uy=-1, front_foot=(37, 59), back_foot=(28, 61), front_lift=3,
                           scarf_angle=0.6, scarf_phase=0.5, arm_swing=-1, hair_sway=0, glow=2, mantle=2)),
        draw_wanderer(pose(uy=-1, front_foot=(38, 57), back_foot=(27, 60), front_lift=3,
                           scarf_angle=0.8, scarf_phase=1.5, arm_swing=-1, hair_sway=0, glow=2, mantle=2)),
    ]


def anim_fall():
    return [
        draw_wanderer(pose(front_foot=(36, 61), back_foot=(27, 60), flare=2,
                           scarf_angle=-0.5, scarf_phase=0.0, arm_swing=1, hair_sway=-1, glow=1, mantle=2, mantle_lift=3)),
        draw_wanderer(pose(front_foot=(36, 61), back_foot=(27, 60), flare=3,
                           scarf_angle=-0.6, scarf_phase=1.8, arm_swing=1, hair_sway=-1, glow=1, mantle=2, mantle_lift=4)),
    ]


def anim_dodge():
    lunges = [(3, 1, 4), (8, 2, 8), (8, 2, 8), (3, 1, 3)]  # (ux, head_x, crouch)
    frames = []
    for i, (ux, hx, crouch) in enumerate(lunges):
        frames.append(draw_wanderer(pose(
            ux=ux, head_x=hx, uy=crouch,
            front_foot=(CX + 6 + ux, 61), back_foot=(CX - 10, 61), flare=1,
            arm_swing=-2, scarf_angle=-0.1, scarf_phase=i * 1.3, scarf_len=15,
            hair_sway=-1, glow=2, mantle=[2, 4, 4, 3][i], mantle_lift=[1, 3, 3, 1][i])))
    return frames


ANIMS = [  # (name, frames, fps, loop) - same order as the rows of the sheet
    ("idle", anim_idle(), 6, True),
    ("run", anim_run(), 12, True),
    ("jump", anim_jump(), 8, False),
    ("fall", anim_fall(), 8, True),
    ("dodge", anim_dodge(), 18, False),
]


def build():
    cols = max(len(f) for _, f, _, _ in ANIMS)
    sheet = Image.new("RGBA", (cols * FRAME, len(ANIMS) * FRAME), (0, 0, 0, 0))
    for row, (_, frames, _, _) in enumerate(ANIMS):
        for col, fr in enumerate(frames):
            sheet.paste(fr, (col * FRAME, row * FRAME))
    SHEET_OUT.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(SHEET_OUT)

    # Enlarged preview on the game's background color, for reviewing.
    scale = 4
    bg = Image.new("RGBA", sheet.size, (20, 19, 22, 255))
    bg.alpha_composite(sheet)
    PREVIEW_OUT.parent.mkdir(parents=True, exist_ok=True)
    bg.resize((sheet.width * scale, sheet.height * scale), Image.NEAREST).save(PREVIEW_OUT)
    print("sheet:", SHEET_OUT, sheet.size)
    for name, frames, fps, loop in ANIMS:
        print(f"  {name}: {len(frames)} frames @ {fps} fps, loop={loop}")


def write_sprite_frames():
    """Write a Godot SpriteFrames resource: one AtlasTexture per frame of the sheet."""
    subs, anims = [], []
    for row, (name, frames, fps, loop) in enumerate(ANIMS):
        refs = []
        for col in range(len(frames)):
            rid = f"Atlas_{name}_{col}"
            subs.append(f'[sub_resource type="AtlasTexture" id="{rid}"]\n'
                        f'atlas = ExtResource("1_sheet")\n'
                        f'region = Rect2({col * FRAME}, {row * FRAME}, {FRAME}, {FRAME})\n')
            refs.append('{\n"duration": 1.0,\n"texture": SubResource("%s")\n}' % rid)
        anims.append('{\n"frames": [%s],\n"loop": %s,\n"name": &"%s",\n"speed": %.1f\n}'
                     % (", ".join(refs), "true" if loop else "false", name, fps))
    text = (f'[gd_resource type="SpriteFrames" load_steps={len(subs) + 2} format=3]\n\n'
            f'[ext_resource type="Texture2D" path="{SHEET_RES}" id="1_sheet"]\n\n'
            + "\n".join(subs)
            + "\n[resource]\nanimations = [" + ", ".join(anims) + "]\n")
    FRAMES_OUT.write_text(text, encoding="utf-8", newline="\n")
    print("frames:", FRAMES_OUT)


def zoom_review(path, picks, scale=8):
    """Big side-by-side view of chosen frames, for close inspection."""
    frames = [dict((n, f) for n, f, _, _ in ANIMS)[a][i] for a, i in picks]
    w = FRAME * len(frames)
    img = Image.new("RGBA", (w, FRAME), (20, 19, 22, 255))
    for k, fr in enumerate(frames):
        img.alpha_composite(fr, (k * FRAME, 0))
    img.resize((w * scale, FRAME * scale), Image.NEAREST).save(path)


if __name__ == "__main__":
    import sys
    build()
    write_sprite_frames()
    if len(sys.argv) > 1:
        zoom_review(sys.argv[1], [("idle", 0), ("run", 1), ("run", 5), ("fall", 1), ("dodge", 2)])
