# Aggregator run

Fetched 129 sources in 32.9s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 98 | 113/123 |
| learn | 105 | 2/2 |
| github | 26 | 6/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Business Central explained](https://bc365.co/feed/) | 69 (auto-skipped) | not a feed (SAXParseException) | 2026-12-08 |
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 53 (auto-skipped) | HTTP 403 | never |
| [JAVIER ARMESTO](https://javiarmesto.substack.com/feed) | 51 (auto-skipped) | HTTP 403 | 2026-12-26 |
| [Katson.com](https://katson.com/feed/) | 2 | not a feed (SAXParseException) | 2026-12-29 |
| [Lubenheimer](https://lubenheimer.com/feed/) | 2 | ConnectionError: HTTPSConnectionPool(host='lubenheimer.com', port=443): Max retries exceeded with url: /feed/ (Caused by NewConnectionError("HTTPSConnection(host='lubenheimer.com', port=443): Failed to establish a new | 2026-12-29 |
| [ML blog](https://mariolongo.com/index.php/feed/) | 2 | ConnectionError: HTTPSConnectionPool(host='mariolongo.com', port=443): Max retries exceeded with url: /index.php/feed/ (Caused by NewConnectionError("HTTPSConnection(host='mariolongo.com', port=443): Failed to establi | 2026-12-29 |
| [MS Dynamics Blogs (Dynamics Insights)](https://msdynamicsblogs.com/feed/) | 2 | HTTP 415 | 2026-12-29 |
| [Navision & Dynamics 365 Business Central](https://vld-bc.com/rss.xml) | 2 | ConnectTimeout: HTTPSConnectionPool(host='vld-bc.com', port=443): Max retries exceeded with url: /rss.xml (Caused by ConnectTimeoutError(<HTTPSConnection(host='vld-bc.com', port=443) at 0x7fcbcb657bf0>, 'Connection t | 2026-12-29 |
| [fajdiga.info](https://www.fajdiga.info/feed/) | 2 | ConnectTimeout: HTTPSConnectionPool(host='www.fajdiga.info', port=443): Max retries exceeded with url: /feed/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='www.fajdiga.info', port=443) at 0x7fcbcb950d40>, 'Co | 2026-12-29 |
| [Kauffmann @ Dynamics 365 Business Central](https://www.kauffmann.nl/feed/) | 2 | not a feed (SAXParseException) | 2026-12-29 |
| [Wanamics](https://www.wanamics.fr/feed/) | 2 | HTTP 503 | 2026-12-29 |

2 source(s) auto-skipped this run (retry every 24h).
