"""Series ident, played right after the hook while the narrator says the series name.
Dark screen > scan line > circuit traces > glowing "eye" emblem opens > title slams on the spoken words > paper wipe.
"""
import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

W, H = 1080, 1920
NAVY, CYAN, WHITE, YEL, PAPER = (8, 11, 26), (90, 225, 255), (255, 255, 255), (255, 228, 92), (251, 246, 233)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return 3 * x * x - 2 * x ** 3
def back(x):
    x = clamp(x); c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def marks(words, dur):
    """Times (scene seconds) of the spoken series-name words, so the graphics hit on them."""
    def find(w, fb):
        for x in words:
            if "".join(c for c in x["word"].lower() if c.isalpha()) == w: return max(0.3, x["start"])
        return fb
    return dict(tech=find("tech", dur * .35), actually=find("actually", dur * .55), see=find("see", dur * .7),
                eye=max(0.5, find("series", dur * .25) - 0.2), wipe=dur - 0.85)

_paths = None
def paths():
    global _paths
    if _paths is None:
        r = random.Random(5); _paths = []
        dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        for k in range(22):
            x, y = 540 + r.uniform(-30, 30), 960 + r.uniform(-30, 30); pts = [(x, y)]
            dx, dy = r.choice(dirs)
            for s in range(r.randint(4, 7)):
                L = r.uniform(90, 260); x += dx * L; y += dy * L; pts.append((x, y))
                dx, dy = r.choice([d for d in dirs if d != (-dx, -dy) and d != (dx, dy)])
            _paths.append(pts)
    return _paths

def seg_points(pts, prog):
    total = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))
    goal = total * clamp(prog); out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if goal >= L: out.append(b); goal -= L
        else:
            out.append((a[0] + (b[0] - a[0]) * goal / L, a[1] + (b[1] - a[1]) * goal / L)); break
    return out

def font(size): return ImageFont.truetype("C:/Windows/Fonts/segoeprb.ttf", int(size))

def put_text(img, s, cy, size, color, scale=1.0, alpha=1.0, glow=None, letters=None):
    if alpha <= 0.01 or scale <= 0.01: return
    f = font(size); bb = f.getbbox(s); w, h = bb[2] - bb[0] + 80, bb[3] - bb[1] + 80
    L = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if letters is None:
        d.text((w / 2, h / 2), s, font=f, fill=color + (255,), anchor="mm")
    else:
        x = w / 2 - f.getlength(s) / 2
        for i, ch in enumerate(s):
            cw = f.getlength(ch); k = clamp(letters * len(s) - i)
            if k > 0: d.text((x + cw / 2, h / 2 - (1 - k) * 60), ch, font=f, fill=color + (int(255 * clamp(k * 2)),), anchor="mm")
            x += cw
    if glow:
        g = Image.new("RGBA", (w, h), glow + (0,)); g.paste(Image.new("RGBA", (w, h), glow + (200,)), (0, 0), L.split()[3])
        L = Image.alpha_composite(g.filter(ImageFilter.GaussianBlur(14)), L)
    scale = min(scale, max(1.0, W * 0.9 / w))  # keep big titles inside the frame
    if scale != 1.0: L = L.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS)
    if alpha < 1: L.putalpha(L.split()[3].point(lambda v: int(v * alpha)))
    img.paste(L.convert("RGB"), (int(540 - L.width / 2), int(cy - L.height / 2)), L.split()[3])

def eye(ld, t, opn, fade):
    """Circuit 'eye': lens outline, iris ring, chip pupil that looks around."""
    cx, cy, hw, hh = 540, 960, 290, max(2, 165 * opn)
    col = tuple(int(c * fade) for c in CYAN)
    us = [i / 30 * 2 - 1 for i in range(31)]
    ld.line([(cx + hw * u, cy - hh * (1 - u * u)) for u in us], fill=col, width=11, joint="curve")
    ld.line([(cx + hw * u, cy + hh * (1 - u * u)) for u in us], fill=col, width=11, joint="curve")
    if opn > 0.35:
        lx, ly = 22 * math.sin(t * 1.7), 10 * math.sin(t * 2.3)
        r = 118 * min(1, opn * 1.1)
        ld.ellipse([cx + lx - r, cy + ly - r, cx + lx + r, cy + ly + r], outline=col, width=9)
        for k in range(16):
            a = k * math.pi / 8
            ld.line([(cx + lx + (r - 26) * math.cos(a), cy + ly + (r - 26) * math.sin(a)), (cx + lx + (r - 8) * math.cos(a), cy + ly + (r - 8) * math.sin(a))], fill=col, width=5)
        s = 44 * min(1, opn)
        ld.rectangle([cx + lx - s, cy + ly - s, cx + lx + s, cy + ly + s], outline=(255, 255, 255), width=8)
        ld.rectangle([cx + lx - s * .45, cy + ly - s * .45, cx + lx + s * .45, cy + ly + s * .45], fill=(255, 255, 255))
        for k in range(-2, 3):
            for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                px, py = cx + lx + sx * (s + 14) + (0 if sx else k * 24), cy + ly + sy * (s + 14) + (0 if sy else k * 24)
                ld.line([(px, py), (px + sx * 12, py + sy * 12)], fill=(255, 255, 255), width=5)

def frame(t, label, mk):
    img = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(img)
    off = (t * 25) % 100
    for x in range(-100, W + 100, 100): d.line([(x + off, 0), (x + off, H)], fill=(16, 22, 48), width=2)
    for y in range(-100, H + 100, 100): d.line([(0, y + off), (W, y + off)], fill=(16, 22, 48), width=2)
    if t < 1.2:
        r = 14 + 6 * math.sin(t * 14); d.ellipse([540 - r, 960 - r, 540 + r, 960 + r], fill=WHITE)
        wl = 540 * ease_out(t / 0.45); d.line([(540 - wl, 960), (540 + wl, 960)], fill=CYAN, width=5)
    lay = Image.new("RGB", (W, H), (0, 0, 0)); ld = ImageDraw.Draw(lay)
    k = ease_out((t - 0.15) / 1.1)
    fade = 1 - clamp((t - mk["eye"] - 0.6) / 1.2) * 0.8
    if k > 0:
        for pts in paths():
            pp = seg_points(pts, k); col = tuple(int(c * fade) for c in CYAN)
            ld.line(pp, fill=col, width=6, joint="curve")
            x, y = pp[-1]; ld.ellipse([x - 11, y - 11, x + 11, y + 11], fill=tuple(int(c * fade) for c in WHITE))
    opn = ease_out((t - mk["eye"]) / 0.55)
    if opn > 0: eye(ld, t, opn, 1.0)
    small = lay.resize((W // 2, H // 2)).filter(ImageFilter.GaussianBlur(4)).resize((W, H))
    arr = np.asarray(img).astype(np.int16) + np.asarray(lay).astype(np.int16) + np.asarray(small).astype(np.int16)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    if 0 < t - mk["eye"] < 0.25:
        img = Image.blend(img, Image.new("RGB", (W, H), WHITE), 0.8 * (1 - (t - mk["eye"]) / 0.25))
    for s_, cy, size, key in [("TECH YOU CAN", 330, 112, "tech"), ("ACTUALLY", 480, 150, "actually")]:
        if t >= mk[key]:
            q = (t - mk[key]) / 0.35
            put_text(img, s_, cy, size, WHITE, scale=1 + (1 - ease_out(q)) * 1.2, alpha=clamp(q * 2), glow=CYAN)
    if t >= mk["see"]:
        q = t - mk["see"]
        put_text(img, "SEE", 1530, 380, YEL, scale=1 + 0.06 * math.exp(-q * 8) * math.sin(q * 30), glow=(255, 160, 20), letters=clamp(q / 0.5))
        sw = ease_io((q - 0.3) / 0.5)
        if 0 < sw < 1:
            x = -200 + (W + 400) * sw
            L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(L).polygon([(x, 180), (x + 90, 180), (x - 60, 1700), (x - 150, 1700)], fill=(255, 255, 255, 90))
            img.paste(L.convert("RGB"), (0, 0), L.split()[3])
    if t >= mk["tech"]:
        kk = back((t - mk["tech"]) * 3); w, h = 200 * kk, 64 * kk; d = ImageDraw.Draw(img)
        d.rounded_rectangle([540 - w / 2, 1815 - h / 2, 540 + w / 2, 1815 + h / 2], radius=10, outline=WHITE, width=5)
        if kk > .8: d.text((540, 1815), label, font=font(44), fill=WHITE, anchor="mm")
    hits = [mk["eye"], mk["tech"], mk["actually"], mk["see"]]
    pz = sum(0.06 * math.exp(-(t - tt) * 10) for tt in hits if t >= tt)
    shake = sum(14 * math.exp(-(t - tt) * 14) for tt in hits[1:] if t >= tt)
    if pz > 0.001 or shake > 0.5:
        s = 1 + pz; w2, h2 = W / s, H / s
        l = (W - w2) / 2 + random.Random(int(t * 60)).uniform(-shake, shake); tp = (H - h2) / 2 + random.Random(int(t * 60) + 1).uniform(-shake, shake)
        l = max(0.0, min(W - w2, l)); tp = max(0.0, min(H - h2, tp))
        img = img.resize((W, H), Image.BILINEAR, box=(l, tp, l + w2, tp + h2))
    if t > mk["wipe"]:
        q = ease_io((t - mk["wipe"]) / 0.8); R = 1300 * q
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([540 - R, 960 - R, 540 + R, 960 + R], fill=255)
        img.paste(Image.new("RGB", (W, H), PAPER), (0, 0), m)
        ImageDraw.Draw(img).ellipse([540 - R, 960 - R, 540 + R, 960 + R], outline=(34, 34, 34), width=8)
    return img
