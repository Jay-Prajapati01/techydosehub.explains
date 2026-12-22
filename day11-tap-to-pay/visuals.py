"""Day 11 visuals: how a tap card pays without touching.
New technique: x-ray view that PEELS the card face open along a moving fold to show the antenna coil,
then magnetic field rings from the reader power the chip (current dots run round the coil)."""
import math, random
from PIL import Image, ImageDraw
from engine import *

WHITE = (255, 255, 255)
NAVY = (22, 34, 66)
CYAN = (90, 225, 255)
AMBER = (255, 190, 40)
STEEL = (68, 74, 92)


def title(d, s, size=82, col=RED, y=300):
    while F(size).getlength(s) > 820: size -= 3
    tx(d, (540, y), s, size, col)


def pill(d, cx, cy, s, size=46, col=INK, fill=WHITE, seed=33):
    w = F(size).getlength(s) / 2 + 28
    rect_s(d, cx - w, cy - size * .85, cx + w, cy + size * .85, INK, 5, 1, fill, seed, 1.5)
    tx(d, (cx, cy), s, size, col)


def popk(p, a, b): return back(seg(p, a, b))


def card(d, cx, cy, w=380, h=240, col=YEL, label=True):
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=26, fill=col, outline=INK, width=7)
    x, y = cx - w * .34, cy - h * .12
    d.rounded_rectangle([x, y, x + w * .17, y + h * .22], radius=8, fill=(205, 165, 70), outline=INK, width=4)
    for k in (1, 2):
        d.line([x, y + h * .22 * k / 3, x + w * .17, y + h * .22 * k / 3], fill=INK, width=2)
    for i in range(3):
        r = w * (.03 + .035 * i)
        d.arc([cx + w * .27 - r, y + h * .11 - r, cx + w * .27 + r, y + h * .11 + r], -50, 50, fill=INK, width=5)
    if label: tx(d, (cx - w * .12, cy + h * .27), "**** ****", w * .1, INK, "mono")


def reader(d, cx, cy, s=1.0, screen="TAP", col=INK):
    d.rounded_rectangle([cx - 150 * s, cy - 190 * s, cx + 150 * s, cy + 190 * s], radius=34, fill=STEEL, outline=INK, width=7)
    d.rounded_rectangle([cx - 115 * s, cy - 155 * s, cx + 115 * s, cy - 35 * s], radius=14, fill=(196, 242, 212), outline=INK, width=4)
    tx(d, (cx, cy - 95 * s), screen, 54 * s, col, "mono")
    for i in range(9):
        x, y = cx + (i % 3 - 1) * 70 * s, cy + (15 + i // 3 * 55) * s
        d.ellipse([x - 20 * s, y - 20 * s, x + 20 * s, y + 20 * s], fill=WHITE, outline=INK, width=3)


def rings(d, cx, cy, t, a0=200, a1=340, col=BLUE, n=4, rmin=40, span=260, w=8, speed=190):
    for i in range(n):
        r = rmin + (t * speed + i * span / n) % span
        d.arc([cx - r, cy - r, cx + r, cy + r], a0, a1, fill=col, width=max(2, int(w * (1 - (r - rmin) / span) + 2)))


def rot_pts(cx, cy, pts, ang):
    c, s = math.cos(ang), math.sin(ang)
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]


# ---- coil + x-ray card ------------------------------------------------
def coil_path(x0, y0, x1, y1, inset):
    return [(x0 + inset, y0 + inset), (x1 - inset, y0 + inset), (x1 - inset, y1 - inset),
            (x0 + inset, y1 - inset), (x0 + inset, y0 + inset)]


def along(pts, u):
    ls = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    L = (u % 1) * sum(ls)
    for (a, b), l in zip(zip(pts, pts[1:]), ls):
        if L <= l: return a[0] + (b[0] - a[0]) * L / l, a[1] + (b[1] - a[1]) * L / l
        L -= l
    return pts[-1]


def inside(d, box, t, flow=0.0, chip_on=False):
    """X-ray interior of the card: coil turns, chip, faint grid."""
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=34, fill=NAVY, outline=INK, width=8)
    for x in range(int(x0) + 45, int(x1) - 10, 55): d.line([x, y0 + 8, x, y1 - 8], fill=(36, 54, 96), width=2)
    for y in range(int(y0) + 45, int(y1) - 10, 55): d.line([x0 + 8, y, x1 - 8, y], fill=(36, 54, 96), width=2)
    W_, H_ = x1 - x0, y1 - y0
    for i, ins in enumerate((34, 58, 82)):
        stroke(d, coil_path(x0, y0, x1, y1, ins), CYAN, 9, 1, .8, 200 + i)
    cx, cy = x0 + W_ * .34, y0 + H_ * .5
    d.line([x0 + 82, cy - 18, cx - 50, cy - 18], fill=CYAN, width=8)
    d.line([x0 + 34, cy + 18, cx - 50, cy + 18], fill=CYAN, width=8)
    if chip_on:
        g = 14 + 7 * math.sin(t * 14)
        d.rounded_rectangle([cx - 62 - g, cy - 52 - g, cx + 62 + g, cy + 52 + g], radius=24, outline=YEL, width=9)
    d.rounded_rectangle([cx - 62, cy - 52, cx + 62, cy + 52], radius=14, fill=YEL if chip_on else (205, 165, 70), outline=WHITE, width=5)
    tx(d, (cx, cy), "CHIP", 38, INK, "mono")
    if flow > 0:
        for i, ins in enumerate((34, 58, 82)):
            path = coil_path(x0, y0, x1, y1, ins)
            for j in range(int(9 * flow) + 1):
                px, py = along(path, t * .45 + j / 10 + i * .03)
                d.ellipse([px - 11, py - 11, px + 11, py + 11], fill=YEL, outline=INK, width=2)


def clip_half(pts, c, keep_less):
    """Keep part of polygon where x + y < c (keep_less) or >= c."""
    f = lambda p: (c - p[0] - p[1]) if keep_less else (p[0] + p[1] - c)
    out = []
    for a, b in zip(pts, pts[1:] + pts[:1]):
        fa, fb = f(a), f(b)
        if fa >= 0: out.append(a)
        if (fa >= 0) != (fb >= 0):
            k = fa / (fa - fb)
            out.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k))
    return out


def peel(img, d, box, t, amt):
    """Peel the face layer from bottom-right corner; amt 0..1. Interior shows underneath."""
    x0, y0, x1, y1 = box
    inside(d, box, t)
    c = (x1 + y1) - amt * ((x1 + y1) - (x0 + y0))
    rect = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    keep = clip_half(rect, c, True)
    if len(keep) > 2:
        face = Image.new("RGB", (W, H), PAPER); fd = ImageDraw.Draw(face)
        card(fd, (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0)
        mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).polygon(keep, fill=255)
        img.paste(face, (0, 0), mask)
    cut = clip_half(rect, c, False)
    if len(cut) > 2 and .01 < amt < .97:
        # the lifted layer: a short curl sitting on the fold line
        ax = max(x0, c - y1); bx = min(x1, c - y0)
        A, B = (ax, c - ax), (bx, c - bx)
        k = min(60.0, (bx - ax) / 3); j = k * .5
        flap = [A, B, (B[0] - k - j, B[1] - k + j), (A[0] - k + j, A[1] - k - j)]
        d = ImageDraw.Draw(img)
        d.polygon([(x + 16, y + 18) for x, y in flap], fill=(120, 116, 104))
        d.polygon(flap, fill=(232, 228, 214))
        stroke(d, flap + [flap[0]], INK, 7, 1, 1.4, 210)


# ------------------------------------------------------------------ scenes
def v_hook(img, d, t, dur):
    p = t / dur
    # before
    tx(d, (540, 300), "PEHLE vs AB", 92, INK)
    rect_s(d, 110, 400, 970, 880, INK, 7, 1, (232, 229, 220), 11, 1.5)
    tx(d, (230, 450), "pehle", 54, GRAY, "ink")
    reader(d, 300, 690, .78, "PIN")
    sx = 170 + 300 * ((t * .9) % 1)
    card(d, sx, 815, 180, 112, (190, 190, 190), False)
    for i, (lab, a) in enumerate((("1. swipe", .02), ("2. PIN ****", .14), ("3. wait...", .28))):
        if p > a: pill(d, 710, 510 + i * 105, lab, int(46 * max(.4, popk(p, a, a + .1))), INK)
    a = t * 4
    d.arc([690, 790, 750, 850], math.degrees(a), math.degrees(a) + 270, fill=RED, width=9)
    # after (slides in like a wipe)
    q = ease_out(seg(p, .48, .66))
    if q > 0:
        ox = (1 - q) * 1000
        rect_s(d, 110 + ox, 930, 970 + ox, 1420, GREEN, 9, 1, (222, 250, 228), 12, 1.5)
        tx(d, (230 + ox, 980), "ab", 60, GREEN, "ink")
        done = p > .76
        reader(d, 720 + ox, 1190, .82, "OK!" if done else "TAP", GREEN if done else INK)
        kx = 250 + 190 * ease_io(seg(p, .6, .76))
        card(d, kx + ox, 1150, 260, 165)
        rings(d, 600 + ox, 1100, t, 140, 220, BLUE, 3, 20, 120, 8)
        if done:
            check_s(d, 300 + ox, 1330, 55, GREEN, 18, seg(p, .76, .86))
            pill(d, 520 + ox, 1335, "bas 1 TAP", 50, RED, YEL)


def v_question(img, d, t, dur):
    p = t / dur
    title(d, "Jawab kaise deta hai?", 80, INK)
    bob = 14 * math.sin(t * 3)
    card(d, 540, 600 + bob, 440, 275)
    reader(d, 540, 1200, .95, "?")
    stroke(d, [(215, 745 + bob), (215, 1012)], RED, 8)
    for y, s in ((745 + bob, 1), (1012, -1)):
        stroke(d, [(188, y + 32 * s), (215, y), (242, y + 32 * s)], RED, 8)
    pill(d, 300, 880, "hawa ka gap!", 42, RED)
    k = popk(p, .05, .2)
    if k > .02:
        x, y = 850, 850
        d.rounded_rectangle([x - 80 * k, y - 46 * k, x + 80 * k, y + 46 * k], radius=12, outline=INK, width=8)
        d.rectangle([x + 80 * k, y - 18 * k, x + 100 * k, y + 18 * k], fill=INK)
        cross_s(d, x, y, 70, RED, 14, seg(p, .2, .34))
        tx(d, (x, 950), "battery: zero", 38, INK, "ink")
    if p > .5:
        for i in range(3):
            tx(d, (535 + i * 90, 890 + 16 * math.sin(t * 6 + i * 1.4)), "?", int(110 * max(.3, popk(p, .5 + i * .08, .62 + i * .08))), BLUE, "mono")


def v_xray(img, d, t, dur):
    p = t / dur
    title(d, "X-ray: card ke andar", 80)
    box = (130, 560, 950, 1090)
    amt = ease_io(seg(p, .1, .55))
    peel(img, d, box, t, amt)
    d = ImageDraw.Draw(img)
    if amt < .97:
        pill(d, 540, 470, "layer utha rahe hain...", 42, BLUE)
    else:
        pill(d, 540, 470, "andar ka raaz", 46, BLUE)
    if p > .55:
        arrow_s(d, 760, 1220, 800, 1070, RED, 9, seg(p, .55, .66), 220)
        pill(d, 730, 1270, "taar ka coil = antenna", int(46 * max(.4, popk(p, .55, .68))), INK)
    if p > .72:
        arrow_s(d, 300, 1320, 390, 890, RED, 9, seg(p, .72, .84), 222)
        pill(d, 290, 1375, "chhoti chip", int(52 * max(.4, popk(p, .72, .85))), RED, YEL)


def v_power(img, d, t, dur):
    p = t / dur
    title(d, "Field = bijli!", 88, BLUE)
    cy = 560 + 110 * ease_io(seg(p, .02, .34))
    box = (240, cy - 170, 840, cy + 190)
    near = p > .34
    reader(d, 540, 1240, .9, "ON")
    for i in range(5):
        r = 80 + (t * 200 + i * 90) % 450
        d.arc([540 - r, 1110 - r, 540 + r, 1110 + r], 218, 322, fill=BLUE, width=max(3, int(11 * (1 - r / 600))))
    chip = p > .6
    inside(d, box, t, seg(p, .34, .6), chip)
    pill(d, 190, 1060, "magnetic", 40, BLUE); pill(d, 190, 1140, "field", 40, BLUE)
    # power meter
    rect_s(d, 830, 990, 930, 1360, INK, 7, 1, WHITE, 230, 1.2)
    fill = ease_io(seg(p, .34, .72))
    d.rectangle([838, 1352 - 354 * fill, 922, 1352], fill=GREEN if chip else AMBER)
    tx(d, (880, 955), "power", 40, INK, "ink")
    if near and not chip: pill(d, 540, cy + 265, "current bana!", 44, INK, YEL)
    if chip: pill(d, 540, cy + 265, "chip: main jaag gayi!", int(46 * max(.4, popk(p, .6, .72))), GREEN)


def v_range(img, d, t, dur):
    p = t / dur
    title(d, "NFC", 110, BLUE)
    tx(d, (540, 410), "Near Field Communication", 46, INK, "ink")
    reader(d, 250, 790, .95, "TAP")
    # card: comes close, goes far, comes back
    if p < .35: dist = 1 - ease_io(seg(p, .08, .32))
    elif p < .68: dist = ease_io(seg(p, .38, .56))
    else: dist = 1 - ease_io(seg(p, .72, .9))
    cx = 560 + 290 * dist
    ok = dist < .25
    r = 200
    d.arc([250 - 330, 790 - 330, 250 + 330, 790 + 330], -42, 42, fill=GREEN, width=8)
    rings(d, 330, 790, t, -40, 40, BLUE, 3, 60, 200, 9, 150)
    card(d, cx, 790, 230, 150, YEL if ok else (200, 200, 200), False)
    pill(d, 700, 560, "connected!" if ok else "signal nahi...", 50, GREEN if ok else RED)
    # ruler
    rect_s(d, 150, 1110, 930, 1210, INK, 7, 1, (255, 240, 150), 240, 1)
    for i in range(27):
        x = 170 + i * 28
        d.line([x, 1110, x, 1110 + (48 if i % 5 == 0 else 28)], fill=INK, width=4)
    d.rectangle([150, 1215, 430, 1240], fill=GREEN)
    mx = 440 + (cx - 560) * 1.5
    d.polygon([(mx, 1100), (mx - 28, 1050), (mx + 28, 1050)], fill=GREEN if ok else RED, outline=INK)
    tx(d, (290, 1280), "kaam karta hai", 42, GREEN, "ink")
    tx(d, (720, 1280), "door = band", 42, RED, "ink")
    if p > .45: pill(d, 540, 1380, "range: bas kuch cm", int(52 * max(.4, popk(p, .45, .57))), RED, YEL)


def v_code(img, d, t, dur):
    p = t / dur
    title(d, "One-time code", 90)
    cx, cy = 540, 620
    for i in range(6):
        y = cy - 90 + i * 36
        for sgn in (-1, 1):
            stroke(d, [(cx + sgn * 130, y), (cx + sgn * 195, y)], INK, 9, 1, 1, 250 + i)
    d.rounded_rectangle([cx - 135, cy - 130, cx + 135, cy + 130], radius=26, fill=(205, 165, 70), outline=INK, width=8)
    tx(d, (cx, cy - 25), "CHIP", 66, INK, "mono")
    tx(d, (cx, cy + 58), "secret key", 40, INK, "ink")
    arrow_s(d, 540, 770, 540, 860, RED, 12, seg(p, .1, .2), 260)
    # code slot machine (made-up symbols)
    final = "K7#Q9X"
    r = random.Random(int(t * 16))
    for i, ch in enumerate(final):
        x = 190 + i * 140
        locked = p > .32 + i * .055
        rect_s(d, x - 60, 885, x + 60, 1045, GREEN if locked else INK, 8, 1, WHITE, 270 + i, 1.2)
        tx(d, (x, 965), ch if locked else r.choice("ABCDEFHKMNPQRTXZ23456789#%&"), 82, INK if locked else GRAY, "mono")
    for i, (s, a) in enumerate((("aaj: K7#Q9X", .66), ("agli baar: bilkul naya", .76))):
        if p > a:
            pill(d, 540, 1170 + i * 130, s, int(52 * max(.4, popk(p, a, a + .1))), GREEN if i == 0 else RED, WHITE if i == 0 else YEL)
    tx(d, (540, 1405), "(code ka example, asli nahi)", 34, GRAY, "ink")


def bank_icon(d, cx, cy):
    d.polygon([(cx - 170, cy - 80), (cx, cy - 180), (cx + 170, cy - 80)], fill=YEL, outline=INK)
    stroke(d, [(cx - 170, cy - 80), (cx, cy - 180), (cx + 170, cy - 80), (cx - 170, cy - 80)], INK, 8)
    for i in range(4):
        x = cx - 120 + i * 80
        d.rectangle([x - 20, cy - 70, x + 20, cy + 70], fill=WHITE, outline=INK, width=5)
    d.rectangle([cx - 180, cy + 72, cx + 180, cy + 112], fill=(220, 214, 196), outline=INK, width=6)
    tx(d, (cx, cy - 115), "BANK", 40, INK)


def v_bank(img, d, t, dur):
    p = t / dur
    title(d, "Bank check karta hai", 80, INK)
    bank_icon(d, 540, 640)
    reader(d, 250, 1190, .8, "...")
    card(d, 790, 1230, 250, 158)
    path = [(700, 1190), (420, 1140), (330, 1010), (450, 790)]
    stroke(d, path, BLUE, 7, seg(p, 0, .15), 1.5, 280)
    u = ease_io(seg(p, .1, .5))
    if 0 < u < 1:
        L = [math.dist(a, b) for a, b in zip(path, path[1:])]
        x, y = along(path, u * .999)
        pill(d, x, y, "K7#Q9X", 40, INK, YEL)
    if .5 <= p < .68:
        for i, s in enumerate(("code sahi?", "naya hai?", "paisa hai?")):
            if p > .5 + i * .05:
                pill(d, 780, 830 + i * 95, s, 40, BLUE)
    if p >= .68:
        for i in range(3):
            check_s(d, 910, 830 + i * 95, 30, GREEN, 12, seg(p, .68 + i * .03, .74 + i * .03))
        k = popk(p, .74, .86)
        layer = Image.new("RGBA", (640, 190), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
        ld.rounded_rectangle([6, 6, 633, 183], radius=30, fill=(225, 250, 230, 255), outline=GREEN + (255,), width=14)
        ld.text((320, 95), "APPROVED", font=F(90), fill=GREEN + (255,), anchor="mm")
        paste_rot(img, layer, (550, 945), 7, max(.2, k))


def v_why(img, d, t, dur):
    p = t / dur
    title(d, "Copy kiya toh?", 88, INK)
    rect_s(d, 110, 420, 970, 850, INK, 8, 1, WHITE, 290, 1.5)
    tx(d, (540, 475), "purana code dobara bheja...", 46, BLUE, "ink")
    x = 250 + 420 * ease_io(seg(p, .05, .3))
    pill(d, x, 620, "K7#Q9X", 58, GRAY)
    stroke(d, [(850, 540), (850, 710)], INK, 16)
    tx(d, (850, 750), "bank", 40, INK, "ink")
    if p > .3:
        cross_s(d, x, 620, 90, RED, 18, seg(p, .3, .4))
        pill(d, 450, 780, "REJECT! already used", int(48 * max(.4, popk(p, .34, .46))), RED, YEL)
    if p > .52:
        k = max(.3, popk(p, .52, .64))
        rect_s(d, 540 - 430 * k, 1150 - 245 * k, 540 + 430 * k, 1150 + 245 * k, GREEN, 9, 1, (226, 250, 230), 292, 1.5)
        if k > .9:
            tx(d, (540, 975), "chhoti payment", 62, INK)
            for i in range(4):
                xx = 330 + i * 140
                ell_s(d, xx, 1100, 42, 42, INK, 7, 1, WHITE, 300 + i)
                tx(d, (xx, 1108), "*", 60, INK, "mono")
            cross_s(d, 540, 1100, 75, RED, 13, seg(p, .68, .8))
            tx(d, (540, 1225), "PIN shayad na maange", 56, GREEN)
            tx(d, (540, 1325), "limit: bank aur rules par depend", 42, BLUE, "ink")


def v_payoff(img, d, t, dur):
    p = t / dur
    title(d, "Tap to pay formula", 80, INK)
    for i, (a, b, c) in enumerate((("field", "power", BLUE), ("chip", "code", RED), ("bank", "HAAN!", GREEN))):
        y = 540 + i * 290
        k = popk(p, .04 + i * .2, .18 + i * .2)
        if k <= .02: continue
        rect_s(d, 540 - 390 * k, y - 85 * k, 540 + 390 * k, y + 85 * k, INK, 8, 1, WHITE, 310 + i, 1.8)
        if k > .9:
            tx(d, (320, y), a, 76, INK)
            arrow_s(d, 470, y, 590, y, INK, 11, 1, 320 + i)
            tx(d, (760, y), b, 76, c)
        if i < 2 and p > .2 + i * .2:
            tx(d, (540, y + 145), "+", 100, INK, "mono")
    if p > .66:
        pill(d, 540, 1380, "bina battery, bina chhue!", int(50 * max(.4, popk(p, .66, .78))), RED, YEL)
    if p > .55: confetti(d, t - .55 * dur)


def qr(d, x0, y0, n=15, c=30, torn=True):
    """Decorative fake QR pattern (random blocks, not a scannable code)."""
    s = n * c
    d.rectangle([x0 - 30, y0 - 30, x0 + s + 30, y0 + s + 30], fill=WHITE, outline=INK, width=6)
    r = random.Random(12)
    for i in range(n):
        for j in range(n):
            if r.random() < .46: d.rectangle([x0 + i * c, y0 + j * c, x0 + i * c + c - 2, y0 + j * c + c - 2], fill=INK)
    for fx, fy in ((0, 0), (n - 5, 0), (0, n - 5)):
        a, b = x0 + fx * c, y0 + fy * c
        d.rectangle([a - 8, b - 8, a + 5 * c + 8, b + 5 * c + 8], fill=WHITE)
        d.rectangle([a, b, a + 5 * c, b + 5 * c], fill=INK)
        d.rectangle([a + c, b + c, a + 4 * c, b + 4 * c], fill=WHITE)
        d.rectangle([a + 2 * c, b + 2 * c, a + 3 * c, b + 3 * c], fill=INK)
    if torn:
        e = x0 + s + 34
        edge = [(e, y0 + s - 200), (e - 60, y0 + s - 150), (e - 80, y0 + s - 90), (e - 150, y0 + s - 70),
                (e - 170, y0 + s - 10), (e - 230, y0 + s + 34)]
        d.polygon(edge + [(e, y0 + s + 34)], fill=PAPER)
        stroke(d, edge, RED, 9, 1, 3, 330)


def v_end(img, d, t, dur):
    p = t / dur
    tx(d, (540, 300), "Kal ka topic", 80, GRAY, "ink")
    title(d, "Phata QR code?", 92, RED, 420)
    qr(d, 315, 550)
    y = 550 + 450 * (0.5 - 0.5 * math.cos(t * 2.6))
    d.line([270, y, 810, y], fill=GREEN, width=12)
    tx(d, (540, 1085), "...phir bhi scan kaise?", 54, INK)
    if p > .45:
        pill(d, 540, 1185, "kal dekhenge!", int(46 * max(.4, popk(p, .45, .58))), BLUE)
    bs = 1 + .06 * math.sin(t * 8); w2, h2 = 340 * bs, 110 * bs
    d.rounded_rectangle([540 - w2 / 2, 1340 - h2 / 2, 540 + w2 / 2, 1340 + h2 / 2], radius=26, fill=RED, outline=INK, width=6)
    tx(d, (540, 1340), "follow", int(66 * bs), WHITE)


VIS = {"hook": v_hook, "question": v_question, "xray": v_xray, "power": v_power, "range": v_range,
       "code": v_code, "bank": v_bank, "why": v_why, "payoff": v_payoff, "end": v_end}
