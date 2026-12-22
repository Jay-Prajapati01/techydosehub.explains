"""Day 27 visuals: how night mode sees in the dark.
New technique: live frame stacking. Sixteen really noisy dark copies of one doodle photo
are actually averaged on screen, so the grain visibly drops as the counter climbs."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from engine import *

WHITE = (255, 255, 255)
NIGHT = (24, 30, 58)
PW, PH = 700, 620
N = 16


def title(d, s, size=76, col=INK, y=375):
    while F(size).getlength(s) > 820: size -= 3
    tx(d, (540, y), s, size, col)


def pill(d, cx, cy, s, size=44, col=INK, fill=WHITE, seed=33, k=1.0):
    if k <= .05: return
    size = int(size * k)
    w = F(size).getlength(s) / 2 + 28
    rect_s(d, cx - w, cy - size * .85, cx + w, cy + size * .85, INK, 5, 1, fill, seed, 1.5)
    tx(d, (cx, cy), s, size, col)


def _scene():
    im = Image.new("RGB", (PW, PH), (70, 100, 180)); d = ImageDraw.Draw(im)
    d.ellipse([520, 50, 620, 150], fill=(255, 240, 170), outline=INK, width=5)
    for x, y in ((70, 60), (180, 130), (330, 50), (430, 160), (660, 210)):
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=WHITE)
    d.rectangle([0, 460, PW, PH], fill=(80, 170, 90))
    d.polygon([(70, 270), (230, 130), (390, 270)], fill=(225, 80, 70), outline=INK)
    d.rectangle([100, 270, 360, 500], fill=(245, 200, 130), outline=INK, width=7)
    for x in (130, 260):
        d.rectangle([x, 305, x + 70, 375], fill=YEL, outline=INK, width=5)
        d.line([x + 35, 305, x + 35, 375], fill=INK, width=4)
    d.rectangle([195, 395, 265, 500], fill=(150, 90, 60), outline=INK, width=5)
    d.rectangle([545, 340, 580, 490], fill=(150, 100, 65), outline=INK, width=5)
    for cx, cy, r in ((562, 260, 90), (505, 320, 62), (625, 325, 62)):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(60, 180, 100), outline=INK, width=5)
    # cat
    d.ellipse([405, 470, 495, 560], fill=(245, 150, 60), outline=INK, width=6)
    d.ellipse([420, 420, 480, 485], fill=(245, 150, 60), outline=INK, width=6)
    d.polygon([(425, 440), (428, 400), (450, 425)], fill=(245, 150, 60), outline=INK)
    d.polygon([(450, 425), (472, 400), (476, 440)], fill=(245, 150, 60), outline=INK)
    for x in (438, 464): d.ellipse([x - 6, 445, x + 6, 459], fill=(80, 230, 120), outline=INK)
    d.text((230, 560), "GHAR", font=F(44), fill=WHITE, anchor="mm")
    return im


TRUTH = _scene()
_t = np.asarray(TRUTH, dtype=np.float32)
_rng = np.random.default_rng(11)
# dim exposure plus random noise, different in every frame
RAW = [_t * .15 + _rng.normal(0, 10, (PH // 2, PW // 2, 3)).astype(np.float32).repeat(2, 0).repeat(2, 1) for _ in range(N)]
CUM = list(np.cumsum(np.stack(RAW), axis=0))


def stacked(n, gain=5.6):
    n = max(1, min(N, int(n)))
    return Image.fromarray(np.clip(CUM[n - 1] / n * gain, 0, 255).astype(np.uint8))


def one(i, gain=5.6):
    return Image.fromarray(np.clip(RAW[i % N] * gain, 0, 255).astype(np.uint8))


FRAMES = [one(i, 4.2) for i in range(N)]


def photo(img, src, cx, cy, w, border=INK):
    h = int(w * src.height / src.width); x, y = int(cx - w / 2), int(cy - h / 2)
    d = ImageDraw.Draw(img)
    d.rectangle([x - 12, y - 12, x + w + 12, y + h + 12], fill=WHITE, outline=border, width=6)
    img.paste(src.resize((w, h), Image.BILINEAR), (x, y))
    return x, y


# ------------------------------------------------------------------ scenes
def v_hook(img, d, t, dur):
    p = t / dur
    d.rounded_rectangle([130, 450, 950, 1280], radius=60, fill=(8, 8, 10), outline=INK, width=10)
    k = seg(p, .25, .92)
    if k <= 0:
        cur = Image.new("RGB", (PW, PH), (0, 0, 0))
    else:
        cur = stacked(1 + 15 * k, .6 + 5.0 * k)
    img.paste(cur.resize((760, 673)), (160, 528))
    d = ImageDraw.Draw(img)
    title(d, "Screen kaali hai?" if p < .65 else "Ab dekho!", 88, INK if p < .65 else RED)
    if p < .3:
        tx(d, (540, 865), "kuch dikha?", 66, (110, 110, 118), "ink")
    d.rounded_rectangle([250, 1340, 830, 1372], radius=14, fill=WHITE, outline=INK, width=4)
    d.rounded_rectangle([254, 1344, 254 + max(20, 572 * k), 1368], radius=11, fill=YEL)


def v_question(img, d, t, dur):
    p = t / dur
    title(d, "Phone ne kaise dekha?", 74)
    for i, (cx, lab) in enumerate(((310, "aankh"), (770, "phone"))):
        pill(d, cx, 520, lab, 56, WHITE, INK if i == 0 else BLUE, 80 + i)
        if i == 0:
            d.rectangle([cx - 200, 600, cx + 200, 954], fill=(6, 6, 9), outline=INK, width=7)
            for ex in (cx - 65, cx + 65):
                ey = 770
                d.ellipse([ex - 42, ey - 24, ex + 42, ey + 24], fill=WHITE)
                X = ex + 14 * math.sin(t * 3)
                d.ellipse([X - 13, ey - 13, X + 13, ey + 13], fill=INK)
        else:
            photo(img, stacked(16), cx, 777, 400)
            d = ImageDraw.Draw(img)
    k = back(seg(p, .2, .34))
    if k > .05:
        tx(d, (310, 1060), "kuch nahi", int(56 * k), RED)
        cross_s(d, 310, 1180, 55, RED, 16, seg(p, .2, .4), 82)
    if p > .45:
        tx(d, (770, 1060), "sab dikha!", 56, GREEN)
        check_s(d, 770, 1180, 60, GREEN, 18, seg(p, .45, .62))
    pill(d, 540, 1340, "raaz kya hai?", 56, INK, YEL, 83, back(seg(p, .65, .78)))


def v_noise(img, d, t, dur):
    p = t / dur
    title(d, "Roshni kam = daane", 76)
    tx(d, (540, 485), "thode se light dots sensor par", 48, BLUE, "ink")
    for x in range(250, 831, 58):
        for y in range(700, 817, 58):
            d.rectangle([x - 27, y - 27, x + 27, y + 27], outline=INK, width=3, fill=(60, 64, 80))
    r = random.Random(int(t * 5))
    for _ in range(7):
        x, y = 250 + 58 * r.randrange(11), 700 + 58 * r.randrange(3)
        d.rectangle([x - 27, y - 27, x + 27, y + 27], fill=(255, 225, 110), outline=INK, width=3)
    for i in range(6):
        u = (t * 1.1 + i / 6) % 1
        x = 260 + (i * 211) % 560; y = 540 + 130 * u
        d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=YEL, outline=INK, width=4)
        d.line([x, y - 45, x, y - 18], fill=(255, 190, 40), width=6)
    x, y = photo(img, one(int(t * 8)), 540, 1100, 500)
    d = ImageDraw.Draw(img)
    pill(d, 540, 1360, "daane = noise", 56, WHITE, RED, 84, back(seg(p, .5, .64)))


def v_burst(img, d, t, dur):
    p = t / dur
    title(d, "Ek nahi, KAI photo!", 80)
    n = int(1 + 15 * seg(p, .08, .75))
    for i in range(n):
        born = .08 + .67 * i / 15
        k = ease_out(seg(p, born, born + .1))
        tx_, ty = 250 + (i % 4) * 193, 560 + (i // 4) * 165
        cx, cy = 540 + (tx_ - 540) * k, 1270 + (ty - 1270) * k
        photo(img, FRAMES[i], cx, cy, 165)
    d = ImageDraw.Draw(img)
    rect_s(d, 380, 1200, 700, 1350, INK, 8, 1, (70, 76, 95), 85)
    flash = (p < .76 and int(t * 9) % 2 == 0)
    d.ellipse([485, 1220, 595, 1330], fill=WHITE if flash else (30, 30, 40), outline=WHITE, width=7)
    tx(d, (840, 1280), "x%d" % n, 80, RED, "mono")
    tx(d, (240, 1280), "click!", 60, BLUE, "ink")


def v_align(img, d, t, dur):
    p = t / dur
    title(d, "Pehle seedha milao", 78)
    k = ease_io(seg(p, .3, .72))
    off = ((-105, -80, 9), (95, -40, -8), (-60, 85, -6), (80, 100, 7))
    base = stacked(4, 5.0).resize((480, 425)).convert("RGBA")
    for i, (dx, dy, a) in enumerate(off):
        lay = FRAMES[i].resize((480, 425)).convert("RGBA")
        ld = ImageDraw.Draw(lay)
        ld.rectangle([0, 0, 479, 424], outline=(RED, BLUE, GREEN, YEL)[i] + (255,), width=10)
        lay.putalpha(255 if i == 0 else int(120 + 20 * (1 - k)))
        w = 1 + .06 * math.sin(t * 9 + i) * (1 - k)
        paste_rot(img, lay, (540 + dx * (1 - k) * w, 850 + dy * (1 - k) * w), a * (1 - k))
    d = ImageDraw.Draw(img)
    for i, (dx, dy, a) in enumerate(off):  # the same corner point tracked in every frame
        x, y = 540 - 100 + dx * (1 - k), 850 - 100 + dy * (1 - k)
        col = (RED, BLUE, GREEN, YEL)[i]
        d.ellipse([x - 20, y - 20, x + 20, y + 20], outline=col, width=7)
        d.line([x - 34, y, x + 34, y], fill=col, width=4); d.line([x, y - 34, x, y + 34], fill=col, width=4)
    if k < .98:
        pill(d, 540, 1270, "haath hila = photo khiski", 48, WHITE, RED, 86)
    else:
        pill(d, 540, 1270, "sab ek jagah!", 56, WHITE, GREEN, 87)
        check_s(d, 540, 1375, 40, GREEN, 14)


def v_stack(img, d, t, dur):
    p = t / dur
    title(d, "Average = daane gayab", 74)
    n = int(1 + 15 * ease_io(seg(p, .1, .78)))
    for j in range(min(6, N - n), 0, -1):  # frames still waiting in the pile
        photo(img, FRAMES[(n + j) % N], 540 + j * 24, 800 - j * 24, 580)
    photo(img, stacked(n), 540, 800, 580, GREEN if n == N else INK)
    d = ImageDraw.Draw(img)
    if n < N:
        u = (t * 4) % 1
        arrow_s(d, 950, 500 + 80 * u, 870, 560 + 80 * u, RED, 9, 1, 88)
    pill(d, 540, 1150, "frames jode: %d" % n, 54, INK, YEL, 89)
    tx(d, (240, 1260), "noise", 44, RED)
    level = 1 / math.sqrt(n)
    d.rounded_rectangle([350, 1242, 890, 1280], radius=16, fill=WHITE, outline=INK, width=4)
    d.rounded_rectangle([354, 1246, 354 + 532 * level, 1276], radius=13, fill=RED)
    pill(d, 540, 1360, "daane random, ghar wahi!", 42, BLUE, WHITE, 90, back(seg(p, .55, .68)))


def v_bright(img, d, t, dur):
    p = t / dur
    title(d, "Ab brightness UP!", 82)
    k = ease_io(seg(p, .15, .7)); gain = 1.3 + 4.6 * k
    photo(img, stacked(16, gain), 540, 830, 660)
    d = ImageDraw.Draw(img)
    y = 1220
    d.rounded_rectangle([220, y - 14, 860, y + 14], radius=12, fill=WHITE, outline=INK, width=4)
    d.rounded_rectangle([224, y - 10, 224 + 632 * max(.03, k), y + 10], radius=9, fill=(255, 190, 40))
    hx = 224 + 632 * k
    d.ellipse([hx - 36, y - 36, hx + 36, y + 36], fill=YEL, outline=INK, width=6)
    for cx, r in ((160, 22), (930, 38)):
        d.ellipse([cx - r, y - r, cx + r, y + r], fill=YEL, outline=INK, width=4)
    pill(d, 540, 1345, "ghar, ped, billi... sab wapas!", 44, INK, YEL, 91, back(seg(p, .6, .74)))


def v_hold(img, d, t, dur):
    p = t / dur
    title(d, "Phone sthir pakdo!", 80, RED)
    base = np.asarray(TRUTH, dtype=np.float32)
    if "blur" not in _cache:
        _cache["blur"] = Image.fromarray((sum(np.roll(base, (s * 6, s * 14), (0, 1)) for s in range(-4, 5)) / 9).astype(np.uint8))
    for i, (cx, src, lab, col) in enumerate(((300, _cache["blur"], "hilta haath", RED), (780, stacked(16), "sthir haath", GREEN))):
        shake = 16 * math.sin(t * 31) if i == 0 else 0
        rect_s(d, cx - 190 + shake, 500, cx + 190 + shake, 1100, INK, 10, 1, (50, 54, 70), 92 + i)
        img.paste(src.resize((340, 301)), (int(cx - 170 + shake), 650))
        d = ImageDraw.Draw(img)
        d.ellipse([cx - 40 + shake, 1010, cx + 40 + shake, 1080], outline=WHITE, width=7)
        k = seg(p, .25 + i * .2, .45 + i * .2)
        if i == 0: cross_s(d, cx, 1180, 45, RED, 16, k, 94)
        else: check_s(d, cx, 1180, 55, GREEN, 18, k)
        pill(d, cx, 555, lab, 36, WHITE, col, 96 + i)
    pill(d, 540, 1340, "table ya tripod = best", 48, INK, YEL, 98, back(seg(p, .65, .8)))


_cache = {}


def v_payoff(img, d, t, dur):
    p = t / dur
    title(d, "Night mode ka raaz", 80)
    for i, (s, col) in enumerate((("1. kai photos", BLUE), ("2. seedha milao", GREEN), ("3. average + bright", RED))):
        pill(d, 540, 500 + i * 125, s, 56, WHITE, col, 100 + i, back(seg(p, .05 + i * .16, .18 + i * .16)))
    if p > .52:
        k = back(seg(p, .52, .66))
        photo(img, stacked(16), 540, 1100, max(60, int(470 * k)))
        d = ImageDraw.Draw(img)
    if p > .7:
        pill(d, 540, 1370, "andhera haar gaya!", 52, INK, YEL, 104, back(seg(p, .7, .82)))
        confetti(d, t - .7 * dur)


def v_end(img, d, t, dur):
    p = t / dur
    tx(d, (540, 375), "Kal ka topic", 80, GRAY, "ink")
    title(d, "VIDEO CALL", 100, BLUE, 500)
    which = int(t * 1.4) % 3
    rect_s(d, 190, 600, 890, 1090, INK, 9, 1, ((150, 215, 250), (225, 205, 180), NIGHT)[which], 105)
    if which == 0:  # beach
        d.rectangle([200, 920, 880, 1080], fill=(245, 215, 140))
        d.ellipse([720, 650, 830, 760], fill=YEL, outline=INK, width=5)
        d.line([300, 940, 330, 740], fill=(130, 90, 60), width=18)
        for a in (-160, -110, -60, -20):
            d.line([330, 740, 330 + 110 * math.cos(math.radians(a)), 740 + 80 * math.sin(math.radians(a)) + 20], fill=GREEN, width=16)
    elif which == 1:  # office
        for y in (700, 830):
            d.line([220, y, 470, y], fill=INK, width=8)
            for x in range(240, 440, 40):
                d.rectangle([x, y - 80, x + 28, y - 4], fill=(BLUE, RED, GREEN)[x % 3], outline=INK, width=3)
        rect_s(d, 660, 670, 840, 840, INK, 7, 1, (150, 215, 250), 106)
    else:  # space
        for k in range(30):
            r = random.Random(k); x, y = r.randint(210, 870), r.randint(620, 1070)
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=WHITE)
        d.ellipse([680, 670, 820, 810], fill=(240, 150, 40))
        d.arc([640, 710, 860, 780], 0, 360, fill=YEL, width=8)
    d.rounded_rectangle([420, 920, 660, 1086], radius=80, fill=RED, outline=INK, width=7)
    ell_s(d, 540, 840, 80, 95, INK, 7, 1, (240, 192, 150), 107)
    for x in (512, 568): d.ellipse([x - 8, 822, x + 8, 838], fill=INK)
    d.arc([510, 845, 570, 885], 20, 160, fill=INK, width=6)
    tx(d, (540, 1175), "background kaise badalta hai?", 46, INK)
    bs = 1 + .06 * math.sin(t * 8); w2, h2 = 320 * bs, 100 * bs
    d.rounded_rectangle([540 - w2 / 2, 1320 - h2 / 2, 540 + w2 / 2, 1320 + h2 / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1320), "follow", int(62 * bs), WHITE)


VIS = {"hook": v_hook, "question": v_question, "noise": v_noise, "burst": v_burst, "align": v_align,
       "stack": v_stack, "bright": v_bright, "hold": v_hold, "payoff": v_payoff, "end": v_end}
