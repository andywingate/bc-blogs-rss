# Roadmap

Where the BC WhatsApp community's tooling is heading. The aim is a setup that's free,
open, easy to maintain and never posts the same thing twice.

| # | Step | Status |
|---|---|---|
| 1 | Replace the Feed Informer back end with GitHub | ✅ Done |
| 2 | Replace Make with posting straight from GitHub | ✅ Done |

## 1. Replace the Feed Informer back end with GitHub ✅ Done

The feeds used to come from Feed Informer digests. That caused three problems:

- **Source limits.** About 50 sources per digest, so the 150-odd feeds were split
  across several digests chained into a "Combined" one. Each layer added about 20
  minutes of delay.
- **Duplicate posts.** Feed Informer made its own item IDs and sometimes reissued them,
  so old posts looked new and were posted to WhatsApp again.
- **No control.** No export, and no say over duplicates or misbehaving feeds.

What replaced it:

- **One source list** in [`feeds.yaml`](feeds.yaml), public and versioned in git.
- **A GitHub Action every 10 minutes** that fetches every source, merges the items
  and removes duplicates, so the same post from two places shows once.
- **Stable IDs** built from each post's link and title, so a post can't come back as
  "new".
- **First-seen dates**, so a YouTube video that gets edited doesn't float back to the top.
- **Resilience.** A failing source never breaks the run: its last good posts are kept,
  it's skipped after a day of failures and retried daily, and every run writes a
  health report.
- **Three RSS feeds on GitHub Pages** - [Blogs](https://andywingate.github.io/bc-blogs-rss/blogs.xml),
  [Learn Updates](https://andywingate.github.io/bc-blogs-rss/learn.xml) and
  [Repo Commits](https://andywingate.github.io/bc-blogs-rss/github.xml) - plus the
  [D365 BC Feeds](https://andywingate.github.io/bc-blogs-rss/) site with stats and the
  full source list.
- **Source clean-up.** Every source Feed Informer had disabled was re-tested: 15 came
  back, the rest were dropped with a note saying why.
- **Blog suggestions through GitHub issues.** A bot checks the feed straight away, and
  an `approved` label adds it.
- **Make reads the new feeds** and posts to WhatsApp as before.

## 2. Replace Make with posting straight from GitHub ✅ Done

Make used a scenario per WhatsApp group that polled its feed every one to three hours,
checked a Make data store, then posted through 360Messenger. Its RSS trigger only
passed on posts dated later than the newest one it had already seen, so a post that
reached the feed late, with an earlier date, was silently skipped. Together with an
outage in late November 2026, that meant about 60 BC posts since October never reached
the group.

Since 29 November 2026 the Action posts to WhatsApp itself:

- **Post from the Action.** Every run sends new items to their group through the
  360Messenger API: Blogs to D365 Business Central (Announcements), Learn to MS Learn
  Updates, Repo Commits to Recent Commits. Same `title` and `link` message as before.
- **New means "not sent before", not "newer date".** A `state/sent.json` file in git
  records every post sent, keyed by the same fingerprint as the feeds, so a late post
  is still posted.
- **Every send logged.** [`logs/whatsapp.md`](logs/whatsapp.md) lists each attempt
  (sent, failed or refused), with the full history in `logs/whatsapp-YYYY-MM.jsonl`.
- **Secrets in GitHub.** The 360Messenger API key and group IDs are secrets in a
  GitHub environment that only the main branch can use, passed only to the posting step.
- **Right group or nothing.** Each feed names the group it posts to, and nothing is
  sent if the group ID's name doesn't match.
- **Limits.** Posting runs around the clock, at most 10 posts per group per run, and
  never anything more than three days old (e.g. the back catalogue of a newly added
  source).
- **Fail safe.** If posting fails, the feeds still publish and the post stays unsent
  for the next run. Repeated failures open a GitHub issue.

The cutover:

- Tested for an evening against the "BC Bot Test" group, then all three groups went live
  at once.
- The Blogs sent log was seeded from an export of the group's chat, so nothing Make had
  posted went out again. Missed posts were caught up: October to early November as one
  summary message, November as individual posts. Learn and Commits started fresh.
- The cutover itself sent 14 duplicate posts. Both causes were fixed the same evening:
  a run that queued behind another now always starts from the latest sent log, and a
  run that can't save its log merges it instead of losing it.

What it gets us:

- **Faster** - new posts reach WhatsApp within about 10 minutes, not up to three hours.
- **No silent drops** - nothing is skipped because of its date.
- **One system** - one schedule, one duplicate check, one place to look when something
  goes wrong.
- **Lower cost** - no Make operations used for polling.

## Have an idea?

Open an [issue](https://github.com/andywingate/bc-blogs-rss/issues) to suggest an
improvement, or [suggest a blog](https://github.com/andywingate/bc-blogs-rss/issues/new?template=add-feed.yml)
to add to the feeds.
