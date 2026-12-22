"""Day 26 visuals: how portrait mode blurs the background.
New technique: exploded depth layers. One doodle photo is split into three slanted 3D
planes (far, middle, near) that fly apart, blur by distance, then snap back together."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import *

WHITE = (255, 255, 255)
SKIN, HAIR, SHIRT = (240, 192, 150), (55, 35, 30), (235, 95, 110)
PW, PH = 760, 840


def title(d, s, size=76, col=INK, y=375):
    while F(size).getlength(s) > 820: size -= 3
    tx(d, (540, y), s, size, col)


def pill(d, cx, cy, s, size=44, col=INK, fill=WHITE, seed=33, k=1.0):
    if k <= .05: return
    size = int(size * k)
    w = F(size).getlength(s) / 2 + 28
    rect_s(d, cx - w, cy - size * .85, cx + w, cy + size * .85, INK, 5, 1, fill, seed, 1.5)
    tx(d, (cx, cy), s, size, col)


# ------------------------------------------------------------------ the doodle photo
def _far():
    im = Image.new("RGBA", (PW, PH), (170, 215, 250, 255)); d = ImageDraw.Draw(im)
    d.ellipse([560, 60, 670, 170], fill=(255, 215, 70), outline=INK, width=6)
    d.polygon([(-40, 520), (180, 210), (400, 520)], fill=(140, 150, 185), outline=INK)
    d.polygon([(260, 520), (540, 250), (820, 520)], fill=(115, 130, 170), outline=INK)
    for pts in ([(-40, 520), (180, 210), (400, 520)], [(260, 520), (540, 250), (820, 520)]):
        d.line(pts, fill=INK, width=8)
    d.rectangle([0, 520, PW, PH], fill=(140, 200, 120))
    d.line([0, 520, PW, 520], fill=INK, width=7)
    r = random.Random(4)
    for i in range(14):  # string of lights
        x = 20 + i * 56; y = 90 + 45 * math.sin(i * .7)
        d.line([x - 56, 90 + 45 * math.sin((i - 1) * .7), x, y], fill=INK, width=4)
        d.ellipse([x - 13, y, x + 13, y + 28], fill=r.choice([YEL, RED, WHITE, (255, 160, 60)]), outline=INK, width=3)
    for x in range(20, PW, 58):
        d.line([x, 540, x, 640], fill=(120, 85, 55), width=14)
    d.line([0, 570, PW, 570], fill=(120, 85, 55), width=12)
    return im


def _mid():
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([80, 470, 130, 720], fill=(130, 90, 60), outline=INK, width=6)
    for cx, cy, r in ((105, 340, 105), (40, 420, 80), (175, 420, 85)):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(60, 160, 90), outline=INK, width=6)
    for x, y in ((80, 310), (150, 380), (55, 420), (190, 450)):
        d.ellipse([x - 15, y - 15, x + 15, y + 15], fill=RED, outline=INK, width=3)
    d.line([665, 720, 665, 280], fill=INK, width=16)
    d.polygon([(625, 280), (705, 280), (685, 215), (645, 215)], fill=YEL, outline=INK)
    d.rounded_rectangle([590, 600, 750, 640], radius=8, fill=(180, 120, 70), outline=INK, width=5)
    for x in (610, 730): d.line([x, 640, x, 720], fill=INK, width=9)
    return im


def _near():
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([215, 215, 545, 620], fill=HAIR)
    d.rounded_rectangle([190, 640, 570, 950], radius=110, fill=SHIRT, outline=INK, width=8)
    d.rectangle([338, 540, 422, 665], fill=SKIN, outline=INK, width=6)
    d.ellipse([260, 285, 500, 600], fill=SKIN, outline=INK, width=7)
    d.chord([238, 222, 522, 450], 180, 360, fill=HAIR)
    r = random.Random(9)
    for i in range(46):  # loose strands: the hard part
        a = math.radians(r.uniform(150, 390))
        x0, y0 = 380 + 150 * math.cos(a), 375 + 150 * math.sin(a)
        L = r.uniform(30, 80); b = a + r.uniform(-.7, .7)
        d.line([(x0, y0), (x0 + L * .6 * math.cos(a), y0 + L * .6 * math.sin(a)),
                (x0 + L * math.cos(b), y0 + L * math.sin(b))], fill=HAIR + (255,), width=4)
    for x in (325, 435):
        d.ellipse([x - 12, 418, x + 12, 442], fill=INK)
        d.ellipse([x - 48, 385, x + 48, 475], outline=(20, 20, 30), width=10)
    d.line([373, 420, 387, 420], fill=INK, width=9)
    d.line([277, 415, 262, 408], fill=INK, width=9); d.line([483, 415, 498, 408], fill=INK, width=9)
    d.arc([335, 480, 425, 545], 20, 160, fill=INK, width=8)
    return im


FAR, MID, NEAR = _far(), _mid(), _near()


def _comp(far, mid, near):
    im = far.copy(); im.alpha_composite(mid); im.alpha_composite(near); return im.convert("RGB")


SHARP = _comp(FAR, MID, NEAR)
FARB = FAR.filter(ImageFilter.GaussianBlur(14))
MIDB = MID.filter(ImageFilter.GaussianBlur(8))
PORTRAIT = _comp(FARB, MIDB, NEAR)


def photo(img, src, cx, cy, w, border=INK):
    h = int(w * src.height / src.width); x, y = int(cx - w / 2), int(cy - h / 2)
    d = ImageDraw.Draw(img)
    d.rectangle([x - 14, y - 14, x + w + 14, y + h + 14], fill=WHITE, outline=border, width=6)
    img.paste(src.convert("RGB").resize((w, h), Image.BILINEAR), (x, y))
    return x, y, w / src.width


# ------------------------------------------------------------------ exploded planes
def plane(layer, w=430, shear=.28):
    """Slanted 3D plane: the layer squeezed sideways and sheared, with a frame."""
    h = int(w * 1.25)
    base = layer.resize((w, h), Image.BILINEAR)
    ImageDraw.Draw(base).rectangle([0, 0, w - 1, h - 1], outline=INK + (255,), width=6)
    H2 = int(h + shear * w)
    return base.transform((w, H2), Image.AFFINE, (1, 0, 0, shear, 1, -shear * w), resample=Image.BILINEAR)


def exploded(img, spread, blur_far=0.0, blur_mid=0.0):
    far = FAR if blur_far < .3 else FAR.filter(ImageFilter.GaussianBlur(blur_far))
    mid = MID if blur_mid < .3 else MID.filter(ImageFilter.GaussianBlur(blur_mid))
    pos = []
    for layer, dx, dy, tint in ((far, -215, -55, None), (mid, 0, 5, None), (NEAR, 215, 65, None)):
        pl = plane(layer)
        cx, cy = 540 + dx * spread, 850 + dy * spread
        x, y = int(cx - pl.width / 2), int(cy - pl.height / 2)
        img.paste(pl, (x, y), pl)
        pos.append((cx, cy))
    return pos


# ------------------------------------------------------------------ scenes
def v_hook(img, d, t, dur):
    title(d, "Farak pakdo!", 88)
    w = 640; x, y, s = photo(img, SHARP, 540, 900, w)
    h = int(w * PH / PW)
    sx = 0.5 - 0.42 * math.sin(t * 2.2)
    cut = int(w * sx)
    blurred = PORTRAIT.resize((w, h), Image.BILINEAR)
    img.paste(blurred.crop((cut, 0, w, h)), (x + cut, y))
    d = ImageDraw.Draw(img)
    X = x + cut
    d.line([X, y - 30, X, y + h + 30], fill=WHITE, width=14)
    d.line([X, y - 30, X, y + h + 30], fill=INK, width=4)
    d.ellipse([X - 45, 900 - 45, X + 45, 900 + 45], fill=YEL, outline=INK, width=6)
    tx(d, (X, 896), "< >", 36, INK, "mono")
    pill(d, 280, 1330, "photo A", 46, INK, WHITE, 2)
    pill(d, 800, 1330, "photo B", 46, INK, YEL, 3)


def v_question(img, d, t, dur):
    p = t / dur
    title(d, "Peeche kya door hai?", 74)
    x, y, s = photo(img, SHARP, 540, 880, 620)
    for i, (px, py) in enumerate(((180, 330), (600, 330), (690, 600), (90, 640), (380, 120))):
        k = back(seg(p, .08 + i * .09, .2 + i * .09))
        if k <= .05: continue
        X, Y = x + px * s, y + py * s + 8 * math.sin(t * 5 + i)
        d.ellipse([X - 48 * k, Y - 48 * k, X + 48 * k, Y + 48 * k], fill=YEL, outline=INK, width=6)
        tx(d, (X, Y), "?", int(70 * k), RED)
    pill(d, 540, 1345, "lens ko doori kaise dikhi?", 46, INK, WHITE, 4, back(seg(p, .5, .65)))


def v_eyes(img, d, t, dur):
    p = t / dur
    title(d, "Tareeka 1: do camera", 74)
    # near flower and far tree
    d.line([360, 750, 360, 850], fill=GREEN, width=14)
    for a in range(6):
        X, Y = 360 + 50 * math.cos(a + t), 710 + 50 * math.sin(a + t)
        d.ellipse([X - 35, Y - 35, X + 35, Y + 35], fill=RED, outline=INK, width=4)
    d.ellipse([330, 680, 390, 740], fill=YEL, outline=INK, width=4)
    d.rectangle([765, 540, 785, 610], fill=(130, 90, 60))
    ell_s(d, 775, 505, 55, 55, INK, 6, 1, (60, 160, 90), 5)
    tx(d, (360, 900), "paas", 52, RED); tx(d, (775, 660), "door", 52, BLUE)
    rect_s(d, 260, 1150, 820, 1350, INK, 9, 1, (70, 76, 95), 6)
    for i, cx in enumerate((390, 690)):
        d.ellipse([cx - 75, 1175, cx + 75, 1325], fill=(30, 30, 40), outline=WHITE, width=8)
        d.ellipse([cx - 30, 1220, cx + 30, 1280], fill=BLUE)
        col = RED if i == 0 else BLUE
        k = seg(p, .15 + i * .2, .45 + i * .2)
        stroke(d, [(cx, 1170), (360, 750)], col, 7, k, 1.5, 10 + i)
        stroke(d, [(cx, 1170), (775, 570)], col, 4, k, 1.5, 14 + i)
        if k >= 1:
            u = (t * .9 + i * .5) % 1
            X, Y = 360 + (cx - 360) * u, 750 + 420 * u
            d.ellipse([X - 14, Y - 14, X + 14, Y + 14], fill=YEL, outline=INK, width=3)
    pill(d, 540, 1100, "2 aankhein jaisa", 40, INK, YEL, 7, back(seg(p, .65, .8)))


def v_shift(img, d, t, dur):
    p = t / dur
    title(d, "Kaun kitna khiska?", 76)
    u = ease_io(.5 - .5 * math.cos(t * 3.2))  # flips between the two viewpoints
    rect_s(d, 140, 460, 940, 1070, INK, 9, 1, (205, 232, 255), 20)
    d.rectangle([148, 850, 932, 1062], fill=(140, 200, 120))
    for base, col, rad, move, yy, lab in ((720, (60, 160, 90), 75, 36, 640, "door"), (480, RED, 110, 200, 870, "paas")):
        for ghost, X in ((True, base), (True, base - move), (False, base - move * u)):
            if ghost:
                ell_s(d, X, yy, rad, rad, GRAY, 4, 1, None, 21)
            else:
                ell_s(d, X, yy, rad, rad, INK, 8, 1, col, 22); tx(d, (X, yy), lab, int(rad * .55), WHITE)
        k = seg(p, .2, .45)
        arrow_s(d, base, yy - rad - 30, base - move, yy - rad - 30, INK, 8, k, 23)
    pill(d, 540, 510, "left camera" if u < .5 else "right camera", 42, WHITE, INK if u < .5 else BLUE, 24)
    pill(d, 540, 1155, "zyada shift = paas", 48, INK, YEL, 25, back(seg(p, .35, .5)))
    pill(d, 540, 1260, "kam shift = door", 48, INK, WHITE, 26, back(seg(p, .55, .7)))
    pill(d, 540, 1365, "ya ek pixel ke 2 hisse (dual pixel)", 34, BLUE, WHITE, 27, back(seg(p, .72, .85)))


def v_ai(img, d, t, dur):
    p = t / dur
    title(d, "Tareeka 2: AI pehchaan", 72)
    w = 640; x, y, s = photo(img, SHARP, 540, 880, w); h = int(w * PH / PW)
    k = ease_io(seg(p, .08, .7)); edge = int(h * k)
    if edge > 2:
        mask = NEAR.resize((w, h)).split()[3].point(lambda v: 170 if v > 128 else 0).crop((0, 0, w, edge))
        img.paste(Image.new("RGB", (w, edge), BLUE), (x, y), mask)
        d = ImageDraw.Draw(img)
        d.line([x - 20, y + edge, x + w + 20, y + edge], fill=(90, 225, 255), width=12)
    d = ImageDraw.Draw(img)
    pill(d, 540, 1100, "insaan", 56, WHITE, BLUE, 30, back(seg(p, .55, .68)))
    pill(d, 250, 560, "background", 40, INK, YEL, 31, back(seg(p, .7, .82)))
    pill(d, 540, 1360, "AI ne hazaaron photo se seekha", 38, INK, WHITE, 32, back(seg(p, .3, .45)))


def v_layers(img, d, t, dur):
    p = t / dur
    title(d, "Photo ki partein", 82)
    pos = exploded(img, ease_io(seg(p, .08, .5)))
    d = ImageDraw.Draw(img)
    if p > .5:
        for i, (lab, col) in enumerate((("door", BLUE), ("beech", GREEN), ("paas", RED))):
            k = back(seg(p, .5 + i * .1, .62 + i * .1))
            pill(d, 250 + 290 * i, 1270 + 35 * i, lab, 50, WHITE, col, 40 + i, k)


def v_blur(img, d, t, dur):
    p = t / dur
    title(d, "Jitna door, utna blur", 74)
    bf = 14 * ease_io(seg(p, .1, .5)); bm = 7 * ease_io(seg(p, .25, .65))
    spread = 1 - ease_io(seg(p, .72, .92))
    if p < .9:
        exploded(img, spread, bf, bm)
    else:
        photo(img, PORTRAIT, 540, 850, 600)
    d = ImageDraw.Draw(img)
    for i, (lab, val, col) in enumerate((("door", bf / 14, BLUE), ("beech", bm / 14, GREEN), ("paas", 0, RED))):
        y = 1255 + i * 58
        tx(d, (240, y), lab, 40, col)
        d.rounded_rectangle([340, y - 16, 800, y + 16], radius=14, fill=WHITE, outline=INK, width=4)
        if val > .02: d.rounded_rectangle([344, y - 12, 344 + 452 * val, y + 12], radius=11, fill=col)
        tx(d, (880, y), "%d%%" % round(val * 100), 36, INK, "mono")


def _bad():
    mask = NEAR.split()[3].filter(ImageFilter.MinFilter(9))  # thin strands get lost
    out = _comp(FARB, MIDB, Image.new("RGBA", (PW, PH), (0, 0, 0, 0)))
    out.paste(NEAR.convert("RGB"), (0, 0), mask)
    # sharp background wrongly left inside one glass
    hole = Image.new("L", (PW, PH), 0); ImageDraw.Draw(hole).pieslice([392, 392, 478, 468], 270, 90, fill=255)
    out.paste(Image.new("RGB", (PW, PH), (170, 215, 250)), (0, 0), hole)
    od = ImageDraw.Draw(out)
    for x in range(440, 480, 16): od.line([x, 395, x, 465], fill=(120, 85, 55), width=7)
    od.ellipse([387, 385, 483, 475], outline=(20, 20, 30), width=10)
    return out


BAD = _bad()


def v_fail(img, d, t, dur):
    p = t / dur
    title(d, "Oops! Galat cut", 82, RED)
    photo(img, BAD, 540, 720, 440)
    d = ImageDraw.Draw(img)
    for i, (box, cx, lab, at) in enumerate(((( 190, 180, 390, 380), 310, "baal gayab", .2),
                                            ((370, 360, 530, 520), 770, "chashma galat", .5))):
        k = back(seg(p, at, at + .14))
        if k <= .05: continue
        r = int(180 * k)
        src = BAD
        if i == 0:  # paint the strands the cut-out threw away, in red
            lost = Image.fromarray(((np.asarray(NEAR.split()[3]) > 128) & (np.asarray(NEAR.split()[3].filter(ImageFilter.MinFilter(9))) < 128)).astype(np.uint8) * 255)
            src = BAD.copy(); src.paste(Image.new("RGB", lost.size, RED), (0, 0), lost)
        crop = src.crop(box).resize((r * 2, r * 2), Image.BICUBIC)
        m = Image.new("L", (r * 2, r * 2), 0); ImageDraw.Draw(m).ellipse([0, 0, r * 2 - 1, r * 2 - 1], fill=255)
        img.paste(crop, (cx - r, 1130 - r), m)
        d = ImageDraw.Draw(img)
        ell_s(d, cx, 1130, r, r, RED, 10, 1, None, 50 + i)
        pill(d, cx, 1350, lab, 42, WHITE, RED, 52 + i)


def v_payoff(img, d, t, dur):
    p = t / dur
    title(d, "Portrait ka formula", 76)
    for i, (s, col, y) in enumerate((("doori ka map", BLUE, 510), ("+ door = blur", GREEN, 640))):
        k = back(seg(p, .06 + i * .18, .2 + i * .18))
        pill(d, 540, y, s, 62, WHITE, col, 60 + i, k)
    if p > .45:
        k = back(seg(p, .45, .6))
        photo(img, PORTRAIT, 540, 1040, max(60, int(500 * k)))
        d = ImageDraw.Draw(img)
    if p > .65:
        pill(d, 540, 1360, "= portrait!", 60, INK, YEL, 63, back(seg(p, .65, .78)))
        confetti(d, t - .65 * dur)


def v_end(img, d, t, dur):
    p = t / dur
    tx(d, (540, 375), "Kal ka topic", 80, GRAY, "ink")
    title(d, "NIGHT MODE", 100, BLUE, 500)
    rect_s(d, 190, 600, 890, 1100, INK, 9, 1, (24, 30, 58), 70)
    lit = ease_io(.5 - .5 * math.cos(t * 1.8))
    c = lambda a, b: tuple(int(a[i] + (b[i] - a[i]) * lit) for i in range(3))
    d.ellipse([720, 660, 820, 760], fill=(255, 235, 150))
    d.polygon([(290, 850), (430, 730), (570, 850)], fill=c((34, 38, 66), RED))
    d.rectangle([310, 850, 550, 1060], fill=c((32, 36, 64), (255, 205, 130)))
    d.rectangle([390, 930, 470, 1060], fill=c((28, 30, 52), (130, 90, 60)))
    d.ellipse([640, 850, 800, 1000], fill=c((30, 36, 62), (60, 160, 90)))
    d.rectangle([708, 980, 732, 1060], fill=c((30, 32, 54), (130, 90, 60)))
    tx(d, (540, 1180), "andhere mein kaise dekhta hai?", 46, INK)
    bs = 1 + .06 * math.sin(t * 8); w2, h2 = 320 * bs, 100 * bs
    d.rounded_rectangle([540 - w2 / 2, 1320 - h2 / 2, 540 + w2 / 2, 1320 + h2 / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1320), "follow", int(62 * bs), WHITE)


VIS = {"hook": v_hook, "question": v_question, "eyes": v_eyes, "shift": v_shift, "ai": v_ai,
       "layers": v_layers, "blur": v_blur, "fail": v_fail, "payoff": v_payoff, "end": v_end}
