"""Day 12 visuals: how a QR code still works when torn.
New technique: a piece physically rips off the code (ragged edge, falling layer) and the missing
blocks rebuild tile by tile.

The drawn code is DECORATIVE ONLY: 23x23 (not a real QR size), random modules, no timing pattern
and no format information, so it encodes nothing and cannot be scanned."""
import math, random
from PIL import Image, ImageDraw, ImageChops
from engine import *

WHITE = (255, 255, 255)
N, C, Q = 23, 24, 2                      # modules, cell px, quiet-zone cells
SIDE = (N + 2 * Q) * C                   # card size


def finder_origin():
    return [(0, 0), (N - 7, 0), (0, N - 7)]


def build_cells():
    r = random.Random(12)
    cells = {}
    for j in range(N):
        for i in range(N):
            cells[(i, j)] = r.random() < .47
    for fx, fy in finder_origin():
        for j in range(-1, 8):
            for i in range(-1, 8):
                k = (fx + i, fy + j)
                if k not in cells: continue
                if 0 <= i < 7 and 0 <= j < 7:
                    cells[k] = max(abs(i - 3), abs(j - 3)) != 2
                else:
                    cells[k] = False
    return cells


CELLS = build_cells()


def box(i, j):
    x, y = (i + Q) * C, (j + Q) * C
    return [x, y, x + C - 1, y + C - 1]


def card(cells=CELLS):
    l = Image.new("RGBA", (SIDE, SIDE), WHITE + (255,))
    d = ImageDraw.Draw(l)
    for (i, j), on in cells.items():
        if on: d.rectangle(box(i, j), fill=INK + (255,))
    d.rectangle([0, 0, SIDE - 1, SIDE - 1], outline=INK + (255,), width=6)
    return l


def jag(a, b, n=13, amp=17, seed=4):
    r = random.Random(seed)
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    pts = [a]
    for k in range(1, n):
        o = r.uniform(.35, 1) * amp * (1 if k % 2 else -1)
        pts.append((a[0] + dx * k / n - dy / L * o, a[1] + dy * k / n + dx / L * o))
    pts.append(b)
    return pts


def torn(edge, corner):
    """Split the card along a jagged edge. Returns (rest, piece, missing module keys)."""
    mask = Image.new("L", (SIDE, SIDE), 0)
    ImageDraw.Draw(mask).polygon(edge + [corner], fill=255)
    full = card()
    rest, piece = full.copy(), full.copy()
    a = full.split()[3]
    rest.putalpha(ImageChops.subtract(a, mask))
    piece.putalpha(mask)
    ImageDraw.Draw(piece).line(edge, fill=RED + (255,), width=5)
    miss = [k for k in CELLS
            if mask.getpixel(((k[0] + Q) * C + C // 2, (k[1] + Q) * C + C // 2)) > 0]
    return rest, piece, miss


EDGE = jag((SIDE, SIDE - 15 * C), (SIDE - 15 * C, SIDE))
REST, PIECE, MISS = torn(EDGE, (SIDE, SIDE))
MISS.sort(key=lambda k: (k[0] + k[1], k[0]))
BIG_EDGE = jag((15 * C, 0), (0, 15 * C), 14, 20, 9)
BREST, BPIECE, _ = torn(BIG_EDGE, (0, 0))


def put(img, layer, cx, cy, s=1.0, ang=0):
    paste_rot(img, layer, (cx, cy), ang, s)


def to_screen(x, y, cx, cy, s):
    return cx + (x - SIDE / 2) * s, cy + (y - SIDE / 2) * s


def title(img, d, s, size=80, col=RED, y=328):
    while F(size).getlength(s) > 840: size -= 3
    tx(d, (540, y), s, size, col)


def pill(d, cx, cy, s, size=46, col=INK, fill=WHITE, seed=33):
    w = F(size).getlength(s) / 2 + 30
    rect_s(d, cx - w, cy - size * .85, cx + w, cy + size * .85, INK, 5, 1, fill, seed, 1.5)
    tx(d, (cx, cy), s, size, col)


def laser(img, d, cx, cy, half, t, col=RED):
    y = cy + half * math.sin(t * 5)
    glow(img, cx - half, y - 4, cx + half, y + 4, col, 10, 190)
    d = ImageDraw.Draw(img)
    d.line([cx - half, y, cx + half, y], fill=col, width=7)
    return d


def corners(d, cx, cy, half, col=BLUE, L=80):
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = cx + sx * half, cy + sy * half
            stroke(d, [(x - sx * L, y), (x, y), (x, y - sy * L)], col, 12, 1, 1.6, 60 + sx + 3 * sy)


# ------------------------------------------------------------------ scenes
def v_hook(img, d, t, dur):
    p = t / dur
    title(img, d, "QR code phaad diya!", 84, RED, 330)
    cx, cy, s = 540, 790, 1.0
    ripped = p > .24
    if not ripped:
        put(img, card(), cx, cy, s)
        d = ImageDraw.Draw(img)
        pts = [to_screen(x, y, cx, cy, s) for x, y in EDGE]
        stroke(d, pts, RED, 10, seg(p, .04, .23), 1.5, 21)
    else:
        k = ease_io(seg(p, .24, .5))
        put(img, REST, cx, cy, s)
        put(img, PIECE, cx + 40 * k, cy + 130 * k * k + 10 * k, s, -20 * k)
    d = ImageDraw.Draw(img)
    if .5 < p < .72:
        corners(d, cx, cy, 350)
        d = laser(img, d, cx, cy, 320, t)
    if p >= .72:
        corners(d, cx, cy, 350, GREEN)
        k = back(seg(p, .72, .82))
        rect_s(d, 540 - 330 * k, 1310 - 85 * k, 540 + 330 * k, 1310 + 85 * k, INK, 8, 1, YEL, 22, 1.5)
        tx(d, (490, 1310), "BEEP! Scan ho gaya", int(56 * max(.2, k)), INK)
        check_s(d, 540 + 285 * k, 1305, 24 * k, GREEN, 14)


def v_question(img, d, t, dur):
    p = t / dur
    title(img, d, "Gayab hissa aaya kahan se?", 74, INK)
    cx, cy, s = 540, 760, .98
    put(img, REST, cx, cy, s)
    d = ImageDraw.Draw(img)
    pts = [to_screen(x, y, cx, cy, s) for x, y in EDGE + [(SIDE, SIDE), EDGE[0]]]
    stroke(d, pts, RED, 8, seg(p, .05, .35), 2.5, 31)
    hole = to_screen(SIDE - 105, SIDE - 105, cx, cy, s)
    tx(d, hole, "?", int(150 + 30 * math.sin(t * 6)), RED, "mono")
    # phone asking
    k = back(seg(p, .3, .45))
    if k > .05:
        rect_s(d, 230 - 100 * k, 1270 - 150 * k, 230 + 100 * k, 1270 + 150 * k, INK, 8, 1, (60, 66, 84), 32, 2)
        tx(d, (230, 1260), "?!", int(84 * k), YEL, "mono")
        arrow_s(d, 350, 1250, 690, 1095, BLUE, 9, seg(p, .45, .7), 33)
    if p > .65:
        pill(d, 690, 1320, "jaankari kahan se?", 44, BLUE)


def v_finders(img, d, t, dur):
    p = t / dur
    title(img, d, "3 bade chaukor", 86, BLUE)
    cx, cy, s = 540, 830, 1.0
    ang = 90 * (1 - ease_io(seg(p, .62, .82)))
    if p < .5: ang = 0
    elif p < .62: ang = 90 * ease_io(seg(p, .5, .6))
    put(img, card(), cx, cy, s, ang)
    d = ImageDraw.Draw(img)
    for n, (fx, fy) in enumerate(finder_origin()):
        k = back(seg(p, .05 + n * .12, .15 + n * .12))
        if k <= .05: continue
        x, y = (fx + Q + 3.5) * C - SIDE / 2, (fy + Q + 3.5) * C - SIDE / 2
        a = math.radians(-ang)                      # PIL rotates counter-clockwise
        rx, ry = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
        px, py = cx + rx, cy + ry
        r = (100 + 8 * math.sin(t * 8 + n)) * k
        rect_s(d, px - r, py - r, px + r, py + r, RED, 11, 1, None, 40 + n, 2.5)
        d.ellipse([px - 32, py - 32, px + 32, py + 32], fill=YEL, outline=INK, width=5)
        tx(d, (px, py), str(n + 1), 40, INK, "mono")
    if p < .5:
        pill(d, 540, 1300, "code yahan hai!", 56, INK, YEL)
    elif p < .8:
        pill(d, 540, 1300, "ulta-teda ho gaya?", 54, RED)
    else:
        arrow_s(d, 120, 1020, 120, 660, GREEN, 14, 1, 45)
        tx(d, (135, 1085), "upar", 46, GREEN)
        pill(d, 540, 1300, "phone seedha kar leta hai", 52, GREEN)


def v_data(img, d, t, dur):
    p = t / dur
    title(img, d, "Chhote dabbe = DATA", 80, INK)
    cx, cy, s = 540, 660, .74
    put(img, card(), cx, cy, s)
    d = ImageDraw.Draw(img)
    zx, zy = 9, 9
    a = to_screen((zx + Q) * C, (zy + Q) * C, cx, cy, s)
    b = to_screen((zx + 6 + Q) * C, (zy + 2 + Q) * C, cx, cy, s)
    rect_s(d, a[0], a[1], b[0], b[1], RED, 8, seg(p, .1, .25), None, 50)
    stroke(d, [(a[0], b[1]), (110, 1045)], RED, 5, seg(p, .2, .35), 1, 51)
    stroke(d, [(b[0], b[1]), (970, 1045)], RED, 5, seg(p, .2, .35), 1, 52)
    w = 143
    for j in range(2):
        for i in range(6):
            n = j * 6 + i
            k = back(seg(p, .3 + n * .03, .4 + n * .03))
            if k <= .05: continue
            x, y = 111 + i * w + w / 2, 1100 + j * w
            on = CELLS[(zx + i, zy + j)]
            h = 66 * k
            d.rectangle([x - h, y - h, x + h, y + h], fill=INK if on else WHITE, outline=INK, width=5)
            tx(d, (x, y), "1" if on else "0", int(72 * k), YEL if on else BLUE, "mono")
    if p > .78:
        pill(d, 540, 1380, "asli message", 46, RED, YEL)


def v_rs(img, d, t, dur):
    p = t / dur
    title(img, d, "Extra hisaab", 92, RED)
    pill(d, 540, 440, "Reed-Solomon", 58, INK, YEL)

    def blk(x, y, lab, col, k):
        if k <= .05: return
        h = 72 * k
        rect_s(d, x - h, y - h, x + h, y + h, INK, 7, 1, col, int(x + y) % 90, 1.5)
        tx(d, (x, y), lab, int(64 * k), INK, "mono")

    tx(d, (540, 570), "aasaan example:", 46, GRAY, "ink")
    lost = p > .5
    found = p > .74
    blk(200, 690, "3", (205, 232, 255), back(seg(p, .08, .18)))
    tx(d, (320, 690), "+", 76, INK, "mono")
    blk(440, 690, "?" if lost and not found else "5", (255, 190, 185) if lost and not found else (205, 232, 255),
        back(seg(p, .14, .24)))
    tx(d, (640, 690), "=", 76, INK, "mono")
    blk(820, 690, "8", YEL, back(seg(p, .26, .36)))
    tx(d, (200, 800), "data", 46, BLUE, "ink"); tx(d, (440, 800), "data", 46, BLUE, "ink")
    tx(d, (820, 800), "extra", 46, RED, "ink")
    if lost and not found:
        cross_s(d, 440, 690, 92, RED, 14, seg(p, .5, .6))
        pill(d, 540, 930, "ek number mit gaya!", 52, RED)
    if found:
        check_s(d, 520, 600, 36, GREEN, 14, seg(p, .74, .82))
        pill(d, 540, 930, "8 - 3 = 5, wapas!", 56, GREEN)
    # data blocks + check blocks, as printed in the code
    for i in range(10):
        k = back(seg(p, .2 + i * .025, .3 + i * .025))
        if k <= .05: continue
        x = 130 + i * 91
        extra = i >= 6
        h = 38 * k
        d.rectangle([x - h, 1150 - h, x + h, 1150 + h], fill=YEL if extra else INK, outline=INK, width=5)
    if p > .45:
        tx(d, (358, 1240), "data", 52, INK)
        tx(d, (812, 1240), "extra hisaab", 52, RED)
    tx(d, (540, 1380), "(asli maths thoda zyada tez hai)", 44, GRAY, "ink")


def v_rebuild(img, d, t, dur):
    p = t / dur
    title(img, d, "Tile by tile wapas!", 82, GREEN)
    cx, cy, s = 540, 850, 1.22
    layer = REST.copy()
    ld = ImageDraw.Draw(layer)
    ld.rectangle([SIDE - 15 * C, SIDE - 15 * C, SIDE, SIDE], fill=None)
    for k_ in MISS:
        b = box(*k_)
        ld.rectangle(b, fill=(255, 238, 236, 255), outline=(232, 150, 140, 255), width=2)
    done = seg(p, .12, .82) * len(MISS)
    flying = []
    for n, k_ in enumerate(MISS):
        if n >= done: break
        age = done - n
        b = box(*k_)
        if age < 5:
            flying.append((b, CELLS[k_], age / 5))
        else:
            ld.rectangle(b, fill=(INK if CELLS[k_] else WHITE) + (255,))
            if p < .86: ld.rectangle(b, outline=(40, 170, 100, 255), width=2)
    put(img, layer, cx, cy, s)
    d = ImageDraw.Draw(img)
    for b, on, a in flying:
        x, y = to_screen((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, cx, cy, s)
        h = C * s / 2 * (1 + 2.2 * (1 - a))
        y -= 90 * (1 - ease_out(a))
        d.rectangle([x - h, y - h, x + h, y + h], fill=INK if on else YEL, outline=GREEN, width=5)
    count = min(len(MISS), int(done))
    pill(d, 540, 1345, "rebuild: %d / %d dabbe" % (count, len(MISS)), 54, INK, YEL)
    if p > .84:
        check_s(d, 900, 470, 50, GREEN, 18, seg(p, .84, .94))


def v_levels(img, d, t, dur):
    p = t / dur
    title(img, d, "Kitna nuksaan jhel sakta hai?", 70, INK)
    tx(d, (540, 450), "4 levels (approx.)", 52, GRAY, "ink")
    base = 1260
    for i, (lab, v, col) in enumerate((("L", 7, BLUE), ("M", 15, GREEN), ("Q", 25, (240, 150, 40)), ("H", 30, RED))):
        x = 180 + i * 240
        k = ease_out(seg(p, .08 + i * .15, .32 + i * .15))
        h = 21 * v * k
        if h > 4:
            rect_s(d, x - 75, base - h, x + 75, base, INK, 7, 1, col, 70 + i, 1.8)
            tx(d, (x, base - h - 55), "~%d%%" % int(round(v * k)), 62, col, "mono")
        ell_s(d, x, base + 85, 50, 50, INK, 6, 1, WHITE, 80 + i)
        tx(d, (x, base + 85), lab, 54, INK, "mono")
    stroke(d, [(70, base), (1010, base)], INK, 9)
    if p > .75:
        pill(d, 400, 555, "zyada safety = zyada dabbe", 40, INK, YEL)


def v_limit(img, d, t, dur):
    p = t / dur
    title(img, d, "Par ek limit hai!", 88, RED)
    cx, cy, s = 540, 820, 1.0
    k = ease_io(seg(p, .2, .45))
    put(img, BREST, cx, cy, s)
    put(img, BPIECE, cx - 110 * k, cy - 20 * k + 260 * k * k, s * (1 - .25 * k), 30 * k)
    d = ImageDraw.Draw(img)
    if p < .5:
        d = laser(img, d, cx, cy, 320, t)
    else:
        sh = 14 * pop(t, .5 * dur, 6) * math.sin(t * 60)
        corners(d, cx + sh, cy, 345, RED)
        cross_s(d, cx + sh, cy, 210, RED, 34, seg(p, .5, .64))
    if p > .3:
        pill(d, 700, 470, "kona chaukor gaya!", 44, RED)
    if p > .65:
        pill(d, 540, 1330, "SCAN FAIL ho sakta hai", 58, WHITE, RED)


def v_why(img, d, t, dur):
    p = t / dur
    title(img, d, "Dukaan wala ghisa sticker", 74, INK)
    # counter and sticker stand
    rect_s(d, 90, 1190, 990, 1270, INK, 8, 1, (196, 150, 100), 90, 1.5)
    stroke(d, [(200, 1270), (200, 1430)], INK, 12); stroke(d, [(880, 1270), (880, 1430)], INK, 12)
    st = card()
    sd = ImageDraw.Draw(st)
    r = random.Random(8)
    for _ in range(int(26 * seg(p, .05, .4))):
        x, y = r.randint(230, 560), r.randint(60, 560)
        sd.line([x, y, x + r.randint(-70, 70), y + r.randint(-25, 25)], fill=(236, 232, 220, 255), width=4)
    if p > .25:
        g = seg(p, .25, .4)
        for x, y, rr in ((430, 420, 46), (475, 455, 30), (400, 465, 20), (320, 260, 22)):
            sd.ellipse([x - rr * g, y - rr * g, x + rr * g, y + rr * g], fill=(160, 112, 62, 255))
    put(img, st, 370, 850, .82, -3)
    d = ImageDraw.Draw(img)
    tx(d, (640, 480), "daag + scratch", 50, RED, "ink")
    arrow_s(d, 650, 520, 520, 720, RED, 8, seg(p, .15, .35), 91)
    k = ease_io(seg(p, .4, .6))
    px = 1000 - 170 * k
    rect_s(d, px - 105, 700, px + 105, 1080, INK, 9, 1, (60, 66, 84), 92, 2)
    d.rectangle([px - 85, 735, px + 85, 1030], fill=(225, 240, 255))
    if p < .7:
        y = 880 + 120 * math.sin(t * 6)
        d.line([px - 85, y, px + 85, y], fill=RED, width=8)
    else:
        d.rectangle([px - 85, 735, px + 85, 1030], fill=(190, 245, 210))
        check_s(d, px, 880, 55, GREEN, 20, seg(p, .7, .8))
    if p > .76:
        pill(d, 540, 1370, "aksar chal jaata hai!", 56, GREEN)


def v_payoff(img, d, t, dur):
    p = t / dur
    title(img, d, "QR ki taaqat", 90, INK)
    for i, (lab, c, y) in enumerate((("3 kone", BLUE, 500), ("data dabbe", INK, 700), ("extra hisaab", RED, 900))):
        k = back(seg(p, .02 + i * .18, .14 + i * .18))
        if k <= .05: continue
        rect_s(d, 540 - 300 * k, y - 62 * k, 540 + 300 * k, y + 62 * k, INK, 8, 1, WHITE, 100 + i, 2)
        tx(d, (540, y), lab, int(62 * k), c)
        if i < 2 and p > .16 + i * .18:
            tx(d, (540, y + 100), "+", 70, INK, "mono")
    if p > .56:
        k = back(seg(p, .56, .7))
        arrow_s(d, 540, 980, 540, 1045, INK, 10, 1, 110)
        put(img, card(), 540, 1225, max(.1, .54 * k), 4 * math.sin(t * 3))
        d = ImageDraw.Draw(img)
        tx(d, (190, 1225), "phata?", 54, RED)
        tx(d, (890, 1225), "chalega!", 54, GREEN)
        confetti(d, t - .56 * dur)


def v_end(img, d, t, dur):
    p = t / dur
    tx(d, (540, 300), "Kal ka topic", 80, GRAY, "ink")
    title(img, d, "UPI Soundbox", 92, RED, 420)
    rect_s(d, 340, 620, 740, 1070, INK, 10, 1, (60, 66, 84), 120, 2)
    for i in range(3):
        for j in range(3):
            x, y = 470 + i * 70, 720 + j * 65
            d.ellipse([x - 19, y - 19, x + 19, y + 19], fill=(150, 160, 180), outline=INK, width=3)
    d.rectangle([420, 950, 660, 1020], fill=(190, 245, 210), outline=INK, width=4)
    tx(d, (540, 985), "paid!", 44, GREEN, "mono")
    for i in range(3):
        r = 250 + ((t * 120 + i * 60) % 180)
        for a0 in (-32, 148):
            d.arc([540 - r, 845 - r, 540 + r, 845 + r], a0, a0 + 64, fill=BLUE, width=9)
    if p > .25:
        pill(d, 540, 1170, "payment kaise bolta hai?", 54, INK, YEL)
    bs = 1 + .06 * math.sin(t * 8); w2, h2 = 340 * bs, 105 * bs
    d.rounded_rectangle([540 - w2 / 2, 1360 - h2 / 2, 540 + w2 / 2, 1360 + h2 / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1360), "follow", int(62 * bs), WHITE)


VIS = {"hook": v_hook, "question": v_question, "finders": v_finders, "data": v_data, "rs": v_rs,
       "rebuild": v_rebuild, "levels": v_levels, "limit": v_limit, "why": v_why, "payoff": v_payoff,
       "end": v_end}
