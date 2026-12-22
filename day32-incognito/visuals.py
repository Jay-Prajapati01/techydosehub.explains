"""Day 32 visuals: what incognito does not hide.
New technique: roaming x-ray lens that reveals a hidden layer under the 'clean' phone."""
import math
from PIL import Image, ImageDraw
from engine import *

WHITE = (255, 255, 255)
DARK = (38, 40, 52)


def title(d, s, size=76, col=INK, y=375):
    while F(size).getlength(s) > 820: size -= 3
    tx(d, (540, y), s, size, col)


def pill(d, cx, cy, s, size=44, col=INK, fill=WHITE, k=1.0, seed=33):
    if k <= .05: return
    size = int(size * min(k, 1.15))
    w = F(size).getlength(s) / 2 + 28
    rect_s(d, cx - w, cy - size * .85, cx + w, cy + size * .85, INK, 5, 1, fill, seed, 1.5)
    tx(d, (cx, cy), s, size, col)


def spy(d, cx, cy, r=60, fill=DARK):
    """incognito hat and glasses doodle"""
    d.polygon([(cx - r, cy - r * .2), (cx - r * .6, cy - r * 1.3), (cx + r * .6, cy - r * 1.3), (cx + r, cy - r * .2)], fill=fill)
    d.line([cx - r * 1.5, cy - r * .2, cx + r * 1.5, cy - r * .2], fill=fill, width=int(r * .22))
    for s in (-1, 1):
        x = cx + s * r * .55
        d.ellipse([x - r * .42, cy + r * .1, x + r * .42, cy + r * .94], outline=fill, width=int(r * .16))
    d.line([cx - r * .15, cy + r * .45, cx + r * .15, cy + r * .45], fill=fill, width=int(r * .14))


def eye(d, cx, cy, t, col=RED):
    d.ellipse([cx - 60, cy - 34, cx + 60, cy + 34], fill=WHITE, outline=INK, width=6)
    x = cx + 22 * math.sin(t * 3 + cx)
    d.ellipse([x - 22, cy - 22, x + 22, cy + 22], fill=col, outline=INK, width=4)


def server(d, cx, cy, lab, col):
    for i in range(3):
        rect_s(d, cx - 140, cy - 120 + i * 82, cx + 140, cy - 52 + i * 82, INK, 7, 1, WHITE, 60 + i)
        d.ellipse([cx + 85, cy - 100 + i * 82, cx + 111, cy - 74 + i * 82], fill=col)


def packets(d, x0, y0, x1, y1, t, col=BLUE, n=4):
    for i in range(n):
        u = (t * .7 + i / n) % 1
        x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        d.rounded_rectangle([x - 26, y - 18, x + 26, y + 18], radius=8, fill=col, outline=INK, width=4)


def phone(d, cx, y0, y1, fill=WHITE):
    d.rounded_rectangle([cx - 150, y0, cx + 150, y1], radius=44, fill=fill, outline=INK, width=9)


def v_hook(img, d, t, dur):
    p = t / dur
    title(d, "INCOGNITO = gayab?", 80)
    d.rounded_rectangle([170, 470, 910, 1180], radius=50, fill=DARK, outline=INK, width=9)
    spy(d, 540, 800, 120, (215, 218, 230))
    tx(d, (540, 1060), "koi nahi dekh raha...?", 44, (215, 218, 230), "ink")
    # lens sweeps and shows eyes that were there all along
    lx, ly = 540 + 250 * math.sin(t * 2.2), 800 + 90 * math.cos(t * 3.1)
    hid = img.copy(); hd = ImageDraw.Draw(hid)
    hd.rectangle([180, 480, 900, 1170], fill=(255, 236, 190))
    for x, y in [(x, y) for x in (270, 405, 540, 675, 810) for y in (600, 700, 800, 900, 1000, 1100)]:
        eye(hd, x, y, t)
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).ellipse([lx - 140, ly - 140, lx + 140, ly + 140], fill=255)
    img.paste(hid, (0, 0), m); d = ImageDraw.Draw(img)
    d.ellipse([lx - 140, ly - 140, lx + 140, ly + 140], outline=INK, width=16)
    d.line([lx + 98, ly + 98, lx + 190, ly + 190], fill=INK, width=30)
    pill(d, 540, 1320, "3 log dekh sakte hain!", 56, WHITE, RED, back(seg(p, .4, .56)))


def v_question(img, d, t, dur):
    p = t / dur
    title(d, "Chhupata KYA? Kisse?", 76)
    spy(d, 540, 850, 130)
    for i, (x, y) in enumerate(((240, 600), (840, 600), (240, 1150), (840, 1150))):
        k = back(seg(p, .1 + i * .13, .25 + i * .13))
        if k > .05: tx(d, (x, y + 14 * math.sin(t * 4 + i)), "?", int(170 * k), (BLUE, RED, GREEN, INK)[i])
    pill(d, 540, 1330, "chalo x-ray karein", 52, INK, YEL, back(seg(p, .6, .75)))


def v_clean(img, d, t, dur):
    p = t / dur
    title(d, "Tab band = phone saaf", 74)
    phone(d, 540, 480, 1220)
    close = seg(p, .25, .4)
    if close < 1:
        o = 900 * ease_io(close)
        rect_s(d, 420 + o * .4, 520 - o * .1, 660 + o * .4, 590, INK, 6, 1, DARK, 3)
        tx(d, (540 + o * .4, 555 - o * .1), "tab  x", 38, WHITE)
    for i, s in enumerate(("history", "cookies", "search")):
        k = seg(p, .4 + i * .12, .56 + i * .12)
        y = 700 + i * 150
        if k < 1:
            pill(d, 540 + 700 * ease_io(k), y - 60 * k, s, 52, INK, YEL)
        else:
            check_s(d, 540, y, 45, GREEN, 16)
    pill(d, 540, 1345, "sirf IS device se", 50, WHITE, GREEN, back(seg(p, .75, .88)))


def _sees(d, t, p, head, lab, col, note):
    title(d, head, 74)
    phone(d, 540, 1010, 1370)
    spy(d, 540, 1190, 70)
    server(d, 540, 640, lab, col)
    packets(d, 540, 1000, 540, 790, t)
    eye(d, 270, 640, t, col); eye(d, 810, 640, t, col)
    pill(d, 540, 470, lab, 44, WHITE, col)
    pill(d, 540, 890, note, 44, INK, YEL, back(seg(p, .4, .55)))


def v_website(img, d, t, dur):
    _sees(d, t, t / dur, "1. Website", "website", RED, "visit dikh gayi!")


def v_network(img, d, t, dur):
    _sees(d, t, t / dur, "2. Office / school", "network admin", BLUE, "site dikh sakti hai")


def v_isp(img, d, t, dur):
    _sees(d, t, t / dur, "3. Internet company", "ISP", GREEN, "isko bhi!")


def v_stay(img, d, t, dur):
    p = t / dur
    title(d, "Ye yahin rehte hain!", 76)
    rect_s(d, 130, 560, 520, 1180, INK, 8, 1, WHITE, 11)
    tx(d, (325, 630), "Downloads", 48, BLUE)
    y = 700 + 320 * ease_out(seg(p, .05, .45))
    rect_s(d, 255, y - 30, 395, y + 130, INK, 6, 1, (210, 230, 255), 12)
    arrow_s(d, 325, y, 325, y + 90, BLUE, 12)
    rect_s(d, 570, 560, 950, 1180, INK, 8, 1, WHITE, 13)
    tx(d, (760, 630), "Bookmarks", 48, RED)
    for i in range(3):
        k = back(seg(p, .2 + i * .14, .34 + i * .14))
        if k > .05:
            cy, h = 760 + i * 135, 50 * k
            d.polygon([(720, cy - h), (800, cy - h), (800, cy + h), (760, cy + h * .4), (720, cy + h)], fill=RED, outline=INK)
    pill(d, 540, 1320, "tab band hone ke baad bhi", 48, INK, YEL, back(seg(p, .42, .55)))


def v_login(img, d, t, dur):
    p = t / dur
    title(d, "Login = pehchaan!", 80)
    rect_s(d, 190, 500, 890, 1180, INK, 9, 1, WHITE, 14)
    tx(d, (540, 580), "koi bhi site", 46, GRAY)
    spy(d, 540, 760, 90)
    s = "apna_naam"; n = int(len(s) * seg(p, .1, .5))
    rect_s(d, 280, 920, 800, 1010, INK, 6, 1, (240, 240, 240), 15)
    tx(d, (540, 965), s[:n] + ("|" if int(t * 4) % 2 else " "), 48, INK, "mono")
    pill(d, 540, 1095, "LOGIN", 48, WHITE, BLUE)
    k = back(seg(p, .55, .7))
    if k > .05:
        pill(d, 540, 1310, "Site: pehchan liya!", 56, WHITE, RED, k)


def v_payoff(img, d, t, dur):
    p = t / dur
    title(d, "Safai, gayab nahi", 80)
    for x, head, col, rows, mark in ((300, "chhupta", GREEN, ("history", "cookies"), check_s),
                                     (780, "dikhta", RED, ("website", "network", "ISP"), None)):
        rect_s(d, x - 215, 500, x + 215, 1220, INK, 8, 1, WHITE, int(x) % 50)
        pill(d, x, 575, head, 50, WHITE, col)
        for i, s in enumerate(rows):
            k = back(seg(p, .08 + i * .13 + (.2 if x > 500 else 0), .22 + i * .13 + (.2 if x > 500 else 0)))
            if k > .05: tx(d, (x, 720 + i * 170), s, int(52 * k), INK)
            if k >= .9:
                if x < 500: check_s(d, x, 800 + i * 170, 30, GREEN, 11)
                else: eye(d, x, 800 + i * 170, t)
    pill(d, 540, 1340, "incognito = phone ki safai", 48, INK, YEL, back(seg(p, .42, .55)))


def v_end(img, d, t, dur):
    p = t / dur
    tx(d, (540, 375), "Kal ka topic", 76, GRAY, "ink")
    title(d, "Ads peecha kyun?", 84, BLUE, 500)
    x = 190 + (t * 300) % 700
    spy(d, x + 40 if x < 800 else 840, 850, 75)
    bx = x - 220 if x > 410 else 190
    rect_s(d, bx - 70, 800, bx + 100, 920, INK, 7, 1, YEL, 21)
    tx(d, (bx + 15, 860), "AD", 62, RED)
    tx(d, (540, 1100), "har app mein wahi cheez?", 48, INK)
    s = 1 + .06 * math.sin(t * 8)
    d.rounded_rectangle([540 - 160 * s, 1310 - 50 * s, 540 + 160 * s, 1310 + 50 * s], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1310), "follow", int(62 * s), WHITE)


VIS = {"hook": v_hook, "question": v_question, "clean": v_clean, "website": v_website, "network": v_network,
       "isp": v_isp, "stay": v_stay, "login": v_login, "payoff": v_payoff, "end": v_end}
