# Aggregator run

Fetched 130 sources in 11.4s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 95 | 120/123 |
| learn | 103 | 2/2 |
| github | 47 | 6/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Business Central explained](https://bc365.co/feed/) | 61 (auto-skipped) | not a feed (SAXParseException) | 2026-12-08 |
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 53 (auto-skipped) | HTTP 403 | never |
| [JAVIER ARMESTO](https://javiarmesto.substack.com/feed) | 3 | HTTP 403 | 2026-12-21 |
| [Peik's Corner](https://blog.versionmanager.dk/feed/) | 1 | ConnectionError: HTTPSConnectionPool(host='blog.versionmanager.dk', port=443): Max retries exceeded with url: /feed/ (Caused by NameResolutionError("HTTPSConnection(host='blog.versionmanager.dk', port=443): Failed to  | 2026-12-21 |

1 source(s) auto-skipped this run (retry every 24h).
