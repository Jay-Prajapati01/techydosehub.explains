# Locked series style: "Tech You Can Actually See" (style B, whiteboard sketch)

- Canvas 1080x1920, 30fps, cream paper with faint dot grid
- Marker lines that "boil" (redrawn wobble ~7x/sec), draw-on reveals, doodle icons
- Palette: ink #222222, highlighter yellow #FFE45C, red #E8453C, blue #2F7DE1, green #28AA64, gray
- Fonts: Segoe Print Bold (headlines, captions), Ink Free (labels), Comic Sans Bold (numbers/code)
- Header on every video: "tech you can actually see" + boxed "Day N"
- Captions: handwritten, word by word, yellow highlighter on the spoken word, red on emphasis words
- Camera: slow push-in or pull-out per scene, punch zoom on emphasis words, quick zoom-fade between scenes
- Sound: whoosh at each scene cut, tick on emphasis words, scanner beep for the "beep" scene
- Structure: hook question > step-by-step doodles > "why it matters" > payoff > tomorrow teaser + follow
- New episode = new folder with scenes.json, visuals.py, render.py, voice.py (copy day01 and change scenes)

## Added rules (locked)
- NO character/mascot. (The robot experiment is archived in `_archive_character`, unused.)
- Language: Hinglish. Captions in Roman Hinglish; narration text in `tts` (Devanagari, same word count/order) so Hindi is pronounced correctly.
- Voice: set in `series_config.json` (Liam, free premade voice). Library voices (e.g. Bunty, Hindi) need a paid ElevenLabs plan.
- Flow of every episode: 1) hook claim 2) audience question 3) SERIES IDENT scene, narrated: "Aaj hai Day N, hamari series Tech You Can Actually See ka!" with cinematic motion graphics (`intro.py`: scan line, circuit traces, glowing eye, title slams on the spoken words, paper wipe) 4) explanation scenes 5) why it matters 6) payoff 7) tomorrow teaser + follow.
- Add the ident as a scene with `"visual": "ident"` in scenes.json (copy it from day01).
