# Aggregator run

Fetched 128 sources in 20.0s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 74 | 117/121 |
| learn | 114 | 2/2 |
| github | 39 | 6/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 53 (auto-skipped) | HTTP 403 | never |
| [Business Central explained](https://bc365.co/feed/) | 48 (auto-skipped) | not a feed (SAXParseException) | 2026-12-08 |
| [JAVIER ARMESTO](https://javiarmesto.substack.com/feed) | 4 | HTTP 403 | 2026-12-09 |
| [kimdandnavbc.com](https://kimdandnavbc.com/feed/) | 1 | HTTP 429 | 2026-12-09 |
| [nubimancy.com](https://nubimancy.com/feed/) | 1 | ConnectionError: HTTPSConnectionPool(host='nubimancy.com', port=443): Max retries exceeded with url: /feed/ (Caused by NewConnectionError("HTTPSConnection(host='nubimancy.com', port=443): Failed to establish a new con | 2026-12-09 |

1 source(s) auto-skipped this run (retry every 24h).
