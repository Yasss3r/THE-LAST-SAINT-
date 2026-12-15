"""
THE LAST SAINT - first-pass sprite generator for THE HOLLOW PILGRIM.

The most common horror of Velmora: pilgrims who walked to the Cathedral for a
miracle and never stopped walking. Hunched under a burial shroud, wax candles
fused to their backs, faces worn away to a hollow behind a cracked ivory mask.
They lean on an iron-shod staff with a small bell tied to the crook - the bell
rings when they raise the staff, which is the player's warning (telegraph).

Run from the project root:
    python tools/sprite_gen/hollow_pilgrim.py [zoom_out.png]
Outputs:
    assets/art/enemies/hollow_pilgrim/hollow_pilgrim_sheet.png
    assets/art/enemies/hollow_pilgrim/hollow_pilgrim_frames.tres
    docs/previews/hollow_pilgrim_preview.png

Frames are 96x80 (bigger than the Wanderer's, so the raised staff fits).
The feet touch row 77; the body is centred on x=48. Facing right.
Every ATTACK animation follows the same 6-frame rule as the Wanderer:
frames 0-1 startup (telegraph), 2-3 active, 4-5 recovery.
"""
from math import sin, cos, pi, radians
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "assets/art/enemies/hollow_pilgrim"
SHEET_OUT = OUT_DIR / "hollow_pilgrim_sheet.png"
FRAMES_OUT = OUT_DIR / "hollow_pilgrim_frames.tres"
PREVIEW_OUT = ROOT / "docs/previews/hollow_pilgrim_preview.png"
SHEET_RES = "res://assets/art/enemies/hollow_pilgrim/hollow_pilgrim_sheet.png"

FW, FH = 96, 80
CX = 48
FOOT = 77

C = {
    "outline":  (11, 10, 13),
    "void":     (8, 7, 9),
    # burial shroud: desaturated gray ramp
    "robe_0":   (38, 37, 42),
    "robe_1":   (58, 56, 61),
    "robe_2":   (84, 81, 84),
    "robe_3":   (116, 111, 106),
    # dirty ivory: mask, bone, wax
    "ivory_0":  (110, 102, 88),
    "ivory_1":  (160, 150, 128),
    "ivory_2":  (217, 207, 184),
    # dark crimson: old blood at the hem, rope
    "crim_0":   (52, 13, 17),
    "crim_1":   (107, 26, 31),
    "crim_2":   (150, 42, 46),
    # muted gold: candle flames, bell
    "gold_0":   (90, 74, 46),
    "gold_1":   (168, 137, 74),
    "gold_2":   (216, 191, 122),
    "gold_3":   (240, 226, 168),
    # staff wood + iron
    "wood_0":   (44, 36, 30),
    "wood_1":   (72, 58, 44),
    "iron":     (92, 98, 104),
}


class Canvas:
    def __init__(self):
        self.img = Image.new("RGBA", (FW, FH), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def px(self, x, y, col):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < FW and 0 <= y < FH:
            self.img.putpixel((x, y), C[col] + (255,))

    def clear(self, x, y):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < FW and 0 <= y < FH:
            self.img.putpixel((x, y), (0, 0, 0, 0))

    def poly(self, pts, col):
        self.d.polygon([(round(x), round(y)) for x, y in pts], fill=C[col] + (255,))

    def line(self, a, b, col, width=1):
        self.d.line([(round(a[0]), round(a[1])), (round(b[0]), round(b[1]))], fill=C[col] + (255,), width=width)

    def ellipse(self, box, col):
        self.d.ellipse([round(v) for v in box], fill=C[col] + (255,))

    def outline(self):
        src = self.img.copy()
        for y in range(FH):
            for x in range(FW):
                if src.getpixel((x, y))[3]:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < FW and 0 <= ny < FH and src.getpixel((nx, ny))[3]:
                        self.img.putpixel((x, y), C["outline"] + (255,))
                        break


def pose(**kw):
    p = dict(
        lean=0,            # head/shoulders forward (+) or back (-)
        bob=0,             # whole upper body down (+)
        hand=(58, 50),     # hand on the staff
        staff=-80,         # staff angle from the hand to the bell end (deg, -90 = straight up)
        staff_up=30,       # staff length above the hand
        staff_down=16,     # length below the hand
        step=0,            # -1..1 walk phase: which foot shows ahead
        sway=0,            # hem sway (px)
        flame=0,           # candle flicker phase (int)
        lit=True,          # candles burning
        head_tilt=0,       # + = head thrown back (stagger)
        crumple=0.0,       # 0..1 collapse for the death animation
        bell_swing=0,      # bell offset (px) - rings when the staff moves
        tell=False,        # draws the crimson glint used as a visual telegraph
    )
    p.update(kw)
    return p


def staff_points(p):
    a = radians(p["staff"])
    dx, dy = cos(a), sin(a)
    hx, hy = p["hand"]
    top = (hx + dx * p["staff_up"], hy + dy * p["staff_up"])
    bottom = (hx - dx * p["staff_down"], hy - dy * p["staff_down"])
    return top, bottom, (dx, dy)


def draw_staff(cv, p):
    top, bottom, (dx, dy) = staff_points(p)
    cv.line(bottom, top, "wood_0", 2)
    cv.line(bottom, top, "wood_1")
    cv.px(bottom[0], bottom[1], "iron")                     # iron ferrule
    # crook: a short hook bent forward at the top
    hook = (top[0] + dy * -3 + dx * 2, top[1] - dx * -3 + dy * 2)
    cv.line(top, hook, "iron")
    # the bell hangs from the crook
    bx, by = hook[0] + p["bell_swing"], hook[1] + 3
    cv.line(hook, (bx, by - 1), "outline")
    cv.poly([(bx - 1, by - 1), (bx + 1, by - 1), (bx + 2, by + 2), (bx - 2, by + 2)], "gold_1")
    cv.px(bx - 1, by, "gold_2")
    cv.px(bx, by + 3, "gold_0")
    if p["tell"]:                                           # crimson glint: "I am about to strike"
        for k in range(1, 4):
            cv.px(bx + k + 1, by, "crim_2")
            cv.px(bx - k - 1, by, "crim_2")
            cv.px(bx, by - k - 1, "crim_2")
        cv.px(bx, by, "gold_3")


def draw_pilgrim(p):
    cv = Canvas()
    lean, bob, cr = p["lean"], p["bob"], p["crumple"]
    drop = bob + int(cr * 22)
    sx, sy = CX + 2 + lean, 38 + drop                     # front shoulder
    hump = (CX - 7 + lean // 2, 33 + drop)                # top of the hunched back

    # --- staff behind the body when it is swung over the shoulder ------------
    behind = p["staff"] < -120 or p["staff"] > 150
    if behind:
        draw_staff(cv, p)

    # --- the shroud: one big tapered shape ---------------------------------------
    hem_y = FOOT - 1
    hl, hr = CX - 12 - p["sway"] - int(cr * 8), CX + 10 - p["sway"] + int(cr * 6)
    body = [hump, (sx + 3, sy - 2), (sx + 6, sy + 8), (hr, hem_y), (hl, hem_y), (CX - 13, 50 + drop)]
    cv.poly(body, "robe_1")
    # light from the upper left along the back
    cv.poly([hump, (CX - 13, 50 + drop), (hl + 2, hem_y), (hl + 5, hem_y), (CX - 8, 48 + drop),
             (hump[0] + 3, hump[1] + 1)], "robe_2")
    cv.line(hump, (CX - 13, 50 + drop), "robe_3")
    # folds
    for k, fx in enumerate((CX - 6, CX - 1, CX + 4)):
        cv.line((fx + lean // 2, 48 + drop), (fx - p["sway"] + k - 1, hem_y - 2), "robe_0")
    # tattered, blood-stained hem
    for x in range(int(hl), int(hr) + 1):
        if (x * 7) % 5 == 0:
            cv.clear(x, hem_y)
        elif (x * 3) % 4 != 0:
            cv.px(x, hem_y - 1, "crim_0")
    # rope belt
    cv.line((CX - 12, 52 + drop), (sx + 5, 50 + drop), "crim_1")
    cv.px(sx + 4, 51 + drop, "crim_2")
    cv.line((sx + 4, 52 + drop), (sx + 3, 57 + drop), "crim_0")   # knot tail

    # bare, bony feet under the hem
    if cr < 0.6:
        f = p["step"]
        cv.line((CX + 3 + 3 * f, FOOT), (CX + 7 + 3 * f, FOOT), "ivory_0")
        cv.line((CX - 5 - 3 * f, FOOT), (CX - 2 - 3 * f, FOOT), "ivory_0")
        cv.px(CX + 7 + 3 * f, FOOT, "ivory_1")

    # --- candles fused to the back, dripping wax ----------------------------------
    for i, (ox, h) in enumerate(((-3, 7), (1, 5), (4, 8))):
        x = hump[0] + ox
        base = hump[1] + 1 + abs(ox) // 2
        if cr > 0.5:
            h = max(2, h - int(cr * 6))
        cv.line((x, base), (x, base - h), "ivory_1")
        cv.px(x, base - h, "ivory_2")
        cv.line((x + 1, base), (x + 1, base + 2 + i), "ivory_0")       # wax drip
        if p["lit"]:
            fl = (p["flame"] + i) % 3
            cv.px(x, base - h - 1, "crim_2")
            cv.px(x, base - h - 2, "gold_2" if fl else "gold_3")
            if fl != 1:
                cv.px(x, base - h - 3, "gold_3")
            if fl == 2:
                cv.px(x + (1 if i % 2 else -1), base - h - 3, "gold_1")

    # --- hood and the hollow face -------------------------------------------------
    hx, hy = sx + 1 - p["head_tilt"], sy - 7 - p["head_tilt"] // 2
    cv.poly([(hx - 7, hy + 6), (hx - 6, hy - 2), (hx - 1, hy - 5), (hx + 4, hy - 4), (hx + 7, hy + 1),
             (hx + 6, hy + 7), (hx, hy + 9)], "robe_1")
    cv.line((hx - 6, hy - 2), (hx - 1, hy - 5), "robe_3")
    cv.poly([(hx + 1, hy - 1), (hx + 5, hy), (hx + 6, hy + 6), (hx + 2, hy + 7)], "void")     # hood opening
    # cracked ivory mask: only the lower half catches the light
    cv.px(hx + 4, hy + 3, "ivory_0")
    cv.line((hx + 3, hy + 4), (hx + 5, hy + 4), "ivory_1")
    cv.line((hx + 3, hy + 5), (hx + 5, hy + 5), "ivory_0")
    cv.px(hx + 5, hy + 5, "ivory_2")
    cv.px(hx + 4, hy + 2, "void")                                # empty eye socket
    cv.px(hx + 3, hy + 5, "void")                                # the crack

    # --- arm and staff in front ---------------------------------------------------
    if not behind:
        draw_staff(cv, p)
    hand = p["hand"]
    elbow = (sx + (hand[0] - sx) * 0.5, sy + (hand[1] - sy) * 0.5 + 2)
    cv.line((sx, sy), elbow, "robe_2", 3)                        # sleeve
    cv.line(elbow, hand, "ivory_0")                              # bony forearm
    cv.px(hand[0], hand[1], "ivory_1")
    cv.px(hand[0] + 1, hand[1], "ivory_0")

    cv.outline()
    return cv.img


# ---------------------------------------------------------------------------
# Animations
# ---------------------------------------------------------------------------
def anim_idle():
    return [draw_pilgrim(pose(bob=[0, 1, 1, 0][i], flame=i, hand=(58, 50 + [0, 1, 1, 0][i]),
                              sway=[0, 0, 1, 1][i], bell_swing=[0, 0, 1, 0][i])) for i in range(4)]


def anim_walk():
    frames = []
    for i in range(6):
        t = 2 * pi * i / 6
        frames.append(draw_pilgrim(pose(
            lean=1, bob=1 if i % 3 == 1 else 0, step=round(cos(t)), sway=round(sin(t)),
            hand=(58 + round(2 * cos(t)), 50), staff=-80 + round(6 * cos(t)),
            flame=i, bell_swing=round(sin(t + 1)))))
    return frames


def anim_attack():
    return [
        # STARTUP: staff hauled back over the shoulder - the bell rings, the glint shows
        draw_pilgrim(pose(lean=-2, hand=(50, 42), staff=-150, staff_up=32, staff_down=10, flame=0,
                          bell_swing=2, tell=True)),
        draw_pilgrim(pose(lean=-4, head_tilt=1, hand=(47, 40), staff=-165, staff_up=32, staff_down=10,
                          flame=1, bell_swing=-2, tell=True)),
        # ACTIVE: brought down in a heavy arc
        draw_pilgrim(pose(lean=5, bob=2, hand=(62, 46), staff=-10, staff_up=32, staff_down=8, flame=2, sway=-2)),
        draw_pilgrim(pose(lean=6, bob=4, hand=(63, 52), staff=36, staff_up=30, staff_down=8, flame=0, sway=-2)),
        # RECOVERY: the staff bites the ground; slow to haul it back up
        draw_pilgrim(pose(lean=6, bob=4, hand=(63, 53), staff=38, staff_up=30, staff_down=8, flame=1, sway=-1)),
        draw_pilgrim(pose(lean=3, bob=2, hand=(60, 50), staff=-30, staff_up=30, staff_down=12, flame=2)),
    ]


def anim_hurt():
    return [draw_pilgrim(pose(lean=-3, head_tilt=2, hand=(55, 49), staff=-70, flame=0, bell_swing=2, sway=2)),
            draw_pilgrim(pose(lean=-2, head_tilt=1, hand=(56, 50), staff=-74, flame=1, bell_swing=-1, sway=1))]


def anim_stagger():  # reeling - the opening to punish
    return [draw_pilgrim(pose(lean=-5, bob=2, head_tilt=4, hand=(53, 54), staff=-50, flame=i, bell_swing=s,
                              sway=2 - i)) for i, s in enumerate((2, -2, 1))]


def anim_death():
    rows = [(0.0, True, -3, -70), (0.2, True, -2, -40), (0.45, True, 0, -10),
            (0.7, True, 2, 15), (0.9, False, 3, 25), (1.0, False, 3, 25)]
    return [draw_pilgrim(pose(crumple=c, lit=lit, lean=l, hand=(56 + i, 54 + 3 * i), staff=a, flame=i,
                              head_tilt=1 if i < 2 else 0)) for i, (c, lit, l, a) in enumerate(rows)]


ANIMS = [
    ("idle", anim_idle(), 4, True),
    ("walk", anim_walk(), 6, True),
    ("attack", anim_attack(), 8, False),
    ("hurt", anim_hurt(), 10, False),
    ("stagger", anim_stagger(), 6, True),
    ("death", anim_death(), 8, False),
]


def build():
    cols = max(len(f) for _, f, _, _ in ANIMS)
    sheet = Image.new("RGBA", (cols * FW, len(ANIMS) * FH), (0, 0, 0, 0))
    for row, (_, frames, _, _) in enumerate(ANIMS):
        for col, fr in enumerate(frames):
            sheet.paste(fr, (col * FW, row * FH))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    sheet.save(SHEET_OUT)
    bg = Image.new("RGBA", sheet.size, (20, 19, 22, 255))
    bg.alpha_composite(sheet)
    PREVIEW_OUT.parent.mkdir(parents=True, exist_ok=True)
    bg.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST).save(PREVIEW_OUT)
    print("sheet:", SHEET_OUT, sheet.size)

    subs, anims = [], []
    for row, (name, frames, fps, loop) in enumerate(ANIMS):
        refs = []
        for col in range(len(frames)):
            rid = f"Atlas_{name}_{col}"
            subs.append(f'[sub_resource type="AtlasTexture" id="{rid}"]\natlas = ExtResource("1_sheet")\n'
                        f'region = Rect2({col * FW}, {row * FH}, {FW}, {FH})\n')
            refs.append('{\n"duration": 1.0,\n"texture": SubResource("%s")\n}' % rid)
        anims.append('{\n"frames": [%s],\n"loop": %s,\n"name": &"%s",\n"speed": %.1f\n}'
                     % (", ".join(refs), "true" if loop else "false", name, fps))
    FRAMES_OUT.write_text(f'[gd_resource type="SpriteFrames" load_steps={len(subs) + 2} format=3]\n\n'
                          f'[ext_resource type="Texture2D" path="{SHEET_RES}" id="1_sheet"]\n\n'
                          + "\n".join(subs) + "\n[resource]\nanimations = [" + ", ".join(anims) + "]\n",
                          encoding="utf-8", newline="\n")
    print("frames:", FRAMES_OUT)


if __name__ == "__main__":
    import sys
    build()
    if len(sys.argv) > 1:
        picks = [("idle", 0), ("walk", 2), ("attack", 1), ("attack", 3), ("stagger", 0), ("death", 3), ("death", 5)]
        lookup = {n: f for n, f, _, _ in ANIMS}
        img = Image.new("RGBA", (FW * len(picks), FH), (20, 19, 22, 255))
        for k, (a, i) in enumerate(picks):
            img.alpha_composite(lookup[a][i], (k * FW, 0))
        img.resize((img.width * 6, FH * 6), Image.NEAREST).save(sys.argv[1])
