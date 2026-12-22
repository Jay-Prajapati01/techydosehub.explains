"""Day 34 visuals: how Reels guesses what you like.
New technique: live re-ranking race, video cards physically swap places as their score changes."""
import math
from PIL import Image, ImageDraw
from engine import *

WHITE = (255, 255, 255)
DARK = (40, 42, 56)
CARDS = (("cricket", BLUE), ("cooking", GREEN), ("comedy", (200, 80, 200)), ("gaana", RED))


def title(d, s, size=76, col=INK, y=375):
    while F(size).getlength(s) > 820: size -= 3
    tx(d, (540, y), s, size, col)


def pill(d, cx, cy, s, size=44, col=INK, fill=WHITE, k=1.0, seed=33):
    if k <= .05: return
    size = int(size * min(k, 1.15))
    w = F(size).getlength(s) / 2 + 28
    rect_s(d, cx - w, cy - size * .85, cx + w, cy + size * .85, INK, 5, 1, fill, seed, 1.5)
    tx(d, (cx, cy), s, size, col)


def play(d, cx, cy, r, col=WHITE):
    d.polygon([(cx - r * .6, cy - r), (cx - r * .6, cy + r), (cx + r, cy)], fill=col)


def heart(d, cx, cy, r, col=RED):
    d.ellipse([cx - r, cy - r, cx, cy], fill=col); d.ellipse([cx, cy - r, cx + r, cy], fill=col)
    d.polygon([(cx - r, cy - r * .42), (cx + r, cy - r * .42), (cx, cy + r)], fill=col)


def phone(d, x0, y0, x1, y1, fill=DARK):
    d.rounded_rectangle([x0, y0, x1, y1], radius=44, fill=fill, outline=INK, width=9)


def reel(img, cx, cy, i, label=True):
    """one vertical video card, clipped by the caller's layer"""
    d = ImageDraw.Draw(img); name, col = CARDS[i % 4]
    d.rounded_rectangle([cx - 190, cy - 310, cx + 190, cy + 310], radius=30, fill=col, outline=WHITE, width=6)
    play(d, cx, cy - 30, 80)
    if label: tx(d, (cx, cy + 180), name, 52, WHITE)


def feed(img, y0, y1, pos):
    """scrolling reel strip inside a phone screen"""
    d = ImageDraw.Draw(img); phone(d, 310, y0, 770, y1)
    layer = img.copy()
    for i in range(int(pos) - 1, int(pos) + 3):
        reel(layer, 540, (y0 + y1) / 2 + (i - pos) * 650, i)
    box = (328, y0 + 18, 752, y1 - 18)
    img.paste(layer.crop(box), box[:2])


def v_hook(img, d, t, dur):
    p = t / dur
    title(d, "Agli reel rok legi!", 80, RED)
    pos = 3 * ease_io(seg(p, 0, .6))
    feed(img, 480, 1240, pos)
    d = ImageDraw.Draw(img)
    u = (t * 2.2) % 1
    if p < .6: arrow_s(d, 890, 1100 - 200 * u, 890, 900 - 200 * u, INK, 14)
    pill(d, 540, 1340, "shart lagi?" if p < .6 else "ruk gaye na?", 58, INK, YEL, back(seg(p, .15, .3)))


def v_question(img, d, t, dur):
    p = t / dur
    title(d, "Yahi wali kyun?", 84)
    cur = int(t * 14) if p < .65 else 3
    for r in range(5):
        for c in range(6):
            i = r * 6 + c
            x, y = 190 + c * 140, 540 + r * 140
            sel = i == (cur * 11 + 3) % 30
            d.rounded_rectangle([x - 52, y - 52, x + 52, y + 52], radius=14, fill=CARDS[i % 4][1] if sel else WHITE, outline=INK, width=8 if sel else 4)
            play(d, x, y, 22, WHITE if sel else GRAY)
    tx(d, (540, 1250), "crore videos...", 58, BLUE, "ink")
    pill(d, 540, 1360, "kaun chunta hai?", 52, INK, YEL, back(seg(p, .42, .55)))


def v_watch(img, d, t, dur):
    p = t / dur
    title(d, "Kitni der dekha?", 80)
    phone(d, 340, 470, 740, 1090)
    d.rounded_rectangle([360, 500, 720, 1060], radius=30, fill=GREEN)
    play(d, 540, 750, 90)
    k = seg(p, .08, .85)
    d.rounded_rectangle([200, 1150, 880, 1200], radius=22, fill=WHITE, outline=INK, width=5)
    d.rounded_rectangle([206, 1156, 206 + max(36, 668 * k), 1194], radius=18, fill=RED)
    pill(d, 540, 1310, "watch time: %d sec" % int(30 * k), 54, INK, YEL)


def v_replay(img, d, t, dur):
    p = t / dur
    title(d, "Replay = strong signal", 74)
    a = (t * 260) % 360
    d.arc([330, 540, 750, 960], a, a + 290, fill=BLUE, width=34)
    ex, ey = 540 + 193 * math.cos(math.radians(a + 290)), 750 + 193 * math.sin(math.radians(a + 290))
    d.ellipse([ex - 32, ey - 32, ex + 32, ey + 32], fill=BLUE, outline=INK, width=6)
    play(d, 540, 750, 90, INK)
    n = 1 + int(2.99 * seg(p, .15, .7))
    tx(d, (850, 620), "x%d" % n, 90, RED, "mono")
    for i in range(5):
        h = 60 + i * 55
        d.rectangle([290 + i * 105, 1310 - h, 370 + i * 105, 1310], fill=GREEN if i < 1 + 4 * seg(p, .2, .7) else WHITE, outline=INK, width=6)
    tx(d, (540, 1365), "signal", 44, INK)


def v_skip(img, d, t, dur):
    p = t / dur
    title(d, "Skip = kam pasand", 80)
    k = ease_io(seg(p, .3, .55))
    phone(d, 310, 480, 770, 1240)
    layer = img.copy()
    reel(layer, 540, 860 - 720 * k, 2)
    reel(layer, 540, 1580 - 720 * k, 0)
    box = (328, 498, 752, 1222)
    img.paste(layer.crop(box), box[:2]); d = ImageDraw.Draw(img)
    fy = 1100 - 450 * k
    ell_s(d, 850, fy, 45, 45, INK, 8, 1, (240, 192, 150), 9)
    arrow_s(d, 850, fy - 70, 850, fy - 190, INK, 12)
    tx(d, (180, 700), "1 sec!", 54, RED)
    v = 1 - .75 * seg(p, .55, .8)
    tx(d, (240, 1330), "score", 46, INK)
    d.rounded_rectangle([350, 1305, 890, 1355], radius=20, fill=WHITE, outline=INK, width=5)
    d.rounded_rectangle([356, 1311, 356 + 528 * v, 1349], radius=16, fill=RED)


def v_likes(img, d, t, dur):
    p = t / dur
    title(d, "Like + Share bhi", 82)
    heart(d, 310, 760, 130 * (1 + .25 * pop(t, .2 * dur, 6)), RED if p > .2 else GRAY)
    pts = ((690, 760), (850, 660), (850, 870))
    for x, y in pts[1:]:
        stroke(d, [pts[0], (x, y)], INK, 14)
    for i, (x, y) in enumerate(pts):
        d.ellipse([x - 48, y - 48, x + 48, y + 48], fill=BLUE if p > .5 else GRAY, outline=INK, width=7)
    if p > .5:
        for i in range(3):
            u = (t * .9 + i / 3) % 1
            x, y = 690 + 160 * u, 760 - 100 * u
            d.ellipse([x - 15, y - 15, x + 15, y + 15], fill=YEL, outline=INK, width=4)
    for i in range(7):
        u = (t * .6 + i / 7) % 1
        if p > .2: heart(d, 200 + i * 37, 650 - 160 * u, 20)
    pill(d, 310, 1010, "like", 52, WHITE, RED, back(seg(p, .2, .34)))
    pill(d, 770, 1010, "share", 52, WHITE, BLUE, back(seg(p, .5, .64)))
    pill(d, 540, 1260, "sab signal gine jaate hain", 46, INK, YEL, back(seg(p, .45, .58)))


def _race(d, t, scores):
    """cards sorted by live score; rank positions glide between keyframes"""
    def pos(vals, i):
        return sorted(range(4), key=lambda j: -vals[j]).index(i)
    keys, u = scores
    n = min(len(keys) - 2, int(u * (len(keys) - 1)))
    f = ease_io(clamp((u * (len(keys) - 1) - n) * 1.4))
    a, b = keys[n], keys[n + 1]
    for i, (name, col) in enumerate(CARDS):
        y = 580 + 180 * (pos(a, i) + (pos(b, i) - pos(a, i)) * f)
        v = a[i] + (b[i] - a[i]) * f
        d.rounded_rectangle([130, y - 70, 950, y + 70], radius=26, fill=WHITE, outline=INK, width=6)
        d.rounded_rectangle([150, y - 50, 250, y + 50], radius=16, fill=col)
        play(d, 200, y, 24)
        tx(d, (385, y), name, 46, INK)
        d.rounded_rectangle([510, y - 22, 510 + 3.5 * v, y + 22], radius=14, fill=col)
        tx(d, (900, y), "%d" % v, 40, INK, "mono")


KEYS = ((30, 45, 55, 40), (70, 45, 55, 35), (80, 30, 90, 35), (92, 30, 75, 60))


def v_rank(img, d, t, dur):
    title(d, "Har video ko score", 78)
    _race(d, t, (KEYS, seg(t / dur, .1, .85)))
    tx(d, (540, 1320), "top wali aage dikhti hai", 50, BLUE, "ink")


def v_secret(img, d, t, dur):
    p = t / dur
    title(d, "Poora formula? Band!", 78)
    rect_s(d, 230, 620, 850, 1120, INK, 10, 1, DARK, 30)
    for i, s in enumerate(("watch", "replay", "like", "skip")):
        u = (t * .5 + i / 4) % 1
        pill(d, 250 + 290 * u, 500 + 190 * u * u, s, 34, INK, YEL, 1 - .5 * u)
    tx(d, (540, 800 + 8 * math.sin(t * 5)), "?", 190, YEL)
    d.arc([475, 915, 605, 1055], 180, 360, fill=WHITE, width=20)
    d.rounded_rectangle([455, 980, 625, 1080], radius=18, fill=RED, outline=WHITE, width=6)
    arrow_s(d, 540, 1130, 540, 1240, INK, 14, seg(p, .3, .45))
    pill(d, 540, 1310, "bas mota idea", 56, WHITE, BLUE, back(seg(p, .5, .65)))


def v_payoff(img, d, t, dur):
    p = t / dur
    title(d, "Dekhna = vote", 92)
    for i, (s, col) in enumerate((("der tak dekha", GREEN), ("dobara dekha", BLUE), ("like / share", RED))):
        pill(d, 540, 520 + i * 135, "+ " + s, 56, WHITE, col, back(seg(p, .05 + i * .14, .18 + i * .14)))
    k = ease_out(seg(p, .45, .65))
    y = 870 + 150 * k
    rect_s(d, 470, y - 40, 610, y + 90, INK, 6, 1, WHITE, 31)
    heart(d, 540, y + 20, 40)
    rect_s(d, 340, 1110, 740, 1300, INK, 9, 1, YEL, 32)
    d.line([450, 1110, 630, 1110], fill=INK, width=20)
    tx(d, (540, 1205), "VOTE", 80, INK)
    if p > .65:
        pill(d, 540, 1380, "aap hi ne sikhaya!", 46, INK, WHITE, back(seg(p, .42, .55)))
        confetti(d, t - .65 * dur)


def v_end(img, d, t, dur):
    p = t / dur
    tx(d, (540, 375), "Kal ka topic", 76, GRAY, "ink")
    title(d, "I am not a robot?", 80, BLUE, 500)
    rect_s(d, 170, 700, 910, 940, INK, 8, 1, WHITE, 34)
    rect_s(d, 230, 765, 340, 875, INK, 8, 1, WHITE, 35)
    check_s(d, 285, 820, 40, GREEN, 16, seg(p, .35, .55))
    tx(d, (625, 820), "I am not a robot", 48, INK)
    u = ease_io(seg(p, .05, .35))
    x, y = 800 - 500 * u, 1080 - 250 * u
    d.polygon([(x, y), (x, y + 90), (x + 25, y + 68), (x + 45, y + 108), (x + 68, y + 96), (x + 48, y + 60), (x + 80, y + 56)], fill=WHITE, outline=INK, width=5)
    tx(d, (540, 1140), "ek click se kaise pehchana?", 48, INK)
    s = 1 + .06 * math.sin(t * 8)
    d.rounded_rectangle([540 - 160 * s, 1310 - 50 * s, 540 + 160 * s, 1310 + 50 * s], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1310), "follow", int(62 * s), WHITE)


VIS = {"hook": v_hook, "question": v_question, "watch": v_watch, "replay": v_replay, "skip": v_skip,
       "likes": v_likes, "rank": v_rank, "secret": v_secret, "payoff": v_payoff, "end": v_end}
