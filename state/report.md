# Aggregator run

Fetched 130 sources in 34.8s.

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
| [Katson.com](https://katson.com/feed/) | 2 | not a feed (SAXParseException) | 2026-12-20 |
| [MS Dynamics Blogs (Dynamics Insights)](https://msdynamicsblogs.com/feed/) | 2 | ConnectTimeout: HTTPSConnectionPool(host='msdynamicsblogs.com', port=443): Max retries exceeded with url: /feed/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='msdynamicsblogs.com', port=443) at 0x7f90946936e0 | 2026-12-20 |
| [fajdiga.info](https://www.fajdiga.info/feed/) | 2 | HTTP 415 | 2026-12-20 |
| [Kauffmann @ Dynamics 365 Business Central](https://www.kauffmann.nl/feed/) | 2 | not a feed (SAXParseException) | 2026-12-20 |
| [JAVIER ARMESTO](https://javiarmesto.substack.com/feed) | 1 | HTTP 403 | 2026-12-20 |
| [Lubenheimer](https://lubenheimer.com/feed/) | 1 | ConnectionError: HTTPSConnectionPool(host='lubenheimer.com', port=443): Max retries exceeded with url: /feed/ (Caused by NewConnectionError("HTTPSConnection(host='lubenheimer.com', port=443): Failed to establish a new | 2026-12-20 |
| [ML blog](https://mariolongo.com/index.php/feed/) | 1 | ConnectionError: HTTPSConnectionPool(host='mariolongo.com', port=443): Max retries exceeded with url: /index.php/feed/ (Caused by NewConnectionError("HTTPSConnection(host='mariolongo.com', port=443): Failed to establi | 2026-12-20 |
| [mmilince.com](https://mmilince.com/feed/) | 1 | HTTP 403 | 2026-12-20 |
| [Navision & Dynamics 365 Business Central](https://vld-bc.com/rss.xml) | 1 | ConnectTimeout: HTTPSConnectionPool(host='vld-bc.com', port=443): Max retries exceeded with url: /rss.xml (Caused by ConnectTimeoutError(<HTTPSConnection(host='vld-bc.com', port=443) at 0x7f9097883950>, 'Connection t | 2026-12-20 |
| [TharangaC](https://www.tharangac.com/feed) | 1 | HTTP 403 | 2026-12-20 |

1 source(s) auto-skipped this run (retry every 24h).
