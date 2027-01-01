# Aggregator run

Fetched 129 sources in 21.3s.

| Output | Items | Sources OK |
|---|---|---|
| blogs | 95 | 118/123 |
| learn | 98 | 2/2 |
| github | 15 | 6/6 |

## Failing sources

| Source | Failures | Last error | Last success |
|---|---|---|---|
| [Business Central explained](https://bc365.co/feed/) | 71 (auto-skipped) | not a feed (SAXParseException) | 2026-12-08 |
| [JAVIER ARMESTO](https://javiarmesto.substack.com/feed) | 53 (auto-skipped) | HTTP 403 | 2026-12-26 |
| [Digital Revolution Awards](https://www.digitalrevolutionawards.com/feed/) | 53 (auto-skipped) | HTTP 403 | never |
| [Business Central - Ivan Singleton](https://ivansingleton.dev/category/business-central/feed/) | 6 | ReadTimeout: HTTPSConnectionPool(host='ivansingleton.dev', port=443): Read timed out. (read timeout=15) | 2027-01-01 |
| [MS Dynamics Blogs (Dynamics Insights)](https://msdynamicsblogs.com/feed/) | 2 | ConnectTimeout: HTTPSConnectionPool(host='msdynamicsblogs.com', port=443): Max retries exceeded with url: /feed/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='msdynamicsblogs.com', port=443) at 0x7f149428a150 | 2027-01-01 |
| [kimdandnavbc.com](https://kimdandnavbc.com/feed/) | 1 | ReadTimeout: HTTPSConnectionPool(host='kimdandnavbc.com', port=443): Read timed out. (read timeout=15) | 2027-01-01 |

2 source(s) auto-skipped this run (retry every 24h).
