# Aggregator run

Fetched 130 sources in 33.8s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 95 | 113/123 |
| learn | 103 | 2/2 |
| github | 47 | 6/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Business Central explained](https://bc365.co/feed/) | 61 (auto-skipped) | not a feed (SAXParseException) | 2026-12-08 |
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 53 (auto-skipped) | HTTP 403 | never |
| [MSDyn365BC Archives - Never Stop Learning](https://never-stop-learning.de/category/microsoft/msdyn365bc/feed/) | 2 | ReadTimeout: HTTPSConnectionPool(host='never-stop-learning.de', port=443): Read timed out. (read timeout=15) | 2026-12-21 |
| [Katson.com](https://katson.com/feed/) | 1 | not a feed (SAXParseException) | 2026-12-21 |
| [Lubenheimer](https://lubenheimer.com/feed/) | 1 | ConnectionError: HTTPSConnectionPool(host='lubenheimer.com', port=443): Max retries exceeded with url: /feed/ (Caused by NewConnectionError("HTTPSConnection(host='lubenheimer.com', port=443): Failed to establish a new | 2026-12-21 |
| [ML blog](https://mariolongo.com/index.php/feed/) | 1 | ConnectionError: HTTPSConnectionPool(host='mariolongo.com', port=443): Max retries exceeded with url: /index.php/feed/ (Caused by NewConnectionError("HTTPSConnection(host='mariolongo.com', port=443): Failed to establi | 2026-12-21 |
| [MS Dynamics Blogs (Dynamics Insights)](https://msdynamicsblogs.com/feed/) | 1 | HTTP 415 | 2026-12-21 |
| [Navision & Dynamics 365 Business Central](https://vld-bc.com/rss.xml) | 1 | ConnectTimeout: HTTPSConnectionPool(host='vld-bc.com', port=443): Max retries exceeded with url: /rss.xml (Caused by ConnectTimeoutError(<HTTPSConnection(host='vld-bc.com', port=443) at 0x7f205c371b20>, 'Connection t | 2026-12-21 |
| [fajdiga.info](https://www.fajdiga.info/feed/) | 1 | ConnectTimeout: HTTPSConnectionPool(host='www.fajdiga.info', port=443): Max retries exceeded with url: /feed/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='www.fajdiga.info', port=443) at 0x7f205c6646e0>, 'Co | 2026-12-21 |
| [Kauffmann @ Dynamics 365 Business Central](https://www.kauffmann.nl/feed/) | 1 | not a feed (SAXParseException) | 2026-12-21 |
| [Wanamics](https://www.wanamics.fr/feed/) | 1 | HTTP 503 | 2026-12-21 |

1 source(s) auto-skipped this run (retry every 24h).
