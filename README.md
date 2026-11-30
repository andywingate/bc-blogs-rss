# bc-blogs-rss

A small, self-owned feed aggregator for Dynamics 365 Business Central community content.
It replaces the Feed Informer digests. A GitHub Action fetches every source in
[`feeds.yaml`](feeds.yaml) every 10 minutes, merges and de-duplicates the items per
output, publishes RSS 2.0 files on GitHub Pages, and posts new items to the WhatsApp
community's groups.

| Output | URL | WhatsApp group |
|---|---|---|
| blogs | https://andywingate.github.io/bc-blogs-rss/blogs.xml | D365 Business Central (Announcements) |
| learn | https://andywingate.github.io/bc-blogs-rss/learn.xml | MS Learn Updates |
| github | https://andywingate.github.io/bc-blogs-rss/github.xml | Recent Commits |

## How it works

- **Stable GUIDs.** Each item's `<guid>` is a SHA-1 of its normalised link and title
  (for `learn`: link and updated time). It never changes between runs.
- **Normalisation matches the old Make data stores**: link lowercased, `http(s)://` and
  `www.` stripped, trailing `/` removed, query string kept. Title lowercased and trimmed,
  with repeated whitespace collapsed.
- **De-duplication** within an output uses the fingerprint above, so the same post from
  two sources appears once (the first source listed wins).
- **Dates.** An item's date is fixed the first time it's seen (`state/seen.json`), so a
  YouTube "updated" bump or a feed re-dating a post doesn't resurface it. Undated items
  get the time they were first seen.
- **Window.** Newest first, capped at `max_items`, only items from the last `max_age_days`.
- **Failures** never fail the run. They're logged in `state/health.json` and
  `state/report.md`, and in the Action's job summary. After
  `auto_skip_after_failures` consecutive failures a source is skipped, with one retry a day.
  A success resets the count.
- **Polite fetching.** Identifying User-Agent, 15 s timeout, 8 parallel fetches,
  ETag/Last-Modified conditional requests (the cache is kept in Actions cache, not git).

## Site and history

The site at https://andywingate.github.io/bc-blogs-rss/ is generated on every run by
[`aggregator/site_builder.py`](aggregator/site_builder.py) (styles in
`aggregator/site_assets/`): a home page, and a stats page per feed with posts per month
and a sortable list of sources (status, newest post, posts in the last 30 days, posts
logged).

**History.** The RSS files are capped, but every post is logged once, the first time any
source shows it, in `history/YYYY-MM.jsonl` (by the month it was logged): output, GUID,
source feed URL, post date, first-seen time, title and link. It's never pruned. Logging
started on 29 Nov 2026 by recording every post still in each source's feed that day.
Earlier months were backfilled from the WhatsApp groups' chat exports (back to 27 Nov
2025) with [`aggregator/backfill_history.py`](aggregator/backfill_history.py); those
records have `"via": "whatsapp"`, and a source is only set when the link shows which one.
History before 29 Nov 2026 may still be incomplete.

**Join page.** `join.html` replaces the old MS Form. It shows the WhatsApp community QR
code to scan, and gives the tap-to-join link to anyone who answers "What does BC stand for
in D365 BC?" (any answer is accepted; it's only a step bots won't take). The invite link is
kept encoded, never in plain text in the repo or the page source (the QR code does contain
it). To change it:

```
python aggregator/site_builder.py --encode-invite https://chat.whatsapp.com/...
```

and paste the output into `settings.whatsapp_invite` in `feeds.yaml`.

Preview the site locally with `python -m http.server 8765 --directory docs`.

## WhatsApp posting (replaced Make on 29 Nov 2026)

Every run (every 10 minutes, around the clock) ends by posting new items to the WhatsApp
groups through the [360messenger API](https://developer.360messenger.com/)
([`aggregator/notify.py`](aggregator/notify.py)). Each message is `title link`, as before.
All three feeds are live.

- **Mode**: variable `WHATSAPP_MODE` on the `whatsapp` environment (Settings →
  Environments): `off`, `dry-run` (default: records what it *would* send in
  `state/sent-dryrun.json`, calls nothing), `test` (everything goes to the BC Bot Test group
  only) or `live`. Set it to `off` to pause posting.
- **Per feed**: `whatsapp.post: true` in `feeds.yaml` switches a feed on for live mode, so the
  groups can move over one at a time. `link_preview` is set per feed.
- **Translated titles**: for feeds with `whatsapp.translate_titles: true` (Blogs), a title that
  isn't in English goes out on three lines: the original title, `(Translation: <English translation>)`, then
  the link. One Claude API
  call per run (`claude-opus-5-5`, low effort) detects the language and translates the batch.
  It needs the optional `ANTHROPIC_API_KEY` secret in the `whatsapp` environment; without it, or
  if the call fails, posts go out untranslated, so it can never block posting. The send log
  records the translation.
- **Secrets**: `MESSENGER360_API_KEY`, `WA_GROUP_TEST`, `WA_GROUP_BLOGS`, `WA_GROUP_LEARN`,
  `WA_GROUP_GITHUB` and optionally `ANTHROPIC_API_KEY`, stored in the **`whatsapp` environment** (Settings → Environments),
  which only `main` can use. They're passed only to the posting steps, never to `pip` or
  the feed fetcher. Never in the repo.
- **Group-name check**: before sending, the poster looks up each group id's name and refuses
  to send if it doesn't match `group_name` in `feeds.yaml` (`test_group_name` in test mode),
  so a mixed-up id can't post to the wrong group.
- **Supply chain**: actions are pinned to commit SHAs and packages are installed with
  `--require-hashes` from `aggregator/requirements.txt` (compiled from `requirements.in`);
  Dependabot proposes updates monthly (one PR for actions, one for Python). The
  **Dependabot auto-merge** workflow tests each PR by running the full aggregator with no
  secrets, then merges it if it passes: always for actions, and for Python patch or minor
  releases. Major Python updates are tested but left open, with a comment, for you to merge.
- **No duplicates**: sent items are recorded by GUID in `state/sent.json` (`sent-test.json` in
  test mode), saved after each message. The first run for a feed marks everything already in it
  as sent, so switching on never floods a group. Items older than 3 days are never posted
  (e.g. a new source's backlog). At most 10 per feed per run; the rest go 10 minutes later.
- **Never from a stale sent log**: each run checks out the latest `main` (not the commit
  that triggered it) and skips posting if `main` moved since, so a run queued behind another
  can't re-send that run's posts. If saving the run's commit hits a conflict (someone pushed
  to `state/` or `logs/` meanwhile), [`aggregator/merge_state.py`](aggregator/merge_state.py)
  merges the sent logs instead of failing, so the record of what was sent is never lost.
  Don't start manual runs while live; the schedule is enough.
- **Send log**: every attempt to call the send API is logged, whether sent, failed or refused
  (e.g. the group-name check). The readable view is [`logs/whatsapp.md`](logs/whatsapp.md),
  newest first. The full history, never pruned, is `logs/whatsapp-YYYY-MM.jsonl`: time, mode,
  feed, group name, result, article title and link, source name and feed URL, published date,
  message id or error. Group ids are never logged.
- **Alerts**: after 3 failed runs in a row the Action opens a "WhatsApp posting is failing"
  issue, and closes it when posting recovers. Unsent items wait and go out once it works.

Tools (run locally). Copy `.env.example` to `.env` and fill in the key (and, once known,
`WA_GROUP_TEST`). `.env` is gitignored and only read by these tools, never by the
aggregator run:

```
python aggregator/notify.py --list-groups                    # find the group ids
python aggregator/notify.py --send-latest 3 --output blogs   # test group only
python aggregator/notify.py --seed-from-chat chat.txt --output blogs  # mark items already in a WhatsApp chat export as sent
python aggregator/notify.py --send-one <guid> --to WA_GROUP_BLOGS --output blogs  # one item to a LIVE group, recorded in sent.json
python aggregator/notify.py --seed-from-make keys.txt --output blogs  # mark items in a Make data store export as sent
```

Re-seed (`--seed-from-chat`) before anything that can bring older posts back into a feed
while the age limit is raised, e.g. disabling a source frees places in a capped feed.

The Action can also send the newest N blog posts to the test group: Actions → Aggregate
feeds → Run workflow → "send_latest_to_test".

## Checks

- **PR checks** (`.github/workflows/pr-checks.yml`): on every pull request, and on your own
  pushes to main that change code or config. Every YAML file must parse (PyYAML), every
  Python file must compile ([`tests/validate.py`](tests/validate.py)), and the WhatsApp poster
  tests must pass ([`tests/test_notify.py`](tests/test_notify.py): fake API, no secrets).
- **Feeds check**: extra checks when `feeds.yaml` changes (see below).
- `main` is deliberately not locked to pull requests. The bot commits feeds, logs and state
  there up to every 10 minutes, and its commits don't trigger these checks.

Run them locally: `python tests/validate.py` and `python tests/test_notify.py`.

## Suggesting a new blog

Open an issue with the **[Add a blog feed](../../issues/new?template=add-feed.yml)** form.

1. A bot checks it straight away and comments. It finds the RSS feed from a home page
   URL, rejects duplicates (including the same posts already coming in under another URL,
   e.g. via rss.app, or the same articles cross-posted on another site, matched by title
   in the history log: half or more already known is rejected, fewer is flagged), and shows the item count, newest post, sample titles and how many
   titles look like BC content. Editing the issue re-runs the check.
2. A maintainer adds the **`approved`** label. The bot adds the source to `feeds.yaml`
   (group `Requested`, with a note pointing at the issue), runs the aggregator and closes
   the issue.

**Adding a feed directly** (a pull request, or an edit in GitHub Mobile) runs the same
checks via the **Feeds check** workflow, plus structure checks on the whole file and
warnings about settings that can bring older posts back. On a pull request it comments a
report and the check goes red if there's a problem. On a direct push to main it opens a
"Feed check failed" issue. Run it locally with
`python aggregator/feeds_check.py --base origin/main`.

The same check works locally, or from an AI assistant:

```
python aggregator/feed_request.py --url https://example.com --name "Example" --output blogs          # check only
python aggregator/feed_request.py --url https://example.com --name "Example" --output blogs --apply  # check and add
```

## Pausing a feed

Open an issue with the **[Pause a feed](../../issues/new?template=pause-feed.yml)** form,
giving the source's name or URL and a reason.

1. A bot finds the source and comments with its name, feed and URL. It flags no match
   (with suggestions), more than one match, or a source that's already disabled. Editing
   the issue re-runs the check.
2. A maintainer adds the **`approved`** label. The bot sets `enabled: false` on the source
   with a note pointing at the issue (any earlier note is kept after it), runs the
   aggregator and closes the issue. The source is no longer fetched, its posts drop out of
   the published feeds, and nothing new from it is sent to WhatsApp.

To resume a paused source, remove `enabled: false` from its entry in `feeds.yaml`. Locally:

```
python aggregator/feed_pause.py --source "Example" --reason "Off topic"           # find only
python aggregator/feed_pause.py --source "Example" --reason "Off topic" --apply   # find and pause
```

## Editing the source list

Edit `feeds.yaml` and push. Per source: `name`, `url`, `group` (optional label, e.g. `LinkedIn Newsletters`), and
optionally `enabled: false` and a `note`. Outputs with `publish: false` (`parked`) are
not fetched on normal runs.

Check every source, including disabled and parked ones, without writing outputs:

```
python aggregator/aggregate.py --check --report check.md
```

## Running locally

```
python -m venv .venv
.venv/Scripts/pip install -r aggregator/requirements.txt   # Windows
.venv/Scripts/python aggregator/aggregate.py
```

## Setup on GitHub

1. Settings → Pages → Deploy from branch → `main` / `/docs`.
2. Actions → *Aggregate feeds* → Run workflow (first run).
3. The schedule then runs every 10 minutes. Each run commits `docs/`, `history/`, `logs/`
   and `state/` when they change, which also stops GitHub disabling the schedule after 60
   idle days.

Background: this replaced Feed Informer digests and, from 29 Nov 2026, the Make.com
scenarios that posted to WhatsApp. The original
handover notes (with Make account details) are kept locally, not in this public repo.

What's next: see the [roadmap](ROADMAP.md).
