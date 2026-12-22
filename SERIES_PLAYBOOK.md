# Series Playbook: "Tech You Can Actually See"

Handoff document for another AI agent. Read it fully before making or changing any episode.
Project root: `C:\Users\Jay\Desktop\Jackie\tech explains\` (Windows, Python 3.15, Git Bash + PowerShell).

---

## 1. What the series is

- Vertical (9:16) explainer videos for **Reels / Shorts**, titled **"Tech You Can Actually See"**.
- Each video explains an everyday technology people use daily but do not understand, **visually**, in **Hinglish**.
- Numbered by day: Day 1, Day 2, ... The number appears in the header and is spoken in the series intro.
- Audience: Indian social-media viewers. Tone: energetic, curious, simple. Short sentences. No jargon without a picture.
- Target length: **under 60 seconds** per video (Shorts cap). Typical 50 to 58s.

## 2. Hard rules (do not break these)

1. **Style is locked**: whiteboard sketch (style "B"). Do not redesign it. Section 4 describes it.
2. **No character / mascot / robot / host.** The user rejected it. A robot experiment is archived in `_template\_archive_character` and must stay unused.
3. **Every video gets its own hook and its own audience question**, specific to the topic. Never reuse a previous opener (see section 8 for the list used so far). The user complained when Day 2 copied Day 1's pattern.
4. **Every video should improve the editing/visual style over the last one**: add at least one new visual technique per episode (section 9 lists those used).
5. **Episode order is fixed** (section 5): hook, question, series intro (spoken series name), explanation, why it matters, payoff, tomorrow teaser plus follow.
6. **The narrator must say the series name** in the intro scene: "Aaj hai Day N, hamari series Tech You Can Actually See ka!" with cinematic motion graphics synced to the spoken words.
7. **Language**: captions in Roman Hinglish. Voice script in Devanagari (`tts`), same word count and order as the caption `text`. Section 6.
8. **Final deliverable is one mp4 with voice and sound effects already mixed in**, saved in that day's own `out` folder, so the user can post it directly. Delete leftovers (`sfx.wav`, `*_video_only.mp4`, `out\tmp`, scratch folders).
9. **Secrets**: the ElevenLabs API key lives only in a `.env` file the user created themselves. **Never open, print, echo, copy, or write the key or any `.env` content.** Never put a key into any file, prompt, log or reply. If the user pastes a key in chat, do not repeat it, and tell them to rotate it. `.env` and `out/` are in `.gitignore`.
10. **Be honest about checks**: so far videos were verified by looking at still frames (one per scene) and checking duration and audio stream with ffmpeg. Nobody has watched playback or listened for audio sync. Say that in reports.
11. Do not edit `_template` while building an episode unless you are deliberately upgrading the shared engine (then re-test an old episode). Parallel agents must write only into their own day folder.

## 3. Folder layout

```
tech explains\
  SERIES_PLAYBOOK.md            <- this file
  series_topics.html            <- interactive topic list for the user (status chips, search)
  _template\
    engine.py                   <- shared renderer + drawing helpers + SFX + muxing
    intro.py                    <- the cinematic series-ident scene (dark, glowing eye, title slams)
    voice.py                    <- ElevenLabs text-to-speech with word timestamps
    series_config.json          <- voice id, model, stability, style (NOT secrets)
    STYLE.md                    <- short style summary
    _archive_character\         <- rejected robot mascot, unused
  day01-barcode-scanner\ ... day08-autocorrect\
    scenes.json                 <- the script, one object per scene
    visuals.py                  <- one drawing function per scene + VIS dict
    render.py                   <- 5-line launcher
    voice.py                    <- 3-line wrapper around _template\voice.py
    audio\sceneN.mp3 + .json    <- generated narration + per-word timings
    out\dayNN_name.mp4          <- FINAL video (voice + sfx mixed)
```

Episode status: Day 1 to 10 are built; final mp4s are collected in `final outputs\`. Days 11 to 60 are scheduled in `series_topics.html`. Day 10 teases tap-to-pay as Day 11.

## 4. The locked visual design (whiteboard, style B)

- Canvas **1080 x 1920**, **30 fps**, rendered frame by frame with **Pillow + numpy**, piped as raw frames into ffmpeg (the ffmpeg exe from the `imageio_ffmpeg` package; there is no system ffmpeg).
- Background: cream paper `(251,246,233)` with a faint dot grid.
- Lines: hand-drawn marker strokes that **wobble ("boil")** about 7 times per second, with draw-on reveals (`prog` 0 to 1). Doodle icons, not clean vector art.
- Palette: `INK (34,34,34)`, `YEL (255,228,92)` highlighter, `RED (232,69,60)`, `BLUE (47,125,225)`, `GREEN (40,170,100)`, `GRAY`.
- Fonts (Windows): Segoe Print Bold for headlines and captions, Ink Free for small labels (`kind="ink"`), Comic Sans Bold for numbers/code (`kind="mono"`).
- **Header on every scene**: small "tech you can actually see" underlined in yellow, with a boxed "Day N" under it. The day label is read from the folder name (`dayNN-...`).
- **Captions**: handwritten, word by word near the bottom (y about 1700), 3 words max per chunk, yellow highlighter on the currently spoken word, red on emphasis words.
- **Camera**: per-scene slow zoom in or out (`zoom` field alternates), **punch-zoom** on emphasis words, quick zoom-fade between scenes. Everything is zoomed about 1.1x, so keep content away from the edges.
- **Progress bar**: thin red bar at the very bottom.
- **Series ident scene**: dark navy grid, scan line, glowing circuit traces, a glowing "eye with chip pupil" that opens with a white flash, title slams ("TECH YOU CAN", "ACTUALLY", huge yellow "SEE") timed to the spoken words, "Day N" badge, shake on each hit, circle wipe back to paper at the end. Lives in `_template\intro.py`; triggered by `"visual": "ident"` in scenes.json.
- **SFX** (synthesized, no files): whoosh at cuts, tick on emphasis words, riser/boom/hits during the ident, optional beep. Mixed at volume 0.55 under the voice (voice gain 1.6).

### Safe area rules (these caused most bugs so far)
- Put scene content roughly between **y 420 and y 1480** and **x 60 to 1020**.
- Title text at y about 310. Big text should stay under about 850 px wide (long titles overflow; shrink the font).
- Captions sit at y about 1700 and the engine zooms 1.1x, so anything lower than y about 1500 collides with captions.
- `tag(label, size)` makes a yellow price-tag sized for short labels; long labels get clipped. For long labels write your own wider box (see `stamp()` in day02/day03 visuals).
- Keep labels from overlapping the title or each other. Check every scene on a contact sheet.

## 5. Episode structure (fixed order)

| # | Scene | Purpose | Notes |
|---|---|---|---|
| 1 | hook | Stop the scroll in 3 to 5 seconds | New hook type every video, big two-line title |
| 2 | question | The thing viewers want answered | Different phrasing every video |
| 3 | ident | Spoken series intro + motion graphics | `"visual":"ident"`, `"zoom":"in"`, `"emphasis":[]` |
| 4 to 8 | explanation | Step-by-step doodles, 5 to 7 s each | Each scene = one idea = one picture, with motion |
| 9 | why it matters | Real-world consequence | |
| 10 | payoff | Recap as a short formula + celebration | Often "A + B = C" boxes and confetti |
| 11 | end | "Kal dekhenge, <tomorrow topic>. Follow karna mat bhoolna!" | Teaser visual + follow button |

About 11 scenes, about 5 s each. Exact ident line (copy it, change the number):
```
"text": "Aaj hai Day N, hamari series Tech You Can Actually See ka!",
"tts":  "आज है Day N, हमारी series Tech You Can Actually See का!"
```

## 6. Script format and voice

`scenes.json` is a list of objects:
```json
{"id": 4, "visual": "sensor", "zoom": "in", "emphasis": ["sensor","camera"],
 "text": "Screen ke upar, camera ke paas, ek light sensor chhupa hai.",
 "tts":  "स्क्रीन के ऊपर, कैमरा के पास, एक लाइट सेंसर छुपा है."}
```
- `visual` = key into the episode's `VIS` dict (the drawing function). `"ident"` is special and handled by the engine.
- `emphasis` = lower-case caption words that get red text, a tick sound and a punch zoom.
- `text` = Roman Hinglish shown as captions. `tts` = same sentence in Devanagari that the voice reads. **Word counts must match exactly** (split on whitespace): the engine replaces the audio word timings with the caption words when counts match, so captions sync to speech. Always assert this in Python before generating audio. English tech words (series, Day 4, curve, algorithm) can stay in Latin script inside `tts`.
- Write for the ear: short sentences, concrete nouns, one idea each. Typical narration length: 10 to 18 words per scene.

### Voice (ElevenLabs)
- Endpoint: `/v1/text-to-speech/{voice}/with-timestamps` returns mp3 plus character alignment, converted to per-word timings (`audio\sceneN.json`).
- Config in `_template\series_config.json`: voice **Liam** (`TX3LPaxmHKxFdv7VOQHJ`, a free premade voice), model `eleven_multilingual_v2`, stability 0.4, style 0.5.
- Why Liam plus Devanagari: the free plan cannot use library voices through the API (HTTP 402). Hindi library voices such as "Bunty" need a paid plan. If the user upgrades, change `voice_id` in `series_config.json` only.
- `voice.py` skips scenes whose audio already exists. To redo a scene, delete its `audio\sceneN.*` and rerun. If script ids shift (a scene inserted), delete the whole `audio` folder.
- The key is read from the user's `.env` (searched in the day folder, the project root, and sibling `day*` folders). On HTTP 429 (concurrency), wait 20 to 40 s and rerun.

## 7. Engine API (`_template\engine.py`)

Every episode does `from engine import *`.

Colors/utility: `INK YEL RED BLUE GREEN GRAY PAPER`, `F(size, kind)` font, `clamp`, `ease_out`, `ease_io`, `seg(p,a,b)` (progress of a sub-range 0..1), `back(x)` (overshoot pop-in), `pop`.

Drawing (all take `d` = ImageDraw; `prog` is the draw-on amount; `seed` varies the wobble):
- `tx(d, (x,y), text, size, fill=INK, kind="bold"|"ink"|"mono")` text, centered.
- `stroke(d, pts, color, w, prog, wob, seed)` wobbly polyline.
- `rect_s(d, x0,y0,x1,y1, color, w, prog, fill, seed)`, `ell_s(d, cx,cy,rx,ry, ...)`, `arrow_s(d, x0,y0,x1,y1, color, w, prog, seed)`.
- `cross_s(d, cx,cy,r, color, w, prog)` red X, `check_s(...)` green tick.
- `hl(img, (x0,y0,x1,y1), YEL, alpha)` highlighter box behind text (draw before the text).
- `tag(label,size)` price tag image, `paste_rot(img, layer, (cx,cy), angle, scale)` pastes a rotated RGBA layer.
- `glow(img, x0,y0,x1,y1, color, blur, alpha)`, `confetti(d, t)`.

A scene function has the signature `v_name(img, d, t, dur)`: `img` = PIL image, `d` = its ImageDraw, `t` = seconds into the scene, `dur` = scene length. Compute `p = t / dur` for progress. Build a `VIS = {"visual_name": v_name, ...}` dict at the bottom.

Pipeline inside `run(root, VIS, name)`:
1. `plan()` reads `scenes.json` plus `audio\*.json`, sets each scene's duration to its audio length plus a small pad, and builds caption chunks.
2. Each scene is rendered frame by frame (`render_scene`): paper, header, scene function, camera zoom/punch, captions, progress bar. `ident` scenes use `intro.frame()` instead.
3. `mk_sfx` synthesizes the sound-effects track.
4. ffmpeg muxes video + sfx (0.55) + each scene mp3 delayed to its start (1.6) into `out\<name>.mp4` (h264 + aac 192k). If any scene lacks audio the file is named `_PREVIEW_no_voice`.
5. `python render.py --quick` renders only 6 frames per scene for fast layout tests.

## 8. How to make a new episode (step by step)

1. **Pick the topic** from `series_topics.html` (or the user). Decide tomorrow's topic for the teaser.
2. **Choose a NEW hook type** not used yet and a new question phrasing. Used so far: 
   - Day 1 "Ruko ruko!" shock claim (barcode has no price inside)
   - Day 2 "cheating" claim (phone catches shaking)
   - Day 3 mini experiment (hand over phone)
   - Day 4 myth-bust (phone never stores a photo of your finger)
   - Day 5 dare (lights off, eyes closed, it still unlocks)
   - Day 6 relatable story (waiting for food, staring at the dot)
   - Day 7 scary personal (unknown number says your name)
   - Day 8 prediction game (finish the sentence)
   - Day 9 number shock (crores of songs, 5 seconds)
   - Day 10 "you may be wrong" (is the empty red light watching you?)
   Ideas still unused: a before/after comparison, a rapid-fire "3 things" list, a "what if it didn't exist" hook, a quiz with options.
3. **Pick one new visual technique** not yet used (section 9).
4. `mkdir dayNN-slug`, copy `render.py` and `voice.py` from the latest day, and change the output name in `render.py` (`engine.run(..., "dayNN_slug")`).
5. **Write `scenes.json`** (about 11 scenes, hook, question, ident, ..., teaser). Assert `len(text.split()) == len(tts.split())` for every scene.
6. `python voice.py` (generates audio, needs the user's `.env`; no reading it yourself).
7. **Write `visuals.py`**: one function per scene, motion in every scene (things should draw on, move, count, pulse). Use only the safe area. Hinglish labels.
8. `python render.py --quick` to test layout, then `python render.py` for the full render. The console prints scene durations and `total Ns`; **if total is over 60 s, shorten narration** (delete that scene's audio, edit text/tts, rerun voice, re-render).
9. **Verify**: extract one frame per scene (at about 65% of each scene's duration) with the imageio_ffmpeg exe, tile them into a contact sheet with Pillow, and look at it. Fix overlaps, clipped text, anything below y 1500. Re-render. Also confirm duration and an audio stream (`ffmpeg -i file` output).
10. **Clean `out`** so only `dayNN_slug.mp4` remains; delete scratch folders.
11. Update `series_topics.html` (status chips: done / next / planned, add the file path).
12. Report to the user: file path, duration, hook line, question line, new technique, any problems, and honestly that only stills were checked.

### Common bugs to avoid
- Text wider than the canvas (long titles) or clipped inside `tag()`.
- Elements low on the screen colliding with captions.
- Zoom crop crash: crop offset must be clamped into `[0, W - w2]` (already fixed in engine).
- Font size below 6 or negative radii in `ellipse` raise errors (engine clamps font size; guard your own radii).
- Header must show the right day (engine derives it from the folder name `dayNN`).
- A token like `d.ellipse` with x1 < x0 raises ValueError; use `max()` guards for animated sizes.
- Stale audio after renumbering scenes: wipe `audio\`.

## 9. Visual techniques used so far (do not just repeat; build on them)

| Day | Topic | Signature technique |
|---|---|---|
| 1 | Barcode scanner | Laser sweep, light-bounce arrows, 1s-and-0s signal strip, database table lookup, beep + confetti |
| 2 | Step counter | Walking stick figure + live signal scope, spring-and-weight sensor animation, peak detection with step counter, good-vs-junk waveform |
| 3 | Auto-brightness | Live dial gauge, screens whose brightness follows the light level, log brightness curve with moving dot |
| 4 | Fingerprint | Ridge zoom with minutiae points popping one by one, match-score meter with threshold line, unlock stamp |
| 5 | Face unlock | Night-vision dark panel, infrared dot grid, depth-shifted dots, rotating wireframe, photo-vs-face test, quiz options |
| 6 | Live tracking | Top-down map with gliding rider dot and trail, data packets traveling phone to server to phone, jumpy vs smooth dot, ETA countdown |
| 7 | Spam calls | Conveyor "data journey" with duplicating number sticker, random-dial digit spinner (masked numbers only) |
| 8 | Autocorrect | Live typing animation, probability bars on suggestion chips, typo auto-fix swap |
| 9 | Shazam | Scrolling spectrogram, peaks as stars, constellation lock-on, time-offset histogram |
| 10 | Traffic signal | Top-down junction with moving cars, glowing road loop, green-time timeline bar |

Ideas for upcoming episodes: split-screen comparison, slow-motion time scrubber, zoom-into-a-chip "x-ray" view, counters that tick up fast, particle streams, screen-shake impact frames, a timeline scrubber, before/after wipe, a "myth vs fact" stamp.

## 10. Backlog / topic list

Days 11 to 60 are scheduled day-wise in `series_topics.html` (Day 11 is tap-to-pay). There is no separate backlog; new ideas get the next day number.

## 11. Quick reference: commands

```powershell
cd "C:\Users\Jay\Desktop\Jackie\tech explains\dayNN-slug"
python voice.py            # make narration audio (needs the user's .env, do not read it)
python render.py --quick   # fast layout test
python render.py           # full render -> out\dayNN_slug.mp4
```

Parallel work: several agents can build different days at the same time (each in its own folder). ElevenLabs may rate-limit; retry after 30 s.

## 12. What the user cares about (from their feedback)

- One unified look for the whole series, not a new design per video.
- Lots of motion graphics and visual explanation, MrBeast-style zooms and punch-ins, strong hooks and a real question that makes people stay.
- Hinglish voice that sounds natural.
- Series name must be **spoken** and animated after the hook and question.
- No character.
- Final mp4 per day, ready to upload, saved in that day's own folder.
- Each new video should look better than the last.

## Pending voice (as of 2026-12-22)
ElevenLabs quota ran out. Day 14 is finished. Days 11, 12, 13, 15 have visuals and a `_PREVIEW_no_voice.mp4` only. Missing audio: Day 11 all scenes; Day 12 scenes 1, 6, 11, 12; Day 13 scenes 8-11; Day 15 all scenes. When credits are back, in each folder run `python voice.py`, then `python render.py`, confirm total < 60s, check frames, delete preview/sfx/video_only, copy to `final outputs`.
