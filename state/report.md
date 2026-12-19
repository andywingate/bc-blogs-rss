# Aggregator run

Fetched 130 sources in 19.8s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 93 | 121/123 |
| learn | 104 | 2/2 |
| github | 47 | 5/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Business Central explained](https://bc365.co/feed/) | 58 (auto-skipped) | not a feed (SAXParseException) | 2026-12-08 |
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 53 (auto-skipped) | HTTP 403 | never |
| [JAVIER ARMESTO](https://javiarmesto.substack.com/feed) | 6 | HTTP 403 | 2026-12-18 |
| [Recent Commits to BCTech:master](https://github.com/microsoft/BCTech/commits/master.atom) | 1 | ReadTimeout: HTTPSConnectionPool(host='github.com', port=443): Read timed out. (read timeout=15) | 2026-12-19 |

1 source(s) auto-skipped this run (retry every 24h).
