# Caching, Asynchronism, and Communication

Source: `donnemartin/system-design-primer` (`README.md`).

## Caching

Caches absorb uneven traffic/hot keys and cut read latency by serving from memory instead of hitting disk/DB.

### Where & What to Cache
- **Placement:** Client (browser/OS) → CDN → Reverse Proxy/Web Server (e.g., Varnish) → Application Cache (**Redis**, **Memcached**) → Database internal buffer cache.
  - **Memcached vs. Redis:** Both are in-memory KV stores with LRU eviction; Redis adds optional persistence and rich structures (sorted sets, lists).
  - **Avoid local file-based caching** on app servers—it breaks stateless horizontal autoscaling.
- **Granularity:**
  - *Query-level caching:* Hash SQL query → result. Hard to invalidate when a single row/cell updates across multiple complex queries.
  - *Object-level caching:* Assemble domain objects in app code (sessions, rendered views, activity streams, user graphs) and invalidate/rebuild cleanly when underlying entities change.

### Cache Update Strategies

| Strategy | Flow | Pros | Disadvantages |
| :--- | :--- | :--- | :--- |
| **Cache-Aside (Lazy Loading)** | App checks cache → on miss, reads DB, populates cache, returns. | Only requested data is cached; resilient if cache dies (falls back to DB). | 3 network trips on miss; stale data if DB updates outside cache (mitigate with **TTL**); empty replacement node after crash causes cold-cache latency spike. |
| **Write-Through** | App reads/writes cache; cache synchronously updates DB before returning. | Cache stays fresh (never stale); fast subsequent reads. | Slow writes (2 synchronous hops); newly added/failed nodes lack old keys unless paired with cache-aside; caches rarely-read writes unless **TTL** is set. |
| **Write-Behind (Write-Back)** | App writes cache; cache flushes asynchronously to DB. | Very fast write throughput. | **Data loss risk** if cache crashes before flushing; higher implementation complexity. |
| **Refresh-Ahead** | Cache proactively refreshes hot entries before TTL expires. | Cuts read latency if predictions are accurate. | Mispredicting hot keys wastes compute/DB load and hurts performance. |

- **General caching disadvantages:** Cache invalidation complexity, consistency drift with source of truth, and extra infrastructure/app logic.

## Asynchronism & Queues

Move expensive or non-blocking operations off the critical request path, or pre-compute periodic aggregations.

- **Message Queues** (e.g., **Redis**, **RabbitMQ**, **Amazon SQS**): Producer enqueues job and responds immediately; worker pulls and processes asynchronously.
  - *Redis:* Simple broker, risk of message loss.
  - *RabbitMQ:* Rich AMQP routing, self-managed nodes.
  - *SQS:* Managed, higher latency, possible duplicate (at-least-once) delivery → consumers must be idempotent.
- **Task Queues** (e.g., **Celery**): Run and schedule compute-heavy background jobs.
- **Back Pressure:** Bounded queue lengths prevent queues from overflowing RAM to disk and collapsing throughput. When full, return **HTTP 503 (Server Busy)** and have clients retry with **exponential backoff**.
- **Disadvantages:** Unnecessary latency/complexity for cheap calculations or strictly synchronous/real-time workflows.

## Communication Protocols

### HTTP Verbs

| Verb | Purpose | Idempotent | Safe | Cacheable |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | Read resource | Yes | Yes | Yes |
| `POST` | Create resource / trigger process | No | No | Only with freshness headers |
| `PUT` | Create or replace resource | Yes | No | No |
| `PATCH` | Partial update | No | No | Only with freshness headers |
| `DELETE` | Delete resource | Yes | No | No |

### TCP vs. UDP
- **Use TCP when:** Every byte must arrive intact and in order (HTTP/web, DBs, SMTP, SSH). Uses handshakes, sequence numbers, checksums, ACKs/retries, flow & congestion control. Watch open-connection memory overhead between web threads and caches/DBs → use **connection pooling**.
- **Use UDP when:** Lowest latency matters most, late packets are worse than dropped packets, or broadcast is needed (VoIP, video streaming, real-time multiplayer games, DHCP, or high-volume Memcached reads). Connectionless; app handles reliability if needed.

### RPC vs. REST

| Dimension | RPC (e.g., Protobuf, Thrift, Avro) | REST (HTTP + Resource URIs) |
| :--- | :--- | :--- |
| **Focus** | Exposing **behaviors / procedures** (`POST /addItemToUsersItemsList`). | Exposing **resources / data** (`POST /persons/1234/items`). |
| **Best Fit** | High-performance internal service-to-service calls or custom native SDKs. | Public APIs, stateless horizontal scaling, HTTP caching. |
| **Disadvantages** | Tight client-server coupling; new method per use case; harder debugging; poorer out-of-the-box HTTP caching (e.g., Squid/CDNs). | Awkward for non-hierarchical actions/queries; nested resources cause multiple client round trips (bad on mobile); payload bloat over time as fields are added. |
