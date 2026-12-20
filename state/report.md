# Aggregator run

Fetched 130 sources in 38.1s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 92 | 112/123 |
| learn | 104 | 2/2 |
| github | 47 | 6/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Business Central explained](https://bc365.co/feed/) | 60 (auto-skipped) | not a feed (no entries) | 2026-12-08 |
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 53 (auto-skipped) | HTTP 403 | never |
| [JAVIER ARMESTO](https://javiarmesto.substack.com/feed) | 5 | HTTP 403 | 2026-12-20 |
| [Lubenheimer](https://lubenheimer.com/feed/) | 1 | ConnectionError: HTTPSConnectionPool(host='lubenheimer.com', port=443): Max retries exceeded with url: /feed/ (Caused by NewConnectionError("HTTPSConnection(host='lubenheimer.com', port=443): Failed to establish a new | 2026-12-20 |
| [ML blog](https://mariolongo.com/index.php/feed/) | 1 | ConnectionError: HTTPSConnectionPool(host='mariolongo.com', port=443): Max retries exceeded with url: /index.php/feed/ (Caused by NewConnectionError("HTTPSConnection(host='mariolongo.com', port=443): Failed to establi | 2026-12-20 |
| [MS Dynamics Blogs (Dynamics Insights)](https://msdynamicsblogs.com/feed/) | 1 | HTTP 415 | 2026-12-20 |
| [Shawn Sissenwein](https://shawnblogs.com/feed/) | 1 | ReadTimeout: HTTPSConnectionPool(host='shawnblogs.com', port=443): Read timed out. (read timeout=15) | 2026-12-20 |
| [Navision & Dynamics 365 Business Central](https://vld-bc.com/rss.xml) | 1 | ConnectTimeout: HTTPSConnectionPool(host='vld-bc.com', port=443): Max retries exceeded with url: /rss.xml (Caused by ConnectTimeoutError(<HTTPSConnection(host='vld-bc.com', port=443) at 0x7f389c5fc800>, 'Connection t | 2026-12-20 |
| [Confessions of a Dynamics 365 Business Central Consultant](https://www.apcdynamics.com/articles/feed/) | 1 | HTTP 500 | 2026-12-20 |
| [Discover Microsoft Business Central](https://www.bertverbeek.nl/feed/) | 1 | ConnectionError: HTTPSConnectionPool(host='www.bertverbeek.nl', port=443): Max retries exceeded with url: /feed/ (Caused by NewConnectionError("HTTPSConnection(host='www.bertverbeek.nl', port=443): Failed to establish | 2026-12-20 |
| [fajdiga.info](https://www.fajdiga.info/feed/) | 1 | ConnectTimeout: HTTPSConnectionPool(host='www.fajdiga.info', port=443): Max retries exceeded with url: /feed/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='www.fajdiga.info', port=443) at 0x7f389ea720f0>, 'Co | 2026-12-20 |
| [Wanamics](https://www.wanamics.fr/feed/) | 1 | HTTP 503 | 2026-12-20 |

1 source(s) auto-skipped this run (retry every 24h).
