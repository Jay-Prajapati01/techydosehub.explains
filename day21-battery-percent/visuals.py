"""Day 21 visuals: how the battery percentage is guessed.
New technique: a living water-tank analogy. The battery is a glass tank with sloshing liquid that
fills, drains through droplet streams, shrinks with age and freezes in the cold."""
import math, random
from PIL import Image, ImageDraw
from engine import *

WHITE = (255, 255, 255)
WATER = (95, 190, 240)
ICE = (205, 235, 255)
PURPLE = (150, 90, 200)


def title(d, s, col=RED, size=76, y=370):
    while F(size).getlength(s) > 800: size -= 3
    tx(d, (540, y), s, size, col)


def pill(d, cx, cy, s, size=46, col=INK, fill=WHITE, seed=33, k=1.0):
    if k <= .05: return
    w = F(size).getlength(s) / 2 + 30
    rect_s(d, cx - w * k, cy - size * .85 * k, cx + w * k, cy + size * .85 * k, INK, 5, 1, fill, seed, 1.5)
    tx(d, (cx, cy), s, int(size * k), col)


def phone(d, cx, cy, w, h, seed=630, fill=WHITE):
    rect_s(d, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, INK, 8, 1, fill, seed, 1.5)
    stroke(d, [(cx - w * .14, cy - h / 2 + 22), (cx + w * .14, cy - h / 2 + 22)], INK, 7, 1, 1, seed + 1)


def tank(d, x0, y0, x1, y1, level, t, col=WATER, seed=600, amp=13):
    """Battery-shaped glass tank with a moving water surface. level 0..1."""
    m = (x0 + x1) / 2; cw = (x1 - x0) * .2
    rect_s(d, m - cw, y0 - 34, m + cw, y0, INK, 7, 1, INK, seed + 9, 1)
    d.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=WHITE)
    level = clamp(level)
    if level > .005:
        top = y1 - (y1 - y0) * level
        a = min(amp, (y1 - top) * .5, max(0, top - y0))
        n = 30
        pts = [(x0 + 6 + (x1 - x0 - 12) * i / n,
                top + a * math.sin(i / n * 9 + t * 5) + a * .5 * math.sin(i / n * 17 - t * 7)) for i in range(n + 1)]
        d.polygon(pts + [(x1 - 6, y1 - 6), (x0 + 6, y1 - 6)], fill=col)
        d.line(pts, fill=BLUE, width=5)
        r = random.Random(seed)
        for _ in range(7):
            bx = r.uniform(x0 + 30, x1 - 30); u = (t * r.uniform(.2, .5) + r.random()) % 1
            by = y1 - 16 - u * max(0, y1 - top - 40); br = r.uniform(5, 11)
            d.ellipse([bx - br, by - br, bx + br, by + br], outline=WHITE, width=3)
    rect_s(d, x0, y0, x1, y1, INK, 9, 1, None, seed, 1.5)
    for i in (1, 2, 3):
        y = y1 - (y1 - y0) * i / 4
        d.line([(x0 + 4, y), (x0 + 34, y)], fill=INK, width=5)


def drop(d, x, y, r, col):
    d.polygon([(x - r * .8, y - r * .4), (x, y - r * 1.9), (x + r * .8, y - r * .4)], fill=col)
    d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=INK, width=3)


def magnifier(d, cx, cy, r, seed=610):
    stroke(d, [(cx + r * .7, cy + r * .7), (cx + r * 1.6, cy + r * 1.6)], INK, 22, 1, 1, seed)
    ell_s(d, cx, cy, r, r, INK, 11, 1, None, seed + 1)


# ------------------------------------------------------------------ scenes
def v_hook(img, d, t, dur):
    p = t / dur
    tx(d, (540, 375), "MYTH: 40% = 40%", int(72 * (1 + .1 * pop(t, 0, 5))), INK)
    phone(d, 540, 935, 500, 880, 620)
    val = 40 if int(t * 6) % 3 == 0 or p < .2 else [37, 44, 33, 46, 40, 35][int(t * 6) % 6]
    tank(d, 370, 735, 710, 1170, val / 100, t, seed=621, amp=22)
    tx(d, (540, 615), "%d%%" % val, 130, RED if val != 40 else INK, "mono")
    if p > .45:
        k = back(seg(p, .45, .6))
        lay = Image.new("RGBA", (640, 190), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle([8, 8, 631, 181], radius=20, fill=(255, 255, 255, 240), outline=RED + (255,), width=12)
        ld.text((320, 95), "ANDAAZA!", font=F(98), fill=RED + (255,), anchor="mm")
        paste_rot(img, lay, (540, 960), 11, max(.2, k))
        d = ImageDraw.Draw(img)
    pill(d, 540, 1405, "yeh number pakka nahi", 50, INK, YEL, 622, back(seg(p, .7, .84)))


def v_question(img, d, t, dur):
    p = t / dur
    title(d, "Andar kaun jhaanke?", INK, 80)
    rect_s(d, 420, 600, 660, 650, INK, 8, 1, INK, 630, 1)
    rect_s(d, 300, 650, 780, 1230, INK, 10, 1, (90, 96, 108), 631, 2)
    for i, (x, y) in enumerate(((360, 710), (720, 710), (360, 1170), (720, 1170))):
        d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=GRAY, outline=INK, width=4)
    k = 1 + .12 * math.sin(t * 6)
    tx(d, (540, 900), "?", int(260 * k), YEL, "mono")
    tx(d, (540, 1100), "band dabba", 54, WHITE, "ink")
    mx = 330 + 420 * (.5 + .5 * math.sin(t * 1.8)); my = 800 + 190 * math.sin(t * 2.7)
    magnifier(d, mx, my, 85, 632)
    cross_s(d, mx, my, 45, RED, 14, seg(p, .2, .4))
    pill(d, 540, 1385, "toh 40% aaya kahan se?", 52, INK, YEL, 634, back(seg(p, .6, .75)))


def v_volt(img, d, t, dur):
    p = t / dur
    title(d, "Clue 1: voltage", BLUE, 82)
    lv = 1 - .86 * ease_io(seg(p, .1, .85))
    tank(d, 150, 620, 480, 1240, lv, t, seed=640)
    volts = 3.5 + .7 * lv
    rect_s(d, 580, 700, 960, 900, INK, 9, 1, (40, 46, 60), 641, 2)
    tx(d, (770, 800), "%.2f V" % volts, 90, (90, 240, 150), "mono")
    tx(d, (770, 950), "voltmeter", 46, INK, "ink")
    stroke(d, [(480, 700), (530, 690), (580, 760)], RED, 8, 1, 1.5, 642)
    arrow_s(d, 770, 1030, 770, 1190, RED, 14, seg(p, .25, .5), 643)
    tx(d, (770, 1250), "girta jaata", 56, RED)
    tx(d, (315, 1300), "paani = charge", 44, BLUE, "ink")
    pill(d, 540, 1400, "(volt ke number: sirf example)", 38, GRAY, WHITE, 644, back(seg(p, .4, .55)))


def v_flat(img, d, t, dur):
    p = t / dur
    title(d, "Beech mein lagbhag same!", RED, 66)
    for i, (x, lv, v) in enumerate(((300, .70, "3.85 V"), (780, .40, "3.77 V"))):
        k = ease_out(seg(p, .05 + i * .15, .35 + i * .15))
        tank(d, x - 140, 640, x + 140, 1100, lv * k, t + i, seed=650 + i * 10)
        tx(d, (x, 540), "%d%%" % int(lv * 100 * k), 90, INK, "mono")
        a = back(seg(p, .45 + i * .08, .6 + i * .08))
        pill(d, x, 1180, v, 64, BLUE, WHITE, 660 + i, a)
    k = back(seg(p, .65, .78))
    if k > .05: tx(d, (540, 870), "\u2248", int(150 * k), RED)
    tx(d, (540, 1280), "30% ka farak, volt mein zara sa", 46, INK, "ink")
    pill(d, 540, 1400, "sirf voltage kaafi nahi (example)", 40, INK, YEL, 662, back(seg(p, .7, .82)))


def v_count(img, d, t, dur):
    p = t / dur
    title(d, "Clue 2: ginti", GREEN, 86)
    charging = p < .5
    lv = .35 + .4 * ease_io(seg(p, .08, .48)) - .35 * ease_io(seg(p, .55, .95))
    tank(d, 370, 640, 710, 1140, lv, t, seed=670)
    stroke(d, [(130, 560), (450, 560), (450, 625)], INK, 14, 1, 1, 671)
    stroke(d, [(710, 1080), (930, 1080), (930, 1180)], INK, 14, 1, 1, 672)
    for i in range(5):
        u = (t * 1.4 + i / 5) % 1
        if charging:
            x, y = (150 + 300 * u / .75, 560) if u < .75 else (450, 560 + 200 * (u - .75) / .25)
            drop(d, x, y, 17, GREEN)
        else:
            x, y = (720 + 210 * u / .5, 1080) if u < .5 else (930, 1080 + 190 * (u - .5) / .5)
            drop(d, x, y, 17, RED)
    tx(d, (240, 500), "charger: andar", 42, GREEN, "ink")
    tx(d, (860, 1300), "apps: bahar", 42, RED, "ink")
    rect_s(d, 150, 1210, 650, 1330, INK, 8, 1, YEL, 673, 1.5)
    tx(d, (400, 1270), "chip ki ginti: %d%%" % int(lv * 100), 50, INK, "mono")
    pill(d, 540, 1405, "andar jodo (+), bahar ghatao (\u2212)", 42, INK, WHITE, 674, back(seg(p, .3, .45)))


def v_age(img, d, t, dur):
    p = t / dur
    title(d, "Boodhi battery", PURPLE, 86)
    tank(d, 140, 620, 450, 1160, 1.0 * ease_out(seg(p, .05, .3)), t, seed=680, amp=6)
    tx(d, (295, 1230), "nayi", 60, BLUE)
    sh = ease_io(seg(p, .3, .65))
    y0 = 620 + 190 * sh
    if sh > .02:
        for y in range(620, int(y0), 26):
            d.line([(630, y), (940, y)], fill=(215, 208, 190), width=4)
        rect_s(d, 630, 620, 940, 1160, GRAY, 5, 1, None, 681, 1)
    tank(d, 630, y0, 940, 1160, 1.0 * ease_out(seg(p, .05, .3)), t + 2, col=(185, 170, 225), seed=682, amp=5)
    if sh > .5: tx(d, (785, 710), "jagah gayi", 42, GRAY, "ink")
    tx(d, (785, 1230), "purani", 60, PURPLE)
    for x, i in ((295, 0), (785, 1)):
        pill(d, x, 960, "100%", 76, INK, WHITE, 683 + i, back(seg(p, .5 + i * .08, .65 + i * .08)))
    pill(d, 540, 1385, "dono 100%, par charge alag!", 48, INK, YEL, 686, back(seg(p, .72, .85)))


def v_cold(img, d, t, dur):
    p = t / dur
    title(d, "Thand ka asar", BLUE, 86)
    r = random.Random(9)
    for i in range(34):
        x = r.uniform(90, 990); y = 480 + (r.uniform(0, 850) + t * r.uniform(70, 160)) % 850; s = r.uniform(8, 18)
        for a in (0, 1.05, 2.1):
            d.line([(x - s * math.cos(a), y - s * math.sin(a)), (x + s * math.cos(a), y + s * math.sin(a))], fill=(130, 185, 240), width=4)
    drop_q = ease_io(seg(p, .25, .6))
    lv = .55 - .37 * drop_q
    tank(d, 330, 640, 690, 1220, lv, t * (1 - .7 * drop_q), col=WATER, seed=690, amp=13 * (1 - .7 * drop_q))
    top = 1220 - 580 * lv
    if drop_q > .1:
        for i in range(6):
            x = 355 + i * 58; h = 50 * drop_q * (1 + .4 * (i % 2))
            d.polygon([(x - 27, top), (x, top - h), (x + 27, top)], fill=ICE, outline=BLUE)
    tx(d, (540, 540), "%d%%" % int(lv * 100), 96, RED if drop_q > .2 else INK, "mono")
    # thermometer
    rect_s(d, 830, 700, 880, 1100, INK, 7, 1, WHITE, 691, 1)
    h = 330 - 270 * drop_q
    d.rectangle([843, 1100 - h, 867, 1100], fill=RED)
    d.ellipse([810, 1070, 900, 1160], fill=RED, outline=INK, width=6)
    tx(d, (190, 900), "brrr!", int(70 + 8 * math.sin(t * 25)), BLUE, "ink")
    pill(d, 540, 1310, "chemistry susti mein", 46, INK, WHITE, 692, back(seg(p, .5, .65)))
    pill(d, 540, 1410, "garm hone pe kuch wapas", 46, GREEN, YEL, 693, back(seg(p, .7, .84)))


def v_jump(img, d, t, dur):
    p = t / dur
    title(d, "Achanak jump?", RED, 86)
    rect_s(d, 130, 520, 950, 1010, INK, 8, 1, WHITE, 700, 1.5)
    pts = [(180, 600), (290, 650), (400, 690), (500, 735), (500, 880), (620, 905), (760, 930), (900, 955)]
    q = ease_io(seg(p, .05, .55))
    stroke(d, pts, BLUE, 12, q, 1, 701)
    if q > .55:
        ell_s(d, 500, 808, 75, 130, RED, 9, seg(p, .35, .55), None, 702)
        tx(d, (710, 750), "31% se 18%", 56, RED, "mono")
        tx(d, (710, 820), "(example)", 34, GRAY, "ink")
    tx(d, (540, 970), "time", 34, GRAY, "ink")
    k = back(seg(p, .45, .6))
    if k > .05:
        rect_s(d, 540 - 370 * k, 1190 - 110 * k, 540 + 370 * k, 1190 + 110 * k, INK, 7, 1, (215, 242, 225), 703, 1.5)
        tx(d, (540, 1150), "Settings \u2192 Battery", int(56 * k), INK)
        tx(d, (540, 1235), "health check karo", int(56 * k), GREEN)
    pill(d, 540, 1395, "har phone mein option alag", 40, INK, YEL, 704, back(seg(p, .7, .84)))


def v_payoff(img, d, t, dur):
    p = t / dur
    title(d, "Poora nuskha", INK, 86)
    rows = [("voltage", BLUE), ("current ki ginti", GREEN), ("sudhaar", PURPLE)]
    for i, (s, c) in enumerate(rows):
        k = back(seg(p, .05 + i * .17, .2 + i * .17))
        if k <= .05: continue
        y = 530 + i * 165
        rect_s(d, 540 - 310 * k, y - 55 * k, 540 + 310 * k, y + 55 * k, INK, 7, 1, WHITE, 710 + i, 1.5)
        tx(d, (540, y), s, int(56 * k), c)
        if i and k > .6: tx(d, (540, y - 83), "+", 62, INK)
    tx(d, (540, 955), "=", 90, INK)
    lv = .62 * ease_out(seg(p, .5, .75))
    tank(d, 370, 1040, 710, 1330, lv, t, col=(120, 215, 150), seed=714)
    if p > .5: tx(d, (540, 1185), "~%d%%" % int(lv * 100), 96, INK, "mono")
    pill(d, 540, 1405, "smart andaaza!", 54, RED, YEL, 715, back(seg(p, .65, .8)))
    if p > .7: confetti(d, t - .7 * dur)


def v_end(img, d, t, dur):
    p = t / dur
    tx(d, (540, 380), "Kal ka topic", 78, GRAY, "ink")
    tx(d, (540, 510), "FAST CHARGING", 88, RED)
    lv = (t * .42) % 1
    tank(d, 370, 680, 710, 1100, lv, t * 2, col=(120, 215, 150), seed=720, amp=20)
    k = 1 + .08 * math.sin(t * 12)
    bolt = [(30, -130), (-70, 20), (-5, 20), (-35, 130), (75, -30), (10, -30)]
    pts = [(540 + x * k, 890 + y * k) for x, y in bolt]
    d.polygon(pts, fill=YEL)
    stroke(d, pts + [pts[0]], INK, 8, 1, 1.5, 721)
    for i in range(6):
        u = (t * 2 + i / 6) % 1
        drop(d, 200 + 140 * u, 760 + 40 * i, 13, YEL)
        drop(d, 880 - 140 * u, 760 + 40 * i, 13, YEL)
    tx(d, (540, 1180), "itni tez kaise?", 66, BLUE)
    bs = 1 + .06 * math.sin(t * 8); w2, h2 = 320 * bs, 100 * bs
    d.rounded_rectangle([540 - w2 / 2, 1330 - h2 / 2, 540 + w2 / 2, 1330 + h2 / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1330), "follow", int(62 * bs), WHITE)


VIS = {"hook": v_hook, "question": v_question, "volt": v_volt, "flat": v_flat, "count": v_count,
       "age": v_age, "cold": v_cold, "jump": v_jump, "payoff": v_payoff, "end": v_end}
