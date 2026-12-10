# Aggregator run

Fetched 128 sources in 21.6s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 77 | 117/121 |
| learn | 106 | 2/2 |
| github | 47 | 6/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 53 (auto-skipped) | HTTP 403 | never |
| [Business Central explained](https://bc365.co/feed/) | 49 (auto-skipped) | not a feed (SAXParseException) | 2026-12-08 |
| [JAVIER ARMESTO](https://javiarmesto.substack.com/feed) | 3 | HTTP 403 | 2026-12-10 |
| [Katson.com](https://katson.com/feed/) | 1 | ConnectTimeout: HTTPSConnectionPool(host='katson.com', port=443): Max retries exceeded with url: /feed/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='katson.com', port=443) at 0x706c70a13ad0>, 'Connection to  | 2026-12-10 |
| [Kauffmann @ Dynamics 365 Business Central](https://www.kauffmann.nl/feed/) | 1 | ConnectTimeout: HTTPSConnectionPool(host='www.kauffmann.nl', port=443): Max retries exceeded with url: /feed/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='www.kauffmann.nl', port=443) at 0x706c7096c920>, 'Co | 2026-12-10 |

1 source(s) auto-skipped this run (retry every 24h).
