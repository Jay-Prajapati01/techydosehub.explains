"""Rigged host: the orange robot. One approved picture, animated in code.

- body/head from the original image (never redrawn)
- the raised chip arm is cut out and rotated at the shoulder (wave, point, stop)
- the black visor face is repainted live: eyes follow things, blink, change expression
- stage transforms: flip, tilt, squash/stretch, bob, jump
- fx: ! ? sweat, sparkles, confetti
"""
import math, random
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

HERE = Path(__file__).parent
ARM_POLY = [(437, 20), (570, 20), (570, 267), (493, 282), (433, 299), (402, 299), (399, 273), (427, 230), (433, 200), (431, 20)]
PIVOT = (408, 292)
VISOR = [(176, 132), (232, 104), (330, 88), (396, 98), (408, 132), (407, 214), (398, 256), (350, 272), (254, 262), (192, 236), (166, 190)]
CYAN, CYAN2, PINK = (110, 235, 255), (30, 160, 215), (255, 150, 170)
SS = 2

def _ease(x): x = max(0, min(1, x)); return 3 * x * x - 2 * x ** 3

class Host:
    def __init__(self):
        im = Image.open(HERE / "character" / "main_cutout.png").convert("RGBA")
        a = np.array(im)
        h = a.shape[0]
        stain = (np.arange(h)[:, None] > 525) & (a[:, :, 0] > 195) & (a[:, :, 1] > 160) & (a[:, :, 2] > 120)
        a[:, :, 3] = np.where(stain, 0, a[:, :, 3])
        im = Image.fromarray(a)
        self.size = im.size
        m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon(ARM_POLY, fill=255)
        arm = im.copy(); arm.putalpha(ImageChops.multiply(im.split()[3], m))
        base = im.copy(); base.putalpha(ImageChops.subtract(im.split()[3], m))
        v = Image.new("L", im.size, 0); ImageDraw.Draw(v).polygon(VISOR, fill=255)
        self.visor = v
        dark = Image.new("RGBA", im.size, (9, 10, 16, 255)); base.paste(dark, (0, 0), v)
        self.base, self.arm = base, arm
        self.bbox = (150, 70, 430, 290)
        self.arm_cache = {}

    # ---------------------------------------------------------------- face
    def face(self, expr, look=(0, 0), blink=0.0, t=0.0):
        x0, y0, x1, y1 = self.bbox
        w, h = x1 - x0, y1 - y0
        L = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        def P(x, y): return ((x - x0) * SS, (y - y0) * SS)
        lx, ly = look
        e = {"happy": dict(sc=1.0, pup=.55, mouth="smile", brow=0),
             "surprised": dict(sc=1.22, pup=.38, mouth="o", brow=-14),
             "think": dict(sc=.95, pup=.5, mouth="flat", brow=-6, tilt=1),
             "joy": dict(sc=1.0, pup=.55, mouth="grin", brow=-4, arcs=True),
             "confused": dict(sc=1.0, pup=.5, mouth="wavy", brow=-4, tilt=2),
             "wink": dict(sc=1.0, pup=.55, mouth="smile", brow=0, wink=True),
             "sad": dict(sc=.9, pup=.6, mouth="frown", brow=4)}[expr]
        eyes = [((233, 193), 38, 44), ((370, 155), 36, 42)]
        for i, ((cx, cy), rx, ry) in enumerate(eyes):
            sc = e["sc"] * (0.78 if (e.get("tilt") == 2 and i == 1) else 1.0)
            cx += lx * 5; cy += ly * 4
            bl = max(blink, 0)
            arc = e.get("arcs") or (e.get("wink") and i == 1)
            if arc:
                pts = [P(cx + rx * 0.9 * math.cos(math.pi + a * math.pi / 20), cy + 8 + ry * .55 * math.sin(math.pi + a * math.pi / 20)) for a in range(21)]
                d.line(pts, fill=CYAN + (255,), width=11 * SS, joint="curve")
                continue
            ryy = max(4, ry * sc * (1 - 0.92 * bl))
            d.ellipse([*P(cx - rx * sc, cy - ryy), *P(cx + rx * sc, cy + ryy)], fill=CYAN + (255,))
            d.ellipse([*P(cx - rx * sc * .8, cy - ryy * .8), *P(cx + rx * sc * .8, cy + ryy * .8)], outline=CYAN2 + (255,), width=3 * SS)
            if bl < 0.5:
                pr = rx * sc * e["pup"]
                px, py = cx + lx * rx * .38, cy + ly * ry * .35
                d.ellipse([*P(px - pr, py - pr * 1.15), *P(px + pr, py + pr * 1.15)], fill=(8, 12, 22, 255))
                d.ellipse([*P(px + pr * .15, py - pr * .85), *P(px + pr * .15 + 13, py - pr * .85 + 13)], fill=(255, 255, 255, 255))
        for i, (bx, by, ang) in enumerate([(220, 137, -12), (350, 104, -18)]):
            bb = e["brow"] * (1.4 if (e.get("tilt") == 1 and i == 0) else 1)
            if e.get("tilt") == 2: bb = -12 if i == 0 else 8
            pts = [P(bx - 32 + k * 4, by + bb + 5 * math.sin(k / 16 * math.pi) * -1 + ang * (k - 8) / 40) for k in range(17)]
            d.line(pts, fill=CYAN + (255,), width=6 * SS, joint="curve")
        mx, my = 327 + lx * 6, 220 + ly * 4
        m = e["mouth"]
        if m in ("smile", "grin"):
            wd, hh = (38, 30) if m == "smile" else (52, 44)
            d.pieslice([*P(mx - wd, my - hh), *P(mx + wd, my + hh)], 0, 180, fill=PINK + (255,))
            d.pieslice([*P(mx - wd * .55, my + hh * .3), *P(mx + wd * .55, my + hh * 1.1)], 180, 360, fill=(255, 190, 200, 255)) if False else None
            d.ellipse([*P(mx - wd * .45, my + hh * .45), *P(mx + wd * .45, my + hh * .95)], fill=(255, 110, 135, 255))
        elif m == "o":
            d.ellipse([*P(mx - 17, my - 12), *P(mx + 17, my + 26)], fill=(255, 140, 160, 255))
            d.ellipse([*P(mx - 9, my - 3), *P(mx + 9, my + 17)], fill=(150, 40, 70, 255))
        elif m == "flat":
            d.line([P(mx - 22 + 6, my + 8), P(mx + 22 + 6, my + 4)], fill=PINK + (255,), width=8 * SS)
        elif m == "wavy":
            d.line([P(mx - 28 + k * 4, my + 8 + 6 * math.sin(k * 1.1 + t * 6)) for k in range(15)], fill=PINK + (255,), width=7 * SS, joint="curve")
        elif m == "frown":
            d.arc([*P(mx - 30, my + 6), *P(mx + 30, my + 44)], 200, 340, fill=PINK + (255,), width=8 * SS)
        glow = L.filter(ImageFilter.GaussianBlur(7 * SS))
        L = Image.alpha_composite(glow, L)
        L = L.resize((w, h), Image.LANCZOS)
        full = Image.new("RGBA", self.size, (0, 0, 0, 0)); full.paste(L, (x0, y0))
        full.putalpha(ImageChops.multiply(full.split()[3], self.visor))
        return full

    def sprite(self, expr="happy", look=(0, 0), arm=0.0, blink=0.0, t=0.0):
        s = self.base.copy()
        s.alpha_composite(self.face(expr, look, blink, t))
        key = round(arm)
        if key not in self.arm_cache:
            self.arm_cache[key] = self.arm.rotate(-key, center=PIVOT, resample=Image.BICUBIC)
            if len(self.arm_cache) > 160: self.arm_cache.pop(next(iter(self.arm_cache)))
        s.alpha_composite(self.arm_cache[key])
        return s

HOST = None
def host():
    global HOST
    if HOST is None: HOST = Host()
    return HOST

# ---------------------------------------------------------------- fx
def fx_draw(d, kind, cx, cy, t, size=1.0):
    from engine import tx, RED, BLUE, YEL, GREEN, INK, stroke
    if kind == "!":
        for i, dx in enumerate((-40, 0, 40)):
            tx(d, (cx + dx * size, cy - 10 * (1 - abs(dx) / 80) * size + math.sin(t * 20 + i) * 4), "!", int(80 * size), RED)
    elif kind == "?":
        for i in range(3):
            a = t * 2.2 + i * 2.1
            tx(d, (cx + 70 * size * math.cos(a), cy + 28 * size * math.sin(a) - 20), "?", int(70 * size), BLUE)
    elif kind == "sweat":
        yy = cy + ((t * 90) % 60)
        d.ellipse([cx + 55 * size, yy, cx + 75 * size, yy + 30 * size], fill=(120, 200, 255), outline=INK, width=3)
    elif kind == "sparkle":
        for i in range(5):
            a = t * 3 + i * 1.26; r = (60 + 15 * math.sin(t * 5 + i)) * size
            x, y = cx + r * 1.5 * math.cos(a), cy + r * math.sin(a)
            s = (10 + 7 * math.sin(t * 9 + i)) * size
            d.polygon([(x, y - s), (x + s * .3, y - s * .3), (x + s, y), (x + s * .3, y + s * .3), (x, y + s), (x - s * .3, y + s * .3), (x - s, y), (x - s * .3, y - s * .3)], fill=YEL, outline=INK)
    elif kind == "think":
        for i, (dx, dy, r) in enumerate([(70, -10, 8), (100, -40, 12), (140, -80, 18)]):
            if t * 3 % 3 > i * .5: d.ellipse([cx + dx * size - r, cy + dy * size - r, cx + dx * size + r, cy + dy * size + r], fill=(255, 255, 255), outline=INK, width=3)

def confetti(d, t, W, H, seed=3):
    cols = [(232, 69, 60), (47, 125, 225), (255, 190, 40), (40, 170, 100), (200, 80, 200)]
    r = random.Random(seed)
    for i in range(60):
        x = r.uniform(0, W); sp = r.uniform(250, 600); y0 = r.uniform(-400, 0)
        y = y0 + t * sp
        if 0 < y < H:
            ang = t * r.uniform(2, 8) + i
            w, h = 16, 9
            d.polygon([(x + w * math.cos(ang), y + w * math.sin(ang)), (x - h * math.sin(ang), y + h * math.cos(ang)),
                       (x - w * math.cos(ang), y - w * math.sin(ang)), (x + h * math.sin(ang), y - h * math.cos(ang))], fill=cols[i % 5])

# ---------------------------------------------------------------- draw on stage
def draw_host(img, t, st):
    """st: x, y(bottom center), h, flip, tilt(deg), squash, expr, look, arm, blink, fx, jump"""
    hs = host()
    lk = st.get("look", (0, 0))
    if st.get("flip"): lk = (-lk[0], lk[1])
    spr = hs.sprite(st.get("expr", "happy"), lk, st.get("arm", 0), st.get("blink", 0), t)
    if st.get("flip"): spr = spr.transpose(Image.FLIP_LEFT_RIGHT)
    sq = st.get("squash", 1.0); sc = st.get("scale", 1.0)
    h = max(10, int(st["h"] * sc * sq)); w = max(10, int(st["h"] * sc * (2 - sq) * spr.width / spr.height))
    spr = spr.resize((w, h), Image.LANCZOS)
    tilt = st.get("tilt", 0)
    if tilt: spr = spr.rotate(tilt, expand=True, resample=Image.BICUBIC, center=(spr.width / 2, spr.height))
    x, y = st["x"], st["y"] - st.get("jump", 0)
    shw = max(4, int(st["h"] * .55 * sc))
    sh = Image.new("RGBA", (shw, 30), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([0, 0, shw - 1, 29], fill=(60, 50, 30, 60))
    img.paste(sh.convert("RGB"), (int(x - shw / 2), int(st["y"] - 18)), sh.split()[3])
    img.paste(spr.convert("RGB"), (int(x - spr.width / 2), int(y - spr.height)), spr.split()[3])
    d = ImageDraw.Draw(img)
    hx = x + (-1 if st.get("flip") else 1) * 0.0
    for k in st.get("fx", []):
        fx_draw(d, k, hx, y - st["h"] * sc * 1.0, t, st["h"] / 400)
