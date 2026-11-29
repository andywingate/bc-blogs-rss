# Roadmap

Where the BC WhatsApp community's tooling is heading. The aim is a setup that's free,
open, easy to maintain and never posts the same thing twice.

| # | Step | Status |
|---|---|---|
| 1 | Replace the Feed Informer back end with GitHub | ✅ Done |
| 2 | Replace Make with posting straight from GitHub | 🗓️ Planned |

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

## 2. Replace Make with posting straight from GitHub 🗓️ Planned

Today a Make scenario per WhatsApp group polls its feed every one to three hours,
checks a Make data store to see if the post was sent before, then posts it through
360Messenger. That's a second system with its own duplicate store, its own schedule
and its own costs, all doing something the GitHub Action already knows: which posts are
new.

The plan is to have the Action post to WhatsApp itself:

- **Post from the Action.** After each run, send any new items to their WhatsApp group
  through the 360Messenger API: Blogs to Announcements, Learn to MS Learn Updates,
  Repo Commits to Recent Commits. Same `title` and `link` message as now.
- **A sent log in the repo.** A `state/sent.json` file records every post sent, keyed
  by the same fingerprint as the feeds. It replaces the three Make data stores, and
  like the rest of the state it's in git, so it's easy to inspect and fix.
- **Secrets in GitHub.** The 360Messenger API key and group IDs live in GitHub Actions
  secrets, never in the repo.
- **Posting hours and limits.** Keep today's 09:00 to 18:30 posting window, queue
  anything outside it for the next morning, and cap posts per run so a big Learn
  update doesn't flood a group.
- **Safe cutover.** Seed `sent.json` with everything currently in the feeds, so the
  first live run posts nothing old. Test against the "BC Bot Test" group first, with a
  dry-run mode that logs what it would send. Then move one group at a time, starting
  with Recent Commits, switching off its Make scenario as each one moves.
- **Fail safe.** If WhatsApp posting fails, the run still publishes the feeds and the
  post stays unsent, to be retried next run. Failures show in the run summary.

What it gets us:

- **Faster** - new posts reach WhatsApp within about 10 minutes, not up to three hours.
- **One system** - one schedule, one duplicate check, one place to look when something
  goes wrong.
- **Lower cost** - no Make operations used for polling.

Make stays in place until every group has moved and run cleanly for a week.

## Have an idea?

Open an [issue](https://github.com/andywingate/bc-blogs-rss/issues) to suggest an
improvement, or [suggest a blog](https://github.com/andywingate/bc-blogs-rss/issues/new?template=add-feed.yml)
to add to the feeds.
