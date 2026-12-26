# Aggregator run

Fetched 130 sources in 36.7s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 92 | 113/123 |
| learn | 105 | 2/2 |
| github | 36 | 6/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Business Central explained](https://bc365.co/feed/) | 65 (auto-skipped) | not a feed (SAXParseException) | 2026-12-08 |
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 53 (auto-skipped) | HTTP 403 | never |
| [JAVIER ARMESTO](https://javiarmesto.substack.com/feed) | 3 | HTTP 403 | 2026-12-26 |
| [MS Dynamics Blogs (Dynamics Insights)](https://msdynamicsblogs.com/feed/) | 2 | HTTP 415 | 2026-12-26 |
| [fajdiga.info](https://www.fajdiga.info/feed/) | 2 | ConnectTimeout: HTTPSConnectionPool(host='www.fajdiga.info', port=443): Max retries exceeded with url: /feed/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='www.fajdiga.info', port=443) at 0x7f5fa58f8770>, 'Co | 2026-12-26 |
| [Peik's Corner](https://blog.versionmanager.dk/feed/) | 1 | ConnectTimeout: HTTPSConnectionPool(host='blog.versionmanager.dk', port=443): Max retries exceeded with url: /feed/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='blog.versionmanager.dk', port=443) at 0x7f5fa5 | 2026-12-26 |
| [Fredborg](https://fredborg.org/?feed=rss2) | 1 | ConnectTimeout: HTTPSConnectionPool(host='fredborg.org', port=443): Max retries exceeded with url: /?feed=rss2 (Caused by ConnectTimeoutError(<HTTPSConnection(host='fredborg.org', port=443) at 0x7f5fa58da300>, 'Conne | 2026-12-26 |
| [Lubenheimer](https://lubenheimer.com/feed/) | 1 | ConnectionError: HTTPSConnectionPool(host='lubenheimer.com', port=443): Max retries exceeded with url: /feed/ (Caused by NewConnectionError("HTTPSConnection(host='lubenheimer.com', port=443): Failed to establish a new | 2026-12-26 |
| [ML blog](https://mariolongo.com/index.php/feed/) | 1 | ConnectionError: HTTPSConnectionPool(host='mariolongo.com', port=443): Max retries exceeded with url: /index.php/feed/ (Caused by NewConnectionError("HTTPSConnection(host='mariolongo.com', port=443): Failed to establi | 2026-12-26 |
| [Navision & Dynamics 365 Business Central](https://vld-bc.com/rss.xml) | 1 | ConnectTimeout: HTTPSConnectionPool(host='vld-bc.com', port=443): Max retries exceeded with url: /rss.xml (Caused by ConnectTimeoutError(<HTTPSConnection(host='vld-bc.com', port=443) at 0x7f5fa44c5a00>, 'Connection t | 2026-12-26 |
| [Wanamics](https://www.wanamics.fr/feed/) | 1 | HTTP 503 | 2026-12-26 |

1 source(s) auto-skipped this run (retry every 24h).
