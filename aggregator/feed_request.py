#!/usr/bin/env python3
"""Check a requested feed and (optionally) add it to feeds.yaml.

Used by the "Add a blog feed" GitHub issue workflow, and handy locally:

  python aggregator/feed_request.py --url https://example.com --name "Example" --output blogs
  python aggregator/feed_request.py --url ... --name ... --output blogs --apply

In the workflow the request comes from the issue form, passed via the
ISSUE_BODY / ISSUE_NUMBER environment variables (never interpolated into
shell). Writes a markdown comment to --comment-file.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin

import requests
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aggregate as agg  # noqa: E402

BC_WORDS = re.compile(
    r"business central|\bbc\d*\b|dynamics|\bnav(ision)?\b|\bal\b|d365|copilot|erp|power platform",
    re.I,
)
STALE_DAYS = 180


# --------------------------------------------------------------------------
# Issue form parsing
# --------------------------------------------------------------------------

FIELD_MAP = {
    "feed name": "name",
    "feed or site url": "url",
    "which feed?": "output",
    "notes": "notes",
}


def parse_issue_body(body: str) -> dict:
    """Issue forms render as '### Label\\n\\nvalue' sections."""
    out: dict[str, str] = {}
    for section in re.split(r"^### ", body or "", flags=re.M)[1:]:
        label, _, value = section.partition("\n")
        key = FIELD_MAP.get(label.strip().lower())
        value = value.strip()
        if key and value and value != "_No response_":
            out[key] = value
    if "output" in out:  # dropdown text like "D365 BC Blogs (blogs)"
        m = re.search(r"\((\w+)\)\s*$", out["output"])
        out["output"] = m.group(1) if m else out["output"].strip().lower()
    return out


# --------------------------------------------------------------------------
# Feed discovery and checks
# --------------------------------------------------------------------------

class _AltLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.found: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag != "link":
            return
        a = {k.lower(): (v or "") for k, v in attrs}
        if "alternate" in a.get("rel", "").lower() and re.search(r"(rss|atom)\+xml", a.get("type", ""), re.I):
            if a.get("href"):
                self.found.append(a["href"])


def discover(url: str, settings: dict) -> list[str]:
    """Feed URLs advertised by an HTML page, plus common fallbacks."""
    try:
        resp = requests.get(url, timeout=settings["timeout_seconds"], headers={"User-Agent": agg.user_agent()})
    except requests.RequestException:
        return []
    p = _AltLinks()
    try:
        p.feed(resp.text[:500_000])
    except Exception:
        pass
    found = [urljoin(resp.url, h) for h in p.found]
    # Skip comment feeds when a main feed is also advertised.
    main = [f for f in found if "comments" not in f.lower()]
    base = resp.url.rstrip("/")
    fallbacks = [f"{base}/feed/", f"{base}/feed.xml", f"{base}/index.xml", f"{base}/rss.xml", f"{base}/blog-feed.xml"]
    seen, ordered = set(), []
    for f in (main or found) + fallbacks:
        if f not in seen:
            seen.add(f)
            ordered.append(f)
    return ordered


def find_existing(config: dict, url: str) -> list[tuple[str, dict]]:
    n = agg.normalise_link(url)
    hits = []
    for key, out in config["outputs"].items():
        for src in out["sources"]:
            if agg.normalise_link(src["url"]) == n:
                hits.append((key, src))
    return hits


def published_overlap(links: list[str], config: dict) -> dict[str, int]:
    """Which current sources already carry these posts (via another URL,
    e.g. an rss.app proxy)? Uses the fetch cache (every source's latest items,
    when available) plus the committed docs/*.xml outputs."""
    import xml.etree.ElementTree as ET
    wanted = {agg.normalise_link(l) for l in links}
    hits: dict[str, int] = {}
    names = {s["url"]: s["name"] for o in config["outputs"].values() for s in o["sources"]}
    cache = agg.load_json(agg.CACHE_FILE, {})
    for url, entry in cache.items():
        n = sum(agg.normalise_link(i["link"]) in wanted for i in entry.get("items") or [])
        if n and url in names:
            hits[names[url]] = n
    if hits:
        return hits
    for f in agg.DOCS.glob("*.xml"):
        try:
            items = ET.parse(f).getroot().findall("channel/item")
        except ET.ParseError:
            continue
        for it in items:
            if agg.normalise_link(it.findtext("link") or "") in wanted:
                src = it.findtext("source") or "?"
                hits[src] = hits.get(src, 0) + 1
    return hits


def history_overlap(items: list, config: dict) -> dict[str, int]:
    """Which sources already gave us these posts, by link OR title, in the full
    history log? Catches a blog cross-posting the same articles on another site
    (e.g. a LinkedIn newsletter and a blog), where the links differ."""
    norm_title = lambda t: re.sub(r"\W+", " ", (t or "").lower()).strip()
    names = {s["url"]: s["name"] for o in config["outputs"].values() for s in o["sources"]}
    by_link, by_title = {}, {}
    for h in agg.load_history():
        src = names.get(h["source"], h["source"])
        by_link.setdefault(agg.normalise_link(h.get("link") or ""), src)
        if len(norm_title(h["title"]).split()) >= 4:  # short titles ("Release notes") match by chance
            by_title.setdefault(norm_title(h["title"]), src)
    hits: dict[str, int] = {}
    for i in items:
        src = by_link.get(agg.normalise_link(i.link)) or by_title.get(norm_title(i.title))
        if src:
            hits[src] = hits.get(src, 0) + 1
    return hits


def check(url: str, config: dict) -> dict:
    settings = config["settings"]
    tried = []
    r = agg.fetch(url, {}, settings)
    tried.append(url)
    feed_url = url if r.ok and r.items else None
    if not feed_url:
        for cand in discover(url, settings)[:6]:
            if cand in tried:
                continue
            tried.append(cand)
            rc = agg.fetch(cand, {}, settings)
            if rc.ok and rc.items:
                r, feed_url = rc, cand
                break
    result = {"requested": url, "feed_url": feed_url, "tried": tried, "error": None if feed_url else (r.error or "no feed found")}
    if not feed_url:
        return result
    dates = [i.published or i.updated for i in r.items if (i.published or i.updated)]
    newest = max(dates) if dates else None
    titles = [i.title for i in r.items]
    result.update(
        feed_title=r.feed_title,
        item_count=len(r.items),
        newest=agg.iso(newest)[:10] if newest else None,
        stale=bool(newest and agg.NOW - newest > timedelta(days=STALE_DAYS)),
        bc_matches=sum(bool(BC_WORDS.search(t)) for t in titles),
        sample=titles[:5],
        existing=find_existing(config, feed_url) + (find_existing(config, url) if url != feed_url else []),
        overlap=published_overlap([i.link for i in r.items], config),
        known=history_overlap(r.items, config),
    )
    return result


# --------------------------------------------------------------------------
# Editing feeds.yaml (text insert, so comments and layout are kept)
# --------------------------------------------------------------------------

def add_source(config_text: str, output: str, name: str, url: str, note: str) -> str:
    lines = config_text.split("\n")
    try:
        start = lines.index(f"  {output}:")
    except ValueError:
        raise SystemExit(f"output '{output}' not found in feeds.yaml")
    end = len(lines)
    for i in range(start + 1, len(lines)):
        if re.match(r"^  \S", lines[i]) or re.match(r"^\S", lines[i]):
            end = i
            break
    while end > start and lines[end - 1].strip() == "":
        end -= 1
    q = lambda s: json.dumps(s, ensure_ascii=False)
    entry = [
        f"      - name: {q(name)}",
        f"        url: {q(url)}",
        '        group: "Requested"',
        f"        note: {q(note)}",
    ]
    return "\n".join(lines[:end] + entry + lines[end:])


# --------------------------------------------------------------------------
# Comment text
# --------------------------------------------------------------------------

def comment(req: dict, res: dict | None, problems: list[str], applied: bool) -> str:
    L = []
    if applied:
        L.append(f"✅ Added **{req['name']}** to the `{req['output']}` feed (`{res['feed_url']}`). "
                 "The aggregator has been started, so it should appear within a few minutes.")
        return "\n".join(L) + "\n"
    if problems:
        L.append("❌ **This request can't be added yet:**\n")
        L += [f"- {p}" for p in problems]
        L.append("\nEdit the issue to fix it and the check will run again.")
    else:
        L.append("✅ **Feed check passed.**")
    if res and res.get("feed_url"):
        L += ["", "| | |", "|---|---|",
              f"| Feed URL | {res['feed_url']} |",
              f"| Feed title | {res.get('feed_title') or '(none)'} |",
              f"| Items | {res['item_count']} |",
              f"| Newest post | {res['newest'] or 'no dates in feed'}{' ⚠️ over 6 months old' if res['stale'] else ''} |",
              f"| BC-looking titles | {res['bc_matches']} of {res['item_count']} |"]
        if res.get("known"):
            where = ", ".join(f"{s} ({n})" for s, n in res["known"].items())
            L.append(f"| Already in history | ⚠️ {sum(res['known'].values())} of {res['item_count']} posts, "
                     f"by link or title: {where} |")
        if res["sample"]:
            L += ["", "<details><summary>Latest titles</summary>", ""]
            L += [f"- {t}" for t in res["sample"]]
            L += ["", "</details>"]
    if not problems:
        L += ["", "A maintainer will review it and add the `approved` label to add it to the feed."]
    return "\n".join(L) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url")
    ap.add_argument("--name")
    ap.add_argument("--output")
    ap.add_argument("--from-issue", action="store_true", help="read ISSUE_BODY / ISSUE_NUMBER from env")
    ap.add_argument("--apply", action="store_true", help="add the source to feeds.yaml if the check passes")
    ap.add_argument("--comment-file")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    issue_no = os.environ.get("ISSUE_NUMBER")
    if args.from_issue:
        req = parse_issue_body(os.environ.get("ISSUE_BODY", ""))
    else:
        req = {"url": args.url, "name": args.name, "output": args.output}

    config_text = agg.CONFIG.read_text(encoding="utf-8")
    config = yaml.safe_load(config_text)
    publishable = [k for k, o in config["outputs"].items() if o.get("publish", True)]

    problems = []
    url = (req.get("url") or "").strip()
    if not re.match(r"^https?://\S+$", url):
        problems.append("The URL is missing or isn't a valid http(s) link.")
    if not (req.get("name") or "").strip():
        problems.append("The feed name is missing.")
    if req.get("output") not in publishable:
        problems.append(f"Pick one of these feeds: {', '.join(publishable)}.")

    res = None
    if url and not any("URL" in p for p in problems):
        res = check(url, config)
        if not res["feed_url"]:
            problems.append(f"No working RSS/Atom feed found ({res['error']}). Tried: " + ", ".join(res["tried"]))
        elif res["existing"]:
            where = "; ".join(f"`{k}`: {s['name']}" + (" (disabled)" if s.get("enabled") is False else "") for k, s in res["existing"])
            problems.append(f"This feed is already in feeds.yaml ({where}).")
        elif res["overlap"]:
            where = ", ".join(f"{s} ({n} posts)" for s, n in res["overlap"].items())
            problems.append(f"Its posts already appear in the feed via another source: {where}. "
                            "It's probably already included under a different URL.")
        elif sum(res["known"].values()) * 2 >= res["item_count"]:
            where = ", ".join(f"{s} ({n})" for s, n in res["known"].items())
            problems.append(f"{sum(res['known'].values())} of its {res['item_count']} posts are already in the "
                            f"history, by link or title: {where}. It's probably already included, "
                            "or cross-posts what another source publishes.")

    applied = False
    if args.apply and not problems:
        note = f"Added {agg.iso(agg.NOW)[:10]}" + (f" via issue #{issue_no}" if issue_no else "")
        new_text = add_source(config_text, req["output"], req["name"].strip(), res["feed_url"], note)
        yaml.safe_load(new_text)  # must still parse
        agg.CONFIG.write_text(new_text, encoding="utf-8", newline="\n")
        applied = True

    text = comment(req, res, problems, applied)
    if args.comment_file:
        Path(args.comment_file).write_text(text, encoding="utf-8")
    print(text)
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"ok={'true' if not problems else 'false'}\napplied={'true' if applied else 'false'}\n")
            name = re.sub(r"[\r\n]+", " ", (req.get("name") or "").strip())  # one line, no quotes
            f.write(f"name={name}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
