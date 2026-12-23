# Aggregator run

Fetched 130 sources in 20.7s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 100 | 118/123 |
| learn | 108 | 2/2 |
| github | 39 | 6/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Business Central explained](https://bc365.co/feed/) | 63 (auto-skipped) | not a feed (SAXParseException) | 2026-12-08 |
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 53 (auto-skipped) | HTTP 403 | never |
| [MS Dynamics Blogs (Dynamics Insights)](https://msdynamicsblogs.com/feed/) | 2 | ConnectTimeout: HTTPSConnectionPool(host='msdynamicsblogs.com', port=443): Max retries exceeded with url: /feed/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='msdynamicsblogs.com', port=443) at 0x7f4dd443eba0 | 2026-12-23 |
| [fajdiga.info](https://www.fajdiga.info/feed/) | 2 | ConnectTimeout: HTTPSConnectionPool(host='www.fajdiga.info', port=443): Max retries exceeded with url: /feed/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='www.fajdiga.info', port=443) at 0x7f4dd7873110>, 'Co | 2026-12-23 |
| [JAVIER ARMESTO](https://javiarmesto.substack.com/feed) | 1 | HTTP 403 | 2026-12-23 |
| [kimdandnavbc.com](https://kimdandnavbc.com/feed/) | 1 | HTTP 502 | 2026-12-23 |

1 source(s) auto-skipped this run (retry every 24h).
