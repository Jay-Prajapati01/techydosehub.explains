"""Day 9 visuals: how a song-ID app names a tune.
New technique: live scrolling spectrogram, loud peaks light up as stars, star pairs connect into a
constellation fingerprint that slides over a database until it locks on."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from engine import *

WHITE = (255, 255, 255)
SONGS = ["Jugnu Express", "Chai Wali Shaam", "Paratha Moon"]

# the recorded clip: strong peaks as (time 0..1, frequency 0..1)
PEAKS = [(.05, .25), (.11, .68), (.19, .42), (.26, .83), (.33, .18), (.39, .57), (.47, .35),
         (.53, .74), (.61, .22), (.68, .62), (.76, .45), (.83, .86), (.90, .30), (.96, .66)]
PAIRS = [(0, 1), (0, 2), (2, 3), (2, 5), (4, 5), (5, 7), (6, 7), (6, 9), (8, 9), (9, 11), (10, 11), (10, 13), (12, 13)]

def make_spec(noise=0.0, W_=1400, H_=300):
    r = np.random.default_rng(11)
    a = r.random((H_ // 6, W_ // 10)) ** 3 * (0.30 + noise * 0.55)
    a = np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((W_, H_), Image.BICUBIC), float) / 255
    yy, xx = np.mgrid[0:H_, 0:W_]
    for t_, f_ in PEAKS:
        cx, cy = t_ * W_, (1 - f_) * H_
        a += np.exp(-(((xx - cx) / 34) ** 2 + ((yy - cy) / 9) ** 2))
        a += 0.4 * np.exp(-(((xx - cx - 30) / 50) ** 2 + ((yy - cy) / 6) ** 2))
    a = np.clip(a, 0, 1)
    stops = [0, .25, .55, .8, 1.0]
    cols = [(255, 253, 244), (205, 224, 250), (47, 125, 225), (90, 50, 160), (232, 69, 60)]
    rgb_ = np.stack([np.interp(a, stops, [c[i] for c in cols]) for i in range(3)], -1)
    return Image.fromarray(rgb_.astype(np.uint8))

_SPEC = {}
def spec(noise=0.0):
    if noise not in _SPEC: _SPEC[noise] = make_spec(noise)
    return _SPEC[noise]

def pt(box, i):
    x0, y0, x1, y1 = box; t_, f_ = PEAKS[i]
    return x0 + t_ * (x1 - x0), y1 - f_ * (y1 - y0)

def star(d, x, y, r, fill=YEL, rot=0.0, w=4):
    if r < 3: return
    pts = [(x + (r if k % 2 == 0 else r * .45) * math.sin(k * math.pi / 5 + rot),
            y - (r if k % 2 == 0 else r * .45) * math.cos(k * math.pi / 5 + rot)) for k in range(10)]
    d.polygon(pts, fill=fill, outline=INK, width=w)

def panel(img, d, box, scroll=1.0, noise=0.0, fade=0.0):
    """Spectrogram panel; new columns appear at the right edge and scroll left until the clip is full."""
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    s = spec(noise).resize((w, h), Image.BILINEAR)
    if fade > 0: s = Image.blend(s, Image.new("RGB", (w, h), (255, 253, 244)), fade)
    cur = int(w * clamp(scroll))
    d.rectangle(box, fill=(255, 253, 244))
    if cur > 0: img.paste(s.crop((0, 0, cur, h)), (x1 - cur, y0))
    rect_s(d, x0 - 4, y0 - 4, x1 + 4, y1 + 4, INK, 7, 1, None, 601, 1.5)

def constellation(d, box, lines=1.0, stars=1.0, col=BLUE, r=24, t=0.0, w=5):
    n = len(PAIRS)
    for k, (a, b) in enumerate(PAIRS):
        q = clamp(lines * n - k)
        if q > 0: stroke(d, [pt(box, a), pt(box, b)], col, w, q, 1.2, 610 + k)
    for i in range(len(PEAKS)):
        k = back(clamp(stars * len(PEAKS) - i))
        if k > 0: star(d, *pt(box, i), r * k * (1 + .08 * math.sin(t * 6 + i)))

def title(d, s, col=RED, size=78): tx(d, (540, 310), s, size, col)

def box_label(d, cx, cy, w, h, s, size, col=INK, fill=WHITE, seed=620, k=1.0):
    if k <= .03: return
    rect_s(d, cx - w * k / 2, cy - h * k / 2, cx + w * k / 2, cy + h * k / 2, INK, 6, 1, fill, seed, 1.5)
    tx(d, (cx, cy), s, int(size * k), col)

def phone(d, cx, cy, w, h, seed=630):
    rect_s(d, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, INK, 9, 1, WHITE, seed, 1.5)
    stroke(d, [(cx - 40, cy - h / 2 + 28), (cx + 40, cy - h / 2 + 28)], INK, 8, 1, 1, seed + 1)

def note(d, x, y, col, s=1.0):
    d.ellipse([x - 20 * s, y - 14 * s, x + 14 * s, y + 14 * s], fill=col)
    d.line([(x + 12 * s, y), (x + 12 * s, y - 70 * s), (x + 40 * s, y - 50 * s)], fill=col, width=int(8 * s), joint="curve")

def wave(d, y, t, x0, x1, amp, col, seed, w=6, reveal=1.0):
    r = random.Random(seed + int(t * 12))
    pts = [(x, y + amp * math.sin(x * .045 + t * 9) * math.sin(x * .011 - t * 3) + r.uniform(-amp, amp) * .25)
           for x in range(x0, int(x0 + (x1 - x0) * clamp(reveal)) + 1, 8)]
    if len(pts) > 1: d.line(pts, fill=col, width=w, joint="curve")

# ------------------------------------------------------------------ scenes
def v_hook(img, d, t, dur):
    p = t / dur
    n = int(2_00_00_000 * ease_out(clamp(t / 1.4)))
    s = "{:,}".format(n)
    hl(img, (130, 385, 950, 505), YEL, 220)
    tx(d, (540, 300), "karodon gaane", 70, INK, "ink")
    tx(d, (540, 445), s if n < 2_00_00_000 else "2,00,00,000+", 84, RED, "mono")
    for i in range(36):
        x = 120 + (i % 9) * 105; y = 590 + (i // 9) * 80
        if p > i * .008: note(d, x, y, [BLUE, GRAY, GREEN, INK][(i * 7) % 4], .55)
    k = back(seg(p, .28, .42))
    if k > 0:
        cx, cy = 540, 1030
        for i in range(3):
            r = 150 + ((t * 140 + i * 70) % 210)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(200, 215, 240), width=6)
        ell_s(d, cx, cy, 150 * k, 150 * k, INK, 8, 1, YEL, 640)
        tx(d, (cx, cy - 20), "%d" % min(5, 1 + int(5 * seg(p, .3, .6))), int(150 * k), INK, "mono")
        tx(d, (cx, cy + 85), "second", int(44 * k), INK, "ink")
    wave(d, 1240, t, 90, 990, 55, RED, 650, 6, seg(p, .3, .55))
    if p > .68:
        box_label(d, 540, 1365, 620, 110, "naam mil gaya!", 60, GREEN, WHITE, 651, back(seg(p, .68, .8)))

def v_question(img, d, t, dur):
    p = t / dur
    title(d, "Guess karo!", BLUE, 96)
    opts = [("A", "poora gaana", "shuru se aakhir tak", 650, RED), ("B", "kuch aur...", "koi chhupa raaz?", 1070, GREEN)]
    for i, (l, a, b, y, c) in enumerate(opts):
        k = back(seg(p, .1 + i * .25, .3 + i * .25))
        if k <= .03: continue
        wig = 8 * math.sin(t * 5 + i * 3)
        rect_s(d, 540 - 450 * k, y - 150 * k + wig, 540 + 450 * k, y + 150 * k + wig, INK, 8, 1, WHITE, 660 + i, 2)
        d.ellipse([150, y - 65 * k + wig, 150 + 130 * k, y + 65 * k + wig], fill=c, outline=INK, width=5)
        tx(d, (215, y + wig), l, int(68 * k), WHITE, "mono")
        tx(d, (640, y - 35 + wig), a, int(66 * k), INK)
        tx(d, (640, y + 55 + wig), b, int(46 * k), c, "ink")
    tx(d, (540, 865), "ya", 70, GRAY, "ink")
    if p > .7: tx(d, (540, 1350), "comment karo: A ya B?", 56, RED)

def v_record(img, d, t, dur):
    p = t / dur
    title(d, "Step 1: suno", RED)
    phone(d, 790, 850, 260, 540)
    pulse = 1 + .12 * math.sin(t * 8)
    d.ellipse([790 - 60 * pulse, 830 - 60 * pulse, 790 + 60 * pulse, 830 + 60 * pulse], fill=RED, outline=INK, width=6)
    tx(d, (790, 950), "REC", 46, RED, "mono")
    tx(d, (790, 1020), "0:0%d" % min(5, int(6 * p)), 56, INK, "mono")
    note(d, 130, 650, BLUE, 1.3); tx(d, (330, 620), "gaana", 52, BLUE, "ink")
    wave(d, 720, t, 80, 640, 65, BLUE, 670, 7)
    tx(d, (330, 940), "shor: baatein, horn...", 46, GRAY, "ink")
    wave(d, 1040, t * 1.7, 80, 640, 40, GRAY, 680, 5)
    for i, (y0, c) in enumerate([(720, BLUE), (1040, GRAY)]):
        for j in range(3):
            q = (t * .8 + j / 3) % 1
            x = 600 + q * 90; y = y0 + (850 - y0) * q
            d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=c)
    if p > .55:
        box_label(d, 540, 1300, 760, 120, "sab ek saath record", 54, INK, YEL, 690, back(seg(p, .55, .7)))

def v_spectro(img, d, t, dur):
    p = t / dur
    title(d, "Awaaz ki tasveer", BLUE)
    wave(d, 480, t, 120, 960, 40, INK, 700, 5)
    arrow_s(d, 540, 545, 540, 630, INK, 8, seg(p, .1, .2), 701)
    box = (170, 660, 980, 1170)
    sc_ = seg(p, .15, .85)
    panel(img, d, box, sc_)
    if sc_ < 1: d.line([(box[2] - 3, box[1]), (box[2] - 3, box[3])], fill=RED, width=6)
    arrow_s(d, 110, 1160, 110, 690, RED, 8, seg(p, .45, .58), 702)
    f = Image.new("RGBA", (420, 80), (0, 0, 0, 0))
    ImageDraw.Draw(f).text((210, 40), "frequency", font=F(48), fill=RED + (255,), anchor="mm")
    if p > .5: paste_rot(img, f, (75, 920), 90)
    d = ImageDraw.Draw(img)
    arrow_s(d, 200, 1220, 960, 1220, GREEN, 8, seg(p, .35, .5), 703)
    if p > .38: tx(d, (560, 1275), "time", 56, GREEN)
    if p > .72: box_label(d, 560, 1390, 520, 90, "= spectrogram", 46, INK, YEL, 704, back(seg(p, .72, .85)))

SBOX = (90, 520, 990, 1190)
def v_stars(img, d, t, dur):
    p = t / dur
    title(d, "Sirf taare bachao", INK)
    panel(img, d, SBOX, 1.0, 0.0, ease_io(seg(p, .55, .85)) * .96)
    s = seg(p, .08, .55)
    if .06 < p < .56:
        x = SBOX[0] + (SBOX[2] - SBOX[0]) * s
        d.line([(x, SBOX[1]), (x, SBOX[3])], fill=RED, width=8)
    for i, (t_, f_) in enumerate(PEAKS):
        k = back(clamp((s - t_) / .08))
        if k > 0:
            x, y = pt(SBOX, i)
            if k < 1.05 and s - t_ < .14: ell_s(d, x, y, 50, 50, RED, 5, 1, None, 710 + i, 1)
            star(d, x, y, 30 * k * (1 + .1 * math.sin(t * 7 + i)))
    tx(d, (540, 1270), "stars: %d" % sum(1 for a, _ in PEAKS if s >= a), 60, BLUE, "mono")
    if p > .7: box_label(d, 540, 1390, 640, 110, "baaki data: delete!", 52, RED, WHITE, 730, back(seg(p, .7, .82)))

def v_pairs(img, d, t, dur):
    p = t / dur
    title(d, "Jodi banao", GREEN, 88)
    box = (120, 500, 960, 1000)
    rect_s(d, 80, 450, 1000, 1050, INK, 7, 1, WHITE, 740, 1.5)
    for i in range(len(PEAKS)): star(d, *pt(box, i), 22)
    constellation(d, box, seg(p, .38, .85) if p > .38 else 0, 1, BLUE, 22, t)
    a, b = pt(box, 4), pt(box, 5)
    stroke(d, [a, b], RED, 10, seg(p, .08, .24), 1, 741)
    if p > .05:
        for q in (a, b): ell_s(d, q[0], q[1], 46, 46, RED, 6, 1, None, 742, 1)
        tx(d, (a[0], a[1] + 75), "f1", 46, RED, "mono"); tx(d, (b[0] + 75, b[1]), "f2", 46, RED, "mono")
    for i, (lab, x, c) in enumerate([("f1", 200, BLUE), ("f2", 460, BLUE), ("time gap", 800, RED)]):
        box_label(d, x, 1150, 180 if i < 2 else 320, 110, lab, 52, c, WHITE, 750 + i, back(seg(p, .2 + i * .1, .32 + i * .1)))
    if p > .42: tx(d, (330, 1150), "+", 60); tx(d, (590, 1150), "+", 60)
    if p > .62:
        arrow_s(d, 540, 1225, 540, 1290, INK, 8, seg(p, .62, .7), 760)
        box_label(d, 540, 1380, 600, 130, "hash #A7F3", 68, INK, YEL, 761, back(seg(p, .65, .8)))

def v_index(img, d, t, dur):
    p = t / dur
    title(d, "Bada index", BLUE, 92)
    rows = [("#19C2", SONGS[1], "0:41"), ("#5B0E", SONGS[2], "1:12"), ("#A7F3", SONGS[0], "0:32"),
            ("#C481", SONGS[2], "2:05"), ("#D9AA", SONGS[0], "0:34"), ("#F120", SONGS[1], "0:08")]
    box_label(d, 540, 455, 380, 100, "#A7F3", 62, INK, YEL, 770, back(seg(p, 0, .12)))
    rect_s(d, 80, 580, 1000, 1330, INK, 8, 1, (255, 252, 225), 771, 2)
    tx(d, (200, 635), "hash", 44, GRAY, "ink"); tx(d, (540, 635), "gaana", 44, GRAY, "ink"); tx(d, (880, 635), "kab", 44, GRAY, "ink")
    scan = seg(p, .15, .55)
    cur = int(scan * 26) % 6 if scan < 1 else 2
    for i, (h, s, when) in enumerate(rows):
        y = 720 + i * 105
        if p > .15 and i == cur:
            d.rounded_rectangle([105, y - 45, 975, y + 45], radius=14, fill=(190, 240, 205) if scan >= 1 else YEL)
        tx(d, (200, y), h, 46, INK, "mono"); tx(d, (540, y), s, 46, BLUE if scan >= 1 and i == 2 else INK); tx(d, (880, y), when, 46, INK, "mono")
        stroke(d, [(110, y + 52), (970, y + 52)], (215, 208, 190), 3, 1, 1, 780 + i)
    if p > .58: arrow_s(d, 40, 930, 110, 930, RED, 10, seg(p, .58, .66), 790)
    if p > .65: box_label(d, 540, 1420, 800, 100, "har hash -> gaana + time", 50, GREEN, WHITE, 791, back(seg(p, .65, .78)))

def v_beep(img, d, t, dur):
    """The clip's constellation slides over songs until it locks; offset votes pile up."""
    p = t / dur
    locked = p >= .55
    title(d, "LOCK! Mil gaya" if locked else "Slide karke milao", GREEN if locked else INK, 76)
    LW, target = 330, 440
    if p < .12: name, x = SONGS[1], 90 + 570 * p / .12
    elif p < .24: name, x = SONGS[2], 90 + 570 * (p - .12) / .12
    else: name, x = SONGS[0], 90 + (target - 90) * ease_io(seg(p, .27, .55)) if p < .55 else target
    tx(d, (540, 430), "database: " + name, 50, BLUE)
    box = (80, 500, 1000, 860)
    rect_s(d, *box, INK, 7, 1, WHITE, 800, 1.5)
    r = random.Random(20 + len(name))
    for _ in range(26): star(d, r.uniform(110, 970), r.uniform(530, 830), 15, (220, 216, 205), 0, 3)
    qbox = (target, 540, target + LW, 820)
    if name == SONGS[0]:
        for i in range(len(PEAKS)): star(d, *pt(qbox, i), 17, (255, 255, 255))
    win = (x, 540, x + LW, 820)
    rect_s(d, x - 24, 515, x + LW + 24, 845, GREEN if locked else RED, 9 if locked else 6, 1, None, 801, 1.5)
    constellation(d, win, 1, 1, GREEN if locked else RED, 15, t, 4)
    tx(d, (540, 920), "matches kis time gap par?", 46, INK, "ink")
    base = 1240
    stroke(d, [(110, base), (970, base)], INK, 7, 1, 1, 802)
    hs = [40, 25, 55, 30, 20, 45, 35, 50, 25, 30, 40]
    grow = ease_out(seg(p, .1, .55)); spike = ease_out(seg(p, .42, .62))
    for i, h in enumerate(hs):
        hh = h * grow + (230 * spike if i == 6 else 0)
        d.rectangle([130 + i * 76, base - hh, 130 + i * 76 + 54, base], fill=GREEN if i == 6 and spike > .3 else GRAY, outline=INK, width=3)
    tx(d, (540, 1285), "time gap ->", 40, GRAY, "ink")
    if locked:
        k = back(seg(p, .6, .72))
        box_label(d, 540, 1385, 720, 100, SONGS[0], 60, GREEN, YEL, 803, k)
        if k > .9: check_s(d, 840, 1380, 30, GREEN, 14, seg(p, .72, .82))

def v_noise(img, d, t, dur):
    p = t / dur
    title(d, "Shor? No tension", RED)
    n = ease_io(seg(p, .08, .45))
    box = SBOX
    panel(img, d, box, 1.0, 0.0)
    w, h = box[2] - box[0], box[3] - box[1]
    if n > 0:
        cur = img.crop(box)
        img.paste(Image.blend(cur, spec(1.0).resize((w, h)), n), box[:2])
        d = ImageDraw.Draw(img)
    r = random.Random(int(t * 8))
    for _ in range(int(140 * n)):
        x, y = r.uniform(box[0] + 8, box[2] - 8), r.uniform(box[1] + 8, box[3] - 8)
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=GRAY)
    if p > .45:
        constellation(d, box, seg(p, .62, .85), seg(p, .45, .65), GREEN, 28, t, 5)
    tx(d, (540, 1270), "shor level: %d%%" % int(80 * n), 56, GRAY, "mono")
    if p > .66: box_label(d, 540, 1390, 700, 110, "taare abhi bhi zinda!", 56, GREEN, WHITE, 810, back(seg(p, .66, .8)))

def v_payoff(img, d, t, dur):
    p = t / dur
    title(d, "Poora funda", INK, 80)
    for i, (lab, x, c) in enumerate([("tasveer", 230, BLUE), ("taare", 540, RED), ("time", 850, GREEN)]):
        box_label(d, x, 500, 240, 150, lab, 52, c, WHITE, 820 + i, back(seg(p, .02 + i * .16, .16 + i * .16)))
    if p > .2: tx(d, (385, 500), "+", 64, GRAY)
    if p > .36: tx(d, (695, 500), "+", 64, GRAY)
    box = (190, 690, 890, 1130)
    rect_s(d, 130, 640, 950, 1180, INK, 8, 1, WHITE, 830, 2)
    constellation(d, box, seg(p, .3, .65), seg(p, .15, .45), BLUE, 24, t)
    if p > .65:
        k = back(seg(p, .65, .78))
        box_label(d, 540, 1270, 780, 130, SONGS[0], 76, INK, YEL, 831, k)
        tx(d, (540, 1375), "(match found)", int(46 * k), GREEN, "ink")
        confetti(d, t - .65 * dur)

def v_end(img, d, t, dur):
    p = t / dur
    tx(d, (540, 300), "Kal ka topic", 84, GRAY, "ink")
    rect_s(d, 400, 430, 680, 1050, INK, 9, 1, (70, 70, 74), 840, 1.5)
    stroke(d, [(540, 1050), (540, 1170)], INK, 26, 1, 1, 841)
    on = int(t * 1.4) % 3
    for i, c in enumerate([RED, (255, 190, 40), GREEN]):
        y = 540 + i * 200
        if on == i:
            for r in (112, 135): d.ellipse([540 - r, y - r, 540 + r, y + r], outline=c, width=5)
        d.ellipse([450, y - 90, 630, y + 90], fill=c if on == i else (120, 118, 112), outline=INK, width=6)
    for i, x in enumerate([210, 870]):
        tx(d, (x, 740 + 16 * math.sin(t * 4 + i * 2)), "?", 190, BLUE if i else RED, "mono")
    tx(d, (540, 1225), "signal ko kaise pata", 56, INK)
    tx(d, (540, 1300), "kab GREEN karna hai?", 56, GREEN)
    bs = 1 + .06 * math.sin(t * 8); w2, h2 = 320 * bs, 100 * bs
    d.rounded_rectangle([540 - w2 / 2, 1420 - h2 / 2, 540 + w2 / 2, 1420 + h2 / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1420), "follow", int(62 * bs), WHITE)

VIS = {"hook": v_hook, "question": v_question, "record": v_record, "spectro": v_spectro, "stars": v_stars,
       "pairs": v_pairs, "index": v_index, "beep": v_beep, "noise": v_noise, "payoff": v_payoff, "end": v_end}
