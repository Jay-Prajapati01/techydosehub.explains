# Reel retrieval

For a requested day, read `reel-data/dayNN.json` directly, with a two-digit day number. For example, Day 3 is `reel-data/day03.json`.

Use its `video_url` and `thumbnail_url` to download the matching assets remotely. In a local checkout, use `video` and `thumbnail` relative to the repository root. Use `caption` as the full post text. It already includes the five hashtags.

If given a filename instead of a day, resolve it through `reel-index.json` → `aliases`. For local lookup, run `python get_reel.py 3` or pass the exact video filename.

`reel-catalog.json` is the source of truth. After editing it, run `python build_reel_index.py` and `python build_reel_index.py --check` to refresh and validate the derived files.
