# RSS Shortlist

**English** · [日本語](README.md) · [Download main (ZIP)](https://github.com/toaruswim-bot/rss-shortlist/archive/refs/heads/main.zip) · [Releases](https://github.com/toaruswim-bot/rss-shortlist/releases) · [Share feedback](https://github.com/toaruswim-bot/rss-shortlist/discussions/1)

[Try the interactive demo](https://toaruswim-bot.github.io/rss-shortlist/) — Rank sample headlines or paste your own, filter duplicates and save JSON. Runs locally in your browser without fetching live feeds.

Turn RSS 2.0 headlines into a ranked JSON reading list. Choose which words matter, filter out unwanted topics, and remove duplicate links and headlines across feeds.

Tested with Python 3.12. Uses only the standard library. No API key required.

## Quick start

Download and extract the main ZIP above, then open a terminal in the folder containing `collect.py`. On Windows, use `py` if `python` is unavailable.

```sh
python -m unittest -v
python collect.py example.json
```

The tests run offline. The second command fetches BBC World News and writes up to 30 headlines from the past 48 hours to `candidates.json` in your working directory. It saves headline metadata only. It does not download full articles.

## Rank and filter headlines

Save the following as `local.json` in the same folder. Add more objects to `feeds` to combine trusted HTTPS feeds. Each `country` is a label you supply, not a location inferred from the story.

```json
{
  "hours": 72,
  "limit": 10,
  "weights": {"Japan": 5, "trade": 3},
  "exclude": ["baseball", "football"],
  "feeds": [
    {"country": "World", "url": "https://feeds.bbci.co.uk/news/world/rss.xml"}
  ]
}
```

Run `python collect.py local.json`. This replaces the previous output on success. With this single feed, `0 selected 0 failed feeds` means the feed loaded but no items passed the filters. The examples below are illustrative.

| Example headline | Result |
| --- | --- |
| Japan signs trade agreement | 8 points |
| Japan expands rail network | 5 points |
| New trade rules announced | 3 points |
| Japan football team wins | Excluded before scoring |

Matching is case-insensitive and uses substrings, so “trade” also matches “trader”. Each keyword scores once per headline. With nonempty `weights`, at least one keyword must match. Set `weights` to `{}` to keep all topics. Exclusions still apply. Omit `exclude` or use `[]` to disable it. Use positive integers for `hours` and `limit`.

Higher scores come first, with newer items winning ties. If a headline or URL has already been selected, later matches are skipped. URL fragments are ignored, but query parameters are retained.

## Read the output

| JSON key | Meaning |
| --- | --- |
| `utc` | Run timestamp in UTC |
| `raw` | Matching items per label before deduplication and the result limit |
| `failed` | Pairs of feed label and error type for failed feeds |
| `candidates` | Ranked items with country, title, url, source (link hostname), published, score and tags (matched keywords) |

If all feeds fail, the command exits with an error and leaves the previous file in place. If at least one feed succeeds, the output can be partial or empty. Check the exit status, `utc` and `failed` before using it in automation.

## Troubleshooting

- **No matches:** Try empty weights and exclusions, then widen the time window. Items need a valid HTTP(S) link and a timezone-aware RSS `pubDate`. Future dates are skipped.
- **Feed fails:** Check the URL and format. Atom is unsupported. The reader takes at most 3.5 MB per feed, so larger documents may be truncated and fail to parse.
- **Optional live check:** Run `python check_live.py` from main. This script is absent from the v0.2.0 release ZIP. It requests the first feed in `example.json` once, checks uniqueness, scoring and exclusion, and leaves your output untouched. Look for `scoring and exclusion OK`. The headline count varies.

## Feedback and license

[Report an issue](https://github.com/toaruswim-bot/rss-shortlist/issues) with your Python version, a small synthetic RSS sample and the expected result. Remove private feed URLs and credentials. Run the offline tests before proposing changes.

The [MIT license](LICENSE) covers the code. Feed content remains subject to the publisher’s terms. Respect each provider’s access limits.
