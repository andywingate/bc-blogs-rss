# bc-blogs-rss

A small, self-owned feed aggregator for Dynamics 365 Business Central community content.
It replaces the Feed Informer digests. A GitHub Action fetches every source in
[`feeds.yaml`](feeds.yaml) every 30 minutes, merges and de-duplicates the items per
output, and publishes RSS 2.0 files on GitHub Pages. Make reads these feeds and posts
to WhatsApp.

| Output | URL | Make scenario |
|---|---|---|
| combined | https://andywingate.github.io/bc-blogs-rss/combined.xml | D365 BC Blogs ALL PROD |
| learn | https://andywingate.github.io/bc-blogs-rss/learn.xml | D365 BC Learn Updates |
| github | https://andywingate.github.io/bc-blogs-rss/github.xml | D365 BC GitHub |

## How it works

- **Stable GUIDs.** Each item's `<guid>` is a SHA-1 of its normalised link and title
  (for `learn`: link and updated time). It never changes between runs.
- **Normalisation matches the Make data stores**: link lowercased, `http(s)://` and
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

## Editing the source list

Edit `feeds.yaml` and push. Per source: `name`, `url`, `group` (label only), and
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
3. The schedule then runs every 30 minutes. Each run commits `docs/` and `state/` when
   they change, which also stops GitHub disabling the schedule after 60 idle days.

See [feed-informer-replacement-handover.md](feed-informer-replacement-handover.md) for
background and the Make cutover plan.
