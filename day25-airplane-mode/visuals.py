"""Day 25 visuals: what airplane mode really switches off.
New technique: a fuse-box switchboard. Chunky knife levers slam up and down with sparks and screen
shake, and each radio's lamp and antenna pulses die or come back to life with its lever."""
import math, random
from PIL import Image, ImageDraw, ImageFilter
from engine import *

WHITE = (255, 255, 255)
PURPLE = (150, 90, 200)
ORANGE = (240, 150, 40)
METAL = (196, 201, 210)
DARK = (70, 76, 92)
NAMES = ["cellular", "Wi-Fi", "Bluetooth", "GPS"]
COLS = [BLUE, GREEN, PURPLE, ORANGE]
XS = [200, 427, 654, 880]


def title(d, s, col=INK, size=80, y=345):
    while F(size).getlength(s) > 800: size -= 3
    tx(d, (540, y), s, size, col)


def pill(d, cx, cy, s, size=44, col=INK, fill=WHITE, seed=33, k=1.0):
    if k <= .05: return
    while F(size).getlength(s) > 820: size -= 2
    w = F(size).getlength(s) / 2 + 28
    rect_s(d, cx - w * k, cy - size * .85 * k, cx + w * k, cy + size * .85 * k, INK, 5, 1, fill, seed, 1.5)
    tx(d, (cx, cy), s, int(size * k), col)


def plane(d, x, y, s, col=BLUE):
    pts = [(120, 0), (70, -24), (10, -24), (-50, -120), (-85, -120), (-55, -22), (-105, -18), (-135, -60), (-155, -58),
           (-140, 5), (-105, 20), (-55, 22), (-85, 120), (-50, 120), (10, 26), (90, 22)]
    q = [(x + a * s, y + b * s) for a, b in pts]
    d.polygon(q, fill=col)
    stroke(d, q + [q[0]], INK, max(3, int(7 * s)), 1, 1, 50)


def spark(d, x, y, k, seed=5):
    if k <= .03: return
    r = random.Random(seed)
    for i in range(10):
        a = i * math.pi / 5 + r.random()
        r0, r1 = 30, 30 + 90 * k
        d.line([(x + r0 * math.cos(a), y + r0 * math.sin(a)), (x + r1 * math.cos(a), y + r1 * math.sin(a))], fill=ORANGE, width=9)


def board(d, t, state, y=560, hi=None):
    """state: list of 0..1 lever positions (1 = ON, up). Antenna pulses only while ON."""
    rect_s(d, 80, y, 1000, y + 640, INK, 10, 1, METAL, 60, 1.5)
    for sx in (112, 968):
        for sy in (y + 32, y + 608):
            d.ellipse([sx - 13, sy - 13, sx + 13, sy + 13], fill=WHITE, outline=INK, width=4)
    for i, x in enumerate(XS):
        u = clamp(state[i]); on = u > .5
        if hi == i: d.rounded_rectangle([x - 105, y + 20, x + 105, y + 620], radius=18, outline=RED, width=9)
        ly = y + 100
        if on:
            for j in range(3):
                r = 38 + ((t * 70 + j * 24) % 72)
                d.arc([x - r, ly - r, x + r, ly + r], 205, 335, fill=COLS[i], width=7)
        d.ellipse([x - 27, ly - 27, x + 27, ly + 27], fill=COLS[i] if on else DARK, outline=INK, width=5)
        d.rounded_rectangle([x - 42, y + 190, x + 42, y + 480], radius=40, fill=DARK, outline=INK, width=6)
        hy = y + 440 - 210 * u
        stroke(d, [(x, y + 335), (x, hy)], INK, 30, 1, 1, 61 + i)
        d.rounded_rectangle([x - 68, hy - 32, x + 68, hy + 32], radius=18, fill=RED, outline=INK, width=6)
        tx(d, (x, y + 525), NAMES[i], 36 if i == 2 else 42, INK)
        tx(d, (x, y + 588), "ON" if on else "OFF", 40, GREEN if on else RED, "mono")


def lever(p, a, b, start=1.0, end=0.0):
    return start + (end - start) * back(seg(p, a, b))


# ------------------------------------------------------------------ scenes
def v_hook(img, d, t, dur):
    p = t / dur
    title(d, "SACH ya JHOOTH?", RED, 88)
    plane(d, 540 + 260 * math.sin(t * 1.7), 500 + 12 * math.sin(t * 5), .8)
    for i, (lab, at) in enumerate((("Wi-Fi band!", .12), ("Bluetooth band!", .34), ("GPS band!", .56))):
        y = 720 + i * 210
        k = back(seg(p, at, at + .11))
        if k <= .05: continue
        rect_s(d, 540 - 420 * k, y - 85 * k, 540 + 420 * k, y + 85 * k, INK, 8, 1, WHITE, 70 + i, 1.5)
        if k < .9: continue
        tx(d, (150, y), lab, 52, INK, "bold", "lm")
        flip = int(t * 7 + i) % 2
        for j, (s, c, x) in enumerate((("SACH", GREEN, 700), ("JHOOTH", RED, 860))):
            ell_s(d, x, y, 74, 52, INK, 6, 1, c if flip == j else WHITE, 73 + j, 1)
            tx(d, (x, y), s, 30, WHITE if flip == j else c)
    pill(d, 540, 1380, "3 second... socho!", 52, INK, YEL, 76, back(seg(p, .7, .82)))


def v_question(img, d, t, dur):
    p = t / dur
    title(d, "Kiska switch girega?", INK, 80)
    board(d, t, [1, 1, 1, 1], 620, int(t * 5) % 4)
    plane(d, 540, 500 + 16 * math.sin(t * 4), .75, RED)
    for i, x in enumerate(XS):
        k = back(seg(p, .2 + i * .1, .35 + i * .1))
        if k > .05: tx(d, (x, 1330 + 12 * math.sin(t * 5 + i)), "?", int(120 * k), COLS[i], "mono")


def v_cell(img, d, t, dur):
    p = t / dur
    title(d, "Girega: cellular!", BLUE, 84)
    u = lever(p, .15, .27)
    board(d, t, [u, 1, 1, 1], 440, 0)
    spark(d, 200, 440 + 440, pop(t, .2 * dur, 6))
    for i, (lab, x, at) in enumerate((("call", 240, .38), ("SMS", 540, .52), ("mobile data", 840, .66))):
        k = back(seg(p, at, at + .13))
        if k <= .05: continue
        rect_s(d, x - 135 * k, 1140, x + 135 * k, 1430, INK, 7, 1, WHITE, 80 + i)
        if k < .9: continue
        if i == 0:
            d.arc([x - 70, 1180, x + 70, 1300], 20, 160, fill=INK, width=30)
        elif i == 1:
            rect_s(d, x - 72, 1180, x + 72, 1280, INK, 7, 1, YEL, 84)
            stroke(d, [(x - 72, 1180), (x, 1240), (x + 72, 1180)], INK, 6, 1, 1, 85)
        else:
            arrow_s(d, x - 32, 1290, x - 32, 1180, INK, 11, 1, 86)
            arrow_s(d, x + 32, 1180, x + 32, 1290, INK, 11, 1, 88)
        tx(d, (x, 1375), lab, 40, INK)
        cross_s(d, x, 1235, 68, RED, 15, seg(p, at + .08, at + .18))


def v_radios(img, d, t, dur):
    p = t / dur
    title(d, "Wi-Fi + Bluetooth bhi", GREEN, 80)
    board(d, t, [0, lever(p, .2, .32), lever(p, .45, .57), 1], 520)
    spark(d, 427, 520 + 440, pop(t, .25 * dur, 6), 6)
    spark(d, 654, 520 + 440, pop(t, .5 * dur, 6), 7)
    pill(d, 540, 1290, "aam taur par: by default OFF", 46, INK, YEL, 90, back(seg(p, .6, .74)))


def v_again(img, d, t, dur):
    p = t / dur
    title(d, "Par aap boss ho!", PURPLE, 84)
    w, b = lever(p, .25, .37, 0, 1), lever(p, .55, .67, 0, 1)
    board(d, t, [0, w, b, 1], 440)
    # finger pushing each lever back up
    if .12 < p < .78:
        q = ease_io(seg(p, .4, .52))
        fx = 427 + 227 * q
        u = w if p < .46 else b
        fy = 440 + 440 - 210 * clamp(u) + 40
        stroke(d, [(fx + 130, fy + 230), (fx + 20, fy + 30)], INK, 86, 1, 1, 95)
        stroke(d, [(fx + 130, fy + 230), (fx + 20, fy + 30)], (245, 200, 165), 66, 1, 1, 95)
    plane(d, 200, 1270, .7, RED)
    tx(d, (200, 1390), "plane mode: ON", 44, RED, "ink")
    pill(d, 660, 1230, "earbuds chalu", 46, WHITE, PURPLE, 96, back(seg(p, .65, .78)))
    pill(d, 660, 1360, "Wi-Fi chalu", 46, WHITE, GREEN, 97, back(seg(p, .42, .55)))


def satellite(d, x, y, seed):
    for sx in (-1, 1):
        rect_s(d, x + sx * 45 - 32, y - 24, x + sx * 45 + 32, y + 24, INK, 5, 1, BLUE, seed, 1)
    rect_s(d, x - 24, y - 30, x + 24, y + 30, INK, 6, 1, YEL, seed + 1, 1)


def v_gps(img, d, t, dur):
    p = t / dur
    title(d, "GPS: sirf sunta hai", ORANGE, 82)
    sats = [(180, 520), (540, 470), (900, 540)]
    for i, (x, y) in enumerate(sats):
        y += 12 * math.sin(t * 3 + i)
        satellite(d, x, y, 100 + i * 3)
        for j in range(4):
            f = (t * .8 + j / 4 + i * .1) % 1
            px, py = x + (540 - x) * f, y + 60 + (860 - y - 60) * f
            d.ellipse([px - 13, py - 13, px + 13, py + 13], fill=ORANGE, outline=INK, width=3)
    rect_s(d, 390, 870, 690, 1290, INK, 9, 1, WHITE, 110, 1.5)
    stroke(d, [(490, 900), (590, 900)], INK, 8)
    for k in range(3):
        stroke(d, [(400, 990 + k * 120), (680, 950 + k * 120)], (215, 208, 190), 12, 1, 1, 111 + k)
    bob = 10 * abs(math.sin(t * 5))
    d.polygon([(505, 1085 - bob), (575, 1085 - bob), (540, 1150 - bob)], fill=RED)
    d.ellipse([495, 1015 - bob, 585, 1105 - bob], fill=RED, outline=INK, width=5)
    d.ellipse([522, 1042 - bob, 558, 1078 - bob], fill=WHITE)
    pill(d, 210, 1070, "GPS ON", 42, WHITE, GREEN, 114, back(seg(p, .2, .35)))
    pill(d, 870, 1070, "aksar", 46, INK, YEL, 115, back(seg(p, .35, .5)))
    pill(d, 540, 1380, "phone ko kuch bhejna nahi padta", 42, INK, WHITE, 116, back(seg(p, .55, .7)))


def v_varies(img, d, t, dur):
    p = t / dur
    title(d, "Har phone alag!", RED, 86)
    states = [("phone A", [0, 0, 0, 1], .05), ("phone B", [0, 0, 1, 1], .25), ("phone C", [0, 1, 1, 1], .45)]
    for i, (name, st, at) in enumerate(states):
        cx = 220 + i * 320
        k = back(seg(p, at, at + .14))
        if k <= .05: continue
        rect_s(d, cx - 135 * k, 500, cx + 135 * k, 1190, INK, 9, 1, WHITE, 120 + i, 1.5)
        if k < .9: continue
        tx(d, (cx, 570), name, 44, INK)
        for j in range(4):
            y = 680 + j * 130
            tx(d, (cx, y - 34), NAMES[j], 32, GRAY, "ink")
            on = st[j]
            d.rounded_rectangle([cx - 62, y - 5, cx + 62, y + 55], radius=30, fill=GREEN if on else (210, 205, 195), outline=INK, width=5)
            kx = cx + (32 if on else -32)
            d.ellipse([kx - 25, y, kx + 25, y + 50], fill=WHITE, outline=INK, width=4)
    pill(d, 540, 1270, "(example, settings pe depend)", 40, INK, WHITE, 124, back(seg(p, .55, .68)))
    pill(d, 540, 1390, "apna quick panel check karo", 46, INK, YEL, 125, back(seg(p, .68, .8)))


def v_flight(img, d, t, dur):
    p = t / dur
    title(d, "Flight mein?", BLUE, 90)
    d.rounded_rectangle([290, 450, 790, 1050], radius=220, fill=(170, 215, 255), outline=INK, width=16)
    for i in range(3):
        x = 330 + (i * 190 - t * 90) % 420
        y = 600 + i * 150
        for dx, r in ((-35, 30), (0, 45), (38, 28)):
            d.ellipse([x + dx - r, y - r, x + dx + r, y + r], fill=WHITE)
    plane(d, 540, 760 + 14 * math.sin(t * 3), .9, RED)
    d.rounded_rectangle([290, 450, 790, 1050], radius=220, outline=INK, width=16)
    pill(d, 540, 1170, "crew ke instructions pehle", 50, INK, YEL, 130, back(seg(p, .2, .35)))
    rect_s(d, 280, 1290, 760, 1420, INK, 8, 1, WHITE, 131, 1.5)
    d.rectangle([760, 1325, 790, 1385], fill=INK)
    d.rectangle([295, 1305, 295 + 450 * (.35 + .55 * ease_out(seg(p, .45, .9))), 1405], fill=GREEN)
    tx(d, (520, 1355), "battery bhi bachti", 40, INK)


def v_payoff(img, d, t, dur):
    p = t / dur
    title(d, "Quiz ka jawab!", INK, 86)
    rows = [("cellular", "BAND", RED, .05), ("Wi-Fi / Bluetooth", "aapki marzi", GREEN, .28), ("GPS", "aksar chalu", ORANGE, .52)]
    for i, (lab, ans, c, at) in enumerate(rows):
        y = 580 + i * 260
        k = back(seg(p, at, at + .13))
        if k <= .05: continue
        rect_s(d, 540 - 410 * k, y - 100 * k, 540 + 410 * k, y + 100 * k, INK, 8, 1, WHITE, 140 + i, 1.5)
        if k < .9: continue
        tx(d, (540, y - 42), lab, 44, INK)
        tx(d, (540, y + 38), ans, 64, c)
        if i == 0: cross_s(d, 195, y, 45, RED, 15, seg(p, at + .1, at + .2))
        else: check_s(d, 195, y, 42, c, 16, seg(p, at + .1, at + .2))
    pill(d, 540, 1385, "\"sab kuch band\" = JHOOTH!", 50, WHITE, RED, 144, back(seg(p, .7, .82)))
    if p > .72: confetti(d, t - .72 * dur)


def v_end(img, d, t, dur):
    tx(d, (540, 345), "Kal ka topic", 78, GRAY, "ink")
    tx(d, (540, 465), "Portrait mode", 90, RED)
    rect_s(d, 250, 560, 830, 1100, INK, 10, 1, WHITE, 150, 1.5)
    u = .5 - .5 * math.cos(t * 2.2)
    bg = Image.new("RGB", (540, 500), (170, 215, 255)); b = ImageDraw.Draw(bg)
    for i in range(5):
        x = 30 + i * 120
        b.rectangle([x - 14, 300, x + 14, 500], fill=(140, 100, 70))
        b.ellipse([x - 65, 190, x + 65, 340], fill=GREEN)
    b.ellipse([400, 40, 490, 130], fill=YEL)
    bg = bg.filter(ImageFilter.GaussianBlur(14 * u))
    img.paste(bg, (270, 580)); d = ImageDraw.Draw(img)
    d.ellipse([465, 720, 615, 870], fill=(245, 200, 165), outline=INK, width=7)
    d.pieslice([390, 870, 690, 1270], 180, 360, fill=BLUE, outline=INK, width=7)
    for x in (505, 575): d.ellipse([x - 9, 780, x + 9, 798], fill=INK)
    d.arc([505, 790, 575, 840], 20, 160, fill=INK, width=6)
    tx(d, (540, 1185), "background blur", 60, INK)
    tx(d, (540, 1260), "kaise hota hai?", 60, GREEN)
    bs = 1 + .06 * math.sin(t * 8); w2, h2 = 320 * bs, 100 * bs
    d.rounded_rectangle([540 - w2 / 2, 1390 - h2 / 2, 540 + w2 / 2, 1390 + h2 / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1390), "follow", int(62 * bs), WHITE)


VIS = {"hook": v_hook, "question": v_question, "cell": v_cell, "radios": v_radios, "again": v_again,
       "gps": v_gps, "varies": v_varies, "flight": v_flight, "payoff": v_payoff, "end": v_end}
