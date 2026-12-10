# Aggregator run

Fetched 128 sources in 19.2s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 76 | 117/121 |
| learn | 106 | 2/2 |
| github | 47 | 6/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 53 (auto-skipped) | HTTP 403 | never |
| [Business Central explained](https://bc365.co/feed/) | 49 (auto-skipped) | not a feed (SAXParseException) | 2026-12-08 |
| [JAVIER ARMESTO](https://javiarmesto.substack.com/feed) | 4 | HTTP 403 | 2026-12-10 |
| [Business Central For Finance](https://bcforfinance.com/feed) | 1 | ReadTimeout: HTTPSConnectionPool(host='bcforfinance.com', port=443): Read timed out. (read timeout=15) | 2026-12-10 |
| [Shawn Sissenwein](https://shawnblogs.com/feed/) | 1 | ReadTimeout: HTTPSConnectionPool(host='shawnblogs.com', port=443): Read timed out. (read timeout=15) | 2026-12-10 |

1 source(s) auto-skipped this run (retry every 24h).
