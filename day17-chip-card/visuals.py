"""Day 17 visuals: chip card vs magnetic stripe.
New technique: fighting-game versus arena. Split screen with two card fighters, health bars that
drain when a weakness lands, round banners, impact bursts and a KO stamp.
The cards carry no brand and no numbers; the codes shown are made up."""
import math, random
from PIL import Image, ImageDraw
from engine import *

WHITE = (255, 255, 255)
DARK = (52, 58, 82)
GOLD = (245, 196, 60)
ORANGE = (240, 150, 40)
STRIPE_C = (178, 190, 205)
CHIP_C = (120, 178, 245)


def title(d, s, size=76, col=INK, y=365):
    while F(size).getlength(s) > 760: size -= 3
    tx(d, (540, y), s, size, col)


def pill(d, cx, cy, s, size=46, col=INK, fill=WHITE, seed=33):
    w = F(size).getlength(s) / 2 + 30
    rect_s(d, cx - w, cy - size * .85, cx + w, cy + size * .85, INK, 5, 1, fill, seed, 1.5)
    tx(d, (cx, cy), s, size, col)


def chipsq(d, cx, cy, s=1.0):
    d.rounded_rectangle([cx - 55 * s, cy - 45 * s, cx + 55 * s, cy + 45 * s], radius=int(14 * s) + 1, fill=GOLD, outline=INK, width=4)
    for dy in (-15, 15):
        d.line([cx - 55 * s, cy + dy * s, cx - 18 * s, cy + dy * s], fill=INK, width=3)
        d.line([cx + 18 * s, cy + dy * s, cx + 55 * s, cy + dy * s], fill=INK, width=3)
    d.rounded_rectangle([cx - 18 * s, cy - 28 * s, cx + 18 * s, cy + 28 * s], radius=6, outline=INK, width=3)


def card(d, cx, cy, s, kind, face="normal", t=0, seed=15):
    """Card fighter. kind 'stripe' or 'chip'. 420x270 at s=1, with a face, arms and legs."""
    w, h = 210 * s, 135 * s
    for side in (-1, 1):
        stroke(d, [(cx + side * w * .45, cy + h), (cx + side * w * .6, cy + h + 55 * s)], INK, max(4, int(12 * s)))
        sw = 14 * s * math.sin(t * 9 + side)
        stroke(d, [(cx + side * w, cy + 20 * s), (cx + side * (w + 38 * s), cy - 25 * s + sw)], INK, max(4, int(11 * s)))
        r = 24 * s
        d.ellipse([cx + side * (w + 38 * s) - r, cy - 25 * s + sw - r, cx + side * (w + 38 * s) + r, cy - 25 * s + sw + r], fill=RED, outline=INK, width=4)
    rect_s(d, cx - w, cy - h, cx + w, cy + h, INK, max(4, int(8 * s)), 1, STRIPE_C if kind == "stripe" else CHIP_C, seed, 1.3)
    if kind == "stripe": d.rectangle([cx - w + 5, cy - h + 24 * s, cx + w - 5, cy - h + 82 * s], fill=INK)
    else: chipsq(d, cx - 105 * s, cy - 55 * s, s)
    ey = cy + 30 * s
    for side in (-1, 1):
        ex = cx + side * 55 * s
        if face == "ko": cross_s(d, ex, ey, 20 * s, INK, max(3, int(8 * s)), 1)
        else:
            d.ellipse([ex - 18 * s, ey - 18 * s, ex + 18 * s, ey + 18 * s], fill=WHITE, outline=INK, width=3)
            d.ellipse([ex - 7 * s - side * 4 * s, ey - 7 * s, ex + 7 * s - side * 4 * s, ey + 7 * s], fill=INK)
            stroke(d, [(ex - side * 24 * s, ey - 24 * s), (ex + side * 18 * s, ey - 36 * s)], INK, max(3, int(7 * s)))
    if face == "win": d.arc([cx - 42 * s, cy + 40 * s, cx + 42 * s, cy + 105 * s], 0, 180, fill=INK, width=max(3, int(8 * s)))
    elif face in ("ko", "sad"): d.arc([cx - 36 * s, cy + 82 * s, cx + 36 * s, cy + 130 * s], 180, 360, fill=INK, width=max(3, int(8 * s)))
    else: stroke(d, [(cx - 30 * s, cy + 88 * s), (cx + 30 * s, cy + 88 * s)], INK, max(3, int(8 * s)))


def bars(d, hp_s, hp_c):
    for x0, hp, lab, col, left in ((105, hp_s, "PATTI", RED, True), (595, hp_c, "CHIP", GREEN, False)):
        x1 = x0 + 380
        d.rounded_rectangle([x0, 455, x1, 505], radius=10, fill=DARK, outline=INK, width=5)
        w = 364 * clamp(hp)
        if w > 4:
            if left: d.rectangle([x0 + 8, 463, x0 + 8 + w, 497], fill=YEL if hp > .5 else col)
            else: d.rectangle([x1 - 8 - w, 463, x1 - 8, 497], fill=col)
        tx(d, (x0 + 5 if left else x1 - 5, 540), lab, 40, INK, "bold", "lm" if left else "rm")


def burst(d, cx, cy, r, word, k, col=YEL):
    if k <= .05: return
    pts = []
    for i in range(24):
        a = i * math.pi / 12; rr = r * k * (1 if i % 2 == 0 else .68)
        pts.append((cx + rr * math.cos(a), cy + rr * .72 * math.sin(a)))
    d.polygon(pts, fill=col)
    stroke(d, pts + [pts[0]], INK, 6, 1, 1.5, 31)
    tx(d, (cx, cy), word, int(r * .34 * max(.3, k)), RED)


def banner(d, s, t, dur, col=DARK):
    k = back(seg(t / dur, 0, .14))
    w = 290 * max(.1, k)
    d.polygon([(540 - w - 30, 565), (540 + w + 30, 565), (540 + w - 10, 650), (540 - w + 10, 650)], fill=col, outline=INK)
    if k > .7: tx(d, (540, 608), s, 50, YEL)


def arena(d, y=1360):
    stroke(d, [(100, y), (980, y)], INK, 9)
    for x in range(130, 980, 85): stroke(d, [(x, y), (x - 30, y + 30)], GRAY, 5)


# ------------------------------------------------------------------ scenes
def v_hook(img, d, t, dur):
    p = t / dur
    title(d, "MUQABLA!", 100, RED)
    d.polygon([(100, 500), (600, 500), (480, 1300), (100, 1300)], fill=(255, 214, 205))
    d.polygon([(600, 500), (980, 500), (980, 1300), (480, 1300)], fill=(205, 228, 255))
    stroke(d, [(600, 500), (480, 1300)], INK, 14)
    a = ease_out(seg(p, 0, .25))
    card(d, -200 + 515 * a, 800, .76, "stripe", t=t)
    card(d, 1280 - 520 * a, 1080, .76, "chip", t=t, seed=16)
    tx(d, (320, 1070), "kaali patti", 50, INK)
    tx(d, (750, 780), "sunehri chip", 50, INK)
    k = back(seg(p, .3, .45))
    burst(d, 540, 935, 130, "VS", k)
    if p > .65: pill(d, 540, 1345, "jeetega kaun?", 56, WHITE, RED)


def v_question(img, d, t, dur):
    p = t / dur
    title(d, "Aapka vote?", 88, BLUE)
    bars(d, seg(p, 0, .25), seg(p, 0, .25))
    arena(d)
    card(d, 305, 1050 + 14 * math.sin(t * 6), .68, "stripe", t=t)
    card(d, 775, 1050 + 14 * math.sin(t * 6 + 3), .68, "chip", t=t, seed=16)
    pill(d, 540, 700, "copy karna kiska aasaan?", 48, INK, YEL)
    sel = int(t * 3) % 2
    for i, (lab, x) in enumerate((("A: patti", 305), ("B: chip", 775))):
        pill(d, x, 850, lab, 48, WHITE if sel == i else INK, RED if sel == i else WHITE, 40 + i)
    n = max(1, 3 - int(seg(p, .4, 1) * 3))
    if p > .4: tx(d, (540, 1270), str(n), int(110 + 30 * math.sin(t * 8)), RED, "mono")


def v_stripe(img, d, t, dur):
    p = t / dur
    title(d, "Patti ki yaaddasht", 72)
    bars(d, 1 - .25 * ease_io(seg(p, .6, .75)), 1)
    banner(d, "ROUND 1", t, dur)
    arena(d)
    card(d, 540, 850, 1.0, "stripe", "sad" if p > .65 else "normal", t)
    for i in range(3):
        k = back(seg(p, .15 + i * .15, .28 + i * .15))
        if k <= .05: continue
        x = 260 + i * 280
        rect_s(d, x - 120 * k, 1140, x + 120 * k, 1140 + 130 * k, INK, 6, 1, WHITE, 50 + i)
        if k > .85:
            tx(d, (x, 1178), ["aaj", "kal", "saal baad"][i], 38, BLUE, "ink")
            tx(d, (x, 1232), "ABC123", 46, INK, "mono")
    if p > .65: pill(d, 540, 1325, "data: FIXED", 44, WHITE, RED)


def v_skim(img, d, t, dur):
    p = t / dur
    title(d, "Copy = Clone!", 86, RED)
    hit = ease_io(seg(p, .5, .65))
    bars(d, .75 - .5 * hit, 1)
    arena(d)
    sh = 14 * math.sin(t * 60) * pop(t, dur * .5, 4)
    card(d, 300 + sh, 750, .66, "stripe", "sad", t)
    k = seg(p, .15, .55)
    rect_s(d, 690, 650, 940, 850, INK, 8, 1, DARK, 60)
    tx(d, (815, 700), "copier", 40, YEL, "ink")
    d.rectangle([720, 760, 910, 790], fill=(80, 240, 140) if int(t * 8) % 2 else (40, 120, 80))
    for i in range(4):
        f = (t * 1.2 + i / 4) % 1
        if p > .1 and p < .7:
            x = 480 + 200 * f
            d.rectangle([x - 16, 735, x + 16, 765], fill=INK)
    if k > .6:
        a = ease_out(seg(p, .48, .7))
        card(d, 815 - 275 * a, 920 + 190 * a, .66 * max(.3, a), "stripe", "win", t, 61)
        if a > .9:
            pill(d, 540, 940, "NAKLI card", 46, WHITE, RED)
            pill(d, 540, 1300, "\"ABC123\" - same data!", 44, RED, YEL)
    burst(d, 300, 960, 135, "THAK!", back(seg(p, .5, .6)) if p < .75 else 0)


def v_chip(img, d, t, dur):
    p = t / dur
    title(d, "Chip = mini computer", 68, BLUE)
    bars(d, .25, 1)
    banner(d, "ROUND 2", t, dur)
    arena(d)
    z = back(seg(p, .18, .38))
    if z < .05:
        card(d, 540, 900, 1.0, "chip", t=t)
    else:
        card(d, 540, 800, .55, "chip", "win", t)
        rect_s(d, 540 - 320 * z, 940, 540 + 320 * z, 940 + 370 * z, INK, 9, 1, (40, 46, 66), 70)
        if z > .9:
            for i in range(5):
                y = 990 + i * 68
                stroke(d, [(150, y), (220, y)], GOLD, 9); stroke(d, [(860, y), (930, y)], GOLD, 9)
                f = (t * 1.3 + i * .23) % 1
                d.ellipse([150 + 70 * f - 9, y - 9, 150 + 70 * f + 9, y + 9], fill=YEL)
            rect_s(d, 260, 990, 510, 1130, GOLD, 6, 1, (70, 80, 110), 71)
            tx(d, (385, 1060), "CPU", 56, WHITE, "mono")
            rect_s(d, 570, 990, 820, 1130, GOLD, 6, 1, (70, 80, 110), 72)
            tx(d, (695, 1060), "memory", 46, WHITE, "mono")
            k = back(seg(p, .5, .65))
            if k > .1:
                d.ellipse([340, 1180, 420, 1260], outline=YEL, width=18)
                stroke(d, [(420, 1220), (520, 1220), (520, 1250)], YEL, 17)
                tx(d, (690, 1190), "SECRET KEY", int(44 * k), YEL)
                tx(d, (690, 1255), "bahar nahi aati", 38, WHITE, "ink")


def v_crypto(img, d, t, dur):
    p = t / dur
    title(d, "Har baar naya code", 72, GREEN)
    bars(d, .25, 1)
    arena(d)
    card(d, 540, 750, .62, "chip", "win", t)
    codes = ["9F3A-K7", "B81D-Q2", "4EC0-M9"]
    for i, (lab, code) in enumerate(zip(("payment 1", "payment 2", "payment 3"), codes)):
        at = .1 + i * .23
        k = back(seg(p, at, at + .14))
        if k <= .05: continue
        y = 970 + i * 135
        rect_s(d, 540 - 370 * k, y - 52, 540 + 370 * k, y + 52, INK, 7, 1, WHITE, 80 + i)
        if k < .9: continue
        tx(d, (200, y), lab, 42, BLUE, "ink", "lm")
        lock = seg(p, at + .08, at + .2)
        r = random.Random(int(t * 20) + i * 9)
        s = "".join(c if j < lock * len(code) or c == "-" else r.choice("0123456789ABCDEFKQM") for j, c in enumerate(code))
        tx(d, (650, y), s, 60, INK if lock < 1 else GREEN, "mono")
    if p > .8: burst(d, 860, 735, 120, "NEW!", back(seg(p, .8, .92)))


def v_bank(img, d, t, dur):
    p = t / dur
    title(d, "Bank referee hai", 76)
    bars(d, .25 - .15 * ease_io(seg(p, .7, .82)), 1)
    arena(d)
    d.polygon([(330, 720), (540, 600), (750, 720)], fill=DARK, outline=INK)
    rect_s(d, 340, 720, 740, 910, INK, 8, 1, WHITE, 85)
    for x in range(385, 720, 100): d.rectangle([x, 745, x + 30, 885], fill=DARK)
    tx(d, (540, 685), "BANK", 44, YEL)
    for row, (y, code, ok, at) in enumerate(((1040, "9F3A-K7", True, .05), (1220, "9F3A-K7", False, .48))):
        a = ease_out(seg(p, at, at + .18))
        if a <= 0: continue
        x = -200 + 580 * a
        rect_s(d, x - 190, y - 55, x + 190, y + 55, INK, 7, 1, YEL, 86 + row)
        tx(d, (x, y), code, 54, INK, "mono")
        tx(d, (x, y - 85), "naya code" if ok else "wahi purana, dobara!", 40, BLUE if ok else RED, "ink")
        if p > at + .2:
            if ok:
                check_s(d, 690, y, 45, GREEN, 18, seg(p, at + .2, at + .3))
                tx(d, (850, y), "PASS", 50, GREEN)
            else:
                cross_s(d, 690, y, 45, RED, 18, seg(p, at + .2, at + .3))
                burst(d, 850, y, 130, "REJECT", back(seg(p, at + .22, at + .34)))


def v_warn(img, d, t, dur):
    p = t / dur
    title(d, "Ruko, savdhaan!", 80, ORANGE)
    bars(d, .1, 1)
    arena(d)
    card(d, 540, 760, .75, "chip", t=t)
    k = back(seg(p, .1, .28))
    if k > .05:
        d.rectangle([540 - 152 * k, 765 + 45, 540 + 152 * k, 765 + 90], fill=INK)
        pill(d, 540, 920, "patti ab bhi ho sakti hai", 44, RED, YEL)
    # keypad hidden by a hand
    rect_s(d, 340, 1075, 740, 1345, INK, 8, 1, DARK, 92)
    for r in range(3):
        for c in range(3):
            x, y = 420 + c * 120, 1125 + r * 85
            d.rounded_rectangle([x - 45, y - 33, x + 45, y + 33], radius=10, fill=WHITE, outline=INK, width=4)
            tx(d, (x, y), "*", 46, INK, "mono")
    a = ease_out(seg(p, .45, .68))
    if a > 0:
        x, y = 1180 - 600 * a, 1200
        skin = (240, 190, 140)
        for i in range(4):
            d.rounded_rectangle([x - 260 + i * 20, y - 90 + i * 52, x, y - 42 + i * 52], radius=24, fill=skin, outline=INK, width=5)
        d.rounded_rectangle([x - 60, y - 110, x + 210, y + 130], radius=60, fill=skin, outline=INK, width=6)
    if p > .7: pill(d, 540, 1012, "PIN chhupao!", 42, WHITE, RED)


def v_payoff(img, d, t, dur):
    p = t / dur
    title(d, "Final nateeja", 82)
    hit = ease_io(seg(p, .48, .58))
    bars(d, .1 * (1 - hit), 1)
    arena(d)
    lie = seg(p, .5, .65)
    l = Image.new("RGBA", (440, 400), (0, 0, 0, 0))
    ld = ImageDraw.Draw(l)
    card(ld, 220, 170, .65, "stripe", "ko" if p > .5 else "sad", t)
    paste_rot(img, l, (300, 1010 + 190 * ease_io(lie)), 82 * ease_io(lie), 1.0)
    d = ImageDraw.Draw(img)
    jump = 70 * abs(math.sin(t * 5)) if p > .65 else 0
    card(d, 760, 1110 - jump, .7, "chip", "win" if p > .5 else "normal", t, 16)
    pill(d, 300, 660, "dohraati hai", 46, INK, STRIPE_C)
    if p > .25: pill(d, 750, 760, "naya jawab!", 46, INK, CHIP_C)
    burst(d, 520, 900, 150, "K.O.!", back(seg(p, .48, .6)) if p < .8 else 0)
    if p > .68:
        pill(d, 650, 875, "CHIP JEETA!", int(60 * max(.3, back(seg(p, .68, .8)))), WHITE, GREEN)
        confetti(d, t - .68 * dur)


def v_end(img, d, t, dur):
    p = t / dur
    tx(d, (540, 365), "Kal ka topic", 76, GRAY, "ink")
    tx(d, (540, 480), "Screen band kyun?", 74, RED)
    off = int(t * 1.2) % 2 == 1
    d.rounded_rectangle([365, 580, 715, 1150], radius=50, fill=DARK, outline=INK, width=9)
    d.rounded_rectangle([385, 645, 695, 1085], radius=14, fill=(14, 14, 18) if off else (225, 240, 255))
    d.ellipse([527, 605, 553, 631], fill=RED if off else (90, 95, 110), outline=INK, width=3)
    if not off:
        tx(d, (540, 720), "call...", 48, INK, "ink")
        ell_s(d, 540, 860, 70, 70, INK, 7, 1, GREEN)
        d.arc([505, 835, 575, 905], 40, 140, fill=WHITE, width=14)
    else:
        tx(d, (540, 865), "?", int(170 + 20 * math.sin(t * 9)), YEL, "mono")
    for i in range(3):
        r = 60 + ((t * 1.1 + i / 3) % 1) * 140
        d.arc([760 - r, 700 - r, 760 + r, 700 + r], -40, 40, fill=BLUE, width=8)
    tx(d, (540, 1205), "call par screen off?", 54, INK)
    bs = 1 + .06 * math.sin(t * 8); w2, h2 = 320 * bs, 100 * bs
    d.rounded_rectangle([540 - w2 / 2, 1330 - h2 / 2, 540 + w2 / 2, 1330 + h2 / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1330), "follow", int(62 * bs), WHITE)


VIS = {"hook": v_hook, "question": v_question, "stripe": v_stripe, "skim": v_skim, "chip": v_chip, "crypto": v_crypto,
       "bank": v_bank, "warn": v_warn, "payoff": v_payoff, "end": v_end}
