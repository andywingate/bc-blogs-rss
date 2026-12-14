# Aggregator run

Fetched 128 sources in 19.4s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 80 | 118/121 |
| learn | 104 | 2/2 |
| github | 47 | 6/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Business Central explained](https://bc365.co/feed/) | 53 (auto-skipped) | not a feed (SAXParseException) | 2026-12-08 |
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 53 (auto-skipped) | HTTP 403 | never |
| [JAVIER ARMESTO](https://javiarmesto.substack.com/feed) | 5 | HTTP 403 | 2026-12-14 |
| [Learn Beyond BC - Business Central Technical Blog](https://learnbeyondbc.com/rss) | 1 | ReadTimeout: HTTPSConnectionPool(host='learnbeyondbc.com', port=443): Read timed out. (read timeout=15) | 2026-12-14 |

1 source(s) auto-skipped this run (retry every 24h).
