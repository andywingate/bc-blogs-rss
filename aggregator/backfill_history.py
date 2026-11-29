#!/usr/bin/env python3
"""Backfill history/ from a WhatsApp group chat export.

History logging started on 29 Nov 2026, so the stats pages had almost nothing
before then. The WhatsApp groups go back further: every "D365 BC Bot" message
is "title link", posted when the old Make scenarios first saw the post. This
adds one history record per such post that history doesn't already have:

  date / first_seen   the WhatsApp message time (UK local time -> UTC)
  guid                the output's usual fingerprint
  source              the matching source in feeds.yaml, when the link shows which
                      one (blog host, GitHub repo); otherwise "whatsapp-archive"
  via                 "whatsapp", so backfilled records can always be told apart

Posting is unaffected: it uses state/sent.json, not history.

  python aggregator/backfill_history.py --output learn ".temp/MS Learn Updates/chat.txt"          # dry run
  python aggregator/backfill_history.py --output learn ".temp/MS Learn Updates/chat.txt" --apply
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aggregate as agg  # noqa: E402

LINE = re.compile(r"^\[(\d{1,2})/(\d{1,2})/(\d{2}), (\d{1,2}):(\d{2}):(\d{2})\s?([AP]M)\] D365 BC Bot: (.*?) (https?://\S+)\s*$")
UNMATCHED = "whatsapp-archive"


def uk_to_utc(local: datetime) -> datetime:
    """UK time to UTC: BST (UTC+1) from 01:00 UTC on the last Sunday of March
    to 01:00 UTC on the last Sunday of October, GMT otherwise."""
    def last_sunday(month: int) -> datetime:
        d = datetime(local.year, month + 1, 1) - timedelta(days=1)
        return d - timedelta(days=(d.weekday() + 1) % 7)
    start, end = last_sunday(3) + timedelta(hours=1), last_sunday(10) + timedelta(hours=1)
    bst = start <= local - timedelta(hours=1) < end
    return (local - timedelta(hours=1 if bst else 0)).replace(tzinfo=timezone.utc)


def parse_chat(path: str) -> list[dict]:
    posts = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        m = LINE.match(line.replace(" ", " "))
        if not m:
            continue
        mo, d, y, h, mi, s, ampm, title, link = m.groups()
        hour = int(h) % 12 + (12 if ampm == "PM" else 0)
        at = uk_to_utc(datetime(2000 + int(y), int(mo), int(d), hour, int(mi), int(s)))
        posts.append({"title": title.strip(), "link": link.rstrip(".,)"), "at": at})
    return posts


def source_for(link: str, output: str, sources: list[dict], by_link: dict, by_host: dict) -> str:
    norm = agg.normalise_link(link)
    if norm in by_link:
        return by_link[norm]
    if output == "github":
        m = re.match(r"https?://github\.com/microsoft/([^/]+)/commit/", link, re.I)
        for s in sources:
            if m and f"/microsoft/{m.group(1).lower()}/" in s["url"].lower():
                return s["url"]
        return UNMATCHED
    host = urlsplit(link).netloc.lower().removeprefix("www.")
    return by_host.get(host, UNMATCHED)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("chat", help="WhatsApp chat export (chat.txt)")
    ap.add_argument("--output", required=True, help="blogs, learn or github")
    ap.add_argument("--apply", action="store_true", help="append to history/ (default: dry run)")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    config = yaml.safe_load((agg.ROOT / "feeds.yaml").read_text(encoding="utf-8"))
    out = config["outputs"][args.output]
    mode = out.get("dedupe", "link_and_title")
    history = [h for h in agg.load_history() if h["output"] == args.output]

    # Where existing history shows which source a link or host comes from.
    by_link = {agg.normalise_link(h["link"]): h["source"] for h in history if h.get("link")}
    host_votes: dict[str, Counter] = {}
    for h in history:
        if h.get("link"):
            host_votes.setdefault(urlsplit(h["link"]).netloc.lower().removeprefix("www."), Counter())[h["source"]] += 1
    by_host = {host: votes.most_common(1)[0][0] for host, votes in host_votes.items()
               if votes.most_common(1)[0][1] > sum(votes.values()) / 2 and host != "learn.microsoft.com"}
    # Then each source's own site, for hosts history hasn't seen yet.
    health = json.loads((agg.ROOT / "state" / "health.json").read_text(encoding="utf-8"))
    site_votes: dict[str, set] = {}
    for s in out["sources"]:
        site = (health.get(s["url"]) or {}).get("site") or ""
        host = urlsplit(site).netloc.lower().removeprefix("www.")
        if host and not host.endswith("youtube.com"):
            site_votes.setdefault(host, set()).add(s["url"])
    for host, urls in site_votes.items():
        if len(urls) == 1 and host not in host_votes and host != "learn.microsoft.com":
            by_host[host] = next(iter(urls))
    if args.output == "learn":
        by_host.update({"support.microsoft.com": s["url"] for s in out["sources"] if "support.microsoft.com" in s["url"]})

    # Learn re-posts a page for each real update, so there it's link + day;
    # elsewhere a link is one post.
    def key(link: str, at: datetime) -> tuple:
        return (agg.normalise_link(link), at.date()) if mode == "link_and_updated" else (agg.normalise_link(link),)

    have = set()
    for h in history:
        if h.get("link"):
            at = agg.parse_iso(h.get("date") or h["first_seen"])
            for shift in (-1, 0, 1):  # feed dates and WhatsApp times can straddle midnight
                have.add(key(h["link"], at + timedelta(days=shift)))
    guids = {h["guid"] for h in history}

    new, skipped = [], Counter()
    for p in parse_chat(args.chat):
        if args.output == "blogs" and re.match(r"https?://github\.com/[^/]+/[^/]+/commit/", p["link"]):
            skipped["commit posted to the blogs group"] += 1
            continue
        k = key(p["link"], p["at"])
        if k in have:
            skipped["already in history"] += 1
            continue
        item = agg.Item(p["title"], p["link"], "", p["at"], p["at"])
        fp = agg.fingerprint(item, mode)
        if fp in guids:
            skipped["already in history"] += 1
            continue
        have.add(k)
        guids.add(fp)
        new.append({"output": args.output, "guid": fp,
                    "source": source_for(p["link"], args.output, out["sources"], by_link, by_host),
                    "date": agg.iso(p["at"]), "first_seen": agg.iso(p["at"]),
                    "title": p["title"], "link": p["link"], "via": "whatsapp"})

    months = Counter(r["date"][:7] for r in new)
    unmatched = sum(r["source"] == UNMATCHED for r in new)
    print(f"{args.output}: {len(new)} post(s) to add, {unmatched} without a known source; skipped {dict(skipped)}")
    for m in sorted(months):
        print(f"  {m}: {months[m]}")
    if args.apply and new:
        agg.append_history(new)
        print(f"appended to history/{agg.iso(agg.NOW)[:7]}.jsonl")
    return 0


if __name__ == "__main__":
    sys.exit(main())
