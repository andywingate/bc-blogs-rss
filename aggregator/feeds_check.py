#!/usr/bin/env python3
"""Check a change to feeds.yaml: the same checks the "Add a blog feed" issue
bot runs, for feeds added directly (a pull request, an edit in GitHub Mobile,
a push to main).

  python aggregator/feeds_check.py --base origin/main      # compare working tree with a commit
  python aggregator/feeds_check.py --base HEAD~1 --report report.md

Errors (exit code 1):
  - feeds.yaml doesn't parse, or a source is missing a name or a valid URL
  - the same feed URL is listed twice
  - an added or re-enabled feed doesn't work (no RSS/Atom items)
  - its posts already come in via another source, or at least half of them are
    already in the history log (a cross-post or a second URL for the same blog)
Warnings (reported, not failing): no recent posts, few BC-looking titles,
missing note, and settings changes that can bring older posts back into a feed.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aggregate as agg  # noqa: E402
import feed_request as fr  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def load_base(ref: str) -> dict:
    if not ref.strip("0"):  # GitHub sends 000… as "before" for a branch's first push
        ref = "HEAD~1"
    try:
        text = subprocess.run(["git", "show", f"{ref}:feeds.yaml"], cwd=ROOT, check=True,
                              capture_output=True, text=True, encoding="utf-8").stdout
        return yaml.safe_load(text) or {}
    except subprocess.CalledProcessError:
        return {}  # no feeds.yaml at the base: everything counts as new


def sources(config: dict) -> list[tuple[str, dict]]:
    return [(k, s) for k, o in (config.get("outputs") or {}).items() for s in (o.get("sources") or [])]


def enabled(src: dict) -> bool:
    return src.get("enabled", True) is not False


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True, help="git ref to compare feeds.yaml against")
    ap.add_argument("--report", help="write the markdown report here")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    errors: list[str] = []
    warnings: list[str] = []
    checked: list[str] = []

    try:
        head = yaml.safe_load(agg.CONFIG.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        return finish([f"feeds.yaml isn't valid YAML: {exc}"], [], [], args.report)
    base = load_base(args.base)

    # --- structure: every source, not just new ones
    seen: dict[str, str] = {}
    for key, src in sources(head):
        name, url = (src.get("name") or "").strip(), (src.get("url") or "").strip()
        label = name or url or "(unnamed source)"
        if not name:
            errors.append(f"`{key}`: a source has no `name` ({url or 'no url either'}).")
        if not re.match(r"^https?://\S+$", url):
            errors.append(f"`{key}`: **{label}** has no valid `url`.")
            continue
        if not enabled(src):
            continue  # old dropped entries are kept as a record; duplicates there are harmless
        n = agg.normalise_link(url)
        if n in seen:
            errors.append(f"`{key}`: **{label}** has the same feed URL as **{seen[n]}** ({url}).")
        seen[n] = label

    # --- what changed
    base_by_url = {agg.normalise_link(s["url"]): (k, s) for k, s in sources(base) if s.get("url")}
    new, reenabled, disabled = [], [], []
    for key, src in sources(head):
        if not src.get("url"):
            continue
        old = base_by_url.get(agg.normalise_link(src["url"]))
        if old is None:
            new.append((key, src))
        elif enabled(src) and not enabled(old[1]):
            reenabled.append((key, src))
    head_urls = {agg.normalise_link(s["url"]) for _, s in sources(head) if s.get("url")}
    for norm, (key, src) in base_by_url.items():
        now = next((s for _, s in sources(head) if agg.normalise_link(s.get("url", "")) == norm), None)
        if enabled(src) and (norm not in head_urls or (now is not None and not enabled(now))):
            disabled.append((key, src))

    # A new URL replacing a removed one with the same name and output is a URL
    # change (e.g. an rss.app proxy swapped for the blog's own feed): check the
    # new URL, but don't count the old URL's posts as duplicates of it.
    name_of = lambda s: (s.get("name") or "").strip()
    gone = {(k, name_of(s)): s for k, s in disabled}
    swapped = {id(s): gone[(k, name_of(s))] for k, s in new if enabled(s) and (k, name_of(s)) in gone}
    replaced = {id(old) for old in swapped.values()}
    disabled = [(k, s) for k, s in disabled if id(s) not in replaced]

    # --- check each added or re-enabled feed, against the BASE config so it
    # doesn't match itself
    lookup = base if base else {"outputs": {}, "settings": head["settings"]}
    lookup.setdefault("settings", head["settings"])
    for key, src in new + reenabled:
        if not enabled(src):
            checked.append(f"**{src.get('name')}** (`{key}`): added as disabled, not checked")
            continue
        if (head["outputs"].get(key) or {}).get("publish", True) is False:
            checked.append(f"**{src.get('name')}** (`{key}`): parked output, not published, not checked")
            continue
        label = f"**{src.get('name')}** (`{key}`)"
        res = fr.check(src["url"], lookup)
        if not res["feed_url"]:
            errors.append(f"{label}: no working RSS/Atom feed ({res['error']}).")
            continue
        if res["feed_url"] != src["url"]:
            errors.append(f"{label}: the URL isn't a feed itself; use the feed URL `{res['feed_url']}`.")
        is_new = (key, src) in new
        old = swapped.get(id(src))
        if old:
            res["overlap"] = {s: n for s, n in res["overlap"].items() if s != name_of(old)}
            res["known"] = {s: n for s, n in res["known"].items() if s not in (name_of(old), old["url"])}
        if is_new and res["overlap"]:
            where = ", ".join(f"{s} ({n})" for s, n in res["overlap"].items())
            errors.append(f"{label}: its posts already come in via another source: {where}.")
        elif is_new and sum(res["known"].values()) * 2 >= res["item_count"]:
            where = ", ".join(f"{s} ({n})" for s, n in res["known"].items())
            errors.append(f"{label}: {sum(res['known'].values())} of its {res['item_count']} posts are already "
                          f"in the history (by link or title): {where}. Probably a duplicate or cross-post.")
        if res["stale"]:
            warnings.append(f"{label}: newest post is {res['newest']}, over 6 months old.")
        elif not res["newest"]:
            warnings.append(f"{label}: posts have no dates, so each one is dated when first seen.")
        if key == "blogs" and res["item_count"] and res["bc_matches"] * 3 < res["item_count"]:
            warnings.append(f"{label}: only {res['bc_matches']} of {res['item_count']} titles look like "
                            "Business Central content.")
        if is_new and not old and not src.get("note"):
            warnings.append(f"{label}: no `note` (e.g. \"Added YYYY-MM-DD on request\").")
        checked.append(f"{label}{' (URL changed)' if old else ''}: {res['item_count']} items, newest "
                       f"{res['newest'] or 'undated'}, {res['bc_matches']} BC-looking titles. "
                       f"Latest: {(res['sample'] or [''])[0][:90]}")

    # --- settings that can bring older posts back into a feed (and so
    # re-send them): see the duplicates lesson in the README
    bw, hw = (base.get("settings") or {}).get("whatsapp", {}), head["settings"].get("whatsapp", {})
    if hw.get("max_post_age_days") != bw.get("max_post_age_days"):
        warnings.append(f"`max_post_age_days` changed {bw.get('max_post_age_days')} → {hw.get('max_post_age_days')}. "
                        "Raising it can post older items that were never sent; keep it at 3 while live.")
    for key, out in head["outputs"].items():
        old = (base.get("outputs") or {}).get(key) or {}
        for field in ("max_items", "max_age_days"):
            if old and out.get(field, 0) > old.get(field, 0):
                warnings.append(f"`{key}.{field}` raised {old.get(field)} → {out.get(field)}: older posts can "
                                "re-enter the feed.")
        ow, nw = (old.get("whatsapp") or {}), (out.get("whatsapp") or {})
        if old and ow.get("post") != nw.get("post"):
            warnings.append(f"`{key}.whatsapp.post` changed {ow.get('post')} → {nw.get('post')}.")
        if old and ow.get("group_name") != nw.get("group_name"):
            warnings.append(f"`{key}.whatsapp.group_name` changed: check it matches the group id secret.")
    if disabled:
        names = ", ".join(f"**{s.get('name')}**" for _, s in disabled)
        warnings.append(f"Disabled or removed: {names}. That frees feed slots, so older posts from other sources "
                        "can re-enter the feed. They're only sent if newer than `max_post_age_days`.")

    return finish(errors, warnings, checked, args.report)


def finish(errors: list[str], warnings: list[str], checked: list[str], report: str | None) -> int:
    L = ["<!-- feeds-check -->", "## feeds.yaml check", ""]
    if errors:
        L += ["❌ **Problems to fix:**", ""] + [f"- {e}" for e in errors] + [""]
    elif not checked and not warnings:
        L += ["✅ No feeds added or re-enabled; structure OK.", ""]
    else:
        L += ["✅ **Checks passed.**", ""]
    if warnings:
        L += ["⚠️ **Worth a look:**", ""] + [f"- {w}" for w in warnings] + [""]
    if checked:
        L += ["**Feeds checked:**", ""] + [f"- {c}" for c in checked] + [""]
    text = "\n".join(L)
    print(text)
    if report:
        Path(report).write_text(text, encoding="utf-8")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(text + "\n")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
