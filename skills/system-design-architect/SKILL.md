---
name: system-design-architect
description: >-
  Guides distributed system architecture design, trade-off analysis, and
  back-of-the-envelope capacity estimation using the 4-step methodology from
  system-design-primer. Use when designing a new backend/service, planning
  scalability, choosing databases/caches/queues/APIs, or sizing traffic and storage.
---

# System Design Architect

Apply the 4-step architecture workflow below whenever designing a system, choosing infrastructure components, or estimating scale. **Everything is a trade-off**: state both benefits and disadvantages of every major choice.

## Step 1: Outline Use Cases, Constraints, and Assumptions

Clarify (or state explicitly if designing autonomously):
1. **In-scope vs. out-of-scope features** (who uses it, core inputs/outputs).
2. **Scale & traffic pattern:** Users (DAU/MAU), reads/day vs. writes/day, read:write ratio, payload size, retention period.
3. **Non-functional targets:** Latency vs. throughput priority, consistency vs. availability (CAP), target availability nines (`99.9%`, `99.99%`), uneven/hot-key traffic.

## Step 2: Run Back-of-the-Envelope Calculations

Do not do rough mental math when numbers matter. Run the bundled estimator script:

```bash
python ./scripts/estimate_capacity.py --dau 10000000 --reads-per-user 10 --writes-per-user 1 --payload-bytes 1270 --retention-years 3 --availability-nines 99.99 --json
```

(Resolve `./scripts/estimate_capacity.py` relative to this `SKILL.md` directory; pass `--help` for all options.)

Read [Latency and Powers of Two](./references/latency-and-powers-of-two.md) when you need quick conversion rules (`1 req/s ≈ 2.5M req/month`, `40 req/s ≈ 100M/month`, `400 req/s ≈ 1B/month`), powers-of-two byte tables, or hardware latency comparisons.

## Step 3: Create High-Level & Core Component Design

1. **Sketch the end-to-end flow** (Clients → DNS/CDN → Load Balancer / Reverse Proxy → Stateless API / Application Layer → Cache / Database / Object Store / Queue) and render a Mermaid diagram when visual structure helps.
2. **Select components using the distilled references** (load only the file(s) relevant to the current problem):
   - Core trade-offs, CAP, consistency, failover, availability math: [Fundamentals and Trade-Offs](./references/fundamentals-and-tradeoffs.md)
   - DNS, CDN (push vs. pull), LB (L4 vs. L7), Reverse Proxy, App Layer / Microservices / Service Discovery, Security: [Infrastructure Building Blocks](./references/infrastructure-building-blocks.md)
   - RDBMS scaling (replication, federation, sharding, denormalization, SQL tuning) & NoSQL (Key-Value, Document, Wide-Column, Graph) & SQL vs. NoSQL: [Databases and Storage](./references/databases-and-storage.md)
   - Caching (levels, cache-aside, write-through, write-behind, refresh-ahead), Async Queues & Back Pressure, HTTP/TCP/UDP/RPC/REST: [Caching, Async, and Communication](./references/caching-async-communication.md)
3. **Define concrete contracts:** Public REST endpoints (or internal RPC interfaces) and core table/key-value schemas with indexes.

## Step 4: Scale the Design & Identify Bottlenecks

Never jump straight to over-engineered infra without justifying each layer iteratively (`Benchmark/Load Test → Profile → Mitigate Bottleneck → Repeat`). Address:
- **Single points of failure (SPOFs):** Active-passive vs. active-active failover across AZs/regions.
- **Hot reads / traffic spikes:** CDN + memory cache (Redis/Memcached) + read replicas (watch replication lag).
- **Write bottlenecks & large datasets:** Sharding (consistent hashing), federation, denormalization, NoSQL offloading, or data warehousing/object storage for cold data.
- **Slow inline work:** Decouple via message/task queues with bounded queue sizes and back pressure (HTTP 503 + exponential backoff).

## Validation Checklist

Before finalizing a design, verify:
- [ ] Every core assumption and constraint is stated explicitly.
- [ ] QPS, peak QPS, bandwidth, and multi-year storage match `estimate_capacity.py` output.
- [ ] Every introduced component (LB, cache, replica, shard, queue) names at least one concrete trade-off or failure mode.
- [ ] Data persistence, security basics (TLS, encryption at rest, parameterized queries, least privilege), and async failure handling are addressed.
