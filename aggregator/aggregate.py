#!/usr/bin/env python3
"""Fetch the sources in feeds.yaml, merge and de-duplicate them per output,
and write one RSS 2.0 file per output into docs/.

Usage:
  python aggregator/aggregate.py            # normal run (writes docs/ and state/)
  python aggregator/aggregate.py --check    # probe every source, incl. disabled
                                            # and parked ones; writes nothing
                                            # except the --report file
"""
from __future__ import annotations

import argparse
import calendar
import hashlib
import html
import json
import os
import re
import sys
import time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from pathlib import Path

import feedparser
import requests
import yaml

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "feeds.yaml"
DOCS = ROOT / "docs"
STATE = ROOT / "state"
SEEN_FILE = STATE / "seen.json"
HEALTH_FILE = STATE / "health.json"
CACHE_FILE = STATE / "cache.json"  # not committed; restored via actions/cache
REPORT_FILE = STATE / "report.md"
HISTORY_DIR = ROOT / "history"  # append-only log of every post ever seen

SEEN_RETENTION_DAYS = 45  # forget fingerprints not seen in any feed for this long
RETRY_SKIPPED_HOURS = 24  # auto-skipped sources get one retry per day

NOW = datetime.now(timezone.utc).replace(microsecond=0)


def iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(s: str | None) -> datetime | None:
    if not s:
        return None
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


# --------------------------------------------------------------------------
# Normalisation and fingerprints (must match the Make data stores)
# --------------------------------------------------------------------------

def normalise_link(link: str) -> str:
    """lowercase, strip http(s):// and www., strip trailing /, keep query."""
    s = link.strip().lower()
    s = re.sub(r"^https?://", "", s)
    s = re.sub(r"^www\.", "", s)
    s = s.rstrip("/")
    return s


def normalise_title(title: str) -> str:
    """lowercase, trim, collapse repeated whitespace."""
    return re.sub(r"\s+", " ", title.strip().lower())


def fingerprint(item: "Item", mode: str) -> str:
    if mode == "link_and_updated":
        updated = item.updated or item.published
        stamp = str(calendar.timegm(updated.utctimetuple())) if updated else ""
        key = normalise_link(item.link) + "|" + stamp
    else:  # link_and_title
        key = normalise_link(item.link) + "|" + normalise_title(item.title)
    return hashlib.sha1(key.encode("utf-8")).hexdigest()


# --------------------------------------------------------------------------
# Fetching and parsing
# --------------------------------------------------------------------------

@dataclass
class Item:
    title: str
    link: str
    description: str
    published: datetime | None
    updated: datetime | None
    source_name: str = ""
    source_url: str = ""

    def to_cache(self) -> dict:
        return {
            "title": self.title,
            "link": self.link,
            "description": self.description,
            "published": iso(self.published) if self.published else None,
            "updated": iso(self.updated) if self.updated else None,
        }

    @classmethod
    def from_cache(cls, d: dict) -> "Item":
        return cls(d["title"], d["link"], d["description"],
                   parse_iso(d.get("published")), parse_iso(d.get("updated")))


@dataclass
class FetchResult:
    url: str
    ok: bool
    items: list[Item] = field(default_factory=list)
    status: str = ""
    error: str = ""
    feed_title: str = ""
    site_link: str = ""
    final_url: str = ""
    etag: str | None = None
    last_modified: str | None = None
    not_modified: bool = False
    seconds: float = 0.0


TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"\s+")


def clean_text(raw: str, limit: int) -> str:
    text = html.unescape(TAG_RE.sub(" ", raw or ""))
    text = WS_RE.sub(" ", text).strip()
    if len(text) > limit:
        text = text[: limit - 1].rsplit(" ", 1)[0] + "…"
    return text


def struct_to_dt(st) -> datetime | None:
    if not st:
        return None
    try:
        return datetime.fromtimestamp(calendar.timegm(st), tz=timezone.utc)
    except (OverflowError, ValueError, TypeError):
        return None


BUZZSPROUT_MP3 = re.compile(r"^(https://www\.buzzsprout\.com/\d+/episodes/[^/?#]+)\.mp3$", re.I)


def entry_link(e) -> str:
    """The item's web link. Podcast feeds (e.g. Buzzsprout) often have no
    <link>, only an enclosure, so fall back to a URL guid, then the enclosure."""
    link = (e.get("link") or "").strip()
    if link:
        return link
    guid = (e.get("id") or "").strip()
    if guid.lower().startswith(("http://", "https://")):
        return guid
    for l in e.get("links", []):
        if l.get("rel") == "enclosure" and l.get("href"):
            href = l["href"].strip()
            m = BUZZSPROUT_MP3.match(href)
            return m.group(1) if m else href  # Buzzsprout: episode page, not the mp3
    return ""


def site_url(link: str) -> str:
    """The feed's web page. YouTube playlist feeds give "yt:playlist:<id>"; an
    uploads playlist (UU..., UULF... without Shorts) maps to its channel."""
    m = re.match(r"yt:playlist:(\S+)$", link)
    if not m:
        return link
    pid = m.group(1)
    if pid.startswith("UU") and len(pid) >= 24:
        return f"https://www.youtube.com/channel/UC{pid[-22:]}"
    return f"https://www.youtube.com/playlist?list={pid}"


def user_agent() -> str:
    repo = os.environ.get("GITHUB_REPOSITORY")
    if repo:
        return f"bc-blogs-rss/1.0 (feed aggregator; +https://github.com/{repo})"
    return "bc-blogs-rss/1.0 (feed aggregator)"


def fetch(url: str, cache: dict, settings: dict) -> FetchResult:
    started = time.monotonic()
    headers = {
        "User-Agent": user_agent(),
        "Accept": "application/rss+xml, application/atom+xml, application/xml;q=0.9, text/xml;q=0.8, */*;q=0.5",
    }
    cached = cache.get(url) or {}
    if cached.get("items") is not None:
        if cached.get("etag"):
            headers["If-None-Match"] = cached["etag"]
        if cached.get("last_modified"):
            headers["If-Modified-Since"] = cached["last_modified"]
    res = FetchResult(url=url, ok=False)
    try:
        resp = requests.get(url, headers=headers, timeout=settings["timeout_seconds"])
        res.final_url = resp.url
        res.status = str(resp.status_code)
        if resp.status_code == 304 and cached.get("items") is not None:
            res.ok, res.not_modified = True, True
            res.items = [Item.from_cache(d) for d in cached["items"]]
            res.feed_title = cached.get("feed_title", "")
            res.site_link = cached.get("site_link", "")
            res.etag, res.last_modified = cached.get("etag"), cached.get("last_modified")
            return res
        if resp.status_code >= 400:
            res.error = f"HTTP {resp.status_code}"
            return res
        parsed = feedparser.parse(resp.content)
        if not parsed.entries and (parsed.bozo or not parsed.get("feed")):
            reason = getattr(parsed, "bozo_exception", None)
            res.error = f"not a feed ({type(reason).__name__ if reason else 'no entries'})"
            return res
        limit = settings["description_chars"]
        excludes = [re.compile(p, re.I) for p in settings.get("exclude_link_patterns", [])]
        for e in parsed.entries:
            link = entry_link(e)
            if not link or any(x.search(link) for x in excludes):
                continue
            res.items.append(Item(
                title=clean_text(e.get("title") or "(untitled)", 500),
                link=link,
                description=clean_text(e.get("summary") or e.get("description") or "", limit),
                published=struct_to_dt(e.get("published_parsed")),
                updated=struct_to_dt(e.get("updated_parsed")),
            ))
        res.feed_title = clean_text(parsed.feed.get("title", ""), 200)
        res.site_link = (parsed.feed.get("link") or "").strip()
        res.etag = resp.headers.get("ETag")
        res.last_modified = resp.headers.get("Last-Modified")
        res.ok = True
        return res
    except requests.RequestException as exc:
        res.error = f"{type(exc).__name__}: {str(exc)[:200]}"
        return res
    except Exception as exc:  # never let one source break the run
        res.error = f"{type(exc).__name__}: {str(exc)[:200]}"
        return res
    finally:
        res.seconds = round(time.monotonic() - started, 2)


# --------------------------------------------------------------------------
# State helpers
# --------------------------------------------------------------------------

def load_json(path: Path, default):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return default


def write_if_changed(path: Path, data: str | bytes) -> bool:
    raw = data.encode("utf-8") if isinstance(data, str) else data
    if path.exists() and path.read_bytes() == raw:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    return True


def dump_json(obj) -> str:
    return json.dumps(obj, indent=1, ensure_ascii=False, sort_keys=True) + "\n"


def should_skip(health: dict, threshold: int) -> bool:
    if not health or health.get("consecutive_failures", 0) < threshold:
        return False
    last = parse_iso(health.get("last_attempt"))
    return bool(last and NOW - last < timedelta(hours=RETRY_SKIPPED_HOURS))


# --------------------------------------------------------------------------
# RSS output
# --------------------------------------------------------------------------

ATOM_NS = "http://www.w3.org/2005/Atom"
ET.register_namespace("atom", ATOM_NS)


def build_rss(key: str, out_cfg: dict, items: list[dict], site_url: str) -> bytes:
    rss = ET.Element("rss", {"version": "2.0"})
    ch = ET.SubElement(rss, "channel")
    feed_url = site_url.rstrip("/") + f"/{key}.xml"
    ET.SubElement(ch, "title").text = out_cfg["title"]
    ET.SubElement(ch, "link").text = site_url
    ET.SubElement(ch, "description").text = f"{out_cfg['title']}: merged and de-duplicated feed"
    ET.SubElement(ch, "language").text = "en"
    ET.SubElement(ch, f"{{{ATOM_NS}}}link", {"href": feed_url, "rel": "self", "type": "application/rss+xml"})
    # lastBuildDate = newest item, so the file only changes when content does
    newest = max((parse_iso(i["date"]) for i in items), default=NOW)
    ET.SubElement(ch, "lastBuildDate").text = format_datetime(newest, usegmt=True)
    ET.SubElement(ch, "ttl").text = "30"
    for i in items:
        it = ET.SubElement(ch, "item")
        ET.SubElement(it, "title").text = i["title"]
        ET.SubElement(it, "link").text = i["link"]
        ET.SubElement(it, "guid", {"isPermaLink": "false"}).text = i["guid"]
        ET.SubElement(it, "pubDate").text = format_datetime(parse_iso(i["date"]), usegmt=True)
        if i["description"]:
            ET.SubElement(it, "description").text = i["description"]
        ET.SubElement(it, "source", {"url": i["source_url"]}).text = i["source_name"]
    ET.indent(rss, space="  ")
    return b'<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(rss, encoding="utf-8") + b"\n"


# --------------------------------------------------------------------------
# History: history/YYYY-MM.jsonl, one line per post the first time any source
# shows it (by the month it was logged). Never pruned; the RSS files are capped
# but this keeps everything for stats.
# --------------------------------------------------------------------------

def load_history() -> list[dict]:
    out = []
    for f in sorted(HISTORY_DIR.glob("*.jsonl")):
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                out.append(json.loads(line))
    return out


def append_history(records: list[dict]) -> None:
    if not records:
        return
    HISTORY_DIR.mkdir(exist_ok=True)
    records = sorted(records, key=lambda r: (r["output"], r["date"] or "", r["guid"]))
    path = HISTORY_DIR / f"{iso(NOW)[:7]}.jsonl"
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="probe every source (incl. disabled/parked), write only --report")
    ap.add_argument("--report", default=None, help="markdown report path for --check")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252

    config = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    settings = config["settings"]
    outputs = config["outputs"]

    seen = load_json(SEEN_FILE, {})
    health = load_json(HEALTH_FILE, {})
    cache = {} if args.check else load_json(CACHE_FILE, {})

    # Work out which URLs to fetch this run.
    to_fetch: dict[str, str] = {}  # url -> name (first one wins)
    skipped: list[str] = []
    for key, out in outputs.items():
        if not args.check and out.get("publish", True) is False:
            continue
        for src in out["sources"]:
            url = src["url"]
            if args.check:
                to_fetch.setdefault(url, src["name"])
                continue
            if src.get("enabled", True) is False:
                continue
            if should_skip(health.get(url), settings["auto_skip_after_failures"]):
                skipped.append(url)
                continue
            to_fetch.setdefault(url, src["name"])

    t0 = time.monotonic()
    with ThreadPoolExecutor(max_workers=settings["max_workers"]) as pool:
        results = dict(zip(to_fetch, pool.map(lambda u: fetch(u, cache, settings), to_fetch)))
    elapsed = time.monotonic() - t0

    if args.check:
        return write_check_report(results, outputs, args.report, elapsed)

    # Update health and cache.
    new_cache = {}
    for url, r in results.items():
        h = health.setdefault(url, {})
        h["name"] = to_fetch[url]
        # Health only changes when something real changes (a failure, a new day,
        # a different item count), so most runs don't commit anything.
        if r.ok:
            h["last_success"] = iso(NOW)[:10]
            h["consecutive_failures"] = 0
            h["item_count"] = len(r.items)
            h["last_status"] = "ok"
            h.pop("last_attempt", None)
            dates = [i.published or i.updated for i in r.items if (i.published or i.updated)]
            h["newest_item"] = iso(min(max(dates), NOW))[:10] if dates else None
            if r.site_link:
                h["site"] = site_url(r.site_link)
            new_cache[url] = {
                "etag": r.etag, "last_modified": r.last_modified, "feed_title": r.feed_title,
                "site_link": r.site_link,
                "items": [i.to_cache() for i in r.items],
            }
        else:
            h["consecutive_failures"] = h.get("consecutive_failures", 0) + 1
            h["last_attempt"] = iso(NOW)
            h["last_error"] = r.error
            h["last_error_at"] = iso(NOW)
            h["last_status"] = r.status or "error"
            if url in cache:
                new_cache[url] = cache[url]  # keep old validators/items
    for url in skipped:
        if url in cache:
            new_cache[url] = cache[url]
    # Drop health entries for sources no longer in feeds.yaml.
    all_urls = {s["url"] for o in outputs.values() for s in o["sources"]}
    health = {u: h for u, h in health.items() if u in all_urls}

    # Items per source for this run. A source that failed or was skipped falls
    # back to its last good items, so a brief outage doesn't pull its posts out
    # of the feed (and put them back next run).
    items_by_url: dict[str, list[Item]] = {}
    stale: set[str] = set()
    for url in list(results) + skipped:
        r = results.get(url)
        if r and r.ok:
            items_by_url[url] = r.items
        elif cache.get(url, {}).get("items") is not None:
            items_by_url[url] = [Item.from_cache(d) for d in cache[url]["items"]]
            stale.add(url)

    history = load_history()
    logged = {(h["output"], h["guid"]) for h in history}
    # Sources we already have a baseline for. Needed by ignore_pub_date: on a
    # source's very first run its whole back catalogue is "new", and that
    # shouldn't flood the feed.
    known_sources = {(h["output"], h["source"]) for h in history}
    new_history: list[dict] = []
    published: dict[str, list[dict]] = {}

    summary = {}
    for key, out in outputs.items():
        if out.get("publish", True) is False:
            continue
        mode = out.get("dedupe", "link_and_title")
        max_age = timedelta(days=out.get("max_age_days", 21))
        out_seen = seen.setdefault(key, {})
        merged: dict[str, dict] = {}
        ok = total = 0
        for src in out["sources"]:
            if src.get("enabled", True) is False:
                continue
            total += 1
            src_items = items_by_url.get(src["url"])
            if src_items is None:
                continue
            if src["url"] not in stale:
                ok += 1
            # ignore_pub_date: the source back-dates its posts, so a post we
            # have never seen before is dated by when it first appeared here,
            # whatever its pubDate says. Posts already in history keep their
            # feed date, and a source's first run only sets the baseline.
            ignore_pub_date = src.get("ignore_pub_date", False) and (key, src["url"]) in known_sources
            for item in src_items:
                fp = fingerprint(item, mode)
                feed_date = item.published or item.updated
                brand_new = (key, fp) not in logged  # first time we've ever seen this post
                if brand_new and ignore_pub_date:
                    feed_date = NOW
                if brand_new:
                    logged.add((key, fp))
                    new_history.append({
                        "output": key, "guid": fp, "source": src["url"],
                        "date": iso(min(feed_date, NOW)) if feed_date else None,
                        "first_seen": iso(NOW), "title": item.title, "link": item.link,
                    })
                rec = out_seen.get(fp)
                if rec is None:
                    if feed_date and NOW - feed_date > max_age:
                        continue  # already too old to publish; don't bloat seen.json
                    rec = {"first_seen": iso(NOW), "date": iso(min(feed_date or NOW, NOW))}
                    out_seen[fp] = rec
                rec["last_seen"] = iso(NOW)[:10]  # date only, keeps seen.json churn low
                if fp in merged:
                    continue  # same post from another source: keep the first
                merged[fp] = {
                    "guid": fp, "title": item.title, "link": item.link,
                    "description": item.description, "date": rec["date"],
                    "source_name": src["name"], "source_url": src["url"],
                }
        fresh = [m for m in merged.values() if NOW - parse_iso(m["date"]) <= max_age]
        fresh.sort(key=lambda m: (m["date"], m["guid"]), reverse=True)
        fresh = fresh[: out.get("max_items", 100)]
        write_if_changed(DOCS / f"{key}.xml", build_rss(key, out, fresh, settings["site_url"]))
        summary[key] = {"title": out["title"], "items": len(fresh), "sources_ok": ok, "sources_total": total}
        published[key] = fresh

        # Forget fingerprints that have dropped out of every feed for a while.
        cutoff = NOW - timedelta(days=SEEN_RETENTION_DAYS)
        seen[key] = {fp: r for fp, r in out_seen.items() if (r.get("last_seen") or r["first_seen"][:10]) >= iso(cutoff)[:10]}

    write_if_changed(SEEN_FILE, dump_json(seen))
    write_if_changed(HEALTH_FILE, dump_json(health))
    write_if_changed(CACHE_FILE, json.dumps(new_cache, ensure_ascii=False))
    append_history(new_history)
    history += new_history
    import site_builder  # local module
    site_builder.build(config, summary, published, health, history, NOW)
    write_if_changed(DOCS / ".nojekyll", "")

    report = build_report(summary, results, health, skipped, elapsed, settings)
    write_if_changed(REPORT_FILE, report)

    # WhatsApp posting is a separate workflow step (aggregator/notify.py --post),
    # so the API key is never in this process.
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(report)
    print(report)
    return 0


def build_report(summary, results, health, skipped, elapsed, settings) -> str:
    lines = ["# Aggregator run", "", f"Fetched {len(results)} sources in {elapsed:.1f}s.", ""]
    lines += ["| Output | Items | Sources OK |", "|---|---|---|"]
    for k, s in summary.items():
        lines.append(f"| {k} | {s['items']} | {s['sources_ok']}/{s['sources_total']} |")
    failing = [(u, h) for u, h in health.items() if h.get("consecutive_failures", 0) > 0]
    if failing:
        lines += ["", "## Failing sources", "", "| Source | Failures | Last error | Last success |", "|---|---|---|---|"]
        for u, h in sorted(failing, key=lambda x: -x[1]["consecutive_failures"]):
            flag = " (auto-skipped)" if h["consecutive_failures"] >= settings["auto_skip_after_failures"] else ""
            lines.append(f"| [{h.get('name', u)}]({u}) | {h['consecutive_failures']}{flag} | {h.get('last_error', '')} | {h.get('last_success', 'never')} |")
    empty = [(u, h) for u, h in health.items() if h.get("consecutive_failures", 0) == 0 and h.get("item_count") == 0]
    if empty:
        lines += ["", "## Sources returning no items", ""]
        lines += [f"- [{h.get('name', u)}]({u})" for u, h in empty]
    if skipped:
        lines += ["", f"{len(skipped)} source(s) auto-skipped this run (retry every {RETRY_SKIPPED_HOURS}h)."]
    return "\n".join(lines) + "\n"


def write_check_report(results, outputs, path, elapsed) -> int:
    lines = ["# Source check", "", f"Probed {len(results)} sources in {elapsed:.1f}s on {iso(NOW)}.", "",
             "| Output | Enabled | Source | Result | Items | Newest item | Feed title | Final URL |",
             "|---|---|---|---|---|---|---|---|"]
    for key, out in outputs.items():
        for src in out["sources"]:
            r = results[src["url"]]
            dates = [i.published or i.updated for i in r.items if (i.published or i.updated)]
            newest = iso(max(dates))[:10] if dates else ""
            moved = r.final_url if r.final_url and r.final_url.rstrip("/") != src["url"].rstrip("/") else ""
            res = "OK" if r.ok else f"FAIL {r.error}"
            enabled = "yes" if src.get("enabled", True) and out.get("publish", True) else "no"
            lines.append(f"| {key} | {enabled} | [{src['name']}]({src['url']}) | {res} | {len(r.items)} | {newest} | {r.feed_title} | {moved} |")
    text = "\n".join(lines) + "\n"
    if path:
        Path(path).write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
