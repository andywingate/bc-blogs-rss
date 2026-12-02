# Aggregator run

Fetched 132 sources in 34.7s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 92 | 117/125 |
| learn | 183 | 2/2 |
| github | 30 | 6/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 50 (auto-skipped) | HTTP 403 | never |
| [Katson.com](https://katson.com/feed/) | 1 | not a feed (SAXParseException) | 2026-12-02 |
| [Lubenheimer](https://lubenheimer.com/feed/) | 1 | ConnectionError: HTTPSConnectionPool(host='lubenheimer.com', port=443): Max retries exceeded with url: /feed/ (Caused by NewConnectionError("HTTPSConnection(host='lubenheimer.com', port=443): Failed to establish a new | 2026-12-02 |
| [ML blog](https://mariolongo.com/index.php/feed/) | 1 | ConnectionError: HTTPSConnectionPool(host='mariolongo.com', port=443): Max retries exceeded with url: /index.php/feed/ (Caused by NewConnectionError("HTTPSConnection(host='mariolongo.com', port=443): Failed to establi | 2026-12-02 |
| [Navision & Dynamics 365 Business Central](https://vld-bc.com/rss.xml) | 1 | ConnectTimeout: HTTPSConnectionPool(host='vld-bc.com', port=443): Max retries exceeded with url: /rss.xml (Caused by ConnectTimeoutError(<HTTPSConnection(host='vld-bc.com', port=443) at 0x7bb7c8bb5430>, 'Connection t | 2026-12-02 |
| [Discover Microsoft Business Central](https://www.bertverbeek.nl/feed/) | 1 | ConnectionError: HTTPSConnectionPool(host='www.bertverbeek.nl', port=443): Max retries exceeded with url: /feed/ (Caused by NewConnectionError("HTTPSConnection(host='www.bertverbeek.nl', port=443): Failed to establish | 2026-12-02 |
| [fajdiga.info](https://www.fajdiga.info/feed/) | 1 | HTTP 415 | 2026-12-02 |
| [Kauffmann @ Dynamics 365 Business Central](https://www.kauffmann.nl/feed/) | 1 | not a feed (SAXParseException) | 2026-12-02 |

1 source(s) auto-skipped this run (retry every 24h).
