# Aggregator run

Fetched 129 sources in 21.9s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 98 | 119/123 |
| learn | 105 | 2/2 |
| github | 26 | 6/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Business Central explained](https://bc365.co/feed/) | 69 (auto-skipped) | not a feed (SAXParseException) | 2026-12-08 |
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 53 (auto-skipped) | HTTP 403 | never |
| [JAVIER ARMESTO](https://javiarmesto.substack.com/feed) | 51 (auto-skipped) | HTTP 403 | 2026-12-26 |
| [Katson.com](https://katson.com/feed/) | 1 | ConnectTimeout: HTTPSConnectionPool(host='katson.com', port=443): Max retries exceeded with url: /feed/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='katson.com', port=443) at 0x7fbd4639b740>, 'Connection to  | 2026-12-29 |
| [Kauffmann @ Dynamics 365 Business Central](https://www.kauffmann.nl/feed/) | 1 | ConnectTimeout: HTTPSConnectionPool(host='www.kauffmann.nl', port=443): Max retries exceeded with url: /feed/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='www.kauffmann.nl', port=443) at 0x7fbd466322d0>, 'Co | 2026-12-29 |

2 source(s) auto-skipped this run (retry every 24h).
