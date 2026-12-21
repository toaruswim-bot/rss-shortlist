import unittest
from datetime import datetime, timezone
from collect import collect

now = datetime(2026, 1, 2, tzinfo=timezone.utc)
cfg = dict(hours=48, limit=30, weights={"輸出": 5, "Japan": 3},
           feeds=[dict(country="JP", url="a")])


def item(title="Japan", link="https://example.org/a", day="01"):
    return f"<item><title>{title}</title><link>{link}</link><pubDate>{day} Jan 2026 00:00:00 GMT</pubDate></item>"


def run_feed(*items):
    return collect(cfg, now, lambda _: "<rss><channel>"+ "".join(items)+"</channel></rss>")["candidates"]


class Tests(unittest.TestCase):
    def test_rank(self):
        self.assertEqual(run_feed(item(), item("輸出 JAPAN", "https://example.org/b"))[0]["score"], 8)

    def test_duplicates(self):
        self.assertEqual(len(run_feed(item(), item("輸出"), item("輸出", "https://example.org/b"))), 1)

    def test_dates(self):
        self.assertFalse(run_feed(item(day="05"), item(day="bad")))

    def test_filter(self):
        self.assertFalse(run_feed(item("Sports"), item(link="file:///tmp/a")))

    def test_failure(self):
        with self.assertRaises(RuntimeError):
            collect(cfg, now, lambda _: "invalid")

    def test_partial(self):
        feeds = cfg["feeds"] + [dict(country="UK", url="b")]
        data = collect(dict(cfg, feeds=feeds), now, lambda url: "bad" if url=="b" else "<rss><channel/></rss>")
        self.assertEqual(data["failed"], [["UK", "ParseError"]])
