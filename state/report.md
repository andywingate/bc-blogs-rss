# Aggregator run

Fetched 129 sources in 33.8s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 92 | 114/123 |
| learn | 93 | 2/2 |
| github | 14 | 6/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Business Central explained](https://bc365.co/feed/) | 72 (auto-skipped) | not a feed (SAXParseException) | 2026-12-08 |
| [JAVIER ARMESTO](https://javiarmesto.substack.com/feed) | 54 (auto-skipped) | HTTP 403 | 2026-12-26 |
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 53 (auto-skipped) | HTTP 403 | never |
| [Lubenheimer](https://lubenheimer.com/feed/) | 2 | ConnectionError: HTTPSConnectionPool(host='lubenheimer.com', port=443): Max retries exceeded with url: /feed/ (Caused by NewConnectionError("HTTPSConnection(host='lubenheimer.com', port=443): Failed to establish a new | 2027-01-01 |
| [ML blog](https://mariolongo.com/index.php/feed/) | 2 | ConnectionError: HTTPSConnectionPool(host='mariolongo.com', port=443): Max retries exceeded with url: /index.php/feed/ (Caused by NewConnectionError("HTTPSConnection(host='mariolongo.com', port=443): Failed to establi | 2027-01-01 |
| [MS Dynamics Blogs (Dynamics Insights)](https://msdynamicsblogs.com/feed/) | 2 | HTTP 415 | 2027-01-01 |
| [Navision & Dynamics 365 Business Central](https://vld-bc.com/rss.xml) | 2 | ConnectTimeout: HTTPSConnectionPool(host='vld-bc.com', port=443): Max retries exceeded with url: /rss.xml (Caused by ConnectTimeoutError(<HTTPSConnection(host='vld-bc.com', port=443) at 0x7f018578f3b0>, 'Connection t | 2027-01-01 |
| [fajdiga.info](https://www.fajdiga.info/feed/) | 2 | ConnectTimeout: HTTPSConnectionPool(host='www.fajdiga.info', port=443): Max retries exceeded with url: /feed/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='www.fajdiga.info', port=443) at 0x7f0185723080>, 'Co | 2027-01-01 |
| [Discover Microsoft Business Central](https://www.bertverbeek.nl/feed/) | 1 | ConnectionError: HTTPSConnectionPool(host='www.bertverbeek.nl', port=443): Max retries exceeded with url: /feed/ (Caused by NewConnectionError("HTTPSConnection(host='www.bertverbeek.nl', port=443): Failed to establish | 2027-01-01 |
| [Wanamics](https://www.wanamics.fr/feed/) | 1 | HTTP 503 | 2027-01-01 |

2 source(s) auto-skipped this run (retry every 24h).
