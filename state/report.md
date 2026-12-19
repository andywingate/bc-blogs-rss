# Aggregator run

Fetched 130 sources in 33.7s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 90 | 114/123 |
| learn | 104 | 2/2 |
| github | 47 | 6/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Business Central explained](https://bc365.co/feed/) | 58 (auto-skipped) | not a feed (SAXParseException) | 2026-12-08 |
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 53 (auto-skipped) | HTTP 403 | never |
| [Katson.com](https://katson.com/feed/) | 2 | not a feed (SAXParseException) | 2026-12-19 |
| [Lubenheimer](https://lubenheimer.com/feed/) | 2 | ConnectionError: HTTPSConnectionPool(host='lubenheimer.com', port=443): Max retries exceeded with url: /feed/ (Caused by NewConnectionError("HTTPSConnection(host='lubenheimer.com', port=443): Failed to establish a new | 2026-12-19 |
| [ML blog](https://mariolongo.com/index.php/feed/) | 2 | ConnectionError: HTTPSConnectionPool(host='mariolongo.com', port=443): Max retries exceeded with url: /index.php/feed/ (Caused by NewConnectionError("HTTPSConnection(host='mariolongo.com', port=443): Failed to establi | 2026-12-19 |
| [MS Dynamics Blogs (Dynamics Insights)](https://msdynamicsblogs.com/feed/) | 2 | HTTP 415 | 2026-12-19 |
| [Navision & Dynamics 365 Business Central](https://vld-bc.com/rss.xml) | 2 | ConnectTimeout: HTTPSConnectionPool(host='vld-bc.com', port=443): Max retries exceeded with url: /rss.xml (Caused by ConnectTimeoutError(<HTTPSConnection(host='vld-bc.com', port=443) at 0x7f6d0868f0e0>, 'Connection t | 2026-12-19 |
| [fajdiga.info](https://www.fajdiga.info/feed/) | 2 | ConnectTimeout: HTTPSConnectionPool(host='www.fajdiga.info', port=443): Max retries exceeded with url: /feed/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='www.fajdiga.info', port=443) at 0x7f6d0cb02690>, 'Co | 2026-12-19 |
| [Kauffmann @ Dynamics 365 Business Central](https://www.kauffmann.nl/feed/) | 2 | not a feed (SAXParseException) | 2026-12-19 |
| [JAVIER ARMESTO](https://javiarmesto.substack.com/feed) | 1 | HTTP 403 | 2026-12-19 |

1 source(s) auto-skipped this run (retry every 24h).
