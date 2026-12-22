"""Day 6 visuals: live order tracking.
New technique: animated top-down map - rider dot gliding along a route with a trail, GPS rings,
data packets travelling rider -> server -> your phone, and jumpy-vs-smooth interpolation."""
import math
from PIL import Image, ImageDraw
from engine import *

MAPBG = (236, 244, 228); ROAD = (255, 255, 255); ROADE = (205, 200, 185)

def route_pos(pts, u):
    L = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    s = clamp(u) * sum(L)
    for (a, b), l in zip(zip(pts, pts[1:]), L):
        if s <= l: k = s / l; return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
        s -= l
    return pts[-1]

def route_upto(pts, u, n=40):
    return [route_pos(pts, u * i / n) for i in range(n + 1)]

def house(d, x, y, s=1.0):
    d.polygon([(x - 45 * s, y - 5 * s), (x, y - 50 * s), (x + 45 * s, y - 5 * s)], fill=RED, outline=INK)
    d.rectangle([x - 32 * s, y - 5 * s, x + 32 * s, y + 38 * s], fill=(255, 255, 255), outline=INK, width=5)
    d.rectangle([x - 8 * s, y + 12 * s, x + 8 * s, y + 38 * s], fill=YEL, outline=INK, width=3)

def dot(d, x, y, t, r=22, col=BLUE):
    q = (t * 1.3) % 1
    d.ellipse([x - r - 40 * q, y - r - 40 * q, x + r + 40 * q, y + r + 40 * q], outline=col, width=4)
    d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=(255, 255, 255), width=6)

def mapbox(d, box, route, seed=1):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=18, fill=MAPBG, outline=INK, width=7)
    # decorative roads
    for i, xx in enumerate(range(int(x0) + 90, int(x1) - 40, 190)):
        d.line([(xx, y0 + 8), (xx, y1 - 8)], fill=ROADE, width=30); d.line([(xx, y0 + 8), (xx, y1 - 8)], fill=ROAD, width=20)
    for i, yy in enumerate(range(int(y0) + 90, int(y1) - 40, 170)):
        d.line([(x0 + 8, yy), (x1 - 8, yy)], fill=ROADE, width=30); d.line([(x0 + 8, yy), (x1 - 8, yy)], fill=ROAD, width=20)
    d.line(route, fill=(150, 190, 250), width=16, joint="curve")

def packet_line(d, pts, t, speed=0.45, n=3, col=RED, off=0.0, r=13):
    for i in range(n):
        q = (t * speed + i / n + off) % 1.0
        x, y = route_pos(pts, q)
        d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=INK, width=3)

def phone(d, cx, cy, w, h, seed=200, fill=(255, 255, 255)):
    rect_s(d, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, INK, 8, 1, (255, 255, 255), seed, 2)
    d.rounded_rectangle([cx - w / 2 + 16, cy - h / 2 + 30, cx + w / 2 - 16, cy + h / 2 - 30], radius=10, fill=fill)

def sat(d, x, y, t, seed=10):
    a = math.sin(t * 2) * 0.1
    d.rectangle([x - 90, y - 18, x - 30, y + 18], fill=BLUE, outline=INK, width=5)
    d.rectangle([x + 30, y - 18, x + 90, y + 18], fill=BLUE, outline=INK, width=5)
    d.rounded_rectangle([x - 32, y - 32, x + 32, y + 32], radius=10, fill=(240, 240, 240), outline=INK, width=6)
    d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=YEL, outline=INK, width=3)

def box(d, cx, cy, w, h, label, col=INK, fill=(255, 255, 255), size=44, seed=20):
    rect_s(d, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, col, 8, 1, fill, seed, 2)
    tx(d, (cx, cy), label, size, col)

# one shared route in a map box
BOX = (90, 470, 990, 1130)
ROUTE = [(170, 1040), (170, 800), (470, 800), (470, 630), (830, 630)]
HOME = (880, 590)

def ping_u(t, per=0.9, total=7.0, start=0.0):
    """last ping & next ping route params at time t"""
    k = int((t - start) / per); step = per / total
    return clamp(k * step), clamp((k + 1) * step), ((t - start) % per) / per

# ---------------------------------------------------------------- scenes
def v_hook(img, d, t, dur):
    tx(d, (540, 320), "Bhaiya jaldi aao!", 92, RED)
    hl(img, (160, 395, 920, 440), YEL, 200)
    mapbox(d, BOX, ROUTE)
    house(d, *HOME)
    u = clamp(t / dur * 1.05)
    d.line(route_upto(ROUTE, u), fill=BLUE, width=9)
    x, y = route_pos(ROUTE, u)
    dot(d, x, y, t)
    tx(d, (300, 905), "rider", 44, BLUE, "ink")
    tx(d, (880, 700), "aap", 44, RED, "ink")
    if t > 1.2:
        k = back(seg(t, 1.2, 1.8))
        tx(d, (540, 1250), "chhota dot = 2 min door?", int(54 * k), INK, "ink")
    if t > 2.6: tx(d, (540, 1350), "par ye dot chalta kaise hai?", 56, RED, "ink")

def v_question(img, d, t, dur):
    tx(d, (540, 330), "Location kaise?", 96, RED)
    phone(d, 200, 900, 190, 330, 210, (230, 240, 255)); tx(d, (200, 1110), "rider", 44, BLUE, "ink")
    phone(d, 880, 900, 190, 330, 211, MAPBG); tx(d, (880, 1110), "aap", 44, RED, "ink")
    dot(d, 880, 900, t, 14)
    for i in range(5):
        q = (t * 0.9 + i / 5) % 1
        x = 310 + q * 460; y = 900 + 80 * math.sin(q * 6.3 + t * 2)
        d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=YEL, outline=INK, width=3)
    tx(d, (540, 800), "?", 190 + int(14 * math.sin(t * 6)), BLUE)
    tx(d, (540, 1300), "beech mein kya hota hai?", 54, INK, "ink")

def v_gps(img, d, t, dur):
    p = t / dur
    tx(d, (540, 320), "GPS = satellites", 92, RED)
    sx = [220, 540, 860]
    rx, ry = 540, 1060
    for i, x in enumerate(sx):
        sat(d, x, 560 + 30 * math.sin(t * 2 + i), t)
        k = (t * 0.8 + i / 3) % 1
        for j in range(3):
            q = (k + j / 3) % 1
            px = x + (rx - x) * q; py = 600 + (ry - 600) * q
            r = 8 + 8 * q
            d.ellipse([px - r, py - r, px + r, py + r], outline=BLUE, width=4)
    tx(d, (320, 460), "signal", 40, BLUE, "ink")
    # rider phone
    phone(d, rx, ry, 190, 300, 220, (230, 240, 255))
    dot(d, rx, ry + 10, t, 14)
    for i in range(3):
        q = (t * 0.7 + i / 3) % 1
        d.ellipse([rx - 60 - 140 * q, ry - 60 - 140 * q, rx + 60 + 140 * q, ry + 60 + 140 * q], outline=GREEN, width=max(2, int(6 * (1 - q))))
    tx(d, (540, 1300), "rider ka phone", 46, INK, "ink")
    if p > .5:
        k = back(seg(p, .5, .7))
        hl(img, (230, 1360, 850, 1440), YEL, 230)
        tx(d, (540, 1400), "lat 12.97, long 77.59", int(48 * k), INK, "mono")

def v_send(img, d, t, dur):
    tx(d, (540, 320), "Har kuch second", 92, RED)
    A = (190, 900); S = (540, 900); B = (890, 900)
    phone(d, *A, 170, 280, 230, (230, 240, 255)); tx(d, (A[0], 1090), "rider", 42, BLUE, "ink")
    box(d, S[0], S[1], 190, 160, "server", INK, YEL, 44, 231)
    phone(d, *B, 170, 280, 232, MAPBG); tx(d, (B[0], 1090), "aapka app", 42, RED, "ink")
    arrow_s(d, 290, 900, 440, 900, INK, 8, 1, 233); arrow_s(d, 650, 900, 790, 900, INK, 8, 1, 234)
    cyc = (t * 0.55) % 1
    # packet: rider -> server -> app (one data packet every ~1.8s)
    pts = [(290, 900), (440, 900), (440, 900), (650, 900), (790, 900)]
    q = cyc
    x, y = route_pos([(290, 900), (440, 900)], seg(q, 0, .4)) if q < .5 else route_pos([(650, 900), (790, 900)], seg(q, .6, 1))
    if .4 < q < .6: x, y = S[0], S[1] - 100 - 20 * math.sin((q - .4) * 15)
    if q < .4 or q > .6 or True:
        d.rounded_rectangle([x - 22, y - 16, x + 22, y + 16], radius=6, fill=RED, outline=INK, width=4)
        tx(d, (x, y), "@", 24, (255, 255, 255))
    tx(d, (540, 710), "packet", 40, RED, "ink")
    # ping timer
    cx, cy = 540, 1270
    d.ellipse([cx - 80, cy - 80, cx + 80, cy + 80], fill=(255, 255, 255), outline=INK, width=7)
    tt = (t % 2.0) / 2.0
    d.pieslice([cx - 70, cy - 70, cx + 70, cy + 70], -90, -90 + 360 * tt, fill=YEL)
    tx(d, (cx, cy), "%ds" % (int(tt * 4) + 1), 52, INK)
    tx(d, (cx + 250, cy), "ping!" if tt < .12 else "wait...", 50, GREEN if tt < .12 else GRAY, "ink")

def v_jump(img, d, t, dur):
    tx(d, (540, 320), "Dot kood gaya!", 92, RED)
    mapbox(d, BOX, ROUTE); house(d, *HOME)
    a, b, f = ping_u(t)
    for k in range(1, 8):
        px, py = route_pos(ROUTE, k / 7)
        if k / 7 <= b + 1e-6 and k / 7 > 0.0:
            d.ellipse([px - 12, py - 12, px + 12, py + 12], fill=(255, 255, 255), outline=RED, width=4)
    x, y = route_pos(ROUTE, a)
    dot(d, x, y, t, 22, BLUE)
    if f < 0.15:
        tx(d, (x, y - 70), "TAP!", 50, RED)
        px, py = route_pos(ROUTE, max(0, a - 1 / 7))
        arrow_s(d, px, py, x, y, RED, 5, 1, 303)
    tx(d, (540, 1260), "ping ping ping", 54, RED, "ink")
    tx(d, (540, 1350), "beech ka raasta kaun dikhaye?", 48, INK, "ink")

def v_smooth(img, d, t, dur):
    tx(d, (540, 310), "Interpolation", 90, GREEN)
    bx1 = (90, 420, 990, 810); bx2 = (90, 880, 990, 1270)
    r1 = [(150, 760), (400, 760), (400, 560), (700, 560), (700, 500), (940, 500)]
    r2 = [(150, 1220), (400, 1220), (400, 1020), (700, 1020), (700, 960), (940, 960)]
    for bx, r in ((bx1, r1), (bx2, r2)):
        d.rounded_rectangle(bx, radius=18, fill=MAPBG, outline=INK, width=7)
        d.line(r, fill=(150, 190, 250), width=14, joint="curve")
    a, b, f = ping_u(t, 0.9, 5.0)
    tlim = 5.0
    x1, y1 = route_pos(r1, a)
    uu = a + (b - a) * ease_io(clamp(f * 1.2))
    x2, y2 = route_pos(r2, uu)
    for k in range(1, 6):
        for r in (r1, r2):
            if k / 5.0 <= b + 1e-6:
                px, py = route_pos(r, k / 5); d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=(255, 255, 255), outline=GRAY, width=3)
    dot(d, x1, y1, t, 20, RED); 
    d.line(route_upto(r2, uu), fill=GREEN, width=9)
    dot(d, x2, y2, t, 20, GREEN)
    tx(d, (780, 450), "jhatka", 44, RED, "ink"); tx(d, (780, 910), "smooth", 44, GREEN, "ink")
    cross_s(d, 900, 760, 28, RED, 10, seg(t, 0.8, 1.3)); check_s(d, 900, 1220, 30, GREEN, 12, seg(t, 1.3, 1.9))
    tx(d, (540, 1380), "2 points ke beech = guess", 50, INK, "ink")

def v_eta(img, d, t, dur):
    p = t / dur
    tx(d, (540, 320), "ETA kaise?", 96, RED)
    mapbox(d, BOX, ROUTE); house(d, *HOME)
    # traffic segment
    seg_pts = [route_pos(ROUTE, 0.35 + 0.18 * i / 10) for i in range(11)]
    d.line(seg_pts, fill=RED, width=14, joint="curve")
    tx(d, (320, 735), "traffic", 40, RED, "ink")
    u = clamp(0.1 + p * 0.5)
    d.line(route_upto(ROUTE, u), fill=BLUE, width=9)
    x, y = route_pos(ROUTE, u); dot(d, x, y, t)
    mins = max(1, int(round(12 - 9 * p)))
    k = 1 + 0.05 * math.sin(t * 6)
    bw, bh = 330 * k, 120 * k
    d.rounded_rectangle([540 - bw / 2, 1260 - bh / 2, 540 + bw / 2, 1260 + bh / 2], radius=30, fill=YEL, outline=INK, width=7)
    tx(d, (540, 1260), "%d min" % mins, int(72 * k), INK)
    tx(d, (540, 1380), "distance + speed + traffic", 46, INK, "ink")

def v_why(img, d, t, dur):
    p = t / dur
    tx(d, (540, 320), "Call ki zaroorat nahi", 80, RED)
    phone(d, 300, 900, 280, 480, 240, MAPBG)
    dot(d, 300, 880, t, 16)
    tx(d, (300, 1000), "arriving: 1 min", 36, INK, "ink")
    # door
    d.rectangle([700, 740, 900, 1090], fill=(190, 140, 90), outline=INK, width=8)
    d.ellipse([870 - 14, 920 - 14, 870, 920], fill=YEL, outline=INK, width=3)
    open_k = ease_io(seg(p, .55, .8))
    if open_k > 0:
        d.polygon([(700, 740), (700 + 200 * (1 - .6 * open_k), 740 + 20 * open_k), (700 + 200 * (1 - .6 * open_k), 1090 - 20 * open_k), (700, 1090)], fill=(120, 80, 50), outline=INK)
    arrow_s(d, 460, 900, 680, 900, BLUE, 8, seg(p, .1, .35), 241)
    tx(d, (540, 1200), "darwaza khola, khana mila", 48, GREEN, "ink") if p > .7 else None
    # crossed phone call
    tx(d, (540, 520), "\"kahan ho bhaiya?\"", 50, GRAY, "ink")
    cross_s(d, 540, 520, 60, RED, 12, seg(p, .2, .4)) if False else None
    if p > .25: stroke(d, [(130, 500), (950, 545)], RED, 9, seg(p, .25, .45), 2, 242)

def v_payoff(img, d, t, dur):
    p = t / dur
    items = [("GPS", 190), ("server", 540), ("smooth", 890)]
    for i, (lab, x) in enumerate(items):
        k = back(seg(p, .08 + i * .13, .22 + i * .13))
        if k > 0:
            rect_s(d, x - 140 * k, 480 - 80 * k, x + 140 * k, 480 + 80 * k, INK, 7, 1, (255, 255, 255), 250 + i)
            tx(d, (x, 480), lab, int(50 * k), RED if i == 2 else INK)
    for x, s in ((365, "+"), (715, "+")):
        if p > .4: tx(d, (x, 480), s, 70, GRAY)
    tx(d, (540, 660), "=", 80, GRAY)
    bx = (150, 760, 930, 1230)
    d.rounded_rectangle(bx, radius=18, fill=MAPBG, outline=INK, width=7)
    rt = [(220, 1160), (220, 960), (560, 960), (560, 840), (860, 840)]
    d.line(rt, fill=(150, 190, 250), width=14, joint="curve")
    u = (t * 0.25) % 1.0
    d.line(route_upto(rt, u), fill=BLUE, width=8)
    x, y = route_pos(rt, u); dot(d, x, y, t)
    hl(img, (170, 1290, 910, 1390), YEL, 230)
    tx(d, (540, 1340), "live dot = magic nahi!", 60, INK)
    if p > .5: confetti(d, t - .5 * dur)

def v_end(img, d, t, dur):
    tx(d, (540, 330), "Kal ka topic", 90, GRAY, "ink")
    cx, cy = 540, 790
    sh = 8 * math.sin(t * 30)
    phone(d, cx + sh, cy, 320, 540, 260, (255, 240, 240))
    tx(d, (cx + sh, cy - 100), "Unknown", 50, RED, "ink")
    tx(d, (cx + sh, cy - 30), "+91 9XXXX", 44, INK, "mono")
    d.ellipse([cx - 120 + sh, cy + 90, cx - 40 + sh, cy + 170], fill=GREEN, outline=INK, width=5)
    d.ellipse([cx + 40 + sh, cy + 90, cx + 120 + sh, cy + 170], fill=RED, outline=INK, width=5)
    for i in range(3):
        q = (t * 1.2 + i / 3) % 1
        d.arc([cx - 230 - 60 * q, cy - 330 - 60 * q, cx + 230 + 60 * q, cy + 330 + 60 * q], 200, 250, fill=RED, width=6)
        d.arc([cx - 230 - 60 * q, cy - 330 - 60 * q, cx + 230 + 60 * q, cy + 330 + 60 * q], 290, 340, fill=RED, width=6)
    tx(d, (540, 1130), "Spam caller ko number kaise mila?", 46, INK)
    bs = 1 + 0.06 * math.sin(t * 8); w2, h2 = 320 * bs, 100 * bs
    d.rounded_rectangle([540 - w2 / 2, 1270 - h2 / 2, 540 + w2 / 2, 1270 + h2 / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1270), "follow", int(62 * bs), (255, 255, 255))

VIS = {"hook": v_hook, "question": v_question, "gps": v_gps, "send": v_send, "jump": v_jump,
       "smooth": v_smooth, "eta": v_eta, "why": v_why, "payoff": v_payoff, "end": v_end}
