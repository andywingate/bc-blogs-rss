# Handover: replace Feed Informer with a GitHub Actions feed aggregator

**Owner:** Andy Wingate
**Date:** 29 Nov 2026
**For:** a new Claude session (or developer) building the replacement in GitHub

## 1. Goal

Replace the Feed Informer digests with a simple, free, self-owned feed aggregator that runs on GitHub Actions and publishes combined RSS feeds on GitHub Pages. Make keeps doing the WhatsApp posting; it just reads the new feed URLs instead of Feed Informer.

Why:

- Feed Informer caps each digest at about 50 sources, so feeds are split across Blogs 1, 2 and 3 and chained into a "Combined" digest. Each layer adds about 20 minutes of delay.
- Feed Informer generates its own GUIDs and sometimes reissues them, which makes Make treat old posts as new (the main cause of duplicate WhatsApp posts).
- There is no export, and no control over de-duplication, filtering or odd feeds.

## 2. Current setup (what is being replaced)

### Feed Informer digests

| ID | Digest | Sources | Feeds into |
|----|--------|---------|------------|
| BTEWDGNRSH | D365 BC Blogs 1 | 46 | Combined |
| GFG5VF7AKA | D365BC Blogs 2 | 46 | Combined |
| XYB1EFXSHO | D365BC Blogs 3 | 41 | Combined |
| FXGOQEZ1GC | Linkedin Newsletters | 6 | Combined |
| MBQAFIPSON | D365BC Combined | 4 (the four above) | Make: Blogs ALL PROD |
| 1QXUMRTMSC | D365BC Learn Updates | 3 | Make: Learn Updates |
| 4NPNJ1U8BT | D365BC Repo Commits | 5 | Make: GitHub |
| 5GAJ7Z9ZQM | D365PPUG | 1 | Not used by Make |
| UOA8QTHUU0 | Removed Feeds | 8 | Not used (parking area) |

Each digest's output is `https://feed.informer.com/digests/<ID>/feeder.rss` (or `.atom`).

The full list of 160 source URLs (156 real feeds) is being extracted to `feedinformer-sources.csv` with columns `digest_id, digest_name, feed_name, feed_url, status`. **That CSV is the source of truth for the feed list.** Some sources are marked DISABLED in Feed Informer (100+ failed fetches) and need a keep or drop decision.

Sources confirmed so far (examples, not the full list):

- Steve Endow YouTube: `https://www.youtube.com/feeds/videos.xml?channel_id=UCsP1S8tZ1qZX8PJTubGIDVQ`
- Microsoft Dynamics 365 Business Central YouTube: `https://www.youtube.com/feeds/videos.xml?channel_id=UCLErzd6kpQ0DAJSGsGjtxbA`
- Wingate365: `https://blog.wingate365.com/index.xml`
- A BC Consulting Group: `https://www.abccgroup.com/blog-feed.xml`
- Daniele Incalza: `https://danieleincalza.blogspot.com/feeds/posts/default?alt=rss`
- SimonOfHH: `https://simonofhh.tech/feed/`
- Not a Pickle (DISABLED): `https://notapickle.blog/category/business-central/feed/`
- GitHub commits: `https://github.com/microsoft/alguidelines/commits/main.atom`, `https://github.com/microsoft/AL-Go/commits/main.atom`, `https://github.com/microsoft/BCTech/commits/master.atom`, `https://github.com/microsoft/ALAppExtensions/commits/main.atom`, `https://github.com/microsoft/AL/commits/master.atom` (DISABLED)
- Microsoft Support (Learn digest, DISABLED): `https://support.microsoft.com/en-us/feed/rss/4d5bbcfb-9713-8959-74ab-4fa6d930d100`
- D365PPUG events: `https://www.meetup.com/d365ppug/events/rss/`

### Make scenarios (eu2 zone, team 1857154)

| Scenario | ID | Reads | Posts to WhatsApp group | Schedule |
|----------|----|-------|-------------------------|----------|
| D365 BC Blogs ALL PROD | 10251523 | Combined (MBQAFIPSON) | D365 Business Central | Every 3 hours, every day, 09:00 to 18:30 |
| D365 BC Learn Updates | 5161035 | Learn (1QXUMRTMSC) | MS Learn Updates | Every 3 hours, every day, 09:00 to 18:30 |
| D365 BC GitHub | 8095476 | Repo Commits (4NPNJ1U8BT) | Recent Commits | Every hour, every day, 09:00 to 18:30 |

Each scenario: RSS Watch feed items (max 20) > Data store "Check existence" > filter "Not sent before" > 360Messenger WhatsApp group message `{{title}} {{url}}` > Data store "Add/replace record".

Duplicate stores and fingerprints:

| Store | ID | Fingerprint (key) |
|-------|----|-------------------|
| BC Blogs Sent | 215719 | md5(normalised link) + "-" + md5(normalised title) |
| BC Learn Sent | 215725 | md5(normalised link) + "-" + updated date (Unix seconds) |
| BC GitHub Sent | 215726 | md5(normalised link) |

Normalised link = lowercase, `http(s)://` and `www.` removed, trailing `/` removed, query string kept. Normalised title = lowercase, trimmed, repeated spaces collapsed.

Seeding scenarios (inactive, run on demand only, no WhatsApp step): 10251587 (Blogs), 10251685 (Learn), 10251686 (GitHub).

## 3. Requirements

### Must have

1. A feed list held in the repo, grouped into outputs (at least `combined`, `learn`, `github`).
2. A scheduled GitHub Action that fetches every source, merges items per output, removes duplicates and publishes one RSS 2.0 file per output.
3. Outputs served at stable URLs on GitHub Pages, e.g. `https://<user>.github.io/<repo>/combined.xml`.
4. **Stable GUIDs:** each item's `<guid>` is derived from its normalised link (and title where needed), never random, so it never changes between runs.
5. **De-duplication** within each output using the same rule as Make (normalised link + normalised title), so the same post arriving from two sources appears once.
6. A failing source must not break the run. Log it, skip it, carry on.
7. Newest first, capped at a sensible number of items per output (suggest 100), and only items from the last N days (suggest 21).
8. Each `<item>` keeps `title`, `link`, `pubDate`, `description` (short), and `source` (the original feed name).

### Should have

- A small state file (`state/seen.json`) recording each item's first-seen time, so a post whose date jumps (e.g. YouTube "updated" dates) doesn't re-surface as new.
- A per-source health report (`state/health.json`, plus a `report.md` or job summary): last success, last error, consecutive failures, item count.
- Auto-skip a source after N consecutive failures (like Feed Informer's "disabled"), with a flag to re-enable.
- Polite fetching: a clear User-Agent, timeouts (10 to 15 seconds), conditional requests (ETag / Last-Modified) where supported, limited parallelism.

### Nice to have (later)

- Keyword include or exclude rules per output.
- Rules for awkward feeds (see section 6).
- Posting to WhatsApp directly from the Action via the 360Messenger API, which would remove Make from this flow.

## 4. Suggested design

### Repo layout

```
bc-feeds/
  feeds.yaml                 # the source list, grouped by output
  aggregator/
    aggregate.py             # fetch, normalise, dedupe, write RSS
    requirements.txt         # feedparser, requests, PyYAML (and feedgen or hand-rolled XML)
  state/
    seen.json                # first-seen times and fingerprints
    health.json              # per-source status
  docs/                      # GitHub Pages root
    combined.xml
    learn.xml
    github.xml
    index.html               # simple page listing the outputs and last run time
  .github/workflows/
    aggregate.yml
  README.md
```

### feeds.yaml (shape)

```yaml
outputs:
  combined:
    title: D365 BC Combined
    max_items: 100
    max_age_days: 21
    sources:
      - name: Steve Endow (YouTube)
        url: https://www.youtube.com/feeds/videos.xml?channel_id=UCsP1S8tZ1qZX8PJTubGIDVQ
        group: Blogs 2
      - name: Wingate365
        url: https://blog.wingate365.com/index.xml
        group: Blogs 1
  learn:
    title: D365 BC Learn Updates
    dedupe: link_and_updated   # Learn needs every update to a page, not just the first
    sources: []
  github:
    title: D365 BC Repo Commits
    sources: []
```

Generate the initial `feeds.yaml` from `feedinformer-sources.csv`. Map Blogs 1, Blogs 2, Blogs 3 and Linkedin Newsletters to `combined`, Learn Updates to `learn` and Repo Commits to `github`. Keep `group` as a label only. Leave D365PPUG and Removed Feeds out, or add them commented out, pending Andy's decision.

### Fingerprints and GUIDs

- `combined` and `github`: fingerprint = sha1(normalised link + "|" + normalised title). GUID = that fingerprint (with `isPermaLink="false"`).
- `learn`: fingerprint = sha1(normalised link + "|" + updated date), so each real update is a new item, matching the Make Learn store.
- Normalisation must match section 2 exactly, so the outputs line up with Make's stores.

### Workflow (aggregate.yml)

- Triggers: `schedule` (cron every 30 minutes, e.g. `"7,37 * * * *"`, off the hour to avoid GitHub's busy times) and `workflow_dispatch` for manual runs.
- `concurrency: aggregate` with `cancel-in-progress: false`, so runs never overlap.
- Steps: checkout, set up Python 3.12, `pip install -r aggregator/requirements.txt`, run `python aggregator/aggregate.py`, commit `docs/` and `state/` back only if they changed (`git diff --quiet || git commit`), push.
- Permissions: `contents: write`.
- GitHub Pages: deploy from the `docs/` folder on `main`.

### Notes on GitHub limits

- Public repo: Actions minutes are free and unlimited. Private repo: 2,000 minutes a month, so a 1-minute run every 30 minutes uses about 1,500. Public is recommended (the feed list isn't sensitive).
- Scheduled runs can be delayed 5 to 20 minutes at busy times. Fine for this use.
- GitHub disables scheduled workflows after 60 days with no repo activity. Committing `state/` on each run counts as activity.
- GitHub Pages may serve a copy up to about 10 minutes old.

## 5. Cutover plan for Make (important)

Switching a Make "Watch RSS" trigger to a new URL with new GUIDs can make it treat every item as new. The duplicate stores protect against reposting only if every item's fingerprint is already in the store. Steps, one scenario at a time, starting with GitHub (lowest risk):

1. Run the new aggregator and check the output feed in a browser: item count, titles, links, no duplicates.
2. Compare it with the Feed Informer output. Every recent item should be present.
3. Switch the scenario off in Make.
4. Point that scenario's **seeding scenario** at the new feed URL and run it once (no WhatsApp step). Confirm the store's record count goes up as expected.
5. Change the live scenario's RSS URL to the new feed. Keep all other modules, the group and the fingerprint the same.
6. Switch the scenario on. Make runs it immediately. Check the run: it should post nothing, or only genuinely new items.
7. Watch the WhatsApp group for 24 hours before moving on to the next scenario.
8. Once all three are moved and stable for a week, Feed Informer can be retired.

Rules from Andy for any session touching Make: ask before saving changes to a live scenario, running it, or switching it on or off. Never send test messages to the live WhatsApp groups. Use the "BC Bot Test" group for any posting test.

## 6. Known feed quirks to handle

- **Bare home-page links:** some podcast feeds give every episode the same link (e.g. `https://tobiasfenster.io`, previously `https://podcast.steveendow.com`). The link + title fingerprint already handles this. Where possible, prefer a per-episode source such as the YouTube channel feed.
- **YouTube channel feeds:** only the latest 15 uploads. `updated` dates change when a video is edited, so use first-seen time from `state/seen.json` for ordering and "is it new" decisions, not the feed's updated date.
- **LinkedIn newsletters:** LinkedIn has no native RSS. Check in the CSV where the 6 "Linkedin Newsletters" URLs come from (likely a third-party RSS service) and whether they still work.
- **Translations and cross-posts** (e.g. the same article in Spanish and English on two sites) are different links and titles, so they will both appear. This is accepted for now.
- **Disabled sources** in the CSV: test each once. Drop any that are dead, and fix any that moved.
- **Learn feed volume:** Microsoft Learn can publish 20+ page updates at once. That's expected for the Learn channel and shouldn't be capped as aggressively as `combined`.

## 7. Acceptance criteria

- All active sources from the CSV are in `feeds.yaml`, and each disabled source has a recorded keep or drop decision.
- A run completes in under 3 minutes, and one failing source doesn't fail the run.
- `combined.xml`, `learn.xml` and `github.xml` validate as RSS 2.0 (e.g. W3C Feed Validator) and load in Make's RSS module.
- Running the aggregator twice in a row produces identical GUIDs and no new items.
- The same article from two sources appears once.
- The Make cutover (section 5) is completed with zero duplicate WhatsApp posts.

## 8. Open questions for Andy

1. Public or private repo? (Public recommended.) Repo name?
2. Keep D365PPUG events and the "Removed Feeds" sources, or drop them?
3. Fetch interval: every 30 minutes, or hourly?
4. Item window for `combined`: 21 days and 100 items, or different?
5. Later on, should the Action post to WhatsApp directly, removing Make from this flow?

## 9. First steps for the next session

1. Get `feedinformer-sources.csv` from Andy and check it has 160 rows, 33 URLs containing `?`, and the per-digest counts in section 2.
2. Create the repo and scaffold the layout in section 4.
3. Generate `feeds.yaml` from the CSV.
4. Write `aggregate.py`, run it locally or via `workflow_dispatch`, and review the outputs.
5. Enable GitHub Pages and share the three output URLs with Andy.
6. Plan the Make cutover with Andy (section 5). Don't change Make without his OK.
