"""Day 1 scene visuals (whiteboard style). Each function draws one scene at time t."""
import math, random
from PIL import Image, ImageDraw
from engine import *

_r = random.Random(11)
BARS = [_r.choice([1, 1, 2, 3, 4]) for _ in range(40)]
TOTAL = sum(BARS)
MODULES = []
for _i, _w in enumerate(BARS):
    MODULES += [1 if _i % 2 == 0 else 0] * _w

def spans(x0, x1):
    u, x, out = (x1 - x0) / TOTAL, x0, []
    for i, w in enumerate(BARS):
        out.append((x, x + w * u, i % 2 == 0)); x += w * u
    return out

def black_at(x, x0, x1):
    for a, b, k in spans(x0, x1):
        if a <= x < b: return k
    return False

def barcode(d, x0, y0, x1, y1, reveal=1.0, digits=True, pad=30, seed=2):
    bot = y1 + pad + (80 if digits else 0)
    d.rounded_rectangle([x0 - pad, y0 - pad, x1 + pad, bot], radius=18, fill=(255, 255, 255))
    rect_s(d, x0 - pad, y0 - pad, x1 + pad, bot, INK, 7, 1, None, seed)
    lim = x0 + (x1 - x0) * reveal
    for a, b, k in spans(x0, x1):
        if k and a < lim: d.rectangle([a, y0, min(b, lim), y1], fill=INK)
    if digits and reveal > 0.95:
        tx(d, ((x0 + x1) / 2, y1 + 52), "8  901234  567890", 46, INK, "mono")

def stick(d, cx, cy, s=1.0, arm=0.0, seed=21):
    hr = 34 * s
    ell_s(d, cx, cy, hr, hr, INK, 6, 1, (255, 255, 255), seed, 1.5)
    d.ellipse([cx - 14 * s, cy - 8 * s, cx - 8 * s, cy - 2 * s], fill=INK)
    d.ellipse([cx + 8 * s, cy - 8 * s, cx + 14 * s, cy - 2 * s], fill=INK)
    stroke(d, [(cx - 12 * s, cy + 16 * s), (cx + 12 * s, cy + 14 * s)], INK, 5, 1, 1, seed + 2)
    bx, by = cx, cy + hr
    for pts in ([(bx, by), (bx, by + 110 * s)], [(bx, by + 110 * s), (bx - 45 * s, by + 210 * s)],
                [(bx, by + 110 * s), (bx + 45 * s, by + 210 * s)], [(bx, by + 30 * s), (bx - 55 * s, by + 90 * s)],
                [(bx, by + 30 * s), (bx + 70 * s, by + (85 - 80 * arm) * s)]):
        stroke(d, pts, INK, 6, 1, 1.5, seed + 3)

def scanner(d, cx, cy, s=1.0, seed=31):
    rect_s(d, cx - 150 * s, cy - 60 * s, cx + 150 * s, cy + 60 * s, INK, 7, 1, (215, 215, 205), seed)
    d.rounded_rectangle([cx - 90 * s, cy + 20 * s, cx + 90 * s, cy + 42 * s], radius=8, fill=RED)

def sensor(d, cx, cy, s=1.0, on=False):
    rect_s(d, cx - 130 * s, cy - 70 * s, cx + 130 * s, cy + 70 * s, INK, 7, 1, (225, 235, 250), 41)
    ell_s(d, cx, cy, 38 * s, 38 * s, INK, 6, 1, YEL if on else (205, 205, 205), 42)
    if on:
        for a in range(8):
            ang = a * math.pi / 4
            stroke(d, [(cx + 52 * s * math.cos(ang), cy + 52 * s * math.sin(ang)),
                       (cx + 70 * s * math.cos(ang), cy + 70 * s * math.sin(ang))], YEL, 6, 1, 1, 43)

def cylinder(d, cx, cy, w, h, seed=51):
    top, bot, fill = cy - h / 2, cy + h / 2, (225, 235, 250)
    d.rectangle([cx - w / 2, top, cx + w / 2, bot], fill=fill)
    d.ellipse([cx - w / 2, bot - 28, cx + w / 2, bot + 28], fill=fill)
    for yy in (top + h / 3, top + 2 * h / 3):
        stroke(d, [(cx - w / 2 + k * w / 20, yy + 26 * math.sin(math.pi * k / 20)) for k in range(21)], INK, 5, 1, 1.2, seed + 3)
    ell_s(d, cx, top, w / 2, 28, INK, 7, 1, (240, 246, 255), seed)
    stroke(d, [(cx - w / 2, top), (cx - w / 2, bot)], INK, 7, 1, 1.5, seed + 1)
    stroke(d, [(cx + w / 2, top), (cx + w / 2, bot)], INK, 7, 1, 1.5, seed + 2)
    stroke(d, [(cx - w / 2 + k * w / 20, bot + 28 * math.sin(math.pi * k / 20)) for k in range(21)], INK, 7, 1, 1.5, seed + 4)

def monitor(d, cx, cy, s=1.0, fill=(255, 255, 255)):
    rect_s(d, cx - 170 * s, cy - 110 * s, cx + 170 * s, cy + 90 * s, INK, 8, 1, fill, 61)
    stroke(d, [(cx, cy + 90 * s), (cx, cy + 140 * s)], INK, 8, 1, 1.5, 62)
    stroke(d, [(cx - 70 * s, cy + 140 * s), (cx + 70 * s, cy + 140 * s)], INK, 8, 1, 1.5, 63)

def house(d, cx, cy, s=1.0, seed=71):
    rect_s(d, cx - 90 * s, cy - 50 * s, cx + 90 * s, cy + 70 * s, INK, 7, 1, (255, 255, 255), seed)
    stroke(d, [(cx - 110 * s, cy - 50 * s), (cx, cy - 120 * s), (cx + 110 * s, cy - 50 * s)], INK, 7, 1, 1.5, seed + 1)
    rect_s(d, cx - 22 * s, cy + 10 * s, cx + 22 * s, cy + 70 * s, INK, 5, 1, YEL, seed + 2)

def dashed(d, x0, y0, x1, y1, t, color=GRAY, w=8):
    L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L
    s = -50 + (t * 140) % 50
    while s < L:
        a, b = max(0, s), min(L, s + 26)
        if b > a: d.line([(x0 + ux * a, y0 + uy * a), (x0 + ux * b, y0 + uy * b)], fill=color, width=w)
        s += 50
    ang = math.atan2(y1 - y0, x1 - x0)
    for da in (2.6, -2.6):
        d.line([(x1, y1), (x1 + 36 * math.cos(ang + da), y1 + 36 * math.sin(ang + da))], fill=color, width=w)

# ------------------------------------------------------------------ scenes
def v_hook(img, d, t, dur):
    sh = random.Random(int(t * 30)).uniform(-4, 4)
    hl(img, (180, 385, 900, 545), YEL, 230 if t > .15 else 0)
    if t > 0.05: tx(d, (540 + sh, 300), "Barcode ke andar", 86)
    tx(d, (540 + sh, 465), "PRICE nahi!", 150 * min(1, back(t * 3)), RED)
    barcode(d, 150, 640, 930, 860, reveal=ease_out(t * 1.5))
    for i, (qx, qy) in enumerate([(85, 600), (995, 640), (80, 930), (990, 900)]):
        if t > 0.5 + 0.15 * i:
            tx(d, (qx, qy + math.sin(t * 3 + i) * 12), "?", 100 * (0.6 + 0.4 * back((t - 0.5 - 0.15 * i) * 3)), BLUE)
    if t > 0.9:
        paste_rot(img, tag("$ ???", 120), (540, 1230), math.sin(t * 7) * 8, back((t - 0.9) * 2.4))
    if t > 1.8: cross_s(d, 540, 1230, 130, RED, 18, seg(t, 1.8, 2.4))

def v_question(img, d, t, dur):
    p = t / dur
    tx(d, (540, 310), "Toh phir price", 90)
    hl(img, (230, 385, 850, 560), YEL, 230)
    tx(d, (540, 470), "KAISE?!", 170 * min(1, back(t * 3)), RED)
    cx, cy, r = 280, 830, 150
    ell_s(d, cx, cy, r, r, INK, 9, 1, (255, 255, 255), 100)
    rect_s(d, cx - 28, cy - r - 44, cx + 28, cy - r - 6, INK, 6, 1, (215, 215, 205), 101)
    for k in range(12):
        a = k * math.pi / 6
        stroke(d, [(cx + (r - 24) * math.cos(a), cy + (r - 24) * math.sin(a)), (cx + (r - 6) * math.cos(a), cy + (r - 6) * math.sin(a))], INK, 5, 1, 1, 102 + k)
    ang = -math.pi / 2 + t * 9
    stroke(d, [(cx, cy), (cx + 110 * math.cos(ang), cy + 110 * math.sin(ang))], RED, 10, 1, 1, 120)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=INK)
    hl(img, (110, 1020, 450, 1110), YEL, 230)
    tx(d, (280, 1065), "0.1 sec", 80)
    if t > 0.5: barcode(d, 590, 640, 990, 770, digits=False, pad=16, seed=9)
    if t > 0.9: paste_rot(img, tag("$ ???", 110), (700, 1200), math.sin(t * 6) * 6, back((t - 0.9) * 2.4))
    for i, (qx, qy) in enumerate([(530, 900), (990, 880), (470, 1160)]):
        if t > 0.4 + 0.2 * i:
            tx(d, (qx, qy + math.sin(t * 3 + i) * 12), "?", 110 * (0.6 + 0.4 * back((t - 0.4 - 0.2 * i) * 3)), BLUE)

def v_number(img, d, t, dur):
    p = t / dur
    hl(img, (560, 280, 940, 385), YEL, 230)
    tx(d, (340, 330), "Bas ek", 100); tx(d, (750, 330), "number", 100, RED)
    barcode(d, 130, 520, 950, 840, reveal=ease_out(p * 2.0), digits=False)
    sp = spans(130, 950)
    bx = (sp[2][0] + sp[2][1]) / 2; gx = (sp[3][0] + sp[3][1]) / 2
    if p > 0.3:
        tx(d, (270, 1010), "kaali patti", 56, INK, "ink"); arrow_s(d, 300, 975, bx, 880, BLUE, 7, seg(p, .3, .42))
    if p > 0.4:
        tx(d, (790, 1010), "safed jagah", 56, INK, "ink"); arrow_s(d, 760, 975, gx + 10, 880, BLUE, 7, seg(p, .4, .52))
    if p > 0.55:
        s = "8 901234 567890"; tx(d, (540, 1140), s[:int(len(s) * seg(p, .55, .75)) + 1], 84, BLUE)
    if p > 0.75:
        tx(d, (170, 1290), "$", 190, INK); cross_s(d, 170, 1290, 85, RED, 14, seg(p, .75, .9))
        tx(d, (500, 1290), "price nahi hai!", 58, RED, "ink")

def v_laser(img, d, t, dur):
    p = t / dur
    scanner(d, 540, 410, 1.1)
    barcode(d, 130, 780, 950, 1060)
    x = 540 + 400 * math.sin(t * 4.2)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(layer).polygon([(540, 470), (x - 12, 750), (x + 12, 750)], fill=(232, 69, 60, 90))
    img.paste(layer.convert("RGB"), (0, 0), layer.split()[3])
    glow(img, x - 6, 750, x + 6, 1190, RED, 10, 220)
    d.rectangle([x - 3, 750, x + 3, 1190], fill=(255, 190, 190))
    arrow_s(d, 520, 1275, 150, 1275, BLUE, 7); arrow_s(d, 560, 1275, 770, 1275, BLUE, 7)
    n = int(100 + 400 * ease_out(p * 1.4))
    rect_s(d, 120, 1320, 760, 1420, INK, 6, 1, (255, 255, 255), 8)
    tx(d, (440, 1370), "ek second mein %d+ baar" % n, 50, RED, "ink")

def v_reflect(img, d, t, dur):
    p = t / dur
    x0, x1, y0, y1 = 90, 990, 640, 880
    lx = x0 + (x1 - x0) * clamp(p * 1.05)
    white = not black_at(lx, x0, x1)
    sensor(d, 540, 455, 1.0, white)
    tx(d, (540, 345), "sensor", 54, INK, "ink")
    barcode(d, x0, y0, x1, y1, digits=False, pad=24)
    glow(img, lx - 5, y0 - 24, lx + 5, y1 + 24, RED, 8, 220)
    d.rectangle([lx - 3, y0 - 24, lx + 3, y1 + 24], fill=(255, 190, 190))
    if white:
        for k in (-1, 0, 1): arrow_s(d, lx, y0 - 30, 540 + k * 40, 535, GREEN, 8, 1, 7 + k)
        tx(d, (540, 985), "light wapas!", 78, GREEN)
    else:
        cross_s(d, lx, y0 - 70, 32, RED, 12, 1); tx(d, (540, 985), "light gayab!", 78, RED)
    base, hi = 1330, 1160
    tx(d, (160, 1100), "signal", 50, INK, "ink")
    pts = []
    for a, b, k in spans(x0, x1):
        if a > lx: break
        yv = base if k else hi; pts += [(a, yv), (min(b, lx), yv)]
    if len(pts) > 1: stroke(d, pts, BLUE, 9, 1, 0.8, 5)
    stroke(d, [(x0, base + 26), (x1, base + 26)], GRAY, 4, 1, 1, 6)
    tx(d, (440, 1410), "high = light, low = andhera", 44, GRAY, "ink")

def v_bits(img, d, t, dur):
    p = t / dur
    hl(img, (610, 285, 830, 365), YEL, 230)
    tx(d, (330, 325), "Stripes", 84); tx(d, (545, 325), "→", 84, BLUE); tx(d, (720, 325), "bits", 90, RED)
    barcode(d, 90, 430, 990, 590, digits=False, pad=20)
    NB = 21; n = int(clamp(p * 1.3) * NB)
    ux = (990 - 90) / len(MODULES)
    rect_s(d, 90, 424, 90 + ux * n + 1, 596, RED, 7, 1, None, 14, 1.2)
    bw, gap, y = 42, 6, 740; sx = 540 - (NB * (bw + gap) - gap) / 2
    for i in range(NB):
        x = sx + i * (bw + gap)
        if i < n:
            b = MODULES[i]
            d.rounded_rectangle([x, y, x + bw, y + 90], radius=8, fill=INK if b else (255, 255, 255), outline=INK, width=4)
            tx(d, (x + bw / 2, y + 45), str(b), 44, (255, 255, 255) if b else INK, "mono")
        else:
            d.rounded_rectangle([x, y, x + bw, y + 90], radius=8, outline=GRAY, width=3)
    if 0 < n < NB:
        mx = 90 + ux * (n - 0.5); arrow_s(d, mx, 604, sx + (n - 1) * (bw + gap) + bw / 2, 730, BLUE, 5, 1, 17)
    if p > 0.72:
        for g, dg in enumerate("890"):
            gx0, gx1 = sx + g * 7 * (bw + gap) + 2, sx + (g * 7 + 7) * (bw + gap) - gap - 2
            k = back(seg(p, .72 + g * .06, .8 + g * .06))
            stroke(d, [(gx0, 850), (gx0, 872), (gx1, 872), (gx1, 850)], INK, 6, k, 1.2, 20 + g)
            if k > .6: tx(d, ((gx0 + gx1) / 2, 950), dg, int(96 * min(1.1, k)), BLUE)
        tx(d, (540, 1050), "7 stripes = 1 digit", 48, GRAY, "ink")
    d.rounded_rectangle([100, 1130, 440, 1220], radius=18, fill=INK); tx(d, (270, 1175), "black = 1", 52, (255, 255, 255))
    d.rounded_rectangle([480, 1130, 820, 1220], radius=18, fill=(255, 255, 255), outline=INK, width=5); tx(d, (650, 1175), "white = 0", 52)
    if p > 0.88: tx(d, (430, 1330), "= 8 901234 567890", 58, GREEN)

def v_flow(img, d, t, dur):
    p = t / dur; cx = 300
    scanner(d, cx, 420, 0.8); tx(d, (500, 420), "scanner", 56, INK, "ink", "lm")
    cylinder(d, cx, 860, 240, 170); tx(d, (500, 1020 - 600), "", 10)
    monitor(d, cx, 1290, 0.8, (255, 255, 255)); tx(d, (500, 1290), "checkout", 56, INK, "ink", "lm")
    dashed(d, cx, 500, cx, 730, t); dashed(d, cx, 990, cx, 1160, t)
    rect_s(d, 560, 650, 1030, 1060, INK, 7, 1, (255, 255, 255), 80)
    tx(d, (795, 700), "store database", 42, INK, "ink")
    rows = [("1234567", "$1.20"), ("8901234", "$2.49"), ("4567890", "$0.99")]
    for i, (c, pr) in enumerate(rows):
        yy = 790 + i * 100
        if i == 1 and p > 0.5: hl(img, (575, yy - 40, 1015, yy + 40), YEL, 230)
        tx(d, (680, yy), c, 40, INK, "mono"); tx(d, (940, yy), pr, 40, INK, "mono")
    if 0.3 < p < 0.62:
        q = ease_io(seg(p, .3, .5)); my = 790 + 100 * q
        ell_s(d, 840, my, 46, 46, BLUE, 8, 1, None, 90); stroke(d, [(872, my + 32), (925, my + 85)], BLUE, 10, 1, 1, 91)
    if p > 0.5: tx(d, (795, 1100), "found it!", 56, GREEN)
    if p < 0.3:
        y = 520 + 220 * ease_io(p / 0.3)
        d.rounded_rectangle([110, y - 32, 490, y + 32], radius=30, fill=YEL, outline=INK, width=5)
        tx(d, (300, y), "8 901234 567890", 34, INK, "mono")
    elif 0.6 < p < 0.88:
        y = 1000 + 160 * ease_io(seg(p, .6, .88))
        d.rounded_rectangle([200, y - 36, 400, y + 36], radius=34, fill=GREEN, outline=INK, width=5)
        tx(d, (300, y), "$2.49", 44, (255, 255, 255))
    if p > 0.88:
        s = back(seg(p, .88, .96)); tx(d, (cx, 1275), "$2.49", int(100 * s), GREEN)

def v_why(img, d, t, dur):
    p = t / dur
    for k, (sx_, sy_, ang) in enumerate([(170, 430, -12), (270, 480, 6), (380, 430, -4)]):
        if p > 0.04 * k: paste_rot(img, tag("$", 56), (sx_, sy_), ang, back(seg(p, 0.04 * k, 0.04 * k + .1)))
    tx(d, (720, 410), "lakhon stickers", 50, INK, "ink"); tx(d, (720, 470), "dobara print?!", 50, INK, "ink")
    if p > 0.22: cross_s(d, 275, 455, 150, RED, 14, seg(p, .22, .36))
    if p > 0.38:
        k = back(seg(p, .38, .48)); cylinder(d, 300, 830, 240 * k, 170 * k)
        tx(d, (620, 790), "$2.49", 84, INK)
        if p > 0.55: stroke(d, [(530, 800), (710, 780)], RED, 10, seg(p, .55, .62), 1.5, 3)
        if p > 0.6: tx(d, (870, 860), "$2.99", 96 * back(seg(p, .6, .7)) if False else 96, GREEN)
    for i, hx in enumerate((150, 400, 650)):
        if p > 0.64:
            arrow_s(d, 340 if i == 0 else 330, 930, hx, 1090, BLUE, 6, seg(p, .64 + i * .03, .76 + i * .03), 30 + i)
            house(d, hx, 1230, 0.75, 70 + i * 5)
        if p > 0.78 + i * .03:
            tx(d, (hx, 1130 - 8 * 0), "$2.99", int(60 * back(seg(p, .78 + i * .03, .86 + i * .03))), GREEN)
    if p > 0.82: tx(d, (650, 960), "1 edit = har store", 52, RED, "ink")

def v_beep(img, d, t, dur):
    p = t / dur
    cx, cy, r = 540, 760, 250
    ell_s(d, cx, cy, r, r, INK, 9, 1, (255, 255, 255), 100)
    rect_s(d, cx - 40, cy - r - 60, cx + 40, cy - r - 8, INK, 7, 1, (215, 215, 205), 101)
    for k in range(12):
        a = k * math.pi / 6
        stroke(d, [(cx + (r - 36) * math.cos(a), cy + (r - 36) * math.sin(a)), (cx + (r - 8) * math.cos(a), cy + (r - 8) * math.sin(a))], INK, 6, 1, 1, 102 + k)
    ang = -math.pi / 2 + 2 * math.pi * ease_out(p / 0.55)
    stroke(d, [(cx, cy), (cx + 190 * math.cos(ang), cy + 190 * math.sin(ang))], RED, 12, 1, 1.2, 120)
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=INK)
    hl(img, (330, 1090, 750, 1230), YEL, 230)
    tx(d, (540, 1160), "0.1 sec", 130)
    if p > 0.55:
        k = seg(p, .55, 1.0)
        for j in range(3):
            rr = r + 40 + (k * 600 - j * 90)
            if rr > r + 20: d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=BLUE, width=max(2, int(8 * (1 - k))))
        tx(d, (540, 370), "BEEP!", int(170 * back(seg(p, .55, .66))), RED)
        check_s(d, 680, 1290, 60, GREEN, 20, seg(p, .6, .75))
        paste_rot(img, tag("$2.49", 70), (330, 1310), -6, back(seg(p, .62, .75)))
        confetti(d, t - 0.55 * dur)
        fl = clamp(1 - (p - 0.55) * 9)
        if fl > 0: img.paste(Image.blend(img, Image.new("RGB", (W, H), YEL), 0.55 * fl))

def v_end(img, d, t, dur):
    p = t / dur
    tx(d, (540, 330), "Kal ka topic", 90, GRAY, "ink")
    rect_s(d, 380, 450, 700, 1030, INK, 9, 1, (255, 255, 255), 130)
    rect_s(d, 480, 468, 600, 486, INK, 4, 1, (60, 60, 60), 131)
    for i in range(5):
        ph = (t * 1.4 + i * 0.55) % 3.0
        al = clamp(1 - abs(ph - 1.2) / 1.2); yy = 900 - i * 100
        xx = 500 if i % 2 else 580
        c = tuple(int(235 - (235 - v) * al) for v in (40, 125, 225))
        d.ellipse([xx - 26, yy - 38, xx + 26, yy + 38], fill=c)
    tx(d, (540, 600), "%s" % format(int(2000 + 5342 * ease_out(p * 1.2)), ","), 78, BLUE)
    tx(d, (540, 690), "steps", 50, INK, "ink")
    tx(d, (480, 1090), "Phone steps kaise ginta hai?", 52, INK)
    bs = 1 + 0.06 * math.sin(t * 8); w2, h2 = 320 * bs, 100 * bs
    d.rounded_rectangle([450 - w2 / 2, 1260 - h2 / 2, 450 + w2 / 2, 1260 + h2 / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (450, 1260), "follow", int(62 * bs), (255, 255, 255))

VIS = {"hook": v_hook, "question": v_question, "number": v_number, "laser": v_laser, "reflect": v_reflect, "bits": v_bits,
       "flow": v_flow, "why": v_why, "beep": v_beep, "end": v_end}
