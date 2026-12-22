"""Shared engine for the series "Tech You Can Actually See" (style B: whiteboard sketch).

Locked look for every episode: cream paper, black marker lines that boil, yellow highlighter,
red/blue marker accents, handwritten captions, punch-in zooms, Day badge, follow end card.
An episode only supplies scenes.json and a dict of visual functions (see day01 visuals.py).
"""
import json, math, random, re, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import imageio_ffmpeg

W, H, FPS = 1080, 1920, 30
FF = imageio_ffmpeg.get_ffmpeg_exe()
PAPER, INK = (251, 246, 233), (34, 34, 34)
YEL, RED, BLUE, GREEN, GRAY = (255, 228, 92), (232, 69, 60), (47, 125, 225), (40, 170, 100), (150, 146, 135)
G = {"boil": 0, "label": "Day 1"}
FD = "C:/Windows/Fonts/"
_f = {}

def F(size, kind="bold"):
    size = max(6, int(size)); k = (size, kind)
    if k not in _f:
        name = {"bold": "segoeprb", "reg": "segoepr", "ink": "Inkfree", "mono": "comicbd"}[kind]
        _f[k] = ImageFont.truetype(FD + name + ".ttf", size)
    return _f[k]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return 3 * x * x - 2 * x ** 3
def seg(p, a, b): return clamp((p - a) / (b - a))
def pop(t, t0, k=9.0): return 0.0 if t < t0 else math.exp(-(t - t0) * k)
def back(x):
    x = clamp(x); c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def tx(d, xy, s, size, fill=INK, kind="bold", anchor="mm"):
    d.text(xy, s, font=F(size, kind), fill=fill, anchor=anchor)

def _j(seed, i, amp):
    r = random.Random(seed * 7919 + i * 31 + G["boil"] * 104729)
    return r.uniform(-amp, amp), r.uniform(-amp, amp)

def dense(pts, step=14):
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        out += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n)]
    out.append(pts[-1]); return out

def stroke(d, pts, color=INK, w=8, prog=1.0, wob=2.2, seed=1):
    if prog <= 0: return
    dp = dense(pts)
    m = max(2, int(len(dp) * clamp(prog)) + 1)
    jp = [(x + _j(seed, i, wob)[0], y + _j(seed, i, wob)[1]) for i, (x, y) in enumerate(dp[:m])]
    d.line(jp, fill=color, width=w, joint="curve")
    for x, y in (jp[0], jp[-1]):
        d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=color)

def rect_s(d, x0, y0, x1, y1, color=INK, w=7, prog=1.0, fill=None, seed=3, wob=2.2):
    if fill and prog >= 0.5: d.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=fill)
    stroke(d, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0 - 1)], color, w, prog, wob, seed)

def ell_s(d, cx, cy, rx, ry, color=INK, w=7, prog=1.0, fill=None, seed=5, wob=2.0):
    if fill and prog >= 0.5: d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=fill)
    pts = [(cx + rx * math.cos(a / 40 * 6.4), cy + ry * math.sin(a / 40 * 6.4)) for a in range(41)]
    stroke(d, pts, color, w, prog, wob, seed)

def arrow_s(d, x0, y0, x1, y1, color=INK, w=8, prog=1.0, seed=7):
    stroke(d, [(x0, y0), (x1, y1)], color, w, prog, 2.0, seed)
    if prog > 0.95:
        a = math.atan2(y1 - y0, x1 - x0)
        for da in (2.6, -2.6):
            stroke(d, [(x1, y1), (x1 + 38 * math.cos(a + da), y1 + 38 * math.sin(a + da))], color, w, 1, 1.5, seed + 1)

def cross_s(d, cx, cy, r, color=RED, w=12, prog=1.0, seed=9):
    stroke(d, [(cx - r, cy - r), (cx + r, cy + r)], color, w, seg(prog, 0, .5), 2, seed)
    stroke(d, [(cx + r, cy - r), (cx - r, cy + r)], color, w, seg(prog, .5, 1), 2, seed + 1)

def check_s(d, cx, cy, r, color=GREEN, w=18, prog=1.0):
    stroke(d, [(cx - r, cy), (cx - r * .3, cy + r * .75), (cx + r, cy - r * .8)], color, w, prog, 2, 11)

def hl(img, box, color=YEL, alpha=200):
    x0, y0, x1, y1 = [int(v) for v in box]
    if x1 <= x0: return
    l = Image.new("RGBA", (x1 - x0, y1 - y0), color + (alpha,))
    img.paste(l.convert("RGB"), (x0, y0), l.split()[3])

def tag(label, size, color=YEL):
    w, h = int(size * 3.2), int(size * 1.9)
    l = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(l)
    d.rounded_rectangle([4, 4, w - 5, h - 5], radius=26, fill=color + (255,), outline=INK + (255,), width=7)
    d.ellipse([26, h / 2 - 13, 52, h / 2 + 13], fill=PAPER + (255,), outline=INK + (255,), width=4)
    d.text((w / 2 + 16, h / 2), label, font=F(size), fill=INK + (255,), anchor="mm")
    return l

def paste_rot(img, layer, c, ang, scale=1.0):
    if scale != 1.0: layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))))
    r = layer.rotate(ang, expand=True, resample=Image.BICUBIC)
    img.paste(r.convert("RGB"), (int(c[0] - r.width / 2), int(c[1] - r.height / 2)), r.split()[3])

def glow(img, x0, y0, x1, y1, color, blur=10, alpha=200):
    m = blur * 3; lw, lh = int(x1 - x0 + 2 * m), int(y1 - y0 + 2 * m)
    layer = Image.new("RGBA", (lw, lh), color + (0,))
    ImageDraw.Draw(layer).rectangle([m, m, m + (x1 - x0), m + (y1 - y0)], fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    img.paste(layer.convert("RGB"), (int(x0 - m), int(y0 - m)), layer.split()[3])

def clean(w): return re.sub(r"[^a-z']", "", w.lower())

# ---------------------------------------------------------------- timing
def audio_len(p):
    r = subprocess.run([FF, "-i", str(p)], capture_output=True, text=True)
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr)
    return int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])

def plan(root, scenes):
    A, t0, out = root / "audio", 0.0, []
    for sc in scenes:
        words = sc["text"].split()
        mp3, js = A / f"scene{sc['id']}.mp3", A / f"scene{sc['id']}.json"
        has = mp3.exists()
        wt = []
        if has:
            dur = audio_len(mp3) + 0.35
            if js.exists(): wt = json.loads(js.read_text(encoding="utf-8"))
            span = dur - 0.4
        else:
            dur = max(3.0, len(words) / 2.5 + 0.6); span = dur - 0.5
        if len(wt) == len(words):
            for w_, cap in zip(wt, words): w_["word"] = cap
        else:
            ws = [len(w) + (6 if w[-1] in ".?!:" else 2 if w[-1] == "," else 1) for w in words]
            tt, wt = (0.05 if has else 0.15), []
            for w, wg in zip(words, ws):
                L = span * wg / sum(ws); wt.append({"word": w, "start": tt, "end": tt + L}); tt += L
        out.append({"sc": sc, "start": t0, "dur": dur, "words": wt, "audio": mp3 if has else None})
        t0 += dur
    return out, t0

# ---------------------------------------------------------------- frame
def paper(t):
    img = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(img)
    for y in range(110, H, 70):
        for x in range(40, W, 70): d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(226, 219, 199))
    return img

def header(d):
    tx(d, (540, 58), "tech you can actually see", 40, INK, "ink")
    stroke(d, [(330, 86), (420, 80), (520, 88), (620, 80), (750, 86)], YEL, 10, 1, 1.5, 2)
    rect_s(d, 470, 108, 610, 168, INK, 5, 1, None, 4, 1.5)
    tx(d, (540, 140), G["label"], 44, INK)

import intro as INTRO

def confetti(d, t, seed=3):
    cols = [(232, 69, 60), (47, 125, 225), (255, 190, 40), (40, 170, 100), (200, 80, 200)]
    r = random.Random(seed)
    for i in range(60):
        x = r.uniform(0, W); sp = r.uniform(250, 600); y = r.uniform(-400, 0) + t * sp
        if 0 < y < H:
            a = t * r.uniform(2, 8) + i; w, h = 16, 9
            d.polygon([(x + w * math.cos(a), y + w * math.sin(a)), (x - h * math.sin(a), y + h * math.cos(a)),
                       (x - w * math.cos(a), y - w * math.sin(a)), (x + h * math.sin(a), y - h * math.cos(a))], fill=cols[i % 5])

def render_scene(pl, idx, total, ff, VIS, limit=None):
    sc, dur, words = pl["sc"], pl["dur"], pl["words"]
    emph = {clean(e) for e in sc.get("emphasis", [])}
    punches = [w["start"] for w in words if clean(w["word"]) in emph]
    n = limit or int(round(dur * FPS))
    chunks, c = [], []
    for w in words:
        wd = sum(F(88).getlength(x["word"]) + 36 for x in c + [w])
        if c and (wd > 860 or len(c) >= 3): chunks.append(c); c = []
        c.append(w)
    if c: chunks.append(c)
    for f in range(n):
        t = f / FPS; G["boil"] = int(t * 7)
        img = paper(t); d = ImageDraw.Draw(img)
        VIS[sc["visual"]](img, d, t, dur)
        p = t / dur
        s = (1.0 + 0.14 * ease_io(p)) if sc["zoom"] == "in" else (1.11 - 0.11 * ease_io(p))
        for pt in punches: s += 0.07 * pop(t, pt, 9)
        if t < 0.22: s += (0.22 - t) / 0.22 * 0.3
        dx = random.Random(f + idx * 999).uniform(-1, 1) * 5 * pop(t, 0, 10)
        w2, h2 = W / s, H / s; l, tp = max(0.0, min(W - w2, (W - w2) / 2 + dx)), (H - h2) / 2
        img = img.resize((W, H), Image.BILINEAR, box=(l, tp, l + w2, tp + h2))
        if t < 0.2: img = Image.blend(img, Image.new("RGB", (W, H), PAPER), 0.6 * (0.2 - t) / 0.2)
        d = ImageDraw.Draw(img); header(d)
        cur = next((c for c in chunks if t < c[-1]["end"] + 0.05), chunks[-1])
        if t >= cur[0]["start"] - 0.02:
            sizes = [F(88).getlength(w["word"]) + 36 for w in cur]
            vis = [(w, wd) for w, wd in zip(cur, sizes) if t >= w["start"] - 0.02]
            x = 540 - sum(sizes) / 2
            for w, wd in zip(cur, sizes):
                if t >= w["start"] - 0.02:
                    active = w["start"] <= t < w["end"] + 0.02
                    big = clean(w["word"]) in emph
                    k = 1 + (0.22 * pop(t, w["start"], 12) if active else 0)
                    if active: hl(img, (x + 2, 1500, x + wd - 2, 1625), YEL, 230)
                    ImageDraw.Draw(img).text((x + wd / 2, 1565), w["word"], font=F(int(88 * k)),
                                             fill=RED if (active and big) else INK, anchor="mm")
                x += wd
        d = ImageDraw.Draw(img)
        d.rectangle([0, H - 14, W * (pl["start"] + t) / total, H], fill=RED)
        ff.stdin.write(img.tobytes())

# ---------------------------------------------------------------- sound
SR = 44100
def mk_sfx(plans, total, out):
    buf = np.zeros(int((total + 1) * SR), dtype=np.float32); rng = np.random.default_rng(3)
    def add(t0, sig):
        i = int(t0 * SR); buf[i:i + len(sig)] += sig[:len(buf) - i]
    for pl in plans:
        if pl["sc"]["visual"] == "ident":
            mk = INTRO.marks(pl["words"], pl["dur"]); st0 = pl["start"]
            n = int(1.0 * SR); x = np.linspace(0, 1, n)
            add(st0, (np.convolve(rng.standard_normal(n), np.ones(12) / 12, mode="same") * x ** 3 * 0.3).astype(np.float32))
            m = int(1.2 * SR); tt = np.arange(m) / SR
            add(st0 + mk["eye"], ((np.sin(2 * np.pi * (70 - 35 * tt) * tt) * np.exp(-tt * 3.2) + 0.4 * rng.standard_normal(m) * np.exp(-tt * 9)) * 0.7).astype(np.float32))
            for key in ("tech", "actually", "see"):
                m2 = int(0.35 * SR); t2 = np.arange(m2) / SR
                add(st0 + mk[key], (np.sin(2 * np.pi * 110 * t2) * np.exp(-t2 * 12) * 0.6 + 0.25 * rng.standard_normal(m2) * np.exp(-t2 * 30)).astype(np.float32))
            n3 = int(0.7 * SR); x3 = np.linspace(0, 1, n3)
            add(st0 + mk["wipe"], (np.convolve(rng.standard_normal(n3), np.ones(30) / 30, mode="same") * np.sin(np.pi * x3) ** 2 * 0.5).astype(np.float32))
            continue
        n = int(0.3 * SR); x = np.linspace(0, 1, n)
        k = np.convolve(rng.standard_normal(n), np.ones(40) / 40, mode="same")
        add(pl["start"], (k * np.sin(np.pi * x) ** 2 * 0.5).astype(np.float32))
        em = {clean(e) for e in pl["sc"].get("emphasis", [])}
        for w in pl["words"]:
            if clean(w["word"]) in em:
                m = int(0.08 * SR); tt = np.arange(m) / SR
                add(pl["start"] + w["start"], (np.sin(2 * np.pi * 700 * tt) * np.exp(-tt * 40) * 0.3).astype(np.float32))
    for pl in plans:
        if pl["sc"]["visual"] == "beep":
            m = int(0.16 * SR); tt = np.arange(m) / SR
            b = np.sin(2 * np.pi * 2700 * tt) * np.minimum(1, (m - np.arange(m)) / 200) * 0.5
            add(pl["start"] + 0.55 * pl["dur"], b.astype(np.float32))
    pcm = (np.clip(buf, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(out), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(pcm.tobytes())

# ---------------------------------------------------------------- run
def run(root, VIS, name, HOSTFN=None):
    root = Path(root); OUT = root / "out"; OUT.mkdir(exist_ok=True)
    scenes = json.loads((root / "scenes.json").read_text(encoding="utf-8"))
    quick = "--quick" in sys.argv
    _m = re.search(r"(\d+)", root.name); G["label"] = "Day %d" % int(_m[1]) if _m else "Day 1"
    plans, total = plan(root, scenes)
    voiced = all(p["audio"] for p in plans)
    print("scenes:", [round(p["dur"], 1) for p in plans], "total %.1fs" % total, "voice:", voiced)
    mk_sfx(plans, total, OUT / "sfx.wav")
    vid = OUT / f"{name}_video_only.mp4"
    ff = subprocess.Popen([FF, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                           "-pix_fmt", "yuv420p", str(vid)], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    for i, pl in enumerate(plans):
        print("rendering scene", i + 1, flush=True)
        if pl["sc"]["visual"] == "ident":
            m = re.search(r"(\d+)", root.name); lab = "Day %d" % int(m[1]) if m else "Day 1"
            mk = INTRO.marks(pl["words"], pl["dur"])
            for f in range(6 if quick else int(round(pl["dur"] * FPS))):
                im = INTRO.frame(f / FPS, lab, mk)
                ImageDraw.Draw(im).rectangle([0, H - 14, W * (pl["start"] + f / FPS) / total, H], fill=RED)
                ff.stdin.write(im.tobytes())
        else:
            render_scene(pl, i, total, ff, VIS, 6 if quick else None)
    ff.stdin.close(); ff.wait()
    final = OUT / (f"{name}.mp4" if voiced else f"{name}_PREVIEW_no_voice.mp4")
    cmd = [FF, "-y", "-i", str(vid), "-i", str(OUT / "sfx.wav")]
    flt, labels = ["[1:a]volume=0.55[a1]"], ["[a1]"]
    if voiced:
        j = 0
        for pl in plans:
            if not pl["audio"]: continue
            cmd += ["-i", str(pl["audio"])]; ms = int(pl["start"] * 1000)
            flt.append(f"[{j + 2}:a]adelay={ms}|{ms},volume=1.6[v{j}]"); labels.append(f"[v{j}]"); j += 1
    flt.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=longest[a]")
    cmd += ["-filter_complex", ";".join(flt), "-map", "0:v", "-map", "[a]", "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k", "-shortest", str(final)]
    subprocess.run(cmd, check=True, stderr=subprocess.DEVNULL)
    print("done:", final)
