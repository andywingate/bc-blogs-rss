#!/usr/bin/env python3
"""Find a source in feeds.yaml and (optionally) pause it (enabled: false).

Used by the "Pause a feed" GitHub issue workflow, and handy locally:

  python aggregator/feed_pause.py --source "Example" --reason "Off topic"
  python aggregator/feed_pause.py --source https://example.com/feed/ --reason "Broken" --apply

In the workflow the request comes from the issue form, passed via the
ISSUE_BODY / ISSUE_NUMBER environment variables (never interpolated into
shell). Writes a markdown comment to --comment-file.
"""
from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aggregate as agg  # noqa: E402

FIELD_MAP = {"feed name or url": "source", "reason": "reason"}


def parse_issue_body(body: str) -> dict:
    """Issue forms render as '### Label\\n\\nvalue' sections."""
    out: dict[str, str] = {}
    for section in re.split(r"^### ", body or "", flags=re.M)[1:]:
        label, _, value = section.partition("\n")
        key = FIELD_MAP.get(label.strip().lower())
        value = value.strip()
        if key and value and value != "_No response_":
            out[key] = value
    return out


def find(config: dict, target: str) -> list[tuple[str, dict]]:
    """Sources matching by name (case-insensitive) or feed URL. A site URL
    also matches a feed under it (https://example.com -> example.com/feed/)."""
    t = target.strip()
    is_url = bool(re.match(r"^https?://", t, re.I))
    n = agg.normalise_link(t)
    all_src = [(k, s) for k, o in config["outputs"].items() for s in o.get("sources") or []]
    if is_url:
        exact = [(k, s) for k, s in all_src if agg.normalise_link(s["url"]) == n]
        return exact or [(k, s) for k, s in all_src if agg.normalise_link(s["url"]).startswith(n + "/")]
    return [(k, s) for k, s in all_src if s["name"].strip().lower() == t.lower()]


def pause_source(config_text: str, name: str, url: str, note: str) -> str:
    """Set enabled: false and a note on the source's entry, keeping the rest
    of the file (comments, layout) untouched."""
    lines = config_text.split("\n")
    val = lambda line: yaml.safe_load(line.split(":", 1)[1]) if ":" in line else None
    for i, line in enumerate(lines):
        if not line.startswith("      - name:") or val(line) != name:
            continue
        end = i + 1
        while end < len(lines) and lines[end].startswith("        "):
            end += 1
        body = lines[i + 1:end]
        if not any(l.startswith("        url:") and val(l) == url for l in body):
            continue
        old_note = next((val(l) for l in body if l.startswith("        note:")), None)
        body = [l for l in body if not l.startswith(("        enabled:", "        note:"))]
        full = note + (f". Previously: {old_note}" if old_note else "")
        body += ["        enabled: false", f"        note: {json.dumps(full, ensure_ascii=False)}"]
        return "\n".join(lines[:i + 1] + body + lines[end:])
    raise SystemExit(f"source '{name}' ({url}) not found in feeds.yaml text")


def comment(req: dict, match: tuple[str, dict] | None, problems: list[str], applied: bool) -> str:
    if applied:
        key, src = match
        return (f"⏸️ Paused **{src['name']}** in the `{key}` feed. Nothing new from it will be published "
                "or sent to WhatsApp. The aggregator has been started, so its posts drop out of the feed "
                "within a few minutes.\n\nTo resume it, remove `enabled: false` from its entry in "
                "`feeds.yaml`.\n")
    L = []
    if problems:
        L.append("❌ **This request can't be applied yet:**\n")
        L += [f"- {p}" for p in problems]
        L.append("\nEdit the issue to fix it and the check will run again.")
    else:
        key, src = match
        L += ["✅ **Found the source.**", "", "| | |", "|---|---|",
              f"| Name | {src['name']} |",
              f"| Feed | `{key}` |",
              f"| URL | {src['url']} |"]
        if src.get("note"):
            L.append(f"| Note | {src['note']} |")
        L += ["", "A maintainer will review it and add the `approved` label to pause it."]
    return "\n".join(L) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", help="source name or URL")
    ap.add_argument("--reason")
    ap.add_argument("--from-issue", action="store_true", help="read ISSUE_BODY / ISSUE_NUMBER from env")
    ap.add_argument("--apply", action="store_true", help="pause the source in feeds.yaml if found")
    ap.add_argument("--comment-file")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    issue_no = os.environ.get("ISSUE_NUMBER")
    if args.from_issue:
        req = parse_issue_body(os.environ.get("ISSUE_BODY", ""))
    else:
        req = {"source": args.source, "reason": args.reason}

    config_text = agg.CONFIG.read_text(encoding="utf-8")
    config = yaml.safe_load(config_text)

    problems: list[str] = []
    match = None
    target = (req.get("source") or "").strip()
    if not target:
        problems.append("The feed name or URL is missing.")
    else:
        hits = find(config, target)
        if not hits:
            names = [s["name"] for o in config["outputs"].values() for s in o.get("sources") or []]
            close = [n for n in names if target.lower() in n.lower()][:3] or \
                difflib.get_close_matches(target, names, n=3, cutoff=0.5)
            problems.append(f"No source matches `{target}`." +
                            (f" Did you mean: {', '.join(f'**{c}**' for c in close)}?" if close else
                             " Use the name exactly as it appears in the feed, or its feed URL."))
        elif len(hits) > 1:
            where = "; ".join(f"**{s['name']}** (`{k}`, {s['url']})" for k, s in hits)
            problems.append(f"More than one source matches: {where}. Use the exact feed URL.")
        elif hits[0][1].get("enabled", True) is False:
            k, s = hits[0]
            problems.append(f"**{s['name']}** (`{k}`) is already paused or dropped"
                            + (f": {s['note']}" if s.get("note") else "") + ".")
        else:
            match = hits[0]

    applied = False
    if args.apply and not problems:
        key, src = match
        reason = re.sub(r"\s+", " ", (req.get("reason") or "").strip())
        note = f"Paused {agg.iso(agg.NOW)[:10]}" + (f" via issue #{issue_no}" if issue_no else "") + \
               (f": {reason}" if reason else "")
        new_text = pause_source(config_text, src["name"], src["url"], note)
        after = yaml.safe_load(new_text)  # must still parse, and only this source must change
        paused = [s for _, s in find(after, src["url"]) if s["name"] == src["name"]]
        if not paused or paused[0].get("enabled") is not False:
            raise SystemExit("pausing didn't take effect; feeds.yaml left unchanged")
        agg.CONFIG.write_text(new_text, encoding="utf-8", newline="\n")
        applied = True

    text = comment(req, match, problems, applied)
    if args.comment_file:
        Path(args.comment_file).write_text(text, encoding="utf-8")
    print(text)
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"ok={'true' if not problems else 'false'}\napplied={'true' if applied else 'false'}\n")
            name = re.sub(r"[\r\n]+", " ", match[1]["name"] if match else "")
            f.write(f"name={name}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
