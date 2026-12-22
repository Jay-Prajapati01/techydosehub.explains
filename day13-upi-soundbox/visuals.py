"""Day 13 visuals: how a shop soundbox speaks a payment.
New technique: a relay-race timeline (phone -> bank -> server -> soundbox) with a baton hopping between
stations and a stopwatch, plus a speech waveform stitched together from word tiles."""
import json, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from engine import *

WHITE = (255, 255, 255)
PALE = (255, 252, 225)
ORANGE = (240, 150, 40)
NAMES = ["phone", "bank", "server", "dabba"]
COLS = [BLUE, GREEN, (150, 90, 200), ORANGE]
XS = [160, 415, 665, 915]


def rupee(d, xy, s, size, col=INK):
    d.text(xy, s, font=ImageFont.truetype(FD + "segoeuib.ttf", max(6, int(size))), fill=col, anchor="mm")


def title(d, s, col=RED, size=78, y=300):
    while F(size).getlength(s) > 840: size -= 3
    tx(d, (540, y), s, size, col)


def pill(d, cx, cy, s, size=46, col=INK, fill=WHITE, seed=33, k=1.0):
    if k <= .05: return
    w = F(size).getlength(s) / 2 + 30
    rect_s(d, cx - w * k, cy - size * .85 * k, cx + w * k, cy + size * .85 * k, INK, 5, 1, fill, seed, 1.5)
    tx(d, (cx, cy), s, int(size * k), col)


def phone(d, cx, cy, w, h, seed=630, fill=WHITE):
    rect_s(d, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, INK, 8, 1, fill, seed, 1.5)
    stroke(d, [(cx - w * .14, cy - h / 2 + 22), (cx + w * .14, cy - h / 2 + 22)], INK, 7, 1, 1, seed + 1)


def bank(d, cx, cy, s, col=GREEN, seed=640):
    d.polygon([(cx - 90 * s, cy - 35 * s), (cx, cy - 90 * s), (cx + 90 * s, cy - 35 * s)], fill=col)
    stroke(d, [(cx - 90 * s, cy - 35 * s), (cx, cy - 90 * s), (cx + 90 * s, cy - 35 * s), (cx - 90 * s, cy - 35 * s)], INK, 6, 1, 1.2, seed)
    for i in range(4):
        x = cx - 63 * s + i * 42 * s
        rect_s(d, x - 10 * s, cy - 25 * s, x + 10 * s, cy + 55 * s, INK, 4, 1, WHITE, seed + 2 + i, 1)
    rect_s(d, cx - 95 * s, cy + 60 * s, cx + 95 * s, cy + 82 * s, INK, 5, 1, col, seed + 8, 1)


def server(d, cx, cy, s, t=0, col=(150, 90, 200), seed=660):
    for i in range(3):
        y = cy - 70 * s + i * 62 * s
        rect_s(d, cx - 70 * s, y - 24 * s, cx + 70 * s, y + 24 * s, INK, 5, 1, WHITE, seed + i, 1)
        for j in range(2):
            on = int(t * 7 + i + j * 2) % 3 != 0
            x = cx - 46 * s + j * 26 * s
            d.ellipse([x - 7 * s, y - 7 * s, x + 7 * s, y + 7 * s], fill=col if on else GRAY)
        d.line([(cx + 5 * s, y), (cx + 52 * s, y)], fill=INK, width=max(2, int(5 * s)))


def box(d, cx, cy, s, t=0, talk=False, screen=None, seed=680):
    """The shop soundbox: speaker grille, little screen, status light. No brand."""
    j = 3 * math.sin(t * 34) * s if talk else 0
    cx += j
    rect_s(d, cx - 60 * s, cy - 135 * s, cx + 60 * s, cy - 95 * s, INK, 6, 1, GRAY, seed, 1)
    rect_s(d, cx - 110 * s, cy - 105 * s, cx + 110 * s, cy + 120 * s, INK, 8, 1, ORANGE, seed + 1, 1.5)
    rect_s(d, cx - 82 * s, cy - 80 * s, cx + 82 * s, cy - 25 * s, INK, 5, 1, (205, 240, 215), seed + 2, 1)
    if screen: rupee(d, (cx, cy - 53 * s), screen, 42 * s)
    for r in range(3):
        for c in range(6):
            x, y = cx - 65 * s + c * 26 * s, cy + 15 * s + r * 30 * s
            d.ellipse([x - 7 * s, y - 7 * s, x + 7 * s, y + 7 * s], fill=INK)
    d.ellipse([cx + 82 * s, cy - 100 * s, cx + 100 * s, cy - 82 * s], fill=GREEN if int(t * 4) % 2 else WHITE, outline=INK, width=2)


def rings(d, cx, cy, t, r0, a0, a1, col=RED, n=3, span=150, w=8):
    for i in range(n):
        r = r0 + ((t * 170 + i * span / n) % span)
        d.arc([cx - r, cy - r, cx + r, cy + r], a0, a1, fill=col, width=w)


def icon(d, i, x, y, s, t):
    if i == 0:
        phone(d, x, y, 80 * s, 140 * s, 690)
        d.ellipse([x - 18 * s, y - 18 * s, x + 18 * s, y + 18 * s], fill=BLUE)
    elif i == 1: bank(d, x, y, .75 * s)
    elif i == 2: server(d, x, y, .85 * s, t)
    else: box(d, x, y, .58 * s, t)


def relay(d, t, pos, secs, y=500, clock=True):
    """pos: 0..3 where the baton (the payment message) is along the race."""
    for i in range(3):
        a, b = XS[i] + 80, XS[i + 1] - 80
        for x in range(a, b, 24):
            d.line([(x, y), (min(x + 12, b), y)], fill=GRAY, width=6)
        q = clamp(pos - i)
        if q > 0: stroke(d, [(a, y), (a + (b - a) * q, y)], RED, 10, 1, 1, 700 + i)
    cur = int(clamp(pos + .08, 0, 3))
    for i, x in enumerate(XS):
        if i == cur:
            g = 92 + 6 * math.sin(t * 10)
            d.ellipse([x - g, y - g, x + g, y + g], fill=YEL)
        icon(d, i, x, y, .9, t)
        tx(d, (x, y + 118), NAMES[i], 42, COLS[i] if pos + .08 >= i else GRAY)
    i = min(2, int(pos)); q = clamp(pos - i)
    bx = XS[i] + (XS[i + 1] - XS[i]) * q
    by = y - 95 - 14 * math.sin(math.pi * q) if pos < 3 else y - 105
    d.ellipse([bx - 36, by - 36, bx + 36, by + 36], fill=RED, outline=INK, width=5)
    rupee(d, (bx, by - 4), "\u20b9", 46, WHITE)
    if clock:
        cx, cy = 340, 720
        rect_s(d, cx - 12, cy - 72, cx + 12, cy - 55, INK, 5, 1, INK, 710, 1)
        ell_s(d, cx, cy, 55, 55, INK, 7, 1, WHITE, 711)
        a = secs * 2.1
        stroke(d, [(cx, cy), (cx + 40 * math.sin(a), cy - 40 * math.cos(a))], RED, 7, 1, .6, 712)
        tx(d, (430, cy - 2), "%.1f sec" % secs, 62, INK, "mono", "lm")
        tx(d, (720, cy), "(andaaza)", 38, GRAY, "ink", "lm")


def wave_bars(d, x0, x1, y, amp, col, seed, t=0, reveal=1.0, step=14):
    r = random.Random(seed)
    n = int((x1 - x0) / step)
    for i in range(n):
        h = amp * (.25 + .75 * r.random()) * math.sin(math.pi * (i + .5) / n) ** .5
        h *= 1 + .15 * math.sin(t * 11 + i)
        if i / n <= reveal:
            x = x0 + i * step
            d.rounded_rectangle([x, y - h, x + 8, y + h], radius=4, fill=col)


# ------------------------------------------------------------------ scenes
def v_hook(img, d, t, dur):
    p = t / dur
    k = 1 + .12 * pop(t, 0, 5)
    tx(d, (540, 305), "SUNO!", int(120 * k), RED)
    hl(img, (170, 420, 910, 550), YEL, 230)
    rupee(d, (540, 483), "\u201c\u20b9500 mile!\u201d", 90 + 6 * math.sin(t * 14))
    wave_bars(d, 130, 950, 660, 75, BLUE, 4, t, ease_out(t / 1.4))
    stroke(d, [(70, 1290), (1010, 1290)], INK, 12)
    rect_s(d, 110, 1300, 970, 1440, INK, 7, 1, (224, 190, 140), 720, 2)
    tx(d, (540, 1370), "dukaan ka counter", 46, INK, "ink")
    box(d, 540, 1065, 1.75, t, True, "\u20b9500")
    rings(d, 540, 1060, t, 225, 150, 210)
    rings(d, 540, 1060, t, 225, -30, 30)
    if p > .6:
        pill(d, 540, 790, "yeh dabba bola kaise?", 52, RED, WHITE, 721, back(seg(p, .6, .75)))


def v_question(img, d, t, dur):
    p = t / dur
    title(d, "Kaan kisne bhare?", INK, 86)
    phone(d, 240, 820, 250, 500, 730)
    d.ellipse([170, 700, 310, 840], fill=GREEN, outline=INK, width=5)
    check_s(d, 240, 765, 42, WHITE, 14)
    tx(d, (240, 910), "paid", 58, GREEN)
    tx(d, (240, 1130), "aapka phone", 48, BLUE, "ink")
    box(d, 830, 850, 1.25, t, p > .5, "?" if p < .5 else "\u20b9500")
    tx(d, (830, 1130), "dukaan ka dabba", 48, ORANGE, "ink")
    for x in range(390, 670, 40):
        d.line([(x, 850), (x + 18, 850)], fill=GRAY, width=8)
    cross_s(d, 530, 850, 55, RED, 16, seg(p, .2, .4))
    if p > .3: tx(d, (530, 750), "seedha nahi!", 46, RED, "ink")
    for i, (x, y) in enumerate(((180, 1320), (380, 1260), (700, 1320), (900, 1250))):
        k = back(seg(p, .45 + i * .08, .6 + i * .08))
        if k > .05: tx(d, (x, y + 16 * math.sin(t * 5 + i)), "?", int(130 * k), COLS[i], "mono")
    pill(d, 540, 1400, "beech mein kaun hai?", 50, INK, YEL, 731, back(seg(p, .65, .8)))


def v_approve(img, d, t, dur):
    p = t / dur
    title(d, "Runner 1: aap", BLUE)
    relay(d, t, 0, 0.0)
    phone(d, 540, 1120, 420, 620, 740)
    tx(d, (540, 870), "UPI app", 52, BLUE)
    rupee(d, (540, 955), "\u20b9500", 90)
    tx(d, (540, 1030), "Chai dukaan", 40, GRAY, "ink")
    n = int(4 * seg(p, .2, .6) + .001)
    for i in range(4):
        x = 420 + i * 80
        d.ellipse([x - 24, 1070, x + 24, 1118], fill=INK if i < n else WHITE, outline=INK, width=5)
    if p > .65:
        k = back(seg(p, .65, .8))
        d.ellipse([540 - 105 * k, 1260 - 105 * k, 540 + 105 * k, 1260 + 105 * k], fill=GREEN, outline=INK, width=6)
        check_s(d, 540, 1260, 60 * k, WHITE, 18)
    else:
        for i in range(6):
            x, y = 450 + (i % 3) * 90, 1200 + (i // 3) * 95
            on = int(t * 6) % 6 == i
            ell_s(d, x, y, 32, 32, INK, 5, 1, YEL if on else WHITE, 750 + i, 1)
    pill(d, 190, 1200, "PIN = haan", 42, GREEN, WHITE, 760, back(seg(p, .65, .8)))


def v_bank(img, d, t, dur):
    p = t / dur
    title(d, "Runner 2: bank", GREEN)
    q = ease_io(seg(p, .08, .45))
    relay(d, t, q, 1.2 * q)
    bank(d, 250, 1090, 1.6, BLUE, 770)
    bank(d, 830, 1090, 1.6, GREEN, 790)
    tx(d, (250, 1280), "aapka khata", 48, BLUE, "ink")
    tx(d, (830, 1280), "dukaandaar", 48, GREEN, "ink")
    arrow_s(d, 400, 1090, 680, 1090, INK, 8, seg(p, .2, .4), 800)
    for i in range(3):
        u = seg(p, .3 + i * .1, .62 + i * .1)
        if 0 < u < 1:
            x = 300 + 480 * ease_io(u); y = 1050 - 170 * math.sin(math.pi * u)
            d.ellipse([x - 40, y - 40, x + 40, y + 40], fill=YEL, outline=INK, width=5)
            rupee(d, (x, y - 3), "\u20b9", 50)
    m = ease_io(seg(p, .4, .8))
    for x, v, c, seed in ((250, 2000 - int(500 * m), RED, 801), (830, 800 + int(500 * m), GREEN, 802)):
        rect_s(d, x - 130, 835, x + 130, 935, INK, 6, 1, WHITE, seed, 1.5)
        rupee(d, (x, 882), "\u20b9%d" % v, 56, c)
    tx(d, (540, 795), "(example balance)", 34, GRAY, "ink")
    pill(d, 540, 1400, "UPI network ke zariye", 48, INK, YEL, 803, back(seg(p, .55, .7)))


def v_server(img, d, t, dur):
    p = t / dur
    title(d, "Runner 3: server", (150, 90, 200))
    q = ease_io(seg(p, .05, .35))
    relay(d, t, 1 + q, 1.2 + .8 * q)
    server(d, 300, 1070, 2.4, t)
    tx(d, (300, 1310), "payment company", 44, (150, 90, 200), "ink")
    rect_s(d, 540, 850, 1000, 1290, INK, 8, 1, (40, 46, 60), 810, 2)
    tx(d, (770, 900), "server ka log", 40, WHITE, "ink")
    for i, (s, c) in enumerate((("amount: 500", WHITE), ("dukaan: #042", WHITE), ("status: ...", YEL))):
        if p > .2 + i * .12:
            if i == 2 and p > .65: s, c = "status: SUCCESS", (80, 240, 140)
            tx(d, (575, 990 + i * 95), s, 42, c, "mono", "lm")
    if p > .65:
        check_s(d, 770, 1240, 45, (80, 240, 140), 16, seg(p, .65, .75))
        pill(d, 540, 1400, "paisa pahunch gaya!", 52, GREEN, WHITE, 811, back(seg(p, .65, .8)))


def v_push(img, d, t, dur):
    p = t / dur
    title(d, "Sandesh: dabbe ko!", ORANGE)
    q = ease_io(seg(p, .1, .55))
    relay(d, t, 2 + q, 2.0 + .8 * q)
    server(d, 200, 1100, 1.6, t)
    box(d, 870, 1110, 1.2, t, False, "\u20b9500" if p > .65 else None)
    # tower
    stroke(d, [(480, 1230), (540, 900), (600, 1230)], INK, 9, 1, 1, 820)
    for i, y in enumerate((1000, 1110)):
        w = 22 + (y - 900) * .14
        stroke(d, [(540 - w, y), (540 + w, y)], INK, 6, 1, 1, 821 + i)
    rings(d, 540, 900, t, 30, 200, 340, BLUE, 3, 100, 6)
    path = [(280, 1030), (540, 880), (800, 1010)]
    for a, b in zip(path, path[1:]):
        for i in range(8):
            x, y = a[0] + (b[0] - a[0]) * i / 8, a[1] + (b[1] - a[1]) * i / 8
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=GRAY)
    u = seg(p, .15, .65)
    if 0 < u < 1:
        a, b, v = (path[0], path[1], u * 2) if u < .5 else (path[1], path[2], u * 2 - 1)
        x, y = a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v
        rect_s(d, x - 55, y - 36, x + 55, y + 36, INK, 6, 1, YEL, 823, 1)
        stroke(d, [(x - 55, y - 36), (x, y + 6), (x + 55, y - 36)], INK, 5, 1, .5, 824)
    pill(d, 540, 1310, "dabbe ka apna SIM / network", 44, INK, WHITE, 825, back(seg(p, .4, .55)))
    pill(d, 540, 1410, "aksar IoT protocol (jaise MQTT)", 40, BLUE, YEL, 826, back(seg(p, .65, .8)))


def _stitch_times(dur):
    """Times at which the narrator says the four tiles, so they snap in on the words."""
    try:
        w = json.loads((Path(__file__).parent / "audio" / "scene8.json").read_text(encoding="utf-8"))
        return [w[6]["start"], w[7]["start"], w[8]["start"], w[9]["start"]]
    except (OSError, IndexError, KeyError):
        return [dur * f for f in (.55, .63, .72, .82)]


def v_stitch(img, d, t, dur):
    p = t / dur
    title(d, "Awaaz ke tukde jodo", BLUE)
    relay(d, t, 3, 2.8 + .4 * seg(p, .5, .9))
    tiles = [("paanch", BLUE), ("sau", GREEN), ("rupaye", (150, 90, 200)), ("mile!", RED)]
    starts = [(250, 880), (800, 930), (330, 1270), (780, 1250)]
    at = _stitch_times(dur)
    d.line([(80, 1080), (1000, 1080)], fill=(220, 212, 190), width=5)
    for i, ((w, c), (sx, sy)) in enumerate(zip(tiles, starts)):
        fx, fy = 180 + i * 240, 1080
        u = ease_io((t - (at[i] - .45)) / .45)
        bob = (1 - u) * 14 * math.sin(t * 4 + i * 2)
        x, y = sx + (fx - sx) * u, sy + (fy - sy) * u + bob
        if t < .1 * i + .15: continue
        rect_s(d, x - 112, y - 115, x + 112, y + 115, INK, 7, 1, YEL if u >= 1 else WHITE, 830 + i, 1.5)
        wave_bars(d, x - 92, x + 98, y - 30, 58, c, 40 + i, t if u >= 1 else 0)
        tx(d, (x, y + 65), w, 48, INK)
    head = seg(t, at[0], at[-1] + .6)
    if 0 < head < 1:
        x = 70 + 940 * head
        stroke(d, [(x, 940), (x, 1220)], RED, 9, 1, .5, 840)
    if t > at[0]:
        box(d, 180, 1330, .7, t, True, "\u20b9500")
        rings(d, 180, 1320, t, 100, -35, 35, RED, 3, 90, 6)
    pill(d, 650, 1435, "recorded ya computer awaaz", 42, INK, WHITE, 841, back(seg(p, .2, .35)))


def v_why(img, d, t, dur):
    p = t / dur
    title(d, "Screenshot pe bharosa?", RED, 76)
    phone(d, 280, 800, 360, 700, 850)
    d.ellipse([210, 560, 350, 700], fill=GREEN, outline=INK, width=5)
    check_s(d, 280, 625, 42, WHITE, 14)
    tx(d, (280, 760), "Payment done", 40)
    rupee(d, (280, 840), "\u20b9500", 76)
    tx(d, (280, 930), "(photo / edit)", 38, GRAY, "ink")
    if p > .25:
        k = back(seg(p, .25, .38))
        lay = Image.new("RGBA", (380, 150), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle([8, 8, 371, 141], radius=18, fill=(255, 255, 255, 235), outline=RED + (255,), width=12)
        ld.text((190, 75), "NAKLI?", font=F(76), fill=RED + (255,), anchor="mm")
        paste_rot(img, lay, (280, 1020), 14, max(.2, k + 1.2 * pop(t, .25 * dur, 10)))
        d = ImageDraw.Draw(img)
    box(d, 790, 790, 1.5, t, p > .5, "\u20b9500" if p > .5 else "...")
    if p > .5: rings(d, 790, 780, t, 190, -115, -65, GREEN, 3, 80, 7)
    k = back(seg(p, .55, .68))
    if k > .05:
        d.ellipse([790 - 80 * k, 1100 - 80 * k, 790 + 80 * k, 1100 + 80 * k], fill=GREEN, outline=INK, width=6)
        check_s(d, 790, 1100, 45 * k, WHITE, 16)
    pill(d, 540, 1270, "dukaandaar, dhyan do!", 52, INK, YEL, 851, back(seg(p, .4, .52)))
    pill(d, 540, 1395, "dabbe / app mein check karo", 46, GREEN, WHITE, 852, back(seg(p, .65, .78)))


def v_payoff(img, d, t, dur):
    p = t / dur
    title(d, "Poori relay race!", INK, 82)
    pos = 3 * seg(p, .05, .72)
    secs = float(__import__("numpy").interp(pos, [0, 1, 2, 3], [0, 1.2, 2.0, 2.8]))
    relay(d, t, pos, secs, 500)
    rows = [("1. aap: PIN se haan", BLUE), ("2. bank: paisa bheja", GREEN),
            ("3. server: sandesh", (150, 90, 200)), ("4. dabba: bol pada", ORANGE)]
    for i, (s, c) in enumerate(rows):
        k = back(seg(pos, i - .15, i + .25)) if i else back(seg(p, .02, .12))
        if k <= .05: continue
        y = 880 + i * 135
        rect_s(d, 540 - 400 * k, y - 55 * k, 540 + 400 * k, y + 55 * k, INK, 7, 1, WHITE, 860 + i, 1.5)
        tx(d, (540, y), s, int(52 * k), c)
    if p > .72:
        rupee(d, (540, 1420), "\u201c\u20b9500 mile!\u201d", 66, RED)
        confetti(d, t - .72 * dur)


def v_end(img, d, t, dur):
    p = t / dur
    tx(d, (540, 300), "Kal ka topic", 84, GRAY, "ink")
    tx(d, (540, 440), "FASTag", 110, RED)
    k = (t * .55) % 1
    d.rectangle([60, 1030, 1020, 1100], fill=(112, 112, 118), outline=INK, width=5)
    # gate
    rect_s(d, 770, 760, 850, 1030, INK, 8, 1, YEL, 870, 1)
    ang = math.radians(75 * ease_io(seg(k, .4, .65)))
    ex, ey = 810 - 310 * math.cos(ang), 800 - 310 * math.sin(ang)
    stroke(d, [(810, 800), (ex, ey)], RED, 26, 1, .6, 871)
    for i in (1, 3):
        a, b = i / 5, (i + 1) / 5
        stroke(d, [(810 + (ex - 810) * a, 800 + (ey - 800) * a), (810 + (ex - 810) * b, 800 + (ey - 800) * b)], WHITE, 20, 1, .4, 872 + i)
    # reader on a post
    stroke(d, [(930, 1030), (930, 600), (760, 600)], INK, 14)
    rect_s(d, 690, 580, 790, 640, INK, 6, 1, BLUE, 875, 1)
    if .15 < k < .6: rings(d, 740, 630, t, 30, 100, 170, BLUE, 3, 150, 7)
    # car with a tag on the windscreen
    cx = 90 + 190 * ease_out(seg(k, 0, .35)) + 700 * ease_io(seg(k, .62, 1))
    rect_s(d, cx - 70, 810, cx + 90, 920, INK, 7, 1, (205, 232, 255), 876, 1)
    rect_s(d, cx - 150, 900, cx + 170, 1000, INK, 8, 1, BLUE, 877, 1.5)
    for wx in (cx - 85, cx + 100):
        d.ellipse([wx - 45, 965, wx + 45, 1055], fill=INK); d.ellipse([wx - 16, 994, wx + 16, 1026], fill=GRAY)
    d.rectangle([cx + 35, 830, cx + 75, 855], fill=YEL, outline=INK, width=3)
    tx(d, (540, 1185), "toll gate apne aap", 58, INK)
    tx(d, (540, 1260), "kaise khulta hai?", 58, GREEN)
    bs = 1 + .06 * math.sin(t * 8); w2, h2 = 320 * bs, 100 * bs
    d.rounded_rectangle([540 - w2 / 2, 1390 - h2 / 2, 540 + w2 / 2, 1390 + h2 / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1390), "follow", int(62 * bs), WHITE)


VIS = {"hook": v_hook, "question": v_question, "approve": v_approve, "bank": v_bank, "server": v_server,
       "push": v_push, "stitch": v_stitch, "why": v_why, "payoff": v_payoff, "end": v_end}
