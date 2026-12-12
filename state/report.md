# Aggregator run

Fetched 128 sources in 33.1s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 82 | 117/121 |
| learn | 104 | 2/2 |
| github | 47 | 6/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 53 (auto-skipped) | HTTP 403 | never |
| [Business Central explained](https://bc365.co/feed/) | 52 (auto-skipped) | not a feed (SAXParseException) | 2026-12-08 |
| [Lubenheimer](https://lubenheimer.com/feed/) | 2 | ConnectionError: HTTPSConnectionPool(host='lubenheimer.com', port=443): Max retries exceeded with url: /feed/ (Caused by NewConnectionError("HTTPSConnection(host='lubenheimer.com', port=443): Failed to establish a new | 2026-12-12 |
| [ML blog](https://mariolongo.com/index.php/feed/) | 2 | ConnectionError: HTTPSConnectionPool(host='mariolongo.com', port=443): Max retries exceeded with url: /index.php/feed/ (Caused by NewConnectionError("HTTPSConnection(host='mariolongo.com', port=443): Failed to establi | 2026-12-12 |
| [Navision & Dynamics 365 Business Central](https://vld-bc.com/rss.xml) | 2 | ConnectTimeout: HTTPSConnectionPool(host='vld-bc.com', port=443): Max retries exceeded with url: /rss.xml (Caused by ConnectTimeoutError(<HTTPSConnection(host='vld-bc.com', port=443) at 0x764a6cd57b30>, 'Connection t | 2026-12-12 |

1 source(s) auto-skipped this run (retry every 24h).
