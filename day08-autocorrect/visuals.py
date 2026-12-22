"""Day 8 visuals: autocorrect / next-word prediction.
New technique: live typing animation - letters typed one by one on a drawn keyboard,
suggestion chips whose probability bars grow/shrink as you type, typo strike-through swap, slang chip pop-in."""
import math
from PIL import Image, ImageDraw
from engine import *

ROWS = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]
KX = [100, 144, 232]; KY = [1040, 1135, 1230]; KW = 88; KH = 80

def keypos(ch):
    for r, row in enumerate(ROWS):
        if ch in row: return KX[r] + 44 + row.index(ch) * KW, KY[r] + KH // 2
    return 540, KY[2] + KH + 55

def keyboard(d, hot=None, hotcol=YEL, marks=None):
    marks = marks or {}
    for r, row in enumerate(ROWS):
        for i, ch in enumerate(row):
            x = KX[r] + i * KW; y = KY[r]
            f = marks.get(ch, hotcol if ch == hot else (255, 255, 255))
            d.rounded_rectangle([x + 4, y, x + KW - 4, y + KH], radius=14, fill=f, outline=INK, width=4)
            tx(d, (x + KW / 2, y + KH / 2 - 2), ch, 42, INK, "mono")
    f = hotcol if hot == " " else (255, 255, 255)
    d.rounded_rectangle([330, KY[2] + KH + 15, 750, KY[2] + KH + 90], radius=14, fill=f, outline=INK, width=4)
    tx(d, (540, KY[2] + KH + 52), "space", 34, GRAY, "ink")

def typed(s, t, t0, cps=6.5):
    n = int(clamp((t - t0) * cps, 0, len(s)) // 1) if t >= t0 else 0
    return s[:n], (s[n - 1] if 0 < n <= len(s) and (t - t0) * cps - (n - 1) < 0.9 else None)

def textbox(d, s, t, y=560, col=INK, cursor=True, x0=110):
    rect_s(d, 80, y - 70, 1000, y + 70, INK, 7, 1, (255, 255, 255), 400, 2)
    tx(d, (x0, y), s, 64, col, "mono", "lm")
    if cursor and int(t * 2.5) % 2 == 0:
        w = int(F(64, "mono").getlength(s))
        d.rectangle([x0 + w + 4, y - 38, x0 + w + 10, y + 38], fill=BLUE)

def chip(d, cx, y, label, frac, hot=False, pk=1.0, seed=410, pct=True):
    if pk <= 0.02: return
    w = 290 * pk
    rect_s(d, cx - w / 2, y, cx + w / 2, y + 90, INK, 6, 1, YEL if hot else (255, 255, 255), seed, 1.5)
    tx(d, (cx, y + 45), label, int(48 * pk), INK, "mono")
    d.rectangle([cx - 135, y + 112, cx + 135, y + 142], fill=(235, 232, 220), outline=INK, width=3)
    if frac > 0.005: d.rectangle([cx - 135, y + 112, cx - 135 + 270 * clamp(frac), y + 142], fill=GREEN if hot else BLUE)
    if pct: tx(d, (cx, y + 185), "%d%%" % round(frac * 100), 46, GREEN if hot else INK, "mono")

def thought(d, x, y, w, h, s, size=44, col=INK):
    ell_s(d, x, y, w, h, INK, 6, 1, (255, 255, 255), 420, 1.5)
    tx(d, (x, y), s, size, col, "ink")

def lerp(a, b, k): return a + (b - a) * k
def rgb(a, b, k): return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))

# ------------------------------------------------------------------ scenes
def v_hook(img, d, t, dur):
    p = t / dur
    tx(d, (540, 300), "Agla word?", 100)
    hl(img, (150, 375, 930, 520), YEL, 230)
    tx(d, (540, 450), "dimaag vs keyboard", 70 * min(1, back(t * 3)), RED)
    s, hotc = typed("main ghar ", t, 0.4, 7)
    textbox(d, s, t, 610)
    if p > .38 and p <= .75:
        k = back(seg(p, .38, .5))
        thought(d, 300, 745, 170 * k, 55 * k, "ja...?", int(52 * k), BLUE)
        tx(d, (640, 745), "<- aapka dimaag", 40, BLUE, "ink")
    items = [("jaa", .70), ("aa", .20), ("pe", .10)]
    for i, (l, f) in enumerate(items):
        k = ease_out(seg(p, .52 + i * .06, .68 + i * .06))
        chip(d, 210 + i * 330, 800, l, f * k, i == 0 and p > .72, back(seg(p, .5 + i * .05, .6 + i * .05)), 430 + i, pct=k > .8)
    if p > .75: tx(d, (540, 745), "keyboard ne bhi wahi socha!", 54, GREEN)
    keyboard(d, hotc, YEL)

def v_question(img, d, t, dur):
    p = t / dur
    tx(d, (540, 310), "Teen sawaal", 100, RED)
    qs = [("1", "agla word", "kaun batata hai?", BLUE), ("2", "typo", "kaun sudharta hai?", RED), ("3", "mujhe", "kaise jaanta hai?", GREEN)]
    for i, (n, a, b, c) in enumerate(qs):
        k = back(seg(p, .1 + i * .25, .3 + i * .25))
        if k <= 0.02: continue
        y = 640 + i * 270
        rect_s(d, 90, y - 105 * k, 990, y + 105 * k, INK, 7, 1, (255, 255, 255), 440 + i, 2)
        d.ellipse([130, y - 60 * k, 130 + 120 * k, y + 60 * k], fill=c, outline=INK, width=5)
        tx(d, (190, y), n, int(70 * k), (255, 255, 255), "mono")
        tx(d, (600, y - 30), a, int(56 * k), c, "bold"); tx(d, (600, y + 38), b, int(44 * k), INK, "ink")
        tx(d, (930, y), "?", int(90 + 10 * math.sin(t * 6 + i)) if k > .9 else 0, c, "mono")

def v_corpus(img, d, t, dur):
    p = t / dur
    tx(d, (540, 310), "Arabon sentences", 84, RED)
    rect_s(d, 330, 470, 750, 700, INK, 8, 1, (225, 235, 250), 450, 2)
    tx(d, (540, 520), "bahut saara text", 42, BLUE, "ink")
    for i in range(5):
        q = (t * .9 + i / 5) % 1.0
        x = 120 + i * 200 + (540 - (120 + i * 200)) * q * .5; y = 395 + q * 50
        a = 1 - q
        d.rounded_rectangle([x - 50, y - 18, x + 50, y + 18], radius=6, fill=(255, 255, 255), outline=INK, width=3)
        stroke(d, [(x - 36, y), (x + 36, y)], GRAY, 3, 1, .8, 460 + i)
    n = int(7_800_000_000 * ease_out(clamp(p * 1.4)))
    tx(d, (540, 620), format(n, ","), 52, INK, "mono")
    tx(d, (540, 780), "'main ghar ___' ke baad kya?", 48, INK, "ink")
    rows = [("main ghar jaa", 7_000_000, GREEN, .7), ("main ghar aa", 2_000_000, BLUE, .2), ("main ghar pe", 1_000_000, BLUE, .1)]
    for i, (lab, v, c, rel) in enumerate(rows):
        y = 930 + i * 150
        k = ease_out(seg(p, .3 + i * .15, .6 + i * .15))
        tx(d, (100, y - 38), lab, 40, INK, "mono", "lm")
        rect_s(d, 100, y - 10, 980, y + 40, INK, 5, 1, (255, 255, 255), 470 + i, 1.5)
        d.rectangle([104, y - 6, 104 + 872 * rel / .7 * k, y + 36], fill=c)
        tx(d, (970, y - 38), format(int(v * k), ","), 38, c, "mono", "rm")
    if p > .8:
        k = back(seg(p, .8, .92))
        hl(img, (220, 1360, 860, 1450), YEL, 220); tx(d, (540, 1405), "'ja' jeet gaya!", int(62 * k), RED)

def v_chips(img, d, t, dur):
    p = t / dur
    tx(d, (540, 300), "Live probability", 84, RED)
    full = "main ghar a"
    s, hotc = typed(full, t, 0.3, 8)
    shown = s
    sw = p > .64
    if p > .8: shown = "main ghar aa"
    textbox(d, shown, t, 520)
    # phases: A (before 'a'): jaa70 aa20 pe10 ; B: aa 80 aaj 12 aur 8
    k = ease_io(seg(p, .56, .68))
    A = [("jaa", .70), ("aa", .20), ("pe", .10)]
    B = [("aa", .80), ("aaj", .12), ("aur", .08)]
    ready = ease_out(seg(p, .22, .4))
    for i in range(3):
        lab, f = (A[i] if not sw else B[i])
        fa, fb = A[i][1] * ready, B[i][1]
        frac = lerp(fa, fb, k) if p > .56 else fa
        hot = (i == 0 and p < .56 and p > .45) or (i == 0 and sw)
        pk = back(seg(p, .2 + i * .04, .3 + i * .04))
        if sw and p < .7: pk *= 0.9 + 0.1 * math.sin((p - .64) * 90)
        chip(d, 210 + i * 330, 720, lab, frac, hot, pk, 480 + i)
    tx(d, (540, 650), "type karte jao -> chips badalte hain", 40, GRAY, "ink")
    if p > .45 and p < .56:
        tx(d, (540, 985), "'a' type kiya...", 48, BLUE, "ink")
    if p > .66:
        arrow_s(d, 210, 1000, 210, 935, GREEN, 8, seg(p, .66, .76), 490)
        tx(d, (540, 985), "tap -> 'aa' likh gaya", 50, GREEN)
    keyboard(d, hotc if p < .56 else None)

def v_typo(img, d, t, dur):
    p = t / dur
    tx(d, (540, 300), "Typo ka jaadu", 88, RED)
    s, hotc = typed("teh", t, 0.3, 5)
    fixed = p > .66
    sp = p > .38
    base = s + (" " if sp else "")
    if not fixed:
        textbox(d, base, t, 540, RED if sp else INK)
        if sp:
            w = int(F(64, "mono").getlength("teh"))
            pts = [(110 + i * 12, 600 + 8 * math.sin(i * 1.4)) for i in range(int(w / 12) + 1)]
            stroke(d, pts, RED, 5, 1, .5, 500)
            kk = seg(p, .5, .62)
            stroke(d, [(100, 540), (110 + w + 10, 540)], RED, 9, kk, 1, 501)
    else:
        textbox(d, "", t, 540, INK, False)
        w = int(F(64, "mono").getlength("teh"))
        tx(d, (110, 540), "teh", 64, (190, 190, 190), "mono", "lm")
        stroke(d, [(100, 540), (110 + w + 10, 540)], RED, 9, 1, 1, 501)
        k = ease_out(seg(p, .66, .78))
        tx(d, (110, 540 - 90 * (1 - k)), "the", 64, GREEN, "mono", "lm")
        tx(d, (110 + w + 80 + 0, 540), "<-- fixed!", 40, GREEN, "ink", "lm") if p > .78 else None
        if p > .8: check_s(d, 900, 540, 36, GREEN, 14, seg(p, .8, .9))
    # dictionary panel
    rect_s(d, 120, 660, 960, 990, INK, 8, 1, (255, 252, 225), 510, 2)
    tx(d, (540, 705), "DICTIONARY", 50, BLUE)
    kk = seg(p, .3, .5)
    tx(d, (260, 800), "teh", 56, INK, "mono"); 
    if p > .4: cross_s(d, 460, 800, 28, RED, 12, seg(p, .4, .5)); tx(d, (640, 800), "nahi mila", 40, RED, "ink")
    tx(d, (260, 905), "the", 56, INK, "mono")
    if p > .55: check_s(d, 460, 905, 28, GREEN, 14, seg(p, .55, .66)); tx(d, (660, 905), "mil gaya!", 44, GREEN, "ink")
    keyboard(d, " " if (p > .36 and p < .5) else hotc)

def v_keymap(img, d, t, dur):
    p = t / dur
    tx(d, (540, 300), "Keys ki doori", 88, RED)
    s = "thr" if p < .62 else "the"
    textbox(d, s, t, 480, RED if p < .62 else GREEN, p < .62)
    rx, ry = keypos("r"); ex, ey = keypos("e"); px, py = keypos("p")
    pulse = 0.5 + 0.5 * math.sin(t * 7)
    marks = {"r": (255, 190, 185), "e": (190, 240, 205), "w": (225, 238, 255), "d": (225, 238, 255), "s": (225, 238, 255)}
    keyboard(d, None, marks=marks)
    if p > .15:
        kk = ease_out(seg(p, .15, .3))
        ell_s(d, rx, ry, 56 + 6 * pulse, 56 + 6 * pulse, RED, 7, kk, None, 520, 1)
        tx(d, (700, 915), "yahan daba", 44, RED, "ink")
        arrow_s(d, 640, 940, rx + 30, ry - 55, RED, 6, kk, 521)
    if p > .38:
        kk = seg(p, .38, .52)
        ell_s(d, ex, ey, 56, 56, GREEN, 7, kk, None, 522, 1)
        arrow_s(d, rx - 12, ry - 52, ex + 22, ey - 52, BLUE, 8, kk, 523)
        tx(d, (230, 915), "sirf 1 key door", 44, BLUE, "ink")
    if p > .5:
        tx(d, (540, 620), "e, w, d, s... sab paas-paas", 46, INK, "ink")
        tx(d, (540, 700), "'p' door hai - isliye nahi!", 46, GRAY, "ink")
        cross_s(d, px, py, 30, GRAY, 8, seg(p, .5, .6))
    if p > .62:
        hl(img, (300, 745, 780, 855), YEL, 140)
        tx(d, (540, 800), "thr  ->  the", 82, GREEN, "mono")

def v_learn(img, d, t, dur):
    p = t / dur
    tx(d, (540, 300), "Aap se seekhta", 86, RED)
    rect_s(d, 90, 440, 990, 1040, INK, 8, 1, (255, 252, 225), 530, 2)
    tx(d, (540, 490), "phone ki diary (sirf aapke phone mein)", 36, BLUE, "ink")
    words = [("bhai", .15), ("yaar", .3), ("Rohan", .45), ("jugaad", .6), ("chai-break", .75)]
    for i, (w, a) in enumerate(words):
        if p > a:
            k = back(seg(p, a, a + .08))
            y = 580 + i * 80
            tx(d, (150, y), "+", int(46 * k), GREEN, "mono", "lm")
            tx(d, (220, y), w, int(52 * k), INK, "mono", "lm")
            if i == 0 and p > .3: tx(d, (700, y), "x5 type kiya", 36, GRAY, "ink", "lm")
            if i == 2: tx(d, (700, y), "dost ka naam", 36, GRAY, "ink", "lm")
            if i == 3: tx(d, (700, y), "slang", 36, GRAY, "ink", "lm")
    s, _ = typed("kya hua ", t, 0.3, 8)
    textbox(d, s, t, 1130, INK, True)
    labels = ["bhai", "yaar", "Rohan"]
    for i, l in enumerate(labels):
        if i == 0:
            k = back(seg(p, .1, .25))
        else:
            k = back(seg(p, .8 + i * .03, .9 + i * .03))
        frac = [.55, .30, .15][i] if p > .8 else [.0, .0, .0][i]
        if i == 0: frac = [1.0 * (0.2 if p < .5 else .6)][0] * min(1, ease_out(seg(p, .1, .3)))
        chip(d, 210 + i * 330, 1200, l if p > .12 or i else "", frac if i == 0 else frac, i == 0 and p > .5, k if (i == 0 or p > .8) else 0, 540 + i, pct=False)
    if p > .45 and p < .8:
        pk = ease_out(seg(p, .45, .55))
        tx(d, (540, 1400), "NAYA chip pop-in!", int(48 * pk), RED)
    if p > .85:
        tx(d, (540, 1440), "aapki aadat = aapka keyboard", 44, GREEN, "ink")

def v_why(img, d, t, dur):
    p = t / dur
    tx(d, (540, 300), "Kyun kaam ka?", 88, GREEN)
    for i, (lab, c, dur_s, y) in enumerate([("bina help", RED, 1.0, 600), ("prediction ke saath", GREEN, 0.4, 900)]):
        tx(d, (100, y - 60), lab, 46, c, "ink", "lm")
        rect_s(d, 100, y - 20, 980, y + 60, INK, 6, 1, (255, 255, 255), 550 + i, 1.5)
        prog = clamp(p * 1.5 / dur_s) if True else 0
        prog = clamp((p - .1) * 1.7 / dur_s)
        d.rectangle([106, y - 14, 106 + 868 * prog, y + 54], fill=c)
        if prog >= 1:
            check_s(d, 940, y - 70, 30, GREEN, 12, 1) if i == 1 else None
            pass
    tx(d, (540, 420), "'namaste' type karna:", 44, GRAY, "ink")
    tx(d, (780, 540), "7 taps", 54, RED, "mono"); tx(d, (780, 840), "2-3 taps", 54, GREEN, "mono")
    if p > .55:
        k = back(seg(p, .55, .7))
        rect_s(d, 90, 1110, 990, 1340, INK, 7, 1, (255, 255, 255), 560, 2)
        tx(d, (540, 1170), "galti: 'teh' ->", int(46 * k), INK, "ink")
        tx(d, (540, 1260), "the  (apne aap!)", int(62 * k), GREEN, "mono")

def v_payoff(img, d, t, dur):
    p = t / dur
    items = [("text", 190, BLUE), ("probability", 540, RED), ("aadat", 890, GREEN)]
    for i, (lab, x, c) in enumerate(items):
        k = back(seg(p, .1 + i * .15, .25 + i * .15))
        if k > 0:
            rect_s(d, x - 150 * k, 520 - 85 * k, x + 150 * k, 520 + 85 * k, INK, 7, 1, (255, 255, 255), 570 + i)
            tx(d, (x, 520), lab, int(46 * k), c)
    for x, s in ((365, "+"), (715, "+")):
        if p > .4: tx(d, (x, 520), s, 70, GRAY)
    if p > .45: tx(d, (540, 690), "=", 90, GRAY)
    hl(img, (130, 790, 950, 970), YEL, 230)
    tx(d, (540, 880), "autocorrect", 100, INK)
    s, _ = typed("the", t, 1.0, 5)
    textbox(d, s, t, 1160, GREEN)
    for i, (l, f) in enumerate([("the", .8), ("this", .12), ("then", .08)]):
        chip(d, 210 + i * 330, 1260, l, f, i == 0, back(seg(p, .6 + i * .05, .7 + i * .05)), 580 + i, pct=False)
    if p > .5: confetti(d, t - .5 * dur)

def v_end(img, d, t, dur):
    tx(d, (540, 330), "Kal ka topic", 90, GRAY, "ink")
    cx, cy = 540, 770
    d.ellipse([cx - 190, cy - 190, cx + 190, cy + 190], fill=BLUE, outline=INK, width=8)
    for i in range(1, 4):
        r = 190 + ((t * 120 + i * 60) % 180)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=BLUE, width=4)
    stroke(d, [(cx - 60, cy - 90), (cx + 60, cy - 90), (cx - 60, cy), (cx + 60, cy), (cx - 60, cy + 90), (cx + 60, cy + 90)], (255, 255, 255), 24, 1, 1, 590)
    for i in range(9):
        h = 30 + 50 * abs(math.sin(t * 5 + i * .8))
        d.rectangle([250 + i * 66, 1060 - h, 250 + i * 66 + 34, 1060 + h], fill=RED)
    tx(d, (540, 1210), "Shazam gaana kaise pehchanta hai?", 46, INK)
    tx(d, (540, 1280), "sirf 5 second mein!", 50, RED)
    bs = 1 + 0.06 * math.sin(t * 8); w2, h2 = 320 * bs, 100 * bs
    d.rounded_rectangle([540 - w2 / 2, 1400 - h2 / 2, 540 + w2 / 2, 1400 + h2 / 2], radius=24, fill=RED, outline=INK, width=6)
    tx(d, (540, 1400), "follow", int(62 * bs), (255, 255, 255))

VIS = {"hook": v_hook, "question": v_question, "corpus": v_corpus, "chips": v_chips, "typo": v_typo,
       "keymap": v_keymap, "learn": v_learn, "why": v_why, "payoff": v_payoff, "end": v_end}
