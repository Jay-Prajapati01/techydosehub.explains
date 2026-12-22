"""Day 31 visuals: why video goes blurry, then sharp (adaptive streaming).
New technique: a live playback simulation. A wavy network-speed line decides which quality each
chunk gets, and the picture on screen is really downscaled to match that choice."""
import math
from PIL import Image, ImageDraw
from engine import *

WHITE = (255, 255, 255)
NIGHT = (30, 34, 56)
ORANGE = (240, 150, 40)
QCOL = (RED, ORANGE, GREEN)
QNAME = ("low", "medium", "HD")
QBLOCK = (30, 12, 1)
PW, PH = 720, 420


def title(d, s, size=76, col=INK, y=375):
    while F(size).getlength(s) > 800: size -= 3
    tx(d, (540, y), s, size, col)


def pill(d, cx, cy, s, size=44, col=INK, fill=WHITE, seed=33, k=1.0):
    if k <= .05: return
    while F(size).getlength(s) > 780: size -= 2
    size = int(size * k)
    w = F(size).getlength(s) / 2 + 28
    rect_s(d, cx - w, cy - size * .85, cx + w, cy + size * .85, INK, 5, 1, fill, seed, 1.5)
    tx(d, (cx, cy), s, size, col)


def picture(t):
    """An original doodle clip: a cyclist riding past hills."""
    im = Image.new("RGB", (PW, PH), (150, 210, 250)); d = ImageDraw.Draw(im)
    d.ellipse([580, 40, 670, 130], fill=YEL, outline=INK, width=5)
    for i in range(-1, 4):
        x = i * 300 - (t * 60) % 300
        d.polygon([(x, 330), (x + 160, 130), (x + 340, 330)], fill=(60, 170, 100), outline=INK)
    d.rectangle([0, 320, PW, PH], fill=(120, 120, 130))
    for i in range(6):
        x = i * 160 - (t * 260) % 160
        d.rectangle([x, 372, x + 80, 384], fill=WHITE)
    bx, by = 330, 320
    for wx in (bx - 75, bx + 75):
        d.ellipse([wx - 48, by - 48, wx + 48, by + 48], outline=INK, width=9)
        for a in (0, 2.09, 4.19):
            d.line([wx, by, wx + 44 * math.cos(t * 9 + a), by + 44 * math.sin(t * 9 + a)], fill=INK, width=3)
    d.line([(bx - 75, by), (bx - 10, by - 65), (bx + 55, by - 65), (bx, by), (bx - 75, by)], fill=RED, width=10, joint="curve")
    d.line([(bx + 75, by), (bx + 50, by - 85)], fill=RED, width=10)
    d.line([(bx - 10, by - 80), (bx + 15, by - 160), (bx + 55, by - 90)], fill=(60, 60, 200), width=18, joint="curve")
    d.ellipse([bx - 5, by - 225, bx + 55, by - 165], fill=(245, 190, 140), outline=INK, width=5)
    return im


def blur(im, block):
    if block <= 1: return im
    w, h = im.size
    return im.resize((max(1, int(w / block)), max(1, int(h / block))), Image.BILINEAR).resize((w, h), Image.NEAREST)


def screen(img, cx, cy, w, src, border=INK):
    h = int(w * src.height / src.width); x, y = int(cx - w / 2), int(cy - h / 2)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x - 16, y - 16, x + w + 16, y + h + 16], radius=18, fill=INK)
    d.rectangle([x - 7, y - 7, x + w + 7, y + h + 7], outline=border, width=7)
    img.paste(src.resize((w, h), Image.BILINEAR), (x, y))
    return ImageDraw.Draw(img)


def chunk(d, cx, cy, w, h, q, label, seed=70):
    rect_s(d, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, INK, 6, 1, QCOL[q], seed, 1.2)
    size = int(min(h * .45, w * .34))
    while F(size, "mono").getlength(label) > w - 12: size -= 2
    tx(d, (cx, cy), label, size, WHITE, "mono")


def net(u):
    """Network speed 0..1 over a 0..1 timeline: fast, then a dip, then fast."""
    return clamp(.82 - .66 * math.exp(-((u - .52) / .17) ** 2) + .04 * math.sin(u * 34))


def pick(v): return 2 if v > .62 else 1 if v > .34 else 0


def graph(d, x0, y0, x1, y1, k):
    d.rectangle([x0, y0, x1, y1], fill=WHITE, outline=INK, width=6)
    pts = [(x0 + (x1 - x0) * i / 80, y1 - 14 - (y1 - y0 - 28) * net(i / 80)) for i in range(int(80 * clamp(k)) + 1)]
    tx(d, (x0 + 105, y1 - 30), "net speed", 30, GRAY, "ink")
    if len(pts) > 1:
        d.line(pts, fill=BLUE, width=10, joint="curve")
        x, y = pts[-1]
        d.ellipse([x - 17, y - 17, x + 17, y + 17], fill=YEL, outline=INK, width=5)


def spinner(d, cx, cy, t):
    for j in range(8):
        a = t * 7 + j * .785; r = 5 + j
        x, y = cx + 55 * math.cos(a), cy + 55 * math.sin(a)
        d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE, outline=INK, width=2)


# ------------------------------------------------------------------ scenes
def v_hook(img, d, t, dur):
    p = t / dur
    k = ease_io(seg(p, .42, .6))
    title(d, "Ekdum SAAF!" if p > .55 else "Itna dhundhla?", 84, GREEN if p > .55 else RED)
    src = picture(t)
    comp = blur(src, 26).copy()
    sharp_x = int(PW * k)
    if sharp_x > 0: comp.paste(src.crop((0, 0, sharp_x, PH)), (0, 0))
    d = screen(img, 540, 840, 820, comp)
    if 0 < k < 1:
        x = 130 + 820 * k
        d.line([x, 590, x, 1090], fill=YEL, width=14)
    if p < .42: spinner(d, 540, 840, t)
    pill(d, 540, 1250, "quality: HD" if p > .55 else "quality: low", 56, WHITE, GREEN if p > .55 else RED, 71)
    pill(d, 540, 1370, "video wahi, aapne kuch nahi dabaya", 42, INK, YEL, 72, back(seg(p, .65, .78)))


def v_question(img, d, t, dur):
    p = t / dur
    title(d, "Kisne badla?", 90)
    sharp = int(t * 1.6) % 2
    d = screen(img, 540, 700, 620, blur(picture(t), 1 if sharp else 26), GREEN if sharp else RED)
    for i, (cx, lab) in enumerate(((240, "uploader?"), (540, "internet?"), (840, "player?"))):
        on = int(t * 4) % 3 == i
        k = back(seg(p, .08 + i * .12, .22 + i * .12))
        if k > .05:
            cy = 1110 - (25 if on else 0)
            ell_s(d, cx, cy, 110 * k, 110 * k, INK, 8, 1, YEL if on else WHITE, 73 + i)
            tx(d, (cx, cy), "?", int(120 * k), RED)
            tx(d, (cx, 1260), lab, 40, INK)
    pill(d, 540, 1370, "andar ek chhupa faisla chal raha hai", 40, BLUE, WHITE, 76, back(seg(p, .55, .68)))


def v_cut(img, d, t, dur):
    p = t / dur
    title(d, "Video = chhote tukde", 78)
    gap = 26 * ease_out(seg(p, .5, .64))
    cut = seg(p, .08, .5) * 5
    tx(d, (540, 520), "ek poora video", 52, BLUE, "ink")
    strip = Image.new("RGB", (840, 260))
    for i in range(6):
        strip.paste(picture(i * .9).resize((446, 260)).crop((135, 0, 275, 260)), (i * 140, 0))
    for i in range(6):
        x = 120 + i * 140 + (i - 2.5) * gap * .5
        y = 640 + (gap * 2.2 if i % 2 else -gap * .3)
        piece = strip.crop((i * 140, 0, i * 140 + 140, 260))
        img.paste(piece, (int(x), int(y)))
        d = ImageDraw.Draw(img)
        d.rectangle([x, y, x + 140, y + 260], outline=INK, width=6)
        if i < cut and i < 5 and gap < 6:
            d.line([x + 140, 610, x + 140, 930], fill=RED, width=7)
        if gap > 12:
            pill(d, x + 70, y + 320, str(i + 1), 44, INK, YEL, 77 + i)
    if p < .52:  # scissors walk along the strip
        x = 260 + 140 * min(4, max(0, cut))
        o = 26 + 24 * abs(math.sin(t * 14))
        for s in (-1, 1):
            d.line([(x + s * o, 1080), (x - s * o * .7, 910)], fill=INK, width=12)
            d.ellipse([x + s * o - 34, 1070, x + s * o + 34, 1138], outline=RED, width=13)
        d.ellipse([x - 9, 968, x + 9, 986], fill=YEL, outline=INK, width=3)
    pill(d, 540, 1300, "har tukda bas kuch second ka", 50, RED, WHITE, 83, back(seg(p, .66, .78)))


def v_shelf(img, d, t, dur):
    p = t / dur
    title(d, "Har tukde ke kai roop", 78)
    for row, q in enumerate((2, 1, 0)):
        y = 560 + row * 270
        k = back(seg(p, .06 + row * .17, .22 + row * .17))
        tx(d, (200, y - 10), QNAME[q], 50, QCOL[q])
        tx(d, (200, y + 55), ("bhaari", "beech", "halka")[row], 38, GRAY, "ink")
        stroke(d, [(330, y + 92), (950, y + 92)], INK, 10, 1, 1.5, 84 + row)
        if k > .05:
            src = blur(picture(1.0), QBLOCK[q] * 1.4 if q < 2 else 1)
            for i in range(3):
                d = screen(img, 430 + i * 200, y + 10, max(20, int(160 * k)), src, QCOL[q])
                tx(d, (430 + i * 200, y - 78), "#%d" % (i + 1), 32, INK, "mono")
    pill(d, 540, 1370, "pehle se ready, server par", 46, INK, YEL, 88, back(seg(p, .65, .78)))


def v_speed(img, d, t, dur):
    p = t / dur
    title(d, "Speed naapte raho!", 80)
    u = seg(p, .06, .85)
    v = net(u)
    cx, cy = 540, 800
    for i in range(3):
        d.arc([cx - 300, cy - 300, cx + 300, cy + 300], 180 + i * 60, 240 + i * 60, fill=QCOL[i], width=60)
    d.arc([cx - 332, cy - 332, cx + 332, cy + 332], 180, 360, fill=INK, width=8)
    a = math.pi * (1 + v) + .03 * math.sin(t * 25)
    stroke(d, [(cx, cy), (cx + 255 * math.cos(a), cy + 255 * math.sin(a))], INK, 18, 1, 1, 89)
    d.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill=YEL, outline=INK, width=6)
    pill(d, 540, 900, "%d Mbps" % int(.5 + v * 20), 68, INK, WHITE, 90)
    graph(d, 180, 1010, 900, 1270, u)
    pill(d, 540, 1365, "net kabhi ek jaisa nahi", 46, BLUE, WHITE, 91, back(seg(p, .55, .68)))


def v_pick(img, d, t, dur):
    p = t / dur
    u = seg(p, .02, .92)
    q = pick(net(u))
    title(d, ("Dheema: HALKA", "Theek: MEDIUM", "Tez: BHAARI")[q], 80, QCOL[q])
    d = screen(img, 540, 650, 600, blur(picture(t), QBLOCK[q]), QCOL[q])
    graph(d, 120, 870, 960, 1080, u)
    n = 8
    for i in range(n):
        if u >= i / n:
            qi = pick(net((i + .5) / n)); h = (80, 130, 185)[qi]
            chunk(d, 172 + i * 105, 1310 - h / 2, 92, h, qi, ("L", "M", "HD")[qi], 92 + i)
    pill(d, 540, 1375, "har tukde par naya faisla", 40, INK, YEL, 101)


def v_buffer(img, d, t, dur):
    p = t / dur
    title(d, "Aage ka stock: BUFFER", 74)
    d = screen(img, 540, 650, 600, picture(t))
    tx(d, (560, 900), "server se aate tukde", 46, BLUE, "ink")
    have = 1 + 5 * seg(p, .08, .72)
    for i in range(int(have)):
        chunk(d, 200 + i * 136, 1120, 118, 130, 2, "#%d" % (i + 3), 102 + i)
    if int(have) < 6:
        f = have - int(have)
        e = ease_out(f)
        chunk(d, 940 + (200 + int(have) * 136 - 940) * e, 960 + 160 * e, 100, 100, 2, "#%d" % (int(have) + 3), 110)
    d.line([130, 1220, 950, 1220], fill=INK, width=8)
    d.line([130, 1248, 130 + 820 * have / 6, 1248], fill=GREEN, width=22)
    arrow_s(d, 200, 1040, 200, 915, RED, 10, 1, 111)
    tx(d, (320, 975), "agla play", 40, RED, "ink")
    pill(d, 540, 1355, "jama tukde: %d" % int(have), 50, INK, YEL, 112)


def v_why(img, d, t, dur):
    p = t / dur
    title(d, "Rukne se dhundhla better!", 66)
    for i, cy in enumerate((630, 1100)):
        col = RED if i == 0 else GREEN
        src = picture(.8) if i == 0 else blur(picture(t), 14)
        d = screen(img, 520, cy, 500, src, col)
        if i == 0: spinner(d, 520, cy, t)
        k = seg(p, .2 + i * .3, .34 + i * .3)
        if i == 0: cross_s(d, 870, cy, 55, RED, 18, k, 113)
        else: check_s(d, 870, cy, 60, GREEN, 20, k)
        pill(d, 540, cy + 210, "sirf HD: atak gaya" if i == 0 else "adaptive: chalta raha", 40, WHITE, col, 114 + i)


def v_payoff(img, d, t, dur):
    p = t / dur
    title(d, "Adaptive streaming", 80, BLUE)
    for i, (s, col) in enumerate((("chhote tukde", BLUE), ("+ kai quality", ORANGE), ("+ smart chunaav", GREEN))):
        pill(d, 540, 500 + i * 120, s, 58, WHITE, col, 116 + i, back(seg(p, .05 + i * .15, .18 + i * .15)))
    if p > .5:
        k = back(seg(p, .5, .64))
        d = screen(img, 540, 1060, max(40, int(540 * k)), picture(t))
    if p > .66:
        pill(d, 540, 1365, "= video bina ruke!", 54, INK, YEL, 119, back(seg(p, .66, .8)))
        confetti(d, t - .66 * dur)


def v_end(img, d, t, dur):
    tx(d, (540, 375), "Kal ka topic", 76, GRAY, "ink")
    title(d, "Incognito mode", 92, INK, 495)
    d.rounded_rectangle([160, 590, 920, 1100], radius=30, fill=NIGHT, outline=INK, width=9)
    d.rounded_rectangle([200, 625, 880, 695], radius=30, fill=(80, 84, 110))
    tx(d, (540, 660), "secret search...", 36, WHITE, "ink")
    # hat and glasses
    d.polygon([(420, 820), (450, 730), (630, 730), (660, 820)], fill=(120, 110, 140), outline=WHITE)
    d.ellipse([330, 800, 750, 860], fill=(120, 110, 140), outline=WHITE, width=6)
    for x in (470, 610):
        d.ellipse([x - 55, 890, x + 55, 990], outline=WHITE, width=10)
        e = x + 18 * math.sin(t * 3)
        d.ellipse([e - 12, 928, e + 12, 952], fill=WHITE)
    d.line([525, 935, 555, 935], fill=WHITE, width=9)
    tx(d, (540, 1045), "kaun dekh sakta hai?", 40, YEL)
    tx(d, (540, 1180), "sach mein kya chhupta hai?", 48, INK)
    bs = 1 + .06 * math.sin(t * 8)
    d.rounded_rectangle([540 - 160 * bs, 1320 - 50 * bs, 540 + 160 * bs, 1320 + 50 * bs], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1320), "follow", int(62 * bs), WHITE)


VIS = {"hook": v_hook, "question": v_question, "cut": v_cut, "shelf": v_shelf, "speed": v_speed,
       "pick": v_pick, "buffer": v_buffer, "why": v_why, "payoff": v_payoff, "end": v_end}
