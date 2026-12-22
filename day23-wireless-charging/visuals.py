"""Day 23 visuals: how wireless charging works with no wire.
New technique: magic-curtain X-ray reveal (a curtain slides away to show the hidden coil) plus
breathing magnetic field loops whose arrows flip with the alternating current."""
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

PURPLE = (130, 90, 200)
CURT = (196, 44, 60)


def curtains(d, t, opn):
    """Stage curtains; opn 0 = closed, 1 = fully open (slim side drapes remain)."""
    edge = 540 - (540 - 100) * ease_io(opn)
    for side in (0, 1):
        for i in range(6):
            a, b = 40 + (edge - 40) * i / 6, 40 + (edge - 40) * (i + 1) / 6
            sway = 8 * math.sin(t * 3 + i) * (i + 1) / 6
            if side: a, b = 1080 - b, 1080 - a
            d.polygon([(a, 560), (b, 560), (b + sway, 1440), (a + sway, 1440)], fill=CURT if i % 2 else (170, 32, 50), outline=INK)
    d.rounded_rectangle([40, 535, 1040, 585], radius=18, fill=YEL, outline=INK, width=6)


def sparkle(d, x, y, r, col=YEL):
    d.polygon([(x, y - r), (x + r * .25, y - r * .25), (x + r, y), (x + r * .25, y + r * .25), (x, y + r),
               (x - r * .25, y + r * .25), (x - r, y), (x - r * .25, y - r * .25)], fill=col, outline=INK)


def pad(d, cx, cy, rx=270, plug=True):
    if plug:
        stroke(d, [(cx - rx, cy + 10), (cx - rx - 70, cy + 60), (60, cy + 65)], INK, 16)
    d.ellipse([cx - rx, cy - 40, cx + rx, cy + 80], fill=DARK, outline=INK, width=7)
    d.ellipse([cx - rx, cy - 65, cx + rx, cy + 45], fill=(90, 94, 110), outline=INK, width=7)


def phone_flat(d, cx, cy, w=380, level=None):
    d.rounded_rectangle([cx - w / 2, cy - 45, cx + w / 2, cy + 45], radius=30, fill=SKY, outline=INK, width=8)
    if level is not None: tx(d, (cx, cy), "%d%%" % level, 52, INK, "mono")


def coil_top(d, t, cx, cy, r, direction=0.0, col=ORANGE, prog=1.0, dots=True):
    """Spiral seen from above; dots ride it."""
    pts = []
    for i in range(241):
        a = i / 240 * 4 * 2 * math.pi
        rr = r * (.28 + .72 * i / 240)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    stroke(d, pts, INK, 24, prog, .8, 120)
    stroke(d, pts, col, 14, prog, .8, 120)
    if dots and prog >= 1:
        for k in range(14):
            x, y = pts[int(((k / 14 + direction) % 1) * 240)]
            d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=YEL, outline=INK, width=4)


def loops(d, t, cx, cy, strength, sign, n=3, col=PURPLE, rise=1.0):
    """Magnetic field loops around a flat coil seen from the side."""
    for k in range(1, n + 1):
        w, h = 75 * k * (.6 + .4 * strength), 95 * k * (.6 + .4 * strength) * rise
        wd = max(3, int(12 * strength) - k)
        for side in (-1, 1):
            x = cx + side * (w * .9 + 20)
            d.ellipse([x - w, cy - h, x + w, cy + h], outline=col, width=wd)
            ax, up = x + side * w, -1 if sign > 0 else 1
            d.polygon([(ax, cy + up * 30), (ax - 20, cy - up * 12), (ax + 20, cy - up * 12)], fill=col, outline=INK)


def coil_side(d, cx, cy, w=300, col=ORANGE):
    d.rounded_rectangle([cx - w / 2 - 20, cy - 8, cx + w / 2 + 20, cy + 34], radius=14, fill=DARK, outline=INK, width=4)
    for i in range(9):
        x = cx - w / 2 + i * w / 8
        d.ellipse([x - 20, cy - 24, x + 20, cy + 16], fill=col, outline=INK, width=4)


def v_hook(img, d, t, dur):
    p = t / dur
    title(d, "Jaadu dekho!", 86, PURPLE)
    hl(img, (270, 405, 810, 490), YEL, 230); tx(d, (540, 447), "bina taar charge", 56, RED)
    land = ease_io(seg(p, .15, .5))
    py = 700 + 380 * land + (0 if land >= 1 else 14 * math.sin(t * 6))
    pad(d, 540, 1160, 270)
    lv = 20 + int(seg(p, .52, 1) * 30)
    phone_flat(d, 540, py, 400, lv)
    wx, wy = 790 - 30 * math.sin(t * 7), 780
    if p < .6:
        stroke(d, [(wx + 130, wy - 130), (wx, wy)], INK, 24); stroke(d, [(wx + 30, wy - 30), (wx, wy)], WHITE, 14)
        sparkle(d, wx - 15, wy + 15, 40 + 10 * math.sin(t * 15))
    if p > .5:
        for i in range(10):
            a = i * .628 + t
            r = 230 + 90 * ((t * 1.5 + i * .13) % 1)
            sparkle(d, 540 + r * 1.25 * math.cos(a), 1050 + r * .75 * math.sin(a), 28)
        bolt(d, 540, 900, 1.8 + .2 * math.sin(t * 10))
    curtains(d, t, seg(p, 0, .16))
    pill(d, 540, 1360, "taar? ZERO!", 58, WHITE, RED, back(seg(p, .62, .76)))


def v_question(img, d, t, dur):
    p = t / dur
    title(d, "Gap paar kaise?", 82)
    phone_flat(d, 540, 640, 440)
    pad(d, 540, 1150, 290)
    for i in range(14):
        x = 270 + (i * 137 + t * 60) % 540; y = 760 + (i * 83) % 270
        ell_s(d, x, y + 10 * math.sin(t * 3 + i), 9, 9, BLUE, 4, 1, None, 130 + i, 1)
    stroke(d, [(200, 700), (200, 1090)], RED, 9)
    for yy, s in ((700, -1), (1090, 1)):
        d.polygon([(200, yy + s * 8), (174, yy - s * 34), (226, yy - s * 34)], fill=RED)
    pill(d, 190, 890, "gap", 56, WHITE, RED)
    k = (t * 1.1) % 1
    y = 1080 - 340 * math.sin(math.pi * k)
    bolt(d, 540, y, 1.7)
    for i, (x, yy) in enumerate(((760, 860), (880, 1000), (840, 520))):
        kk = back(seg(p, .15 + i * .15, .3 + i * .15))
        if kk > .1: tx(d, (x, yy + 12 * math.sin(t * 5 + i)), "?", int(140 * kk), PURPLE, "mono")
    pill(d, 540, 1360, "hawa mein bijli??", 52, INK, YEL, back(seg(p, .5, .65)))


def v_coil(img, d, t, dur):
    p = t / dur
    title(d, "Parda hatao...", 80, PURPLE)
    ell_s(d, 540, 960, 380, 380, INK, 10, 1, (90, 94, 110), 140, 1.5)
    coil_top(d, t, 540, 960, 310, t * .15, dots=False)
    curtains(d, t, seg(p, .12, .55))
    pill(d, 540, 960, "gol COIL!", 54, WHITE, ORANGE, back(seg(p, .58, .7)))
    pill(d, 540, 1400, "pad ke andar, chhupa hua", 46, INK, YEL, back(seg(p, .68, .8)))


def v_ac(img, d, t, dur):
    p = t / dur
    title(d, "Current: aage-peeche!", 72, ORANGE)
    swing = .09 * math.sin(t * 6)
    coil_top(d, t, 540, 805, 250, swing)
    fwd = math.cos(t * 6) > 0
    pill(d, 540, 470, "AAGE  >>>" if fwd else "<<<  PEECHE", 54, WHITE, GREEN if fwd else RED)
    d.rounded_rectangle([80, 1105, 1000, 1310], radius=16, fill=WHITE, outline=INK, width=6)
    stroke(d, [(100, 1205), (980, 1205)], GRAY, 4)
    stroke(d, [(x, 1205 - 80 * math.sin(x / 55 - t * 6)) for x in range(100, 981, 12)], BLUE, 10, 1, 1, 141)
    pill(d, 540, 1385, "AC = alternating current", 46, INK, YEL, back(seg(p, .3, .45)))


def v_field(img, d, t, dur):
    p = t / dur
    title(d, "Badalta magnetic field", 70, PURPLE)
    s = math.sin(t * 4.5)
    grow = ease_out(seg(p, .02, .3))
    loops(d, t, 540, 960, (.25 + .75 * abs(s)) * max(.2, grow), s, 3)
    coil_side(d, 540, 960)
    # compass flips with the field
    ell_s(d, 540, 530, 85, 85, INK, 8, 1, WHITE, 142)
    a = -math.pi / 2 + (0 if s > 0 else math.pi) + .25 * math.sin(t * 20)
    stroke(d, [(540, 530), (540 + 65 * math.cos(a), 530 + 65 * math.sin(a))], RED, 14)
    stroke(d, [(540, 530), (540 - 65 * math.cos(a), 530 - 65 * math.sin(a))], BLUE, 14)
    tx(d, (750, 530), "compass", 40, GRAY, "ink")
    pill(d, 540, 1340, "upar tak failta hai", 50, WHITE, PURPLE, back(seg(p, .45, .6)))


def v_induce(img, d, t, dur):
    p = t / dur
    title(d, "Phone ne pakda!", 82, GREEN)
    s = math.sin(t * 4.5)
    y = 740 - 60 * (1 - ease_io(seg(p, 0, .3)))
    loops(d, t, 540, 1070, .4 + .6 * abs(s), s, 3, PURPLE, 1.1)
    coil_side(d, 540, 1070)
    d.rounded_rectangle([260, y - 110, 820, y + 70], radius=40, fill=SKY, outline=INK, width=8)
    tx(d, (540, y - 65), "phone", 44, BLUE, "ink")
    coil_side(d, 540, y + 25, 300, GREEN if p > .4 else GRAY)
    if p > .4:
        for i in range(8):
            x = 390 + ((i / 8 + .12 * math.sin(t * 9)) % 1) * 300
            d.ellipse([x - 12, y - 16, x + 12, y + 8], fill=YEL, outline=INK, width=4)
        bolt(d, 900, y - 20, 1.3 + .2 * math.sin(t * 12))
    pill(d, 540, 470, "current paida!", 44, WHITE, GREEN, back(seg(p, .45, .6)))
    pill(d, 540, 1400, "ise kehte hain: induction", 46, INK, YEL, back(seg(p, .65, .78)))


def v_dc(img, d, t, dur):
    p = t / dur
    title(d, "AC se DC", 86)
    for y0, lab, col in ((470, "AC (aage-peeche)", RED), (870, "DC (ek hi taraf)", GREEN)):
        d.rounded_rectangle([80, y0, 700, y0 + 230], radius=16, fill=WHITE, outline=INK, width=6)
        tx(d, (390, y0 + 35), lab, 38, col, "ink")
    stroke(d, [(x, 605 - 60 * math.sin(x / 40 - t * 8)) for x in range(100, 681, 10)], RED, 10, 1, 1, 143)
    stroke(d, [(100, 1005), (680, 1005)], GREEN, 14, seg(p, .3, .55), 1, 144)
    for i in range(5):
        x = 100 + ((t * .5 + i / 5) % 1) * 560
        if p > .5: d.polygon([(x + 30, 1005), (x, 982), (x, 1028)], fill=YEL, outline=INK)
    arrow_s(d, 390, 715, 390, 750, INK, 9)
    rect_s(d, 240, 755, 540, 850, INK, 7, 1, YEL, 145)
    tx(d, (390, 802), "circuit", 50)
    lv = .2 + .7 * ease_io(seg(p, .4, .95))
    d.rounded_rectangle([780, 560, 970, 1100], radius=26, fill=WHITE, outline=INK, width=9)
    d.rounded_rectangle([835, 525, 915, 562], radius=8, fill=DARK, outline=INK, width=4)
    d.rectangle([794, 1086 - 510 * lv, 956, 1086], fill=GREEN)
    tx(d, (875, 830), "%d%%" % (lv * 100), 56, INK, "mono")
    arrow_s(d, 705, 1005, 765, 1005, GREEN, 10, seg(p, .45, .6))
    pill(d, 540, 1290, "battery bhar rahi hai", 52, WHITE, GREEN, back(seg(p, .6, .75)))


def v_align(img, d, t, dur):
    p = t / dur
    title(d, "Seedha rakhna!", 82, RED)
    off = 270 * (ease_io(seg(p, .15, .4)) - ease_io(seg(p, .65, .85)))
    s = math.sin(t * 4.5)
    loops(d, t, 440, 1000, .4 + .6 * abs(s), s, 2)
    coil_side(d, 440, 1000, 260)
    x = 440 + off
    d.rounded_rectangle([x - 200, 720, x + 200, 830], radius=36, fill=SKY, outline=INK, width=8)
    coil_side(d, x, 805, 260, GREEN if off < 80 else GRAY)
    power = clamp(1 - off / 300, .1, 1)
    for i in range(5):
        on = i < round(power * 5)
        d.rectangle([330 + i * 85, 600 - i * 22, 390 + i * 85, 640], fill=(GREEN if power > .6 else RED) if on else WHITE, outline=INK, width=4)
    pill(d, 540, 450, "charging: tez" if power > .6 else "charging: kamzor", 48, WHITE, GREEN if power > .6 else RED)
    for i in range(4):
        f = (t * .9 + i / 4) % 1
        hx = 830 + i * 45
        stroke(d, [(hx + 14 * math.sin(f * 8 + k), 1110 - f * 110 - k * 22) for k in range(5)], ORANGE, 8, 1, 1, 150 + i)
    tx(d, (900, 1170), "heat", 52, ORANGE, "ink")
    pill(d, 540, 1360, "kuch energy heat banti hai", 46, INK, YEL, back(seg(p, .55, .7)))


def v_payoff(img, d, t, dur):
    p = t / dur
    title(d, "Jaadu ka raaz", 80, PURPLE)
    for i, (s, c, at) in enumerate((("Pad coil + AC", ORANGE, .02), ("Badalta field", PURPLE, .2), ("Phone coil: current", GREEN, .38))):
        k = back(seg(p, at, at + .13))
        if k <= .05: continue
        y = 500 + i * 230
        rect_s(d, 540 - 370 * k, y - 62 * k, 540 + 370 * k, y + 62 * k, INK, 8, 1, WHITE, 160 + i)
        tx(d, (540, y), s, int(56 * k), c)
        if i < 2: arrow_s(d, 540, y + 75, 540, y + 155, INK, 10, seg(p, at + .1, at + .18))
    pill(d, 540, 1270, "= SCIENCE!", 80, WHITE, RED, back(seg(p, .6, .74)))
    for i, x in enumerate((190, 890, 270, 820)):
        sparkle(d, x, 1140 + (i % 2) * 250, 36 + 10 * math.sin(t * 8 + i))
    if p > .62: confetti(d, t - .62 * dur)


def photo(img, cx, cy, ang, s):
    l = Image.new("RGBA", (260, 220), (0, 0, 0, 0)); ld = ImageDraw.Draw(l)
    ld.rounded_rectangle([5, 5, 254, 214], radius=14, fill=WHITE + (255,), outline=INK + (255,), width=7)
    ld.rectangle([25, 25, 235, 165], fill=SKY + (255,))
    ld.polygon([(25, 165), (100, 80), (150, 130), (180, 105), (235, 165)], fill=GREEN + (255,))
    ld.ellipse([175, 40, 215, 80], fill=YEL + (255,))
    paste_rot(img, l, (cx, cy), ang, s)


def v_end(img, d, t, dur):
    p = t / dur
    tx(d, (540, 350), "Kal ka topic", 76, GRAY, "ink")
    tx(d, (540, 460), "Deleted photo?", 82, RED)
    d.polygon([(380, 850), (700, 850), (660, 1150), (420, 1150)], fill=(200, 200, 206), outline=INK)
    stroke(d, [(380, 850), (700, 850), (660, 1150), (420, 1150), (380, 850)], INK, 9)
    for x in (470, 540, 610): stroke(d, [(x, 900), (x, 1100)], INK, 7)
    k = (t * .7) % 1
    if k < .75:
        photo(img, 540 + 150 * math.sin(k * 4), 600 + 260 * k / .75, k * 90, 1 - .45 * k)
        d = ImageDraw.Draw(img)
    else:
        tx(d, (540, 700), "gayab?", 70, PURPLE)
    stroke(d, [(360, 830), (720, 830)], INK, 18)
    tx(d, (540, 1250), "sach mein kahan jaati hai?", 56, INK)
    follow(d, t, 1390)


VIS = {"hook": v_hook, "question": v_question, "coil": v_coil, "ac": v_ac, "field": v_field,
       "induce": v_induce, "dc": v_dc, "align": v_align, "payoff": v_payoff, "end": v_end}
