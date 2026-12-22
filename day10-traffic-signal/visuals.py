"""Day 10 visuals: how a traffic signal knows when to turn green.
New technique: top-down animated junction with moving cars, road-embedded induction loops that glow
under a car, and a controller "brain" timeline bar whose green stretches/shrinks with queue length."""
import math
from PIL import Image, ImageDraw
from engine import *

ASPH = (112, 112, 118)
WHITE = (255, 255, 255)
CARCOL = [BLUE, (240, 150, 40), (150, 90, 200), GREEN, (230, 90, 140)]


def car(d, x, y, horiz=True, col=BLUE, s=1.0, front=1):
    """Top-down car centred at x,y. front = +1 (right/down) or -1 (left/up)."""
    L, Wd = 110 * s, 62 * s
    a, b = (L / 2, Wd / 2) if horiz else (Wd / 2, L / 2)
    d.rounded_rectangle([x - a, y - b, x + a, y + b], radius=int(18 * s) + 1, fill=col, outline=INK, width=4)
    for off, ln, c in ((0.18, 0.16, (205, 232, 255)), (-0.27, 0.10, (205, 232, 255))):
        o = off * L * front; hl_ = ln * L / 2; in_ = Wd * .38
        if horiz:
            d.rectangle([x + o - hl_, y - in_, x + o + hl_, y + in_], fill=c, outline=INK, width=2)
        else:
            d.rectangle([x - in_, y + o - hl_, x + in_, y + o + hl_], fill=c, outline=INK, width=2)


def junction(d, cx, cy, hw=130, x0=60, x1=1020, y0=430, y1=1450, col=ASPH):
    d.rectangle([x0, cy - hw, x1, cy + hw], fill=col)
    d.rectangle([cx - hw, y0, cx + hw, y1], fill=col)
    for a, b in (((x0, cy - hw), (cx - hw, cy - hw)), ((cx + hw, cy - hw), (x1, cy - hw)),
                 ((x0, cy + hw), (cx - hw, cy + hw)), ((cx + hw, cy + hw), (x1, cy + hw)),
                 ((cx - hw, y0), (cx - hw, cy - hw)), ((cx + hw, y0), (cx + hw, cy - hw)),
                 ((cx - hw, cy + hw), (cx - hw, y1)), ((cx + hw, cy + hw), (cx + hw, y1))):
        stroke(d, [a, b], INK, 7, 1, 1.6, int(a[0] + a[1]) % 97)
    x = x0 + 20
    while x < x1 - 30:
        if not (cx - hw - 50 < x < cx + hw + 20):
            d.rectangle([x, cy - 4, x + 34, cy + 4], fill=WHITE)
        x += 66
    y = y0 + 20
    while y < y1 - 30:
        if not (cy - hw - 50 < y < cy + hw + 20):
            d.rectangle([cx - 4, y, cx + 4, y + 34], fill=WHITE)
        y += 66


def light(d, x, y, state, s=1.0):
    d.rounded_rectangle([x - 30 * s, y - 78 * s, x + 30 * s, y + 78 * s], radius=14, fill=(45, 45, 45), outline=INK, width=4)
    for i, (n, c) in enumerate((("r", RED), ("y", (255, 200, 40)), ("g", (50, 220, 110)))):
        cyy = y + (i - 1) * 48 * s
        d.ellipse([x - 19 * s, cyy - 19 * s, x + 19 * s, cyy + 19 * s], fill=c if state == n else (85, 85, 85))


def loop(d, x0, y0, x1, y1, on, t=0):
    if on:
        g = 8 + 5 * math.sin(t * 12)
        d.rounded_rectangle([x0 - g, y0 - g, x1 + g, y1 + g], radius=22, outline=(255, 190, 40), width=8)
    d.rounded_rectangle([x0, y0, x1, y1], radius=16, outline=YEL if on else (60, 60, 66), width=10)
    d.rounded_rectangle([x0 + 14, y0 + 14, x1 - 14, y1 - 14], radius=10, outline=YEL if on else (60, 60, 66), width=4)


def pill(d, cx, cy, s, size=46, col=INK, fill=WHITE, seed=33):
    w = F(size).getlength(s) / 2 + 30
    rect_s(d, cx - w, cy - size * .85, cx + w, cy + size * .85, INK, 5, 1, fill, seed, 1.5)
    tx(d, (cx, cy), s, size, col)


def title(img, d, s, size=82, col=RED, y=300):
    while F(size).getlength(s) > 840: size -= 3
    tx(d, (540, y), s, size, col)


def cross_cars(d, t, ys, speed=330, cx=540, hw=130, y0=430, y1=1450, n=2):
    """Cars flowing through on the vertical road."""
    for i in range(n):
        span = y1 - y0 - 130
        yy = y0 + 65 + (t * speed + i * span / n + ys) % span
        car(d, cx - 62, yy, False, CARCOL[(i + 2) % 5])


# ------------------------------------------------------------------ scenes
def v_hook(img, d, t, dur):
    p = t / dur
    title(img, d, "Khaali sadak...", 80, INK, 340)
    k = back(seg(p, .08, .2))
    hl(img, (230, 400, 850, 490), YEL, 220); tx(d, (540, 445), "...phir bhi RED?", int(66 * max(.2, k)), RED)
    junction(d, 540, 960, 140, y0=520, y1=1440)
    car(d, 270 + 6 * math.sin(t * 3), 1030, True, BLUE, 1.15)
    light(d, 350, 760, "r")
    pill(d, 210, 640, "0:%02d" % int(20 + t * 6), 60, RED)
    tx(d, (210, 715), "intezaar...", 40, GRAY, "ink")
    # eye on a pole: is the signal watching?
    if p > .4:
        k = back(seg(p, .4, .55))
        ex, ey = 800, 700
        stroke(d, [(ex, ey + 60), (715, 815)], INK, 10)
        ell_s(d, ex, ey, 110 * k, 66 * k, INK, 8, 1, WHITE, 40)
        px = ex - 25 + 8 * math.sin(t * 4)
        d.ellipse([px - 34 * k, ey - 34 * k, px + 34 * k, ey + 34 * k], fill=BLUE, outline=INK, width=4)
        d.ellipse([px - 13 * k, ey - 13 * k, px + 13 * k, ey + 13 * k], fill=INK)
        tx(d, (ex + 30, ey - 120), "dekh raha hai?", 46, BLUE, "ink")
    if p > .68:
        k = back(seg(p, .68, .8))
        pill(d, 790, 1260, "aap GALAT?", int(56 * max(.3, k)), RED, YEL)
        for i in range(3):
            tx(d, (130 + i * 100, 1300 + 14 * math.sin(t * 6 + i)), "?", 90, RED, "mono")


def v_question(img, d, t, dur):
    p = t / dur
    title(img, d, "Green kaun deta hai?", 80, INK)
    tilt = 60 * math.sin(t * 3.2) * (1 - .3 * p)
    stroke(d, [(200, 900 - tilt), (880, 900 + tilt)], INK, 16)
    d.polygon([(540, 905), (470, 1070), (610, 1070)], fill=YEL, outline=INK)
    stroke(d, [(470, 1070), (610, 1070), (540, 905), (470, 1070)], INK, 7)
    for side, x, yy, c in (("l", 260, 900 - tilt, BLUE), ("r", 820, 900 + tilt, GREEN)):
        k = back(seg(p, .1 if side == "l" else .45, .3 if side == "l" else .65))
        if k <= .02: continue
        rect_s(d, x - 180 * k, yy - 175 - 155 * k, x + 180 * k, yy - 175 + 155 * k, INK, 7, 1, WHITE, 50, 2)
        cy = yy - 215
        if k > .9:
            if side == "l":
                ell_s(d, x, cy, 90, 90, BLUE, 10)
                a = t * 5
                stroke(d, [(x, cy), (x + 70 * math.sin(a), cy - 70 * math.cos(a))], RED, 9)
                stroke(d, [(x, cy), (x + 45 * math.sin(a / 8), cy - 45 * math.cos(a / 8))], INK, 11)
                tx(d, (x, yy - 72), "Ghadi", 62, c)
            else:
                for i in range(3):
                    car(d, x + 6 * math.sin(t * 7 + i), cy - 70 + i * 72, True, CARCOL[i], 1.0)
                tx(d, (x, yy - 62), "Gaadiyan", 54, c)
    if p > .7:
        pill(d, 540, 1250, "Jawab: depend karta hai!", int(52 * max(.3, back(seg(p, .7, .82)))), RED, YEL)


def v_fixed(img, d, t, dur):
    p = t / dur
    title(img, d, "Kai signals: fixed timer", 76)
    junction(d, 540, 940, 140, y0=430, y1=1440)
    # empty north-south road has green; queue waits on the west approach
    light(d, 750, 660, "g")
    light(d, 330, 660, "r")
    for i in range(3):
        car(d, 320 - i * 125, 1010, True, CARCOL[i])
    left = max(0, 60 - int(t * 6))
    ell_s(d, 860, 1250, 105, 105, INK, 8, 1, WHITE, 61)
    d.arc([770, 1160, 950, 1340], -90, -90 + 360 * (left / 60), fill=GREEN, width=18)
    tx(d, (860, 1250), str(left), 76, INK, "mono")
    if p > .35:
        pill(d, 805, 520, "green, par khaali!", 40, GREEN)
        arrow_s(d, 660, 540, 585, 700, GREEN, 8, seg(p, .35, .45), 62)
    if p > .55:
        for i in range(3):
            tx(d, (110 + i * 120, 900 - 14 * abs(math.sin(t * 5 + i))), "uff!", 46, RED, "ink")
        pill(d, 260, 1260, "gaadiyan wait", int(48 * max(.3, back(seg(p, .55, .67)))), RED, YEL)


def v_loop(img, d, t, dur):
    p = t / dur
    title(img, d, "Sadak ke andar loop", 80)
    tx(d, (540, 410), "(induction loop - upar se dekho)", 42, BLUE, "ink")
    d.rectangle([60, 620, 1020, 900], fill=ASPH)
    for y in (620, 900): stroke(d, [(60, y), (1020, y)], INK, 7)
    d.rectangle([790, 630, 808, 890], fill=WHITE)
    cx = -80 + (680 + 80) * ease_out(seg(p, .2, .6))
    on = cx + 100 > 560 and cx - 100 < 760
    loop(d, 560, 665, 760, 855, on, t)
    car(d, cx, 760, True, BLUE, 1.85)
    if on:
        loop_g = (255, 190, 40)
        for i in range(3):
            r = 135 + ((t * 110 + i * 45) % 135)
            d.arc([660 - r, 760 - r, 660 + r, 760 + r], 205, 335, fill=loop_g, width=7)
    stroke(d, [(660, 855), (660, 990), (380, 990), (380, 1060)], INK, 8)
    if on:
        q = (t * 1.8) % 1
        x = 660 - 280 * min(1, q * 1.5)
        d.ellipse([x - 14, 976, x + 14, 1004], fill=RED)
    rect_s(d, 90, 1060, 990, 1420, INK, 8, 1, (40, 46, 60), 70, 2)
    tx(d, (540, 1105), "loop ka signal (magnetic field)", 36, WHITE, "ink")
    pts = []
    for i in range(101):
        u = i / 100
        bump = 130 if (on and .45 < u < .85) else 0
        pts.append((130 + u * 820, 1310 - bump * (1 if bump else 0) + 8 * math.sin(u * 40 - t * 9)))
    stroke(d, pts, (80, 240, 140), 8, 1, .8, 71)
    if on:
        tx(d, (330, 1190), "GAADI AAYI!", 58, YEL)
    else:
        tx(d, (330, 1190), "khaali...", 50, GRAY, "ink")
    if p > .4:
        tx(d, (250, 540), "taar ka loop", 46, INK, "ink")
        arrow_s(d, 370, 545, 570, 660, RED, 7, seg(p, .4, .52), 72)


def v_eyes(img, d, t, dur):
    p = t / dur
    title(img, d, "Camera ya radar bhi", 80)
    d.rectangle([60, 800, 1020, 1300], fill=ASPH)
    for y in (800, 1300): stroke(d, [(60, y), (1020, y)], INK, 7)
    for x in range(80, 1000, 90): d.rectangle([x, 1046, x + 45, 1054], fill=WHITE)
    pos = [(200, 920), (460, 920), (770, 920), (300, 1180), (680, 1180)]
    n = 0
    for i, (x, y) in enumerate(pos):
        car(d, x, y, True, CARCOL[i], 1.4)
        if p > .2 + i * .1:
            n += 1
            rect_s(d, x - 95, y - 60, x + 95, y + 60, (60, 240, 130), 6, 1, None, 80 + i, 1)
            tx(d, (x - 62, y - 85), "car %d" % (i + 1), 34, WHITE, "mono")
    stroke(d, [(90, 800), (90, 500), (170, 500)], INK, 14)
    d.rounded_rectangle([160, 465, 300, 545], radius=12, fill=(60, 60, 70), outline=INK, width=5)
    d.ellipse([272, 480, 322, 530], fill=BLUE, outline=INK, width=4)
    for dx_ in (-1, 1):
        stroke(d, [(315, 520), (540 + dx_ * 420, 800)], BLUE, 5, seg(p, .05, .2), 1, 90 + dx_)
    stroke(d, [(990, 800), (990, 520)], INK, 14)
    d.pieslice([930, 450, 1030, 550], 90, 270, fill=YEL, outline=INK, width=5)
    for i in range(3):
        r = 60 + ((t * 170 + i * 70) % 210)
        d.arc([940 - r, 500 - r, 940 + r, 500 + r], 105, 165, fill=RED, width=7)
    tx(d, (230, 600), "camera", 46, BLUE, "ink"); tx(d, (850, 640), "radar", 46, RED, "ink")
    hl(img, (340, 1345, 740, 1445), YEL, 230); tx(d, (540, 1395), "count: %d" % n, 70, INK)


def v_brain(img, d, t, dur):
    p = t / dur
    title(img, d, "Controller = dimaag", 80)
    junction(d, 690, 700, 105, y0=420, y1=935, x0=60, x1=1020)
    # queue length: grows (long line) then shrinks
    q = 1 + int(seg(p, .12, .44) * 3.99) if p < .66 else 1
    for i in range(q):
        car(d, 515 - i * 118, 752, True, CARCOL[i], 0.95)
    for i in range(4):
        x = 515 - i * 118
        loop(d, x - 58, 712, x + 58, 792, i < q, t) if i >= q else None
    light(d, 870, 510, "g" if p > .42 else "r", .9)
    pill(d, 250, 480, "line: %d gaadi" % q, 48, BLUE)
    secs = int(round({1: 12, 2: 22, 3: 32, 4: 45}[q]))
    # brain box
    rect_s(d, 80, 970, 1000, 1450, INK, 8, 1, (255, 252, 225), 100, 2)
    tx(d, (540, 1020), "brain ka timeline (example)", 40, BLUE, "ink")
    target = 110 + 560 * (secs - 12) / 33
    if p < .66: gw = 110 + 560 * clamp(seg(p, .12, .44))
    else: gw = 670 - 560 * ease_io(seg(p, .66, .76))
    x = 120
    d.rectangle([x, 1110, x + gw, 1220], fill=(50, 200, 110), outline=INK, width=5)
    if gw > 190: tx(d, (x + gw / 2, 1165), "GREEN", 46, WHITE)
    d.rectangle([x + gw, 1110, x + gw + 70, 1220], fill=(255, 200, 40), outline=INK, width=5)
    d.rectangle([x + gw + 70, 1110, x + gw + 150, 1220], fill=RED, outline=INK, width=5)
    head = x + ((t * 260) % (gw + 150))
    stroke(d, [(head, 1090), (head, 1240)], INK, 8)
    shown = int(round(12 + 33 * (gw - 110) / 560))
    tx(d, (540, 1300), "green = %d sec" % shown, 66, GREEN if p < .66 else RED, "mono")
    if .2 < p < .66:
        tx(d, (540, 1390), "lambi line  ->  green LAMBA", 48, INK)
    elif p >= .72:
        tx(d, (540, 1390), "kam gaadi  ->  green CHHOTA", 48, INK)


def v_ambulance(img, d, t, dur):
    p = t / dur
    title(img, d, "Ambulance priority", 82)
    junction(d, 540, 900, 140, y0=430, y1=1370)
    go = p > .34
    ax = 130 + 110 * ease_out(seg(p, 0, .3)) + 720 * ease_io(seg(p, .45, .95))
    light(d, 330, 650, "g" if go else "r")
    light(d, 750, 650, "r" if go else "g")
    for yy in (560, 700):
        car(d, 478, yy, False, CARCOL[yy % 5])
    car(d, 604, 1230, False, CARCOL[1], front=-1)
    y = 970
    car(d, ax, y, True, WHITE, 1.6)
    d.rectangle([ax - 36, y - 8, ax + 0, y + 8], fill=RED); d.rectangle([ax - 26, y - 18, ax - 10, y + 18], fill=RED)
    fl = int(t * 8) % 2
    d.ellipse([ax - 62, y - 62, ax - 26, y - 34], fill=RED if fl else BLUE, outline=INK, width=4)
    for i in range(3):
        r = 100 + ((t * 160 + i * 55) % 160)
        d.arc([ax - r, y - r, ax + r, y + r], -35, 35, fill=RED, width=6)
    if go:
        pill(d, 190, 500, "GREEN mila!", 46, GREEN)
    if p > .65:
        k = back(seg(p, .65, .78))
        pill(d, 540, 1430, "sirf KUCH systems mein!", int(52 * max(.3, k)), RED, YEL)


def v_why(img, d, t, dur):
    p = t / dur
    title(img, d, "Fayda kya?", 90, GREEN)
    for i, (lab, c, y, n) in enumerate((("sirf ghadi", RED, 600, 5), ("sensor wala", GREEN, 910, 2))):
        tx(d, (80, y - 90), lab, 54, c, "ink", "lm")
        d.rectangle([60, y - 45, 1020, y + 55], fill=ASPH, outline=INK, width=5)
        light(d, 960, y - 70, "r" if i == 0 else "g", .8)
        for j in range(n):
            x = 820 - j * 135
            if i == 1: x += 420 * ease_io(seg(p, .25, .8))
            if x < 1000 - 40: car(d, x, y + 5, True, CARCOL[j], 1.05)
    for i, (s, c, x) in enumerate((("intezaar kam", BLUE, 290), ("fuel bachat", GREEN, 790))):
        k = back(seg(p, .4 + i * .2, .55 + i * .2))
        if k <= .02: continue
        rect_s(d, x - 210 * k, 1090, x + 210 * k, 1400, INK, 7, 1, WHITE, 110 + i, 2)
        if i == 0:
            ell_s(d, x, 1200, 70 * k, 70 * k, c, 10)
            stroke(d, [(x, 1200), (x + 50 * math.sin(t * 5), 1200 - 50 * math.cos(t * 5))], RED, 9)
        else:
            d.rounded_rectangle([x - 55, 1135, x + 35, 1265], radius=10, fill=c, outline=INK, width=5)
            d.rectangle([x - 38, 1152, x + 18, 1190], fill=WHITE)
            stroke(d, [(x + 35, 1170), (x + 72, 1190), (x + 72, 1245), (x + 52, 1245)], INK, 8)
        tx(d, (x, 1345), s, 48, c)


def v_payoff(img, d, t, dur):
    p = t / dur
    title(img, d, "Smart signal ka formula", 76, INK)
    for i, (lab, c, y) in enumerate((("Sensor gine", BLUE, 520), ("Controller soche", RED, 760), ("Green mile", GREEN, 1000))):
        k = back(seg(p, .05 + i * .2, .2 + i * .2))
        if k <= .02: continue
        rect_s(d, 540 - 330 * k, y - 70 * k, 540 + 330 * k, y + 70 * k, INK, 8, 1, WHITE, 120 + i, 2)
        tx(d, (540, y), lab, int(62 * k), c)
        if i < 2 and p > .2 + i * .2:
            arrow_s(d, 540, y + 85, 540, y + 155, INK, 9, 1, 130 + i)
    light(d, 140, 1000, "g" if p > .5 else "r")
    car(d, 120 + 900 * ease_io(seg(p, .55, 1)), 1170, True, BLUE, 1.3)
    stroke(d, [(60, 1225), (1020, 1225)], INK, 7)
    if p > .65:
        pill(d, 540, 1350, "Note: har signal smart nahi!", 48, RED, YEL)
    if p > .5: confetti(d, t - .5 * dur)


def v_end(img, d, t, dur):
    p = t / dur
    tx(d, (540, 310), "Kal ka topic", 88, GRAY, "ink")
    tx(d, (540, 430), "Tap to pay", 92, RED)
    rect_s(d, 560, 560, 910, 1100, INK, 9, 1, (60, 66, 84), 140, 2)
    d.rectangle([600, 610, 870, 780], fill=(190, 245, 210), outline=INK, width=5)
    k = (t * .8) % 1
    paid = k > .55
    tx(d, (735, 695), "PAID" if paid else "TAP", 64, GREEN if paid else INK, "mono")
    for i in range(9):
        x, y = 640 + (i % 3) * 95, 860 + (i // 3) * 75
        d.ellipse([x - 25, y - 25, x + 25, y + 25], fill=WHITE, outline=INK, width=3)
    cx = 250 + 170 * ease_io(clamp(math.sin(math.pi * k) * 1.6))
    rect_s(d, cx - 150, 720, cx + 150, 910, INK, 8, 1, YEL, 141, 1.5)
    d.rectangle([cx - 115, 760, cx - 55, 805], fill=(200, 160, 60), outline=INK, width=4)
    tx(d, (cx, 865), "**** ****", 36, INK, "mono")
    if cx > 370:
        for i in range(3):
            r = 45 + i * 35
            d.arc([cx + 150 - r, 815 - r, cx + 150 + r, 815 + r], -45, 45, fill=BLUE, width=8)
    tx(d, (540, 1200), "payment kaise ho jaati hai?", 56, INK)
    bs = 1 + .06 * math.sin(t * 8); w2, h2 = 320 * bs, 100 * bs
    d.rounded_rectangle([540 - w2 / 2, 1360 - h2 / 2, 540 + w2 / 2, 1360 + h2 / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1360), "follow", int(62 * bs), WHITE)


VIS = {"hook": v_hook, "question": v_question, "fixed": v_fixed, "loop": v_loop, "eyes": v_eyes,
       "brain": v_brain, "ambulance": v_ambulance, "why": v_why, "payoff": v_payoff, "end": v_end}
