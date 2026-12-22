"""Free narration (no API key) through the unofficial edge-tts package (Microsoft's online voices).
Usage, from an episode folder:  python ../_template/voice_free.py
Sends the script text to Microsoft. Writes audio/sceneN.mp3 + word-timing json, like voice.py."""
import asyncio, json, os, subprocess, sys, unicodedata
from pathlib import Path
import edge_tts
import imageio_ffmpeg

VOICE, RATE, PITCH = "hi-IN-MadhurNeural", os.environ.get("TTS_RATE", "+10%"), "+2Hz"


def norm(s):
    return "".join(c for c in s if unicodedata.category(c)[0] in "LMN")


def align(text, marks):
    """One timing per whitespace word of the script, so captions stay in sync."""
    tokens, out, i = text.split(), [], 0
    for tok in tokens:
        need, got, s, e = len(norm(tok)), 0, None, None
        while i < len(marks) and got < need:
            w, a, b = marks[i]
            s = a if s is None else s
            e, got, i = b, got + len(norm(w)), i + 1
        if s is None:
            s = e = out[-1]["end"] if out else 0.0
        out.append({"word": tok, "start": s, "end": e})
    return out


async def say(text, mp3):
    marks = []
    c = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH, boundary="WordBoundary")
    with open(mp3, "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                a = ch["offset"] / 1e7
                marks.append((ch["text"], a, a + ch["duration"] / 1e7))
    return align(text, marks)


def trim(mp3, words):
    """The service pads each line with silence; cut just after the last word."""
    tmp = str(mp3) + ".tmp.mp3"
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-i", str(mp3), "-t", str(words[-1]["end"] + 0.12),
                    "-c:a", "libmp3lame", "-b:a", "128k", tmp], check=True, capture_output=True)
    os.replace(tmp, mp3)


def main(root):
    root = Path(root); out = root / "audio"; out.mkdir(exist_ok=True)
    for sc in json.loads((root / "scenes.json").read_text(encoding="utf-8")):
        mp3 = out / f"scene{sc['id']}.mp3"
        if mp3.exists() and "--force" not in sys.argv:
            continue
        words = asyncio.run(say(sc.get("tts", sc["text"]), mp3))
        trim(mp3, words)
        (out / f"scene{sc['id']}.json").write_text(json.dumps(words, indent=1), encoding="utf-8")
        print("wrote", mp3.name)


if __name__ == "__main__":
    main(Path.cwd())
