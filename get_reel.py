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
    index = json.loads((ROOT / "reel-index.json").read_text(encoding="utf-8"))
    identifier = args.id.strip()
    if identifier.isdigit():
        key = f"day{int(identifier):02d}"
    elif identifier.lower().startswith("day") and identifier[3:].isdigit():
        key = f"day{int(identifier[3:]):02d}"
    else:
        key = index["aliases"].get(Path(identifier).name)
    if key not in index["days"]:
        parser.error("No Reel matches that day or filename")
    metadata = ROOT / index["days"][key]["metadata"]
    episode = json.loads(metadata.read_text(encoding="utf-8"))
    print(episode["caption"] if args.caption else json.dumps(episode, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
