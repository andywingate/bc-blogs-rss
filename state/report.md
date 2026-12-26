# Aggregator run

Fetched 129 sources in 36.7s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 92 | 113/123 |
| learn | 105 | 2/2 |
| github | 36 | 6/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Business Central explained](https://bc365.co/feed/) | 66 (auto-skipped) | not a feed (SAXParseException) | 2026-12-08 |
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 53 (auto-skipped) | HTTP 403 | never |
| [JAVIER ARMESTO](https://javiarmesto.substack.com/feed) | 48 (auto-skipped) | HTTP 403 | 2026-12-26 |
| [MS Dynamics Blogs (Dynamics Insights)](https://msdynamicsblogs.com/feed/) | 4 | HTTP 415 | 2026-12-26 |
| [fajdiga.info](https://www.fajdiga.info/feed/) | 4 | ConnectTimeout: HTTPSConnectionPool(host='www.fajdiga.info', port=443): Max retries exceeded with url: /feed/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='www.fajdiga.info', port=443) at 0x7fa4f0039d60>, 'Co | 2026-12-26 |
| [Lubenheimer](https://lubenheimer.com/feed/) | 2 | ConnectionError: HTTPSConnectionPool(host='lubenheimer.com', port=443): Max retries exceeded with url: /feed/ (Caused by NewConnectionError("HTTPSConnection(host='lubenheimer.com', port=443): Failed to establish a new | 2026-12-26 |
| [ML blog](https://mariolongo.com/index.php/feed/) | 2 | ConnectionError: HTTPSConnectionPool(host='mariolongo.com', port=443): Max retries exceeded with url: /index.php/feed/ (Caused by NewConnectionError("HTTPSConnection(host='mariolongo.com', port=443): Failed to establi | 2026-12-26 |
| [Navision & Dynamics 365 Business Central](https://vld-bc.com/rss.xml) | 2 | ConnectTimeout: HTTPSConnectionPool(host='vld-bc.com', port=443): Max retries exceeded with url: /rss.xml (Caused by ConnectTimeoutError(<HTTPSConnection(host='vld-bc.com', port=443) at 0x7fa4eced68a0>, 'Connection t | 2026-12-26 |
| [Wanamics](https://www.wanamics.fr/feed/) | 2 | HTTP 503 | 2026-12-26 |
| [Peik's Corner](https://blog.versionmanager.dk/feed/) | 1 | ConnectTimeout: HTTPSConnectionPool(host='blog.versionmanager.dk', port=443): Max retries exceeded with url: /feed/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='blog.versionmanager.dk', port=443) at 0x7fa4f0 | 2026-12-26 |
| [Fredborg](https://fredborg.org/?feed=rss2) | 1 | ConnectTimeout: HTTPSConnectionPool(host='fredborg.org', port=443): Max retries exceeded with url: /?feed=rss2 (Caused by ConnectTimeoutError(<HTTPSConnection(host='fredborg.org', port=443) at 0x7fa4f02d6870>, 'Conne | 2026-12-26 |

2 source(s) auto-skipped this run (retry every 24h).
