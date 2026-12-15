"""
Small pixel-art drawing library for THE LAST SAINT's level generator.

Every function draws hard-edged pixels (no anti-aliasing), so the output stays
true pixel art when Godot scales it up with nearest-neighbour filtering.
"""
from math import cos, sin, pi, sqrt
import random

import numpy as np
from PIL import Image, ImageDraw

BAYER4 = (np.array([[0, 8, 2, 10],
                    [12, 4, 14, 6],
                    [3, 11, 1, 9],
                    [15, 7, 13, 5]], dtype=np.float32) + 0.5) / 16.0


def hexc(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def bayer(w, h):
    return np.tile(BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w]


class Layer:
    """An RGBA image plus a drawing context."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    # --- numpy round trip for per-pixel effects -------------------------------
    def arr(self):
        return np.array(self.img)

    def set_arr(self, a):
        self.img = Image.fromarray(a.astype(np.uint8), "RGBA")
        self.d = ImageDraw.Draw(self.img)

    def paste(self, other, x=0, y=0):
        self.img.alpha_composite(other.img, (int(x), int(y)))
        self.d = ImageDraw.Draw(self.img)

    def save(self, path):
        self.img.save(path)

    # --- primitives -----------------------------------------------------------
    def px(self, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), hexc(c) if isinstance(c, str) else c)

    def rect(self, x0, y0, x1, y1, c):
        if x1 < x0 or y1 < y0:
            return
        self.d.rectangle([int(x0), int(y0), int(x1), int(y1)], fill=hexc(c))

    def poly(self, pts, c):
        self.d.polygon([(int(round(x)), int(round(y))) for x, y in pts], fill=hexc(c))

    def line(self, a, b, c, width=1):
        self.d.line([(int(round(a[0])), int(round(a[1]))), (int(round(b[0])), int(round(b[1])))],
                    fill=hexc(c), width=int(width))

    def ellipse(self, x0, y0, x1, y1, c, outline=None):
        self.d.ellipse([int(x0), int(y0), int(x1), int(y1)],
                       fill=hexc(c) if c else None, outline=hexc(outline) if outline else None)

    def ring(self, cx, cy, r, c):
        self.d.ellipse([int(cx - r), int(cy - r), int(cx + r), int(cy + r)], outline=hexc(c))

    # --- effects --------------------------------------------------------------
    def outline(self, c="#0b0a0d"):
        """1 px outline around every opaque shape (4-neighbourhood)."""
        a = self.arr()
        alpha = a[:, :, 3] > 0
        grow = np.zeros_like(alpha)
        grow[1:, :] |= alpha[:-1, :]
        grow[:-1, :] |= alpha[1:, :]
        grow[:, 1:] |= alpha[:, :-1]
        grow[:, :-1] |= alpha[:, 1:]
        edge = grow & ~alpha
        a[edge] = hexc(c)
        self.set_arr(a)

    def tint(self, c, amount):
        """Blend every opaque pixel toward colour c (atmospheric perspective)."""
        a = self.arr().astype(np.float32)
        col = np.array(hexc(c)[:3], dtype=np.float32)
        m = a[:, :, 3] > 0
        a[m, :3] = a[m, :3] * (1 - amount) + col * amount
        self.set_arr(a)


# ---------------------------------------------------------------------------
# Gradients, noise, fog
# ---------------------------------------------------------------------------
def vgrad(layer, stops, y0=0, y1=None, x0=0, x1=None):
    """Vertical gradient through colour stops, using ordered (Bayer) dithering."""
    y1 = layer.h if y1 is None else y1
    x1 = layer.w if x1 is None else x1
    h, w = y1 - y0, x1 - x0
    cols = np.array([hexc(s) for s in stops], dtype=np.uint8)
    n = len(stops) - 1
    t = np.linspace(0, n - 1e-6, h)[:, None].repeat(w, axis=1)
    idx = t.astype(int)
    frac = t - idx
    pick = np.where(frac > bayer(w, h), idx + 1, idx)
    a = layer.arr()
    a[y0:y1, x0:x1] = cols[pick]
    layer.set_arr(a)


def noise(w, h, scale, seed, octaves=3):
    """Smooth value noise in [0, 1]."""
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), dtype=np.float32)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        cw = max(2, int(w / scale) + 2)
        ch = max(2, int(h / scale) + 2)
        small = Image.fromarray((rng.random((ch, cw)) * 255).astype(np.uint8), "L")
        big = np.array(small.resize((w, h), Image.BICUBIC), dtype=np.float32) / 255.0
        out += big * amp
        total += amp
        amp *= 0.5
        scale /= 2.0
    out /= total
    return (out - out.min()) / max(1e-6, out.max() - out.min())


def fog(layer, color, y_center, height, density, seed, scale=40):
    """Dithered fog band: pixels are fogged where noise x density beats the Bayer threshold."""
    w, h = layer.w, layer.h
    n = noise(w, h, scale, seed)
    ys = np.arange(h)[:, None]
    falloff = np.clip(1 - np.abs(ys - y_center) / (height / 2), 0, 1)
    strength = n * falloff * density
    mask = strength > bayer(w, h)
    a = layer.arr()
    a[mask] = hexc(color)
    layer.set_arr(a)


def clouds(layer, color, y0, y1, seed, coverage=0.55, scale=60):
    w, h = layer.w, layer.h
    n = noise(w, h, scale, seed, octaves=4)
    ys = np.arange(h)[:, None]
    band = ((ys >= y0) & (ys < y1)).astype(np.float32)
    mask = (n * band) > (coverage + (bayer(w, h) - 0.5) * 0.12)
    a = layer.arr()
    a[mask] = hexc(color)
    layer.set_arr(a)


# ---------------------------------------------------------------------------
# Shapes
# ---------------------------------------------------------------------------
def dead_tree(layer, x, y, height, color, seed, width=4, depth=5, lean=0.0, spread=0.75):
    rng = random.Random(seed)

    def branch(x, y, ang, length, wdt, d):
        x2 = x + cos(ang) * length
        y2 = y - sin(ang) * length
        layer.line((x, y), (x2, y2), color, max(1, round(wdt)))
        if d == 0 or length < 3:
            return
        for _ in range(rng.choice((2, 2, 3))):
            branch(x2, y2, ang + rng.uniform(-spread, spread), length * rng.uniform(0.55, 0.78),
                   wdt * 0.62, d - 1)

    # trunk in two kinked segments, then the crown
    mid_x = x + lean * height * 0.4 + rng.uniform(-2, 2)
    mid_y = y - height * 0.45
    layer.line((x, y), (mid_x, mid_y), color, width + 1)
    layer.line((x - width, y), (x + width, y), color, 2)               # root flare
    ang = pi / 2 + lean * 0.5
    branch(mid_x, mid_y, ang, height * 0.3, width, depth)
    branch(mid_x, mid_y + height * 0.1, ang + 0.9, height * 0.22, width * 0.6, depth - 2)
    branch(mid_x, mid_y + height * 0.05, ang - 0.8, height * 0.25, width * 0.6, depth - 2)


def gravestone(layer, x, y, kind, base, light, dark, seed, scale=1.0):
    """x = centre, y = ground line."""
    rng = random.Random(seed)
    s = scale
    if kind == "round":
        w, h = int(10 * s), int(16 * s)
        layer.rect(x - w // 2, y - h + w // 2, x + w // 2, y, base)
        layer.ellipse(x - w // 2, y - h, x + w // 2, y - h + w, base)
        layer.rect(x - w // 2, y - h + w // 2, x - w // 2, y, light)
        layer.rect(x + w // 2, y - h + w // 2, x + w // 2, y, dark)
        layer.line((x, y - h + 4), (x, y - h + 9 * s), dark)          # engraved cross
        layer.line((x - 2, y - h + 6), (x + 2, y - h + 6), dark)
    elif kind == "cross":
        h = int(18 * s)
        layer.rect(x - 1, y - h, x + 1, y, base)
        layer.rect(x - 5 * s, y - h + 4 * s, x + 5 * s, y - h + 6 * s, base)
        layer.rect(x - 1, y - h, x - 1, y, light)
        layer.rect(x - 4 * s, y - 2, x + 4 * s, y, dark)
    elif kind == "monument":
        w, h = int(14 * s), int(34 * s)
        layer.rect(x - w // 2 - 3, y - 6, x + w // 2 + 3, y, dark)        # stepped base
        layer.rect(x - w // 2 - 1, y - 10, x + w // 2 + 1, y - 6, base)
        layer.rect(x - w // 2, y - h, x + w // 2, y - 10, base)
        layer.rect(x - w // 2 - 1, y - h - 3, x + w // 2 + 1, y - h, light)  # cap
        layer.rect(x - w // 2, y - h, x - w // 2 + 1, y - 10, light)
        layer.rect(x + w // 2 - 1, y - h, x + w // 2, y - 10, dark)
        layer.line((x, y - h + 5), (x, y - h + 18 * s), dark)
        layer.line((x - 3, y - h + 9), (x + 3, y - h + 9), dark)
    elif kind == "celtic":
        h = int(24 * s)
        layer.rect(x - 2, y - h, x + 1, y, base)
        layer.rect(x - 7, y - h + 6, x + 6, y - h + 8, base)
        layer.ring(x, y - h + 7, 4, base)
        layer.rect(x - 2, y - h, x - 2, y, light)
        layer.rect(x - 5, y - 3, x + 4, y, dark)
    # moss / lichen specks near the ground
    for _ in range(int(4 * s)):
        layer.px(x + rng.randint(-5, 5), y - rng.randint(0, 6), light)


def column(layer, x, top, bottom, w, base, light, dark, broken=False, seed=0):
    """Classical column: base, fluted shaft, capital. x = centre."""
    rng = random.Random(seed)
    hw = w // 2
    layer.rect(x - hw - 3, bottom - 5, x + hw + 3, bottom, dark)                 # plinth
    layer.rect(x - hw - 2, bottom - 8, x + hw + 2, bottom - 5, base)
    shaft_top = top + 8
    if broken:
        shaft_top = top + rng.randint(10, 40)
    layer.rect(x - hw, shaft_top, x + hw, bottom - 8, base)
    for fx in range(x - hw + 2, x + hw - 1, 3):                                 # fluting
        layer.line((fx, shaft_top + 1), (fx, bottom - 9), dark)
    layer.rect(x - hw, shaft_top, x - hw + 1, bottom - 8, light)
    layer.rect(x + hw, shaft_top, x + hw, bottom - 8, dark)
    if broken:
        for i in range(w + 1):                                                   # jagged break
            cut = rng.randint(0, 4)
            layer.rect(x - hw + i, shaft_top - cut, x - hw + i, shaft_top, base)
    else:
        layer.rect(x - hw - 3, top + 4, x + hw + 3, top + 8, base)              # capital
        layer.rect(x - hw - 4, top, x + hw + 4, top + 3, light)                 # abacus
        layer.rect(x - hw - 3, top + 7, x + hw + 3, top + 8, dark)


def brick_wall(layer, x0, y0, x1, y1, shades, mortar, seed, bw=12, bh=6, crack="#0b0a0d"):
    rng = random.Random(seed)
    layer.rect(x0, y0, x1, y1, mortar)
    row = 0
    for y in range(y0, y1, bh):
        off = (bw // 2) if row % 2 else 0
        for x in range(x0 - off, x1, bw):
            c = rng.choice(shades)
            if rng.random() < 0.04:
                c = mortar                                                       # missing brick
            layer.rect(max(x0, x), y, min(x1, x + bw - 2), min(y1, y + bh - 2), c)
        row += 1
    for _ in range(max(1, (x1 - x0) * (y1 - y0) // 4000)):                      # cracks
        cx, cy = rng.randint(x0, x1), rng.randint(y0, y1)
        for _ in range(rng.randint(4, 10)):
            nx, ny = cx + rng.randint(-3, 3), cy + rng.randint(1, 4)
            layer.line((cx, cy), (nx, ny), crack)
            cx, cy = nx, ny


def round_arch(layer, cx, spring_y, hw, bottom, fill):
    """Round-topped opening (window/door), filled with `fill`."""
    layer.rect(cx - hw, spring_y, cx + hw, bottom, fill)
    layer.ellipse(cx - hw, spring_y - hw, cx + hw, spring_y + hw, fill)


def pointed_mask(w, h, hw, spring):
    """Boolean mask of a gothic (equilateral) pointed arch inside a w x h box."""
    ys, xs = np.mgrid[0:h, 0:w]
    cx = w / 2
    lower = (ys >= spring) & (np.abs(xs - cx) <= hw)
    r = 2 * hw
    d1 = np.sqrt((xs - (cx - hw)) ** 2 + (ys - spring) ** 2) <= r
    d2 = np.sqrt((xs - (cx + hw)) ** 2 + (ys - spring) ** 2) <= r
    upper = (ys < spring) & d1 & d2 & (np.abs(xs - cx) <= hw)
    return lower | upper


def stained_glass(layer, x, y, w, h, glass, lead="#0b0a0d", saint=True, seed=0):
    """A pointed stained-glass window at (x, y) with size w x h; glass = [dark, mid, light]."""
    hw = w // 2
    spring = int(hw * sqrt(3))
    mask = pointed_mask(w, h, hw, spring)
    ys, xs = np.mgrid[0:h, 0:w]
    # glass brightness: lighter in the centre, lead lattice in diamonds
    centre = np.abs(xs - w / 2) / max(1, hw)
    val = np.clip(1.2 - centre - ys / h * 0.4, 0, 1) + (bayer(w, h) - 0.5) * 0.3
    cols = np.array([hexc(c) for c in glass])
    pick = np.clip((val * len(glass)).astype(int), 0, len(glass) - 1)
    img = cols[pick]
    lattice = ((xs + ys) % 7 == 0) | ((xs - ys) % 7 == 0) | (np.abs(xs - w // 2) < 1)
    img[lattice] = hexc(lead)
    a = layer.arr()
    region = a[y:y + h, x:x + w]
    region[mask] = img[mask]
    a[y:y + h, x:x + w] = region
    layer.set_arr(a)
    if saint:  # a saint drawn in darker glass, haloed, inside the window
        sx = x + w // 2
        top = y + spring - 2
        layer.ring(sx, top, 4, glass[-1])
        layer.ellipse(sx - 2, top - 2, sx + 2, top + 2, glass[0])
        layer.poly([(sx - 3, top + 4), (sx + 3, top + 4), (sx + 6, top + 44), (sx - 6, top + 44)], glass[0])
        layer.line((sx - 3, top + 12), (sx + 3, top + 12), glass[-1])


def blob_hole(w, h, cx, top, rx, ry, seed, rough=0.18):
    """Boolean mask of an irregular cave opening (noisy ellipse)."""
    import numpy as _np
    rng = random.Random(seed)
    pts = []
    n = 28
    offs = [1 + rng.uniform(-rough, rough) for _ in range(n)]
    for i in range(n):
        a = 2 * pi * i / n
        r = (offs[i] + offs[(i + 1) % n] + offs[i - 1]) / 3
        pts.append((cx + cos(a) * rx * r, top + ry + sin(a) * ry * r))
    img = Image.new("L", (w, h), 0)
    ImageDraw.Draw(img).polygon(pts, fill=255)
    return _np.array(img) > 0


def sigil(layer, cx, cy, r, c_out, c_in, c_glow):
    layer.ellipse(cx - r, cy - r, cx + r, cy + r, c_out)
    layer.ellipse(cx - r + 2, cy - r + 2, cx + r - 2, cy + r - 2, c_in)
    layer.ring(cx, cy, r - 4, c_glow)
    layer.ring(cx, cy, r // 2, c_glow)
    pts = []
    for i in range(16):                                   # 8-pointed star
        ang = i * pi / 8
        rr = (r - 5) if i % 2 == 0 else (r // 2 - 1)
        pts.append((cx + cos(ang) * rr, cy + sin(ang) * rr))
    for i in range(16):
        layer.line(pts[i], pts[(i + 1) % 16], c_glow)
    for i in range(12):                                   # runes on the ring
        ang = i * pi / 6
        layer.px(cx + cos(ang) * (r - 2), cy + sin(ang) * (r - 2), c_glow)
    layer.rect(cx - 1, cy - 1, cx + 1, cy + 1, c_glow)


def skull(layer, x, y, bone, shade, hole="#0b0a0d"):
    """Tiny 5x5 skull, (x, y) = top-left."""
    layer.rect(x + 1, y, x + 3, y, bone)
    layer.rect(x, y + 1, x + 4, y + 2, bone)
    layer.rect(x + 1, y + 3, x + 3, y + 4, shade)
    layer.px(x + 1, y + 2, hole)
    layer.px(x + 3, y + 2, hole)
    layer.px(x + 2, y + 4, hole)


def grass(layer, x0, x1, y, colors, seed, density=0.6, max_h=5):
    rng = random.Random(seed)
    for x in range(int(x0), int(x1)):
        if rng.random() < density:
            h = rng.randint(1, max_h)
            c = rng.choice(colors)
            lean = rng.choice((0, 0, 1, -1))
            layer.line((x, y), (x + lean, y - h), c)


def candle(layer, x, y, wax, wax_dark, flame, h=6):
    layer.rect(x, y - h, x + 1, y, wax)
    layer.px(x + 1, y - h + 1, wax_dark)
    layer.px(x, y - h - 1, flame)
    layer.px(x, y - h - 2, flame)


def stalactites(layer, x0, x1, y, colors, seed, max_len=40, density=0.08):
    rng = random.Random(seed)
    for x in range(int(x0), int(x1)):
        if rng.random() < density:
            length = rng.randint(6, max_len)
            w = rng.randint(2, 6)
            c = rng.choice(colors)
            layer.poly([(x - w, y), (x + w, y), (x + rng.randint(-1, 1), y + length)], c)
