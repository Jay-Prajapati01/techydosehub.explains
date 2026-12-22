"""Day 18 visuals: why the screen turns off during a call (proximity sensor).
New technique: synced split-screen (left = outside view with the head moving in and out, right = what the
screen does at that same instant) with a CRT-style power-off collapse."""
import math
from PIL import Image, ImageDraw
from engine import *

WHITE = (255, 255, 255)
SKIN = (240, 196, 160)
HAIR = (70, 50, 40)
DARK = (24, 26, 34)
PURPLE = (160, 70, 200)


def title(d, s, size=78, col=INK, y=360):
    while F(size).getlength(s) > 820: size -= 3
    tx(d, (540, y), s, size, col)


def pill(d, cx, cy, s, size=46, col=INK, fill=WHITE, seed=33, k=1.0):
    if k <= .05: return
    w = F(size).getlength(s) / 2 + 30
    rect_s(d, cx - w * k, cy - size * .85 * k, cx + w * k, cy + size * .85 * k, INK, 5, 1, fill, seed, 1.5)
    tx(d, (cx, cy), s, int(size * k), col)


def screen(d, cx, cy, w, h, off, seed=200):
    """Phone front. off 0 = call screen, 1 = black; in between it collapses like an old TV."""
    rect_s(d, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, INK, 9, 1, DARK, seed, 1.5)
    x0, x1, y0, y1 = cx - w / 2 + 18, cx + w / 2 - 18, cy - h / 2 + 60, cy + h / 2 - 25
    d.rounded_rectangle([cx - w * .13, cy - h / 2 + 22, cx + w * .13, cy - h / 2 + 36], radius=6, fill=GRAY)
    d.ellipse([cx + w * .2, cy - h / 2 + 18, cx + w * .2 + 22, cy - h / 2 + 40], fill=(90, 90, 120), outline=GRAY, width=3)
    mid = (y0 + y1) / 2
    if off < .5:
        hh = max(5, (y1 - y0) / 2 * (1 - off * 2))
        d.rectangle([x0, mid - hh, x1, mid + hh], fill=(206, 232, 255))
        if off < .08:
            s = w / 420
            tx(d, (cx, y0 + (y1 - y0) * .14), "call chal rahi hai", int(36 * s), BLUE)
            d.ellipse([cx - 60 * s, y0 + (y1 - y0) * .25, cx + 60 * s, y0 + (y1 - y0) * .25 + 120 * s], fill=BLUE, outline=INK, width=4)
            for i in range(6):
                bx = cx + (i % 3 - 1) * 105 * s; by = y0 + (y1 - y0) * (.58 + .16 * (i // 3))
                d.ellipse([bx - 36 * s, by - 36 * s, bx + 36 * s, by + 36 * s], fill=WHITE, outline=INK, width=3)
            d.ellipse([cx - 40 * s, y1 - 90 * s, cx + 40 * s, y1 - 10 * s], fill=RED, outline=INK, width=4)
    elif off < .97:
        ww = max(6, (x1 - x0) / 2 * (1 - (off - .5) * 2.1))
        d.rounded_rectangle([cx - ww, mid - 4, cx + ww, mid + 4], radius=4, fill=WHITE)


def head(d, cx, cy, s=1.0, flip=False):
    """Side head, ear towards the left (towards the phone)."""
    d.ellipse([cx - 150 * s, cy - 170 * s, cx + 150 * s, cy + 170 * s], fill=SKIN, outline=INK, width=7)
    d.chord([cx - 150 * s, cy - 170 * s, cx + 150 * s, cy + 170 * s], 195, 390, fill=HAIR, outline=INK, width=6)
    ex = cx - 95 * s
    d.ellipse([ex - 38 * s, cy - 52 * s, ex + 38 * s, cy + 52 * s], fill=SKIN, outline=INK, width=6)
    d.arc([ex - 20 * s, cy - 30 * s, ex + 20 * s, cy + 30 * s], 60, 300, fill=INK, width=5)


def side_phone(d, x, cy, h, seed=220):
    rect_s(d, x - 28, cy - h / 2, x + 28, cy + h / 2, INK, 7, 1, DARK, seed, 1.2)
    d.ellipse([x + 16, cy - h / 2 + 40, x + 42, cy - h / 2 + 66], fill=PURPLE, outline=INK, width=3)


def split(d, t, near, off, y0=480, y1=1240):
    """near 0..1 drives the left view, off 0..1 the right view."""
    rect_s(d, 70, y0, 525, y1, INK, 7, 1, WHITE, 230)
    rect_s(d, 555, y0, 1010, y1, INK, 7, 1, (255, 250, 222), 231)
    tx(d, (297, y0 + 50), "bahar", 48, BLUE, "ink")
    tx(d, (782, y0 + 50), "screen", 48, RED, "ink")
    cy = (y0 + y1) / 2 + 20
    side_phone(d, 135, cy, 420)
    hx = 380 - 118 * near
    head(d, hx, cy - 90, .85)
    lx = hx - .85 * 135
    for i in range(int((lx - 180) / 20)):
        d.line([(182 + i * 20, cy - 157), (190 + i * 20, cy - 157)], fill=PURPLE, width=6)
    tx(d, (297, y1 - 55), "paas!" if near > .7 else "door", 52, RED if near > .7 else GRAY)
    screen(d, 782, cy, 270, 500, off, 232)
    tx(d, (782, y1 - 55), "OFF" if off > .5 else "ON", 52, INK if off > .5 else GREEN)


def v_hook(img, d, t, dur):
    p = t / dur
    title(d, "Abhi try karo!", 92, RED)
    reach = ease_io(seg(p, .42, .72))
    screen(d, 540, 960, 430, 830, seg(p, .72, .84))
    hl(img, (250, 430, 830, 500), YEL, 180)
    tx(d, (540, 466), "call ke beech", 46, INK)
    # finger coming down towards the sensor
    fx, fy = 640 + 280 * (1 - reach), 560 - 10 * reach + 8 * math.sin(t * 6)
    d.line([(fx + 330, fy + 170), (fx, fy)], fill=INK, width=124, joint="curve")
    d.ellipse([fx - 62, fy - 62, fx + 62, fy + 62], fill=INK)
    d.line([(fx + 330, fy + 170), (fx, fy)], fill=SKIN, width=108)
    d.ellipse([fx - 54, fy - 54, fx + 54, fy + 54], fill=SKIN)
    d.ellipse([fx - 30, fy - 34, fx + 14, fy + 4], fill=(250, 225, 210), outline=INK, width=3)
    for i in range(3):
        r = 20 + (t * 60 + i * 20) % 60
        if p < .75: d.ellipse([637 - r, 584 - r, 637 + r, 584 + r], outline=RED, width=5)
    pill(d, 540, 1365, "zyaadatar phones mein", 44, INK, YEL, 240, back(seg(p, .2, .34)))


def v_question(img, d, t, dur):
    p = t / dur
    title(d, "Aankh nahi... pata kaise?", 72)
    near = ease_io(seg(p, .05, .35))
    split(d, t, near, seg(p, .32, .45), 450, 1170)
    for i, x in enumerate((200, 420, 660, 880)):
        k = back(seg(p, .48 + i * .08, .62 + i * .08))
        if k > .05: tx(d, (x, 1300 + 18 * math.sin(t * 5 + i)), "?", int(140 * k), (BLUE, RED, GREEN, PURPLE)[i], "mono")


def v_sensor(img, d, t, dur):
    p = t / dur
    title(d, "Chhupa hua jasoos", 80, BLUE)
    rect_s(d, 110, 520, 970, 1500 - 100, INK, 11, 1, DARK, 250, 2)
    d.rounded_rectangle([140, 640, 940, 1370], radius=20, fill=(206, 232, 255))
    d.rounded_rectangle([390, 565, 690, 605], radius=20, fill=(120, 120, 130))
    tx(d, (540, 700), "earpiece", 44, BLUE, "ink")
    arrow_s(d, 540, 675, 540, 615, BLUE, 7, seg(p, .15, .3), 251)
    for i in range(3):
        r = 30 + (t * 80 + i * 40) % 120
        if p > .4: d.ellipse([800 - r, 585 - r, 800 + r, 585 + r], outline=YEL, width=7)
    d.ellipse([772, 557, 828, 613], fill=PURPLE, outline=WHITE, width=5)
    k = back(seg(p, .45, .62))
    if k > .05:
        arrow_s(d, 700, 880, 790, 640, RED, 10, seg(p, .45, .65), 252)
        ell_s(d, 540, 1040, 290 * k, 180 * k, INK, 8, 1, WHITE, 253)
        tx(d, (540, 990), "proximity", int(80 * k), RED)
        tx(d, (540, 1085), "sensor", int(80 * k), RED)
    pill(d, 540, 1310, "proximity = nazdeeki", 44, INK, YEL, 254, back(seg(p, .7, .84)))


def v_ir(img, d, t, dur):
    p = t / dur
    title(d, "Invisible torch", 84, PURPLE)
    rect_s(d, 80, 560, 280, 1100, INK, 9, 1, DARK, 260)
    d.ellipse([205, 650, 285, 730], fill=PURPLE, outline=INK, width=5)
    tx(d, (180, 1150), "sensor", 46, INK, "ink")
    for row, dy in enumerate((-90, 0, 90)):
        for i in range(8):
            f = (t * .9 + i / 8 + row * .04) % 1
            x = 300 + 640 * f
            if x > 300 + 700 * seg(p, .08, .45): continue
            y = 690 + dy * f * 1.7
            d.line([(x, y), (x + 36, y + dy * .08)], fill=PURPLE, width=10)
    pill(d, 650, 530, "infrared (IR)", 52, WHITE, PURPLE, 261, back(seg(p, .2, .34)))
    k = back(seg(p, .55, .7))
    if k > .05:
        d.chord([330, 900, 770, 1180], 200, 340, fill=WHITE)
        stroke(d, [(350, 1020), (450, 950), (550, 925), (650, 950), (750, 1020)], INK, 8, 1, 1.5, 262)
        stroke(d, [(350, 1020), (450, 1090), (550, 1115), (650, 1090), (750, 1020)], INK, 8, 1, 1.5, 263)
        ell_s(d, 550, 1020, 70, 70, INK, 7, 1, BLUE, 264)
        d.ellipse([520, 990, 580, 1050], fill=INK)
        cross_s(d, 550, 1020, 130, RED, 18, seg(p, .65, .8))
    pill(d, 540, 1280, "aapki aankh ko nahi dikhti", 46, INK, WHITE, 265, back(seg(p, .65, .8)))


def v_bounce(img, d, t, dur):
    p = t / dur
    title(d, "Takra ke wapas!", 82, RED)
    near = ease_io(seg(p, .05, .4))
    hx = 1000 - 270 * near
    head(d, hx, 760, 1.25)
    side_phone(d, 110, 830, 620)
    wall = hx - 1.25 * 135
    for i in range(5):
        f = (t * .9 + i / 5) % 1
        x = 160 + (wall - 160) * f
        d.ellipse([x - 16, 620 + 90 * f - 16, x + 16, 620 + 90 * f + 16], fill=PURPLE)
        if p > .32:
            x = wall - (wall - 160) * f
            d.ellipse([x - 16, 800 + 90 * f - 16, x + 16, 800 + 90 * f + 16], fill=ORANGE, outline=INK, width=3)
    tx(d, (380, 560), "gayi", 46, PURPLE, "ink")
    if p > .32: tx(d, (380, 960), "lauti", 46, ORANGE, "ink")
    lvl = seg(p, .35, .65)
    rect_s(d, 200, 1140, 880, 1220, INK, 7, 1, WHITE, 270)
    d.rectangle([210, 1150, 210 + 660 * (.08 + .92 * lvl), 1210], fill=ORANGE)
    stroke(d, [(690, 1115), (690, 1245)], RED, 9, 1, 1, 271)
    tx(d, (540, 1085), "wapas aayi light", 44, INK, "ink")
    pill(d, 540, 1345, "kuch PAAS hai!", 62, WHITE, RED, 272, back(seg(p, .65, .8)))


def v_off(img, d, t, dur):
    p = t / dur
    title(d, "Screen: band / chalu", 74)
    near = ease_io(seg(p, .04, .22)) - ease_io(seg(p, .55, .75))
    off = seg(p, .2, .32) if p < .6 else 1 - seg(p, .68, .8)
    split(d, t, near, off, 480, 1240)
    if .28 < p < .6: pill(d, 540, 1350, "kaan paas = screen OFF", 50, WHITE, INK, 280, back(seg(p, .28, .4)))
    if p > .75: pill(d, 540, 1350, "kaan door = screen ON", 50, WHITE, GREEN, 281, back(seg(p, .75, .87)))


def v_other(img, d, t, dur):
    p = t / dur
    title(d, "Har phone same nahi", 76, BLUE)
    screen(d, 220, 830, 250, 560, 0, 290)
    for i in range(5):
        r = 40 + (t * 160 + i * 70) % 350
        if r < 350 * seg(p, .1, .4) + 40:
            d.arc([270 - r, 590 - r, 270 + r, 590 + r], -40, 50, fill=BLUE, width=9)
    pill(d, 750, 600, "ultrasonic sound", 44, WHITE, BLUE, 291, back(seg(p, .15, .3)))
    tx(d, (750, 690), "(sunai nahi deti)", 40, GRAY, "ink")
    pts = [(520 + i * 9, 830 + 70 * math.sin(i * .7 - t * 9) * math.sin(math.pi * i / 52)) for i in range(int(53 * seg(p, .2, .5)))]
    if len(pts) > 1: d.line(pts, fill=BLUE, width=8, joint="curve")
    k = back(seg(p, .55, .7))
    if k > .05:
        rect_s(d, 540 - 380 * k, 1150, 540 + 380 * k, 1340, INK, 7, 1, YEL, 292)
        if k > .9:
            tx(d, (540, 1205), "ya doosre tareeke", 54, INK)
            tx(d, (540, 1285), "phone model pe depend", 42, INK, "ink")


def v_why(img, d, t, dur):
    p = t / dur
    title(d, "Fayda kya?", 92, GREEN)
    rect_s(d, 80, 470, 1000, 900, INK, 7, 1, WHITE, 300)
    screen(d, 270, 685, 200, 370, seg(p, .35, .45), 301)
    cx = 640 - 240 * ease_io(seg(p, .05, .3))
    d.ellipse([cx - 40, 560, cx + 260, 830], fill=SKIN, outline=INK, width=7)
    d.ellipse([cx + 10, 700, cx + 80, 745], fill=(245, 150, 140))
    tx(d, (cx + 130, 650), "gaal", 46, INK, "ink")
    pill(d, 800, 540, "mute? cut?", 42, RED, WHITE, 302, back(seg(p, .15, .28)))
    if p > .4:
        cross_s(d, 800, 540, 65, RED, 14, seg(p, .42, .52))
        pill(d, 690, 840, "galat touch band!", 42, WHITE, GREEN, 303, back(seg(p, .42, .55)))
    k = back(seg(p, .55, .68))
    if k > .05:
        rect_s(d, 180, 1010, 800, 1250, INK, 10, 1, WHITE, 304)
        d.rectangle([800, 1085, 845, 1175], fill=INK)
        for i in range(int(5 * seg(p, .58, .92) + .001)):
            d.rounded_rectangle([205 + i * 118, 1035, 305 + i * 118, 1225], radius=12, fill=GREEN)
        pill(d, 540, 1350, "battery bhi bachti hai", 50, INK, YEL, 305, k)


def v_payoff(img, d, t, dur):
    p = t / dur
    title(d, "Poora formula", 82)
    for i, (s, c, y, at) in enumerate((("light bheji", PURPLE, 520, 0), ("takra ke lauti", ORANGE, 760, .2),
                                       ("screen OFF", INK, 1000, .42))):
        k = back(seg(p, at, at + .14))
        if k <= .05: continue
        rect_s(d, 540 - 360 * k, y - 75 * k, 540 + 360 * k, y + 75 * k, INK, 8, 1, WHITE, 310 + i)
        tx(d, (540, y), s, int(68 * k), c)
        if i: arrow_s(d, 540, y - 162, 540, y - 90, RED, 10, seg(p, at, at + .1), 320 + i)
    pill(d, 540, 1270, "simple!", 100, WHITE, GREEN, 325, back(seg(p, .7, .84)))
    if p > .7: confetti(d, t - .7 * dur)


def v_end(img, d, t, dur):
    p = t / dur
    tx(d, (540, 350), "Kal ka topic", 80, GRAY, "ink")
    tx(d, (540, 470), "Auto-rotate", 100, RED)
    ang = 90 * ease_io(seg((t * .6) % 2, .35, .75)) - 90 * ease_io(seg((t * .6) % 2, 1.35, 1.75))
    lay = Image.new("RGBA", (600, 600), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle([180, 70, 420, 530], radius=36, fill=DARK, outline=INK, width=9)
    ld.rounded_rectangle([196, 115, 404, 505], radius=12, fill=(206, 232, 255))
    ld.polygon([(215, 370), (285, 260), (345, 370)], fill=GREEN)
    ld.ellipse([330, 190, 375, 235], fill=YEL, outline=INK, width=3)
    paste_rot(img, lay, (540, 830), ang)
    d = ImageDraw.Draw(img)
    for a in (20, 200):
        d.arc([240, 530, 840, 1130], a, a + 60, fill=BLUE, width=10)
    tx(d, (540, 1180), "screen khud kaise ghoomti hai?", 52, INK)
    bs = 1 + .06 * math.sin(t * 8); w2, h2 = 320 * bs, 100 * bs
    d.rounded_rectangle([540 - w2 / 2, 1330 - h2 / 2, 540 + w2 / 2, 1330 + h2 / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1330), "follow", int(62 * bs), WHITE)


ORANGE = (240, 150, 40)
VIS = {"hook": v_hook, "question": v_question, "sensor": v_sensor, "ir": v_ir, "bounce": v_bounce,
       "off": v_off, "other": v_other, "why": v_why, "payoff": v_payoff, "end": v_end}
