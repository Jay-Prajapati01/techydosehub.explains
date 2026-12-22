"""Day 15 visuals: how an ATM counts notes.
New technique: machine cutaway with turning rollers, notes peeled one at a time through sensor gates,
a live thickness graph that spikes on a double note, and a diverter flap that drops it in the reject bin.
Notes are deliberately plain coloured slips: no currency design, no bank brands."""
import math
from PIL import Image, ImageDraw
from engine import *

WHITE = (255, 255, 255)
STEEL = (214, 218, 226)
DARK = (44, 50, 66)
ORANGE = (240, 150, 40)
PINK = (240, 140, 170)
MINT = (130, 205, 160)
SKY = (140, 190, 245)
CASS = [(MINT, "A"), (SKY, "B"), (PINK, "C")]


def title(d, s, size=80, col=RED, y=310):
    while F(size).getlength(s) > 830: size -= 3
    tx(d, (540, y), s, size, col)


def pill(d, cx, cy, s, size=46, col=INK, fill=WHITE, seed=33):
    w = F(size).getlength(s) / 2 + 30
    rect_s(d, cx - w, cy - size * .85, cx + w, cy + size * .85, INK, 5, 1, fill, seed, 1.5)
    tx(d, (cx, cy), s, size, col)


def slip(d, x, y, col, w=150, h=18, ang=0.0):
    """Side view of a note: a thin plain coloured strip."""
    c, s = math.cos(ang), math.sin(ang)
    pts = [(x + a * c - b * s, y + a * s + b * c) for a, b in ((-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2))]
    d.polygon(pts, fill=col, outline=INK, width=4)


def flat(d, x, y, col, w=200, h=100):
    d.rounded_rectangle([x - w/2, y - h/2, x + w/2, y + h/2], radius=12, fill=col, outline=INK, width=5)


def roller(d, x, y, r, ang, col=DARK):
    d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=INK, width=6)
    for k in range(4):
        a = ang + k * math.pi / 2
        d.line([(x, y), (x + (r - 10) * math.cos(a), y + (r - 10) * math.sin(a))], fill=WHITE, width=7)
    d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=YEL, outline=INK, width=4)


def cassette(d, x0, y0, x1, y1, col, lab, fill_n=9):
    rect_s(d, x0, y0, x1, y1, INK, 7, 1, STEEL, int(x0) % 89, 1.6)
    for i in range(fill_n):
        slip(d, (x0 + x1) / 2, y1 - 26 - i * 19, col, (x1 - x0) - 60, 16)
    pill(d, (x0 + x1) / 2, y0 + 40, lab, 34, INK, col, int(y0) % 83)


def path_pt(pts, u):
    L = [math.hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(pts, pts[1:])]
    g = clamp(u) * sum(L)
    for (a, b), l in zip(zip(pts, pts[1:]), L):
        if g <= l:
            k = g / l
            return a[0] + (b[0]-a[0]) * k, a[1] + (b[1]-a[1]) * k, math.atan2(b[1]-a[1], b[0]-a[0])
        g -= l
    a, b = pts[-2], pts[-1]
    return b[0], b[1], math.atan2(b[1]-a[1], b[0]-a[0])


def track(d, pts, gap=34):
    for off in (-gap, gap):
        stroke(d, [(x, y + off) for x, y in pts], GRAY, 6, 1, 1.2, 14 + off)


def gate(d, x, y, col, lab, on):
    for yy, h0, h1 in ((y - 95, -40, 25), (y + 95, -25, 40)):
        d.rounded_rectangle([x - 46, yy + h0, x + 46, yy + h1], radius=10, fill=col if on else STEEL, outline=INK, width=5)
    if on:
        for dx_ in (-20, 0, 20):
            d.line([(x + dx_, y - 66), (x + dx_, y + 66)], fill=col, width=5)
    tx(d, (x, y - 170), lab, 40, INK, "ink")


def graph(d, x0, y0, x1, y1, t, spike_at=None):
    """Scrolling thickness trace. spike_at = x position (0..1) of the double-note bump, or None."""
    rect_s(d, x0, y0, x1, y1, INK, 8, 1, DARK, 71, 2)
    tx(d, ((x0 + x1) / 2, y0 + 40), "motai (thickness) graph", 36, WHITE, "ink")
    base = y1 - 60
    hgt = (y1 - y0) - 140
    for yy, lab, c in ((base - hgt * .42, "1 note", (90, 230, 150)), (base - hgt * .84, "2 note!", (255, 110, 100))):
        for xx in range(int(x0) + 20, int(x1) - 140, 34):
            d.line([(xx, yy), (xx + 16, yy)], fill=c, width=3)
        tx(d, (x1 - 75, yy), lab, 32, c, "ink")
    pts = []
    n = 160
    W_ = (x1 - 160) - (x0 + 25)
    for i in range(n + 1):
        u = i / n
        x = x0 + 25 + u * W_
        h = hgt * .42 if ((u * 6 + t * 1.6) % 1.5) < .7 else 0
        if spike_at is not None and abs(u - spike_at) < .075: h = hgt * .84
        pts.append((x, base - h + 3 * math.sin(u * 90 + t * 12)))
    d.line(pts, fill=(90, 230, 150), width=7, joint="curve")
    if spike_at is not None and .05 < spike_at < .95:
        sx = x0 + 25 + spike_at * W_
        d.ellipse([sx - 18, base - hgt * .84 - 18, sx + 18, base - hgt * .84 + 18], outline=RED, width=7)


# ------------------------------------------------------------------ scenes
def v_hook(img, d, t, dur):
    p = t / dur
    title(d, "POLL TIME!", 96, RED)
    tx(d, (540, 425), "ek EXTRA note?", 66, INK)
    rect_s(d, 250, 520, 830, 700, INK, 9, 1, STEEL, 20, 2)
    d.rounded_rectangle([320, 645, 760, 675], radius=12, fill=DARK)
    for i, col in enumerate((MINT, MINT, MINT, ORANGE)):
        k = ease_out(seg(p, .05 + i * .13, .22 + i * .13))
        if k <= 0: continue
        y = 610 + k * (150 + i * 62)
        flat(d, 540 + (i - 1.5) * 16, y, col, 380, 86)
        if i == 3 and k > .9:
            pill(d, 870, y - 10, "+1 ?", int(60 * (1 + .08 * math.sin(t * 9))), RED, YEL)
    for i, (lab, c, x) in enumerate((("HAAN", GREEN, 290), ("NAHI", BLUE, 790))):
        k = back(seg(p, .45 + i * .1, .6 + i * .1))
        if k <= .02: continue
        bump = 1 + .06 * math.sin(t * 7 + i * 3)
        rect_s(d, x - 190 * k * bump, 1205 - 80 * k * bump, x + 190 * k * bump, 1205 + 80 * k * bump, INK, 8, 1, c, 40 + i, 2)
        tx(d, (x, 1205), lab, max(8, int(74 * k)), WHITE)
    if p > .72: tx(d, (540, 1360), "comment mein batao!", 54, INK, "ink")


def v_question(img, d, t, dur):
    p = t / dur
    title(d, "Ginta kaun hai?", 86, INK)
    rect_s(d, 130, 450, 950, 1330, INK, 10, 1, STEEL, 25, 2)
    rect_s(d, 210, 530, 870, 830, INK, 7, 1, DARK, 26, 1.5)
    ang = t * 7
    for i, x in enumerate((330, 540, 750)):
        roller(d, x, 680, 80, ang * (1 if i % 2 == 0 else -1))
    for i in range(4):
        u = (t * .55 + i / 4) % 1
        slip(d, 250 + u * 580, 582, CASS[i % 3][0], 110)
    d.rounded_rectangle([300, 940, 780, 975], radius=14, fill=DARK, outline=INK, width=4)
    k = ease_out(seg(p, .1, .6))
    flat(d, 540, 975 + 90 * k, SKY, 330, 80)
    for i in range(3):
        s = 1 + .15 * math.sin(t * 6 + i * 2)
        tx(d, (270 + i * 270, 1230), "?", int(130 * s), RED, "mono")
    if p > .55:
        pill(d, 540, 1395, "bina aankhon ke... kaise?", int(48 * max(.3, back(seg(p, .55, .68)))), INK, YEL)


def v_cassette(img, d, t, dur):
    p = t / dur
    title(d, "Andar: cassettes", 84)
    rect_s(d, 80, 420, 1000, 1420, INK, 10, 1, (238, 240, 244), 30, 2)
    tx(d, (540, 470), "ATM ke andar (cutaway)", 42, BLUE, "ink")
    for i, (col, lab) in enumerate(CASS):
        k = ease_out(seg(p, .04 + i * .17, .24 + i * .17))
        if k <= 0: continue
        dx_ = (1 - k) * 900
        y = 510 + i * 275
        cassette(d, 140 + dx_, y, 620 + dx_, y + 245, col, "cassette " + lab, 8)
        if k > .95:
            arrow_s(d, 640, y + 140, 720, y + 140, INK, 8, 1, 31 + i)
            flat(d, 850, y + 140 + 6 * math.sin(t * 5 + i), col, 200, 100)
            tx(d, (850, y + 215), "sirf " + lab + " wale", 40, INK, "ink")
    if p > .7:
        pill(d, 540, 1385, "1 cassette = 1 qeemat", int(48 * max(.3, back(seg(p, .7, .82)))), RED, YEL)


def v_pick(img, d, t, dur):
    p = t / dur
    title(d, "Pick roller", 90)
    cassette(d, 100, 830, 560, 1340, MINT, "cassette", 16)
    path = [(330, 790), (520, 700), (620, 620), (960, 620)]
    track(d, path[1:], 36)
    # notes peel off one at a time
    for i in range(3):
        u = (t * .6 + i / 3) % 1
        x, y, a = path_pt(path, u)
        slip(d, x, y, MINT, 200, 20, a)
    roller(d, 330, 700, 82, t * 8)
    roller(d, 640, 705, 62, -t * 10)
    roller(d, 640, 535, 62, t * 10)
    roller(d, 870, 705, 62, -t * 10)
    roller(d, 870, 535, 62, t * 10)
    tx(d, (260, 470), "ye ghoomta hai", 46, BLUE, "ink")
    arrow_s(d, 280, 510, 310, 600, BLUE, 8, seg(p, .1, .25), 45)
    n = int(t * 1.8) + 1
    pill(d, 800, 960, "note #%d" % n, 64, INK, YEL)
    if p > .45:
        k = back(seg(p, .45, .6))
        pill(d, 790, 1140, "ek baar mein", int(50 * max(.3, k)), RED)
        pill(d, 790, 1240, "sirf EK!", int(62 * max(.3, k)), RED)


def v_gates(img, d, t, dur):
    p = t / dur
    title(d, "Sensor gates", 90, BLUE)
    path = [(70, 720), (1010, 720)]
    track(d, path, 38)
    for x in (130, 540, 950):
        roller(d, x, 824, 56, t * 9)
        roller(d, x, 616, 56, -t * 9)
    xs = [(t * 330 + i * 370) % 1110 - 20 for i in range(3)]
    for x in xs:
        if 90 < x < 990: slip(d, x, 720, SKY, 170, 20)
    on1 = any(abs(x - 335) < 90 for x in xs)
    on2 = any(abs(x - 745) < 90 for x in xs)
    gate(d, 335, 720, ORANGE, "motai sensor", on1)
    gate(d, 745, 720, (150, 90, 220), "roshni sensor", on2)
    for i, (lab, sub, c, x) in enumerate((("MOTAI", "kitna mota?", ORANGE, 295), ("ROSHNI", "optical check", (150, 90, 220), 785))):
        k = back(seg(p, .2 + i * .25, .35 + i * .25))
        if k <= .02: continue
        rect_s(d, x - 210 * k, 950, x + 210 * k, 1330, INK, 7, 1, WHITE, 50 + i, 2)
        tx(d, (x, 1010), lab, max(8, int(58 * k)), c)
        if k > .9:
            if i == 0:
                gapv = 26 + 8 * math.sin(t * 6)
                d.rectangle([x - 110, 1130 - gapv - 30, x + 110, 1130 - gapv], fill=STEEL, outline=INK, width=5)
                slip(d, x, 1130, SKY, 250, 2 * gapv - 8)
                d.rectangle([x - 110, 1130 + gapv, x + 110, 1130 + gapv + 30], fill=STEEL, outline=INK, width=5)
            else:
                flat(d, x, 1140, SKY, 260, 130)
                sx = x - 110 + 220 * ((t * .8) % 1)
                d.line([(sx, 1065), (sx, 1215)], fill=(150, 90, 220), width=10)
            tx(d, (x, 1275), sub, 42, INK, "ink")


def v_spike(img, d, t, dur):
    p = t / dur
    title(d, "Do note chipke!", 86)
    track(d, [(70, 640), (1010, 640)], 40)
    u = ease_io(seg(p, .05, .65))
    x = 100 + 690 * u
    slip(d, x, 632, PINK, 190, 20)
    slip(d, x + 22, 652, PINK, 190, 20)
    hit = p >= .36
    gate(d, 480, 640, RED if hit else ORANGE, "", abs(x - 480) < 120)
    for xx in (140, 850):
        roller(d, xx, 746, 52, t * 9 * (p < .65))
        roller(d, xx, 534, 52, -t * 9 * (p < .65))
    tx(d, (270, 430), "2 note saath", 46, INK, "ink")
    spike = None if not hit else max(.3, .72 - (p - .36) * 1.4)
    graph(d, 80, 850, 1000, 1310, t * (p < .75), spike)
    if hit:
        k = back(seg(p, .36, .48))
        pill(d, 790, 430, "DOUBLE!", int(72 * max(.3, k)), RED, YEL)
    if p > .65:
        pill(d, 540, 1390, "pakda gaya!", int(62 * max(.3, back(seg(p, .65, .77)))), WHITE, RED)


def v_reject(img, d, t, dur):
    p = t / dur
    title(d, "Seedha reject bin", 84)
    track(d, [(70, 660), (470, 660)], 40)
    track(d, [(650, 660), (1010, 660)], 40)
    d.rounded_rectangle([930, 560, 990, 760], radius=14, fill=DARK, outline=INK, width=5)
    tx(d, (880, 450), "bahar (aap)", 42, GREEN, "ink")
    # diverter flap swings down
    a = ease_io(seg(p, .1, .3)) * .95
    stroke(d, [(480, 615), (480 + 200 * math.cos(a), 615 + 200 * math.sin(a))], RED, 18)
    d.ellipse([462, 597, 498, 633], fill=YEL, outline=INK, width=4)
    tx(d, (500, 510), "diverter flap", 44, RED, "ink")
    for xx in (180, 820):
        roller(d, xx, 768, 52, t * 9)
        roller(d, xx, 552, 52, -t * 9)
    path = [(90, 660), (460, 660), (600, 760), (600, 1190)]
    u = ease_io(seg(p, .2, .72))
    x, y, ang = path_pt(path, u)
    slip(d, x - 8, y - 10, PINK, 170, 20, ang if u < .93 else 0)
    slip(d, x + 8, y + 10, PINK, 170, 20, ang if u < .93 else 0)
    rect_s(d, 330, 1020, 870, 1330, INK, 10, 1, None, 61, 2)
    for i in range(4):
        slip(d, 520 + (i % 2) * 140, 1305 - i * 20, STEEL, 200, 16, .05 * (-1) ** i)
    pill(d, 600, 1388, "REJECT / PURGE BIN", 46, WHITE, RED)
    if p > .72:
        cross_s(d, 915, 890, 60, RED, 16, seg(p, .72, .86))
        tx(d, (900, 985), "aapko nahi", 44, RED, "ink")


def v_ledger(img, d, t, dur):
    p = t / dur
    title(d, "Ginti vs ledger", 86, BLUE)
    for i, (head, c, x) in enumerate((("sensor ki ginti", ORANGE, 290), ("ledger record", BLUE, 790))):
        rect_s(d, x - 215, 460, x + 215, 1100, INK, 8, 1, WHITE, 70 + i, 2)
        tx(d, (x, 525), head, 46, c)
        stroke(d, [(x - 180, 575), (x + 180, 575)], INK, 5)
        for j in range(4):
            if p > .08 + j * .1 + i * .05:
                y = 650 + j * 105
                flat(d, x - 80, y, CASS[j % 3][0], 150, 66)
                tx(d, (x + 90, y), "x 1", 58, INK, "mono")
    if p > .55:
        k = back(seg(p, .55, .68))
        tx(d, (540, 800), "=", max(8, int(120 * k)), INK, "mono")
        hl(img, (330, 1150, 750, 1260), YEL, 230)
        tx(d, (540, 1205), "4 = 4  match!", 66, INK)
        check_s(d, 540, 1350, 70, GREEN, 20, seg(p, .65, .82))


def v_why(img, d, t, dur):
    p = t / dur
    title(d, "Galti: rare, par possible", 78)
    # many correct dots, one odd one
    for r in range(5):
        for c in range(9):
            i = r * 9 + c
            if i / 45 > p * 2.4: continue
            x, y = 180 + c * 90, 480 + r * 90
            odd = i == 31 and p > .35
            rad = 30 + (8 * math.sin(t * 9) if odd else 0)
            d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=RED if odd else MINT, outline=INK, width=4)
    if p > .5:
        k = back(seg(p, .5, .64))
        rect_s(d, 540 - 420 * k, 940, 540 + 420 * k, 1390, INK, 9, 1, (255, 250, 215), 80, 2)
        if k > .9:
            tx(d, (540, 1005), "cash kam ya zyada?", 58, RED)
            for i, s in enumerate(("1. receipt / SMS sambhalo", "2. apne bank ko batao", "3. time aur ATM jagah likho")):
                if p > .6 + i * .09:
                    tx(d, (540, 1110 + i * 95), s, 52, INK, "ink")


def v_payoff(img, d, t, dur):
    p = t / dur
    title(d, "ATM ki ginti", 90, INK)
    for i, (lab, c, y) in enumerate((("Alag cassettes", GREEN, 500), ("Ek-ek roller", BLUE, 750), ("Sensor check", RED, 1000))):
        k = back(seg(p, .02 + i * .18, .17 + i * .18))
        if k <= .02: continue
        rect_s(d, 540 - 340 * k, y - 70 * k, 540 + 340 * k, y + 70 * k, INK, 8, 1, WHITE, 120 + i, 2)
        tx(d, (540, y), lab, max(8, int(62 * k)), c)
        if i < 2 and p > .2 + i * .18:
            tx(d, (540, y + 125), "+", 90, INK, "mono")
    roller(d, 130, 750, 55, t * 8); roller(d, 950, 750, 55, -t * 8)
    if p > .55:
        for i, col in enumerate((MINT, SKY, PINK)):
            flat(d, 300 + i * 240, 1230 + 14 * math.sin(t * 6 + i), col, 200, 100)
            check_s(d, 300 + i * 240, 1350, 45, GREEN, 14, seg(p, .6 + i * .08, .7 + i * .08))
        confetti(d, t - .55 * dur)


def v_end(img, d, t, dur):
    p = t / dur
    tx(d, (540, 310), "Kal ka topic", 88, GRAY, "ink")
    tx(d, (540, 430), "OTP ka raaz", 92, RED)
    rect_s(d, 300, 520, 780, 1090, INK, 10, 1, DARK, 140, 2)
    d.rounded_rectangle([330, 570, 750, 1040], radius=20, fill=WHITE)
    tx(d, (540, 650), "your OTP", 46, GRAY, "ink")
    for i in range(6):
        x = 372 + i * 67
        rect_s(d, x - 27, 735, x + 27, 815, INK, 5, 1, YEL, 141 + i, 1)
        shown = p > .15 + i * .07
        tx(d, (x, 775), "*" if shown else "?", 52, INK, "mono")
    ell_s(d, 540, 935, 65, 65, BLUE, 9, seg(p, .2, .5))
    tx(d, (540, 935), "you?", 40, BLUE)
    tx(d, (540, 1170), "kaise pata ki aap hi ho?", 58, INK)
    bs = 1 + .06 * math.sin(t * 8); w2, h2 = 340 * bs, 105 * bs
    d.rounded_rectangle([540 - w2 / 2, 1340 - h2 / 2, 540 + w2 / 2, 1340 + h2 / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1340), "follow", int(62 * bs), WHITE)


VIS = {"hook": v_hook, "question": v_question, "cassette": v_cassette, "pick": v_pick, "gates": v_gates,
       "spike": v_spike, "reject": v_reject, "ledger": v_ledger, "why": v_why, "payoff": v_payoff, "end": v_end}
