"""Day 16 visuals: how an OTP knows it is you.
New technique: detective case board. Evidence cards get pinned to a cork board and joined by red
string that grows clue by clue; the expired code burns away from left to right into ash particles.
The codes and numbers on screen are made up."""
import math, random
from PIL import Image, ImageDraw
from engine import *

WHITE = (255, 255, 255)
CORK = (226, 196, 148)
ORANGE = (240, 150, 40)
NAVY = (44, 52, 78)
CODE = "482913"  # made-up demo code


def title(d, s, size=76, col=INK, y=365):
    while F(size).getlength(s) > 760: size -= 3
    tx(d, (540, y), s, size, col)


def pill(d, cx, cy, s, size=46, col=INK, fill=WHITE, seed=33):
    w = F(size).getlength(s) / 2 + 30
    rect_s(d, cx - w, cy - size * .85, cx + w, cy + size * .85, INK, 5, 1, fill, seed, 1.5)
    tx(d, (cx, cy), s, size, col)


def board(d, y0=455, y1=1390):
    rect_s(d, 100, y0, 980, y1, (130, 90, 50), 18, 1, CORK, 11, 1.2)
    r = random.Random(4)
    for _ in range(140):
        x, y = r.uniform(120, 960), r.uniform(y0 + 20, y1 - 20)
        d.ellipse([x, y, x + 5, y + 5], fill=(198, 164, 112))


def pin(d, x, y, col=RED):
    d.ellipse([x - 17, y - 17, x + 17, y + 17], fill=col, outline=INK, width=4)
    d.ellipse([x - 8, y - 10, x - 1, y - 3], fill=WHITE)


def card(d, cx, cy, w, h, label, k=1.0, seed=20):
    """Pinned evidence card that drops in. Returns False while still too small for contents."""
    if k <= .05: return False
    rect_s(d, cx - w / 2 * k, cy - h / 2 * k, cx + w / 2 * k, cy + h / 2 * k, INK, 6, 1, WHITE, seed, 1.5)
    if k < .85: return False
    pin(d, cx, cy - h / 2)
    tx(d, (cx, cy + h / 2 - 34), label, 36, BLUE, "ink")
    return True


def string(d, a, b, prog):
    if prog <= 0: return
    stroke(d, [a, b], RED, 7, prog, 1.0, 51)


def digits(d, cx, cy, code, size=72, gap=62, col=INK, shown=6, t=0):
    for i, ch in enumerate(code):
        x = cx + (i - 2.5) * gap
        rect_s(d, x - gap * .43, cy - size * .65, x + gap * .43, cy + size * .65, INK, 4, 1, (255, 248, 200), 60 + i, 1)
        if i < shown: tx(d, (x, cy), ch, size, col, "mono")
        else: tx(d, (x, cy), str((int(t * 14) + i * 3) % 10), size, GRAY, "mono")


def phone(d, cx, cy, w=240, h=420):
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=38, fill=NAVY, outline=INK, width=7)
    d.rounded_rectangle([cx - w / 2 + 16, cy - h / 2 + 46, cx + w / 2 - 16, cy + h / 2 - 46], radius=12, fill=(235, 244, 255))
    d.rounded_rectangle([cx - 35, cy - h / 2 + 16, cx + 35, cy - h / 2 + 30], radius=7, fill=INK)


def server(d, cx, cy, t):
    rect_s(d, cx - 110, cy - 130, cx + 110, cy + 130, INK, 7, 1, (80, 90, 120), 70, 1.2)
    for i in range(4):
        y = cy - 95 + i * 62
        d.rounded_rectangle([cx - 88, y - 20, cx + 88, y + 20], radius=8, fill=(45, 52, 74))
        d.ellipse([cx + 50, y - 9, cx + 68, y + 9], fill=GREEN if (int(t * 6) + i) % 3 else YEL)
    tx(d, (cx, cy + 165), "server", 46, INK, "ink")


def magnifier(d, cx, cy, r=80):
    stroke(d, [(cx + r * .7, cy + r * .7), (cx + r * 1.7, cy + r * 1.7)], INK, 28)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=15)
    d.arc([cx - r * .65, cy - r * .65, cx + r * .65, cy + r * .65], 190, 260, fill=WHITE, width=9)


def stamp(img, cx, cy, s, col, k, ang=-9, size=80):
    if k <= .05: return
    w = int(F(size).getlength(s) + 80); h = int(size * 1.9)
    l = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ld = ImageDraw.Draw(l)
    ld.rounded_rectangle([5, 5, w - 6, h - 6], radius=18, fill=(255, 255, 255, 235), outline=col + (255,), width=11)
    ld.text((w / 2, h / 2), s, font=F(size), fill=col + (255,), anchor="mm")
    paste_rot(img, l, (cx, cy), ang, 1 + 1.2 * (1 - clamp(k)))


# ------------------------------------------------------------------ scenes
def v_hook(img, d, t, dur):
    p = t / dur
    title(d, "Ek Rahasya...", 88, INK)
    board(d)
    k = back(seg(p, .03, .2))
    if card(d, 540, 700, 620, 290, "suraag: 6 number", k, 21):
        digits(d, 540, 680, CODE, 72, 90, INK, int(seg(p, .15, .45) * 6), t)
    if p > .48:
        phone(d, 320, 1130, 220, 380)
        check_s(d, 320, 1120, 60, GREEN, 22, seg(p, .5, .65))
        string(d, (540, 845), (320, 940), seg(p, .48, .6))
        stamp(img, 700, 1110, "Yeh AAP ho!", RED, seg(p, .62, .72), -10, 54)
    d = ImageDraw.Draw(img)
    mx = 260 + 560 * ease_io((math.sin(t * 1.6) + 1) / 2)
    if p < .48: magnifier(d, mx, 1090 + 60 * math.sin(t * 3), 90)


def v_question(img, d, t, dur):
    p = t / dur
    title(d, "Suraag Dhoondo!", 82, RED)
    board(d)
    for i, (lab, x, y, at) in enumerate((("code", 300, 650, .05), ("phone", 780, 720, .15), ("aap?", 540, 1140, .28))):
        k = back(seg(p, at, at + .13))
        if card(d, x, y, 320, 300, lab, k, 30 + i):
            if i == 0: tx(d, (x, y - 20), "******", 80, INK, "mono")
            elif i == 1: phone(d, x, y - 20, 110, 190)
            else:
                ell_s(d, x, y - 65, 42, 42, INK, 8)
                d.arc([x - 80, y - 20, x + 80, y + 140], 180, 360, fill=INK, width=9)
    string(d, (300, 500), (780, 570), seg(p, .3, .45))
    string(d, (300, 500), (540, 990), seg(p, .42, .58))
    string(d, (780, 570), (540, 990), seg(p, .54, .7))
    if p > .55:
        s = 1 + .1 * math.sin(t * 7)
        tx(d, (540, 900), "?", int(190 * s * max(.3, back(seg(p, .55, .68)))), BLUE, "mono")


def v_make(img, d, t, dur):
    p = t / dur
    title(d, "Suraag #1: Random", 72)
    board(d)
    server(d, 300, 720, t)
    for i in range(5):
        a = t * 3 + i * 1.256
        x, y = 720 + 130 * math.cos(a), 720 + 130 * math.sin(a)
        d.rounded_rectangle([x - 30, y - 34, x + 30, y + 34], radius=8, fill=WHITE, outline=INK, width=4)
        tx(d, (x, y), str((int(t * 11) + i * 7) % 10), 44, INK, "mono")
    ell_s(d, 720, 720, 68, 68, INK, 7, 1, YEL)
    tx(d, (720, 720), "dice", 36, INK, "ink")
    arrow_s(d, 425, 720, 540, 720, BLUE, 10, seg(p, .05, .25))
    k = back(seg(p, .2, .35))
    if card(d, 540, 1100, 660, 280, "naya code, har baar alag", k, 40):
        digits(d, 540, 1075, CODE, 72, 92, RED, int(seg(p, .4, .85) * 6), t)
    string(d, (300, 850), (540, 960), seg(p, .3, .5))


def v_store(img, d, t, dur):
    p = t / dur
    title(d, "Ghadi Chalu!", 84, ORANGE)
    board(d)
    k = back(seg(p, .02, .18))
    if card(d, 540, 640, 700, 260, "server ki diary", k, 44):
        digits(d, 540, 615, CODE, 66, 88)
    cx, cy, r = 540, 1070, 210
    ell_s(d, cx, cy, r, r, INK, 11, 1, WHITE)
    left = 1 - .55 * seg(p, .25, 1)
    d.pieslice([cx - r + 22, cy - r + 22, cx + r - 22, cy + r - 22], -90, -90 + 360 * left, fill=(255, 214, 120))
    for i in range(12):
        a = i * math.pi / 6
        stroke(d, [(cx + (r - 35) * math.cos(a), cy + (r - 35) * math.sin(a)), (cx + (r - 12) * math.cos(a), cy + (r - 12) * math.sin(a))], INK, 6)
    a = math.radians(-90 + 360 * left)
    stroke(d, [(cx, cy), (cx + 150 * math.cos(a), cy + 150 * math.sin(a))], RED, 14)
    d.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=INK)
    d.rectangle([cx - 30, cy - r - 45, cx + 30, cy - r - 8], fill=RED, outline=INK, width=5)
    secs = int(300 * left)
    pill(d, 540, 1335, "expiry %d:%02d" % (secs // 60, secs % 60), 48, RED)
    string(d, (540, 775), (540, 818), seg(p, .25, .45))


def v_sms(img, d, t, dur):
    p = t / dur
    title(d, "Suraag #2: SMS", 76, BLUE)
    board(d)
    server(d, 270, 660, t)
    phone(d, 780, 1050, 300, 500)
    pts = [(270, 850), (330, 1150), (620, 1050)]
    stroke(d, pts, RED, 7, seg(p, .02, .4), 1, 52)
    q = seg(p, .1, .6)
    if q < 1:
        a, b, f = (pts[0], pts[1], q * 2) if q < .5 else (pts[1], pts[2], q * 2 - 1)
        x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        d.rounded_rectangle([x - 72, y - 48, x + 72, y + 48], radius=8, fill=YEL, outline=INK, width=6)
        stroke(d, [(x - 72, y - 44), (x, y + 6), (x + 72, y - 44)], INK, 6)
    else:
        k = back(seg(p, .6, .72))
        sh = 6 * math.sin(t * 50) * pop(t, dur * .6, 4)
        rect_s(d, 780 - 125 * k + sh, 960 - 70 * k, 780 + 125 * k + sh, 960 + 70 * k, INK, 6, 1, YEL, 55)
        if k > .85:
            tx(d, (780, 933), "OTP", 40, INK)
            tx(d, (780, 990), CODE, 54, RED, "mono")
    pill(d, 660, 600, "aapke number par", 44, INK)


def v_match(img, d, t, dur):
    p = t / dur
    title(d, "Suraag #3: Match", 74, GREEN)
    board(d)
    typed = int(seg(p, .03, .35) * 6)
    for i, (lab, y) in enumerate((("aapne type kiya", 590), ("server ke paas", 890))):
        card(d, 540, y, 700, 210, lab, 1, 46 + i)
        digits(d, 540, y - 22, CODE, 56, 88, BLUE if i == 0 else INK, typed if i == 0 else 6, t) if not (i == 0 and typed < 6) else None
        if i == 0 and typed < 6:
            for j in range(typed): tx(d, (540 + (j - 2.5) * 88, y - 22), CODE[j], 56, BLUE, "mono")
    n = int(seg(p, .42, .68) * 6)
    for j in range(n):
        x = 540 + (j - 2.5) * 88
        check_s(d, x, 738, 28, GREEN, 11, 1)
    open_ = ease_io(seg(p, .7, .9))
    d.rectangle([420, 1030, 660, 1360], fill=NAVY, outline=INK, width=7)
    if open_ > 0: d.rectangle([432, 1042, 648, 1348], fill=(255, 240, 160))
    w = 228 * (1 - .75 * open_)
    d.polygon([(426, 1036), (426 + w, 1036 + 30 * open_), (426 + w, 1354 - 30 * open_), (426, 1354)], fill=(170, 112, 66), outline=INK)
    d.ellipse([426 + w - 45, 1185, 426 + w - 20, 1210], fill=YEL, outline=INK, width=3)
    stamp(img, 750, 1150, "MATCH!", GREEN, seg(p, .66, .74), -10, 50)


def v_expire(img, d, t, dur):
    p = t / dur
    title(d, "Phir... raakh!", 82, RED)
    board(d)
    card(d, 540, 790, 760, 380, "ek hi baar ka code", 1, 49)
    burn = seg(p, .25, .8)
    edge = 180 + 720 * burn
    digits(d, 540, 770, CODE, 88, 108)
    if burn > 0:
        d.rectangle([168, 665, edge, 875], fill=WHITE)
        r = random.Random(8)
        for y in range(665, 880, 22):
            x = edge + 14 * math.sin(t * 20 + y)
            h = 30 + 22 * math.sin(t * 25 + y * .7)
            d.polygon([(x - 14, y + 22), (x + h, y + 8), (x - 14, y - 6)], fill=ORANGE)
            d.polygon([(x - 14, y + 16), (x + h * .5, y + 8), (x - 14, y)], fill=YEL)
        for i in range(90):
            born = r.random()
            x0, y0 = 180 + 720 * born, r.uniform(670, 870)
            age = (burn - born) * 2.4
            vx, s = r.uniform(-60, 60), r.uniform(5, 13)
            if 0 < age < 1.5:
                x, y = x0 + vx * age, y0 + 330 * age * age + 40 * age
                d.polygon([(x, y - s), (x + s, y), (x, y + s * .6), (x - s, y)], fill=(90, 84, 80) if i % 3 else ORANGE)
    stamp(img, 330, 1180, "USE ho gaya", BLUE, seg(p, .1, .2), 8, 46)
    stamp(img, 740, 1270, "TIME khatam", RED, seg(p, .45, .55), -8, 46)
    stamp(img, 540, 790, "EXPIRED", RED, seg(p, .78, .88), -10, 100)


def v_warn(img, d, t, dur):
    p = t / dur
    sh = 10 * math.sin(t * 55) * pop(t, 0, 3)
    title(d, "OTP = SECRET!", 82, RED)
    board(d)
    cx = 300 + sh
    phone(d, cx, 850, 290, 520)
    tx(d, (cx, 700), "incoming call", 34, GRAY, "ink")
    ell_s(d, cx, 820, 62, 62, INK, 6, 1, (200, 200, 205))
    tx(d, (cx, 822), "?", 74, INK, "mono")
    tx(d, (cx, 930), "\"bank se hoon\"", 34, RED)
    d.ellipse([cx - 42, 985, cx + 42, 1069], fill=RED, outline=INK, width=4)
    k = back(seg(p, .1, .25))
    if k > .05:
        rect_s(d, 500, 580, 940, 760, INK, 6, 1, WHITE, 90)
        tx(d, (720, 635), "\"Sir, OTP", int(48 * max(.3, k)), INK)
        tx(d, (720, 705), "bata dijiye\"", int(48 * max(.3, k)), INK)
    cross_s(d, 720, 670, 130, RED, 24, seg(p, .42, .58))
    stamp(img, 690, 940, "MAT BATAO!", RED, seg(p, .58, .68), -8, 56)
    d = ImageDraw.Draw(img)
    if p > .7: pill(d, 540, 1270, "bank ban kar maange, tab bhi NAHI", 38, WHITE, RED)


def v_payoff(img, d, t, dur):
    p = t / dur
    title(d, "Case Solved!", 90, GREEN)
    board(d)
    for i, (x, y) in enumerate(((310, 545), (770, 545), (310, 805), (770, 805))):
        string(d, (x, y), (540, 1090), seg(p, .4 + i * .04, .55 + i * .04))
    spots = (("random code", 310, 620, .02), ("expiry timer", 770, 620, .12), ("SMS", 310, 880, .22), ("ek match", 770, 880, .32))
    for i, (lab, x, y, at) in enumerate(spots):
        k = back(seg(p, at, at + .12))
        if k > .05:
            rect_s(d, x - 185 * k, y - 75 * k, x + 185 * k, y + 75 * k, INK, 6, 1, WHITE, 95 + i)
            tx(d, (x, y), lab, int(46 * max(.3, k)), INK)
            pin(d, x, y - 75 * k)
    k = back(seg(p, .58, .72))
    if k > .05:
        rect_s(d, 540 - 350 * k, 1090, 540 + 350 * k, 1090 + 240 * k, INK, 8, 1, YEL, 99)
        if k > .85:
            tx(d, (540, 1160), "saboot:", 46, BLUE, "ink")
            tx(d, (540, 1250), "SIM aapke paas hai", 52, INK)
        pin(d, 540, 1090, GREEN)
    if p > .7: confetti(d, t - .7 * dur)


def v_end(img, d, t, dur):
    p = t / dur
    tx(d, (540, 365), "Kal ka case", 76, GRAY, "ink")
    tx(d, (540, 475), "Chip vs Patti", 88, RED)
    board(d, 560, 1210)
    for i, (x, lab) in enumerate(((320, "kaali patti"), (760, "chip"))):
        y = 820 + 18 * math.sin(t * 4 + i * 3)
        rect_s(d, x - 165, y - 110, x + 165, y + 110, INK, 7, 1, BLUE if i else (90, 160, 120), 110 + i)
        if i == 0: d.rectangle([x - 162, y - 70, x + 162, y - 20], fill=INK)
        else:
            d.rounded_rectangle([x - 115, y - 45, x - 25, y + 30], radius=12, fill=YEL, outline=INK, width=4)
            stroke(d, [(x - 115, y - 8), (x - 25, y - 8)], INK, 4)
            stroke(d, [(x - 70, y - 45), (x - 70, y + 30)], INK, 4)
        tx(d, (x, 990), lab, 44, INK)
    s = 1 + .08 * math.sin(t * 8)
    ell_s(d, 540, 820, 55 * s, 55 * s, INK, 7, 1, WHITE)
    tx(d, (540, 820), "VS", int(48 * s), RED, "mono")
    magnifier(d, 540 + 200 * math.sin(t * 2), 1100, 50)
    bs = 1 + .06 * math.sin(t * 8); w2, h2 = 320 * bs, 100 * bs
    d.rounded_rectangle([540 - w2 / 2, 1320 - h2 / 2, 540 + w2 / 2, 1320 + h2 / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1320), "follow", int(62 * bs), WHITE)


VIS = {"hook": v_hook, "question": v_question, "make": v_make, "store": v_store, "sms": v_sms, "match": v_match,
       "expire": v_expire, "warn": v_warn, "payoff": v_payoff, "end": v_end}
