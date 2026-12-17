# Aggregator run

Fetched 129 sources in 34.9s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 85 | 112/122 |
| learn | 104 | 2/2 |
| github | 47 | 6/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Business Central explained](https://bc365.co/feed/) | 57 (auto-skipped) | not a feed (SAXParseException) | 2026-12-08 |
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 53 (auto-skipped) | HTTP 403 | never |
| [Katson.com](https://katson.com/feed/) | 3 | not a feed (SAXParseException) | 2026-12-17 |
| [Lubenheimer](https://lubenheimer.com/feed/) | 3 | ConnectionError: HTTPSConnectionPool(host='lubenheimer.com', port=443): Max retries exceeded with url: /feed/ (Caused by NewConnectionError("HTTPSConnection(host='lubenheimer.com', port=443): Failed to establish a new | 2026-12-17 |
| [ML blog](https://mariolongo.com/index.php/feed/) | 3 | ConnectionError: HTTPSConnectionPool(host='mariolongo.com', port=443): Max retries exceeded with url: /index.php/feed/ (Caused by NewConnectionError("HTTPSConnection(host='mariolongo.com', port=443): Failed to establi | 2026-12-17 |
| [MS Dynamics Blogs (Dynamics Insights)](https://msdynamicsblogs.com/feed/) | 3 | HTTP 415 | 2026-12-17 |
| [Navision & Dynamics 365 Business Central](https://vld-bc.com/rss.xml) | 3 | ConnectTimeout: HTTPSConnectionPool(host='vld-bc.com', port=443): Max retries exceeded with url: /rss.xml (Caused by ConnectTimeoutError(<HTTPSConnection(host='vld-bc.com', port=443) at 0x7fd51827cf20>, 'Connection t | 2026-12-17 |
| [fajdiga.info](https://www.fajdiga.info/feed/) | 3 | ConnectTimeout: HTTPSConnectionPool(host='www.fajdiga.info', port=443): Max retries exceeded with url: /feed/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='www.fajdiga.info', port=443) at 0x7fd5196d51c0>, 'Co | 2026-12-17 |
| [Kauffmann @ Dynamics 365 Business Central](https://www.kauffmann.nl/feed/) | 3 | not a feed (SAXParseException) | 2026-12-17 |
| [Peik's Corner](https://blog.versionmanager.dk/feed/) | 2 | HTTP 406 | 2026-12-17 |
| [Wanamics](https://www.wanamics.fr/feed/) | 1 | HTTP 503 | 2026-12-17 |

1 source(s) auto-skipped this run (retry every 24h).
