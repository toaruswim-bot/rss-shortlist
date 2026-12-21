"""Build a ranked JSON shortlist from trusted RSS 2.0 feeds."""
import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlsplit, urldefrag
from urllib.request import urlopen
from xml.etree import ElementTree as ET


def fetch(url):
    if urlsplit(url).scheme != "https":
        raise ValueError("HTTPS required")
    with urlopen(url, timeout=12) as response:
        return response.read(3500000)


def exclusions(cfg):
    words = cfg.get("exclude", [])
    if not isinstance(words, list) or any(
        not isinstance(word, str) or not word.strip() for word in words
    ):
        raise ValueError("exclude must be a list of non-empty strings")
    return tuple(word.strip().casefold() for word in words)


def parse(data, feed, cfg, now, blocked=()):
    channel = ET.fromstring(data).find("channel")
    if channel is None:
        raise ValueError("Expected RSS 2.0")
    for item in channel.findall("item"):
        title = " ".join(item.findtext("title", "").split())
        try:
            link = urldefrag(item.findtext("link", "").strip()).url
            host = urlsplit(link)
            date = parsedate_to_datetime(item.findtext("pubDate", ""))
            if not date.tzinfo or not host.hostname or host.scheme not in ("http", "https"):
                continue
            date = date.astimezone(timezone.utc)
        except (ValueError, TypeError, OverflowError):
            continue
        if not title or not timedelta() <= now-date <= timedelta(hours=cfg["hours"]):
            continue
        folded = title.casefold()
        if any(word in folded for word in blocked):
            continue
        matches = [k for k in cfg["weights"] if k.casefold() in folded]
        if cfg["weights"] and not matches:
            continue
        yield dict(country=feed["country"], title=title, url=link, source=host.hostname,
                   published=date.isoformat(), score=sum(cfg["weights"][k] for k in matches),
                   tags=matches)


def collect(cfg, now, reader=fetch):
    blocked = exclusions(cfg)
    rows, counts, failed = [], {}, []
    for feed in cfg["feeds"]:
        country = feed["country"]
        try:
            items = list(parse(reader(feed["url"]), feed, cfg, now, blocked))
        except (OSError, ValueError, ET.ParseError, LookupError) as exc:
            failed.append([country, type(exc).__name__])
            continue
        counts[country] = counts.get(country, 0) + len(items)
        rows.extend(items)
    if not counts:
        raise RuntimeError("All feeds failed")
    chosen, links, titles = [], set(), set()
    for item in sorted(rows, key=lambda x: (x["score"], x["published"]), reverse=True):
        key = item["title"].casefold()
        if item["url"] in links or key in titles:
            continue
        chosen.append(item)
        links.add(item["url"])
        titles.add(key)
    return dict(utc=now.isoformat(), raw=counts, failed=failed, candidates=chosen[:cfg["limit"]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    args = parser.parse_args()
    cfg = json.loads(args.config.read_text(encoding="utf8"))
    result = collect(cfg, datetime.now(timezone.utc))
    target = Path("candidates.json")
    tmp = target.with_suffix(".tmp")
    tmp.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf8")
    tmp.replace(target)
    print(len(result["candidates"]), "selected", len(result["failed"]), "failed feeds")


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, ValueError) as error:
        sys.exit(str(error))
