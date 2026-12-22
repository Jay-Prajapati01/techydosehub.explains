"""Day 33 visuals: why ads follow you.
New technique: slow-motion millisecond scrubber replaying an ad auction, bids rising in step."""
import math
from PIL import Image, ImageDraw
from engine import *

WHITE = (255, 255, 255)


def title(d, s, size=76, col=INK, y=375):
    while F(size).getlength(s) > 820: size -= 3
    tx(d, (540, y), s, size, col)


def pill(d, cx, cy, s, size=44, col=INK, fill=WHITE, k=1.0, seed=33):
    if k <= .05: return
    size = int(size * min(k, 1.15))
    w = F(size).getlength(s) / 2 + 28
    rect_s(d, cx - w, cy - size * .85, cx + w, cy + size * .85, INK, 5, 1, fill, seed, 1.5)
    tx(d, (cx, cy), s, size, col)


def shoe(d, cx, cy, s=1.0, col=RED, legs=None):
    pts = [(-110, -55), (-40, -60), (0, -15), (80, 0), (115, 25), (110, 55), (-115, 55)]
    d.polygon([(cx + x * s, cy + y * s) for x, y in pts], fill=col, outline=INK)
    d.rounded_rectangle([cx - 118 * s, cy + 45 * s, cx + 118 * s, cy + 70 * s], radius=max(2, int(10 * s)), fill=WHITE, outline=INK, width=4)
    for i in range(3):
        x = cx + (-30 + i * 28) * s
        d.line([x, cy - (30 - i * 9) * s, x + 18 * s, cy - (52 - i * 9) * s], fill=WHITE, width=max(2, int(8 * s)))
    if legs is not None:
        for i, x in enumerate((-60, 55)):
            sw = 30 * math.sin(legs * 14 + i * 3.14)
            d.line([cx + x * s, cy + 70 * s, cx + x * s + sw, cy + 125 * s], fill=INK, width=9)


def person(d, cx, cy, t):
    ell_s(d, cx, cy - 150, 55, 55, INK, 8, 1, (240, 192, 150), 7)
    stroke(d, [(cx, cy - 95), (cx, cy + 40)], INK, 11)
    k = 60 * math.sin(t * 13)
    for s in (-1, 1):
        stroke(d, [(cx, cy + 40), (cx + s * k, cy + 140)], INK, 11, seed=8 + s)
        stroke(d, [(cx, cy - 50), (cx - s * k, cy + 10)], INK, 9, seed=11 + s)


def phone(d, x0, y0, x1, y1, fill=WHITE):
    d.rounded_rectangle([x0, y0, x1, y1], radius=40, fill=fill, outline=INK, width=9)


def v_hook(img, d, t, dur):
    p = t / dur
    title(d, "Joote PEECHE pade!", 84, RED)
    person(d, 800, 900, t)
    for i in range(3):
        x = 560 - i * 185 + 30 * math.sin(t * 5 + i) - 90 * (1 - ease_out(seg(p, i * .1, .3 + i * .1)))
        shoe(d, x, 940 - 30 * abs(math.sin(t * 9 + i)), .75, (RED, BLUE, GREEN)[i], t + i * .3)
    for i in range(6):
        x = 1000 - ((t * 700 + i * 190) % 960)
        stroke(d, [(x, 1090 + i % 3 * 30), (x + 70, 1090 + i % 3 * 30)], GRAY, 6, seed=20 + i)
    pill(d, 540, 1310, "bhaago!!", 66, WHITE, RED, back(seg(p, .1, .25)))


def v_question(img, d, t, dur):
    p = t / dur
    title(d, "Har app mein kaise?", 76)
    for i, lab in enumerate(("news", "video", "game")):
        x = 215 + i * 325
        phone(d, x - 140, 560, x + 140, 1080)
        tx(d, (x, 640), lab, 46, BLUE)
        for y in (720, 760, 990): d.line([x - 95, y, x + 95, y], fill=GRAY, width=10)
        k = back(seg(p, .1 + i * .2, .26 + i * .2))
        if k > .05: shoe(d, x, 870, .85 * k)
    pill(d, 540, 1270, "sirf ek baar dekha tha!", 50, INK, YEL, back(seg(p, .42, .55)))


def v_ids(img, d, t, dur):
    p = t / dur
    title(d, "Cookie + Ad ID", 84)
    rect_s(d, 120, 520, 520, 920, INK, 8, 1, WHITE, 2)
    tx(d, (320, 585), "website", 46, BLUE)
    ell_s(d, 320, 760, 105, 105, INK, 8, 1, (220, 160, 80), 3)
    for x, y in ((-40, -45), (35, -20), (-20, 40), (50, 50), (0, 0)):
        d.ellipse([320 + x - 15, 760 + y - 15, 320 + x + 15, 760 + y + 15], fill=(100, 60, 35))
    phone(d, 580, 520, 940, 920)
    tx(d, (760, 600), "apps", 46, BLUE)
    k = back(seg(p, .35, .5))
    if k > .05:
        pill(d, 760, 730, "ad ID", 58, WHITE, RED, k)
        tx(d, (760, 830), "a7-X9-42", 44, INK, "mono")
    tx(d, (540, 1070), "naam nahi, ek pehchaan number", 46, INK, "ink")
    for i in range(7):
        u = (t * .8 + i / 7) % 1
        x, y = 160 + 760 * u, 1220 + 40 * math.sin(u * 9)
        d.ellipse([x - 18, y - 18, x + 18, y + 18], fill=(220, 160, 80), outline=INK, width=4)
    pill(d, 540, 1350, "aapka digital nishaan", 46, INK, YEL, back(seg(p, .6, .75)))


def v_profile(img, d, t, dur):
    p = t / dur
    title(d, "Pasand ka andaaza", 80)
    ell_s(d, 540, 620, 100, 100, INK, 8, 1, (240, 192, 150), 4)
    tx(d, (540, 620), "?", 100, INK)
    for i, (lab, v, col) in enumerate((("joote", .9, RED), ("cricket", .65, BLUE), ("phone", .45, GREEN), ("khana", .3, (200, 80, 200)))):
        y = 840 + i * 130
        tx(d, (220, y), lab, 46, INK)
        d.rounded_rectangle([340, y - 32, 930, y + 32], radius=20, fill=WHITE, outline=INK, width=5)
        d.rounded_rectangle([346, y - 26, 346 + max(30, 578 * v * ease_out(seg(p, .1 + i * .1, .6 + i * .08))), y + 26], radius=16, fill=col)
    pill(d, 540, 1370, "andaaza, pakka sach nahi", 44, INK, YEL, back(seg(p, .42, .55)))


BIDS = (("joota brand", 9, RED), ("phone brand", 6, BLUE), ("food app", 4, GREEN))


def _auction(d, k):
    for i, (lab, top, col) in enumerate(BIDS):
        x = 240 + i * 300
        h = 80 + 46 * top * k
        d.rectangle([x - 90, 1030 - h, x + 90, 1030], fill=col, outline=INK, width=6)
        tx(d, (x, 985 - h), "%d rs" % max(1, round(top * k)), 46, col, "mono")
        tx(d, (x, 1085), lab, 36, INK)


def v_auction(img, d, t, dur):
    p = t / dur
    title(d, "Ad ki NEELAMI!", 88, RED)
    pill(d, 540, 500, "page khul raha hai...", 44, INK, WHITE)
    d.rounded_rectangle([220, 560, 860, 590], radius=14, fill=WHITE, outline=INK, width=4)
    d.rounded_rectangle([225, 565, 225 + max(20, 630 * seg(p, 0, .9)), 585], radius=9, fill=YEL)
    _auction(d, .3 + .5 * abs(math.sin(t * 5)))
    # auction hammer
    a = math.radians(-60 + 55 * abs(math.sin(t * 6)))
    hx, hy = 540 + 170 * math.cos(a), 1320 + 170 * math.sin(a)
    stroke(d, [(540, 1320), (hx, hy)], (130, 90, 60), 20)
    d.ellipse([hx - 55, hy - 40, hx + 55, hy + 40], fill=(130, 90, 60), outline=INK, width=6)
    d.rectangle([640, 1330, 820, 1370], fill=INK)
    tx(d, (260, 1290), "boli!", 66, BLUE, "ink")


def v_scrub(img, d, t, dur):
    p = t / dur
    title(d, "Slow motion replay", 78)
    k = ease_io(seg(p, .08, .8))
    pill(d, 540, 500, "time: %3d ms" % int(100 * k), 52, WHITE, INK)
    _auction(d, k)
    y = 1230
    stroke(d, [(140, y), (940, y)], INK, 10)
    for i in range(11):
        d.line([140 + 80 * i, y - 18, 140 + 80 * i, y + 18], fill=INK, width=5)
    x = 140 + 800 * k
    d.polygon([(x, y - 25), (x - 28, y - 75), (x + 28, y - 75)], fill=RED, outline=INK)
    tx(d, (170, 1285), "0", 36, INK, "mono"); tx(d, (910, 1285), "100", 36, INK, "mono")
    if p > .8:
        pill(d, 240, 610, "WINNER", 46, INK, YEL, back(seg(p, .8, .9)))
    tx(d, (540, 1365), "example numbers", 38, GRAY, "ink")


def v_follow(img, d, t, dur):
    p = t / dur
    title(d, "Aur joota wapas!", 82)
    phone(d, 290, 480, 790, 1340)
    off = (t * 220) % 260
    for i in range(4):
        y = 540 + i * 200 - off * .6
        if 530 < y < 1200:
            d.line([350, y, 730, y], fill=GRAY, width=14); d.line([350, y + 45, 620, y + 45], fill=GRAY, width=14)
    k = back(seg(p, .2, .45))
    if k > .05:
        rect_s(d, 540 - 210 * k, 930 - 170 * k, 540 + 210 * k, 930 + 170 * k, INK, 8, 1, YEL, 5)
        shoe(d, 540, 945, 1.2 * k)
        tx(d, (540, 930 - 125 * k), "AD", 46, RED)
    pill(d, 540, 1230, "phir wahi!", 54, WHITE, RED, back(seg(p, .55, .7)))


def v_reset(img, d, t, dur):
    p = t / dur
    title(d, "Ad ID: reset / delete", 74)
    phone(d, 190, 470, 890, 1360)
    tx(d, (540, 560), "Settings > Privacy > Ads", 40, INK)
    tx(d, (540, 620), "(naam har phone mein alag)", 36, GRAY, "ink")
    old = p < .55
    pill(d, 540, 770, "ID: a7-X9-42" if old else "ID: -------", 52, INK if old else GRAY, WHITE)
    if .4 < p: cross_s(d, 540, 770, 55, RED, 12, seg(p, .4, .55))
    pill(d, 540, 960, "Reset ad ID", 50, WHITE, BLUE)
    pill(d, 540, 1110, "Delete ad ID", 50, WHITE, RED)
    u = ease_io(seg(p, .1, .4))
    fx, fy = 830 - 150 * u, 1280 - 280 * u
    ell_s(d, fx, fy, 34 - 8 * pop(t, .4 * dur, 6), 34 - 8 * pop(t, .4 * dur, 6), INK, 7, 1, (240, 192, 150), 6)


def v_payoff(img, d, t, dur):
    p = t / dur
    title(d, "Tracking limit = kam peecha", 70)
    k = ease_io(seg(p, .15, .65))
    person(d, 820, 850, t * (1 - .7 * k))
    for i in range(3):
        x = 520 - i * 170 - 300 * k * (i + 1) / 2
        if x > 110: shoe(d, x, 900, .65, (RED, BLUE, GREEN)[i], t)
    y = 1130
    tx(d, (540, y - 70), "tracking", 46, INK)
    d.rounded_rectangle([420, y, 660, y + 100], radius=50, fill=GREEN if k < .5 else GRAY, outline=INK, width=7)
    x = 610 - 140 * k
    d.ellipse([x - 40, y + 10, x + 40, y + 90], fill=WHITE, outline=INK, width=6)
    pill(d, 540, 1340, "ads aayenge, bas kam personal", 44, INK, YEL, back(seg(p, .6, .75)))


def v_end(img, d, t, dur):
    tx(d, (540, 375), "Kal ka topic", 76, GRAY, "ink")
    title(d, "Reels ko kaise pata?", 76, BLUE, 500)
    phone(d, 340, 590, 740, 1110, (40, 42, 56))
    off = (t * 420) % 520
    for i in range(2):
        cy = 850 + i * 520 - off
        if 690 < cy < 1010:
            d.polygon([(510, cy - 60), (510, cy + 60), (605, cy)], fill=WHITE)
    for i in range(3):
        u = (t * .8 + i / 3) % 1
        x, y = 830 + 30 * math.sin(u * 8), 1080 - 420 * u
        d.ellipse([x - 24, y - 24, x, y], fill=RED); d.ellipse([x, y - 24, x + 24, y], fill=RED)
        d.polygon([(x - 24, y - 10), (x + 24, y - 10), (x, y + 24)], fill=RED)
    s = 1 + .06 * math.sin(t * 8)
    d.rounded_rectangle([540 - 160 * s, 1300 - 50 * s, 540 + 160 * s, 1300 + 50 * s], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1300), "follow", int(62 * s), WHITE)


VIS = {"hook": v_hook, "question": v_question, "ids": v_ids, "profile": v_profile, "auction": v_auction,
       "scrub": v_scrub, "follow": v_follow, "reset": v_reset, "payoff": v_payoff, "end": v_end}
