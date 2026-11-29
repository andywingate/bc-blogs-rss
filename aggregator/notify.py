#!/usr/bin/env python3
"""Post new feed items to WhatsApp groups via the 360messenger API.
Replaces the Make.com scenarios (RSS watch -> data store check -> send -> store).

Runs at the end of every aggregator run (aggregate.py calls run()). What it
does is set by the WHATSAPP_MODE environment variable (a GitHub repo variable):

  off      do nothing
  dry-run  (default) behave exactly like live, but don't call the API; what
           "would have been sent" is recorded in its own log (sent-dryrun.json)
  test     send to the BC Bot Test group only (WA_GROUP_TEST); own sent log
  live     send to each feed's real group, for feeds with whatsapp.post: true

Secrets (GitHub Actions secrets, never in the repo):
  MESSENGER360_API_KEY   360messenger API key
  WA_GROUP_TEST          BC Bot Test group id
  WA_GROUP_BLOGS / WA_GROUP_LEARN / WA_GROUP_GITHUB   (names set in feeds.yaml)

Sent logs: state/sent.json (live), sent-test.json (test), sent-dryrun.json:
  {output: {guid: {"at": iso, "id": message id | null, "how": "sent"|"dry-run"|"baseline"|"make"|"too-old"}}}
A feed's first live/test run records everything already in it as "baseline",
so switching on never floods a group; after that only new items are posted.

CLI (needs MESSENGER360_API_KEY in the environment):
  python aggregator/notify.py --list-groups
  python aggregator/notify.py --send-latest 3 --output blogs   # to the TEST group only
  python aggregator/notify.py --seed-from-make keys.txt --output blogs
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "state"
API = "https://api.360messenger.com"
MODES = ("off", "dry-run", "test", "live")
ALERT_AFTER_FAILED_RUNS = 3
ALERT_TITLE = "WhatsApp posting is failing"


def now_utc() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def iso(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(s: str) -> datetime:
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def save(path: Path, data: dict) -> None:
    text = json.dumps(data, indent=1, ensure_ascii=False, sort_keys=True) + "\n"
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        path.write_text(text, encoding="utf-8", newline="\n")


# --------------------------------------------------------------------------
# 360messenger API
# --------------------------------------------------------------------------

class SendError(Exception):
    pass


def api_key() -> str:
    key = os.environ.get("MESSENGER360_API_KEY", "").strip()
    if not key:
        raise SendError("MESSENGER360_API_KEY is not set")
    return key


def send_group(group_id: str, text: str, link_preview: bool) -> str | None:
    """Send a text message to a group; returns the message id if the API gives one."""
    resp = requests.post(
        f"{API}/v2/sendGroup",
        headers={"Authorization": f"Bearer {api_key()}", "Content-Type": "application/json"},
        json={"groupId": group_id, "type": "text", "text": text, "options": {"linkPreview": link_preview}},
        timeout=30,
    )
    try:
        body = resp.json()
    except ValueError:
        body = {}
    if resp.status_code >= 300 or body.get("success") is False:
        detail = body.get("error") or body.get("message") or resp.text[:200]
        raise SendError(f"HTTP {resp.status_code}: {detail}")
    data = body.get("data") or body.get("result") or {}
    return (data.get("id") or data.get("messageId")) if isinstance(data, dict) else None


def list_groups() -> list[dict]:
    resp = requests.get(f"{API}/v2/groupChat/getGroupList",
                        headers={"Authorization": f"Bearer {api_key()}"}, timeout=30)
    resp.raise_for_status()
    return (resp.json().get("data") or {}).get("groups", [])


# --------------------------------------------------------------------------
# Posting
# --------------------------------------------------------------------------

def message_text(item: dict) -> str:
    if item.get("title_en"):
        return f"{item['title']}\n(Translation: {item['title_en']})\n{item['link']}"
    return f"{item['title']} {item['link']}"  # same format as the Make scenarios


# --------------------------------------------------------------------------
# Title translation: for feeds with whatsapp.translate_titles: true, titles
# that aren't in English get an English translation appended. One Claude call
# per batch. Without ANTHROPIC_API_KEY, or if the call fails, posts go out
# untranslated: translation never blocks posting.
# --------------------------------------------------------------------------

TRANSLATE_MODEL = "claude-opus-5-5"
TRANSLATE_PROMPT = (
    "These are titles of blog posts and videos about Microsoft Dynamics 365 Business Central. "
    "For each title that is not in English, give a natural English translation. Keep product "
    "names and technical terms as they are (Business Central, AL, Copilot, Power BI...). For a "
    "title that is already in English, return an empty string. Return one entry per title, by "
    "its number.\n\n"
)
TRANSLATE_SCHEMA = {
    "type": "object",
    "properties": {"titles": {"type": "array", "items": {
        "type": "object",
        "properties": {"number": {"type": "integer"}, "english": {"type": "string"}},
        "required": ["number", "english"],
        "additionalProperties": False,
    }}},
    "required": ["titles"],
    "additionalProperties": False,
}


def add_translations(items: list[dict]) -> str | None:
    """Set item["title_en"] on the non-English items. Returns an error to report, or None."""
    if not items or not os.environ.get("ANTHROPIC_API_KEY"):
        return None
    import anthropic
    numbered = "\n".join(f"{n}. {it['title']}" for n, it in enumerate(items))
    try:
        resp = anthropic.Anthropic(timeout=60.0).beta.messages.create(
            model=TRANSLATE_MODEL,
            max_tokens=4000,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            output_config={"effort": "low", "format": {"type": "json_schema", "schema": TRANSLATE_SCHEMA}},
            messages=[{"role": "user", "content": TRANSLATE_PROMPT + numbered}],
        )
    except anthropic.APIError as exc:
        return f"title translation skipped: {exc}"
    if resp.stop_reason != "end_turn":
        return f"title translation skipped: stop_reason {resp.stop_reason}"
    try:
        text = next(b.text for b in resp.content if b.type == "text")
        for row in json.loads(text)["titles"]:
            english = (row["english"] or "").strip()
            if 0 <= row["number"] < len(items) and english and english.lower() != items[row["number"]]["title"].lower():
                items[row["number"]]["title_en"] = english
    except (StopIteration, ValueError, KeyError, TypeError) as exc:
        return f"title translation skipped: unreadable reply ({exc})"
    return None


def run(config: dict, published: dict[str, list[dict]], now: datetime | None = None) -> str:
    """Called by aggregate.py after the feeds are built. Returns a markdown summary."""
    now = now or now_utc()
    mode = os.environ.get("WHATSAPP_MODE", "dry-run").strip().lower() or "dry-run"
    if mode not in MODES:
        return f"\n## WhatsApp\n\nUnknown WHATSAPP_MODE '{mode}', nothing sent.\n"
    if mode == "off":
        return ""
    settings = config["settings"].get("whatsapp", {})
    max_per_run = settings.get("max_per_run", 10)
    delay = settings.get("delay_seconds", 3)
    max_age = timedelta(days=settings.get("max_post_age_days", 3))
    log_path = STATE / {"live": "sent.json", "test": "sent-test.json", "dry-run": "sent-dryrun.json"}[mode]
    log = load(log_path)
    meta = log.setdefault("_meta", {})
    lines = [f"\n## WhatsApp ({mode})\n"]
    errors: list[str] = []
    group_names: dict[str, str] | None = None  # looked up once, only if something is to be sent

    def name_ok(group_id: str, expected: str | None, label: str) -> bool:
        """Refuse to send if the group id doesn't belong to the expected group."""
        nonlocal group_names
        if not expected:
            errors.append(f"{label}: no expected group name configured; refusing to send")
            return False
        if group_names is None:
            try:
                group_names = {str(g.get("id", "")): g.get("name", "") for g in list_groups()}
            except (SendError, requests.RequestException) as exc:
                errors.append(f"{label}: couldn't check the group list ({exc})")
                return False
        actual = group_names.get(group_id.removesuffix("@g.us"), group_names.get(group_id))
        if actual != expected:
            errors.append(f"{label}: group id is '{actual or 'not a group this number is in'}', "
                          f"expected '{expected}'; refusing to send")
            return False
        return True

    for key, out in config["outputs"].items():
        wa = out.get("whatsapp")
        if not wa or out.get("publish", True) is False:
            continue
        if mode == "live" and not wa.get("post", False):
            lines.append(f"- **{key}**: not switched on (`whatsapp.post: false`)")
            continue
        group_env = "WA_GROUP_TEST" if mode == "test" else wa["group_secret"]
        group_id = os.environ.get(group_env, "").strip()
        out_log = log.setdefault(key, {})
        items = sorted(published.get(key, []), key=lambda m: (m["date"], m["guid"]))  # oldest first

        if not out_log:  # first run for this feed: don't flood the group with the backlog
            for it in items:
                out_log[it["guid"]] = {"at": iso(now), "id": None, "how": "baseline"}
            lines.append(f"- **{key}**: first run, {len(items)} existing item(s) marked as already sent; "
                         "new items post from now on")
            continue

        pending = [it for it in items if it["guid"] not in out_log]
        too_old = [it for it in pending if now - parse_iso(it["date"]) > max_age]
        pending = [it for it in pending if it not in too_old]
        for it in too_old:  # e.g. the backlog of a newly added source
            out_log[it["guid"]] = {"at": iso(now), "id": None, "how": "too-old"}
        batch = pending[:max_per_run]
        if mode != "dry-run" and wa.get("translate_titles"):
            problem = add_translations(batch)
            if problem:
                lines.append(f"- **{key}**: {problem}")

        if mode == "dry-run":
            for it in batch:
                out_log[it["guid"]] = {"at": iso(now), "id": None, "how": "dry-run"}
            lines.append(f"- **{key}**: would have sent {len(batch)}"
                         + (f", {len(pending) - len(batch)} waiting" if len(pending) > len(batch) else "")
                         + (f", skipped {len(too_old)} older than {max_age.days} days" if too_old else ""))
            lines += [f"  - {message_text(it)}" for it in batch]
        target = settings.get("test_group_name") if mode == "test" else wa.get("group_name")
        if mode != "dry-run" and batch and not group_id:
            errors.append(f"{key}: secret {group_env} is not set")
            for it in batch:
                log_attempt(mode, key, target, it, "refused", error=errors[-1])
            continue
        if mode != "dry-run" and batch and not name_ok(group_id, target, key):
            for it in batch:
                log_attempt(mode, key, target, it, "refused", error=errors[-1])
            continue
        sent = 0
        for i, it in enumerate(batch if mode != "dry-run" else []):
            if i:
                time.sleep(delay)
            try:
                msg_id = send_group(group_id, message_text(it), wa.get("link_preview", True))
            except (SendError, requests.RequestException) as exc:
                errors.append(f"{key}: {exc}")
                log_attempt(mode, key, target, it, "failed", error=str(exc))
                break  # keep the rest for the next run
            out_log[it["guid"]] = {"at": iso(now), "id": msg_id, "how": "sent"}
            save(log_path, log)  # record each send at once, so a crash can't cause a repost
            log_attempt(mode, key, target, it, "sent", msg_id=msg_id)
            sent += 1
            lines.append(f"  - sent: {message_text(it)}")
        if mode != "dry-run":
            lines.append(f"- **{key}**: sent {sent}" + (f", {len(pending) - sent} waiting" if len(pending) > sent else ""))

        # Keep the log small: forget entries for items long gone from the feed.
        live_guids = {it["guid"] for it in published.get(key, [])}
        cutoff = iso(now - timedelta(days=60))
        log[key] = {g: r for g, r in out_log.items() if g in live_guids or r["at"] >= cutoff}

    meta["failed_runs"] = meta.get("failed_runs", 0) + 1 if errors else 0
    if errors:
        meta["last_error"] = "; ".join(errors)[:500]
        meta["last_error_at"] = iso(now)
    save(log_path, log)
    if mode != "dry-run":
        manage_alert(errors, meta, mode)
    if errors:
        lines += ["", "**Errors:**"] + [f"- {e}" for e in errors]
    render_send_log()
    return "\n".join(lines) + "\n"


# --------------------------------------------------------------------------
# Send log: every attempt to call the send API (sent / failed / refused),
# append-only in logs/whatsapp-YYYY-MM.jsonl, plus a readable logs/whatsapp.md.
# Group ids are secrets, so only group names are logged.
# --------------------------------------------------------------------------

LOG_DIR = ROOT / "logs"
LOG_MD_ROWS = 300


def log_attempt(mode: str, feed: str, group: str | None, item: dict, result: str,
                msg_id: str | None = None, error: str | None = None) -> None:
    at = now_utc()
    rec = {"at": iso(at), "mode": mode, "feed": feed, "group": group or "", "result": result,
           "title": item.get("title", ""), "title_en": item.get("title_en"),
           "link": item.get("link", ""), "guid": item.get("guid", ""),
           "source": item.get("source_name", ""), "source_url": item.get("source_url", ""),
           "published": item.get("date", ""),
           "message_id": msg_id, "error": (error or "")[:300] or None}
    LOG_DIR.mkdir(exist_ok=True)
    with open(LOG_DIR / f"whatsapp-{iso(at)[:7]}.jsonl", "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(rec, ensure_ascii=False, sort_keys=True) + "\n")


def render_send_log() -> None:
    recs = []
    for f in sorted(LOG_DIR.glob("whatsapp-*.jsonl")):
        recs += [json.loads(line) for line in f.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not recs:
        return
    recs.sort(key=lambda r: r["at"], reverse=True)
    cell = lambda s: (s or "").replace("|", "\\|").replace("\n", " ")
    icon = {"sent": "✅ sent", "failed": "❌ failed", "refused": "⛔ refused"}
    counts = {k: sum(r["result"] == k for r in recs) for k in icon}
    out = ["# WhatsApp send log", "",
           "Every attempt to send a message through the 360messenger API, newest first. "
           f"Last {min(len(recs), LOG_MD_ROWS)} of {len(recs)} "
           f"({counts['sent']} sent, {counts['failed']} failed, {counts['refused']} refused). "
           "Full history: `logs/whatsapp-YYYY-MM.jsonl`. Times are UTC.", "",
           "| Time (UTC) | Mode | Feed | Group | Result | Article | Source | Message id / error |",
           "|---|---|---|---|---|---|---|---|"]
    for r in recs[:LOG_MD_ROWS]:
        post = f"[{cell(r['title'])}]({r['link']})" if r.get("link") else cell(r["title"])
        if r.get("title_en"):
            post += f" (English: {cell(r['title_en'])})"
        src = (f"[{cell(r.get('source'))}]({r['source_url']})" if r.get("source_url")
               else cell(r.get("source")))
        detail = cell(r.get("error")) if r["result"] != "sent" else f"`{r.get('message_id') or ''}`"
        out.append(f"| {r['at'][:16].replace('T', ' ')} | {r['mode']} | {r['feed']} | {cell(r['group'])} | "
                   f"{icon.get(r['result'], r['result'])} | {post} | {src} | {detail} |")
    text = "\n".join(out) + "\n"
    path = LOG_DIR / "whatsapp.md"
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        path.write_text(text, encoding="utf-8", newline="\n")


# --------------------------------------------------------------------------
# Alerts: open a GitHub issue after repeated failures, close it on recovery
# --------------------------------------------------------------------------

def manage_alert(errors: list[str], meta: dict, mode: str) -> None:
    token, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    if not token or not repo:
        return
    gh = requests.Session()
    gh.headers.update({"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
    try:
        found = gh.get(f"https://api.github.com/repos/{repo}/issues",
                       params={"state": "open", "labels": "whatsapp-alert"}, timeout=20).json()
        open_issue = next((i for i in found if isinstance(i, dict) and i.get("title") == ALERT_TITLE), None)
        if errors and meta["failed_runs"] >= ALERT_AFTER_FAILED_RUNS and not open_issue:
            gh.post(f"https://api.github.com/repos/{repo}/issues", timeout=20, json={
                "title": ALERT_TITLE, "labels": ["whatsapp-alert"],
                "body": f"WhatsApp posting ({mode}) has failed {meta['failed_runs']} runs in a row.\n\n"
                        f"Last error: `{meta.get('last_error', '')}`\n\n"
                        "Check the 360messenger API key, the group ids and that the WhatsApp session is "
                        "connected. Unsent items are kept and will go out once it works again. "
                        "This issue closes itself when posting recovers."})
        elif not errors and open_issue:
            gh.post(f"https://api.github.com/repos/{repo}/issues/{open_issue['number']}/comments", timeout=20,
                    json={"body": "Posting is working again."})
            gh.patch(f"https://api.github.com/repos/{repo}/issues/{open_issue['number']}", timeout=20,
                     json={"state": "closed"})
    except requests.RequestException:
        pass  # alerting must never break the run


# --------------------------------------------------------------------------
# Cutover: seed the sent log from a Make data store export
# --------------------------------------------------------------------------

def _norm_link(link: str) -> str:
    import re
    s = re.sub(r"^https?://", "", link.strip().lower())
    return re.sub(r"^www\.", "", s).rstrip("/")


def _norm_title(title: str) -> str:
    import re
    return re.sub(r"\s+", " ", title.strip().lower())


def make_key(item: dict, output: str) -> str:
    """The key the Make scenario stored for this item (md5 of normalised link, plus "-" + md5 of normalised title for blogs)."""
    link_md5 = hashlib.md5(_norm_link(item["link"]).encode()).hexdigest()
    if output == "github":
        return link_md5
    if output == "learn":
        return link_md5  # Make adds "-<updated>"; we match on the link part only
    return link_md5 + "-" + hashlib.md5(_norm_title(item["title"]).encode()).hexdigest()


def seed_from_make(output: str, keys_file: str, published: list[dict], log_path: Path) -> str:
    keys = {k.strip() for k in Path(keys_file).read_text(encoding="utf-8").split() if k.strip()}
    if output == "learn":
        keys = {k.split("-")[0] for k in keys}
    log = load(log_path)
    out_log = log.setdefault(output, {})
    stamp = iso(now_utc())
    marked = unmatched = 0
    for it in published:
        if make_key(it, output) in keys:
            out_log.setdefault(it["guid"], {"at": stamp, "id": None, "how": "make"})
            marked += 1
        else:
            unmatched += 1
    save(log_path, log)
    return (f"{output}: {marked} item(s) marked as already sent by Make; "
            f"{unmatched} not in Make's store will be posted on the next live run")


def _norm_link(url: str) -> str:
    """Compare links loosely: no scheme, www, trailing slash or utm_ tags."""
    from urllib.parse import parse_qsl, urlencode, urlsplit
    s = urlsplit(url.strip().rstrip(".,)"))
    q = urlencode([(k, v) for k, v in parse_qsl(s.query) if not k.startswith("utm_")])
    return s.netloc.lower().removeprefix("www.") + s.path.rstrip("/") + ("?" + q if q else "")


def seed_from_chat(output: str, chat_file: str, published: list[dict], log_path: Path) -> str:
    """Mark items whose link already appears in a WhatsApp chat export as sent."""
    import re
    links = {_norm_link(u) for u in re.findall(r"https?://\S+", Path(chat_file).read_text(encoding="utf-8"))}
    log = load(log_path)
    out_log = log.setdefault(output, {})
    stamp = iso(now_utc())
    unsent = []
    for it in published:
        if _norm_link(it["link"]) in links:
            out_log.setdefault(it["guid"], {"at": stamp, "id": None, "how": "chat-export"})
        elif it["guid"] not in out_log:
            unsent.append(it)
    save(log_path, log)
    lines = [f"{output}: {len(published) - len(unsent)} item(s) marked as already sent; "
             f"{len(unsent)} not in the chat will be posted on the next live run (if within max_post_age_days):"]
    return "\n".join(lines + [f"  {it['date'][:10]}  {it['title']}" for it in unsent])


def _published_from_xml(output: str) -> list[dict]:
    import xml.etree.ElementTree as ET
    root = ET.parse(ROOT / "docs" / f"{output}.xml").getroot()
    from email.utils import parsedate_to_datetime
    return [{"guid": i.findtext("guid"), "title": i.findtext("title"), "link": i.findtext("link"),
             "date": iso(parsedate_to_datetime(i.findtext("pubDate")).astimezone(timezone.utc)),
             "source_name": i.findtext("source") or "",
             "source_url": (i.find("source").get("url") if i.find("source") is not None else "") or ""}
            for i in root.findall("channel/item")]


def load_dotenv(path: Path = ROOT / ".env") -> None:
    """Read KEY=VALUE lines from the gitignored .env into the environment, for the
    local CLI tools only. Real environment variables win. Never used by the
    aggregator run, so a local .env can't make a scheduled-style run post."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key, value = key.strip(), value.strip().strip('"').strip("'")
        if key and value and key not in os.environ:
            os.environ[key] = value


def main() -> int:
    load_dotenv()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--post", action="store_true",
                    help="post new items from the built docs/*.xml feeds (the Action's posting step)")
    ap.add_argument("--list-groups", action="store_true", help="print the groups this 360messenger account is in")
    ap.add_argument("--send-latest", type=int, metavar="N", help="send the N newest items to the TEST group")
    ap.add_argument("--send-one", metavar="GUID", help="send one item from --output to a LIVE group (with --to), "
                    "and record it in state/sent.json so the scheduled run won't repeat it")
    ap.add_argument("--to", metavar="SECRET", help="env var holding the group id for --send-one, e.g. WA_GROUP_BLOGS")
    ap.add_argument("--seed-from-make", metavar="KEYS_FILE", help="mark items Make already sent (one key per line)")
    ap.add_argument("--seed-from-chat", metavar="CHAT_TXT", help="mark items whose link is in a WhatsApp chat export as sent")
    ap.add_argument("--output", default="blogs")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    if args.post:
        import yaml
        config = yaml.safe_load((ROOT / "feeds.yaml").read_text(encoding="utf-8"))
        published = {k: _published_from_xml(k) for k, o in config["outputs"].items()
                     if o.get("whatsapp") and o.get("publish", True) is not False}
        report = run(config, published)
        print(report)
        if os.environ.get("GITHUB_STEP_SUMMARY"):
            with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
                f.write(report)
        return 0
    if args.list_groups:
        for g in list_groups():
            print(f"{g.get('id', '')}\t{g.get('name', '')}")  # use the id exactly as shown
        return 0
    if args.send_latest:
        group = os.environ.get("WA_GROUP_TEST", "").strip()
        if not group:
            print("WA_GROUP_TEST is not set; refusing to send (test sends only go to the test group).")
            return 1
        import yaml
        expected = (yaml.safe_load((ROOT / "feeds.yaml").read_text(encoding="utf-8"))["settings"]
                    .get("whatsapp", {}).get("test_group_name"))
        actual = {str(g.get("id", "")): g.get("name", "") for g in list_groups()}.get(group.removesuffix("@g.us"))
        if not expected or actual != expected:
            print(f"WA_GROUP_TEST is '{actual}', expected '{expected}'; refusing to send.")
            return 1
        items = _published_from_xml(args.output)[: args.send_latest]
        if (yaml.safe_load((ROOT / "feeds.yaml").read_text(encoding="utf-8"))["outputs"][args.output]
                .get("whatsapp") or {}).get("translate_titles"):
            print(add_translations(items) or "", end="")
        for i, it in enumerate(reversed(items)):
            if i:
                time.sleep(3)
            try:
                msg_id = send_group(group, message_text(it), True)
            except (SendError, requests.RequestException) as exc:
                log_attempt("test (manual)", args.output, expected, it, "failed", error=str(exc))
                render_send_log()
                raise
            log_attempt("test (manual)", args.output, expected, it, "sent", msg_id=msg_id)
            print(f"sent to test group: {message_text(it)} (id {msg_id})")
        render_send_log()
        return 0
    if args.send_one:
        import yaml
        out = yaml.safe_load((ROOT / "feeds.yaml").read_text(encoding="utf-8"))["outputs"][args.output]
        wa = out.get("whatsapp") or {}
        if not args.to or args.to != wa.get("group_secret"):
            print(f"--to must be {wa.get('group_secret')} for the {args.output} feed; refusing to send.")
            return 1
        group = os.environ.get(args.to, "").strip()
        expected = wa.get("group_name")
        actual = {str(g.get("id", "")): g.get("name", "") for g in list_groups()}.get(group.removesuffix("@g.us"))
        if not group or not expected or actual != expected:
            print(f"{args.to} is '{actual}', expected '{expected}'; refusing to send.")
            return 1
        it = next((i for i in _published_from_xml(args.output) if i["guid"] == args.send_one), None)
        if it is None:
            print(f"No item {args.send_one} in docs/{args.output}.xml.")
            return 1
        if wa.get("translate_titles"):
            print(add_translations([it]) or "", end="")
        log = load(STATE / "sent.json")
        if it["guid"] in log.get(args.output, {}):
            print("Already in state/sent.json; not sending again.")
            return 1
        try:
            msg_id = send_group(group, message_text(it), wa.get("link_preview", True))
        except (SendError, requests.RequestException) as exc:
            log_attempt("live (manual)", args.output, expected, it, "failed", error=str(exc))
            render_send_log()
            raise
        log.setdefault(args.output, {})[it["guid"]] = {"at": iso(now_utc()), "id": msg_id, "how": "sent"}
        save(STATE / "sent.json", log)
        log_attempt("live (manual)", args.output, expected, it, "sent", msg_id=msg_id)
        render_send_log()
        print(f"sent to {expected} ({group}): {message_text(it)} (id {msg_id})")
        return 0
    if args.seed_from_chat:
        print(seed_from_chat(args.output, args.seed_from_chat, _published_from_xml(args.output), STATE / "sent.json"))
        return 0
    if args.seed_from_make:
        print(seed_from_make(args.output, args.seed_from_make, _published_from_xml(args.output), STATE / "sent.json"))
        return 0
    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
