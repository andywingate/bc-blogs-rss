# Aggregator run

Fetched 130 sources in 22.3s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 91 | 119/123 |
| learn | 105 | 2/2 |
| github | 36 | 6/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Business Central explained](https://bc365.co/feed/) | 65 (auto-skipped) | not a feed (SAXParseException) | 2026-12-08 |
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 53 (auto-skipped) | HTTP 403 | never |
| [JAVIER ARMESTO](https://javiarmesto.substack.com/feed) | 33 | HTTP 403 | 2026-12-26 |
| [Business Central - Ivan Singleton](https://ivansingleton.dev/category/business-central/feed/) | 1 | ReadTimeout: HTTPSConnectionPool(host='ivansingleton.dev', port=443): Read timed out. (read timeout=15) | 2026-12-26 |
| [MS Dynamics Blogs (Dynamics Insights)](https://msdynamicsblogs.com/feed/) | 1 | ConnectTimeout: HTTPSConnectionPool(host='msdynamicsblogs.com', port=443): Max retries exceeded with url: /feed/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='msdynamicsblogs.com', port=443) at 0x7f1268076090 | 2026-12-26 |

1 source(s) auto-skipped this run (retry every 24h).
