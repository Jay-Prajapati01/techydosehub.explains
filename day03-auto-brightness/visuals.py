"""Day 3 visuals (whiteboard style): how auto-brightness works.
New technique this episode: live dial gauge + screens whose brightness follows the light level."""
import math
from PIL import Image, ImageDraw
from engine import *

def lerp(a, b, k): return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))
def screen_col(k): return lerp((40, 44, 60), (255, 252, 215), clamp(k))

def phone(d, cx, cy, w, h, k=1.0, seed=200):
    rect_s(d, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, INK, 9, 1, (255, 255, 255), seed, 2)
    d.rounded_rectangle([cx - w / 2 + 22, cy - h / 2 + 44, cx + w / 2 - 22, cy + h / 2 - 44], radius=12, fill=screen_col(k))
    d.rounded_rectangle([cx - 30, cy - h / 2 + 16, cx + 30, cy - h / 2 + 28], radius=6, fill=INK)

def sun(d, x, y, r, t, seed=40):
    d.ellipse([x - r, y - r, x + r, y + r], fill=YEL, outline=INK, width=6)
    for k in range(12):
        a = k * math.pi / 6 + t * 1.2
        stroke(d, [(x + r * 1.3 * math.cos(a), y + r * 1.3 * math.sin(a)), (x + r * 1.8 * math.cos(a), y + r * 1.8 * math.sin(a))], YEL, 9, 1, 1.5, seed + k)

def stamp(label, size, col=RED):
    f = F(size); w = int(f.getlength(label)) + 80; h = int(size * 1.7)
    l = Image.new("RGBA", (w, h), (0, 0, 0, 0)); dd = ImageDraw.Draw(l)
    dd.rounded_rectangle([4, 4, w - 5, h - 5], radius=22, fill=YEL + (255,), outline=col + (255,), width=8)
    dd.text((w / 2, h / 2), label, font=f, fill=col + (255,), anchor="mm")
    return l

def gauge(d, cx, cy, r, val, label, seed=70):
    d.pieslice([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=(255, 255, 255), outline=INK, width=7)
    for i, c in enumerate([(70, 70, 110), GREEN, YEL, RED]):
        d.arc([cx - r + 14, cy - r + 14, cx + r - 14, cy + r - 14], 180 + i * 45, 180 + (i + 1) * 45, fill=c, width=18)
    a = math.pi * (1 + clamp(val))
    stroke(d, [(cx, cy), (cx + (r - 30) * math.cos(a), cy + (r - 30) * math.sin(a))], INK, 10, 1, 1, seed)
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=INK)
    tx(d, (cx, cy + 56), label, 46, INK, "ink")

def eye(d, x, y, s, look=0.0, seed=90):
    ell_s(d, x, y, 90 * s, 52 * s, INK, 8, 1, (255, 255, 255), seed, 1.5)
    d.ellipse([x - 30 * s + look * 30 * s, y - 30 * s, x + 30 * s + look * 30 * s, y + 30 * s], fill=BLUE, outline=INK, width=5)
    d.ellipse([x - 12 * s + look * 30 * s, y - 12 * s, x + 12 * s + look * 30 * s, y + 12 * s], fill=INK)

def hand(d, cx, cy, s):
    skin = (247, 205, 160)
    d.rounded_rectangle([cx - 150 * s, cy - 90 * s, cx + 150 * s, cy + 90 * s], radius=int(60 * s), fill=skin, outline=INK, width=7)
    for i in range(4):
        x = cx - 120 * s + i * 80 * s
        d.rounded_rectangle([x, cy + 60 * s, x + 62 * s, cy + 190 * s], radius=int(30 * s), fill=skin, outline=INK, width=7)
    d.rounded_rectangle([cx - 190 * s, cy - 10 * s, cx - 110 * s, cy + 110 * s], radius=int(36 * s), fill=skin, outline=INK, width=7)

# ------------------------------------------------------------------ scenes
def v_hook(img, d, t, dur):
    tx(d, (540, 305), "Haath rakho,", 90)
    hl(img, (180, 385, 900, 545), YEL, 230)
    tx(d, (540, 465), "screen dim!", 110 * min(1, back(t * 3)), RED)
    cover = ease_io(seg(t, 0.9, 1.7)) * (1 - ease_io(seg(t, 3.6, 4.4)))
    cx, cy = 540, 1010
    phone(d, cx, cy, 380, 660, 1 - 0.85 * cover, 210)
    d.ellipse([cx + 90, cy - 300, cx + 112, cy - 278], fill=(60, 60, 80))
    hy = cy - 430 - 500 * (1 - cover)
    if cover > 0.02: hand(d, cx + 10, hy + 60, 1.0)
    if t > 2.1:
        k = back(seg(t, 2.1, 2.7))
        eye(d, 190, 620, 0.9 * k, math.sin(t * 2) * .4, 91)
        tx(d, (190, 710), "chhoti aankh", int(40 * k), BLUE, "ink")
        arrow_s(d, 280, 650, cx + 70, cy - 300, BLUE, 8, seg(t, 2.4, 3.0), 92)

def v_question(img, d, t, dur):
    tx(d, (540, 310), "Chhoti aankh,", 90)
    hl(img, (110, 385, 970, 545), YEL, 230)
    tx(d, (540, 465), "roshni kaise naapi?", 84 * min(1, back(t * 3)), RED)
    sun(d, 220, 880, 80, t)
    eye(d, 790, 1100, 1.2, math.sin(t * 2) * .3, 100)
    for i in range(4):
        q = (t * 1.2 + i / 4) % 1.0
        x = 330 + q * 360; y = 920 + q * 170
        d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=YEL, outline=INK, width=3)
    tx(d, (790, 1010), "?", 150 + int(12 * math.sin(t * 6)), BLUE)
    tx(d, (540, 1320), "andar kya hota hai?", 54, INK, "ink")

def v_sensor(img, d, t, dur):
    p = t / dur
    tx(d, (540, 320), "Chhupa sensor", 90, RED)
    cx, cy = 540, 1110
    phone(d, cx, cy, 400, 700, 1.0, 230)
    d.ellipse([cx + 100, cy - 332, cx + 124, cy - 308], fill=INK)
    if p > .25:
        k = ease_out(seg(p, .25, .45))
        R = int(150 * k)
        d.ellipse([cx + 112 - R, cy - 320 - R - 160, cx + 112 + R, cy - 320 + R - 160], fill=(255, 255, 255), outline=INK, width=8)
        stroke(d, [(cx + 112, cy - 320), (cx + 112 - 20, cy - 320 - 160 + R * .8)], INK, 5, 1, 1, 231)
        if k > .95:
            d.ellipse([cx + 112 - 34, cy - 480 - 34, cx + 112 + 34, cy - 480 + 34], fill=YEL, outline=INK, width=6)
            tx(d, (cx + 112, cy - 480), "~", 40, INK)
            tx(d, (cx + 112, cy - 700), "ambient light sensor", 44, GREEN, "ink")
    if p > .55:
        arrow_s(d, cx - 230, cy - 400, cx - 30, cy - 320, BLUE, 7, seg(p, .55, .7), 232)
        tx(d, (cx - 300, cy - 440), "camera", 44, BLUE, "ink")
    if p > .75: tx(d, (540, 1560), "chhota sa, par kaam ka", 52, INK, "ink")

def v_photodiode(img, d, t, dur):
    p = t / dur
    tx(d, (540, 320), "Photodiode", 96, RED)
    lvl = 0.5 + 0.5 * math.sin(t * 1.6 - 1.2)
    sun(d, 220, 640, 60 + 30 * lvl, t)
    for i in range(3):
        stroke(d, [(300, 700 + i * 60), (520, 880 + i * 40)], YEL, 5 + int(9 * lvl), 1, 1.5, 240 + i)
    rect_s(d, 500, 820, 740, 960, INK, 8, 1, (225, 235, 250), 245, 2)
    tx(d, (620, 890), "photodiode", 40, INK, "ink")
    arrow_s(d, 740, 890, 850, 890, BLUE, 8, 1, 246)
    rect_s(d, 860, 560, 960, 1180, INK, 7, 1, (255, 255, 255), 247)
    h = 600 * lvl
    d.rectangle([866, 1174 - h, 954, 1174], fill=lerp((120, 160, 230), (60, 200, 120), lvl))
    tx(d, (910, 520), "signal", 42, BLUE, "ink")
    gauge(d, 400, 1330, 190, lvl, "roshni")
    if p > .6: tx(d, (540, 1500), "zyada light = zyada signal", 52, INK, "ink")

def v_lux(img, d, t, dur):
    p = t / dur
    tx(d, (540, 310), "Naap = LUX", 96, RED)
    cols = [("andhera", 5, 0.08, (90, 90, 140)), ("kamra", 300, 0.38, (255, 190, 80)), ("dhoop", 50000, 1.0, YEL)]
    for i, (lab, val, rel, c) in enumerate(cols):
        x = 210 + i * 330
        k = ease_out(seg(p, .1 + i * .22, .35 + i * .22))
        rect_s(d, x - 100, 560, x + 100, 1240, INK, 7, 1, (255, 255, 255), 260 + i)
        d.rectangle([x - 92, 1232 - 660 * rel * k, x + 92, 1232], fill=c)
        n = int(val * k)
        tx(d, (x, 1320), format(n, ","), 50, INK)
        tx(d, (x, 1380), lab, 46, RED if i == 2 else GRAY, "ink")
        if i == 0:
            d.ellipse([x - 30, 470, x + 30, 530], fill=(235, 235, 245), outline=INK, width=5); d.ellipse([x - 8, 462, x + 40, 520], fill=PAPER)
        elif i == 1:
            d.ellipse([x - 28, 470, x + 28, 526], fill=YEL, outline=INK, width=5); d.rectangle([x - 12, 524, x + 12, 548], fill=GRAY)
        else:
            sun(d, x, 505, 26, t)
    tx(d, (540, 1480), "lux = roshni ki ginti", 50, BLUE, "ink")

def v_curve(img, d, t, dur):
    p = t / dur
    tx(d, (540, 310), "Curve = dimmer switch", 74)
    x0, y0, x1, y1 = 130, 1000, 950, 520
    stroke(d, [(x0, y0), (x0, y1 - 30)], INK, 8, 1, 1, 270); stroke(d, [(x0, y0), (x1 + 20, y0)], INK, 8, 1, 1, 271)
    tx(d, (540, 1050), "light (lux) ->", 42, GRAY, "ink"); tx(d, (240, 470), "brightness", 42, GRAY, "ink")
    pts = []
    for i in range(0, 101):
        u = i / 100; pts.append((x0 + (x1 - x0) * u, y0 - (y0 - y1) * (math.log10(1 + 999 * u) / 3)))
    prog = clamp(p * 1.6)
    n = max(2, int(len(pts) * prog))
    stroke(d, pts[:n], BLUE, 10, 1, 1, 272)
    u = clamp((math.sin(t * 1.5 - 1.2) + 1) / 2)
    dx, dy = x0 + (x1 - x0) * u, y0 - (y0 - y1) * (math.log10(1 + 999 * u) / 3)
    if p > .3:
        d.line([(dx, dy), (dx, y0)], fill=RED, width=5); d.line([(x0, dy), (dx, dy)], fill=RED, width=5)
        d.ellipse([dx - 16, dy - 16, dx + 16, dy + 16], fill=RED)
    k = math.log10(1 + 999 * u) / 3
    phone(d, 330, 1230, 200, 300, k, 273)
    sun(d, 790, 1230, 60 * (0.4 + 0.6 * u), t, 280)
    tx(d, (790, 1360), "dhoop" if u > .5 else "andhera", 46, RED if u > .5 else GRAY, "ink")

def v_why(img, d, t, dur):
    p = t / dur
    tx(d, (540, 310), "Kyun zaroori?", 92)
    d.rectangle([0, 430, 540, 1420], fill=(40, 44, 70)); d.rectangle([540, 430, 1080, 1420], fill=(205, 232, 255))
    d.line([(540, 430), (540, 1420)], fill=INK, width=8)
    tx(d, (270, 510), "raat", 56, (255, 255, 255), "ink"); tx(d, (810, 510), "dhoop", 56, INK, "ink")
    phone(d, 270, 940, 240, 420, 1.0, 290); phone(d, 810, 940, 240, 420, 0.12, 291)
    glow(img, 190, 830, 350, 1090, (255, 250, 200), 24, 90)
    eye(d, 270, 700, 0.8, 0, 292)
    for i in range(3):
        a = -0.6 + i * 0.6
        stroke(d, [(270, 770), (270 + 60 * math.sin(a), 800 + 60 * math.cos(a))], YEL, 6, 1, 1, 293 + i)
    if p > .35:
        tx(d, (270, 1300), "aankhein dukhti", 44, RED, "ink"); cross_s(d, 270, 1190, 40, RED, 14, seg(p, .35, .5))
    if p > .65:
        tx(d, (810, 1300), "kuch dikhta nahi", 44, RED, "ink"); cross_s(d, 810, 1190, 40, RED, 14, seg(p, .65, .8))

def v_smooth(img, d, t, dur):
    p = t / dur
    tx(d, (540, 310), "Dheere dheere", 96, GREEN)
    rect_s(d, 90, 440, 990, 760, INK, 7, 1, (255, 255, 255), 300)
    rect_s(d, 90, 830, 990, 1150, INK, 7, 1, (255, 255, 255), 301)
    cur = int(90 + 900 * clamp(p * 1.6))
    jag = []
    for x in range(110, cur, 8):
        jag.append((x, 660 - 200 * (1 if int((x // 70) % 2) else 0) + 8 * math.sin(x * .3)))
    if len(jag) > 1: stroke(d, jag, RED, 8, 1, 1, 302)
    sm = [(x, 1110 - 240 * (1 / (1 + math.exp(-(x - 540) / 90)))) for x in range(110, cur, 8)]
    if len(sm) > 1: stroke(d, sm, GREEN, 9, 1, .8, 303)
    tx(d, (260, 490), "jhatka", 44, RED, "ink"); tx(d, (260, 870), "smooth", 44, GREEN, "ink")
    if p > .45: cross_s(d, 900, 500, 40, RED, 14, seg(p, .45, .6))
    if p > .6: check_s(d, 900, 890, 40, GREEN, 14, seg(p, .6, .75))
    flick = 0.5 + 0.5 * math.sin(t * 25)
    phone(d, 330, 1290, 150, 220, flick, 304)
    phone(d, 750, 1290, 150, 220, 0.75, 305)
    tx(d, (330, 1440), "jhilmil", 40, RED, "ink"); tx(d, (750, 1440), "aaram", 40, GREEN, "ink")

def v_payoff(img, d, t, dur):
    p = t / dur
    items = [("sensor", 200), ("signal", 540), ("curve", 880)]
    for i, (lab, x) in enumerate(items):
        k = back(seg(p, .1 + i * .15, .25 + i * .15))
        if k > 0:
            rect_s(d, x - 120 * k, 500 - 80 * k, x + 120 * k, 500 + 80 * k, INK, 7, 1, (255, 255, 255), 310 + i)
            tx(d, (x, 500), lab, int(52 * k), RED if i == 2 else INK)
    for x, s in ((370, "+"), (710, "=")):
        if p > .4: tx(d, (x, 500), s, 80, GRAY)
    hl(img, (160, 700, 920, 880), YEL, 230)
    tx(d, (540, 790), "auto brightness", 84, INK)
    rect_s(d, 300, 1050, 760, 1170, INK, 8, 1, (255, 255, 255), 315)
    d.rectangle([306, 1056, 306 + 448 * ease_out(clamp(p * 1.3)), 1164], fill=GREEN); d.rectangle([760, 1085, 785, 1135], fill=INK)
    tx(d, (540, 1250), "battery bachi!", 70, GREEN)
    if p > .5: confetti(d, t - .5 * dur)

def v_end(img, d, t, dur):
    tx(d, (540, 330), "Kal ka topic", 90, GRAY, "ink")
    phone(d, 540, 790, 340, 580, 0.9, 320)
    cx, cy = 540, 800
    for i in range(1, 6):
        d.arc([cx - 18 * i, cy - 22 * i, cx + 18 * i, cy + 22 * i], 200, 340 if i % 2 else 20 + 340 - 360 + 360, fill=BLUE, width=7)
        d.arc([cx - 18 * i, cy - 22 * i, cx + 18 * i, cy + 22 * i], 20, 160, fill=BLUE, width=7)
    pulse = 0.5 + 0.5 * math.sin(t * 5)
    d.ellipse([cx - 120 - 20 * pulse, cy - 130 - 20 * pulse, cx + 120 + 20 * pulse, cy + 130 + 20 * pulse], outline=BLUE, width=4)
    tx(d, (540, 1110), "Ungli lagate hi phone khula?", 50, INK)
    bs = 1 + 0.06 * math.sin(t * 8); w2, h2 = 320 * bs, 100 * bs
    d.rounded_rectangle([540 - w2 / 2, 1260 - h2 / 2, 540 + w2 / 2, 1260 + h2 / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1260), "follow", int(62 * bs), (255, 255, 255))

VIS = {"hook": v_hook, "question": v_question, "sensor": v_sensor, "photodiode": v_photodiode, "lux": v_lux,
       "curve": v_curve, "why": v_why, "smooth": v_smooth, "payoff": v_payoff, "end": v_end}
