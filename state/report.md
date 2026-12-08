# Aggregator run

Fetched 128 sources in 13.8s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 74 | 118/121 |
| learn | 114 | 2/2 |
| github | 39 | 6/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 53 (auto-skipped) | HTTP 403 | never |
| [Business Central explained](https://bc365.co/feed/) | 48 (auto-skipped) | not a feed (SAXParseException) | 2026-12-08 |
| [JAVIER ARMESTO](https://javiarmesto.substack.com/feed) | 5 | HTTP 403 | 2026-12-08 |
| [Business Central - Ivan Singleton](https://ivansingleton.dev/category/business-central/feed/) | 1 | ConnectionError: HTTPSConnectionPool(host='ivansingleton.dev', port=443): Max retries exceeded with url: /category/business-central/feed/ (Caused by NameResolutionError("HTTPSConnection(host='ivansingleton.dev', port= | 2026-12-08 |

1 source(s) auto-skipped this run (retry every 24h).
