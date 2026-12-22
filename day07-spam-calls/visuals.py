"""Day 7 visuals: how spam callers get your number.
New technique: DATA JOURNEY conveyor - number sticker travels through stations and duplicates; spinning random-dial counter."""
import math, random
from PIL import Image, ImageDraw
from engine import *

def phone(d, cx, cy, w, h, seed=400, fill=(40, 44, 60)):
    rect_s(d, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, INK, 9, 1, (255, 255, 255), seed, 2)
    d.rounded_rectangle([cx - w / 2 + 20, cy - h / 2 + 40, cx + w / 2 - 20, cy + h / 2 - 40], radius=12, fill=fill)
    d.rounded_rectangle([cx - 28, cy - h / 2 + 14, cx + 28, cy - h / 2 + 26], radius=6, fill=INK)

def sticker(d, x, y, s=1.0, col=YEL, label="98XXX XXXXX"):
    w, h = 250 * s, 70 * s
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], radius=int(18 * s), fill=col, outline=INK, width=max(3, int(5 * s)))
    tx(d, (x, y), label, int(34 * s), INK, "ink")

def station(d, cx, cy, label, icon, seed, w=300, h=230, hot=0.0):
    rect_s(d, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, INK, 7, 1, (255, 255, 255) if hot < .5 else (255, 240, 225), seed, 2)
    tx(d, (cx, cy + h / 2 - 34), label, 36, INK, "ink")
    icon(d, cx, cy - 25)

def ic_form(d, x, y):
    rect_s(d, x - 70, y - 60, x + 70, y + 50, INK, 5, 1, (245, 248, 255), 7)
    for i in range(3):
        d.line([(x - 50, y - 30 + i * 28), (x + 50 - i * 12, y - 30 + i * 28)], fill=BLUE, width=6)
def ic_list(d, x, y):
    for i in range(4):
        d.line([(x - 70, y - 50 + i * 30), (x + 70, y - 50 + i * 30)], fill=INK, width=5)
        d.ellipse([x - 82, y - 56 + i * 30, x - 70, y - 44 + i * 30], fill=RED)
def ic_call(d, x, y):
    for i in range(3):
        d.ellipse([x - 70 + i * 50, y - 30, x - 30 + i * 50, y + 10], outline=INK, width=5, fill=(230, 235, 245))
        d.rectangle([x - 62 + i * 50, y + 10, x - 38 + i * 50, y + 40], outline=INK, width=4)
    d.arc([x - 40, y - 85, x + 40, y - 25], 200, 340, fill=RED, width=6)

PATH = [(150, 700), (540, 700), (930, 700)]
def conveyor(d, y, t, x0=70, x1=1010):
    d.rectangle([x0, y, x1, y + 26], fill=(200, 196, 185), outline=INK, width=4)
    for x in range(int(x0 + (t * 90) % 40), x1, 40): d.line([(x, y + 4), (x - 14, y + 22)], fill=INK, width=3)

def title(d, a, b, tcol=RED):
    tx(d, (540, 305), a, 84); tx(d, (540, 410), b, 76, tcol)

def v_hook(img, d, t, dur):
    tx(d, (540, 300), "Anjaan number,", 86)
    hl(img, (130, 385, 950, 545), YEL, 230)
    tx(d, (540, 465), "tumhara naam bola!", 88 * min(1, back(t * 3)), RED)
    sh = 10 * math.sin(t * 40) if (t % 1.2) < .8 else 0
    cx, cy = 540, 930
    phone(d, cx + sh, cy, 380, 660, 410, (30, 34, 50))
    tx(d, (cx + sh, cy - 160), "Unknown", 56, (255, 255, 255), "ink")
    tx(d, (cx + sh, cy - 90), "+91 XXXXX XXXXX", 36, (200, 205, 220), "ink")
    d.ellipse([cx - 55 + sh, cy - 10, cx + 55 + sh, cy + 100], fill=GREEN, outline=INK, width=5)
    tx(d, (cx + sh, cy + 45), "call", 36, (255, 255, 255), "ink")
    for i in range(3):
        r = 40 + ((t * 1.5 + i / 3) % 1) * 150
        d.arc([cx - 260 - r, cy - 220 - r, cx - 260 + r, cy - 220 + r], 0, 360, fill=RED, width=5) if r < 170 else None
    if t > 1.6:
        k = back(seg(t, 1.6, 2.2))
        w = 640 * k; yy = 1300 + 6 * math.sin(t * 3)
        d.rounded_rectangle([540 - w / 2, yy - 50, 540 + w / 2, yy + 50], radius=24, fill=YEL, outline=INK, width=5)
        if k > .6: tx(d, (540, yy), "Hello, [tumhara naam]!", int(42 * k), INK, "ink")
    if t > 3.0:
        k = back(seg(t, 3.0, 3.6)); tx(d, (540, 1390), "number kisi ko diya hi nahi?!", int(46 * k), BLUE, "ink")

def v_question(img, d, t, dur):
    tx(d, (540, 305), "Number nikla", 88); hl(img, (110, 385, 970, 545), YEL, 230)
    tx(d, (540, 465), "kahan se?", 100 * min(1, back(t * 3)), RED)
    phone(d, 220, 1000, 240, 420, 420)
    tx(d, (220, 1000), "mera\nnumber", 40, (255, 255, 255), "ink")
    d.ellipse([760, 800, 960, 1000], outline=INK, width=7, fill=(255, 255, 255)); tx(d, (860, 900), "???", 90, RED)
    for i in range(5):
        q = (t * .8 + i / 5) % 1.0; x = 360 + q * 380; y = 1000 - 90 * math.sin(q * math.pi)
        sticker(d, x, y, .4, YEL, "")
    tx(d, (540, 1250), "darwaze pe kisne bataya?", 54, INK, "ink")
    tx(d, (540, 1340), "chalo, safar follow karte hain", 44, BLUE, "ink")

def v_forms(img, d, t, dur):
    p = t / dur
    title(d, "Pehla station:", "FORM")
    conveyor(d, 960, t)
    station(d, 300, 770, "free app / dukaan", ic_form, 430, 360, 250)
    tx(d, (770, 770), "contest, bill,\nwifi login", 42, GRAY, "ink")
    k = ease_io(seg(p, .15, .6))
    sx = 180 + 380 * k
    sticker(d, sx, 1100 - 130 * (1 - ease_out(seg(p, .1, .3))) * 0 + 0, 1.0)
    d.rectangle([0, 0, 0, 0])
    tx(d, (540, 1250), "number daala = number gaya", 54, RED, "ink")
    if p > .65:
        tx(d, (790, 1170), "aage...", 44, BLUE, "ink")
    for i, (a, b) in enumerate([(140, 1360), (540, 1360), (900, 1360)]):
        pass

def v_broker(img, d, t, dur):
    p = t / dur
    title(d, "Doosra station:", "DATA BROKER")
    conveyor(d, 960, t)
    station(d, 270, 760, "form", ic_form, 440, 300, 230)
    station(d, 800, 760, "number list", ic_list, 441, 320, 230, 1)
    k = ease_io(seg(p, .1, .55))
    sx = 170 + 420 * k
    sticker(d, sx, 1105, 1.0)
    arrow_s(d, 430, 760, 640, 760, BLUE, 9, seg(p, .1, .35), 442)
    n = int(1 + 5 * ease_out(seg(p, .5, .9)))
    for i in range(n):
        c = i % 3; r = i // 3
        sticker(d, 640 + c * 130 * 0 + (i % 2) * 20 + 160, 1090 + 0, 0.0)
    for i in range(n):
        sticker(d, 790 + (i % 2) * 28, 840 + i * 0 + 0, 0.0)
    # list rows fill
    for i in range(n):
        sticker(d, 800, 1170 + i * 52 * 0, 0.0)
    for i in range(6):
        if i < n: sticker(d, 810, 1190 + (i % 3) * 78 + 0, .55, YEL if i else (255, 200, 80)) if False else None
    for i in range(min(n, 6)):
        c, r = i % 2, i // 2
        sticker(d, 700 + c * 190, 1190 + r * 70, .62)
    tx(d, (540, 1400), "list ban gayi... aur bik gayi!", 52, RED, "ink")
    if p > .6:
        cash = tag("Rs", 46, GREEN); paste_rot(img, cash, (800, 600), 8 * math.sin(t * 4), 1.0)

def v_callcentre(img, d, t, dur):
    p = t / dur
    title(d, "Teesra station:", "CALL CENTRE")
    conveyor(d, 960, t)
    station(d, 270, 760, "number list", ic_list, 450, 300, 230)
    station(d, 800, 760, "telemarketer", ic_call, 451, 340, 230, 1)
    arrow_s(d, 430, 760, 620, 760, BLUE, 9, seg(p, .05, .3), 452)
    k = ease_io(seg(p, .05, .5)); sticker(d, 170 + 420 * k, 1105, 1.0)
    n = int(1 + 11 * ease_out(seg(p, .4, .95)))
    for i in range(min(n, 12)):
        c, r = i % 4, i // 4
        a = back(seg(p, .4 + i * .04, .5 + i * .04))
        sticker(d, 180 + c * 235, 1190 + r * 62, .52 * min(1, a), YEL)
    tx(d, (540, 1400), f"copy x{n}", 70, RED)
    if p > .7:
        phone(d, 940, 1005, 100, 170, 453, (50, 50, 70))

def v_random(img, d, t, dur):
    p = t / dur
    title(d, "Ya phir...", "RANDOM DIAL")
    rect_s(d, 120, 560, 960, 760, INK, 8, 1, (255, 255, 255), 460)
    rnd = random.Random(int(t * 18))
    digs = "".join(str(rnd.randint(0, 9)) for _ in range(10))
    lock = p > .72
    if lock: digs = "9876543210"[::-1] if False else "XXXXXXXXXX"
    tx(d, (540, 660), ("+91 " + digs), 84, RED if lock else INK, "mono")
    tx(d, (540, 820), "computer har combination try karta hai" if not lock else "lag gaya! ring ho gayi", 42, BLUE if not lock else GREEN, "ink")
    # slot columns
    for i in range(10):
        x = 170 + i * 82
        for j in range(3):
            y = 940 + j * 70 - (t * 120 * (1 + i * .1)) % 70
            dig = str((i * 3 + j + int(t * 6)) % 10)
            if 905 < y < 1130: tx(d, (x, y), dig, 56, GRAY, "mono")
    d.rectangle([110, 985, 970, 1065], outline=RED, width=6)
    phone(d, 270, 1260, 130, 200, 461, (40, 44, 60)); phone(d, 540, 1260, 130, 200, 462, (40, 44, 60)); phone(d, 810, 1260, 130, 200, 463, (40, 44, 60))
    if lock:
        d.rounded_rectangle([780 - 70, 1320 - 50, 780 + 120, 1320 + 50], 0, fill=None)
        for i in range(3): d.arc([840 + i * 22, 1160 - i * 4, 900 + i * 22, 1220 + i * 4], -50, 50, fill=RED, width=6)
    tx(d, (540, 1400), "sab ko lagate jao, jo uthaye...", 46, INK, "ink")

def v_otp(img, d, t, dur):
    p = t / dur
    title(d, "Sabse bada rule:", "OTP KISI KO NAHI", RED)
    phone(d, 330, 1010, 330, 560, 470, (235, 245, 255))
    tx(d, (330, 880), "Bank OTP", 40, GRAY, "ink")
    for i in range(6):
        d.rounded_rectangle([200 + i * 44, 960, 236 + i * 44, 1020], radius=8, fill=(255, 255, 255), outline=INK, width=3)
        tx(d, (218 + i * 44, 990), "*", 40, INK, "mono")
    tx(d, (330, 1120), "sirf tumhare liye", 36, GREEN, "ink")
    k = back(seg(p, .2, .45)); l = tag("Main bank se...", int(40 * k), YEL) if k > .05 else None
    if l: paste_rot(img, l, (770, 880), 4, 1.0)
    d.ellipse([650, 960, 890, 1200], outline=INK, width=6, fill=(255, 230, 230))
    tx(d, (770, 1080), "scammer", 44, RED, "ink")
    if p > .4:
        arrow_s(d, 500, 990, 650, 1040, RED, 8, seg(p, .4, .6), 471); cross_s(d, 575, 1000, 36, RED, 16, seg(p, .55, .75))
    if p > .7:
        k = back(seg(p, .7, .85)); sx = tag("STOP", int(80 * k), RED) if k > .05 else None
        if sx: paste_rot(img, sx, (540, 1360), -5, 1.0)

def v_shield(img, d, t, dur):
    p = t / dur
    title(d, "Safe habits:", "SHIELD ON", GREEN)
    cx, cy = 300, 960
    pts = [(cx, cy - 190), (cx + 170, cy - 130), (cx + 150, cy + 60), (cx, cy + 200), (cx - 150, cy + 60), (cx - 170, cy - 130)]
    d.polygon(pts, fill=(215, 245, 225), outline=INK, width=8)
    tx(d, (cx, cy - 40), "spam\nblock", 56, GREEN)
    if p > .15: check_s(d, cx, cy + 100, 50, GREEN, 18, seg(p, .15, .35))
    for i in range(3):
        q = (t * .7 + i / 3) % 1.0
        sticker(d, 780 - q * 300 * 0, 760 + i * 0, 0.0)
        x = 960 - q * 520; y = 760 + i * 170 * 0 + 70 * i
        d.rounded_rectangle([x - 40, y - 24, x + 40, y + 24], radius=10, fill=(255, 210, 210), outline=RED, width=4)
        tx(d, (x, y), "spam", 26, RED, "ink")
    rect_s(d, 560, 960, 980, 1240, INK, 7, 1, (255, 255, 255), 480)
    tx(d, (770, 1010), "form mein:", 38, INK, "ink")
    tx(d, (770, 1090), "ye field zaroori?", 40, BLUE, "ink")
    d.rounded_rectangle([620, 1140, 920, 1200], radius=10, outline=GRAY, width=4)
    if p > .5:
        k = ease_out(seg(p, .5, .8)); d.line([(620, 1170), (620 + 300 * k, 1170)], fill=RED, width=7)
        tx(d, (770, 1280), "chhod do", 40, RED, "ink")
    tx(d, (540, 1390), "sochkar number do", 52, INK, "ink")

def v_payoff(img, d, t, dur):
    p = t / dur
    items = [("FORM", ic_form, 190), ("LIST", ic_list, 540), ("CALL", ic_call, 890)]
    for i, (lab, ic, x) in enumerate(items):
        k = back(seg(p, .08 + i * .15, .24 + i * .15))
        if k > 0:
            rect_s(d, x - 150 * k, 560 - 115 * k, x + 150 * k, 560 + 115 * k, INK, 7, 1, (255, 255, 255), 490 + i)
            if k > .8: ic(d, x, 535); tx(d, (x, 625), lab, 40, RED if i == 2 else INK, "ink")
        if i < 2 and p > .3 + i * .15: arrow_s(d, x + 160, 560, x + 215, 560, BLUE, 8, seg(p, .3 + i * .15, .42 + i * .15), 495 + i)
    conveyor(d, 740, t)
    k = (p * 1.6) % 1.0
    sticker(d, 150 + 780 * k, 675, 0.8)
    hl(img, (130, 920, 950, 1090), YEL, 230)
    tx(d, (540, 1005), "number ki yatra!", 84, INK)
    tx(d, (540, 1220), "OTP mat do  |  spam block  |  form soch ke", 40, GREEN, "ink")
    if p > .45: confetti(d, t - .45 * dur)

def v_end(img, d, t, dur):
    tx(d, (540, 330), "Kal ka topic", 90, GRAY, "ink")
    phone(d, 540, 800, 340, 580, 500, (245, 248, 255))
    ks = ["Ho", "la", "mera", "kal", "kha"]
    tx(d, (540, 700), "Aaj main ghar j", 40, INK, "ink")
    sug = ["jaa", "jaunga", "jaata"]
    for i, s in enumerate(sug):
        on = int(t * 1.5) % 3 == i
        d.rounded_rectangle([335 + i * 125, 790, 445 + i * 125, 850], radius=14, fill=YEL if on else (232, 236, 245), outline=INK, width=4)
        tx(d, (390 + i * 125, 820), s, 30, INK, "ink")
    for r in range(3):
        for c in range(7):
            d.rounded_rectangle([385 - 90 + c * 40 - 40 + 40, 900 + r * 50, 385 - 90 + c * 40 + 30 + 40, 940 + r * 50], radius=6, fill=(220, 224, 235), outline=INK, width=2)
    tx(d, (540, 1160), "Agla word kaun batata hai?", 52, INK)
    bs = 1 + 0.06 * math.sin(t * 8); w2, h2 = 320 * bs, 100 * bs
    d.rounded_rectangle([540 - w2 / 2, 1300 - h2 / 2, 540 + w2 / 2, 1300 + h2 / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1300), "follow", int(62 * bs), (255, 255, 255))

VIS = {"hook": v_hook, "question": v_question, "forms": v_forms, "broker": v_broker, "callcentre": v_callcentre,
       "random": v_random, "otp": v_otp, "shield": v_shield, "payoff": v_payoff, "end": v_end}
