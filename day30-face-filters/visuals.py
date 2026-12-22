"""Day 30 visuals: how face filters stick to your face.
New technique: a live pseudo-3D puppet head. Every feature, landmark point, mesh line and sticker is
projected from the same 3D points each frame, so the filter really follows the turning head."""
import math
from PIL import ImageDraw
from engine import *

WHITE = (255, 255, 255)
SKIN = (245, 200, 160)
BROWN = (150, 95, 55)
PINK = (240, 140, 150)
NIGHT = (30, 34, 56)
NEON = (90, 255, 170)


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


class Head:
    def __init__(self, cx, cy, s, t, move=1.0):
        self.cx, self.cy, self.s = cx + 55 * math.sin(t * 1.3) * move, cy, s
        self.yaw = .55 * math.sin(t * 1.9) * move
        self.roll = .17 * math.sin(t * 1.2 + .5) * move

    def p(self, x, y, z=0):
        X = x * math.cos(self.yaw) + z * math.sin(self.yaw)
        c, s = math.cos(self.roll), math.sin(self.roll)
        return (self.cx + self.s * (X * c - y * s), self.cy + self.s * (X * s + y * c))

    def ring(self, x, y, z, rx, ry, n=28):
        return [self.p(x + rx * math.cos(a * 6.283 / n), y + ry * math.sin(a * 6.283 / n), z) for a in range(n)]


# landmark points in head space
LM = {"browL": (-95, -105, 70), "browR": (95, -105, 70), "eyeLo": (-140, -50, 40), "eyeLi": (-50, -50, 75),
      "eyeRi": (50, -50, 75), "eyeRo": (140, -50, 40), "bridge": (0, -55, 100), "tip": (0, 45, 150),
      "nosL": (-35, 65, 100), "nosR": (35, 65, 100), "lipL": (-75, 135, 65), "lipR": (75, 135, 65),
      "lipT": (0, 112, 100), "lipB": (0, 165, 90), "chin": (0, 250, 60), "jawL": (-170, 120, -20),
      "jawR": (170, 120, -20), "cheekL": (-130, 40, 45), "cheekR": (130, 40, 45), "top": (0, -235, 50),
      "tmpL": (-190, -90, -30), "tmpR": (190, -90, -30)}
EDGES = [("top", "browL"), ("top", "browR"), ("top", "tmpL"), ("top", "tmpR"), ("tmpL", "browL"), ("tmpR", "browR"),
         ("browL", "browR"), ("browL", "eyeLo"), ("browL", "eyeLi"), ("browR", "eyeRi"), ("browR", "eyeRo"),
         ("eyeLo", "eyeLi"), ("eyeLi", "bridge"), ("bridge", "eyeRi"), ("eyeRi", "eyeRo"), ("tmpL", "eyeLo"),
         ("tmpR", "eyeRo"), ("eyeLo", "cheekL"), ("eyeRo", "cheekR"), ("eyeLi", "cheekL"), ("eyeRi", "cheekR"),
         ("bridge", "tip"), ("eyeLi", "tip"), ("eyeRi", "tip"), ("tip", "nosL"), ("tip", "nosR"), ("cheekL", "nosL"),
         ("cheekR", "nosR"), ("nosL", "lipT"), ("nosR", "lipT"), ("cheekL", "lipL"), ("cheekR", "lipR"),
         ("lipL", "lipT"), ("lipT", "lipR"), ("lipL", "lipB"), ("lipB", "lipR"), ("lipB", "chin"), ("lipL", "chin"),
         ("lipR", "chin"), ("cheekL", "jawL"), ("cheekR", "jawR"), ("tmpL", "jawL"), ("tmpR", "jawR"),
         ("jawL", "chin"), ("jawR", "chin"), ("jawL", "lipL"), ("jawR", "lipR")]


def poly(d, pts, fill, w=7, line=INK):
    d.polygon(pts, fill=fill)
    d.line(pts + [pts[0], pts[1]], fill=line, width=w, joint="curve")


def face(d, h):
    poly(d, h.ring(0, 0, -20, 215, 265, 36), SKIN, 9)
    hair = [h.p(215 * math.cos(math.radians(a)), 265 * math.sin(math.radians(a)), -20) for a in range(205, 336, 10)]
    hair += [h.p(x, y, 50) for x, y in ((130, -165), (60, -190), (0, -150), (-70, -190), (-140, -160))]
    poly(d, hair, (60, 45, 40), 6)
    for sx in (-1, 1):
        poly(d, h.ring(sx * 95, -50, 65, 38, 22, 18), WHITE, 5)
        poly(d, h.ring(sx * 95, -50, 72, 14, 14, 12), INK, 2)
        d.line([h.p(sx * 140, -100, 45), h.p(sx * 95, -117, 75), h.p(sx * 52, -102, 75)], fill=INK, width=9, joint="curve")
    d.line([h.p(0, -40, 100), h.p(0, 45, 150), h.p(-30, 66, 100)], fill=INK, width=6, joint="curve")
    d.line([h.p(-75, 135, 65), h.p(-35, 160, 90), h.p(0, 166, 95), h.p(35, 160, 90), h.p(75, 135, 65)], fill=RED, width=12, joint="curve")


def glasses(d, h, dy=0):
    for sx in (-1, 1):
        ring = h.ring(sx * 95, -50 + dy, 95, 72, 56, 24)
        d.line(ring + [ring[0], ring[1]], fill=BLUE, width=15, joint="curve")
        d.line([h.p(sx * 167, -55 + dy, 70), h.p(sx * 210, -70 + dy, -20)], fill=BLUE, width=13)
    d.line([h.p(-25, -60 + dy, 110), h.p(25, -60 + dy, 110)], fill=BLUE, width=13)


def ears(d, h, dy=0):
    for sx in (-1, 1):
        poly(d, [h.p(sx * x, y + dy, z) for x, y, z in ((60, -235, 40), (150, -320, 20), (240, -290, 0), (270, -150, 0), (215, -100, 0), (170, -190, 20))], BROWN, 8)
        poly(d, [h.p(sx * x, y + dy, z) for x, y, z in ((140, -275, 30), (215, -265, 10), (235, -165, 10), (185, -200, 30))], PINK, 4)


def mooch(d, h, dy=0):
    half = ((0, 88), (45, 70), (100, 90), (150, 55), (160, 95), (120, 128), (60, 130), (0, 108))
    for sx in (-1, 1):
        poly(d, [h.p(sx * x, y + dy, 125 - x * .4) for x, y in half], (45, 30, 25), 4)


def dots(d, h, n=len(LM), r=10, col=NEON):
    for x, y, z in list(LM.values())[:n]:
        X, Y = h.p(x, y, z)
        d.ellipse([X - r, Y - r, X + r, Y + r], fill=col, outline=INK, width=3)


def mesh(d, h, k=1.0, col=BLUE, w=4):
    for a, b in EDGES[:int(len(EDGES) * clamp(k))]:
        d.line([h.p(*LM[a]), h.p(*LM[b])], fill=col, width=w)


def brackets(d, x0, y0, x1, y1, col, w=14, L=80):
    for x, y, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line([(x + sx * L, y), (x, y), (x, y + sy * L)], fill=col, width=w, joint="curve")


# ------------------------------------------------------------------ scenes
def v_hook(img, d, t, dur):
    p = t / dur
    title(d, "Teeno CHIPAK gaye!", 82, RED)
    h = Head(540, 920, 1.12, t, seg(p, .45, .6))
    face(d, h)
    for i, (fn, at) in enumerate(((glasses, .06), (ears, .24), (mooch, .42))):
        k = seg(p, at, at + .09)
        if k > 0: fn(d, h, -520 * (1 - back(k)) if i < 2 else 420 * (1 - back(k)))
    n = sum(p > a + .08 for a in (.06, .24, .42))
    pill(d, 540, 1370, "filter: %d / 3" % n, 52, INK, YEL, 41)


def v_question(img, d, t, dur):
    p = t / dur
    title(d, "Girta kyun nahi?", 84)
    h = Head(540, 920, 1.05, t * 1.6)
    face(d, h); glasses(d, h); ears(d, h); mooch(d, h)
    s = math.sin(t * 1.6 * 1.9)
    arrow_s(d, 420, 1270, 180 if s < 0 else 300, 1270, RED, 12, 1, 42)
    arrow_s(d, 660, 1270, 900 if s >= 0 else 780, 1270, RED, 12, 1, 43)
    for i, (x, y) in enumerate(((170, 560), (900, 640), (170, 1080))):
        k = back(seg(p, .2 + i * .15, .34 + i * .15))
        if k > .05: tx(d, (x, y), "?", int(130 * k), (BLUE, RED, GREEN)[i])
    pill(d, 540, 1370, "sar ghuma, sticker bhi ghooma", 44, BLUE, WHITE, 44)


def v_detect(img, d, t, dur):
    p = t / dur
    title(d, "Step 1: chehra dhoondo", 72)
    d.rectangle([140, 470, 940, 1260], fill=(214, 232, 240), outline=INK, width=9)
    # background clutter the detector must reject
    d.rectangle([180, 1080, 300, 1250], fill=(200, 150, 100), outline=INK, width=6)
    d.ellipse([800, 520, 900, 620], fill=YEL, outline=INK, width=6)
    h = Head(540, 890, .92, t, .5)
    face(d, h)
    k = seg(p, .1, .62)
    if k < 1:
        spots = ((260, 620), (800, 640), (250, 1090), (780, 1080), (h.cx, 890))
        u = k * 4; i = min(3, int(u)); f = ease_io(u - i)
        x, y = [spots[i][j] + (spots[i + 1][j] - spots[i][j]) * f for j in (0, 1)]
        brackets(d, x - 110, y - 130, x + 110, y + 130, RED, 12, 55)
        pill(d, 540, 1345, "scan ho raha hai" + "." * (int(t * 5) % 4), 48, INK, WHITE, 45)
    else:
        g = 1 + .25 * (1 - ease_out(seg(p, .62, .72)))
        brackets(d, h.cx - 225 * g, 890 - 275 * g, h.cx + 225 * g, 890 + 265 * g, GREEN, 16, 90)
        pill(d, 540, 1345, "chehra mil gaya!", 56, WHITE, GREEN, 46)


def v_points(img, d, t, dur):
    p = t / dur
    title(d, "Step 2: nishaan lagao", 74)
    h = Head(540, 890, 1.28, t, .45)
    face(d, h)
    n = int(len(LM) * seg(p, .08, .72))
    dots(d, h, n, 13)
    pill(d, 540, 1275, "points: %d" % n, 56, INK, YEL, 47)
    pill(d, 540, 1380, "aankh  naak  hont  jabda", 44, BLUE, WHITE, 48, back(seg(p, .5, .65)))


def v_mesh(img, d, t, dur):
    p = t / dur
    title(d, "Step 3: jaal buno", 80)
    d.rounded_rectangle([120, 460, 960, 1300], radius=40, fill=NIGHT, outline=INK, width=9)
    h = Head(540, 880, 1.35, t, seg(p, .55, .7) * .9 + .1)
    mesh(d, h, seg(p, .05, .6), (80, 190, 255), 5)
    dots(d, h, len(LM), 10)
    pill(d, 540, 1375, "3D mask jaisa: face mesh", 48, INK, YEL, 49, back(seg(p, .55, .7)))


def v_stick(img, d, t, dur):
    p = t / dur
    title(d, "Sticker points se bandha", 70)
    h = Head(540, 930, 1.05, t, .85)
    face(d, h); mesh(d, h, 1, (150, 175, 205), 2)
    k = ease_io(seg(p, .1, .5))
    glasses(d, h, -300 * (1 - k))
    mooch(d, h, 270 * (1 - k))
    for a, hx, hy in (("eyeLo", -167, -50), ("eyeRo", 167, -50), ("nosL", -100, 90), ("nosR", 100, 90)):
        x, y = h.p(*LM[a])
        dy = -300 if hy < 0 else 270
        e = h.p(hx, hy + dy * (1 - k), 70)
        d.line([(x, y), e], fill=RED, width=6)
        d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=RED, outline=INK, width=4)
    pill(d, 540, 1345, "point hila = sticker hila", 48, RED, WHITE, 50, back(seg(p, .55, .68)))


def v_frames(img, d, t, dur):
    p = t / dur
    title(d, "Har frame, phir se!", 80)
    # film strip scrolling left, each cell is one captured moment
    d.rectangle([0, 520, 1080, 900], fill=INK)
    off = (t * 260) % 340
    for x in range(-60, 1220, 68):
        xx = x - (t * 260) % 68
        for y in (545, 850): d.rounded_rectangle([xx, y, xx + 34, y + 28], radius=6, fill=PAPER)
    first = int(t * 260 // 340)
    for i in range(5):
        cx = 170 + i * 340 - off
        d.rectangle([cx - 150, 595, cx + 150, 830], fill=(214, 232, 240))
        h = Head(cx, 725, .33, (first + i) * .55, .9)
        h.cx = cx + 30 * math.sin((first + i) * .9)
        face(d, h); glasses(d, h); mooch(d, h)
    for i, s in enumerate(("dhoondo", "nishaan", "chipkao")):
        on = int(t * 6) % 3 == i
        pill(d, 540, 990 + i * 120, s, 56 if on else 48, WHITE if on else INK, BLUE if on else WHITE, 51 + i)
    arrow_s(d, 830, 990, 830, 1230, RED, 9, 1, 55)
    pill(d, 540, 1370, "1 second mein kai baar!", 50, INK, YEL, 58, back(seg(p, .45, .6)))


def v_cover(img, d, t, dur):
    p = t / dur
    title(d, "Chehra chhupa = filter gaya", 68, RED)
    h = Head(540, 900, 1.1, t, .35)
    face(d, h)
    k = ease_out(seg(p, .15, .42))
    if p < .36:
        brackets(d, h.cx - 250, 570, h.cx + 250, 1210, GREEN, 14)
        dots(d, h); glasses(d, h); ears(d, h); mooch(d, h)
    elif p < .46:  # tracking loses lock: stickers glitch and fall
        h.cx += 60 * math.sin(t * 70)
        glasses(d, h, (p - .36) * 2500); mooch(d, h, (p - .36) * 3200)
    # hand slides over the face
    hx = 1350 - 810 * k
    for i in range(4):
        x = hx - 210 + i * 105
        d.rounded_rectangle([x, 640 + (i % 2) * 25, x + 100, 940], radius=50, fill=(225, 170, 130), outline=INK, width=8)
    d.rounded_rectangle([hx - 220, 850, hx + 225, 1180], radius=110, fill=(225, 170, 130), outline=INK, width=8)
    if p > .46:
        cross_s(d, 180, 560, 50, RED, 18, seg(p, .46, .6), 59)
        pill(d, 540, 1345, "nishaan: 0   filter: OFF", 52, WHITE, RED, 60)
    else:
        pill(d, 540, 1345, "nishaan: %d   filter: ON" % len(LM), 52, WHITE, GREEN, 60)


def v_payoff(img, d, t, dur):
    p = t / dur
    title(d, "Filter ka formula", 80)
    for i, (s, col) in enumerate((("1. dhoondo", BLUE), ("2. nishaan", GREEN), ("3. jaal", BLUE), ("4. chipkao", RED))):
        pill(d, 320 if i % 2 == 0 else 760, 500 + (i // 2) * 115, s, 50, WHITE, col, 61 + i, back(seg(p, .04 + i * .12, .16 + i * .12)))
    if p > .5:
        h = Head(540, 1040, .72 * max(.05, back(seg(p, .5, .65))), t)
        face(d, h); glasses(d, h); ears(d, h); mooch(d, h)
    if p > .68:
        pill(d, 540, 1365, "jaadu nahi, maths!", 56, INK, YEL, 66, back(seg(p, .68, .8)))
        confetti(d, t - .68 * dur)


def v_end(img, d, t, dur):
    tx(d, (540, 375), "Kal ka topic", 76, GRAY, "ink")
    title(d, "Dhundhla... phir saaf?", 74, BLUE, 495)
    d.rectangle([180, 590, 900, 1080], fill=(150, 210, 250), outline=INK, width=9)
    d.ellipse([720, 650, 820, 750], fill=YEL)
    d.polygon([(185, 1075), (420, 750), (650, 1075)], fill=GREEN)
    d.polygon([(470, 1075), (700, 840), (895, 1075)], fill=(30, 130, 80))
    k = (t % 2.4) / 2.4
    block = int(1 + 34 * max(0, 1 - k * 1.8))
    if block > 1:
        reg = img.crop((185, 595, 895, 1075))
        img.paste(reg.resize((max(1, 710 // block), max(1, 480 // block))).resize((710, 480), 0), (185, 595))
    d = ImageDraw.Draw(img)
    if block > 8:
        for i in range(8):
            a = t * 8 + i * .785
            d.ellipse([540 + 60 * math.cos(a) - 11, 830 + 60 * math.sin(a) - 11, 540 + 60 * math.cos(a) + 11, 830 + 60 * math.sin(a) + 11], fill=WHITE)
    tx(d, (540, 1180), "YouTube aisa kyun karta hai?", 48, INK)
    bs = 1 + .06 * math.sin(t * 8)
    d.rounded_rectangle([540 - 160 * bs, 1320 - 50 * bs, 540 + 160 * bs, 1320 + 50 * bs], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1320), "follow", int(62 * bs), WHITE)


VIS = {"hook": v_hook, "question": v_question, "detect": v_detect, "points": v_points, "mesh": v_mesh,
       "stick": v_stick, "frames": v_frames, "cover": v_cover, "payoff": v_payoff, "end": v_end}
