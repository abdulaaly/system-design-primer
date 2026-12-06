# Iterative Scaling Evolution and Audit Checklists

Source: `donnemartin/system-design-primer` (`solutions/system_design/scaling_aws/README.md` and all `Disadvantage(s)` sections).

## The Iterative Scaling Loop

Never jump directly from a 1-box prototype to a multi-region distributed architecture. Always iterate:
1. **Benchmark / Load Test**
2. **Profile** for actual bottlenecks
3. **Mitigate the active bottleneck** while weighing trade-offs
4. **Repeat**

## 6-Stage Scaling Progression (1 User → 10M+ Users)

| Stage | Trigger / Bottleneck | Architectural Change | New Trade-Offs Introduced |
| :--- | :--- | :--- | :--- |
| **1. Single Box** | 1–2 users / MVP | Single web+app server + local DB (e.g., MySQL), Elastic IP, DNS, strict firewall (80/443 public, SSH allowlisted, block outbound). Vertical scaling + host monitoring. | Expensive vertical ceiling; zero redundancy/failover; DB & web contend for CPU/RAM/disk. |
| **2. Users+** | DB CPU/RAM + disk growth from user media | Move static assets to **Object Store** (S3); move DB to separate managed instance (RDS Multi-AZ); isolate internal tiers in **VPC private subnet** (only web server in public subnet). | Higher operational/cloud cost; cross-host latency; tighter VPC/IAM security surface. |
| **3. Users++** | Single web server peak-hour bottleneck & SPOF | Add **Load Balancer** (multi-AZ active-active/active-passive, SSL termination); multiple **Web Servers** (reverse proxy) separated from **Application Servers** (Read/Write API split); **DB Master-Slave Failover**; **CDN** for static/cacheable content. | Added LB/proxy complexity; servers must externalize state; CDN URL rewrites & TTL staleness. |
| **4. Users+++** | Read-heavy load (e.g., 100:1) saturating DB | Externalize sessions + hot DB rows into **Memory Cache** (Redis/Memcached) so web/app tiers are stateless; add **DB Read Replicas** behind internal LB (try DB's built-in cache first before adding Redis). | Cache invalidation & stale reads; replication lag; extra infra to operate. |
| **5. Users++++** | Diurnal traffic spikes & DevOps toil | Add **Autoscaling** groups per Web/App tier across AZs (scheduled or CloudWatch CPU/latency/network triggers); automate provisioning (Ansible/Chef/Puppet); full observability stack (host, LB, log analysis, external synthetic monitoring, error reporting, PagerDuty). | Scale-up/down lag during sudden spikes; autoscaling configuration complexity. |
| **6. Users+++++** | Monolithic DB size/write ceiling & heavy inline jobs | Offload cold/historical data to **Data Warehouse** (Redshift/BigQuery) or **Object Store**; apply **SQL scaling** (Federation, Sharding, Denormalization, SQL tuning) or move high-IOPS/non-relational data to **NoSQL**; split slow jobs onto **Queues + Workers** (SQS + worker pool/Lambda). | Cross-shard joins; shard skew/rebalancing; eventual consistency; distributed tracing & debugging overhead. |

---

## Component Audit Checklists (Compiled from Repo "Disadvantage(s)")

### Availability & Failover
- [ ] **No single load balancer or reverse proxy:** Use active-passive or active-active pairs across AZs.
- [ ] **No silent data loss on failover:** Verify replication mode before promoting a standby; active-passive can lose un-replicated recent writes.
- [ ] **Stateless compute:** No local sessions, local uploaded files, or local file-based caches on app/web nodes (breaks autoscaling).

### Databases & Storage
- [ ] **Replication lag awareness:** High write volume can bog down single-threaded read-replica replay; avoid reading-your-own-writes from lagging replicas.
- [ ] **Master-master hazards:** Check for loose consistency (ACID violation), higher write latency, or unresolved write conflicts.
- [ ] **Sharding & federation traps:** Check for cross-shard joins, uneven "hot shard" power users, and rebalancing strategy (prefer consistent hashing).
- [ ] **Denormalization drift:** Duplicated columns/materialized views have sync mechanisms and aren't placed on write-heavy tables.
- [ ] **SQL schema & index hygiene:** Currency uses `DECIMAL` (not float); fixed-length codes use `CHAR`; large binaries live in Object Storage (not `BLOB`); `NOT NULL` set where valid; B-tree indexes exist on `WHERE`/`JOIN`/`ORDER BY`/`GROUP BY` columns without over-indexing write-heavy tables.
- [ ] **Right DB engine:** Relational/ACID/joins → SQL; massive IOPS/TB-PB/schema-free logs/carts/leaderboards → NoSQL.

### Caching
- [ ] **Strategy matches consistency & durability needs:**
  - *Cache-aside:* Has TTL to bound stale DB updates; handles 3-trip miss penalty and empty replacement node cold-start.
  - *Write-through:* Paired with cache-aside + TTL so cold nodes populate and unused writes expire.
  - *Write-behind:* **Flag as Critical** if used for durable financial/transactional data (risk of data loss before async DB flush).
  - *Refresh-ahead:* Access patterns are predictable; otherwise wastes DB load.
- [ ] **Granularity:** Avoid brittle query-level hashes for mutable multi-table queries; prefer object-level caching with explicit invalidation.

### Asynchronism & Networking
- [ ] **Offload slow work:** Heavy processing, external API polling, notifications, and large fan-out run on queues/workers, not inline HTTP requests.
- [ ] **Back pressure:** Queues are bounded in memory; overload triggers HTTP 503 + client exponential backoff rather than OOM/disk spill.
- [ ] **Idempotent consumers:** At-least-once queues (e.g., SQS) can deliver duplicates—handlers must be idempotent.
- [ ] **Connection pooling:** Web/app threads pool connections to DBs and caches (avoid TCP connection exhaustion).
- [ ] **Protocol fit:** Public APIs use stateless REST (watch N+1 mobile round trips and payload bloat); high-throughput internal services use RPC (watch tight coupling & lack of HTTP caching); real-time loss-tolerant streams use UDP.

### Security Basics
- [ ] TLS in transit and encryption at rest.
- [ ] Parameterized SQL queries (no raw string concatenation); input sanitization against XSS.
- [ ] Least privilege: private subnets for DBs/caches/workers, minimal open ports, scoped credentials.
