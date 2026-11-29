#!/usr/bin/env python3
"""Put this run's "Update feeds" commit on top of origin/main when a rebase conflicts.

Used by the workflow's commit step after `git pull --rebase` fails, e.g. because
someone pushed to state/ or logs/ while the run was posting. Losing the run's
commit would lose the record of what it sent, and the next run would send it
again, so instead of failing:

  state/sent*.json   union of both sides (an item sent on either side stays sent)
  *.jsonl            union of lines (append-only logs: history/, logs/)
  logs/whatsapp.md   re-rendered from the merged logs
  anything else      this run's version (docs/ and state/ are rebuilt every run)

Expects the rebase to have been aborted and origin/main to be fetched.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "aggregator"))


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout


def show(rev: str, path: str) -> str | None:
    r = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return r.stdout if r.returncode == 0 else None


def merge_sent(ours: str, theirs: str | None) -> str:
    merged = json.loads(theirs) if theirs else {}
    for key, entries in json.loads(ours).items():
        if key == "_meta" or not isinstance(entries, dict):
            merged[key] = entries
        else:
            merged.setdefault(key, {}).update(entries)  # ours wins: it has the message ids
    return json.dumps(merged, ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def merge_lines(ours: str, theirs: str | None) -> str:
    lines = (theirs or "").splitlines()
    have = set(lines)
    lines += [line for line in ours.splitlines() if line not in have]
    return "\n".join(lines) + "\n"


def main() -> int:
    mine = git("rev-parse", "HEAD").strip()
    changed = [p for p in git("diff", "--name-only", f"{mine}~1", mine).splitlines() if p]
    git("reset", "-q", "--hard", "origin/main")
    for path in changed:
        ours = show(mine, path)
        target = ROOT / path
        if ours is None:  # deleted by this run
            target.unlink(missing_ok=True)
            continue
        if path == "logs/whatsapp.md":
            continue
        theirs = show("origin/main", path)
        if path.startswith("state/sent") and path.endswith(".json"):
            text = merge_sent(ours, theirs)
        elif path.endswith(".jsonl"):
            text = merge_lines(ours, theirs)
        else:
            text = ours
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8", newline="\n")
    import notify
    notify.render_send_log()
    git("add", "-A", "docs", "history", "logs", "state")
    git("commit", "-q", "-m", "Update feeds (merged onto newer main)")
    print(f"merged {len(changed)} file(s) from {mine[:7]} onto origin/main")
    return 0


if __name__ == "__main__":
    sys.exit(main())
