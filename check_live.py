"""Optional live check: python check_live.py (one request, no local output files)."""
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from collect import collect, fetch


def main():
    cfg = json.loads(Path(__file__).with_name("example.json").read_text(encoding="utf8"))
    feed = cfg["feeds"][0]
    cfg["feeds"] = [feed]
    data = fetch(feed["url"])
    now = datetime.now(timezone.utc)

    def run(**options):
        result = collect(dict(cfg, **options), now, lambda _: data)
        return result["candidates"]

    rows = run(weights={}, exclude=[])
    if not rows:
        raise SystemExit("No recent items. Check the feed, dates and configured time window.")
    urls = {r["url"] for r in rows}
    titles = {r["title"].casefold() for r in rows}
    if len(urls) != len(rows) or len(titles) != len(rows):
        raise SystemExit("Unexpected duplicate")
    if any(not urlsplit(u).hostname for u in urls):
        raise SystemExit("Missing article host")
    # Use one complete headline so the check does not depend on today's topics.
    title = rows[0]["title"]
    ranked = run(weights={title: 5}, exclude=[])
    if not ranked or ranked[0]["score"] != 5:
        raise SystemExit("Keyword scoring failed")
    if run(weights={title: 5}, exclude=[title]):
        raise SystemExit("Exclusion failed")
    print(now.isoformat(), len(rows), "unique headlines; scoring and exclusion OK")


if __name__ == "__main__":
    main()
