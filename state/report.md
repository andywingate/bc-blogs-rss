# Aggregator run

Fetched 128 sources in 22.2s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 72 | 118/121 |
| learn | 114 | 2/2 |
| github | 37 | 6/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 53 (auto-skipped) | HTTP 403 | never |
| [Business Central explained](https://bc365.co/feed/) | 48 (auto-skipped) | not a feed (SAXParseException) | 2026-12-08 |
| [JAVIER ARMESTO](https://javiarmesto.substack.com/feed) | 21 | HTTP 403 | 2026-12-08 |
| [MS Dynamics Blogs (Dynamics Insights)](https://msdynamicsblogs.com/feed/) | 1 | ConnectTimeout: HTTPSConnectionPool(host='msdynamicsblogs.com', port=443): Max retries exceeded with url: /feed/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='msdynamicsblogs.com', port=443) at 0x749d4c46f5c0 | 2026-12-08 |

1 source(s) auto-skipped this run (retry every 24h).
