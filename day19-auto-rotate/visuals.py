"""Day 19 visuals: how the screen auto-rotates.
New technique: tilting world. The hook rolls the whole drawn frame like a camera, and later a tilting phone
splits one gravity arrow live into X and Y bars."""
import math
from PIL import Image, ImageDraw
from engine import *

WHITE = (255, 255, 255)
DARK = (24, 26, 34)
SKY = (206, 232, 255)
PURPLE = (150, 90, 200)
ORANGE = (240, 150, 40)


def title(d, s, size=78, col=INK, y=360):
    while F(size).getlength(s) > 820: size -= 3
    tx(d, (540, y), s, size, col)


def pill(d, cx, cy, s, size=46, col=INK, fill=WHITE, seed=33, k=1.0):
    if k <= .05: return
    w = F(size).getlength(s) / 2 + 30
    rect_s(d, cx - w * k, cy - size * .85 * k, cx + w * k, cy + size * .85 * k, INK, 5, 1, fill, seed, 1.5)
    tx(d, (cx, cy), s, int(size * k), col)


def picture(ld, cx, cy, s):
    ld.ellipse([cx + 30 * s, cy - 80 * s, cx + 80 * s, cy - 30 * s], fill=YEL, outline=INK, width=4)
    ld.polygon([(cx - 95 * s, cy + 55 * s), (cx - 25 * s, cy - 45 * s), (cx + 40 * s, cy + 55 * s)], fill=GREEN, outline=INK)
    ld.polygon([(cx - 10 * s, cy + 55 * s), (cx + 45 * s, cy - 5 * s), (cx + 100 * s, cy + 55 * s)], fill=(30, 140, 85), outline=INK)


def phone(img, c, ang, ui=0, s=1.0):
    """Phone turned `ang` degrees clockwise; `ui` = how far the picture is turned back, so ui=ang keeps it upright."""
    lay = Image.new("RGBA", (640, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([190, 70, 450, 570], radius=38, fill=DARK, outline=INK, width=10)
    d.rounded_rectangle([207, 120, 433, 540], radius=12, fill=SKY)
    d.rounded_rectangle([285, 88, 355, 102], radius=6, fill=GRAY)
    pic = Image.new("RGBA", (222, 222), (0, 0, 0, 0)); picture(ImageDraw.Draw(pic), 111, 111, 1.0)
    pic = pic.rotate(ui, resample=Image.BICUBIC)
    lay.alpha_composite(pic, (209, 219))
    r = lay.rotate(-ang, resample=Image.BICUBIC)
    if s != 1.0: r = r.resize((int(640 * s), int(640 * s)))
    img.paste(r, (int(c[0] - r.width / 2), int(c[1] - r.height / 2)), r)
    return ImageDraw.Draw(img)


def bars(d, gx, gy, y=1110):
    """Live X / Y readout. gx, gy in m/s2 (magnitudes)."""
    for i, (n, v, c) in enumerate((("X", gx, RED), ("Y", gy, BLUE))):
        yy = y + i * 115
        tx(d, (130, yy), n, 70, c)
        rect_s(d, 200, yy - 38, 760, yy + 38, INK, 6, 1, WHITE, 400 + i, 1)
        d.rectangle([208, yy - 30, 208 + 544 * clamp(v / 9.8), yy + 30], fill=c)
        tx(d, (875, yy), "%.1f" % v, 62, INK, "mono")


def down(d, x, y0, y1, prog=1.0, label=True):
    arrow_s(d, x, y0, x, y1, ORANGE, 16, prog, 410)
    if label: tx(d, (x, y1 + 55), "gravity", 44, ORANGE, "ink")


def v_hook(img, d, t, dur):
    p = t / dur
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    # world roll (degrees): rock, snap a quarter turn, snap back
    roll = 16 * math.sin(t * 5) * seg(p, .05, .2) * (1 - seg(p, .35, .45))
    roll += 90 * back(seg(p, .45, .6)) - 90 * back(seg(p, .78, .9))
    tx(ld, (540, 500), "RUKO!", 140, RED)
    rect_s(ld, 190, 640, 890, 1150, INK, 9, 1, SKY, 420)
    picture(ld, 540, 900, 3.2)
    ld.rectangle([200, 1076, 880, 1140], fill=(150, 200, 120))
    stroke(ld, [(200, 1076), (880, 1076)], INK, 7, 1, 1.5, 421)
    tx(ld, (540, 1240), "duniya ghoom gayi!", 66, INK)
    lay = lay.rotate(-roll, center=(540, 900), resample=Image.BICUBIC)
    img.paste(lay, (0, 0), lay)


def v_question(img, d, t, dur):
    p = t / dur
    title(d, "Neeche kidhar hai?", 80, BLUE)
    a = 200 * math.sin(t * 1.9)
    d = phone(img, (540, 850), a, 0, 1.15)
    for i, (x, y) in enumerate(((540, 500), (940, 850), (540, 1230), (140, 850))):
        hot = int(t * 5) % 4 == i and p < .7
        k = back(seg(p, .08 + i * .08, .22 + i * .08))
        if k > .05: tx(d, (x, y), "?", int((150 if hot else 100) * k), RED if hot else GRAY, "mono")
    pill(d, 540, 1380, "phone ki aankhein to band hain!", 44, INK, YEL, 430, back(seg(p, .6, .75)))


def v_chip(img, d, t, dur):
    p = t / dur
    title(d, "Ek nanha chip", 84)
    d = phone(img, (330, 800), 0, 0, 1.1)
    k = ease_out(seg(p, .2, .45))
    if k > 0:
        d.rectangle([295, 930, 365, 1000], fill=DARK, outline=YEL, width=5)
        cx, cy, h = 330 + 420 * k, 965 - 100 * k, 40 + 175 * k
        stroke(d, [(365, 930), (cx - h, cy - h)], GRAY, 5, 1, 1, 440)
        stroke(d, [(365, 1000), (cx - h, cy + h)], GRAY, 5, 1, 1, 441)
        for i in range(5):
            y = cy - h * .7 + i * h * .35
            d.line([(cx - h - 30, y), (cx - h, y)], fill=INK, width=9)
            d.line([(cx + h, y), (cx + h + 30, y)], fill=INK, width=9)
        rect_s(d, cx - h, cy - h, cx + h, cy + h, INK, 9, 1, (60, 66, 84), 442)
        if k > .9:
            tx(d, (cx, cy - 25), "MEMS", 66, WHITE, "mono")
            tx(d, (cx, cy + 55), "chip", 50, YEL, "mono")
    pill(d, 540, 1240, "accelerometer", 76, WHITE, RED, 443, back(seg(p, .6, .75)))
    pill(d, 540, 1380, "(chaaval ke daane se bhi chhota)", 40, INK, WHITE, 444, back(seg(p, .75, .88)))


def spring(d, x0, y0, x1, y1, seed, n=10, amp=26):
    L = math.hypot(x1 - x0, y1 - y0) or 1
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    pts = [(x0, y0)]
    for i in range(1, n):
        s = amp if i % 2 else -amp
        pts.append((x0 + (x1 - x0) * i / n + nx * s, y0 + (y1 - y0) * i / n + ny * s))
    pts.append((x1, y1))
    stroke(d, pts, INK, 7, 1, .7, seed)


def v_spring(img, d, t, dur):
    p = t / dur
    title(d, "Spring pe latka wazan", 72, PURPLE)
    a = math.radians(38 * math.sin(t * 1.8) * seg(p, .15, .3))
    cx, cy = 480, 830
    R = lambda x, y: (cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a))
    box = [R(-280, -280), R(280, -280), R(280, 280), R(-280, 280)]
    d.polygon(box, fill=WHITE)
    stroke(d, box + [box[0]], INK, 10, 1, 1.2, 450)
    # mass hangs toward world "down", seen inside the tilted chip
    mx, my = cx - 25 * math.sin(a * 2), cy + 85 + 6 * math.sin(t * 9) * math.exp(-t)
    for i, (x, y) in enumerate(((-280, 0), (280, 0), (0, -280), (0, 280))):
        ax, ay = R(x, y)
        ux, uy = ax - mx, ay - my; L = math.hypot(ux, uy) or 1
        spring(d, ax, ay, mx + ux / L * 75, my + uy / L * 75, 451 + i)
    d.ellipse([mx - 85, my - 85, mx + 85, my + 85], fill=PURPLE, outline=INK, width=7)
    tx(d, (mx, my), "wazan", 42, WHITE)
    down(d, 940, 660, 960, seg(p, .35, .55))
    pill(d, 540, 1280, "chip ghoomega, gravity neeche hi", 40, INK, YEL, 460, back(seg(p, .55, .7)))
    pill(d, 540, 1385, "(samjhane wala sketch)", 34, GRAY, WHITE, 461, back(seg(p, .2, .34)))


def v_axes(img, d, t, dur):
    p = t / dur
    title(d, "Bas do number", 88)
    d = phone(img, (500, 750), 0, 0, 1.0)
    arrow_s(d, 340, 1040, 720, 1040, RED, 14, seg(p, .35, .55), 470)
    tx(d, (770, 1040), "X", 80, RED)
    arrow_s(d, 280, 990, 280, 500, BLUE, 14, seg(p, .55, .75), 471)
    tx(d, (210, 540), "Y", 80, BLUE)
    for i, (s, c, yy) in enumerate((("X = daayen-baayen", RED, 1180), ("Y = upar-neeche", BLUE, 1320))):
        pill(d, 540, yy, s, 56, WHITE, c, 472 + i, back(seg(p, .4 + i * .2, .54 + i * .2)))


def tilt_scene(img, d, t, ang, ui, head, col, seed):
    title(d, head, 76, col)
    d = phone(img, (500, 780), ang, ui, 1.05)
    down(d, 920, 620, 900)
    a = math.radians(ang)
    wob = .12 * math.sin(t * 13)
    bars(d, abs(9.8 * math.sin(a)) + abs(wob), abs(9.8 * math.cos(a)) - abs(wob))
    return d


def v_portrait(img, d, t, dur):
    p = t / dur
    ang = 16 * math.sin(t * 3) * (1 - seg(p, .55, .75))
    d = tilt_scene(img, d, t, ang, 0, "Seedha = Y bada", BLUE, 480)
    pill(d, 540, 1345, "portrait (khadi screen)", 46, WHITE, BLUE, 481, back(seg(p, .6, .75)))


def v_landscape(img, d, t, dur):
    p = t / dur
    ang = 90 * ease_io(seg(p, .08, .45))
    ui = 90 * back(seg(p, .6, .76))
    d = tilt_scene(img, d, t, ang, ui, "Aada = X bada", RED, 490)
    if p > .62: pill(d, 540, 1345, "landscape! picture ghoomi", 46, WHITE, RED, 491, back(seg(p, .62, .77)))


def v_flat(img, d, t, dur):
    p = t / dur
    title(d, "Table pe leta?", 84, PURPLE)
    k = ease_io(seg(p, .08, .4))
    stroke(d, [(80, 960), (1000, 960)], INK, 14, 1, 1, 500)
    for x in (150, 930):
        stroke(d, [(x, 960), (x, 1070)], INK, 14, 1, 1, 501)
    # phone tipping from upright to lying flat (drawn in perspective)
    top = 500 + 390 * k
    quad = [(400 - 90 * k, top), (680 + 90 * k, top), (680 + 40 * k, 950), (400 - 40 * k, 950)]
    d.polygon(quad, fill=DARK)
    stroke(d, quad + [quad[0]], INK, 9, 1, 1, 502)
    inner = [(quad[0][0] + 22, top + 12), (quad[1][0] - 22, top + 12), (quad[2][0] - 18, 938), (quad[3][0] + 18, 938)]
    d.polygon(inner, fill=SKY)
    down(d, 930, 560, 800, 1, False)
    tx(d, (790, 500), "gravity seedha Z mein", 46, INK, "ink")
    if p > .5:
        for i, (x, y) in enumerate(((220, 700), (330, 560), (750, 680))):
            tx(d, (x, y + 20 * math.sin(t * 6 + i)), "?", int(120 * max(.2, back(seg(p, .5 + i * .07, .65 + i * .07)))), RED, "mono")
    bars(d, 9.8 * (1 - k) * .1 + .2 * abs(math.sin(t * 9)), 9.8 * (1 - k) + .3 * abs(math.sin(t * 7)))
    pill(d, 540, 1345, "aksar pehla wala hi rakhta hai", 40, INK, YEL, 503, back(seg(p, .72, .85)))


def v_payoff(img, d, t, dur):
    p = t / dur
    title(d, "Poora formula", 82)
    for i, (s, c, y, at) in enumerate((("gravity neeche kheenche", ORANGE, 520, 0), ("chip: X aur Y padhe", PURPLE, 760, .2),
                                       ("sahi screen!", GREEN, 1000, .45))):
        k = back(seg(p, at, at + .14))
        if k <= .05: continue
        rect_s(d, 540 - 390 * k, y - 75 * k, 540 + 390 * k, y + 75 * k, INK, 8, 1, WHITE, 510 + i)
        tx(d, (540, y), s, int(56 * k), c)
        if i: arrow_s(d, 540, y - 162, 540, y - 90, RED, 10, seg(p, at, at + .1), 520 + i)
    pill(d, 540, 1270, "rotation lock ON = nahi ghoomega", 40, INK, YEL, 525, back(seg(p, .65, .8)))
    if p > .55: confetti(d, t - .55 * dur)


def v_end(img, d, t, dur):
    p = t / dur
    tx(d, (540, 350), "Kal ka topic", 80, GRAY, "ink")
    tx(d, (540, 470), "Phone compass", 92, RED)
    cx, cy = 540, 830
    ell_s(d, cx, cy, 260, 260, INK, 11, 1, WHITE, 530)
    for s, x, y in (("N", 0, -200), ("E", 200, 0), ("S", 0, 200), ("W", -200, 0)):
        tx(d, (cx + x, cy + y), s, 58, RED if s == "N" else INK, "mono")
    a = math.radians(140 * math.exp(-t * .9) * math.cos(t * 5) + 4 * math.sin(t * 9))
    ux, uy = math.sin(a), -math.cos(a)
    for sg, c in ((1, RED), (-1, GRAY)):
        d.polygon([(cx + sg * ux * 160, cy + sg * uy * 160), (cx - uy * 34, cy + ux * 34), (cx + uy * 34, cy - ux * 34)], fill=c, outline=INK)
    d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=INK)
    tx(d, (540, 1180), "north kaise dhoondhta hai?", 58, INK)
    bs = 1 + .06 * math.sin(t * 8); w2, h2 = 320 * bs, 100 * bs
    d.rounded_rectangle([540 - w2 / 2, 1330 - h2 / 2, 540 + w2 / 2, 1330 + h2 / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1330), "follow", int(62 * bs), WHITE)


VIS = {"hook": v_hook, "question": v_question, "chip": v_chip, "spring": v_spring, "axes": v_axes,
       "portrait": v_portrait, "landscape": v_landscape, "flat": v_flat, "payoff": v_payoff, "end": v_end}
