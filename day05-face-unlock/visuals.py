"""Day 5 visuals: face unlock in the dark.
New technique: dark 'night vision' panel with an IR dot grid that shifts by depth -> wireframe depth map."""
import math
from PIL import Image, ImageDraw
from engine import *

DARK = (8, 14, 22); IRG = (90, 255, 150)

def lerp(a, b, k): return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))
def depth_col(z): return lerp((60, 120, 255), (255, 80, 60), clamp(z))

def panel(d, x0=80, y0=440, x1=1000, y1=1450, k=1.0):
    c = lerp((255, 255, 255), DARK, k)
    d.rounded_rectangle([x0, y0, x1, y1], radius=26, fill=c, outline=INK, width=8)

# ---- face model
def _zf(x, y):
    z = 0.95 * math.exp(-(x * x / 0.05 + (y - 0.08) ** 2 / 0.30))
    z += 0.45 * math.exp(-(x * x / 0.9 + y * y / 1.3))
    z -= 0.22 * math.exp(-((abs(x) - 0.42) ** 2 / 0.03 + (y + 0.33) ** 2 / 0.02))
    z += 0.25 * math.exp(-(x * x / 0.12 + (y - 0.55) ** 2 / 0.015))
    return clamp(z / 1.2)

NX, NY = 15, 19
GRID = {}
for j in range(NY):
    for i in range(NX):
        x = (i / (NX - 1)) * 2 - 1; y = (j / (NY - 1)) * 2 - 1
        if x * x + y * y <= 1.0: GRID[(i, j)] = (x, y, _zf(x, y))

def P(g, cx, cy, rx, ry, yaw=0.0, shift=0.0):
    x, y, z = g
    return (cx + rx * (x * math.cos(yaw) + 0.35 * z * math.sin(yaw)) + shift * z, cy + ry * y)

def outline(d, cx, cy, rx, ry, col, w=6):
    pts = [(cx + rx * 1.02 * math.cos(a / 48 * 6.2832), cy + ry * 1.02 * math.sin(a / 48 * 6.2832)) for a in range(49)]
    d.line(pts, fill=col, width=w, joint="curve")
    for sx in (-1, 1):
        d.ellipse([cx + sx * rx * .42 - 18, cy - ry * .33 - 10, cx + sx * rx * .42 + 18, cy - ry * .33 + 10], outline=col, width=4)
    d.line([(cx - rx * .25, cy + ry * .55), (cx + rx * .25, cy + ry * .55)], fill=col, width=4)

def mesh(d, cx, cy, rx, ry, yaw=0.0, prog=1.0, w=3, color=None):
    keys = sorted(GRID, key=lambda k: (k[1], k[0]))
    n = int(len(keys) * clamp(prog)); show = set(keys[:n])
    for (i, j) in show:
        a = P(GRID[(i, j)], cx, cy, rx, ry, yaw)
        for nb in ((i + 1, j), (i, j + 1)):
            if nb in show:
                b = P(GRID[nb], cx, cy, rx, ry, yaw)
                c = color or depth_col((GRID[(i, j)][2] + GRID[nb][2]) / 2)
                d.line([a, b], fill=c, width=w)
    for k in show:
        p = P(GRID[k], cx, cy, rx, ry, yaw); c = color or depth_col(GRID[k][2])
        d.ellipse([p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4], fill=c)

def phone(d, cx, cy, w, h, scr=(40, 44, 60), seed=200):
    rect_s(d, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, INK, 8, 1, (255, 255, 255), seed, 2)
    d.rounded_rectangle([cx - w / 2 + 18, cy - h / 2 + 38, cx + w / 2 - 18, cy + h / 2 - 38], radius=10, fill=scr)
    d.rounded_rectangle([cx - 26, cy - h / 2 + 14, cx + 26, cy - h / 2 + 24], radius=5, fill=INK)

def lock(d, cx, cy, s, openk, col):
    d.rounded_rectangle([cx - 60 * s, cy - 10 * s, cx + 60 * s, cy + 80 * s], radius=int(14 * s), fill=col, outline=INK, width=7)
    lift = 38 * s * openk
    d.arc([cx - 40 * s, cy - 90 * s - lift, cx + 40 * s, cy - 10 * s - lift + 10], 180, 360, fill=INK, width=int(12 * s))
    d.line([(cx - 40 * s, cy - 50 * s - lift), (cx - 40 * s, cy - 8 * s - lift * (0 if openk > .5 else 1))], fill=INK, width=int(12 * s))
    d.line([(cx + 40 * s, cy - 50 * s - lift), (cx + 40 * s, cy - 8 * s)], fill=INK, width=int(12 * s))
    d.ellipse([cx - 9 * s, cy + 22 * s, cx + 9 * s, cy + 40 * s], fill=INK)

def beam(d, x0, y0, x1, y1, col, t, n=7, spread=0.5):
    for i in range(n):
        u = (i / (n - 1) - .5) * spread
        for k in range(8):
            q = ((t * 1.3) + k / 8) % 1.0
            xx = x0 + (x1 - x0) * q; yy = y0 + (y1 - y0) * q + u * (y1 - y0 + 80) * q
            r = 3 + 3 * q
            d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=col)

# ------------------------------------------------------------------ scenes
def v_hook(img, d, t, dur):
    tx(d, (540, 300), "Lights band,", 86)
    hl(img, (140, 385, 940, 545), YEL, 230)
    tx(d, (540, 465), "aankhein band!", 96 * min(1, back(t * 3)), RED)
    off = ease_io(seg(t, 0.6, 1.6))
    panel(d, 80, 600, 1000, 1440, off)
    # lamp
    lc = lerp(YEL, (60, 60, 70), off)
    d.polygon([(250, 700), (330, 700), (360, 770), (220, 770)], fill=lc, outline=INK)
    d.line([(290, 640), (290, 700)], fill=INK, width=6)
    if off < .9:
        glow(img, 180, 760, 400, 900, (255, 240, 170), 30, int(120 * (1 - off)))
    tx(d, (290, 830), "OFF", 44, (255, 255, 255) if off > .5 else INK, "ink")
    # face with closed eyes
    cx, cy = 330, 1110
    fc = lerp((247, 205, 160), (50, 60, 70), off * .8)
    d.ellipse([cx - 120, cy - 150, cx + 120, cy + 150], fill=fc, outline=INK if off < .5 else (120, 140, 150), width=6)
    for sx in (-1, 1): d.arc([cx + sx * 48 - 28, cy - 50, cx + sx * 48 + 28, cy - 10], 20, 160, fill=INK, width=6)
    d.line([(cx - 35, cy + 70), (cx + 35, cy + 70)], fill=INK, width=6)
    tx(d, (cx, cy + 205), "aankhein band", 40, (255, 255, 255), "ink")
    # phone
    px, py = 760, 1060
    phone(d, px, py, 260, 460, lerp((40, 44, 60), (10, 40, 30), off))
    if t > 1.7:
        s = seg(t, 1.7, 3.2)
        sy = py - 150 + 300 * (0.5 + 0.5 * math.sin(t * 5))
        outline(d, px, py - 10, 80, 110, lerp((60, 60, 70), IRG, ease_out(s)), 5)
        if s < 1: d.line([(px - 100, sy), (px + 100, sy)], fill=IRG, width=5)
        beam(d, px - 140, py - 120, cx + 120, cy - 40, IRG, t, 5)
    if t > 3.3:
        k = back(seg(t, 3.3, 3.9))
        lock(d, px, py + 30, 0.9 * k, 1.0, GREEN)
        tx(d, (px, py + 280), "unlock!", int(60 * k), IRG)
        confetti(d, t - 3.3, 7)

def v_question(img, d, t, dur):
    p = t / dur
    tx(d, (540, 300), "Camera ko roshni chahiye,", 62)
    hl(img, (100, 380, 980, 520), YEL, 230)
    tx(d, (540, 450), "andhere mein kaise?", 86 * min(1, back(t * 3)), RED)
    opts = [("A", "Chhupi torch"), ("B", "Jaadu"), ("C", "???")]
    for i, (L, lab) in enumerate(opts):
        k = back(seg(t, .5 + i * .6, 1.0 + i * .6)); y = 700 + i * 220
        if k <= 0: continue
        hot = (i == 2)
        c = YEL if hot else (255, 255, 255)
        rect_s(d, 130, y - 80 * k, 950, y + 80 * k, INK, 8, 1, c, 400 + i)
        tx(d, (220, y), L, int(70 * k), RED if hot else BLUE)
        tx(d, (600, y), lab, int(62 * k), INK)
        if i < 2 and p > .62 + i * .08: cross_s(d, 880, y, 38, RED, 14, seg(p, .62 + i * .08, .72 + i * .08))
    if p > .8:
        pulse = 0.5 + 0.5 * math.sin(t * 8)
        ell_s(d, 540, 1140, 440 + 8 * pulse, 110 + 6 * pulse, GREEN, 8, 1, None, 410)
    tx(d, (540, 1370), "?", 150 + int(14 * math.sin(t * 6)), BLUE)

def v_infrared(img, d, t, dur):
    p = t / dur
    tx(d, (540, 300), "Infrared = invisible", 80, RED)
    # spectrum
    bx0, bx1, by0, by1 = 90, 990, 470, 560
    cols = [(148, 0, 211), (75, 0, 200), (47, 125, 225), (40, 170, 100), (255, 228, 92), (255, 150, 40), (232, 40, 40)]
    for i, c in enumerate(cols):
        x = bx0 + (bx1 - bx0) * 0.58 * i / len(cols)
        d.rectangle([x, by0, x + (bx1 - bx0) * 0.58 / len(cols) + 2, by1], fill=c)
    ix = bx0 + (bx1 - bx0) * 0.58
    k = seg(p, .2, .45)
    d.rectangle([ix, by0, ix + (bx1 - ix) * k, by1], fill=(70, 20, 20))
    for xx in range(int(ix), int(ix + (bx1 - ix) * k), 22): d.line([(xx, by0), (xx + 30, by1)], fill=(120, 40, 40), width=3)
    rect_s(d, bx0, by0, bx1, by1, INK, 6, 1, None, 420, 1.5)
    tx(d, (bx0 + 260, 610), "dikhne wali roshni", 38, INK, "ink")
    if k > .9: tx(d, (ix + 160, 610), "infrared", 44, RED, "ink")
    # eye
    ell_s(d, 250, 900, 110, 64, INK, 8, 1, (255, 255, 255), 421)
    d.ellipse([220, 872, 280, 928], fill=BLUE, outline=INK, width=5); d.ellipse([240, 892, 260, 910], fill=INK)
    tx(d, (250, 1010), "aankh", 42, BLUE, "ink")
    if p > .4:
        stroke(d, [(370, 900), (540, 900)], RED, 6, seg(p, .4, .55), 1, 422)
        for xx in range(380, 540, 40): d.line([(xx, 890), (xx + 14, 910)], fill=(255, 255, 255), width=1)
        if p > .55: cross_s(d, 470, 900, 36, RED, 14, seg(p, .55, .7))
    # phone sending IR + IR camera view
    phone(d, 860, 920, 190, 330, (40, 44, 60), 423)
    d.ellipse([850, 770, 870, 790], fill=(120, 20, 20))
    if p > .3:
        for i in range(3):
            r = 40 + ((t * 80 + i * 40) % 120)
            d.arc([860 - r, 780 - r, 860 + r, 780 + r], 150, 210, fill=(200, 60, 60), width=4)
    tx(d, (860, 1130), "IR projector", 40, RED, "ink")
    if p > .6:
        k2 = back(seg(p, .6, .78))
        panel(d, 130, 1190, 950, 1450, k2)
        tx(d, (540, 1235), "IR camera ko dikhta hai", int(42 * k2), IRG, "ink")
        outline(d, 540, 1345, 70, 90, IRG, 5)
        for q in range(14):
            a = q * 0.9; d.ellipse([540 + 60 * math.cos(a) * (q % 3) / 2 - 3, 1345 + 85 * math.sin(a) * ((q + 1) % 3) / 2 - 3, 540 + 60 * math.cos(a) * (q % 3) / 2 + 3, 1345 + 85 * math.sin(a) * ((q + 1) % 3) / 2 + 3], fill=IRG)

def v_dots(img, d, t, dur):
    p = t / dur
    tx(d, (540, 300), "Hazaaron dots!", 92, RED)
    panel(d, 80, 440, 1000, 1450)
    cx, cy, rx, ry = 600, 980, 230, 290
    # projector
    d.rounded_rectangle([130, 520, 290, 600], radius=14, fill=(40, 50, 70), outline=IRG, width=5)
    d.ellipse([260, 545, 284, 575], fill=(255, 70, 70))
    tx(d, (210, 640), "IR projector", 38, IRG, "ink")
    keys = sorted(GRID, key=lambda k: (k[0] + k[1] * 0.5))
    n = int(len(keys) * ease_out(seg(p, .1, .7)))
    beam(d, 290, 560, cx - 120, cy - 120, (255, 90, 90), t, 7, .9)
    outline(d, cx, cy, rx, ry, (60, 110, 90), 5)
    for k in keys[:n]:
        x, y = P(GRID[k], cx, cy, rx, ry)
        tw = 0.7 + 0.3 * math.sin(t * 9 + k[0] * 2 + k[1])
        r = 7 * tw
        d.ellipse([x - r, y - r, x + r, y + r], fill=IRG)
    cnt = int(30000 * ease_out(seg(p, .1, .8)))
    tx(d, (300, 1250), format(cnt, ","), 88, IRG)
    tx(d, (300, 1330), "dots / second", 40, (200, 230, 210), "ink")
    tx(d, (800, 1400), "tumhe dikhte nahi", 38, (200, 230, 210), "ink")

def v_shift(img, d, t, dur):
    p = t / dur
    tx(d, (540, 300), "Paas = zyada shift", 84, RED)
    panel(d, 80, 440, 1000, 1450)
    cx, cy, rx, ry = 540, 960, 230, 290
    k = ease_io(seg(p, .15, .6))
    shift = 56 * k
    outline(d, cx, cy, rx, ry, (60, 110, 90), 5)
    for g in GRID.values():
        a = P(g, cx, cy, rx, ry); b = P(g, cx, cy, rx, ry, 0, shift)
        d.ellipse([a[0] - 6, a[1] - 6, a[0] + 6, a[1] + 6], outline=(70, 110, 100), width=2)
        if k > .02: d.line([a, b], fill=(120, 140, 130), width=2)
        c = lerp(IRG, depth_col(g[2]), k)
        r = 5 + 3 * g[2] * k
        d.ellipse([b[0] - r, b[1] - r, b[0] + r, b[1] + r], fill=c)
    # IR camera
    d.rounded_rectangle([800, 500, 940, 580], radius=14, fill=(40, 50, 70), outline=IRG, width=5)
    d.ellipse([850, 520, 890, 560], fill=IRG)
    tx(d, (870, 625), "IR camera", 38, IRG, "ink")
    if p > .5:
        s = back(seg(p, .5, .7)); nx, ny = cx + shift * 1.0, cy + ry * 0.08
        arrow_s(d, 250, 1320, cx - 20, ny + 20, (255, 255, 255), 7, seg(p, .5, .7), 440)
        tx(d, (250, 1360), "naak: bada shift", int(40 * s), RED, "ink")
    if p > .7:
        arrow_s(d, 830, 1320, cx + rx * .8, cy + ry * .45, (255, 255, 255), 7, seg(p, .7, .85), 441)
        tx(d, (830, 1360), "gaal: chhota shift", 40, depth_col(.25), "ink")

def v_mesh(img, d, t, dur):
    p = t / dur
    tx(d, (540, 300), "3D depth map", 96, RED)
    panel(d, 80, 440, 1000, 1450)
    yaw = 0.55 * math.sin(t * 1.6) * ease_out(seg(p, .35, .6))
    mesh(d, 540, 940, 260, 330, yaw, seg(p, .05, .6), 3)
    # colorbar
    for i in range(60):
        d.rectangle([860, 520 + i * 7, 910, 527 + i * 7], fill=depth_col(1 - i / 59))
    tx(d, (885, 490), "paas", 36, (255, 255, 255), "ink"); tx(d, (885, 970), "door", 36, (255, 255, 255), "ink")
    tx(d, (300, 520), "wireframe", 40, IRG, "ink")
    if p > .6: tx(d, (540, 1330), "chehre ka 3D naksha", 54, IRG, "ink")
    if p > .75: tx(d, (540, 1400), "(photo nahi, shape!)", 38, (200, 230, 210), "ink")

def v_match(img, d, t, dur):
    p = t / dur
    tx(d, (540, 300), "Map match karo", 88, RED)
    panel(d, 80, 440, 1000, 1450)
    yaw = 0.2 * math.sin(t * 2)
    mesh(d, 290, 880, 130, 175, yaw, 1.0, 2)
    mesh(d, 790, 880, 130, 175, 0, 1.0, 2)
    tx(d, (290, 650), "abhi ka map", 42, IRG, "ink"); tx(d, (790, 650), "saved map", 42, IRG, "ink")
    sy = 760 + 240 * (0.5 + 0.5 * math.sin(t * 4))
    d.line([(150, sy), (430, sy)], fill=IRG, width=4)
    # chip
    cx, cy = 790, 1130
    d.rectangle([cx - 70, cy - 45, cx + 70, cy + 45], fill=(40, 60, 80), outline=IRG, width=5)
    for i in range(5):
        d.line([(cx - 50 + i * 25, cy - 45), (cx - 50 + i * 25, cy - 65)], fill=IRG, width=4)
        d.line([(cx - 50 + i * 25, cy + 45), (cx - 50 + i * 25, cy + 65)], fill=IRG, width=4)
    tx(d, (cx, cy), "chip", 36, IRG, "ink")
    tx(d, (cx, cy + 105), "secure chip", 36, (200, 230, 210), "ink")
    tx(d, (540, 880), "=", 90, (255, 255, 255))
    # match meter
    v = int(99 * ease_out(seg(p, .35, .85)))
    rect_s(d, 160, 1260, 920, 1330, IRG, 5, 1, None, 450, 1)
    d.rectangle([166, 1266, 166 + 748 * v / 99, 1324], fill=lerp((255, 200, 60), (60, 220, 120), v / 99))
    tx(d, (540, 1395), "match %d%%" % v, 56, IRG)
    if p > .85: check_s(d, 880, 1395, 32, GREEN, 14, seg(p, .85, .95))

def v_photo(img, d, t, dur):
    p = t / dur
    tx(d, (540, 300), "Photo se unlock?", 88, RED)
    panel(d, 80, 440, 1000, 1450)
    # left: photo
    lx, rx_ = 300, 780
    rect_s(d, lx - 170, 640, lx + 170, 1130, (200, 200, 210), 7, 1, (50, 60, 75), 460, 2)
    outline(d, lx, 880, 110, 150, (150, 160, 170), 4)
    tx(d, (lx, 590), "photo / screen", 40, (255, 255, 255), "ink")
    # flat dot grid (no shift) with flat color
    for g in GRID.values():
        x, y = P(g, lx, 880, 110, 150)
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=depth_col(0.02))
    tx(d, (lx, 1190), "depth = 0", 56, (120, 170, 255))
    # right: real
    mesh(d, rx_, 880, 125, 170, 0.25 * math.sin(t * 2), 1.0, 2)
    tx(d, (rx_, 590), "asli chehra", 40, (255, 255, 255), "ink")
    tx(d, (rx_, 1190), "depth hai!", 56, IRG)
    tx(d, (540, 880), "vs", 56, (255, 255, 255))
    if p > .45:
        cross_s(d, lx, 880, 90, RED, 22, seg(p, .45, .6), 461)
        k = back(seg(p, .6, .75))
        tx(d, (lx, 1290), "UNLOCK FAIL", int(54 * k), RED)
    if p > .7:
        check_s(d, rx_, 1290, 45, GREEN, 22, seg(p, .7, .85))
        tx(d, (rx_, 1360), "unlock", 48, IRG)

def v_payoff(img, d, t, dur):
    p = t / dur
    items = [("IR dots", 200), ("IR camera", 540), ("depth map", 880)]
    for i, (lab, x) in enumerate(items):
        k = back(seg(p, .1 + i * .15, .25 + i * .15))
        if k > 0:
            rect_s(d, x - 150 * k, 520 - 80 * k, x + 150 * k, 520 + 80 * k, INK, 7, 1, (255, 255, 255), 470 + i)
            tx(d, (x, 520), lab, int(46 * k), RED if i == 2 else INK)
    for x, s in ((370, "+"), (710, "+")):
        if p > .4: tx(d, (x, 520), s, 80, GRAY)
    hl(img, (130, 700, 950, 880), YEL, 230)
    tx(d, (540, 790), "face unlock", 92, INK)
    k = back(seg(p, .35, .6))
    lock(d, 540, 1150, 1.5 * k, 1.0, GREEN)
    tx(d, (540, 1380), "andhere mein bhi!", 66, GREEN)
    if p > .5: confetti(d, t - .5 * dur)

def v_end(img, d, t, dur):
    tx(d, (540, 330), "Kal ka topic", 90, GRAY, "ink")
    rect_s(d, 130, 440, 950, 1100, INK, 7, 1, (232, 240, 225), 480)
    for (a, b, c, e) in [(130, 600, 950, 600), (130, 800, 950, 800), (330, 440, 330, 1100), (700, 440, 700, 1100)]:
        d.line([(a, b), (c, e)], fill=(255, 255, 255), width=26)
    route = [(200, 1040), (330, 1040), (330, 800), (700, 800), (700, 520), (880, 520)]
    stroke(d, route, BLUE, 9, 1, 1, 481)
    q = (t * 0.22) % 1.0
    segs = list(zip(route, route[1:])); L = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs]
    pos = q * sum(L); rx_, ry_ = route[0]
    for (a, b), l in zip(segs, L):
        if pos <= l: rx_, ry_ = a[0] + (b[0] - a[0]) * pos / l, a[1] + (b[1] - a[1]) * pos / l; break
        pos -= l
    d.ellipse([rx_ - 26, ry_ - 26, rx_ + 26, ry_ + 26], fill=RED, outline=INK, width=6)
    d.pieslice([880 - 30, 460, 880 + 30, 540], 200, 340, fill=GREEN)
    d.ellipse([880 - 22, 465, 880 + 22, 509], fill=GREEN, outline=INK, width=5)
    tx(d, (540, 1190), "Swiggy rider map par kaise chalta hai?", 44, INK)
    bs = 1 + 0.06 * math.sin(t * 8); w2, h2 = 320 * bs, 100 * bs
    d.rounded_rectangle([540 - w2 / 2, 1330 - h2 / 2, 540 + w2 / 2, 1330 + h2 / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1330), "follow", int(62 * bs), (255, 255, 255))

VIS = {"hook": v_hook, "question": v_question, "infrared": v_infrared, "dots": v_dots, "shift": v_shift,
       "mesh": v_mesh, "match": v_match, "photo": v_photo, "payoff": v_payoff, "end": v_end}
