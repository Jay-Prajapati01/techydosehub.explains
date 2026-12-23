<p align="center">
  <img src="assets/banner.svg" alt="Tech You Can Actually See" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/videos_ready-34-28aa64?style=for-the-badge" alt="34 videos ready">
  <img src="https://img.shields.io/badge/planned-60_days-2f7de1?style=for-the-badge" alt="60 days planned">
  <img src="https://img.shields.io/badge/format-9%3A16_Reels%2FShorts-e8453c?style=for-the-badge" alt="9:16">
  <img src="https://img.shields.io/badge/language-Hinglish-ffe45c?style=for-the-badge" alt="Hinglish">
  <img src="https://img.shields.io/badge/built_with-Python_%2B_ffmpeg-222222?style=for-the-badge" alt="Python and ffmpeg">
</p>

> ### 👀 You use it every day. Do you know how it works?
> A day-by-day series of short videos that draw everyday technology on a whiteboard, so you can **see** it.

<p align="center">
  <img src="assets/showcase.gif" alt="Moving preview of the finished videos" width="100%">
</p>

## Fast Reel lookup for AI agents

Each day has one small JSON file containing the exact video and thumbnail paths, direct download URLs, caption and five hashtags.

| Need | Location |
|---|---|
| Find a day or filename | [reel-index.json](reel-index.json) |
| Fetch Day 3 directly | [reel-data/day03.json](reel-data/day03.json) |
| Look up locally | `python get_reel.py 3` |
| Copy caption locally | `python get_reel.py 3 --caption` |

For remote agents, fetch `https://raw.githubusercontent.com/Jay-Prajapati01/techydosehub.explains/main/reel-data/day03.json` and replace `03` with the two-digit day. Use `video_url` and `thumbnail_url` to download the media, and `caption` for the complete post text. The caption already includes all five hashtags. The separate `hashtags` array is available when needed.

If the day is unknown, read `reel-index.json`. Its `days` map gives the metadata path and its `aliases` map resolves exact video or thumbnail filenames to a day. All file paths are relative to the repository root.

Edit `reel-catalog.json` as the source of truth. After changes, run `python build_reel_index.py` and `python build_reel_index.py --check` to regenerate and verify the lookup files.

## 🎬 Episodes

| Day | Topic | Signature visual | Cover | Video |
|:--:|---|---|:--:|:--:|
| 1 | 🧾 Barcode scanner | Laser sweep and light bounce | [Cover](reel%20thumbnails/day01.png) | [▶ watch](final%20outputs/day01_barcode_scanner.mp4) |
| 2 | 👟 Step counter | Walker with a live signal scope | [Cover](reel%20thumbnails/day02.png) | [▶ watch](final%20outputs/day02_phone_step_counter.mp4) |
| 3 | 🌞 Auto-brightness | Live dial gauge | [Cover](reel%20thumbnails/day03.png) | [▶ watch](final%20outputs/day03_auto_brightness.mp4) |
| 4 | 👆 Fingerprint unlock | Ridge zoom with popping points | [Cover](reel%20thumbnails/day04.png) | [▶ watch](final%20outputs/day04_fingerprint.mp4) |
| 5 | 🌚 Face unlock in the dark | Infrared dots and 3D mesh | [Cover](reel%20thumbnails/day05.png) | [▶ watch](final%20outputs/day05_face_unlock.mp4) |
| 6 | 🛵 Live order tracking | Gliding map with data packets | [Cover](reel%20thumbnails/day06.png) | [▶ watch](final%20outputs/day06_live_tracking.mp4) |
| 7 | 📞 Spam callers | Data-journey conveyor | [Cover](reel%20thumbnails/day07.png) | [▶ watch](final%20outputs/day07_spam_calls.mp4) |
| 8 | ⌨️ Autocorrect | Live typing and probability bars | [Cover](reel%20thumbnails/day08.png) | [▶ watch](final%20outputs/day08_autocorrect.mp4) |
| 9 | 🎵 Shazam | Spectrogram constellation | [Cover](reel%20thumbnails/day09.png) | [▶ watch](final%20outputs/day09_shazam.mp4) |
| 10 | 🚦 Traffic signal | Top-down junction with road sensors | [Cover](reel%20thumbnails/day10.png) | [▶ watch](final%20outputs/day10_traffic_signal.mp4) |
| 11 | 💳 Tap-to-pay | X-ray peel to the antenna coil | [Cover](reel%20thumbnails/day11.png) | [▶ watch](final%20outputs/day11_tap_to_pay.mp4) |
| 12 | 🔳 Torn QR code | Blocks rebuild tile by tile | [Cover](reel%20thumbnails/day12.png) | [▶ watch](final%20outputs/day12_torn_qr.mp4) |
| 13 | 🔊 UPI soundbox | Relay-race timeline | [Cover](reel%20thumbnails/day13.png) | [▶ watch](final%20outputs/day13_upi_soundbox.mp4) |
| 14 | 🚗 FASTag | Slow-motion time scrubber | [Cover](reel%20thumbnails/day14.png) | [▶ watch](final%20outputs/day14_fastag.mp4) |
| 15 | 🏧 ATM note counting | Cutaway rollers and sensors | [Cover](reel%20thumbnails/day15.png) | [▶ watch](final%20outputs/day15_atm_notes.mp4) |
| 16 | 🔐 How an OTP knows it is you | Detective case board | [Cover](reel%20thumbnails/day16.png) | [▶ watch](final%20outputs/day16_otp.mp4) |
| 17 | 💳 Chip card vs magnetic stripe | Fighting-game arena | [Cover](reel%20thumbnails/day17.png) | [▶ watch](final%20outputs/day17_chip_card.mp4) |
| 18 | 📵 Screen off during a call | Split-screen head and phone | [Cover](reel%20thumbnails/day18.png) | [▶ watch](final%20outputs/day18_proximity.mp4) |
| 19 | 🔄 Auto-rotate | Tilting world with live X and Y | [Cover](reel%20thumbnails/day19.png) | [▶ watch](final%20outputs/day19_auto_rotate.mp4) |
| 20 | 🧭 Phone compass | Field of swinging needles | [Cover](reel%20thumbnails/day20.png) | [▶ watch](final%20outputs/day20_compass.mp4) |
| 21 | 🔋 Battery percentage | Water-tank battery | [Cover](reel%20thumbnails/day21.png) | [▶ watch](final%20outputs/day21_battery_percent.mp4) |
| 22 | ⚡ Fast charging | Liquid tank and thermometer | [Cover](reel%20thumbnails/day22.png) | [▶ watch](final%20outputs/day22_fast_charging.mp4) |
| 23 | 🧲 Wireless charging | Magnetic field loops | [Cover](reel%20thumbnails/day23.png) | [▶ watch](final%20outputs/day23_wireless_charging.mp4) |
| 24 | 🗑️ Deleted photos | Lens over storage blocks | [Cover](reel%20thumbnails/day24.png) | [▶ watch](final%20outputs/day24_deleted_photos.mp4) |
| 25 | ✈️ Airplane mode | Fuse-box switches | [Cover](reel%20thumbnails/day25.png) | [▶ watch](final%20outputs/day25_airplane_mode.mp4) |
| 26 | 🖼️ Portrait mode | Depth layers flying apart | [Cover](reel%20thumbnails/day26.png) | [▶ watch](final%20outputs/day26_portrait_mode.mp4) |
| 27 | 🌙 Night mode | Live frame stacking | [Cover](reel%20thumbnails/day27.png) | [▶ watch](final%20outputs/day27_night_mode.mp4) |
| 28 | 🏖️ Video call backgrounds | Live mask layers | [Cover](reel%20thumbnails/day28.png) | [▶ watch](final%20outputs/day28_video_background.mp4) |
| 29 | 🗜️ Video compression | Frame subtraction | [Cover](reel%20thumbnails/day29.png) | [▶ watch](final%20outputs/day29_video_compression.mp4) |
| 30 | 🐶 Face filters | Turning face mesh | [Cover](reel%20thumbnails/day30.png) | [▶ watch](final%20outputs/day30_face_filters.mp4) |
| 31 | 📶 Blurry then sharp video | Network speed graph | [Cover](reel%20thumbnails/day31.png) | [▶ watch](final%20outputs/day31_adaptive_streaming.mp4) |
| 32 | 🕶️ Incognito mode | Roaming x-ray lens | [Cover](reel%20thumbnails/day32.png) | [▶ watch](final%20outputs/day32_incognito.mp4) |
| 33 | 🎯 Ads that follow you | Slow-motion ad auction | [Cover](reel%20thumbnails/day33.png) | [▶ watch](final%20outputs/day33_ads_follow.mp4) |
| 34 | 🎬 Reels ranking | Card race | [Cover](reel%20thumbnails/day34.png) | [▶ watch](final%20outputs/day34_reels_ranking.mp4) |

The full 60-day plan is in [`series_topics.html`](series_topics.html). Download it and open it in a browser to search and filter.

## Reel publishing catalog

All 34 finished short videos have a matching cover in [reel thumbnails](reel%20thumbnails/).
The [Reel catalog](reel-catalog.json) contains a ready-to-post Hinglish caption and exactly five topic-specific hashtags for each video. Tags are selected for relevance and discoverability. Live popularity is not tracked.

For an AI agent, read `reel-catalog.json` and match `episodes[].video` by repository-relative path or filename. Use `caption` as the full post text, including hashtags. The `hashtags` array is also available separately for platforms that need it. Do not append it to the caption a second time. The `thumbnail` field points to the corresponding PNG.

```bash
python get_reel.py 3
python get_reel.py day03_auto_brightness.mp4 --caption
```

Paths in the catalog are relative to the repository root. The lookup command prints JSON by default and plain caption text with `--caption`.

## YouTube longform

The finished ChatGPT next-word explainer is [yt_long_chatgpt_next_word_cream_60fps.mp4](final%20outputs/yt_long_chatgpt_next_word_cream_60fps.mp4). This cream-style 60 fps export is the current final.

The [longform source folder](longform/) contains episode scripts and production assets. The next-word episode is in [ep02-next-word](longform/ep02-next-word/). The catalog lists the final under `longform` for agent lookup.

## 🧠 Every episode follows one rhythm

<p align="center"><img src="assets/flow.svg" alt="Hook, question, series intro, explain, why it matters, payoff, tomorrow" width="100%"></p>

## ⚙️ How a video is made

```mermaid
flowchart LR
    A["📝 scenes.json<br/>Hinglish script"] --> B["🎙️ voice.py<br/>ElevenLabs + word timings"]
    C["🎨 visuals.py<br/>one drawing per scene"] --> D["🖼️ engine.py<br/>Pillow frames, 30 fps"]
    B --> D
    D --> E["🔔 synthesized SFX"]
    E --> F["🎞️ ffmpeg"]
    F --> G["✅ final mp4<br/>1080 × 1920"]
    style A fill:#ffe45c,stroke:#222,color:#222
    style C fill:#ffe45c,stroke:#222,color:#222
    style G fill:#28aa64,stroke:#222,color:#fff
```

## ✍️ The locked look

| Ink | Highlighter | Red | Blue | Green | Paper |
|:--:|:--:|:--:|:--:|:--:|:--:|
| ![](https://img.shields.io/badge/-%23222222-222222?style=flat-square) | ![](https://img.shields.io/badge/-%23FFE45C-FFE45C?style=flat-square) | ![](https://img.shields.io/badge/-%23E8453C-E8453C?style=flat-square) | ![](https://img.shields.io/badge/-%232F7DE1-2F7DE1?style=flat-square) | ![](https://img.shields.io/badge/-%2328AA64-28AA64?style=flat-square) | ![](https://img.shields.io/badge/-%23FBF6E9-FBF6E9?style=flat-square) |

- 🖊️ Hand-drawn marker lines that wobble, on cream dotted paper
- 💬 Word-by-word captions with a highlighter on the spoken word
- 🔍 Slow zooms, punch-ins on key words, a red progress bar
- 🌌 A cinematic series intro that speaks the series name

## 🚀 Run it

```bash
pip install pillow numpy imageio-ffmpeg
cd day14-fastag
python voice.py            # narration (needs your own key, see below)
python render.py --quick   # fast layout test
python render.py           # full render -> out/
```

Fonts come from `C:\Windows\Fonts` (Segoe Print, Ink Free, Comic Sans), so it runs on Windows as written.

**🔑 Voice key:** copy `day01-barcode-scanner/.env.example` to `day01-barcode-scanner/.env` and add your own ElevenLabs key. `.env` is ignored by git. Never commit it.

## 🗂️ Map

```text
├── _template/            shared engine, series intro, voice, style
├── day01-… day34-…/      one folder per episode (script, visuals, audio, out)
├── final outputs/        finished videos, ready to post
├── reel thumbnails/      matching Reel covers
├── reel-catalog.json     captions, hashtags and media paths
├── get_reel.py           caption lookup for agents
├── longform/             longform sources and storyboards
├── assets/               the artwork on this page
├── series_topics.html    60-day topic board
└── SERIES_PLAYBOOK.md    full rules and workflow (start here to contribute)
```

## 📏 House rules

1. New hook and new question in every video
2. At least one new visual trick each time
3. Under 60 seconds
4. No mascot, no character: the drawings are the star
5. Captions in Roman Hinglish, voice script in Devanagari with the same word count

<p align="center"><b>Kal dekhenge… 👀 Follow karna mat bhoolna!</b></p>
