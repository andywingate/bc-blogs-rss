# Aggregator run

Fetched 128 sources in 19.1s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 76 | 117/121 |
| learn | 110 | 2/2 |
| github | 47 | 6/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 53 (auto-skipped) | HTTP 403 | never |
| [Business Central explained](https://bc365.co/feed/) | 49 (auto-skipped) | not a feed (SAXParseException) | 2026-12-08 |
| [Katson.com](https://katson.com/feed/) | 1 | not a feed (SAXParseException) | 2026-12-09 |
| [Discover Microsoft Business Central](https://www.bertverbeek.nl/feed/) | 1 | ConnectionError: HTTPSConnectionPool(host='www.bertverbeek.nl', port=443): Max retries exceeded with url: /feed/ (Caused by NewConnectionError("HTTPSConnection(host='www.bertverbeek.nl', port=443): Failed to establish | 2026-12-09 |
| [Kauffmann @ Dynamics 365 Business Central](https://www.kauffmann.nl/feed/) | 1 | not a feed (SAXParseException) | 2026-12-09 |

1 source(s) auto-skipped this run (retry every 24h).
