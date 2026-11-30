"""Tests for aggregator/notify.py (the WhatsApp poster) against a fake
360messenger API: no secrets, nothing is sent, all state goes to a temp folder.

    python tests/test_notify.py
"""
import hashlib
import json
import os
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "aggregator"))
for k in ("MESSENGER360_API_KEY", "ANTHROPIC_API_KEY", "GITHUB_TOKEN", "WHATSAPP_MODE"):
    os.environ.pop(k, None)  # never use real credentials here
import notify  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

tmp = Path(tempfile.mkdtemp())
notify.STATE = tmp
notify.LOG_DIR = tmp / "logs"
notify.time.sleep = lambda s: None
sent = []
fail_on = set()


def fake_send(group, text, preview):
    if text in fail_on:
        raise notify.SendError("HTTP 500: boom")
    sent.append((group, text, preview))
    return f"id{len(sent)}"


notify.send_group = fake_send
GROUPS = [{"id": "blogs", "name": "D365 Business Central"}, {"id": "test", "name": "BC Bot Test"},
          {"id": "other", "name": "Recent Commits"}]
notify.list_groups = lambda: GROUPS
NOW = datetime(2026, 11, 29, 16, 0, tzinfo=timezone.utc)


def item(n, hours_ago):
    return {"guid": f"g{n}", "title": f"Post {n}", "link": f"https://x/{n}",
            "date": notify.iso(NOW - timedelta(hours=hours_ago))}


cfg = {"settings": {"whatsapp": {"max_per_run": 2, "delay_seconds": 0, "max_post_age_days": 3,
                                 "test_group_name": "BC Bot Test"}},
       "outputs": {"blogs": {"whatsapp": {"post": True, "group_secret": "WA_GROUP_BLOGS", "link_preview": True,
                                          "group_name": "D365 Business Central"}},
                   "learn": {"whatsapp": {"post": False, "group_secret": "WA_GROUP_LEARN", "link_preview": False}}}}
os.environ.update(WA_GROUP_BLOGS="blogs@g.us", WA_GROUP_TEST="test@g.us")
results = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    results.append(bool(cond))


# 1. live first run: baseline, nothing sent
os.environ["WHATSAPP_MODE"] = "live"
pub = {"blogs": [item(1, 5), item(2, 4)], "learn": [item(9, 1)]}
r = notify.run(cfg, pub, NOW)
ok(sent == [] and "first run, 2" in r, "first live run baselines, sends nothing")
ok("not switched on" in r, "learn with post:false is skipped in live")

# 2. three new items + one 10 days old: cap 2, oldest first, old one skipped
pub["blogs"] += [item(3, 3), item(4, 2), item(5, 1), item(6, 240)]
r = notify.run(cfg, pub, NOW)
ok([t for _, t, _ in sent] == ["Post 3 https://x/3", "Post 4 https://x/4"], "sends 2 oldest-first (cap)")
ok(all(g == "blogs@g.us" and p is True for g, _, p in sent), "right group + link preview")
ok("1 waiting" in r, "reports 1 waiting")
log = json.loads((tmp / "sent.json").read_text())
ok(log["blogs"]["g6"]["how"] == "too-old", "10-day-old item marked too-old, not sent")

# 3. next run sends the remaining one; a re-run sends nothing new
r = notify.run(cfg, pub, NOW)
r2 = notify.run(cfg, pub, NOW)
ok(len(sent) == 3 and sent[-1][1] == "Post 5 https://x/5", "next run sends the waiting item")
ok("sent 0" in r2, "re-run sends nothing (no duplicates)")

# 4. failure: stops, keeps item, counts failed runs; recovers next run
pub["blogs"] += [item(7, 0.5), item(8, 0.2)]
fail_on.add("Post 7 https://x/7")
r = notify.run(cfg, pub, NOW)
log = json.loads((tmp / "sent.json").read_text())
ok("g7" not in log["blogs"] and "g8" not in log["blogs"] and log["_meta"]["failed_runs"] == 1,
   "failure stops the batch, nothing recorded, failed_runs=1")
fail_on.clear()
r = notify.run(cfg, pub, NOW)
log = json.loads((tmp / "sent.json").read_text())
ok([t for _, t, _ in sent[-2:]] == ["Post 7 https://x/7", "Post 8 https://x/8"] and log["_meta"]["failed_runs"] == 0,
   "recovers: sends both in order, failed_runs reset")

# 5. missing secret -> error, nothing sent
del os.environ["WA_GROUP_BLOGS"]
pub["blogs"].append(item(10, 0.1))
n = len(sent)
r = notify.run(cfg, pub, NOW)
ok(len(sent) == n and "WA_GROUP_BLOGS is not set" in r, "missing group secret -> error, no send")
os.environ["WA_GROUP_BLOGS"] = "blogs@g.us"

# 6. test mode: own log, test group only
os.environ["WHATSAPP_MODE"] = "test"
n = len(sent)
notify.run(cfg, pub, NOW)  # baseline
pub["blogs"].append(item(11, 0.05))
notify.run(cfg, pub, NOW)
ok(all(g == "test@g.us" for g, _, _ in sent[n:]) and len(sent) == n + 1 and (tmp / "sent-test.json").exists(),
   "test mode: baseline then only the new item, to the test group")

# 7. dry-run: no API calls, own log, reports what would go
os.environ["WHATSAPP_MODE"] = "dry-run"
n = len(sent)
notify.run(cfg, pub, NOW)
pub["blogs"].append(item(12, 0.01))
r = notify.run(cfg, pub, NOW)
ok(len(sent) == n and "would have sent 1" in r and "Post 12" in r, "dry-run sends nothing, reports would-send")

# 8. off
os.environ["WHATSAPP_MODE"] = "off"
ok(notify.run(cfg, pub, NOW) == "", "off does nothing")

# 9. Make key compatibility: md5(normalised link) + "-" + md5(normalised title)
it = {"title": "  Hello   World ", "link": "https://www.Example.com/post/"}
exp = hashlib.md5(b"example.com/post").hexdigest() + "-" + hashlib.md5(b"hello world").hexdigest()
ok(notify.make_key(it, "blogs") == exp, "make_key matches Make's blog fingerprint")

# 10. group-name check: wrong id for the blogs group -> refuse, keep item
os.environ["WHATSAPP_MODE"] = "live"
os.environ["WA_GROUP_BLOGS"] = "other@g.us"
n = len(sent)
pub["blogs"].append(item(13, 0.01))
r = notify.run(cfg, pub, NOW)
log = json.loads((tmp / "sent.json").read_text())
ok(len(sent) == n and "expected 'D365 Business Central'" in r and "g13" not in log["blogs"],
   "wrong group id (name mismatch) -> refuse, item kept")
os.environ["WA_GROUP_BLOGS"] = "blogs@g.us"
notify.run(cfg, pub, NOW)
notify.run(cfg, pub, NOW)  # cap is 2 and older live items were waiting too
ok("Post 13 https://x/13" in [t for _, t, _ in sent[n:]] and all(g == "blogs@g.us" for g, _, _ in sent[n:]),
   "correct id -> the kept item goes out (to the right group)")

# 11. missing expected name -> refuse
cfg["outputs"]["blogs"]["whatsapp"].pop("group_name")
pub["blogs"].append(item(14, 0.005))
n = len(sent)
r = notify.run(cfg, pub, NOW)
ok(len(sent) == n and "no expected group name" in r, "no group_name configured -> refuse")

# 12. the send log records every attempt and never a group id
recs = [json.loads(line) for f in (tmp / "logs").glob("*.jsonl") for line in f.read_text(encoding="utf-8").splitlines()]
by = {k: sum(r["result"] == k for r in recs) for k in ("sent", "failed", "refused")}
md = (tmp / "logs" / "whatsapp.md").read_text(encoding="utf-8")
ok(by["sent"] == len(sent) and by["failed"] == 1 and by["refused"] >= 2 and "@g.us" not in md,
   f"send log records every attempt {by}, no group ids in logs/whatsapp.md")

print(f"\n{sum(results)}/{len(results)} passed")
sys.exit(0 if all(results) else 1)
