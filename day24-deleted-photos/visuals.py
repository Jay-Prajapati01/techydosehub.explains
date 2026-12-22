"""Day 24 visuals: what happens when you delete a photo.
New technique: a forensic UV torch. A storage "block map" looks empty in normal light, and a moving
violet torch beam reveals the ghost data still sitting inside the free blocks."""
import math, random
from PIL import Image, ImageDraw
from engine import *

WHITE = (255, 255, 255)
PURPLE = (150, 90, 200)
ORANGE = (240, 150, 40)
NIGHT = (34, 24, 66)
NEON = (90, 255, 170)
SKY = (170, 215, 255)


def title(d, s, col=INK, size=80, y=345):
    while F(size).getlength(s) > 800: size -= 3
    tx(d, (540, y), s, size, col)


def pill(d, cx, cy, s, size=44, col=INK, fill=WHITE, seed=33, k=1.0):
    if k <= .05: return
    while F(size).getlength(s) > 820: size -= 2
    w = F(size).getlength(s) / 2 + 28
    rect_s(d, cx - w * k, cy - size * .85 * k, cx + w * k, cy + size * .85 * k, INK, 5, 1, fill, seed, 1.5)
    tx(d, (cx, cy), s, int(size * k), col)


def photo(d, cx, cy, s, seed=900):
    """A small polaroid: sky, sun, hill."""
    rect_s(d, cx - 100 * s, cy - 115 * s, cx + 100 * s, cy + 115 * s, INK, max(3, int(7 * s)), 1, WHITE, seed, 1.2)
    d.rectangle([cx - 82 * s, cy - 97 * s, cx + 82 * s, cy + 65 * s], fill=SKY)
    d.ellipse([cx + 20 * s, cy - 80 * s, cx + 62 * s, cy - 38 * s], fill=YEL)
    d.polygon([(cx - 82 * s, cy + 65 * s), (cx - 20 * s, cy - 25 * s), (cx + 45 * s, cy + 65 * s)], fill=GREEN)
    d.polygon([(cx, cy + 65 * s), (cx + 48 * s, cy), (cx + 82 * s, cy + 50 * s), (cx + 82 * s, cy + 65 * s)], fill=(30, 130, 80))


def torch(d, x, y, ang):
    """Torch body pointing into the beam centre (x, y)."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    hx, hy = x + ux * 190, y + uy * 190
    tail = (x + ux * 300, y + uy * 300)
    stroke(d, [(hx, hy), tail], INK, 54, 1, 1, 905)
    stroke(d, [(hx, hy), tail], PURPLE, 36, 1, 1, 905)
    d.ellipse([hx - 40, hy - 40, hx + 40, hy + 40], fill=(205, 175, 255), outline=INK, width=6)


# ------------------------------------------------------------------ block map
COLS, ROWS, CW = 6, 5, 140
GX, GY = 120, 520
PHOTO_CELLS = [(1, 1), (2, 1), (3, 1), (1, 2), (2, 2), (3, 2), (1, 3), (2, 3), (3, 3)]


def cell_box(c, r):
    x, y = GX + c * CW, GY + r * CW
    return (x + 6, y + 6, x + CW - 6, y + CW - 6)


def normal_map(d, free=True, over=0, scramble=False, t=0, tags=True):
    rnd = random.Random(4)
    for r in range(ROWS):
        for c in range(COLS):
            x0, y0, x1, y1 = cell_box(c, r)
            kind = rnd.choice([BLUE, GREEN, ORANGE])
            mine = (c, r) in PHOTO_CELLS
            if mine:
                i = PHOTO_CELLS.index((c, r))
                if i < over:
                    d.rounded_rectangle([x0, y0, x1, y1], radius=12, fill=RED, outline=INK, width=4)
                    tx(d, ((x0 + x1) / 2, (y0 + y1) / 2), "NEW", 36, WHITE, "mono")
                    continue
                if scramble:
                    d.rounded_rectangle([x0, y0, x1, y1], radius=12, fill=(215, 210, 200), outline=INK, width=4)
                    q = random.Random(i * 77 + int(t * 9))
                    for j in range(3):
                        tx(d, ((x0 + x1) / 2, y0 + 30 + j * 34), "".join(q.choice("#%&@7$X9?") for _ in range(4)), 30, INK, "mono")
                    continue
                if free:
                    d.rounded_rectangle([x0, y0, x1, y1], radius=12, fill=WHITE, outline=GRAY, width=4)
                    if tags: tx(d, ((x0 + x1) / 2, (y0 + y1) / 2), "FREE", 34, GRAY, "mono")
                    continue
                d.rounded_rectangle([x0, y0, x1, y1], radius=12, fill=YEL, outline=INK, width=4)
                photo(d, (x0 + x1) / 2, (y0 + y1) / 2, .4, 910 + i)
            else:
                d.rounded_rectangle([x0, y0, x1, y1], radius=12, fill=kind, outline=INK, width=4)
                for j in range(3):
                    d.line([(x0 + 22, y0 + 35 + j * 28), (x1 - 22 - 18 * j, y0 + 35 + j * 28)], fill=WHITE, width=7)


def uv_beam(img, cx, cy, R, over=0):
    """Composite a violet 'UV view' of the grid through a circular mask: ghost data glows."""
    uv = img.copy(); d = ImageDraw.Draw(uv)
    d.rectangle([0, 0, 1080, 1920], fill=NIGHT)
    for r in range(ROWS):
        for c in range(COLS):
            x0, y0, x1, y1 = cell_box(c, r)
            d.rounded_rectangle([x0, y0, x1, y1], radius=12, outline=(110, 90, 170), width=4)
    # every "free" block still holds a glowing ghost of its photo
    for i, (c, r) in enumerate(PHOTO_CELLS):
        a, b, e, f = cell_box(c, r)
        if i < over:
            d.rounded_rectangle([a, b, e, f], radius=12, fill=(90, 40, 80), outline=RED, width=5)
            tx(d, ((a + e) / 2, (b + f) / 2), "NEW", 36, (255, 150, 150), "mono")
            continue
        d.rounded_rectangle([a, b, e, f], radius=12, outline=NEON, width=6)
        d.ellipse([e - 52, b + 18, e - 20, b + 50], fill=NEON)
        d.polygon([(a + 12, f - 14), (a + 48, b + 48), (a + 84, f - 14)], fill=NEON)
        d.polygon([(a + 62, f - 14), (a + 90, b + 72), (e - 12, f - 14)], fill=(60, 200, 140))
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).ellipse([cx - R, cy - R, cx + R, cy + R], fill=255)
    img.paste(uv, (0, 0), m)
    d = ImageDraw.Draw(img)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=PURPLE, width=12)
    return d


def sweep(t, sp=1.3):
    return 470 + 120 * math.sin(t * sp), 870 + 110 * math.sin(t * sp * 1.7 + 1)


# ------------------------------------------------------------------ scenes
def tape(img, cy, ang, shift):
    L = Image.new("RGBA", (1400, 90), YEL + (255,)); ld = ImageDraw.Draw(L)
    for x in range(-200, 1600, 340):
        x += int(shift) % 340
        ld.text((x, 45), "CRIME SCENE", font=F(44), fill=INK + (255,), anchor="mm")
        ld.polygon([(x + 140, 0), (x + 175, 0), (x + 145, 90), (x + 110, 90)], fill=INK + (255,))
    ld.line([(0, 3), (1400, 3)], fill=INK + (255,), width=7); ld.line([(0, 86), (1400, 86)], fill=INK + (255,), width=7)
    paste_rot(img, L, (540, cy), ang)


def v_hook(img, d, t, dur):
    p = t / dur
    title(d, "DELETE... par kya?", RED, 84)
    # chalk outline where the photo "was"
    for x in range(340, 740, 46):
        for y in (690, 1150): d.line([(x, y), (x + 24, y)], fill=GRAY, width=9)
    for y in range(690, 1150, 46):
        for x in (340, 740): d.line([(x, y), (x, y + 24)], fill=GRAY, width=9)
    tx(d, (540, 920), "?", 200, GRAY, "mono")
    bx, by = 540 + 190 * math.sin(t * 2.2), 920 + 110 * math.sin(t * 3.1)
    uv = img.copy(); ud = ImageDraw.Draw(uv)
    ud.rectangle([0, 0, 1080, 1920], fill=NIGHT)
    photo(ud, 540, 920, 1.85, 920)
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).ellipse([bx - 170, by - 170, bx + 170, by + 170], fill=255)
    img.paste(uv, (0, 0), m); d = ImageDraw.Draw(img)
    d.ellipse([bx - 170, by - 170, bx + 170, by + 170], outline=PURPLE, width=12)
    torch(d, bx, by, 45)
    tape(img, 530, -5, t * 90); tape(img, 1245, 4, -t * 90)
    d = ImageDraw.Draw(img)
    d.polygon([(150, 1180), (215, 1030), (280, 1180)], fill=YEL, outline=INK)
    stroke(d, [(150, 1180), (215, 1030), (280, 1180), (150, 1180)], INK, 7, 1, 1, 921)
    tx(d, (215, 1125), "1", 60, INK, "mono")
    if p > .55:
        k = back(seg(p, .55, .68))
        L = Image.new("RGBA", (640, 160), (0, 0, 0, 0)); ld = ImageDraw.Draw(L)
        ld.rounded_rectangle([8, 8, 631, 151], radius=20, fill=WHITE + (245,), outline=RED + (255,), width=12)
        ld.text((320, 80), "GAYAB NAHI!", font=F(76), fill=RED + (255,), anchor="mm")
        paste_rot(img, L, (540, 1370), 6, max(.2, k))


def v_question(img, d, t, dur):
    p = t / dur
    title(d, "Saboot kahan chhupa?", INK, 80)
    normal_map(d, True, t=t, tags=False)
    bx, by = sweep(t + .4, 1.8)
    d = uv_beam(img, bx, by, 165)
    torch(d, bx, by, 50)
    for i, (x, y) in enumerate(((180, 455), (900, 455), (540, 1285))):
        k = back(seg(p, .2 + i * .15, .35 + i * .15))
        if k > .05: tx(d, (x, y + 10 * math.sin(t * 5 + i)), "?", int(100 * k), RED, "mono")
    pill(d, 540, 1400, "phone ki storage ka map", 44, INK, YEL, 930, back(seg(p, .5, .65)))


def v_bin(img, d, t, dur):
    p = t / dur
    title(d, "Pehla thikana: BIN", BLUE)
    cx = 360
    stroke(d, [(cx - 200, 850), (cx - 160, 1290), (cx + 160, 1290), (cx + 200, 850)], INK, 11, 1, 2, 940)
    for i in (-1, 0, 1):
        stroke(d, [(cx + i * 90, 900), (cx + i * 75, 1240)], GRAY, 8, 1, 1.5, 941 + i)
    u = ease_io(seg(p, .08, .45))
    if u < 1:
        photo(d, cx + 30 * math.sin(u * 9), 530 + 500 * u, 1.0 - .25 * u, 944)
    else:
        photo(d, cx + 4 * math.sin(t * 3), 1050, .75, 944)
    lift = 60 * math.sin(math.pi * seg(p, .02, .5))
    rect_s(d, cx - 225, 795 - lift, cx + 225, 840 - lift, INK, 9, 1, BLUE, 945, 1.5)
    rect_s(d, 630, 560, 990, 900, INK, 8, 1, WHITE, 946, 1.5)
    d.rectangle([634, 564, 986, 650], fill=RED)
    tx(d, (810, 608), "bache din", 44, WHITE)
    n = 30 - int(29 * ease_io(seg(p, .45, .95)))
    tx(d, (810, 755), "%d" % n, 150, INK, "mono")
    tx(d, (810, 862), "(aksar ~30, app pe)", 32, GRAY, "ink")
    if p > .55:
        arrow_s(d, 570, 1110, 830, 990, GREEN, 12, seg(p, .55, .7), 947)
        pill(d, 790, 1160, "wapas le lo", 46, WHITE, GREEN, 948, back(seg(p, .65, .8)))
    pill(d, 540, 1400, "Recently Deleted", 50, INK, YEL, 949, back(seg(p, .3, .45)))


def v_free(img, d, t, dur):
    p = t / dur
    title(d, "Jagah: FREE", GREEN, 86)
    freed = p > .35
    normal_map(d, freed, t=t)
    if not freed:
        pill(d, 540, 1300, "index: photo.jpg yahan", 46, INK, YEL, 950)
    else:
        pill(d, 540, 1300, "index se naam kata", 46, INK, WHITE, 951, back(seg(p, .35, .48)))
    if p > .55:
        bx, by = sweep(t, 1.6)
        d = uv_beam(img, bx, by, 170 * max(.2, back(seg(p, .55, .66))))
        torch(d, bx, by, 45)
        pill(d, 540, 1400, "data abhi andar hi!", 52, WHITE, RED, 952, back(seg(p, .65, .78)))


def v_overwrite(img, d, t, dur):
    p = t / dur
    title(d, "Overwrite = likh diya upar", RED, 72)
    over = int(9 * seg(p, .15, .85))
    normal_map(d, True, over, t=t)
    bx, by = sweep(t, 1.5)
    d = uv_beam(img, bx, by, 165, over)
    torch(d, bx, by, 50)
    if over < 9:
        c, r = PHOTO_CELLS[over]
        x0, y0, x1, y1 = cell_box(c, r)
        u = (9 * seg(p, .15, .85)) % 1
        sx, sy = 930, 470
        x, y = sx + ((x0 + x1) / 2 - sx) * u, sy + ((y0 + y1) / 2 - sy) * u
        rect_s(d, x - 52, y - 52, x + 52, y + 52, INK, 6, 1, RED, 960, 1)
        tx(d, (x, y), "NEW", 36, WHITE, "mono")
    pill(d, 540, 1300, "naya video, app update...", 46, INK, WHITE, 961, back(seg(p, .1, .25)))
    rect_s(d, 130, 1375, 950, 1430, INK, 6, 1, WHITE, 962, 1)
    d.rectangle([137, 1382, 137 + 806 * over / 9, 1423], fill=RED)
    tx(d, (540, 1403), "%d / 9 block likhe gaye" % over, 34, INK, "mono")


def v_lock(img, d, t, dur):
    p = t / dur
    title(d, "Naya twist: taala!", PURPLE)
    normal_map(d, True, scramble=p > .3, t=t)
    k = back(seg(p, .08, .25))
    if k > .05:
        cx, cy = 540, 940
        d.arc([cx - 90 * k, cy - 210 * k, cx + 90 * k, cy - 20 * k], 180, 360, fill=INK, width=34)
        rect_s(d, cx - 140 * k, cy - 115 * k, cx + 140 * k, cy + 110 * k, INK, 10, 1, YEL, 970, 1.5)
        d.ellipse([cx - 28 * k, cy - 45 * k, cx + 28 * k, cy + 11 * k], fill=INK)
        d.rectangle([cx - 11 * k, cy - 5 * k, cx + 11 * k, cy + 60 * k], fill=INK)
    pill(d, 540, 1300, "encryption + storage cleanup", 46, INK, WHITE, 971, back(seg(p, .35, .5)))
    pill(d, 540, 1400, "recovery aksar namumkin", 52, WHITE, RED, 972, back(seg(p, .6, .74)))


def cloud(d, cx, cy, s, seed=980):
    parts = [(-150, 30, 100), (-50, -40, 130), (90, -10, 115), (170, 50, 80)]
    for x, y, r in parts:
        d.ellipse([cx + (x - r) * s - 8, cy + (y - r) * s - 8, cx + (x + r) * s + 8, cy + (y + r) * s + 8], fill=INK)
    d.rounded_rectangle([cx - 250 * s - 8, cy + 30 * s - 8, cx + 250 * s + 8, cy + 135 * s + 8], radius=50, fill=INK)
    for x, y, r in parts:
        d.ellipse([cx + (x - r) * s, cy + (y - r) * s, cx + (x + r) * s, cy + (y + r) * s], fill=(215, 235, 255))
    d.rounded_rectangle([cx - 250 * s, cy + 30 * s, cx + 250 * s, cy + 135 * s], radius=44, fill=(215, 235, 255))


def v_cloud(img, d, t, dur):
    p = t / dur
    title(d, "Doosri copy?", BLUE, 86)
    cloud(d, 540, 640 + 10 * math.sin(t * 2), 1.15)
    photo(d, 540, 650 + 10 * math.sin(t * 2), .85 * max(.2, back(seg(p, .25, .4))), 981)
    rect_s(d, 130, 960, 400, 1390, INK, 9, 1, WHITE, 982, 1.5)
    stroke(d, [(225, 990), (305, 990)], INK, 8)
    tx(d, (265, 1140), "delete", 46, RED)
    cross_s(d, 265, 1240, 55, RED, 15, seg(p, .05, .22))
    for i in range(14):
        u = i / 14
        x, y = 390 + 100 * u, 1000 - 200 * u
        if (i + int(t * 8)) % 3: d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=BLUE)
    for i, (lab, y, at) in enumerate((("cloud backup", 1000, .4), ("shared album", 1150, .55), ("bheji hui chat", 1300, .7))):
        pill(d, 730, y, lab, 46, INK, (YEL, WHITE, WHITE)[i], 983 + i, back(seg(p, at, at + .13)))


def v_sell(img, d, t, dur):
    p = t / dur
    title(d, "Bechne se pehle!", RED, 84)
    rows = [("backup le lo", "1", .05), ("accounts sign out", "2", .25), ("encryption check", "3", .45), ("factory reset", "4", .65)]
    for i, (lab, num, at) in enumerate(rows):
        y = 520 + i * 180
        k = back(seg(p, at, at + .12))
        if k <= .05: continue
        rect_s(d, 540 - 420 * k, y - 68, 540 + 420 * k, y + 68, INK, 7, 1, YEL if i >= 2 else WHITE, 990 + i, 1.5)
        if k < .9: continue
        d.ellipse([150, y - 42, 234, y + 42], fill=BLUE, outline=INK, width=5)
        tx(d, (192, y - 2), num, 46, WHITE, "mono")
        tx(d, (270, y), lab, 50, INK, "bold", "lm")
        check_s(d, 890, y, 34, GREEN, 15, seg(p, at + .1, at + .2))
    tx(d, (540, 1235), "(naye phones aksar pehle se encrypted)", 38, INK, "ink")
    pill(d, 540, 1365, "phir becho!", 54 + 3 * math.sin(t * 6), INK, ORANGE, 995, back(seg(p, .78, .9)))


def v_payoff(img, d, t, dur):
    p = t / dur
    title(d, "Photo ka safar", INK, 86)
    rows = [("1. BIN: wapas aa sakti", BLUE, .03), ("2. FREE: data reh sakta", ORANGE, .28), ("3. OVERWRITE: gayab", RED, .52)]
    for i, (lab, c, at) in enumerate(rows):
        y = 530 + i * 230
        k = back(seg(p, at, at + .13))
        if k <= .05: continue
        rect_s(d, 540 - 410 * k, y - 72 * k, 540 + 410 * k, y + 72 * k, INK, 8, 1, WHITE, 1000 + i, 1.5)
        tx(d, (540, y), lab, int(52 * k), c)
        if i < 2: arrow_s(d, 540, y + 90, 540, y + 148, INK, 10, seg(p, at + .14, at + .22), 1003 + i)
    pill(d, 540, 1190, "+ encryption = wapsi aur mushkil", 44, WHITE, PURPLE, 1006, back(seg(p, .68, .8)))
    pill(d, 540, 1330, "aur cloud copy alag!", 48, INK, YEL, 1007, back(seg(p, .76, .88)))
    if p > .72: confetti(d, t - .72 * dur)


def v_end(img, d, t, dur):
    tx(d, (540, 345), "Kal ka topic", 78, GRAY, "ink")
    tx(d, (540, 470), "Airplane mode", 90, RED)
    u = (t * .28) % 1
    for i in range(12):
        x = 140 + i * 68
        if x < 180 + 700 * u: d.line([(x, 800 - (x - 140) * .12), (x + 34, 796 - (x - 140) * .12)], fill=GRAY, width=9)
    x, y = 200 + 660 * u, 793 - (60 + 660 * u) * .12
    d.polygon([(x + 120, y), (x + 70, y - 24), (x + 10, y - 24), (x - 50, y - 120), (x - 85, y - 120), (x - 55, y - 22),
               (x - 105, y - 18), (x - 135, y - 60), (x - 155, y - 58), (x - 140, y + 5), (x - 105, y + 20),
               (x - 55, y + 22), (x - 85, y + 120), (x - 50, y + 120), (x + 10, y + 26), (x + 90, y + 22)], fill=BLUE, outline=INK)
    tx(d, (540, 1060), "sach mein kya", 62, INK)
    tx(d, (540, 1150), "band karta hai?", 62, GREEN)
    bs = 1 + .06 * math.sin(t * 8); w2, h2 = 320 * bs, 100 * bs
    d.rounded_rectangle([540 - w2 / 2, 1330 - h2 / 2, 540 + w2 / 2, 1330 + h2 / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1330), "follow", int(62 * bs), WHITE)


VIS = {"hook": v_hook, "question": v_question, "bin": v_bin, "free": v_free, "overwrite": v_overwrite,
       "lock": v_lock, "cloud": v_cloud, "sell": v_sell, "payoff": v_payoff, "end": v_end}
