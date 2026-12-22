"""Day 2 scene visuals (whiteboard style): how a phone counts steps."""
import math, random
from PIL import Image, ImageDraw
from engine import *

CAD = 2.0  # steps per second shown on screen

def stamp(label, size):
    f = F(size); w = int(f.getlength(label)) + 80; h = int(size * 1.7)
    l = Image.new("RGBA", (w, h), (0, 0, 0, 0)); dd = ImageDraw.Draw(l)
    dd.rounded_rectangle([4, 4, w - 5, h - 5], radius=22, fill=YEL + (255,), outline=RED + (255,), width=8)
    dd.text((w / 2, h / 2), label, font=f, fill=RED + (255,), anchor="mm")
    return l

def phone(d, cx, cy, w, h, screen=(240, 244, 250), seed=200):
    rect_s(d, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, INK, 9, 1, (255, 255, 255), seed, 2)
    d.rounded_rectangle([cx - w / 2 + 22, cy - h / 2 + 44, cx + w / 2 - 22, cy + h / 2 - 44], radius=12, fill=screen)
    d.rounded_rectangle([cx - 30, cy - h / 2 + 16, cx + 30, cy - h / 2 + 28], radius=6, fill=INK)

def walker(d, cx, cy, s, t, speed=CAD, seed=60):
    """cy = ground level. One step = half a swing cycle."""
    ph = t * speed * math.pi
    a = math.sin(ph) * 0.65
    bob = -abs(math.sin(ph)) * 16 * s
    hipy = cy - 118 * s + bob
    hx, hy = cx, hipy - 120 * s
    ell_s(d, hx, hy, 30 * s, 30 * s, INK, 7, 1, (255, 255, 255), seed, 1.2)
    d.ellipse([hx + 8 * s, hy - 6 * s, hx + 15 * s, hy + 1 * s], fill=INK)
    sh = hipy - 90 * s
    stroke(d, [(cx, hy + 30 * s), (cx, hipy)], INK, int(8 * s), 1, 1.2, seed + 1)
    for sg in (1, -1):
        ang = a * sg
        foot = (cx + 112 * s * math.sin(ang), hipy + 112 * s * math.cos(ang))
        stroke(d, [(cx, hipy), foot], INK, int(8 * s), 1, 1.2, seed + 2 + sg)
        hand = (cx - 80 * s * math.sin(ang), sh + 80 * s * math.cos(ang))
        stroke(d, [(cx, sh), hand], INK, int(7 * s), 1, 1.2, seed + 5 + sg)
    stroke(d, [(cx - 170 * s, cy + 4), (cx + 170 * s, cy + 4)], GRAY, 5, 1, 1, seed + 9)

def wv(u):
    return abs(math.sin(math.pi * u)) ** 5 * 0.9 + 0.05 * math.sin(u * 17) + 0.04 * math.sin(u * 31)

def shake(u):
    return 0.55 * abs(math.sin(u * 7.3)) * abs(math.sin(u * 2.9 + 1)) + 0.35 * abs(math.sin(u * 19.1)) + 0.1 * abs(math.sin(u * 41))

def scope(d, x0, y0, x1, y1, cur, t, cad, pps, fn, color, thr=None, seed=5):
    rect_s(d, x0, y0, x1, y1, INK, 7, 1, (255, 255, 255), seed, 1.5)
    base, amp = y1 - 26, (y1 - y0) - 70
    pts = [(x, base - amp * max(0, fn((x - cur) / pps + t * cad))) for x in range(x0 + 12, int(cur), 6)]
    if len(pts) > 1: stroke(d, pts, color, 8, 1, 0.8, seed + 1)
    if thr is not None:
        yy = base - amp * thr
        for xx in range(x0 + 14, x1 - 14, 36): d.line([(xx, yy), (xx + 18, yy)], fill=RED, width=5)
    d.line([(cur, y0 + 8), (cur, y1 - 8)], fill=BLUE, width=5)
    return base, amp

# ------------------------------------------------------------------ scenes
def v_hook(img, d, t, dur):
    tx(d, (540, 305), "Phone hilao,", 90)
    hl(img, (110, 385, 970, 545), YEL, 230)
    tx(d, (540, 465), "steps badhte hain?", 80 * min(1, back(t * 3)), RED)
    cx, cy = 540, 960
    sh = 26 * math.sin(t * 22) if t < 2.6 else 0
    phone(d, cx + sh, cy, 300, 520, (240, 244, 250), 210)
    for k in range(3):
        q = (t * 2.2 + k / 3) % 1.0
        if t < 2.6: tx(d, (cx + 230 + 60 * math.sin(k * 2.1), cy - 100 - q * 300), "+1", 80 * (1 - q * .4), GREEN)
    n = int(1203 + min(t, 2.6) * 40)
    rect_s(d, 300, 1330, 780, 1430, INK, 6, 1, (255, 255, 255), 217)
    tx(d, (540, 1380), "%s steps" % format(n, ","), 52, BLUE)
    if t > 2.6:
        cross_s(d, 540, 960, 300, RED, 18, seg(t, 2.7, 3.1))
        paste_rot(img, stamp("CHEAT PAKDA!", 84), (540, 960), -12, back((t - 2.9) * 3))

def v_question(img, d, t, dur):
    tx(d, (540, 310), "Asli chalna", 96, GREEN)
    tx(d, (540, 430), "vs", 60, GRAY, "ink")
    tx(d, (540, 540), "nakli hilna", 96, RED)
    walker(d, 270, 1250, 1.15, t)
    tx(d, (270, 760), "asli", 56, GREEN, "ink")
    ph = 24 * math.sin(t * 20)
    phone(d, 790 + ph, 1020, 220, 380, (240, 244, 250), 220)
    tx(d, (790, 760), "nakli", 56, RED, "ink")
    tx(d, (540, 1000), "?", 190 + int(14 * math.sin(t * 6)), BLUE)
    arrow_s(d, 470, 1010, 600, 1010, BLUE, 8, seg(t, .4, .9))

def v_accel(img, d, t, dur):
    p = t / dur
    sh = 14 * math.sin(t * 9)
    tx(d, (540, 320), "Accelerometer", 96, RED)
    cx, cy = 540 + sh, 880
    phone(d, cx, cy, 380, 660, (240, 244, 250), 230)
    k = back(seg(p, .2, .4))
    if k > 0:
        rect_s(d, cx - 70 * k, cy - 50 * k, cx + 70 * k, cy + 50 * k, INK, 7, 1, YEL, 231)
        tx(d, (cx, cy), "sensor", int(44 * k), INK, "ink")
    if p > .35:
        arrow_s(d, cx + 200, cy - 120, cx + 330, cy - 120, RED, 8, seg(p, .35, .5)); tx(d, (cx + 370, cy - 120), "x", 56, RED)
        arrow_s(d, cx + 200, cy - 120, cx + 200, cy - 270, GREEN, 8, seg(p, .45, .6)); tx(d, (cx + 200, cy - 300), "y", 56, GREEN)
        arrow_s(d, cx + 200, cy - 120, cx + 130, cy - 40, BLUE, 8, seg(p, .55, .7)); tx(d, (cx + 105, cy - 15), "z", 56, BLUE)
    if p > .7: tx(d, (540, 1290), "3 direction mein naapta hai", 54, INK, "ink")

def v_mems(img, d, t, dur):
    p = t / dur
    tx(d, (540, 320), "Sensor ke andar", 84)
    ph = t * 3.2
    off = 80 * math.sin(ph)                  # casing moves with the phone
    mass_off = 80 * math.sin(ph) * 0.25 - 26 * math.cos(ph) * 0.4   # weight lags behind
    L, R, T, B = 150 + off, 930 + off, 520, 1100
    rect_s(d, L, T, R, B, INK, 9, 1, (250, 250, 250), 240, 2)
    d.rectangle([L + 2, T + 2, L + 44, B - 2], fill=(215, 215, 205)); d.rectangle([R - 44, T + 2, R - 2, B - 2], fill=(215, 215, 205))
    mx = 540 + mass_off
    rect_s(d, mx - 110, 700, mx + 110, 920, INK, 8, 1, YEL, 241, 2)
    tx(d, (mx, 810), "weight", 44, INK, "ink")
    def spring(xa, xb, y):
        n = 9; pts = [(xa, y)]
        for i in range(n): pts.append((xa + (xb - xa) * (i + .5) / n, y + (28 if i % 2 else -28)))
        pts.append((xb, y)); stroke(d, pts, INK, 7, 1, 1.2, 242)
    spring(L + 44, mx - 110, 810); spring(mx + 110, R - 44, 810)
    gap = (mx - 110) - (L + 44)
    d.line([(L + 44, 985), (mx - 110, 985)], fill=BLUE, width=10)
    tx(d, (540, 1050), "gap badla = signal", 46, BLUE, "ink")
    if p > .3:
        arrow_s(d, 540, 460, 540 + off * 1.1 + 40 * (1 if off >= 0 else -1), 460, RED, 8, 1, 243)
        tx(d, (540, 420), "phone hila", 46, RED, "ink")
    tx(d, (540, 1210), "weight peeche reh jaata hai", 50, INK, "ink")

def v_walk(img, d, t, dur):
    tx(d, (540, 310), "Chalna = lahar", 92, RED)
    walker(d, 250, 1150, 1.25, t)
    base, amp = scope(d, 470, 540, 1030, 980, 1000, t, CAD, 180, wv, BLUE, seed=250)
    tx(d, (750, 600), "sensor signal", 40, GRAY, "ink")
    ph = (t * CAD) % 1.0
    if 0.35 < ph < 0.65: tx(d, (250, 760), "dhap!", 70, RED)
    tx(d, (540, 1300), "har kadam = ek uchhaal", 56, INK, "ink")

def v_peaks(img, d, t, dur):
    p = t / dur
    tx(d, (540, 310), "Choti = step", 96, RED)
    cur, pps = 940, 190
    base, amp = scope(d, 90, 440, 990, 860, cur, t + 0.9, CAD, pps, wv, BLUE, thr=0.55, seed=260)
    tt = t + 0.9
    for k in range(0, int(tt * CAD) + 4):
        x = cur + (k + 0.5 - tt * CAD) * pps
        if 100 < x < cur and k + 0.5 <= tt * CAD:
            yy = base - amp * (wv(k + 0.5))
            ell_s(d, x, yy - 6, 30, 30, RED, 7, 1, None, 270 + k, 1.2)
            tx(d, (x, yy - 66), str(k + 1), 44, RED)
    n = int(tt * CAD)
    hl(img, (300, 960, 780, 1160), YEL, 230)
    tx(d, (540, 1060), "%d step" % n if n == 1 else "%d steps" % n, 120, INK)
    tx(d, (540, 1250), "threshold ke upar = step", 48, RED, "ink")

def v_filter(img, d, t, dur):
    p = t / dur
    tx(d, (540, 310), "Sahi vs bekaar", 88)
    scope(d, 90, 420, 990, 760, 960, t, CAD, 190, wv, GREEN, seed=280)
    tx(d, (200, 470), "chalna", 44, GREEN, "ink")
    if p > .25: check_s(d, 880, 500, 44, GREEN, 16, seg(p, .25, .4)); tx(d, (800, 800), "taal (rhythm) sahi", 40, GREEN, "ink")
    scope(d, 90, 860, 990, 1200, 960, t * 1.7, CAD, 150, shake, RED, seed=290)
    tx(d, (230, 910), "phone hilana", 44, RED, "ink")
    if p > .5: cross_s(d, 880, 960, 44, RED, 16, seg(p, .5, .65)); tx(d, (800, 1240), "random jhatke: ginti nahi", 40, RED, "ink")
    tx(d, (540, 1330), "algorithm = filter", 56, INK, "ink")

def v_chip(img, d, t, dur):
    p = t / dur
    tx(d, (540, 310), "Screen band, ginti chalu", 70)
    cx, cy = 540, 840
    phone(d, cx, cy, 380, 660, (18, 20, 28), 300)
    tx(d, (cx, cy - 190), "z z z", 54, (140, 150, 180), "ink")
    k = back(seg(p, .15, .35))
    glow(img, cx - 70, cy + 20, cx + 70, cy + 100, (120, 200, 255), 14, 180 if int(t * 3) % 2 == 0 else 120)
    rect_s(d, cx - 80 * k, cy + 10 * k, cx + 80 * k, cy + 110 * k, (255, 255, 255), 6, 1, (30, 60, 110), 301)
    tx(d, (cx, cy + 60), "%s" % format(int(4210 + t * 2.0 * 3), ","), int(46 * k), (255, 255, 255))
    if p > .3:
        arrow_s(d, 880, 700, cx + 90, cy + 60, BLUE, 8, seg(p, .3, .5)); tx(d, (880, 650), "chhota chip", 44, BLUE, "ink")
    if p > .55:
        rect_s(d, 340, 1250, 740, 1330, INK, 7, 1, (255, 255, 255), 302)
        d.rectangle([346, 1256, 346 + 380 * 0.93, 1324], fill=GREEN); d.rectangle([740, 1273, 760, 1307], fill=INK)
        tx(d, (540, 1210), "battery: bahut kam kharch", 44, GREEN, "ink")

def v_payoff(img, d, t, dur):
    p = t / dur
    n = int(1000 + 6342 * ease_out(p * 1.3))
    hl(img, (200, 520, 880, 760), YEL, 230)
    tx(d, (540, 640), format(n, ","), 190, BLUE)
    tx(d, (540, 790), "steps", 70, INK, "ink")
    items = [("sensor", 200), ("lahar", 540), ("ginti", 880)]
    for i, (lab, x) in enumerate(items):
        k = back(seg(p, .15 + i * .15, .3 + i * .15))
        if k > 0:
            rect_s(d, x - 110 * k, 980 - 80 * k, x + 110 * k, 980 + 80 * k, INK, 7, 1, (255, 255, 255), 310 + i)
            tx(d, (x, 980), lab, int(52 * k), RED if i == 2 else INK)
    for x in (370, 710):
        if p > .35: tx(d, (x, 980), "+" if x < 500 else "=", 80, GRAY)
    for i in range(6):
        ph = (t * 1.5 + i * .5) % 3.0; al = clamp(1 - abs(ph - 1.2) / 1.2)
        c = tuple(int(235 - (235 - v) * al) for v in (40, 125, 225)); xx, yy = 200 + i * 130, 1200 + (30 if i % 2 else -30)
        d.ellipse([xx - 26, yy - 38, xx + 26, yy + 38], fill=c)
    if p > .5: confetti(d, t - .5 * dur)

def v_end(img, d, t, dur):
    tx(d, (540, 330), "Kal ka topic", 90, GRAY, "ink")
    phone(d, 540, 780, 340, 580, (200, 228, 255), 320)
    sx, sy = 540, 780
    d.ellipse([sx - 70, sy - 70, sx + 70, sy + 70], fill=YEL, outline=INK, width=7)
    for k in range(12):
        a = k * math.pi / 6 + t * 1.5
        stroke(d, [(sx + 95 * math.cos(a), sy + 95 * math.sin(a)), (sx + 135 * math.cos(a), sy + 135 * math.sin(a))], YEL, 10, 1, 1.5, 330 + k)
    tx(d, (540, 1110), "Phone ko dhoop kaise pata?", 52, INK)
    bs = 1 + 0.06 * math.sin(t * 8); w2, h2 = 320 * bs, 100 * bs
    d.rounded_rectangle([540 - w2 / 2, 1260 - h2 / 2, 540 + w2 / 2, 1260 + h2 / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1260), "follow", int(62 * bs), (255, 255, 255))

VIS = {"hook": v_hook, "question": v_question, "accel": v_accel, "mems": v_mems, "walk": v_walk,
       "peaks": v_peaks, "filter": v_filter, "chip": v_chip, "payoff": v_payoff, "end": v_end}
