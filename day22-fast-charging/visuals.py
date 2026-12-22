"""Day 22 visuals: how fast charging does not cook the battery.
New technique: liquid-tank battery. Charge is a sloshing liquid, power is the thickness of the
pipe feeding it (a valve narrows it), and a live thermometer sits beside it."""
import math
from PIL import Image, ImageDraw
from engine import *

WHITE = (255, 255, 255)
ORANGE = (240, 150, 40)
SKY = (205, 232, 255)
DARK = (55, 58, 70)


def title(d, s, size=74, col=INK, y=348):
    while F(size).getlength(s) > 810: size -= 3
    tx(d, (540, y), s, size, col)


def pill(d, cx, cy, s, size=46, col=INK, fill=WHITE, k=1.0, seed=33):
    if k <= .05: return
    size = size * k
    w = F(size).getlength(s) / 2 + 30
    rect_s(d, cx - w, cy - size * .85, cx + w, cy + size * .85, INK, 5, 1, fill, seed, 1.5)
    tx(d, (cx, cy), s, size, col)


def follow(d, t, y=1400):
    bs = 1 + .06 * math.sin(t * 8); w, h = 320 * bs, 100 * bs
    d.rounded_rectangle([540 - w / 2, y - h / 2, 540 + w / 2, y + h / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, y), "follow", int(62 * bs), WHITE)


def bolt(d, x, y, s, fill=YEL):
    d.polygon([(x + 10 * s, y - 60 * s), (x - 34 * s, y + 8 * s), (x - 4 * s, y + 6 * s), (x - 14 * s, y + 60 * s),
               (x + 34 * s, y - 12 * s), (x + 4 * s, y - 10 * s)], fill=fill, outline=INK)


def liquid_col(level): return RED if level < .15 else GREEN


def tank(d, t, cx, cy, w, h, level, pct=True, col=None):
    """Battery-shaped tank; liquid surface sloshes."""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    d.rounded_rectangle([cx - w * .18, y0 - 36, cx + w * .18, y0 + 5], radius=10, fill=DARK, outline=INK, width=5)
    d.rounded_rectangle([x0, y0, x1, y1], radius=30, fill=WHITE)
    lv = y1 - 14 - (h - 28) * clamp(level, .03, 1)
    pts = [(x0 + 14 + (w - 28) * i / 24, lv + 9 * math.sin(t * 6 + i * .55)) for i in range(25)]
    d.polygon(pts + [(x1 - 14, y1 - 12), (x0 + 14, y1 - 12)], fill=col or liquid_col(level))
    for i in range(6):
        f = (t * .6 + i * .171) % 1
        by = y1 - 30 - f * max(0, y1 - 30 - lv)
        bx = x0 + 40 + (w - 80) * ((i * .37) % 1)
        if by > lv + 20: d.ellipse([bx - 9, by - 9, bx + 9, by + 9], outline=WHITE, width=4)
    stroke(d, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0 - 1)], INK, 10, 1, 1.6, 5)
    if pct: tx(d, (cx, cy), "%d%%" % round(level * 100), int(min(96, w * .3)), INK, "mono")


def pipe(d, t, pts, thick, speed=1.0, col=ORANGE):
    """Power pipe: thickness = power, drops move along it."""
    d.line(pts, fill=INK, width=int(thick) + 14, joint="curve")
    d.line(pts, fill=(255, 236, 190), width=int(thick), joint="curve")
    dp = dense(pts, 8); n = max(2, int(thick / 12) + 1)
    r = max(6, thick * .28)
    for i in range(n * 2):
        x, y = dp[int(((t * .6 * speed + i / (n * 2)) % 1) * (len(dp) - 1))]
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)


def thermo(d, t, x, y0, y1, heat, label=True):
    col = RED if heat > .65 else ORANGE if heat > .4 else GREEN
    d.rounded_rectangle([x - 30, y0, x + 30, y1], radius=30, fill=WHITE, outline=INK, width=6)
    top = y1 - 30 - (y1 - y0 - 60) * heat
    d.rectangle([x - 13, top, x + 13, y1], fill=col)
    d.ellipse([x - 52, y1 - 30, x + 52, y1 + 74], fill=col, outline=INK, width=6)
    for i in range(5):
        yy = y0 + 45 + i * (y1 - y0 - 110) / 4
        d.line([x + 32, yy, x + 55, yy], fill=INK, width=5)
    if label: tx(d, (x, y1 + 112), "temp", 44, col, "ink")


def phone(d, cx, cy, w, h, fill=SKY):
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=40, fill=DARK, outline=INK, width=6)
    d.rounded_rectangle([cx - w / 2 + 16, cy - h / 2 + 40, cx + w / 2 - 16, cy + h / 2 - 40], radius=14, fill=fill)
    d.rounded_rectangle([cx - 36, cy - h / 2 + 14, cx + 36, cy - h / 2 + 26], radius=6, fill=GRAY)


def charger(d, cx, cy):
    for px in (cx - 34, cx + 34):
        d.rectangle([px - 10, cy - 150, px + 10, cy - 90], fill=GRAY, outline=INK, width=4)
    rect_s(d, cx - 110, cy - 100, cx + 110, cy + 100, INK, 8, 1, WHITE, 61, 1.5)
    bolt(d, cx, cy, 1.0)


def v_hook(img, d, t, dur):
    p = t / dur
    title(d, "Sirf 5 minute bache!", 76, RED)
    secs = max(0, 300 - int(t * 23))
    cx, cy = 310, 720
    d.rounded_rectangle([cx - 30, cy - 265, cx + 30, cy - 210], radius=8, fill=YEL, outline=INK, width=5)
    ell_s(d, cx, cy, 215, 215, INK, 12, 1, WHITE, 11, 1.5)
    for i in range(12):
        a = i * math.pi / 6
        d.line([cx + 175 * math.cos(a), cy + 175 * math.sin(a), cx + 200 * math.cos(a), cy + 200 * math.sin(a)], fill=INK, width=7)
    a = -math.pi / 2 + t * 5
    stroke(d, [(cx, cy), (cx + 160 * math.cos(a), cy + 160 * math.sin(a))], RED, 12)
    pill(d, cx, cy + 75, "%d:%02d" % (secs // 60, secs % 60), 70, RED, YEL)
    tank(d, t, 790, 730, 250, 440, .01 + .09 * seg(p, .6, 1))
    for i, (s, c, at) in enumerate((("READY", RED, .25), ("SET", ORANGE, .45), ("CHARGE!", GREEN, .65))):
        k = back(seg(p, at, at + .1))
        pill(d, 230 + i * 300 + (20 if i == 2 else 0), 1110, s, 52, WHITE, c, k, 40 + i)
    if p > .65:
        x = 330 + 620 * seg(p, .65, .95)
        for j in range(5): stroke(d, [(x - 190 - j * 20, 1240 + j * 34), (x - 70, 1240 + j * 34)], ORANGE, 8, 1, 1, 70 + j)
        bolt(d, x, 1300, 1.8)


def v_question(img, d, t, dur):
    p = t / dur
    title(d, "Itna josh...", 82)
    hl(img, (180, 405, 900, 495), YEL, 230); tx(d, (540, 450), "phir pakti kyun nahi?", 60, RED)
    level = .1 + .5 * ease_out(p)
    pipe(d, t, [(70, 620), (330, 620), (330, 800), (420, 880)], 80, 2.2)
    tank(d, t, 560, 910, 300, 560, level)
    thermo(d, t, 870, 640, 1150, .35 + .07 * math.sin(t * 7))
    for i, (x, y) in enumerate(((150, 860), (210, 1120), (760, 1330))):
        k = back(seg(p, .3 + i * .15, .45 + i * .15))
        if k > .1: tx(d, (x, y + 14 * math.sin(t * 5 + i)), "?", int(150 * k), BLUE, "mono")
    pill(d, 440, 1330, "battery fry??", 52, RED, YEL, back(seg(p, .55, .7)))


def bubble(d, x0, y0, x1, y1, s, fill, tail, size=44):
    d.polygon([(tail - 26, y1 - 5), (tail + 26, y1 - 5), (tail, y1 + 55)], fill=fill, outline=INK)
    rect_s(d, x0, y0, x1, y1, INK, 6, 1, fill, 64, 1.2)
    tx(d, ((x0 + x1) / 2, (y0 + y1) / 2), s, size)


def v_talk(img, d, t, dur):
    p = t / dur
    title(d, "Pehle: baat-cheet", 76, BLUE)
    charger(d, 230, 1060); phone(d, 830, 1060, 230, 420)
    cable = [(340, 1100), (450, 1240), (600, 1240), (715, 1100)]
    stroke(d, cable, INK, 18)
    dp = dense(cable, 8)
    for i in range(4):
        f = (t * .9 + i / 4) % 1
        if i % 2: f = 1 - f
        x, y = dp[int(f * (len(dp) - 1))]
        d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=YEL if i % 2 else GREEN, outline=INK, width=4)
    if p > .12: bubble(d, 80, 470, 620, 580, "Hello! Main charger", YEL, 230)
    if p > .38: bubble(d, 440, 650, 1000, 760, "Hi! Main phone", SKY, 830)
    pill(d, 540, 1415, "handshake ho raha hai", 44, WHITE, BLUE, back(seg(p, .62, .76)))
    tx(d, (230, 1215), "charger", 48, INK, "ink"); tx(d, (830, 1325), "phone", 48, INK, "ink")


def v_agree(img, d, t, dur):
    p = t / dur
    title(d, "Power ka menu", 80)
    tx(d, (540, 445), "(example numbers)", 40, GRAY, "ink")
    sel = 2 if p > .5 else int(t * 5) % 3
    for i, (w, sub) in enumerate((("5W", "dheere"), ("10W", "theek"), ("25W", "tez"))):
        x = 220 + i * 320; on = i == sel
        dy = -30 if on else 0
        rect_s(d, x - 135, 540 + dy, x + 135, 800 + dy, RED if on else INK, 12 if on else 6, 1, YEL if on else WHITE, 80 + i)
        tx(d, (x, 645 + dy), w, 92, INK, "mono"); tx(d, (x, 740 + dy), sub, 46, BLUE, "ink")
    phone(d, 540, 1100, 200, 340)
    bolt(d, 540, 1100, 1.0)
    if p > .3: arrow_s(d, 680, 1000, 840, 850, GREEN, 12, seg(p, .3, .5))
    if p > .55:
        check_s(d, 270, 1070, 75, GREEN, 24, seg(p, .55, .68))
        pill(d, 540, 1360, "DEAL PAKKI!", 60, WHITE, GREEN, back(seg(p, .62, .76)))
    else:
        pill(d, 540, 1360, "phone chunta hai...", 46, INK, WHITE)


def stage(d, t, level, thick, speed, heat, valve):
    """Shared tank rig: supply pipe, valve wheel, tank, thermometer."""
    pipe(d, t, [(60, 640), (250, 640), (250, 700), (420, 800)], thick, speed)
    d.ellipse([190, 575, 310, 695], outline=INK, width=10, fill=YEL)
    for k in range(4):
        a = valve + k * math.pi / 2
        d.line([250, 635, 250 + 55 * math.cos(a), 635 + 55 * math.sin(a)], fill=INK, width=8)
    tank(d, t, 560, 860, 320, 600, level)
    thermo(d, t, 880, 610, 1090, heat)


def v_fast(img, d, t, dur):
    p = t / dur
    title(d, "Khaali tank = full speed", 70, GREEN)
    stage(d, t, .08 + .54 * ease_io(seg(p, .08, .95)), 100, 2.6, .25 + .3 * p, t * 3)
    pill(d, 250, 500, "mota pipe", 44, WHITE, ORANGE, back(seg(p, .15, .3)))
    for i in range(3):
        a = (t * 2 + i / 3) % 1
        x = 150 + i * 390
        stroke(d, [(x - 45, 1300 - a * 40), (x, 1260 - a * 40), (x + 45, 1300 - a * 40)], GREEN, 14, 1, 1, 90 + i)
    pill(d, 540, 1385, "TEZ charging", 62, WHITE, GREEN, back(seg(p, .35, .5)))


def v_taper(img, d, t, dur):
    p = t / dur
    title(d, "Bharne wala hai? Slow!", 70, ORANGE)
    q = ease_io(seg(p, .1, .9))
    stage(d, t, .7 + .27 * q, 100 - 78 * q, 2.6 - 2.1 * q, .55 - .2 * q, -q * 6)
    pill(d, 290, 500, "pipe patla", 44, WHITE, ORANGE, back(seg(p, .2, .35)))
    # power steps going down
    for i in range(10):
        h = 190 * (1 if i < 4 else 1 - (i - 3) * .13)
        x = 130 + i * 76
        on = i <= q * 10
        d.rectangle([x, 1420 - h, x + 58, 1420], fill=ORANGE if on else WHITE, outline=INK, width=4)
    tx(d, (190, 1195), "power", 46, ORANGE, "ink")


def v_temp(img, d, t, dur):
    p = t / dur
    title(d, "Har pal nazar", 80, BLUE)
    phone(d, 390, 900, 420, 800)
    tank(d, t, 390, 950, 200, 340, .72)
    for i, (x, y) in enumerate(((270, 660), (510, 700), (390, 1185))):
        f = (t * 1.3 + i / 3) % 1; r = 20 + 60 * f
        d.ellipse([x - r, y - r, x + r, y + r], outline=RED, width=6)
        d.ellipse([x - 20, y - 20, x + 20, y + 20], fill=RED, outline=INK, width=4)
    thermo(d, t, 850, 560, 1100, .45 + .08 * math.sin(t * 5))
    pill(d, 790, 470, "sensor", 46, WHITE, RED, back(seg(p, .15, .3)))
    pill(d, 540, 1385, "check... check... check...", 48, INK, YEL, back(seg(p, .35, .5)))


def v_heat(img, d, t, dur):
    p = t / dur
    title(d, "Garam? Power ghatao!", 74, RED)
    hot = ease_io(seg(p, 0, .3)); cool = ease_io(seg(p, .42, .9))
    heat = .45 + .45 * hot - .45 * cool
    stage(d, t, .5 + .2 * p, 95 - 62 * cool, 2.4 - 1.6 * cool, heat, -cool * 6)
    for i in range(5):
        f = (t * .8 + i / 5) % 1
        if i < 1 + 4 * (heat - .4) / .5:
            x = 440 + i * 60
            stroke(d, [(x + 16 * math.sin(f * 9 + k), 520 - f * 60 - k * 18) for k in range(5)], RED, 7, 1, 1, 95 + i)
    pill(d, 290, 500, "valve band thoda", 40, WHITE, ORANGE, back(seg(p, .42, .55)))
    pill(d, 540, 1300, "heat: KAM", 58, WHITE, GREEN, back(seg(p, .55, .68)))
    pill(d, 540, 1420, "zero nahi!", 52, RED, YEL, back(seg(p, .72, .85)))


def v_payoff(img, d, t, dur):
    p = t / dur
    title(d, "Fast charging formula", 72)
    for i, (s, c, at) in enumerate((("1. Deal (baat-cheet)", BLUE, .02), ("2. Tez shuruaat", GREEN, .22), ("3. Dheema end", ORANGE, .42))):
        k = back(seg(p, at, at + .13))
        if k <= .05: continue
        y = 470 + i * 140
        rect_s(d, 540 - 390 * k, y - 55 * k, 540 + 390 * k, y + 55 * k, INK, 8, 1, WHITE, 100 + i)
        tx(d, (540, y), s, int(54 * k), c)
    tank(d, t, 540, 1110, 270, 420, .2 + .8 * ease_io(seg(p, .1, .75)))
    pill(d, 540, 1410, "= SAFE CHARGING!", 60, WHITE, GREEN, back(seg(p, .68, .8)))
    if p > .7: confetti(d, t - .7 * dur)


def v_end(img, d, t, dur):
    p = t / dur
    tx(d, (540, 350), "Kal ka topic", 76, GRAY, "ink")
    tx(d, (540, 460), "Wireless charging", 76, RED)
    float_y = 800 + 30 * math.sin(t * 3)
    phone(d, 540, float_y, 250, 450)
    bolt(d, 540, float_y, 1.3)
    for i in range(3):
        f = (t * .9 + i / 3) % 1
        d.arc([540 - 90 - 90 * f, 1020 - 30 - 30 * f, 540 + 90 + 90 * f, 1100 + 20 * f], 180, 360, fill=BLUE, width=8)
    ell_s(d, 540, 1130, 270, 60, INK, 9, 1, DARK, 110)
    ell_s(d, 540, 1125, 150, 30, ORANGE, 8, 1, None, 111)
    tx(d, (540, 1260), "taar ke bina kaise?", 58, INK)
    follow(d, t, 1390)


VIS = {"hook": v_hook, "question": v_question, "talk": v_talk, "agree": v_agree, "fast": v_fast,
       "taper": v_taper, "temp": v_temp, "heat": v_heat, "payoff": v_payoff, "end": v_end}
