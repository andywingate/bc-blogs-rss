# Aggregator run

Fetched 130 sources in 33.9s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 90 | 118/123 |
| learn | 93 | 2/2 |
| github | 14 | 6/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Business Central explained](https://bc365.co/feed/) | 73 (auto-skipped) | not a feed (SAXParseException) | 2026-12-08 |
| [JAVIER ARMESTO](https://javiarmesto.substack.com/feed) | 54 (auto-skipped) | HTTP 403 | 2026-12-26 |
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 53 (auto-skipped) | HTTP 403 | never |
| [Lubenheimer](https://lubenheimer.com/feed/) | 1 | ConnectionError: HTTPSConnectionPool(host='lubenheimer.com', port=443): Max retries exceeded with url: /feed/ (Caused by NewConnectionError("HTTPSConnection(host='lubenheimer.com', port=443): Failed to establish a new | 2027-01-02 |
| [ML blog](https://mariolongo.com/index.php/feed/) | 1 | ConnectionError: HTTPSConnectionPool(host='mariolongo.com', port=443): Max retries exceeded with url: /index.php/feed/ (Caused by NewConnectionError("HTTPSConnection(host='mariolongo.com', port=443): Failed to establi | 2027-01-02 |
| [Navision & Dynamics 365 Business Central](https://vld-bc.com/rss.xml) | 1 | ConnectTimeout: HTTPSConnectionPool(host='vld-bc.com', port=443): Max retries exceeded with url: /rss.xml (Caused by ConnectTimeoutError(<HTTPSConnection(host='vld-bc.com', port=443) at 0x7f02be6e7f50>, 'Connection t | 2027-01-02 |

1 source(s) auto-skipped this run (retry every 24h).
