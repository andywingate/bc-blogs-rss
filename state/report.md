# Aggregator run

Fetched 130 sources in 22.1s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 93 | 119/123 |
| learn | 104 | 2/2 |
| github | 47 | 2/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Business Central explained](https://bc365.co/feed/) | 58 (auto-skipped) | not a feed (SAXParseException) | 2026-12-08 |
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 53 (auto-skipped) | HTTP 403 | never |
| [JAVIER ARMESTO](https://javiarmesto.substack.com/feed) | 7 | HTTP 403 | 2026-12-18 |
| [Recent Commits to AL:master](https://github.com/microsoft/AL/commits/master.atom) | 1 | ConnectionError: ('Connection aborted.', ConnectionResetError(104, 'Connection reset by peer')) | 2026-12-18 |
| [Recent Commits to ALAppExtensions:main](https://github.com/microsoft/ALAppExtensions/commits/main.atom) | 1 | ConnectionError: HTTPSConnectionPool(host='github.com', port=443): Max retries exceeded with url: /microsoft/ALAppExtensions/commits/main.atom (Caused by NewConnectionError("HTTPSConnection(host='github.com', port=443 | 2026-12-18 |
| [Recent Commits to BCQuality:main](https://github.com/microsoft/BCQuality/commits/main.atom) | 1 | ConnectionError: HTTPSConnectionPool(host='github.com', port=443): Max retries exceeded with url: /microsoft/BCQuality/commits/main.atom (Caused by NewConnectionError("HTTPSConnection(host='github.com', port=443): Fai | 2026-12-18 |
| [Recent Commits to alguidelines:main](https://github.com/microsoft/alguidelines/commits/main.atom) | 1 | ConnectionError: HTTPSConnectionPool(host='github.com', port=443): Max retries exceeded with url: /microsoft/alguidelines/commits/main.atom (Caused by NewConnectionError("HTTPSConnection(host='github.com', port=443):  | 2026-12-18 |
| [Katson.com](https://katson.com/feed/) | 1 | ConnectTimeout: HTTPSConnectionPool(host='katson.com', port=443): Max retries exceeded with url: /feed/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='katson.com', port=443) at 0x7f84cfbd3ce0>, 'Connection to  | 2026-12-18 |
| [Kauffmann @ Dynamics 365 Business Central](https://www.kauffmann.nl/feed/) | 1 | ConnectTimeout: HTTPSConnectionPool(host='www.kauffmann.nl', port=443): Max retries exceeded with url: /feed/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='www.kauffmann.nl', port=443) at 0x7f84d0056ab0>, 'Co | 2026-12-18 |

1 source(s) auto-skipped this run (retry every 24h).
