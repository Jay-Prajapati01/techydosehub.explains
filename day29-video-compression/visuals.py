"""Day 29 visuals: how a 1 GB video becomes 50 MB (sizes are examples).
New technique: live pixel subtraction. Two frames are really subtracted on screen, so only the
pixels that changed light up, and only those are kept."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from engine import *

WHITE = (255, 255, 255)
VW, VH = 480, 320
DARK = (28, 28, 34)


def title(d, s, size=74, col=INK, y=375):
    while F(size).getlength(s) > 820: size -= 3
    tx(d, (540, y), s, size, col)


def pill(d, cx, cy, s, size=46, col=INK, fill=WHITE, seed=33, k=1.0):
    if k <= .05: return
    size = int(size * k)
    w = F(size).getlength(s) / 2 + 28
    rect_s(d, cx - w, cy - size * .85, cx + w, cy + size * .85, INK, 5, 1, fill, seed, 1.5)
    tx(d, (cx, cy), s, size, col)


def _bg():
    im = Image.new("RGB", (VW, VH), (150, 210, 250)); d = ImageDraw.Draw(im)
    d.ellipse([380, 30, 440, 90], fill=YEL, outline=INK, width=4)
    d.polygon([(0, 220), (110, 80), (230, 220)], fill=(120, 170, 120), outline=INK)
    d.polygon([(150, 220), (290, 110), (420, 220)], fill=(95, 150, 110), outline=INK)
    d.rectangle([0, 220, VW, VH], fill=(120, 120, 128))
    for x in range(10, VW, 90): d.rectangle([x, 290, x + 45, 300], fill=WHITE)
    return im


BG = _bg()


def frame(x):
    """one video frame with the car at x"""
    im = BG.copy(); d = ImageDraw.Draw(im); x = int(x)
    d.rounded_rectangle([x, 205, x + 140, 260], radius=16, fill=RED, outline=INK, width=4)
    d.rounded_rectangle([x + 30, 172, x + 105, 210], radius=12, fill=RED, outline=INK, width=4)
    d.rectangle([x + 42, 182, x + 92, 205], fill=(200, 235, 255))
    for wx in (x + 30, x + 110):
        d.ellipse([wx - 20, 240, wx + 20, 280], fill=INK)
        d.ellipse([wx - 7, 253, wx + 7, 267], fill=WHITE)
    return im


def show(img, src, cx, cy, w, col=INK):
    h = int(w * src.height / src.width); x, y = int(cx - w / 2), int(cy - h / 2)
    d = ImageDraw.Draw(img)
    d.rectangle([x - 9, y - 9, x + w + 9, y + h + 9], fill=WHITE, outline=col, width=7)
    img.paste(src.resize((w, h), Image.BILINEAR), (x, y))
    return ImageDraw.Draw(img)


def filecard(img, cx, cy, w, h, label, col):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    c = min(w, h) * .2
    pts = [(x0, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1), (x0, y1)]
    d.polygon(pts, fill=col)
    stroke(d, pts + [(x0, y0)], INK, 8, 1, 1.8, 20)
    tx(d, (cx, cy), label, max(14, int(min(w * .24, h * .3))), INK, "mono")
    return d


def v_hook(img, d, t, dur):
    p = t / dur
    k = ease_io(seg(p, .22, .68))
    title(d, "Ghusegi kaise?!" if p < .68 else "Ghus gayi!", 90, INK if p < .68 else RED)
    rect_s(d, 420, 1110, 660, 1290, INK, 9, 1, (170, 120, 80), 21)  # box back wall
    shake = 9 * math.sin(t * 60) * (1 if .3 < p < .68 else 0)
    w = 640 + (180 - 640) * k; h = 560 + (130 - 560) * k
    cy = 760 + (1170 - 760) * k
    d = filecard(img, 540 + shake, cy, w, h, "1 GB" if p < .55 else ("50 MB" if p < .68 else ""), YEL)
    if .15 < p < .68:
        for sx in (-1, 1):
            x = 540 + sx * (w / 2 + 40)
            arrow_s(d, x + sx * 110, cy, x, cy, RED, 16, 1, 22 + sx)
        arrow_s(d, 540, max(470, cy - h / 2 - 130), 540, cy - h / 2 - 20, RED, 16, 1, 25)
    if p >= .68:
        rect_s(d, 420, 1180, 660, 1290, INK, 9, 1, (200, 150, 100), 26)
        tx(d, (540, 1235), "50 MB", 50, INK, "mono")
        for i in range(10):
            a = i / 10 * 6.283
            d.line([540 + 190 * math.cos(a), 1190 + 150 * math.sin(a), 540 + 250 * math.cos(a), 1190 + 205 * math.sin(a)], fill=RED, width=10)
    pill(d, 540, 1375, "(sizes: example)", 36, GRAY, WHITE, 27)


def v_question(img, d, t, dur):
    p = t / dur
    title(d, "950 MB kahan gaya?", 80)
    k = ease_io(seg(p, .3, .7))
    rect_s(d, 220, 500, 440, 1220, INK, 8, 1, (190, 215, 250), 28)
    tx(d, (330, 1290), "1 GB", 60, INK, "mono")
    top = 500 + (1185 - 500) * k
    rect_s(d, 640, top, 860, 1220, INK, 8, 1, YEL, 29)
    tx(d, (750, 1290), "50 MB", 60, INK, "mono")
    if p > .4:
        r = random.Random(5)
        for i in range(26):
            u = (t * .8 + r.random()) % 1
            x, y = 750 + r.uniform(-130, 130) + u * r.uniform(-60, 60), 520 + u * 560
            if y < top - 30:
                d.rectangle([x, y, x + 20, y + 20], fill=(RED, BLUE, GREEN)[i % 3], outline=INK, width=3)
    pill(d, 750, 560, "kya kata?", 52, WHITE, RED, 30, back(seg(p, .68, .8)))
    pill(d, 540, 1390, "(example)", 36, GRAY, WHITE, 31)


def v_strip(img, d, t, dur):
    p = t / dur
    title(d, "Video = photos ki line", 74)
    shift = t * 330
    for row, cy in enumerate((650, 990)):
        d.rectangle([0, cy - 150, W, cy + 150], fill=INK)
        sh = shift if row == 0 else -shift
        for x in range(-60, 1160, 60):
            xx = x + sh % 60
            d.rectangle([xx, cy - 138, xx + 26, cy - 116], fill=PAPER)
            d.rectangle([xx, cy + 116, xx + 26, cy + 138], fill=PAPER)
        first = math.floor(sh / 300)
        for i in range(-1, 5):
            x = i * 300 + sh % 300
            img.paste(frame(((i - first + row * 3) * 38) % 340).resize((270, 180)), (int(x), cy - 90))
        d = ImageDraw.Draw(img)
    n = max(1, int(1800 * ease_io(seg(p, .1, .7))))
    tx(d, (540, 1230), str(n), 110, RED, "mono")
    pill(d, 540, 1365, "1 min x 30 fps = 1800 photos", 46, INK, YEL, 32, back(seg(p, .3, .45)))


A, B = frame(90), frame(150)
DIFF = np.abs(np.asarray(B, dtype=np.int16) - np.asarray(A, dtype=np.int16)).max(axis=2) > 25
ONLY = Image.fromarray(np.where(DIFF[..., None], np.asarray(B), np.array(DARK, dtype=np.uint8)).astype(np.uint8))
PCT = int(round(DIFF.mean() * 100))


def v_diff(img, d, t, dur):
    p = t / dur
    title(d, "Photo 2 minus photo 1", 74)
    d = show(img, A, 290, 600, 390)
    d = show(img, B, 790, 600, 390)
    tx(d, (290, 770), "photo 1", 44, GRAY, "ink"); tx(d, (790, 770), "photo 2", 44, GRAY, "ink")
    tx(d, (540, 600), "-", 110, RED)
    k = seg(p, .2, .6)
    cur = B.copy()
    wd = int(VW * k)
    if wd > 0: cur.paste(ONLY.crop((0, 0, wd, VH)), (0, 0))
    d = show(img, cur, 540, 1060, 690, RED if k >= 1 else INK)
    if 0 < k < 1:
        x = 540 - 345 + 690 * k
        d.line([x, 820, x, 1300], fill=YEL, width=14)
    pill(d, 540, 1385, "sirf %d%% pixels badle!" % PCT, 48, INK, YEL, 34, back(seg(p, .64, .76)))


def diff_tile(x0, x1):
    a, b = np.asarray(frame(x0), dtype=np.int16), np.asarray(frame(x1), dtype=np.int16)
    m = np.abs(b - a).max(axis=2) > 25
    return Image.fromarray(np.where(m[..., None], b, np.array(DARK, dtype=np.int16)).astype(np.uint8))


TILES = [frame(20)] + [diff_tile(20 + 55 * (i - 1), 20 + 55 * i) for i in range(1, 6)]


def v_keys(img, d, t, dur):
    p = t / dur
    title(d, "Key frame + badlaav", 76)
    for i in range(6):
        k = back(seg(p, .05 + i * .1, .17 + i * .1))
        if k <= .05: continue
        cx, cy = 310 + (i % 2) * 460, 560 + (i // 2) * 270
        d = show(img, TILES[i], cx, cy, max(30, int(300 * k)), GREEN if i == 0 else INK)
        if i == 0:
            pill(d, cx, cy + 105 * k, "KEY = poori", 36, WHITE, GREEN, 35, k)
        else:
            pill(d, cx, cy + 105 * k, "sirf badlaav", 30, INK, YEL, 36 + i, k)
    pill(d, 540, 1390, "poori photo kabhi kabhi", 46, INK, WHITE, 43, back(seg(p, .68, .8)))


def v_blocks(img, d, t, dur):
    p = t / dur
    title(d, "Block dhoondo, khiskao", 74)
    w, s = 600, 600 / VW
    a, b = frame(60), frame(240)
    crop = a.crop((60, 165, 200, 285))
    for lab, src, cy in (("pehle", a, 670), ("baad mein", b, 1100)):
        d = show(img, src, 540, cy, w)
        pill(d, 190 if lab == "pehle" else 210, cy - 180, lab, 34, INK, WHITE, 44)
    x0, y0 = 240 + 60 * s, 670 - VH * s / 2 + 165 * s
    x1, y1 = 240 + 240 * s, 1100 - VH * s / 2 + 165 * s
    bw, bh = 140 * s, 120 * s
    d.rectangle([x0, y0, x0 + bw, y0 + bh], outline=YEL, width=10)
    k = ease_io(seg(p, .2, .6))
    if k > 0:
        x, y = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
        img.paste(crop.resize((int(bw), int(bh))), (int(x), int(y)))
        d = ImageDraw.Draw(img)
        d.rectangle([x, y, x + bw, y + bh], outline=YEL, width=10)
        arrow_s(d, x0 + bw / 2, y0 + bh / 2, x + bw / 2, y + bh / 2, BLUE, 11, 1, 45)
    pill(d, 540, 1370, "likho: 'yahan khiska do'", 46, WHITE, BLUE, 46, back(seg(p, .62, .76)))


def crunch(src, block, levels):
    im = src.resize((max(1, src.width // block), max(1, src.height // block)), Image.BOX).resize(src.size, Image.NEAREST)
    a = np.asarray(im, dtype=np.float32); step = 255 / levels
    return Image.fromarray(np.clip(np.round(a / step) * step, 0, 255).astype(np.uint8))


SMOOTH = frame(170)
FINE = Image.fromarray(np.clip(np.asarray(SMOOTH, dtype=np.float32) +
                               np.random.default_rng(2).normal(0, 14, (VH, VW))[..., None], 0, 255).astype(np.uint8))


def v_lossy(img, d, t, dur):
    p = t / dur
    title(d, "Baareek detail? Bye!", 78, RED)
    k = ease_io(seg(p, .2, .65))
    cur = FINE.copy()
    wd = int(VW * k)
    if wd > 0: cur.paste(SMOOTH.crop((0, 0, wd, VH)), (0, 0))
    d = show(img, cur, 540, 750, 780)
    if 0 < k < 1:
        d.line([150 + 780 * k, 480, 150 + 780 * k, 1020], fill=RED, width=12)
    # bin that catches the thrown away grain
    pts = [(470, 1200), (610, 1200), (590, 1330), (490, 1330)]
    d.polygon(pts, fill=(200, 196, 186))
    stroke(d, pts + [pts[0]], INK, 9, 1, 1.8, 47)
    d.rounded_rectangle([455, 1175, 625, 1198], radius=8, fill=INK)
    if 0 < k < 1:
        for i in range(18):
            u = (t * 1.4 + i / 18) % 1
            sx = 150 + 780 * k
            x = sx + (540 - sx) * u + 30 * math.sin(i * 7)
            y = 750 + 430 * u * u
            d.rectangle([x, y, x + 16, y + 16], fill=(90, 90, 100))
    pill(d, 260, 1280, "file halki", 44, INK, YEL, 48, back(seg(p, .55, .68)))
    pill(d, 820, 1280, "dikhe same", 44, WHITE, GREEN, 49, back(seg(p, .66, .78)))


def v_net(img, d, t, dur):
    p = t / dur
    title(d, "Slow net = dabbe", 82)
    k = seg(p, .15, .6)
    block = 1 + int(23 * ease_io(k))
    levels = int(32 - 27 * k)
    d = show(img, crunch(frame(60 + 200 * p), block, levels), 540, 760, 800, RED if k > .5 else INK)
    bars = 4 - int(3 * k + .2)
    for i in range(4):
        x, h = 210 + i * 70, 50 + i * 38
        d.rounded_rectangle([x, 1270 - h, x + 45, 1270], radius=8,
                            fill=(GREEN if bars > 2 else RED) if i < bars else WHITE, outline=INK, width=5)
    pill(d, 750, 1190, "zyada kaata!", 50, WHITE, RED, 50, back(seg(p, .55, .68)))
    pill(d, 540, 1370, "kam data = mote dabbe", 46, INK, YEL, 51, back(seg(p, .66, .78)))


def v_payoff(img, d, t, dur):
    p = t / dur
    title(d, "Chhota karne ka raaz", 76)
    for i, (s, col) in enumerate((("1. key frames", GREEN), ("2. sirf badlaav", BLUE), ("3. baareeki bahar", RED))):
        pill(d, 540, 500 + i * 125, s, 56, WHITE, col, 52 + i, back(seg(p, .04 + i * .15, .17 + i * .15)))
    k = ease_io(seg(p, .48, .72))
    rect_s(d, 130, 870, 950, 980, INK, 8, 1, WHITE, 55)
    d.rounded_rectangle([138, 878, 138 + 804 * (1 - .95 * k), 972], radius=10, fill=YEL)
    tx(d, (540, 925), "%d MB" % int(round(1000 - 950 * k)), 66, INK, "mono")
    if p > .72:
        z = 220 * back(seg(p, .72, .84)) + 20
        d = filecard(img, 540, 1160, z, z, "50 MB", YEL)
        check_s(d, 780, 1160, 70, GREEN, 22, seg(p, .76, .9))
        confetti(d, t - .72 * dur)
    pill(d, 540, 1385, "(sizes: example)", 36, GRAY, WHITE, 56)


def follow(d, t):
    bs = 1 + .06 * math.sin(t * 8); w, h = 320 * bs, 100 * bs
    d.rounded_rectangle([540 - w / 2, 1360 - h / 2, 540 + w / 2, 1360 + h / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1360), "follow", int(62 * bs), WHITE)


def v_end(img, d, t, dur):
    p = t / dur
    tx(d, (540, 375), "Kal ka topic", 80, GRAY, "ink")
    title(d, "FACE FILTERS", 100, BLUE, 500)
    cx = 540 + 30 * math.sin(t * 2.5)
    ell_s(d, cx, 880, 200, 240, INK, 9, 1, (240, 192, 150), 57)
    for x in (cx - 80, cx + 80):
        d.ellipse([x - 16, 825, x + 16, 857], fill=INK)
    d.arc([cx - 80, 910, cx + 80, 1010], 20, 160, fill=INK, width=10)
    for i in range(int(14 * seg(p, .1, .5))):  # tracking dots
        a = i / 14 * 6.283
        x, y = cx + 158 * math.cos(a), 880 + 192 * math.sin(a)
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=GREEN)
    k = back(seg(p, .35, .52))
    if k > .05:
        for sx in (-1, 1):
            d.polygon([(cx + sx * 70, 655), (cx + sx * 220, 655 - 40 * k), (cx + sx * 200, 655 + 150 * k)], fill=(150, 95, 60), outline=INK)
            x = cx + sx * 85
            d.ellipse([x - 62 * k, 840 - 50 * k, x + 62 * k, 840 + 50 * k], outline=RED, width=14)
        d.line([cx - 24, 840, cx + 24, 840], fill=RED, width=12)
    pill(d, 540, 1200, "chehre pe chipakta kaise?", 46, INK, WHITE, 58, back(seg(p, .55, .68)))
    follow(d, t)


VIS = {"hook": v_hook, "question": v_question, "strip": v_strip, "diff": v_diff, "keys": v_keys,
       "blocks": v_blocks, "lossy": v_lossy, "net": v_net, "payoff": v_payoff, "end": v_end}
