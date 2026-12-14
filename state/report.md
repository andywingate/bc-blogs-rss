# Aggregator run

Fetched 128 sources in 20.5s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 81 | 117/121 |
| learn | 104 | 2/2 |
| github | 47 | 6/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Business Central explained](https://bc365.co/feed/) | 53 (auto-skipped) | not a feed (SAXParseException) | 2026-12-08 |
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 53 (auto-skipped) | HTTP 403 | never |
| [JAVIER ARMESTO](https://javiarmesto.substack.com/feed) | 3 | HTTP 403 | 2026-12-14 |
| [MS Dynamics Blogs (Dynamics Insights)](https://msdynamicsblogs.com/feed/) | 2 | ConnectTimeout: HTTPSConnectionPool(host='msdynamicsblogs.com', port=443): Max retries exceeded with url: /feed/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='msdynamicsblogs.com', port=443) at 0x746520359f70 | 2026-12-14 |
| [Fredborg](https://fredborg.org/?feed=rss2) | 1 | HTTP 454 | 2026-12-14 |

1 source(s) auto-skipped this run (retry every 24h).
