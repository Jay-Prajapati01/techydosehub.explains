"""Look up a Reel by day number or exact video filename."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("id", help="Day number (e.g. 3) or video filename")
    parser.add_argument("--caption", action="store_true", help="Print only the ready-to-post caption")
    args = parser.parse_args()
    catalog = json.loads((ROOT / "reel-catalog.json").read_text(encoding="utf-8"))
    matches = [
        episode for episode in catalog["episodes"]
        if (args.id.isdigit() and episode["day"] == int(args.id))
        or Path(episode["video"]).name == Path(args.id).name
    ]
    if len(matches) != 1:
        parser.error("No unique Reel matches that ID")
    episode = matches[0]
    print(episode["caption"] if args.caption else json.dumps(episode, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
