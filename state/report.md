# Aggregator run

Fetched 130 sources in 15.7s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 93 | 120/123 |
| learn | 105 | 2/2 |
| github | 36 | 6/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Business Central explained](https://bc365.co/feed/) | 65 (auto-skipped) | not a feed (SAXParseException) | 2026-12-08 |
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 53 (auto-skipped) | HTTP 403 | never |
| [JAVIER ARMESTO](https://javiarmesto.substack.com/feed) | 12 | HTTP 403 | 2026-12-25 |
| [fajdiga.info](https://www.fajdiga.info/feed/) | 1 | ConnectTimeout: HTTPSConnectionPool(host='www.fajdiga.info', port=443): Max retries exceeded with url: /feed/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='www.fajdiga.info', port=443) at 0x7fb2b2542030>, 'Co | 2026-12-25 |

1 source(s) auto-skipped this run (retry every 24h).
