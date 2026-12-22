"""Day 14 visuals: how FASTag opens a toll gate.
New technique: side-view slow-motion with a time scrubber. One continuous timeline
(car approaches, reader wave hits the windshield sticker, sticker replies, barrier lifts)
is played in slices across scenes, with a playhead on a scrubber bar."""
import math
from PIL import Image, ImageDraw
from engine import *

ASPH = (112, 112, 118)
WHITE = (255, 255, 255)
GLASS = (205, 232, 255)
ORANGE = (240, 150, 40)
CARCOL = [BLUE, ORANGE, (150, 90, 200), GREEN, (230, 90, 140)]
ROAD = 1150
READER = (770, 620)


def title(d, s, size=78, col=INK, y=300):
    while F(size).getlength(s) > 840: size -= 3
    tx(d, (540, y), s, size, col)


def pill(d, cx, cy, s, size=46, col=INK, fill=WHITE, seed=33):
    w = F(size).getlength(s) / 2 + 30
    rect_s(d, cx - w, cy - size * .85, cx + w, cy + size * .85, INK, 5, 1, fill, seed, 1.5)
    tx(d, (cx, cy), s, size, col)


def sidecar(d, cx, col=BLUE, s=1.0, ground=ROAD, roll=0, sticker=True, glow_=False, t=0):
    """Side-view car facing right. cx = body centre, wheels sit on `ground`."""
    P = lambda x, y: (cx + x * s, ground + y * s)
    cab = [P(-150, -130), P(-95, -235), P(65, -235), P(160, -130)]
    d.polygon(cab, fill=col)
    stroke(d, cab, INK, max(3, int(7 * s)), 1, 1.2, 12)
    d.polygon([P(-128, -138), P(-86, -215), P(-20, -215), P(-20, -138)], fill=GLASS, outline=INK)
    d.polygon([P(0, -138), P(0, -215), P(56, -215), P(134, -138)], fill=GLASS, outline=INK)
    d.rounded_rectangle([*P(-220, -135), *P(220, -35)], radius=int(34 * s) + 1, fill=col, outline=INK, width=max(3, int(7 * s)))
    d.ellipse([*P(196, -112), *P(218, -86)], fill=YEL, outline=INK, width=3)
    for wx in (-130, 130):
        x, y = P(wx, -38); r = 52 * s
        d.ellipse([x - r, y - r, x + r, y + r], fill=(50, 50, 55), outline=INK, width=4)
        d.ellipse([x - r * .45, y - r * .45, x + r * .45, y + r * .45], fill=(210, 210, 210))
        for k in range(3):
            a = roll + k * 2.09
            d.line([x, y, x + r * .45 * math.cos(a), y + r * .45 * math.sin(a)], fill=INK, width=3)
    st = P(82, -180)
    if sticker:
        if glow_:
            g = (26 + 6 * math.sin(t * 12)) * s
            d.ellipse([st[0] - g - 8, st[1] - g - 8, st[0] + g + 8, st[1] + g + 8], outline=ORANGE, width=6)
        d.rounded_rectangle([st[0] - 20 * s, st[1] - 14 * s, st[0] + 20 * s, st[1] + 14 * s], radius=4, fill=YEL, outline=INK, width=3)
    return st


def road(d):
    d.rectangle([60, ROAD, 1020, ROAD + 70], fill=ASPH)
    stroke(d, [(60, ROAD), (1020, ROAD)], INK, 7)
    for x in range(90, 990, 100): d.rectangle([x, ROAD + 32, x + 50, ROAD + 40], fill=WHITE)


def gantry(d, on=False, t=0):
    stroke(d, [(1000, ROAD), (1000, 545), (800, 545)], INK, 16)
    stroke(d, [(800, 545), (790, 590)], INK, 10)
    d.polygon([(735, 585), (825, 575), (815, 655), (745, 635)], fill=(60, 66, 84), outline=INK)
    stroke(d, [(735, 585), (825, 575), (815, 655), (745, 635), (735, 585)], INK, 6)
    d.ellipse([806, 588, 822, 604], fill=GREEN if on and int(t * 6) % 2 else RED)
    tx(d, (880, 610), "reader", 40, BLUE, "ink")


def barrier(d, lift, col_ok=None):
    px, py = 960, 1020
    d.rounded_rectangle([px - 30, py - 20, px + 30, ROAD], radius=8, fill=YEL, outline=INK, width=5)
    a = math.radians(180 + 82 * lift)
    L = 240
    for i in range(6):
        p0 = (px + L * i / 6 * math.cos(a), py + L * i / 6 * math.sin(a))
        p1 = (px + L * (i + 1) / 6 * math.cos(a), py + L * (i + 1) / 6 * math.sin(a))
        d.line([p0, p1], fill=RED if i % 2 == 0 else WHITE, width=24)
    ex, ey = px + L * math.cos(a), py + L * math.sin(a)
    stroke(d, [(px, py - 13), (ex, ey - 13)], INK, 4, 1, 1, 21)
    stroke(d, [(px, py + 13), (ex, ey + 13)], INK, 4, 1, 1, 22)
    d.ellipse([px - 16, py - 16, px + 16, py + 16], fill=INK)


def waves(d, a, b, t, col, n=4, label=None):
    """Arc pulses travelling from a to b."""
    ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    for i in range(n):
        f = (t * .7 + i / n) % 1
        r = 40 + f * max(10, math.hypot(b[0] - a[0], b[1] - a[1]) - 45)
        d.arc([a[0] - r, a[1] - r, a[0] + r, a[1] + r], ang - 24, ang + 24, fill=col, width=10)


def scrubber(d, tau, t, stuck=False):
    x0, x1, y = 110, 970, 1320
    col = RED if stuck else BLUE
    d.rounded_rectangle([x0, y - 9, x1, y + 9], radius=9, fill=(214, 207, 188), outline=INK, width=3)
    d.rounded_rectangle([x0, y - 9, x0 + max(18, (x1 - x0) * tau), y + 9], radius=9, fill=col)
    for i, (lab, at) in enumerate((("aaya", .08), ("wave", .32), ("reply", .55), ("check", .74), ("gate", .93))):
        x = x0 + (x1 - x0) * at
        on = tau >= at - .02
        d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=YEL if on else WHITE, outline=INK, width=4)
        tx(d, (x, y + 48), lab, 36, INK if on else GRAY, "ink")
    hx = x0 + (x1 - x0) * tau
    d.polygon([(hx, y - 14), (hx - 22, y - 52), (hx + 22, y - 52)], fill=col, outline=INK)
    pill(d, 190, 1225, "SLOW-MO", 34, WHITE, col, 77)
    if int(t * 2) % 2 == 0: d.polygon([(300, 1205), (300, 1245), (332, 1225)], fill=col)


# ------------------------------------------------------------------ scenes
def v_hook(img, d, t, dur):
    p = t / dur
    title(d, "FASTag hota hi nahi...", 76, INK, 320)
    k = back(seg(p, .06, .2))
    hl(img, (260, 385, 820, 475), YEL, 230); tx(d, (540, 430), "toh? CASH LINE!", int(62 * max(.3, k)), RED)
    # toll booth
    rect_s(d, 830, 520, 1000, 820, INK, 8, 1, (255, 240, 190), 30)
    d.rectangle([852, 570, 975, 670], fill=GLASS, outline=INK, width=4)
    tx(d, (915, 550), "TOLL", 38, RED)
    cash = (t * .9) % 1
    hx = 730 + 110 * math.sin(cash * math.pi)
    d.rounded_rectangle([hx - 45, 610, hx + 45, 662], radius=8, fill=(150, 220, 160), outline=INK, width=4)
    tx(d, (hx, 635), "cash", 30, INK, "mono")
    # queue that keeps growing: three rows
    creep = 10 * math.sin(t * 2.5)
    n = 2 + int(seg(p, .1, .8) * 9)
    spots = [(x, gy) for gy in (820, 1010, 1200) for x in ((680, 440, 200) if gy != 1010 else (200, 430, 660, 890))]
    for i, (x, gy) in enumerate(spots[:n]):
        stroke(d, [(60, gy + 2), (1020 if gy != 820 else 800, gy + 2)], INK, 5, 1, 1.2, int(gy))
        sidecar(d, x + creep, CARCOL[i % 5], .5, gy, t, False)
        if i % 3 == 1: tx(d, (x - 30, gy - 155 - 8 * abs(math.sin(t * 6 + i))), "pooo!", 40, RED, "ink")
    if p > .66:
        k = back(seg(p, .66, .78))
        pill(d, 540, 1320, "line khatam hi nahi!", int(54 * max(.3, k)), WHITE, RED)


def v_question(img, d, t, dur):
    p = t / dur
    title(d, "Haath bahar nahi...", 80)
    hl(img, (230, 380, 850, 470), YEL, 230); tx(d, (540, 425), "paise kaise gaye?", 62, RED)
    road(d); gantry(d, True, t)
    car = -40 + 760 * ease_io(seg(p, 0, 1))
    barrier(d, ease_io(seg(p, .3, .55)))
    sidecar(d, min(car, 640), BLUE, .95, roll=car / 45)
    k = (t * 1.1) % 1
    x = 330 + 440 * k; y = 760 - 190 * math.sin(math.pi * k)
    d.ellipse([x - 42, y - 42, x + 42, y + 42], fill=YEL, outline=INK, width=5)
    tx(d, (x, y), "Rs", 40, INK, "mono")
    for i, (qx, qy) in enumerate(((150, 610), (540, 1300), (880, 830))):
        kk = back(seg(p, .25 + i * .18, .4 + i * .18))
        if kk > .1: tx(d, (qx, qy + 12 * math.sin(t * 5 + i)), "?", int(150 * kk), BLUE, "mono")


def v_sticker(img, d, t, dur):
    p = t / dur
    title(d, "Sticker ka X-ray", 80)
    road(d); gantry(d); barrier(d, 0)
    tau = .03 + .17 * p
    cx = 180 + 190 * ease_out(p)
    st = sidecar(d, cx, BLUE, 1.0, roll=cx / 45, glow_=True, t=t)
    k = back(seg(p, .05, .22))
    if k > .05:
        bx, by, w, h = 370, 600, 290 * k, 180 * k
        stroke(d, [(bx - 120 * k, by + h), st, (bx + 120 * k, by + h)], GRAY, 4, 1, 1, 41)
        rect_s(d, bx - w, by - h, bx + w, by + h, INK, 8, 1, (255, 250, 215), 42)
        if k > .9:
            q = seg(p, .2, .5)
            for i in range(4):  # antenna coil
                m = 22 * i
                stroke(d, [(bx - 255 + m, by - 140 + m), (bx + 255 - m, by - 140 + m), (bx + 255 - m, by + 140 - m),
                           (bx - 255 + m, by + 140 - m), (bx - 255 + m, by - 118 + m)], ORANGE, 7, seg(q, i * .2, .4 + i * .2), 1, 43 + i)
            d.rounded_rectangle([bx - 58, by - 48, bx + 58, by + 48], radius=10, fill=(55, 55, 62), outline=INK, width=5)
            tx(d, (bx, by), "chip", 38, WHITE, "mono")
    if p > .25: pill(d, 800, 450, "antenna + chip", 40, ORANGE)
    if p > .56:
        kk = back(seg(p, .56, .68))
        bx, by = 850, 820
        rect_s(d, bx - 70, by - 40, bx + 55, by + 40, INK, 7, 1, WHITE, 49)
        d.rectangle([bx + 55, by - 17, bx + 72, by + 17], fill=INK)
        cross_s(d, bx - 5, by, 70, RED, 15, seg(p, .66, .8))
        tx(d, (bx - 5, by + 105), "NO BATTERY", int(46 * max(.3, kk)), RED)
    scrubber(d, tau, t)


def v_wave(img, d, t, dur):
    p = t / dur
    title(d, "Wave = signal + power", 76)
    road(d); gantry(d, True, t); barrier(d, 0)
    st_hit = p > .45
    cx = 370 + 60 * ease_out(p)
    st = sidecar(d, cx, BLUE, 1.0, roll=cx / 45, glow_=st_hit, t=t)
    waves(d, (760, 630), st, t, BLUE)
    pill(d, 330, 470, "radio wave (UHF)", 48, BLUE)
    if st_hit:
        k = back(seg(p, .45, .58))
        bx, by = st[0] - 250, st[1] - 120
        d.polygon([(bx, by - 80 * k), (bx - 40 * k, by + 8), (bx - 5, by + 5), (bx - 20 * k, by + 80 * k),
                   (bx + 40 * k, by - 12), (bx + 5, by - 10), (bx + 28 * k, by - 80 * k)], fill=YEL, outline=INK)
        pill(d, 200, 640, "power mili!", int(44 * max(.3, k)), RED, YEL)
        stroke(d, [(bx + 55, by + 20), (st[0] - 40, st[1] - 10)], ORANGE, 7, seg(p, .45, .6), 3, 51)
    scrubber(d, .2 + .25 * p, t)


def v_reply(img, d, t, dur):
    p = t / dur
    title(d, "Sticker ka jawab", 82)
    road(d); gantry(d, True, t); barrier(d, 0)
    cx = 430 + 30 * ease_out(p)
    st = sidecar(d, cx, BLUE, 1.0, roll=cx / 45, glow_=True, t=t)
    waves(d, st, (760, 630), t, GREEN)
    for i in range(3):
        f = (t * .8 + i / 3) % 1
        x = st[0] + (READER[0] - st[0]) * f; y = st[1] + (READER[1] - st[1]) * f
        rect_s(d, x - 38, y - 26, x + 38, y + 26, INK, 4, 1, YEL, 60 + i, .8)
        tx(d, (x, y), "ID", 32, INK, "mono")
    k = back(seg(p, .2, .38))
    if k > .05:
        rect_s(d, 80, 420, 80 + 540 * k, 570, INK, 7, 1, (40, 46, 60), 65)
        if k > .9:
            tx(d, (350, 465), "tag ID (example)", 36, WHITE, "ink")
            code = "A7F3-19C2-XXXX"
            tx(d, (350, 525), code[:int(len(code) * seg(p, .35, .7))], 52, (80, 240, 140), "mono")
    scrubber(d, .45 + .2 * p, t)


def v_pay(img, d, t, dur):
    p = t / dur
    title(d, "Check, kaat, kholo!", 80, GREEN)
    road(d); gantry(d, True, t)
    lift = ease_io(seg(p, .66, .85))
    barrier(d, lift)
    cx = 460 + 320 * ease_io(seg(p, .84, 1))
    sidecar(d, cx, BLUE, 1.0, roll=cx / 45, t=t)
    rect_s(d, 80, 400, 700, 820, INK, 8, 1, WHITE, 70)
    tx(d, (390, 450), "system", 44, BLUE, "ink")
    for i, (lab, at) in enumerate((("tag ID mila", .05), ("wallet / account check", .22), ("paise kate", .42))):
        y = 535 + i * 100
        if p > at:
            check_s(d, 135, y, 28, GREEN, 12, seg(p, at + .05, at + .15))
            tx(d, (185, y), lab, 40, INK, "bold", "lm")
    if .42 < p < .7:
        k = seg(p, .42, .7)
        d.ellipse([600, 690 - 100 * k, 665, 755 - 100 * k], fill=YEL, outline=INK, width=4)
        tx(d, (632, 722 - 100 * k), "-Rs", 26, RED, "mono")
    if p > .72: pill(d, 560, 880, "barrier UPAR!", 48, WHITE, GREEN)
    scrubber(d, .65 + .35 * ease_io(seg(p, 0, .85)), t)


def v_blocked(img, d, t, dur):
    p = t / dur
    shake = 14 * pop(t, dur * .6, 6) * math.sin(t * 60)
    title(d, "Par kabhi STOP!", 84, RED)
    road(d); gantry(d, False, t); barrier(d, 0)
    sidecar(d, 470 + shake, BLUE, 1.0, roll=10, t=t)
    for i, (lab, sub, x, at) in enumerate((("balance kam", "wallet khaali", 290, .08), ("tag blacklist", "tag block hai", 790, .3))):
        k = back(seg(p, at, at + .14))
        if k <= .05: continue
        rect_s(d, x - 210 * k, 440, x + 210 * k, 800, INK, 7, 1, WHITE, 80 + i)
        if k < .9: continue
        if i == 0:
            rect_s(d, x - 90, 490, x + 90, 610, INK, 7, 1, (200, 150, 100), 82)
            d.rectangle([x + 30, 525, x + 100, 575], fill=YEL, outline=INK, width=4)
            tx(d, (x - 25, 555), "0", 60, RED, "mono")
        else:
            d.rounded_rectangle([x - 80, 495, x + 80, 605], radius=10, fill=YEL, outline=INK, width=5)
            tx(d, (x, 550), "TAG", 48, INK, "mono")
            ell_s(d, x, 550, 90, 90, RED, 13)
            stroke(d, [(x - 62, 488), (x + 62, 612)], RED, 13)
        tx(d, (x, 685), lab, 48, RED)
        tx(d, (x, 750), sub, 40, GRAY, "ink")
    if p > .6:
        cross_s(d, 840, 970, 80, RED, 20, seg(p, .6, .72))
        pill(d, 330, 870, "gate band reh sakta hai", 40, RED, YEL)
    scrubber(d, .74, t, True)


def v_why(img, d, t, dur):
    p = t / dur
    title(d, "Fayda kya?", 90, GREEN)
    for i, (lab, c, gy) in enumerate((("cash line", RED, 660), ("FASTag lane", GREEN, 920))):
        tx(d, (80, gy - 175), lab, 52, c, "ink", "lm")
        stroke(d, [(60, gy + 2), (1020, gy + 2)], INK, 7)
        for j in range(4 if i == 0 else 3):
            x = 850 - j * 225 if i == 0 else (-150 + j * 390 + t * 330) % 1300 - 100
            if i == 0 or 120 < x < 960:
                sidecar(d, x + (3 * math.sin(t * 3 + j) if i == 0 else 0), CARCOL[(j + i) % 5], .46, gy, 0 if i == 0 else t * 8, i == 1)
    for i, (s, x, at) in enumerate((("kam rukna", 235, .2), ("chhoti line", 540, .4), ("no cash", 845, .6))):
        k = back(seg(p, at, at + .14))
        if k <= .05: continue
        rect_s(d, x - 145 * k, 1060, x + 145 * k, 1360, INK, 7, 1, WHITE, 90 + i)
        if k < .9: continue
        if i == 0:
            ell_s(d, x, 1165, 65, 65, BLUE, 10)
            stroke(d, [(x, 1165), (x + 48 * math.sin(t * 5), 1165 - 48 * math.cos(t * 5))], RED, 9)
        elif i == 1:
            for j in range(2): sidecar(d, x - 55 + j * 110, CARCOL[j], .23, 1200, t, False)
            arrow_s(d, x - 90, 1225, x + 90, 1225, GREEN, 8)
        else:
            d.rounded_rectangle([x - 75, 1125, x + 75, 1205], radius=8, fill=(150, 220, 160), outline=INK, width=5)
            tx(d, (x, 1165), "cash", 36, INK, "mono")
            cross_s(d, x, 1165, 68, RED, 13, seg(p, .68, .82))
        tx(d, (x, 1305), s, 42, INK)


def v_payoff(img, d, t, dur):
    p = t / dur
    title(d, "FASTag ka formula", 80)
    for i, (lab, c, y, at) in enumerate((("Reader ki wave", BLUE, 420, 0), ("+ Sticker ka ID", ORANGE, 560, .16),
                                         ("+ Account se payment", GREEN, 700, .36))):
        k = back(seg(p, at, at + .13))
        if k <= .05: continue
        rect_s(d, 540 - 380 * k, y - 56 * k, 540 + 380 * k, y + 56 * k, INK, 8, 1, WHITE, 100 + i)
        tx(d, (540, y), lab, int(56 * k), c)
    road(d)
    barrier(d, ease_io(seg(p, .68, .82)))
    cx = 260 + 200 * ease_out(seg(p, .1, .5)) + 320 * ease_io(seg(p, .8, 1))
    sidecar(d, cx, BLUE, .9, roll=cx / 45, t=t)
    if p > .7:
        pill(d, 540, 1300, "= GATE KHULA!", int(66 * max(.3, back(seg(p, .7, .82)))), WHITE, GREEN)
        confetti(d, t - .7 * dur)


def v_end(img, d, t, dur):
    p = t / dur
    tx(d, (540, 310), "Kal ka topic", 80, GRAY, "ink")
    tx(d, (540, 430), "ATM note ginti", 90, RED)
    rect_s(d, 270, 530, 810, 1060, INK, 9, 1, (60, 66, 84), 140)
    d.rectangle([320, 580, 760, 780], fill=(190, 245, 210), outline=INK, width=5)
    tx(d, (540, 635), "gin raha hoon...", 42, INK, "ink")
    tx(d, (540, 720), "%d" % (int(t * 7) % 20 + 1), 80, GREEN, "mono")
    d.rounded_rectangle([340, 870, 740, 910], radius=16, fill=INK)
    for i in range(3):
        f = (t * 1.3 + i / 3) % 1
        y = 895 + 120 * f
        d.rounded_rectangle([390, y, 690, y + 62], radius=8, fill=(150, 220, 160), outline=INK, width=4)
        ell_s(d, 540, y + 31, 24, 21, INK, 3, 1, None, 142 + i, .5)
    tx(d, (540, 1160), "note kaise ginta hai?", 58, INK)
    bs = 1 + .06 * math.sin(t * 8); w2, h2 = 320 * bs, 100 * bs
    d.rounded_rectangle([540 - w2 / 2, 1320 - h2 / 2, 540 + w2 / 2, 1320 + h2 / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1320), "follow", int(62 * bs), WHITE)


VIS = {"hook": v_hook, "question": v_question, "sticker": v_sticker, "wave": v_wave, "reply": v_reply,
       "pay": v_pay, "blocked": v_blocked, "why": v_why, "payoff": v_payoff, "end": v_end}
