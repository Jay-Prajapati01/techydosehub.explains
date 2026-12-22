"""Shared by every episode. Generate narration with ElevenLabs, one mp3 + word-timing json per scene.

The API key is read from the ELEVENLABS_API_KEY environment variable or from
a local .env file (never hard-coded, never committed).
"""
import base64, json, os, sys
from pathlib import Path
import requests



def load_env(ROOT):
    f = next((c for c in [ROOT / ".env", ROOT.parent / ".env", *sorted(ROOT.parent.glob("day*/.env"))] if c.exists()), ROOT / ".env")
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def words_from_alignment(al):
    chars = al["characters"]
    starts = al["character_start_times_seconds"]
    ends = al["character_end_times_seconds"]
    words, cur, s, e = [], "", None, None
    for c, a, b in zip(chars, starts, ends):
        if c.isspace():
            if cur:
                words.append({"word": cur, "start": s, "end": e})
            cur, s = "", None
        else:
            if s is None:
                s = a
            cur += c
            e = b
    if cur:
        words.append({"word": cur, "start": s, "end": e})
    return words


def main(ROOT):
    ROOT = Path(ROOT); OUT = ROOT / "audio"; OUT.mkdir(exist_ok=True)
    load_env(ROOT)
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        sys.exit("Missing ELEVENLABS_API_KEY. Copy .env.example to .env and fill it in.")
    cfg = json.loads((Path(__file__).parent / "series_config.json").read_text(encoding="utf-8"))
    voice, model = cfg["voice_id"], cfg["model"]
    scenes = json.loads((ROOT / "scenes.json").read_text(encoding="utf-8"))
    for sc in scenes:
        mp3 = OUT / f"scene{sc['id']}.mp3"
        if mp3.exists() and "--force" not in sys.argv:
            print("skip", mp3.name)
            continue
        r = requests.post(
            f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps",
            headers={"xi-api-key": key, "Content-Type": "application/json"},
            params={"output_format": "mp3_44100_128"},
            json={
                "text": sc.get("tts", sc["text"]),
                "model_id": model,
                "voice_settings": {"stability": cfg["stability"], "similarity_boost": 0.8,
                                   "style": cfg["style"], "use_speaker_boost": True},
            },
            timeout=120,
        )
        if r.status_code != 200:
            sys.exit(f"ElevenLabs error {r.status_code}: {r.text[:300]}")
        data = r.json()
        mp3.write_bytes(base64.b64decode(data["audio_base64"]))
        al = data.get("alignment") or data.get("normalized_alignment")
        (OUT / f"scene{sc['id']}.json").write_text(
            json.dumps(words_from_alignment(al), indent=1), encoding="utf-8")
        print("wrote", mp3.name)

