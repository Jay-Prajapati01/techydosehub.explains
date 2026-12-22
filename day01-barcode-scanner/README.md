# Day 1: barcode scanner (style B, locked)

Shared engine and style live in ../_template (see STYLE.md there).

1. `pip install pillow numpy requests imageio-ffmpeg`
2. Copy .env.example to .env and put your ElevenLabs key in it yourself
3. `python voice.py`   narration + word timings into audio/
4. `python render.py`  final video into out/

Without steps 2-3 you get a captioned PREVIEW with sound effects and no voice.
