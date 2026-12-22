"""Day 20 visuals: how a phone compass finds north.
New technique: a living needle field. A grid of tiny compass needles shows the magnetic field,
and every needle swings live as a magnet is dragged through (vector sum of Earth field + magnet)."""
import math, random
from PIL import Image, ImageDraw
from engine import *

WHITE = (255, 255, 255)
SKY = (222, 238, 255)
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


def needle(d, x, y, ang, L, w):
    """ang: 0 = up (north), clockwise, radians. Red half points along the field."""
    ux, uy = math.sin(ang), -math.cos(ang)
    px, py = -uy * w, ux * w
    d.polygon([(x + ux * L, y + uy * L), (x + px, y + py), (x - px, y - py)], fill=RED)
    d.polygon([(x - ux * L, y - uy * L), (x + px, y + py), (x - px, y - py)], fill=BLUE)


def field_angle(x, y, mag, strength):
    bx, by = 0.0, -1.0
    if mag and strength > 0:
        rx, ry = x - mag[0], y - mag[1]
        r = max(70.0, math.hypot(rx, ry)); ux, uy = rx / r, ry / r
        mx, my = 1.0, 0.0
        dot = mx * ux + my * uy
        k = strength * (230.0 / r) ** 3
        bx += k * (3 * dot * ux - mx); by += k * (3 * dot * uy - my)
    return math.atan2(bx, -by)


def field(d, t, x0, y0, x1, y1, step=112, mag=None, strength=1.0, chaos=0.0, skip=None):
    r = random.Random(12)
    nx, ny = int((x1 - x0) / step) + 1, int((y1 - y0) / step) + 1
    for j in range(ny):
        for i in range(nx):
            x, y = x0 + i * step, y0 + j * step
            a0, sp = r.uniform(-3.1, 3.1), r.uniform(3, 7)
            if skip and skip[0] < x < skip[2] and skip[1] < y < skip[3]: continue
            a = field_angle(x, y, mag, strength) + .07 * math.sin(t * 5 + i + j)
            a += chaos * (a0 + math.sin(t * sp + i * 2 + j) * 1.4)
            needle(d, x, y, a, 36, 9)


def magnet(d, cx, cy, s=1.0, seed=700):
    rect_s(d, cx - 105 * s, cy - 42 * s, cx, cy + 42 * s, INK, 6, 1, BLUE, seed, 1.2)
    rect_s(d, cx, cy - 42 * s, cx + 105 * s, cy + 42 * s, INK, 6, 1, RED, seed + 1, 1.2)
    tx(d, (cx - 52 * s, cy), "S", int(52 * s), WHITE)
    tx(d, (cx + 52 * s, cy), "N", int(52 * s), WHITE)


def dial(d, cx, cy, r, ang, seed=720):
    """Compass rose; ang turns the whole card (radians, clockwise)."""
    ell_s(d, cx, cy, r, r, INK, 8, 1, WHITE, seed)
    for i in range(24):
        a = ang + i * math.pi / 12
        l = r * (.82 if i % 6 == 0 else .9)
        d.line([(cx + l * math.sin(a), cy - l * math.cos(a)), (cx + r * .97 * math.sin(a), cy - r * .97 * math.cos(a))], fill=INK, width=4)
    for i, s in enumerate("NESW"):
        a = ang + i * math.pi / 2
        tx(d, (cx + r * .64 * math.sin(a), cy - r * .64 * math.cos(a)), s, int(r * .2), RED if s == "N" else INK)
    needle(d, cx, cy, ang, r * .45, r * .08)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=INK)


def tree(d, x, y, s, seed):
    stroke(d, [(x, y), (x, y - 90 * s)], INK, 9, 1, 1.5, seed)
    for i in range(3):
        yy = y - (60 + i * 55) * s; w = (90 - i * 20) * s
        d.polygon([(x - w, yy), (x, yy - 90 * s), (x + w, yy)], fill=(120, 190, 130))
        stroke(d, [(x - w, yy), (x, yy - 90 * s), (x + w, yy), (x - w, yy)], INK, 5, 1, 2, seed + 1 + i)


def no_net(d, cx, cy, s=1.0):
    for r in (30, 60, 90):
        d.arc([cx - r * s, cy - r * s, cx + r * s, cy + r * s], 225, 315, fill=INK, width=max(3, int(11 * s)))
    d.ellipse([cx - 11 * s, cy - 11 * s, cx + 11 * s, cy + 11 * s], fill=INK)
    cross_s(d, cx, cy - 45 * s, 55 * s, RED, max(4, int(13 * s)))


# ------------------------------------------------------------------ scenes
def v_hook(img, d, t, dur):
    p = t / dur
    tx(d, (540, 370), "KHO GAYE!", int(112 * (1 + .1 * pop(t, 0, 5))), RED)
    for i, (x, y, s) in enumerate(((170, 830, 1.15), (330, 720, .75), (780, 735, .8), (915, 850, 1.1),
                                    (150, 1330, .95), (930, 1340, 1.0))):
        tree(d, x, y, s, 740 + i * 5)
    phone(d, 540, 1010, 330, 590, 770)
    no_net(d, 540, 850, 1.0)
    tx(d, (540, 920), "no internet", 42, GRAY, "ink")
    dial(d, 540, 1110, 130, t * 4.2 + 1.6 * math.sin(t * 6), 775)
    for i, (x, y) in enumerate(((250, 560), (830, 570), (270, 1120), (815, 1130))):
        k = back(seg(p, .1 + i * .1, .24 + i * .1))
        if k > .05: tx(d, (x, y + 14 * math.sin(t * 5 + i)), "?", int(115 * k), [BLUE, GREEN, PURPLE, RED][i], "mono")
    pill(d, 540, 1385, "North kidhar hai?", 58, INK, YEL, 776, back(seg(p, .55, .7)))


def v_question(img, d, t, dur):
    p = t / dur
    title(d, "Sui kahan hai?", INK, 86)
    field(d, t, 150, 520, 940, 1330, 130, chaos=1 - ease_io(seg(p, .5, .85)), skip=(330, 620, 750, 1270))
    phone(d, 540, 945, 360, 610, 780)
    k = back(seg(p, .05, .2))
    if k > .05:
        ell_s(d, 540, 900, 105 * k, 105 * k, INK, 7, 1, (245, 245, 245), 781)
        needle(d, 540, 900, t * 3, 70 * k, 13 * k)
    cross_s(d, 540, 900, 115, RED, 18, seg(p, .25, .45))
    pill(d, 540, 1130, "asli sui nahi!", 42, RED, WHITE, 782, back(seg(p, .4, .55)))
    pill(d, 540, 1390, "toh disha kaise?", 52, INK, YEL, 783, back(seg(p, .65, .8)))


def v_sensor(img, d, t, dur):
    p = t / dur
    title(d, "Magnetometer", BLUE, 86)
    phone(d, 340, 930, 390, 760, 790)
    k = back(seg(p, .12, .3))
    cx, cy = 340, 800
    for i in range(4):
        if p > .3:
            u = (t * .9 + i / 4) % 1
            y = 1270 - u * 700
            stroke(d, [(130, y + 50), (340, y), (550, y - 50)], (170, 205, 245), 6, 1, 2, 791 + i)
    if k > .05:
        rect_s(d, cx - 85 * k, cy - 85 * k, cx + 85 * k, cy + 85 * k, INK, 7, 1, YEL, 795, 1)
        for i in range(-2, 3):
            for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                px, py = cx + sx * 85 * k + (0 if sx else i * 30 * k), cy + sy * 85 * k + (0 if sy else i * 30 * k)
                d.line([(px, py), (px + sx * 30, py + sy * 30)], fill=INK, width=6)
        tx(d, (cx, cy), "chip", int(48 * k), INK)
    tx(d, (340, 1110), "phone ke andar", 42, GRAY, "ink")
    tx(d, (780, 620), "field naapo:", 48, INK, "ink")
    for i, (nm, c) in enumerate((("X", RED), ("Y", GREEN), ("Z", BLUE))):
        y = 760 + i * 190
        q = seg(p, .35 + i * .1, .55 + i * .1)
        v = (.55 + .3 * math.sin(t * 2.6 + i * 2.1)) * ease_out(q)
        tx(d, (650, y), nm, 70, c, "mono")
        rect_s(d, 710, y - 36, 960, y + 36, INK, 5, 1, WHITE, 800 + i, 1)
        if v > .02: d.rectangle([718, y - 27, 718 + 234 * v, y + 27], fill=c)
    pill(d, 540, 1390, "teeno taraf ka magnetic field", 46, INK, WHITE, 805, back(seg(p, .65, .8)))


def v_earth(img, d, t, dur):
    p = t / dur
    title(d, "Dharti = bada magnet", INK, 74)
    cx, cy = 540, 930
    for i, w in enumerate((290, 380, 460)):
        q = seg(p, .08 + i * .1, .35 + i * .1)
        for side in (-1, 1):
            pts = [(cx + side * w * math.sin(a), cy - 330 * math.cos(a)) for a in [j / 30 * math.pi for j in range(31)]]
            pts = pts[::-1]  # flows south -> north
            stroke(d, pts, PURPLE, 6, q, 1.5, 810 + i * 2 + (side > 0))
            if q >= 1:
                u = (t * .55 + i * .23) % 1
                x, y = pts[int(u * 30)]
                needle(d, x, y, math.atan2(pts[min(30, int(u * 30) + 1)][0] - x, -(pts[min(30, int(u * 30) + 1)][1] - y) or .01), 30, 11)
    ell_s(d, cx, cy, 225, 225, INK, 9, 1, SKY, 820)
    for i, pts in enumerate(([(420, 830), (500, 790), (560, 840), (520, 900), (450, 915), (420, 830)],
                             [(580, 970), (670, 945), (690, 1030), (610, 1080), (580, 970)])):
        d.polygon(pts, fill=(140, 200, 140)); stroke(d, pts, INK, 5, 1, 2, 821 + i)
    tx(d, (cx, 660), "N", 60, RED)
    tx(d, (cx, 1192), "S", 60, BLUE)
    pill(d, 540, 1295, "field halka hai, par har jagah", 46, INK, WHITE, 823, back(seg(p, .5, .65)))
    pill(d, 540, 1385, "bina internet, bina tower", 46, INK, YEL, 824, back(seg(p, .7, .85)))


def v_truenorth(img, d, t, dur):
    p = t / dur
    title(d, "Do alag North!", RED, 84)
    cx, cy, R = 540, 1000, 290
    ell_s(d, cx, cy, R, R, INK, 9, 1, SKY, 830)
    for rx in (90, 200): d.ellipse([cx - rx, cy - R, cx + rx, cy + R], outline=(150, 180, 215), width=4)
    d.line([(cx - R, cy), (cx + R, cy)], fill=(150, 180, 215), width=4)
    a = math.radians(24) * back(seg(p, .2, .45))
    stroke(d, [(cx, cy), (cx, cy - R - 110)], GREEN, 11, seg(p, .05, .2), 1, 831)
    ex, ey = cx + (R + 110) * math.sin(a), cy - (R + 110) * math.cos(a)
    arrow_s(d, cx, cy, ex, ey, RED, 11, seg(p, .2, .35), 832)
    if p > .2: d.ellipse([cx - 16, cy - R - 126, cx + 16, cy - R - 94], fill=GREEN, outline=INK, width=4)
    if p > .45:
        d.arc([cx - 200, cy - 200, cx + 200, cy + 200], 270, 270 + math.degrees(a), fill=INK, width=9)
        tx(d, (cx + 62, cy - 325), "farak", 46, INK, "ink")
    tx(d, (270, 560), "asli north", 52, GREEN)
    if p > .25: tx(d, (810, 560), "magnetic north", 46, RED)
    tx(d, (540, 1325), "(angle bada karke dikhaya)", 40, INK, "ink")
    pill(d, 540, 1385, "kitna farak? jagah pe nirbhar", 46, INK, YEL, 834, back(seg(p, .6, .75)))


def v_magnet(img, d, t, dur):
    p = t / dur
    title(d, "Magnet = gadbad!", RED, 80)
    mx = -100 + 640 * ease_io(seg(p, .05, .4)) + 210 * math.sin((t - .4 * dur) * 2.2) * seg(p, .4, .5)
    my = 930 + 120 * math.sin(t * 1.7) * seg(p, .4, .5)
    field(d, t, 148, 520, 940, 1200, 112, mag=(mx, my), strength=1.6)
    if mx > 40: magnet(d, min(mx, 870), my, 1.05, 840)
    dial(d, 540, 1310, 105, field_angle(540, 900, (mx, my), 1.6) if mx > 40 else 0, 842)
    pill(d, 210, 1310, "speaker", 40, INK, WHITE, 843, back(seg(p, .45, .58)))
    pill(d, 865, 1310, "loha", 44, INK, WHITE, 844, back(seg(p, .55, .68)))


def _eight(u, cx=540, cy=860, a=340, b=170):
    w = u * 2 * math.pi
    return cx + a * math.sin(w), cy + b * math.sin(2 * w)


def v_eight(img, d, t, dur):
    p = t / dur
    title(d, "Hawa mein 8!", GREEN, 86)
    stroke(d, [_eight(i / 80) for i in range(81)], GRAY, 6, seg(p, 0, .2), 1, 850)
    head = t * .6
    for i in range(36):
        x, y = _eight(head - i * .012)
        r = 24 * (1 - i / 36)
        d.ellipse([x - r, y - r, x + r, y + r], fill=GREEN if i < 24 else (150, 215, 175))
    x, y = _eight(head)
    lay = Image.new("RGBA", (170, 300), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle([8, 8, 161, 291], radius=28, fill=WHITE + (255,), outline=INK + (255,), width=9)
    needle(ld, 85, 150, -head * 2, 58, 14)
    paste_rot(img, lay, (x, y), 24 * math.sin(head * 6.28))
    d = ImageDraw.Draw(img)
    q = seg(p, .15, .8)
    tx(d, (300, 1260), "calibrate", 52, INK, "ink")
    rect_s(d, 140, 1300, 660, 1370, INK, 6, 1, WHITE, 851, 1)
    if q > .02: d.rectangle([150, 1310, 150 + 500 * q, 1360], fill=GREEN)
    tx(d, (400, 1415), "%d%%" % int(100 * q), 50, INK, "mono")
    if q >= 1:
        k = back(seg(p, .8, .9))
        d.ellipse([850 - 80 * k, 1330 - 80 * k, 850 + 80 * k, 1330 + 80 * k], fill=GREEN, outline=INK, width=6)
        check_s(d, 850, 1330, 45 * k, WHITE, 16)
    else:
        tx(d, (840, 1305), "phone ka apna", 46, BLUE, "ink")
        tx(d, (840, 1365), "asar hatao", 46, BLUE, "ink")


def v_why(img, d, t, dur):
    p = t / dur
    title(d, "Offline bhi chalega", BLUE, 76)
    phone(d, 540, 940, 500, 860, 860)
    for x in range(330, 760, 90): d.line([(x, 600), (x + 60, 1290)], fill=(218, 225, 210), width=8)
    for y in range(640, 1300, 110): d.line([(312, y), (768, y - 50)], fill=(218, 225, 210), width=8)
    path = [(380, 1250), (450, 1140), (420, 1010), (550, 950), (600, 820), (660, 700)]
    q = seg(p, .15, .8)
    stroke(d, path, RED, 9, q, 1, 861)
    n = q * (len(path) - 1); i = min(len(path) - 2, int(n)); f = n - i
    x = path[i][0] + (path[i + 1][0] - path[i][0]) * f; y = path[i][1] + (path[i + 1][1] - path[i][1]) * f
    r = 24 + 5 * math.sin(t * 9)
    d.ellipse([x - r, y - r, x + r, y + r], fill=BLUE, outline=INK, width=5)
    tx(d, (660, 650), "camp", 44, INK, "ink")
    dial(d, 430, 700, 100, .25 * math.sin(t * 1.6), 862)
    k = back(seg(p, .3, .45))
    if k > .05:
        ell_s(d, 880, 560, 90 * k, 90 * k, INK, 7, 1, WHITE, 863)
        no_net(d, 880, 595, .7 * k)
    pill(d, 540, 1370, "jungle, pahad, trek: kaam aata hai", 44, INK, YEL, 864, back(seg(p, .6, .75)))


def v_payoff(img, d, t, dur):
    p = t / dur
    title(d, "North mil gaya!", GREEN, 86)
    field(d, t, 148, 500, 940, 1400, 132, chaos=1 - ease_io(seg(p, .05, .65)), skip=(200, 520, 880, 1180))
    for i, (s, c) in enumerate((("Dharti ka field", PURPLE), ("magnetometer", BLUE), ("phone ka hisaab", RED))):
        k = back(seg(p, .08 + i * .17, .22 + i * .17))
        if k <= .05: continue
        y = 610 + i * 190
        rect_s(d, 540 - 300 * k, y - 62 * k, 540 + 300 * k, y + 62 * k, INK, 7, 1, WHITE, 870 + i, 1.5)
        tx(d, (540, y), s, int(56 * k), c)
        if i and k > .6: tx(d, (540, y - 96), "+", 70, INK)
    if p > .62:
        k = back(seg(p, .62, .76))
        dial(d, 540, 1270, 150 * max(.2, k), 0, 874)
        confetti(d, t - .62 * dur)


def v_end(img, d, t, dur):
    p = t / dur
    tx(d, (540, 380), "Kal ka topic", 78, GRAY, "ink")
    tx(d, (540, 505), "BATTERY %", 110, RED)
    lv = .5 + .42 * math.sin(t * 1.5)
    rect_s(d, 260, 660, 780, 920, INK, 10, 1, WHITE, 880, 2)
    rect_s(d, 780, 740, 830, 840, INK, 8, 1, INK, 881, 1)
    d.rectangle([280, 680, 280 + 480 * lv, 900], fill=GREEN if lv > .35 else RED)
    tx(d, (520, 790), "%d%%" % int(lv * 100), 120, INK, "mono")
    tx(d, (540, 1040), "yeh number", 60, INK)
    tx(d, (540, 1125), "kaise pata chalta hai?", 58, BLUE)
    bs = 1 + .06 * math.sin(t * 8); w2, h2 = 320 * bs, 100 * bs
    d.rounded_rectangle([540 - w2 / 2, 1315 - h2 / 2, 540 + w2 / 2, 1315 + h2 / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1315), "follow", int(62 * bs), WHITE)


VIS = {"hook": v_hook, "question": v_question, "sensor": v_sensor, "earth": v_earth, "truenorth": v_truenorth,
       "magnet": v_magnet, "eight": v_eight, "why": v_why, "payoff": v_payoff, "end": v_end}
