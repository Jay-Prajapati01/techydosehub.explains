"""Day 4 visuals (whiteboard style): how a fingerprint unlocks the phone.
New technique this episode: ridge pattern that zooms in while "minutiae" points pop up one by one (with counter)
+ a live match-score meter with a threshold line."""
import math, random
from PIL import Image, ImageDraw
from engine import *

# ---------------------------------------------------------------- fingerprint model
def rpt(i, a, cx, cy, step):
    r = i * step
    m = 1 + 0.05 * math.sin(3 * a + i * 0.5) + 0.03 * math.sin(5 * a - i * 0.3)
    return (cx + r * m * math.cos(a), cy + 1.25 * r * m * math.sin(a))

def finger(d, cx, cy, step=20, n=12, prog=1.0, col=INK, w=5, seed=500, skin=False, wob=1.4):
    if skin:
        rx, ry = (n + 1) * step * 1.05, (n + 1) * step * 1.25 * 1.05
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(247, 214, 176), outline=INK, width=6)
    for i in range(1, n + 1):
        k = seg(prog, (i - 1) / n * 0.8, (i - 1) / n * 0.8 + 0.2)
        if k <= 0: continue
        pts = [rpt(i, 2 * math.pi * j / 60 + 0.5, cx, cy, step) for j in range(61)]
        stroke(d, pts, col, w, k, wob, seed + i)

# fixed minutiae spots (ring, angle, kind)
MIN = [(3, 0.4, 0), (4, 2.0, 1), (5, 4.2, 0), (6, 5.6, 1), (7, 1.2, 0), (7, 3.3, 1), (8, 0.0, 1), (8, 4.9, 0),
       (9, 2.6, 0), (10, 5.1, 1), (10, 1.6, 0), (11, 3.9, 1)]

def mpts(cx, cy, step, n=12):
    return [rpt(i, a, cx, cy, step) for i, a, kd in MIN[:n]]

def lock(d, cx, cy, s, opened=0.0, col=GREEN):
    sh = 36 * s
    lift = 26 * s * opened
    d.arc([cx - sh, cy - 52 * s - lift, cx + sh, cy + 20 * s - lift], 180, 360, fill=INK, width=int(11 * s))
    d.line([(cx + sh, cy - 16 * s - lift), (cx + sh, cy - 6 * s)], fill=INK, width=int(11 * s))
    d.rounded_rectangle([cx - 55 * s, cy - 8 * s, cx + 55 * s, cy + 70 * s], radius=int(14 * s), fill=col, outline=INK, width=int(7 * s))
    d.ellipse([cx - 9 * s, cy + 15 * s, cx + 9 * s, cy + 33 * s], fill=INK)

def stamp(label, size, col=RED):
    f = F(size); w = int(f.getlength(label)) + 80; h = int(size * 1.7)
    l = Image.new("RGBA", (w, h), (0, 0, 0, 0)); dd = ImageDraw.Draw(l)
    dd.rounded_rectangle([4, 4, w - 5, h - 5], radius=22, fill=YEL + (255,), outline=col + (255,), width=8)
    dd.text((w / 2, h / 2), label, font=f, fill=col + (255,), anchor="mm")
    return l

def phone(d, cx, cy, w, h, seed=200, screen=(40, 44, 60)):
    rect_s(d, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, INK, 9, 1, (255, 255, 255), seed, 2)
    d.rounded_rectangle([cx - w / 2 + 22, cy - h / 2 + 44, cx + w / 2 - 22, cy + h / 2 - 44], radius=12, fill=screen)

def mini_dots(d, cx, cy, step, n, col, r=9, link=True, seed=0, off=(0, 0), rot=0.0, jit=0.0):
    pts = []
    rnd = random.Random(seed)
    for (x, y) in mpts(cx, cy, step, n):
        x -= cx; y -= cy
        xr = x * math.cos(rot) - y * math.sin(rot); yr = x * math.sin(rot) + y * math.cos(rot)
        pts.append((cx + xr + off[0] + rnd.uniform(-jit, jit), cy + yr + off[1] + rnd.uniform(-jit, jit)))
    if link:
        for i in range(len(pts)):
            for j in (1, 3):
                k = (i + j) % len(pts)
                if i < k or j == 3: d.line([pts[i], pts[k]], fill=col, width=3)
    for x, y in pts: d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=INK, width=3)
    return pts

# ------------------------------------------------------------------ scenes
def v_hook(img, d, t, dur):
    tx(d, (540, 345), "Ungli ki photo?", 92)
    hl(img, (260, 420, 820, 580), YEL, 230)
    tx(d, (540, 500), "KABHI NAHI!", 100 * min(1, back(t * 3)), RED)
    cx, cy = 540, 930
    conv = ease_io(seg(t, 1.6, 3.2))
    col = tuple(int(INK[i] + (215 - INK[i]) * conv) for i in range(3))
    finger(d, cx, cy, 18, 12, 1.0, col, 4, 510, True)
    for i, (x, y) in enumerate(mpts(cx, cy, 18)):
        k = back(seg(t, 2.0 + i * 0.12, 2.4 + i * 0.12))
        if k > 0: d.ellipse([x - 12 * k, y - 12 * k, x + 12 * k, y + 12 * k], fill=RED if MIN[i][2] == 0 else BLUE, outline=INK, width=3)
    cam = seg(t, 0.5, 1.2) * (1 - seg(t, 3.6, 4.2) * 0)
    if cam > 0:
        rect_s(d, 200, 1290, 400, 1410, INK, 7, cam, (255, 255, 255), 520)
        d.ellipse([260, 1310, 340, 1390], outline=INK, width=6)
    if t > 1.2: cross_s(d, 300, 1350, 70, RED, 14, seg(t, 1.2, 1.7))
    tx(d, (300, 1250), "photo", 44, GRAY, "ink")
    if t > 2.8:
        k = back(seg(t, 2.8, 3.4))
        tx(d, (740, 1350), "sirf points!", int(62 * k), GREEN)

def v_question(img, d, t, dur):
    tx(d, (540, 310), "Photo nahi hai,", 90)
    hl(img, (120, 385, 960, 545), YEL, 230)
    tx(d, (540, 465), "toh match kis se?", 88 * min(1, back(t * 3)), RED)
    finger(d, 540, 960, 18, 11, ease_out(seg(t, 0.2, 1.2)), INK, 5, 530)
    for i in range(3):
        q = (t * 0.9 + i / 3) % 1.0
        r = 260 + q * 140
        d.ellipse([540 - r, 960 - r * 1.25, 540 + r, 960 + r * 1.25], outline=BLUE, width=max(1, int(5 * (1 - q))))
    tx(d, (170, 780), "?", 130 + int(14 * math.sin(t * 6)), BLUE)
    tx(d, (910, 1150), "?", 130 + int(14 * math.sin(t * 6 + 2)), RED)
    tx(d, (540, 1390), "phone ke paas kya hai?", 56, INK, "ink")

def v_ridges(img, d, t, dur):
    p = t / dur
    tx(d, (540, 320), "Ungli ki lakeeren", 84, RED)
    finger(d, 360, 960, 19, 12, ease_out(seg(p, 0.0, 0.6)), INK, 5, 540, True)
    if p > .3:
        k = ease_out(seg(p, .3, .5)); R = int(165 * k)
        mx, my = 790, 760
        d.ellipse([mx - R, my - R, mx + R, my + R], fill=(255, 255, 255), outline=INK, width=8)
        if k > .95:
            for j in range(-3, 4):
                pts = [(mx - 120 + q * 20, my + j * 38 + 14 * math.sin(q * 0.8 + j)) for q in range(13)]
                stroke(d, pts, INK, 11, 1, 1, 560 + j)
            tx(d, (mx, my - 190), "ridge", 44, RED, "ink")
        stroke(d, [(470, 880), (mx - 110, my + 110)], BLUE, 5, seg(p, .3, .45), 1, 549)
    if p > .55: tx(d, (835, 1010), "ubhri lakeer = ridge", 32, RED, "ink"); tx(d, (835, 1060), "beech = valley", 32, BLUE, "ink")
    if p > .75:
        k = back(seg(p, .75, .9))
        tx(d, (540, 1390), "har insaan ki alag!", int(64 * k), GREEN)

def v_scan(img, d, t, dur):
    p = t / dur
    tx(d, (540, 320), "Sensor scan", 92, RED)
    # sensor pad
    rect_s(d, 270, 440, 810, 980, INK, 8, 1, (225, 235, 250), 570, 2)
    sc = seg(p, 0.1, 0.75)
    yscan = 460 + 500 * sc
    # fingertip pressed, revealed down to the scan line
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
    finger(ld, 540, 710, 17, 12, 1.0, INK, 5, 580, True)
    mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).rectangle([270, 440, 810, yscan], fill=255)
    img.paste(layer, (0, 0), Image.composite(layer.split()[3], Image.new("L", (W, H), 0), mask))
    if 0 < sc < 1:
        d.line([(262, yscan), (818, yscan)], fill=BLUE, width=8)
        glow(img, 270, yscan - 8, 810, yscan + 8, BLUE, 12, 160)
    tx(d, (540, 1010), "sensor pad", 38, GRAY, "ink")
    # pixel grid image
    gx, gy, cw = 360, 1090, 26
    rows = int(14 * clamp((p - 0.35) / 0.5))
    for r in range(rows):
        for c in range(14):
            v = 0.5 + 0.5 * math.sin(math.hypot((c - 7) * 1.0, (r - 7) * 1.25) * 1.25)
            g = int(235 - 170 * v)
            d.rectangle([gx + c * cw, gy + r * cw * .75, gx + (c + 1) * cw - 2, gy + (r + 1) * cw * .75 - 2], fill=(g, g, g))
    rect_s(d, gx - 6, gy - 6, gx + 14 * cw + 4, gy + 14 * cw * .75 + 4, INK, 6, 1, None, 590, 1.5)
    if p > .85: tx(d, (540, 1420), "tasveer = pixels ka grid", 48, INK, "ink")

def v_minutiae(img, d, t, dur):
    p = t / dur
    tx(d, (540, 315), "Minutiae points", 86, RED)
    # NEW: the ridge pattern zooms in while points pop up one by one
    zoom = 14 + 12 * ease_io(seg(p, 0.0, 0.55))
    cx, cy = 540, 930
    finger(d, cx, cy, zoom, 12, 1.0, (120, 118, 110), 5, 600)
    n = 0
    for i, (x, y) in enumerate(mpts(cx, cy, zoom)):
        t0 = 0.12 + i * 0.058
        k = back(seg(p, t0, t0 + 0.05))
        if k <= 0: continue
        n += 1
        c = RED if MIN[i][2] == 0 else BLUE
        R = 20 * k
        d.ellipse([x - R, y - R, x + R, y + R], fill=c + (0,) if False else c, outline=INK, width=4)
        ring = 1 - seg(p, t0, t0 + 0.12)
        if ring > 0: d.ellipse([x - 20 - 40 * (1 - ring), y - 20 - 40 * (1 - ring), x + 20 + 40 * (1 - ring), y + 20 + 40 * (1 - ring)], outline=c, width=4)
    rect_s(d, 340, 1390, 740, 1480, INK, 7, 1, (255, 255, 255), 610)
    tx(d, (540, 1435), "points: %d" % n, 56, INK, "mono")
    d.ellipse([110, 1330, 140, 1360], fill=RED, outline=INK, width=3); tx(d, (170, 1345), "lakeer ruki", 34, RED, "ink", "lm")
    d.ellipse([650, 1330, 680, 1360], fill=BLUE, outline=INK, width=3); tx(d, (700, 1345), "do hui", 34, BLUE, "ink", "lm")

def v_template(img, d, t, dur):
    p = t / dur
    tx(d, (540, 315), "Photo nahi, naksha", 84)
    fade = ease_io(seg(p, 0.05, 0.35))
    col = tuple(int(INK[i] + (232 - INK[i]) * fade) for i in range(3))
    mv = ease_io(seg(p, 0.5, 0.8))
    sx, sy = 540, 820 + 160 * mv
    sc = 1 - 0.45 * mv
    if fade < 0.98: finger(d, 540, 820, 21, 12, 1.0, col, 4, 620)
    pts = [(540 + (x - 540) * sc, sy + (y - 820) * sc) for x, y in mpts(540, 820, 21)]
    lk = seg(p, 0.3, 0.55)
    if lk > 0:
        for i in range(len(pts)):
            for j in (1, 3):
                k2 = (i + j) % len(pts)
                if lk > 0: d.line([pts[i], (pts[i][0] + (pts[k2][0] - pts[i][0]) * lk, pts[i][1] + (pts[k2][1] - pts[i][1]) * lk)], fill=GREEN, width=3)
    for i, (x, y) in enumerate(pts):
        r = 11 * sc + 4
        d.ellipse([x - r, y - r, x + r, y + r], fill=RED if MIN[i][2] == 0 else BLUE, outline=INK, width=3)
    # secure chip
    rect_s(d, 270, 1190, 810, 1400, INK, 8, 1, (225, 240, 230), 630, 2)
    for i in range(6):
        d.line([(320 + i * 88, 1170), (320 + i * 88, 1190)], fill=INK, width=7); d.line([(320 + i * 88, 1400), (320 + i * 88, 1420)], fill=INK, width=7)
    tx(d, (540, 1373), "secure chip", 30, GREEN, "ink")
    if p > .8:
        lock(d, 540, 1270, 0.7, 0, GREEN)

def v_match(img, d, t, dur):
    p = t / dur
    tx(d, (540, 315), "Match score", 92, RED)
    rect_s(d, 80, 470, 500, 880, INK, 7, 1, (255, 255, 255), 640)
    rect_s(d, 580, 470, 1000, 880, INK, 7, 1, (255, 255, 255), 641)
    tx(d, (290, 440), "saved", 40, GRAY, "ink"); tx(d, (790, 440), "naya scan", 40, BLUE, "ink")
    a = mini_dots(d, 290, 690, 15, 12, (160, 200, 255), 8, True, 1)
    sh = (1 - ease_out(seg(p, 0.0, 0.3)))
    b = mini_dots(d, 790, 690, 15, 12, (255, 190, 170), 8, True, 2, (22 * sh, -18 * sh), 0.25 * sh, 3)
    ln = seg(p, 0.3, 0.6)
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(a, b)):
        if i / 12 < ln: d.line([(x0 + 10, y0), (x1 - 10, y1)], fill=GREEN, width=3)
    # meter
    score = 94 * ease_out(seg(p, 0.35, 0.75))
    tx(d, (540, 985), "score: %d%%" % score, 70, GREEN if score >= 80 else INK, "mono")
    rect_s(d, 140, 1060, 940, 1150, INK, 8, 1, (255, 255, 255), 650)
    fillc = GREEN if score >= 80 else YEL
    d.rectangle([148, 1068, 148 + 784 * score / 100, 1142], fill=fillc)
    tx_x = 148 + 784 * 0.80
    d.line([(tx_x, 1030), (tx_x, 1180)], fill=RED, width=7)
    tx(d, (tx_x, 1215), "kaafi = 80%", 36, RED, "ink")
    if p > .72:
        k = back(seg(p, .72, .9))
        l = stamp("UNLOCK!", 80, GREEN); paste_rot(img, l, (540, 1370), -5, k)
        lock(d, 880, 1370, 0.7, k, GREEN)

def v_why(img, d, t, dur):
    p = t / dur
    tx(d, (540, 315), "Photo se kyun nahi?", 82)
    d.line([(540, 450), (540, 1330)], fill=GRAY, width=5)
    # left: photo
    sh = 10 * math.sin(t * 22) * (1 if 0.25 < p < 0.5 else 0)
    rect_s(d, 110 + sh, 520, 430 + sh, 920, INK, 7, 1, (255, 255, 255), 660)
    finger(d, 270 + sh, 720, 12, 11, 1.0, (130, 128, 120), 3, 665)
    tx(d, (270, 980), "flat photo", 46, GRAY, "ink")
    if p > .35: cross_s(d, 270, 1090, 55, RED, 16, seg(p, .35, .5))
    if p > .5: tx(d, (270, 1210), "koi depth nahi", 38, RED, "ink"); tx(d, (270, 1260), "access denied", 38, RED, "ink")
    # right: real finger
    finger(d, 810, 720, 14, 11, 1.0, INK, 4, 680, True)
    pulse = 0.5 + 0.5 * math.sin(t * 5)
    d.ellipse([810 - 18 - 10 * pulse, 760 - 18 - 10 * pulse, 810 + 18 + 10 * pulse, 760 + 18 + 10 * pulse], outline=RED, width=4)
    tx(d, (810, 980), "asli ungli", 46, GREEN, "ink")
    if p > .6: check_s(d, 810, 1090, 55, GREEN, 16, seg(p, .6, .75))
    if p > .75: tx(d, (810, 1210), "andar ka safe", 38, GREEN, "ink"); tx(d, (810, 1260), "naksha hi khulta", 38, GREEN, "ink")
    if p > .82: tx(d, (540, 1420), "photo store hi nahi, toh leak kya!", 44, BLUE, "ink")

def v_payoff(img, d, t, dur):
    p = t / dur
    items = [("ridges", 200), ("points", 540), ("score", 880)]
    for i, (lab, x) in enumerate(items):
        k = back(seg(p, .08 + i * .13, .22 + i * .13))
        if k <= 0: continue
        rect_s(d, x - 135 * k, 480 - 110 * k, x + 135 * k, 480 + 110 * k, INK, 7, 1, (255, 255, 255), 700 + i)
        tx(d, (x, 540), lab, int(42 * k), RED if i == 2 else INK, "ink")
        if i == 0: finger(d, x, 455, 5, 7, 1.0, INK, 3, 710)
        if i == 1:
            for (px, py) in mpts(x, 455, 5, 8): d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=BLUE)
        if i == 2: tx(d, (x, 450), "94%", int(60 * k), GREEN, "mono")
    for x, s in ((370, ">"), (710, ">")):
        if p > .4: tx(d, (x, 480), s, 80, GRAY)
    k = ease_out(seg(p, .45, .75))
    phone(d, 540, 1010, 340, 560, 720, (40 + int(200 * k), 44 + int(190 * k), 60 + int(130 * k)))
    lock(d, 540, 1010, 1.2, k, GREEN)
    if p > .6:
        l = stamp("blink!", 70, GREEN); paste_rot(img, l, (540, 1400), -4, back(seg(p, .6, .75)))
        confetti(d, t - .6 * dur)

def v_end(img, d, t, dur):
    tx(d, (540, 330), "Kal ka topic", 90, GRAY, "ink")
    d.rectangle([0, 430, 1080, 1300], fill=(30, 34, 58))
    rnd = random.Random(4)
    for i in range(24):
        x, y = rnd.randint(40, 1040), rnd.randint(450, 700)
        r = 3 + 2 * (0.5 + 0.5 * math.sin(t * 4 + i))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 200))
    d.ellipse([820, 470, 900, 550], fill=(250, 245, 215)); d.ellipse([845, 460, 925, 540], fill=(30, 34, 58))
    phone(d, 540, 880, 360, 560, 730, (20, 22, 36))
    cx, cy = 540, 870
    ell_s(d, cx, cy, 90, 115, (210, 215, 255), 6, 1, None, 735, 1.2)
    for ex in (-35, 35): d.ellipse([cx + ex - 9, cy - 28, cx + ex + 9, cy - 10], fill=(210, 215, 255))
    d.arc([cx - 35, cy + 20, cx + 35, cy + 65], 20, 160, fill=(210, 215, 255), width=6)
    rnd = random.Random(int(t * 6))
    for i in range(30):
        a = rnd.random() * 6.28; r = rnd.random()
        x, y = cx + 85 * r * math.cos(a), cy + 108 * r * math.sin(a)
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=RED)
    tx(d, (540, 1235), "Andhere mein face unlock?", 50, (255, 255, 255), "ink")
    bs = 1 + 0.06 * math.sin(t * 8); w2, h2 = 320 * bs, 100 * bs
    d.rounded_rectangle([540 - w2 / 2, 1400 - h2 / 2, 540 + w2 / 2, 1400 + h2 / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1400), "follow", int(62 * bs), (255, 255, 255))

VIS = {"hook": v_hook, "question": v_question, "ridges": v_ridges, "scan": v_scan, "minutiae": v_minutiae,
       "template": v_template, "match": v_match, "why": v_why, "payoff": v_payoff, "end": v_end}
