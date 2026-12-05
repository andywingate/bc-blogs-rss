"""Builds the GitHub Pages site in docs/: a home page and one stats page per
published feed, from feeds.yaml, state/health.json and the history log.

Pages only use day-level dates (never the run time), so a run that finds
nothing new doesn't change them.
"""
from __future__ import annotations

import html
import json
import os
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
ASSETS = Path(__file__).resolve().parent / "site_assets"

QUIET_DAYS = 180
REPO = os.environ.get("GITHUB_REPOSITORY", "andywingate/bc-blogs-rss")


def e(s) -> str:
    return html.escape("" if s is None else str(s), quote=True)


def safe_url(u: str | None) -> str:
    u = (u or "").strip()
    return u if u.lower().startswith(("http://", "https://")) else ""


# --------------------------------------------------------------------------
# WhatsApp invite: kept out of plain text (repo and page source) so scrapers
# don't pick it up. Not security, just a step bots won't take.
#   python aggregator/site_builder.py --encode-invite https://chat.whatsapp.com/...
# then paste the output into feeds.yaml settings.whatsapp_invite.
# --------------------------------------------------------------------------

_KEY = b"d365bc-feeds"


def obfuscate(text: str) -> str:
    import base64
    raw = text.encode("utf-8")
    return base64.b64encode(bytes(c ^ _KEY[i % len(_KEY)] for i, c in enumerate(raw))).decode()


def deobfuscate(blob: str) -> str:
    import base64
    raw = base64.b64decode(blob)
    return bytes(c ^ _KEY[i % len(_KEY)] for i, c in enumerate(raw)).decode("utf-8")


def qr_svg(link: str) -> str:
    import io
    import segno
    buf = io.BytesIO()
    segno.make(link, error="m").save(buf, kind="svg", scale=6, border=2, dark="#0f1e2a", light="#ffffff",
                                     xmldecl=False, svgns=True, nl=False)
    return buf.getvalue().decode("utf-8")


def join_page(invite_blob: str) -> str:
    link = deobfuscate(invite_blob)
    # The QR is shown openly; only the tappable link waits behind the question.
    payload = obfuscate(json.dumps({"link": link}))
    body = f"""
<p class="crumb"><a href="./">← All feeds</a></p>
<h1>Join the WhatsApp community</h1>
<p class="lede">New Business Central posts from these feeds, posted to WhatsApp as they're published. The community has three groups:</p>
<ul class="groups">
  <li><strong>D365 Business Central</strong><span>Community blogs, videos, podcasts and newsletters (<a href="blogs.html">D365 BC Blogs</a>)</span></li>
  <li><strong>MS Learn Updates</strong><span>New and updated Business Central pages on Microsoft Learn (<a href="learn.html">D365 BC Learn Updates</a>)</span></li>
  <li><strong>Recent Commits</strong><span>Commits to Microsoft's BC repos on GitHub (<a href="github.html">D365 BC Repo Commits</a>)</span></li>
</ul>

<div class="join join-grid" data-invite="{e(payload)}">
  <div class="join-scan">
    <h2>Scan to join</h2>
    <div class="qr" role="img" aria-label="QR code for the WhatsApp community invite">{qr_svg(link)}</div>
    <p class="note">Point your phone's camera at the code.</p>
  </div>
  <div class="join-tap">
    <h2>On your phone?</h2>
    <form class="join-step" id="join-form">
      <label for="join-answer">Answer this to get the join link: what does BC stand for in D365 BC?</label>
      <div class="join-row">
        <input id="join-answer" name="answer" type="text" autocomplete="off" required>
        <button class="button" type="submit">Get the link</button>
      </div>
    </form>
    <div class="join-step" id="join-result" hidden>
      <p class="join-thanks">Thanks! Tap to open the invite in WhatsApp.</p>
      <p><a class="button" id="join-link" href="#" rel="noopener">Join on WhatsApp</a></p>
    </div>
    <noscript><p class="note">The join link needs JavaScript. Scan the QR code instead.</p></noscript>
    <p class="note">Once you're in the community, join whichever groups you want.</p>
  </div>
</div>
"""
    return body


PROXY_HOSTS = ("rss.app", "feeds.feedburner.com", "feeds.buzzsprout.com", "www.youtube.com", "zapier.com")


def site_from_feed(feed_url: str) -> str:
    """Fallback site link: the feed's own domain, unless it's a feed proxy."""
    from urllib.parse import urlparse
    u = urlparse(feed_url)
    if u.scheme not in ("http", "https") or u.netloc in PROXY_HOSTS:
        return ""
    return f"{u.scheme}://{u.netloc}/"


def short_date(d: str | None) -> str:
    if not d:
        return "—"
    dt = datetime.strptime(d[:10], "%Y-%m-%d")
    return f"{dt.day} {dt:%b}"


def fmt_date(d: str | None) -> str:
    if not d:
        return "—"
    dt = datetime.strptime(d[:10], "%Y-%m-%d")
    return f"{dt.day} {dt:%b %Y}"


def item_day(h: dict) -> str:
    return (h.get("date") or h["first_seen"])[:10]


def write_if_changed(path: Path, text: str) -> None:
    raw = text.encode("utf-8")
    if path.exists() and path.read_bytes() == raw:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)


# --------------------------------------------------------------------------
# Page shell
# --------------------------------------------------------------------------

def asset_version(name: str) -> str:
    """Short content hash, so browsers fetch a changed CSS/JS file straight away
    instead of using a cached copy (GitHub Pages sends max-age=600)."""
    import hashlib
    return hashlib.sha1((ASSETS / name).read_bytes()).hexdigest()[:10]


def page(title: str, body: str, description: str = "") -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<link rel="icon" type="image/svg+xml" href="assets/favicon.svg?v={asset_version('favicon.svg')}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="assets/style.css?v={asset_version('style.css')}">
<link rel="alternate" type="application/rss+xml" title="D365 BC Blogs" href="blogs.xml">
<script>
  (function () {{
    var t = null;
    try {{ t = localStorage.getItem('theme'); }} catch (err) {{}}
    if (t !== 'dark' && t !== 'light') t = window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
    document.documentElement.setAttribute('data-theme', t);
  }})();
</script>
</head>
<body>
<header class="site-header"><div class="wrap">
  <a class="brand" href="./">D365 BC <span class="brand-accent">Feeds</span></a>
  <nav><a href="blogs.html">Blogs</a><a href="learn.html">Learn</a><a href="github.html">Commits</a>
  <a href="https://github.com/{e(REPO)}/issues/new?template=add-feed.yml">Suggest a blog</a>
  <a href="join.html">Join on WhatsApp</a>
  <a class="external" href="https://github.com/{e(REPO)}" target="_blank" rel="noopener" title="Open the repo on GitHub (new tab)">GitHub <span aria-hidden="true">↗</span></a>
  <a class="external" href="https://blog.wingate365.com/" target="_blank" rel="noopener" title="Open the Wingate365 blog (new tab)">Wingate365 <span aria-hidden="true">↗</span></a>
  <button id="theme-toggle" class="theme-toggle" type="button" aria-label="Toggle dark mode" title="Toggle dark mode"><span class="theme-toggle-icon" aria-hidden="true"></span></button></nav>
</div></header>
<main class="wrap">
{body}
</main>
<footer class="site-footer"><div class="wrap">
  Built by a GitHub Action from <a href="https://github.com/{e(REPO)}/blob/main/feeds.yaml">feeds.yaml</a>.
  Every post is logged in <a href="https://github.com/{e(REPO)}/tree/main/history">history/</a>.
  Source on <a href="https://github.com/{e(REPO)}">GitHub</a>.
  See the <a href="https://github.com/{e(REPO)}/blob/main/ROADMAP.md">roadmap</a>.
</div></footer>
<div class="tooltip" role="status" hidden></div>
<script src="assets/site.js?v={asset_version('site.js')}" defer></script>
</body>
</html>
"""


def subscribe_box(url: str) -> str:
    return (f'<div class="subscribe"><code>{e(url)}</code>'
            f'<button type="button" class="copy" data-copy="{e(url)}">Copy</button></div>')


# --------------------------------------------------------------------------
# Stats
# --------------------------------------------------------------------------

def source_status(src: dict, h: dict | None, threshold: int, today: str) -> tuple[str, str, str]:
    """(css class, label, detail)."""
    if src.get("enabled", True) is False:
        return "off", "Disabled", src.get("note", "")
    if not h:
        return "off", "Not checked", "Not fetched yet"
    fails = h.get("consecutive_failures", 0)
    if fails >= threshold:
        return "bad", "Skipped", f"{fails} failures in a row: {h.get('last_error', '')}"
    if fails:
        return "warn", "Failing", f"{fails} failure(s): {h.get('last_error', '')}"
    if h.get("item_count") == 0:
        return "warn", "Empty", "The feed works but has no items"
    newest = h.get("newest_item")
    if newest and (datetime.fromisoformat(today) - datetime.fromisoformat(newest)).days > QUIET_DAYS:
        return "quiet", "Quiet", f"No new posts in over {QUIET_DAYS // 30} months"
    return "ok", "OK", ""


def pause_issue_url(src: dict, label: str, detail: str) -> str:
    """Draft a "Pause a feed" issue with the form fields filled in (issue forms read field ids from the query)."""
    params = {"template": "pause-feed.yml", "title": f"Pause feed: {src['name']}", "source": src["url"]}
    if detail:
        params["reason"] = f"Status: {label} - {detail}"
    return f"https://github.com/{REPO}/issues/new?{urlencode(params)}"


def months_back(now: datetime, n: int) -> list[str]:
    y, m = now.year, now.month
    out = []
    for _ in range(n):
        out.append(f"{y:04d}-{m:02d}")
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    return out[::-1]


# --------------------------------------------------------------------------
# Chart: posts per month, single series columns (inline SVG, no library)
# --------------------------------------------------------------------------

def nice_ticks(vmax: int) -> list[int]:
    if vmax <= 0:
        return [0, 1]
    for step in (1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000, 2000, 5000):
        if vmax / step <= 4:
            break
    top = -(-vmax // step) * step
    return list(range(0, top + 1, step))


def month_chart(months: list[str], counts: list[int], label: str) -> str:
    W, H = 720, 240
    left, right, top, bottom = 40, 8, 16, 28
    pw, ph = W - left - right, H - top - bottom
    ticks = nice_ticks(max(counts) if counts else 0)
    vmax = ticks[-1] or 1
    slot = pw / len(months)
    bw = min(24, slot - 6)
    y = lambda v: top + ph - (v / vmax) * ph
    parts = [f'<svg class="chart" viewBox="0 0 {W} {H}" role="img" aria-label="{e(label)}">']
    for t in ticks:
        parts.append(f'<line class="grid" x1="{left}" x2="{W - right}" y1="{y(t):.1f}" y2="{y(t):.1f}"/>')
        parts.append(f'<text class="axis" x="{left - 8}" y="{y(t) + 4:.1f}" text-anchor="end">{t:,}</text>')
    peak = max(range(len(counts)), key=lambda i: (counts[i], i)) if counts else -1
    for i, (mo, c) in enumerate(zip(months, counts)):
        cx = left + slot * i + slot / 2
        x0, x1 = cx - bw / 2, cx + bw / 2
        dt = datetime.strptime(mo, "%Y-%m")
        name = dt.strftime("%b %Y")
        if c > 0:
            yt, yb, r = y(c), y(0), min(4, (y(0) - y(c)))
            parts.append(
                f'<path class="bar" d="M{x0:.1f},{yb:.1f} V{yt + r:.1f} Q{x0:.1f},{yt:.1f} {x0 + r:.1f},{yt:.1f} '
                f'H{x1 - r:.1f} Q{x1:.1f},{yt:.1f} {x1:.1f},{yt + r:.1f} V{yb:.1f} Z"/>')
        if c > 0 and (i == peak or i == len(months) - 1):
            parts.append(f'<text class="value" x="{cx:.1f}" y="{y(c) - 6:.1f}" text-anchor="middle">{c:,}</text>')
        lbl = dt.strftime("%b") if dt.month != 1 and i != 0 else f"{dt:%b} ’{dt:%y}"
        parts.append(f'<text class="axis" x="{cx:.1f}" y="{H - 8}" text-anchor="middle">{e(lbl)}</text>')
        # hit target: the whole slot, bigger than the bar
        parts.append(f'<rect class="hit" x="{left + slot * i:.1f}" y="{top}" width="{slot:.1f}" height="{ph}" '
                     f'tabindex="0" data-tip="{e(name)}: {c:,} post{"s" if c != 1 else ""}"><title>{e(name)}: {c}</title></rect>')
    parts.append(f'<line class="baseline" x1="{left}" x2="{W - right}" y1="{y(0):.1f}" y2="{y(0):.1f}"/>')
    parts.append("</svg>")
    table = "".join(f"<tr><td>{e(datetime.strptime(m, '%Y-%m').strftime('%b %Y'))}</td><td class=num>{c:,}</td></tr>"
                    for m, c in zip(months, counts))
    return ("".join(parts) +
            f'<details class="table-view"><summary>Show as table</summary>'
            f'<div class="table-wrap"><table class="data"><thead><tr><th>Month</th><th class=num>Posts</th></tr></thead>'
            f'<tbody>{table}</tbody></table></div></details>')


# --------------------------------------------------------------------------
# Pages
# --------------------------------------------------------------------------

def item_list(items: list[dict], names: dict[str, str], limit: int) -> str:
    rows = []
    for it in items[:limit]:
        link = safe_url(it["link"])
        title = f'<a href="{e(link)}">{e(it["title"])}</a>' if link else e(it["title"])
        rows.append(f'<li><div class="item-title">{title}</div>'
                    f'<div class="item-meta">{e(names.get(it["source_url"], it["source_name"]))}<span class="sep">·</span>'
                    f'<time datetime="{e(it["date"])}">{e(fmt_date(it["date"]))}</time></div></li>')
    return f'<ol class="items">{"".join(rows)}</ol>'


def build(config: dict, summary: dict, published: dict, health: dict, history: list[dict], now: datetime) -> None:
    settings = config["settings"]
    site = settings["site_url"].rstrip("/")
    threshold = settings["auto_skip_after_failures"]
    today = now.strftime("%Y-%m-%d")
    d30 = (now - timedelta(days=30)).strftime("%Y-%m-%d")
    months = months_back(now, 12)
    since = min((h["first_seen"][:10] for h in history), default=today)
    # Logging proper started later; earlier records were backfilled from the
    # WhatsApp groups (aggregator/backfill_history.py, marked "via").
    logging_from = min((h["first_seen"][:10] for h in history if not h.get("via")), default=today)

    by_output: dict[str, list[dict]] = defaultdict(list)
    for h in history:
        by_output[h["output"]].append(h)

    cards = []
    for key, out in config["outputs"].items():
        if out.get("publish", True) is False:
            continue
        hist = by_output.get(key, [])
        sources = out["sources"]
        names = {s["url"]: s["name"] for s in sources}
        active = [s for s in sources if s.get("enabled", True) is not False]
        disabled = [s for s in sources if s.get("enabled", True) is False]
        per_src_total = Counter(h["source"] for h in hist)
        per_src_30 = Counter(h["source"] for h in hist if item_day(h) >= d30)
        per_month = Counter(item_day(h)[:7] for h in hist)
        posts_30 = sum(per_src_30.values())
        newest = max((it["date"] for it in published.get(key, [])), default=None)
        s = summary.get(key, {})
        feed_url = f"{site}/{key}.xml"
        desc = out.get("description", "")

        # ---- source table
        rows = []
        for src in active:
            h = health.get(src["url"])
            cls, label, detail = source_status(src, h, threshold, today)
            site_link = safe_url((h or {}).get("site")) or site_from_feed(src["url"])
            name = f'<a href="{e(site_link)}">{e(src["name"])}</a>' if site_link else e(src["name"])
            newest_item = (h or {}).get("newest_item") or ""
            rows.append(
                f'<tr data-search="{e((src["name"] + " " + src["url"]).lower())}">'
                f'<td data-sort="{e(src["name"].lower())}">{name}{"<br><span class=pill>" + e(src["group"]) + "</span>" if src.get("group") else ""}</td>'
                f'<td data-sort="{ {"ok": 0, "quiet": 1, "warn": 2, "bad": 3, "off": 4}[cls] }">'
                f'<span class="badge {cls}" title="{e(detail)}"><span class="dot" aria-hidden="true"></span>{e(label)}</span></td>'
                f'<td data-sort="{e(newest_item)}">{e(fmt_date(newest_item) if newest_item else "—")}</td>'
                f'<td class="num" data-sort="{per_src_30[src["url"]]}">{per_src_30[src["url"]]}</td>'
                f'<td class="num" data-sort="{per_src_total[src["url"]]}">{per_src_total[src["url"]]}</td>'
                f'<td><a class="feedlink" href="{e(safe_url(src["url"]))}" target="_blank" rel="noopener" aria-label="RSS feed for {e(src["name"])} (new tab)">RSS</a></td>'
                f'<td><a class="pauselink" href="{e(pause_issue_url(src, label, detail))}" target="_blank" rel="noopener" '
                f'aria-label="Pause {e(src["name"])} (drafts an issue in a new tab)" '
                f'title="Draft a Pause a feed issue for {e(src["name"])} (new tab)">'
                f'<svg viewBox="0 0 10 12" width="9" height="11" aria-hidden="true"><rect x="1" y="1" width="3" height="10" rx="1"/><rect x="6" y="1" width="3" height="10" rx="1"/></svg></a></td>'
                f'</tr>')
        status_counts = Counter(source_status(src, health.get(src["url"]), threshold, today)[0] for src in active)
        dis_rows = "".join(f'<li><span class="name">{e(d["name"])}</span> <span class="sub">{e(d.get("note", ""))}</span></li>'
                           for d in disabled)

        stats_tiles = f"""
<div class="tiles">
  <div class="tile"><div class="tile-label">Sources working</div><div class="tile-value">{s.get('sources_ok', 0)}<span class="of">/{len(active)}</span></div></div>
  <div class="tile"><div class="tile-label">Posts, last 30 days</div><div class="tile-value">{posts_30:,}</div></div>
  <div class="tile"><div class="tile-label">Posts logged</div><div class="tile-value">{len(hist):,}</div><div class="tile-sub">since {e(fmt_date(since))}</div></div>
  <div class="tile"><div class="tile-label">In the RSS feed</div><div class="tile-value">{s.get('items', 0)}</div><div class="tile-sub">last {out.get('max_age_days', 21)} days, max {out.get('max_items', 100)}</div></div>
</div>"""

        body = f"""
<p class="crumb"><a href="./">← All feeds</a></p>
<h1>{e(out['title'])}</h1>
<p class="lede">{e(desc)}</p>
{subscribe_box(feed_url)}
{stats_tiles}

<section>
  <h2>Posts per month</h2>
  {month_chart(months, [per_month[m] for m in months], f"Posts per month in {out['title']}, last 12 months")}
  <p class="note">Logging started on {e(fmt_date(logging_from))}. Earlier months come from what was posted to the WhatsApp group (from {e(fmt_date(since))}) and the posts still in each source's feed that day, so they may be incomplete.</p>
</section>

<section>
  <div class="section-head">
    <h2>Sources <span class="count">{len(active)}</span></h2>
    <div class="legend">{''.join(f'<span class="badge {c}"><span class="dot" aria-hidden="true"></span>{l} {status_counts[c]}</span>' for c, l in (('ok', 'OK'), ('quiet', 'Quiet'), ('warn', 'Failing/empty'), ('bad', 'Skipped')) if status_counts[c])}</div>
  </div>
  <input class="filter" type="search" placeholder="Filter sources…" aria-label="Filter sources" data-filter="#sources-{key}">
  <div class="table-wrap">
  <table class="data sortable" id="sources-{key}">
    <thead><tr>
      <th data-type="text"><button type="button">Source</button></th>
      <th data-type="num"><button type="button">Status</button></th>
      <th data-type="text" aria-sort="descending"><button type="button">Newest post</button></th>
      <th data-type="num" class="num"><button type="button" title="Posts dated in the last 30 days">Last 30 days</button></th>
      <th data-type="num" class="num"><button type="button" title="Every post from this source in the history log. History before {e(fmt_date(logging_from))} comes from the WhatsApp group and the posts still in each feed that day, so older posts may be missing, and posts recovered from WhatsApp are only credited to a source when the link shows which one.">Total logged</button></th>
      <th>Feed</th>
      <th>Pause</th>
    </tr></thead>
    <tbody>{''.join(rows)}</tbody>
  </table>
  </div>
  {f'<details class="disabled"><summary>{len(disabled)} disabled source{"s" if len(disabled) != 1 else ""}</summary><ul>{dis_rows}</ul></details>' if disabled else ''}
</section>

<section>
  <h2>Latest in the feed</h2>
  {item_list(published.get(key, []), names, 30)}
  <p class="more"><a href="{e(key)}.xml">Full RSS feed →</a></p>
</section>
"""
        write_if_changed(DOCS / f"{key}.html", page(f"{out['title']} · D365 BC Feeds", body, desc))

        cards.append(f"""
<article class="card">
  <h2><a href="{e(key)}.html">{e(out['title'])}</a></h2>
  <p class="card-desc">{e(desc)}</p>
  <dl class="mini">
    <div><dt>Sources</dt><dd>{s.get('sources_ok', 0)}/{len(active)}</dd></div>
    <div><dt>Last 30 days</dt><dd>{posts_30:,} posts</dd></div>
    <div><dt>Newest</dt><dd>{e(short_date(newest))}</dd></div>
  </dl>
  {subscribe_box(feed_url)}
  <p class="card-links"><a href="{e(key)}.html">Stats &amp; sources →</a></p>
</article>""")

    blogs_names = {s["url"]: s["name"] for s in config["outputs"].get("blogs", {}).get("sources", [])}
    home = f"""
<section class="hero">
  <h1>Business Central community, in one feed</h1>
  <p class="lede">Merged, de-duplicated RSS feeds of Dynamics 365 Business Central blogs, YouTube channels and newsletters, Microsoft Learn updates and Microsoft GitHub repos. Updated every 10 minutes.</p>
</section>
<div class="cards">{''.join(cards)}</div>
<section class="suggest has-icon">
  <img class="suggest-icon" src="assets/whatsapp.svg?v={asset_version('whatsapp.svg')}" alt="" width="48" height="48">
  <div>
  <h2>Get new posts on WhatsApp</h2>
  <p>Every new post in these feeds goes out to the D365 Business Central WhatsApp community, with separate groups for blogs, Microsoft Learn updates and GitHub commits.</p>
  <p><a class="button" href="join.html">Join the community</a></p>
  </div>
</section>
<section class="suggest has-icon">
  <img class="suggest-icon" src="assets/favicon.svg?v={asset_version('favicon.svg')}" alt="" width="48" height="48">
  <div>
  <h2>Know a blog we're missing?</h2>
  <p>Suggest it with a GitHub issue. A bot checks the feed straight away, then a maintainer approves it.</p>
  <p><a class="button" href="https://github.com/{e(REPO)}/issues/new?template=add-feed.yml">Suggest a blog</a></p>
  </div>
</section>
<section>
  <div class="section-head"><h2>Latest blog posts</h2><a href="blogs.html">All sources →</a></div>
  {item_list(published.get('blogs', []), blogs_names, 10)}
</section>
"""
    write_if_changed(DOCS / "index.html", page("D365 BC Feeds", home,
                                               "Merged RSS feeds of Dynamics 365 Business Central blogs, Learn updates and GitHub commits."))
    if settings.get("whatsapp_invite"):
        write_if_changed(DOCS / "join.html", page("Join the WhatsApp community · D365 BC Feeds",
                                                  join_page(settings["whatsapp_invite"]),
                                                  "Join the D365 Business Central WhatsApp community."))
    for f in ASSETS.iterdir():
        write_if_changed(DOCS / "assets" / f.name, f.read_text(encoding="utf-8"))


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Site helpers")
    ap.add_argument("--encode-invite", metavar="URL", help="print the encoded form of a WhatsApp invite link for feeds.yaml")
    a = ap.parse_args()
    if a.encode_invite:
        print(obfuscate(a.encode_invite.strip()))
    else:
        ap.print_help()
