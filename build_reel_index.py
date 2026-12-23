"""Regenerate the small, per-day agent files from reel-catalog.json."""
import argparse
import json
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
RAW = "https://raw.githubusercontent.com/Jay-Prajapati01/techydosehub.explains/main/"


def render(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check generated files without writing")
    args = parser.parse_args()
    catalog = json.loads((ROOT / "reel-catalog.json").read_text(encoding="utf-8"))
    index = {"schema_version": 1, "series": catalog["series"], "days": {}, "aliases": {}}
    outputs = {}
    for episode in catalog["episodes"]:
        key = f"day{episode['day']:02d}"
        if key in index["days"]:
            raise ValueError(f"Duplicate day {key}")
        for field in ("video", "thumbnail"):
            if not (ROOT / episode[field]).is_file():
                raise FileNotFoundError(episode[field])
        if len(episode["hashtags"]) != 5 or episode["caption"].count("#") != 5:
            raise ValueError(f"Expected five hashtags for {key}")
        metadata = f"reel-data/{key}.json"
        record = dict(episode)
        record["series"] = catalog["series"]
        record["video_url"] = RAW + quote(episode["video"], safe="/")
        record["thumbnail_url"] = RAW + quote(episode["thumbnail"], safe="/")
        outputs[metadata] = render(record)
        index["days"][key] = {"topic": episode["topic"], "metadata": metadata}
        index["aliases"][Path(episode["video"]).name] = key
        index["aliases"][Path(episode["thumbnail"]).name] = key
    outputs["reel-index.json"] = render(index)
    for name, content in outputs.items():
        path = ROOT / name
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != content:
                raise SystemExit(f"Stale or missing: {name}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
    print(f"{'Checked' if args.check else 'Generated'} {len(index['days'])} Reel entries")


if __name__ == "__main__":
    main()
