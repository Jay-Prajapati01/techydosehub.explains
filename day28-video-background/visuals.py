"""Day 28 visuals: how video calls swap your background.
New technique: real mask compositing. The person is a layer whose own alpha is the mask,
so the same pixels are pixelated, scored, turned into a silhouette and pasted on new scenery."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from engine import *

WHITE = (255, 255, 255)
SKIN = (240, 192, 150)
HAIR = (70, 45, 35)
S = 760  # side of the video window
X0, Y0 = 160, 480


def title(d, s, size=74, col=INK, y=375):
    while F(size).getlength(s) > 820: size -= 3
    tx(d, (540, y), s, size, col)


def pill(d, cx, cy, s, size=46, col=INK, fill=WHITE, seed=33, k=1.0):
    if k <= .05: return
    size = int(size * k)
    w = F(size).getlength(s) / 2 + 28
    rect_s(d, cx - w, cy - size * .85, cx + w, cy + size * .85, INK, 5, 1, fill, seed, 1.5)
    tx(d, (cx, cy), s, size, col)


def _person():
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    k = INK + (255,)
    d.rounded_rectangle([150, 520, 610, 900], radius=170, fill=BLUE + (255,), outline=k, width=9)
    d.rectangle([335, 440, 425, 545], fill=SKIN + (255,), outline=k, width=7)
    d.ellipse([235, 140, 525, 420], fill=HAIR + (255,))
    r = random.Random(4)
    for i in range(46):  # thin flyaway strands
        a = math.radians(180 + i * 4)
        x, y = 380 + 143 * math.cos(a), 280 + 138 * math.sin(a)
        L = r.uniform(25, 60)
        d.line([x, y, x + L * math.cos(a + r.uniform(-.5, .5)), y + L * math.sin(a + r.uniform(-.5, .5))],
               fill=HAIR + (255,), width=4)
    d.ellipse([260, 205, 500, 485], fill=SKIN + (255,), outline=k, width=8)
    d.chord([250, 180, 510, 330], 180, 360, fill=HAIR + (255,))
    for x in (325, 435):
        d.ellipse([x - 14, 322, x + 14, 350], fill=k)
    d.arc([330, 360, 430, 430], 20, 160, fill=k, width=8)
    return im


def _room():
    im = Image.new("RGB", (S, S), (226, 208, 180)); d = ImageDraw.Draw(im)
    d.rectangle([40, 90, 230, 320], fill=(150, 200, 240), outline=INK, width=7)
    d.line([135, 90, 135, 320], fill=INK, width=5)
    d.line([40, 205, 230, 205], fill=INK, width=5)
    for y in (230, 400):
        d.line([530, y, 730, y], fill=INK, width=9)
        for i in range(6):
            x = 540 + i * 30
            d.rectangle([x, y - 90 + (i % 3) * 14, x + 24, y - 6], fill=(RED, BLUE, GREEN, YEL)[i % 4], outline=INK, width=3)
    d.ellipse([60, 440, 160, 610], fill=(60, 170, 100), outline=INK, width=6)
    d.rectangle([75, 590, 145, 680], fill=(190, 110, 70), outline=INK, width=6)
    d.rectangle([0, 680, S, S], fill=(160, 120, 90))
    return im


def _beach():
    im = Image.new("RGB", (S, S), (140, 210, 250)); d = ImageDraw.Draw(im)
    d.ellipse([560, 60, 690, 190], fill=YEL, outline=INK, width=6)
    d.rectangle([0, 420, S, 560], fill=(40, 140, 210))
    for y in (455, 505):
        for x in range(20, S, 120):
            d.arc([x, y, x + 70, y + 30], 200, 340, fill=WHITE, width=6)
    d.rectangle([0, 560, S, S], fill=(245, 215, 140))
    d.line([110, 690, 150, 250], fill=(140, 95, 60), width=30)
    for a in (-175, -135, -90, -45, -5):
        x, y = 150 + 170 * math.cos(math.radians(a)), 250 + 110 * math.sin(math.radians(a)) + 40
        d.line([150, 250, x, y], fill=GREEN, width=28)
    return im


PERSON, ROOM, BEACH = _person(), _room(), _beach()
ALPHA = PERSON.split()[3]


def comp(bg, dx=0, mask=None):
    im = bg.copy()
    im.paste(PERSON.convert("RGB"), (int(dx), 0), mask or ALPHA)
    return im


def window(img, src, cx=540, cy=860, w=S, col=INK):
    x, y = int(cx - w / 2), int(cy - w / 2)
    d = ImageDraw.Draw(img)
    d.rectangle([x - 12, y - 12, x + w + 12, y + w + 12], fill=WHITE, outline=col, width=8)
    img.paste(src.resize((w, w), Image.BILINEAR).convert("RGB"), (x, y))
    return ImageDraw.Draw(img)


def _sil():
    im = Image.new("RGB", (S, S), (20, 20, 24))
    im.paste(Image.new("RGB", (S, S), WHITE), (0, 0), ALPHA)
    return im


SIL = _sil()
GN = 19
CELL = S // GN
COVER = np.asarray(ALPHA.resize((GN, GN), Image.BOX), dtype=np.float32) / 255


def v_hook(img, d, t, dur):
    p = t / dur
    swapped = p > .34
    title(d, "Kamra gaya kahan?!" if swapped else "Video call chal rahi hai...", 80, RED if swapped else INK)
    d = window(img, comp(BEACH if swapped else ROOM, 6 * math.sin(t * 4)), col=RED if swapped else INK)
    f = 1 - seg(p, .34, .46)
    if swapped and f > 0:
        box = (X0, Y0, X0 + S, Y0 + S)
        img.paste(Image.blend(img.crop(box), Image.new("RGB", (S, S), WHITE), f), box[:2])
        d = ImageDraw.Draw(img)
        for i in range(14):
            a = i / 14 * 6.283
            r0, r1 = 430 + 90 * (1 - f), 470 + 130 * (1 - f)
            d.line([540 + r0 * math.cos(a), 860 + r0 * math.sin(a), 540 + r1 * math.cos(a), 860 + r1 * math.sin(a)], fill=RED, width=12)
    pill(d, 540, 1330, "ek button... BEACH!" if swapped else "ghar se meeting", 50, INK, YEL if swapped else WHITE, 40,
         back(seg(p, .45, .6)) if swapped else 1)


def v_question(img, d, t, dur):
    p = t / dur
    title(d, "Kaun tum, kaun deewar?", 76)
    d = window(img, comp(ROOM))
    sy = Y0 + S * ((t * .55) % 1)
    d.line([X0, sy, X0 + S, sy], fill=BLUE, width=10)
    k = seg(p, .22, .42)
    if k > 0:
        arrow_s(d, 830, 1335, 660, 1150, RED, 10, k, 41)
        pill(d, 830, 1365, "insaan?", 50, WHITE, RED, 42, back(k))
    k = seg(p, .48, .68)
    if k > 0:
        arrow_s(d, 230, 1335, 230, 1060, BLUE, 10, k, 43)
        pill(d, 250, 1365, "deewar?", 50, WHITE, BLUE, 44, back(k))


def v_pixels(img, d, t, dur):
    p = t / dur
    title(d, "Sab kuch = pixels", 80)
    k = ease_io(seg(p, .12, .7))
    n = max(GN, int(S * (GN / S) ** k))
    src = comp(ROOM).resize((n, n), Image.BOX).resize((S, S), Image.NEAREST)
    d = window(img, src)
    if k > .9:
        m = int(GN * seg(p, .6, .85)) + 1
        for i in range(min(m, GN + 1)):
            d.line([X0 + i * CELL, Y0, X0 + i * CELL, Y0 + S], fill=INK, width=2)
            d.line([X0, Y0 + i * CELL, X0 + S, Y0 + i * CELL], fill=INK, width=2)
    pill(d, 540, 1345, "chhote rang ke dabbe", 50, INK, YEL, 45, back(seg(p, .5, .65)))


def v_guess(img, d, t, dur):
    p = t / dur
    title(d, "AI ka andaaza: %", 80, BLUE)
    base = comp(ROOM).resize((GN, GN), Image.BOX).resize((S, S), Image.NEAREST)
    d = window(img, base)
    k = seg(p, .08, .7)
    rows = int(GN * k + .5)
    heat = base.copy(); hd = ImageDraw.Draw(heat)
    for j in range(rows):
        for i in range(GN):
            v = COVER[j, i]
            col = tuple(int(a + (b - a) * v) for a, b in zip((70, 90, 170), (255, 80, 60)))
            hd.rectangle([i * CELL, j * CELL, i * CELL + CELL - 3, j * CELL + CELL - 3], fill=col)
    img.paste(heat, (X0, Y0)); d = ImageDraw.Draw(img)
    if k < 1:
        d.line([X0 - 30, Y0 + rows * CELL, X0 + S + 30, Y0 + rows * CELL], fill=YEL, width=14)
    a = back(seg(p, .55, .68))
    if a > .05:
        for gx, gy, lab, col, off in ((9, 14, "98% insaan", RED, 0), (2, 3, "3% insaan", BLUE, 90)):
            x, y = X0 + gx * CELL + CELL / 2, Y0 + gy * CELL + CELL / 2
            d.rectangle([x - 22, y - 22, x + 22, y + 22], outline=YEL, width=8)
            pill(d, x + off, y - 80, lab, 40, col, WHITE, 46 + gx, a)
    pill(d, 540, 1345, "pakka nahi, andaaza!", 48, INK, YEL, 47, back(seg(p, .72, .84)))


def v_mask(img, d, t, dur):
    p = t / dur
    title(d, "Ye hai MASK", 90)
    k = ease_io(seg(p, .12, .62))
    cur = comp(ROOM)
    h = int(S * k)
    if h > 0: cur.paste(SIL.crop((0, 0, S, h)), (0, 0))
    d = window(img, cur)
    if 0 < k < 1:
        d.line([X0 - 30, Y0 + h, X0 + S + 30, Y0 + h], fill=YEL, width=14)
    pill(d, 310, 1345, "safed = tum", 46, INK, WHITE, 48, back(seg(p, .55, .68)))
    pill(d, 770, 1345, "kaala = baaki", 46, WHITE, INK, 49, back(seg(p, .66, .79)))


def _card(img, src, cy, col, seed):
    """a flat layer seen at a slant"""
    w, h, sk = 500, 250, 130
    face = src.resize((w, h), Image.BILINEAR).convert("RGBA")
    big = face.transform((w + sk, h), Image.AFFINE, (1, sk / h, -sk, 0, 1, 0), resample=Image.BILINEAR)
    x, y = 540 - (w + sk) // 2 + 90, int(cy - h / 2)
    img.paste(big.convert("RGB"), (x, y), big.split()[3])
    d = ImageDraw.Draw(img)
    stroke(d, [(x + sk, y), (x + sk + w, y), (x + w, y + h), (x, y + h), (x + sk, y)], col, 8, 1, 1.5, seed)
    return d


def v_layers(img, d, t, dur):
    p = t / dur
    title(d, "Teen parat, ek photo", 76)
    k = ease_io(seg(p, .55, .76))
    if k < 1:
        solo = Image.new("RGB", (S, S), (200, 196, 186))
        solo.paste(PERSON.convert("RGB"), (0, 0), ALPHA)
        for i, (src, lab, col) in enumerate(((BEACH, "naya scene", BLUE), (SIL, "mask", INK), (solo, "tum", RED))):
            if p < .02 + i * .1: continue
            base = 1230 - i * 330
            drop = (1 - back(seg(p, .02 + i * .1, .2 + i * .1))) * -90
            cy = base + (900 - base) * k + drop
            d = _card(img, src, cy, col, 50 + i)
            if k < .2: pill(d, 175, cy, lab, 40, WHITE, col, 53 + i)
    else:
        d = window(img, comp(BEACH), cy=880, w=int(700 * (1 + .06 * pop(p, .76, 20))), col=GREEN)
        pill(d, 540, 1345, "naya background!", 54, INK, YEL, 56)


def v_hair(img, d, t, dur):
    p = t / dur
    title(d, "Kinare par gadbad", 80, RED)
    # mask with a jittery boundary, different every few frames
    r = np.random.default_rng(int(t * 9))
    a = np.asarray(ALPHA.resize((76, 76), Image.BOX), dtype=np.float32) / 255
    noisy = (a + r.normal(0, .28, a.shape) * ((a > .02) & (a < .98))) > .45
    mask = Image.fromarray((noisy * 255).astype(np.uint8)).resize((S, S), Image.NEAREST)
    cur = comp(BEACH, 0, mask)
    d = window(img, cur, cx=540, cy=730, w=520)
    s = 520 / S
    bx, by = 540 - 260 + 250 * s, 730 - 260 + 175 * s
    d.ellipse([bx - 55, by - 55, bx + 55, by + 55], outline=RED, width=8)
    k = back(seg(p, .18, .34))
    if k > .05:
        w = int(360 * k)
        z = cur.crop((190, 115, 310, 235)).resize((w, w), Image.NEAREST)
        cx, cy = 760, 1160
        arrow_s(d, bx + 30, by + 55, cx - 120, cy - 150, RED, 9, 1, 57)
        m = Image.new("L", (w, w), 0); ImageDraw.Draw(m).ellipse([0, 0, w - 1, w - 1], fill=255)
        img.paste(z, (cx - w // 2, cy - w // 2), m)
        d = ImageDraw.Draw(img)
        d.ellipse([cx - w / 2, cy - w / 2, cx + w / 2, cy + w / 2], outline=INK, width=11)
    pill(d, 300, 1100, "baal?", 54, INK, WHITE, 58, back(seg(p, .35, .48)))
    pill(d, 300, 1220, "ya deewar?", 50, INK, WHITE, 59, back(seg(p, .48, .6)))
    pill(d, 330, 1365, "jhil-mil!", 56, WHITE, RED, 60, back(seg(p, .65, .78)))


def _busy():
    im = ROOM.copy(); d = ImageDraw.Draw(im); r = random.Random(8)
    for _ in range(70):
        x, y, w = r.randint(0, S), r.randint(0, S), r.randint(25, 90)
        d.rectangle([x, y, x + w, y + w], fill=(HAIR, (120, 90, 70), BLUE, SKIN)[r.randrange(4)], outline=INK, width=4)
    return im


BUSY = _busy()


def v_tips(img, d, t, dur):
    p = t / dur
    title(d, "Behtar cut chahiye?", 78)
    r = np.random.default_rng(int(t * 8))
    a = np.asarray(ALPHA.resize((38, 38), Image.BOX), dtype=np.float32) / 255
    rag = Image.fromarray(((a + r.normal(0, .35, a.shape) > .5) * 255).astype(np.uint8)).resize((S, S), Image.NEAREST)
    bad = Image.blend(comp(BUSY, 0, rag), Image.new("RGB", (S, S), (10, 10, 30)), .55)
    good = comp(Image.new("RGB", (S, S), (235, 232, 220)))
    for i, (cy, src, lab, col) in enumerate(((690, bad, "andhera + bheed", RED), (1180, good, "roshni + saada", GREEN))):
        k = 1 if i == 0 else back(seg(p, .3, .44))
        if i == 1 and p < .3: break
        d = window(img, src, cx=340, cy=cy, w=max(40, int(420 * k)), col=col)
        if i == 0: cross_s(d, 790, cy - 40, 70, RED, 20, seg(p, .1, .28), 61)
        else: check_s(d, 790, cy - 40, 80, GREEN, 24, seg(p, .45, .62))
        tx(d, (780, cy + 100), lab, 40, col)


def v_payoff(img, d, t, dur):
    p = t / dur
    title(d, "Jadoo ka raaz", 84)
    for i, (s, col) in enumerate((("1. pixel pehchano", BLUE), ("2. mask banao", INK), ("3. baaki badlo", RED))):
        pill(d, 540, 500 + i * 120, s, 56, WHITE, col, 62 + i, back(seg(p, .04 + i * .14, .16 + i * .14)))
    if p > .46:
        which = BEACH if int(t * 3) % 2 == 0 else ROOM
        d = window(img, comp(which), cy=1085, w=max(60, int(440 * back(seg(p, .46, .6)))), col=GREEN)
    if p > .68:
        pill(d, 540, 1385, "AI + mask = naya kamra", 46, INK, YEL, 65, back(seg(p, .68, .8)))
        confetti(d, t - .68 * dur)


def follow(d, t):
    bs = 1 + .06 * math.sin(t * 8); w, h = 320 * bs, 100 * bs
    d.rounded_rectangle([540 - w / 2, 1360 - h / 2, 540 + w / 2, 1360 + h / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1360), "follow", int(62 * bs), WHITE)


def v_end(img, d, t, dur):
    p = t / dur
    tx(d, (540, 375), "Kal ka topic", 80, GRAY, "ink")
    title(d, "VIDEO COMPRESSION", 80, BLUE, 500)
    k = .5 - .5 * math.cos(t * 3)
    half = 260 - 170 * k
    rect_s(d, 540 - half, 700, 540 + half, 1060, INK, 9, 1, YEL, 66)
    tx(d, (540, 880), "1 GB" if k < .6 else "50 MB", 60 if k < .6 else 44, INK, "mono")
    for sx in (-1, 1):
        x = 540 + sx * (half + 24)
        d.rounded_rectangle([x - 18, 640, x + 18, 1120], radius=10, fill=INK)
        arrow_s(d, x + sx * 150, 880, x + sx * 40, 880, RED, 12, 1, 67 + sx)
    pill(d, 540, 1200, "file itni chhoti kaise?", 46, INK, WHITE, 69, back(seg(p, .2, .35)))
    follow(d, t)


VIS = {"hook": v_hook, "question": v_question, "pixels": v_pixels, "guess": v_guess, "mask": v_mask,
       "layers": v_layers, "hair": v_hair, "tips": v_tips, "payoff": v_payoff, "end": v_end}
