---
name: system-design-reviewer
description: >-
  Audits an existing codebase, backend architecture, database schema, or RFC for
  single points of failure, scaling bottlenecks, caching bugs, and component
  anti-patterns based on system-design-primer. Use when reviewing system
  reliability, diagnosing scalability limits, or checking readiness for growth.
---

# System Design Reviewer

Inspect the target codebase, config, schema, or design document systematically against the failure modes, component disadvantages, and iterative scaling milestones distilled from `system-design-primer`.

## Workflow

### 1. Establish Current Scale & Baseline
Identify from the repo, docs, or user prompt:
- What tier of scale the system is currently at (`Single Box` → `Users+` → `Users++` → `Users+++` → `Users++++` → `Users+++++`).
- Workload shape (read-heavy vs. write-heavy, payload sizes, stateful vs. stateless tiers, sync vs. async paths).

### 2. Run the Disadvantage & Bottleneck Audit
Read [Scaling Evolution and Audit Checklists](./references/scaling-evolution-and-audit-checklists.md) and evaluate the target across all relevant dimensions:
1. **Single Points of Failure & Availability:** Single LB/reverse proxy, single DB master without failover, stateful web/app servers storing local sessions or local files.
2. **Database & Storage Risks:** Unbounded table growth, missing B-tree indexes on `SELECT`/`JOIN`/`ORDER BY`/`GROUP BY`, `BLOB`s stored in RDBMS instead of object storage, `FLOAT` instead of `DECIMAL` for currency, replication lag on read replicas under heavy writes, hot shards or cross-shard joins.
3. **Caching Hazards:** Cache-aside stale data without TTL/invalidation, write-behind data loss risk on node crash, query-level cache invalidation complexity, thundering herd / cold-node failure latency spikes, file-based caching breaking horizontal autoscaling.
4. **Asynchronism & Back Pressure:** Slow operations (email, media processing, third-party API sync, fan-out) blocking request threads inline; unbounded queues risking OOM/disk thrash without HTTP 503 + exponential backoff; at-least-once duplicate delivery (e.g., SQS) without idempotency.
5. **Network, Protocol & Security Hygiene:** Connection-pool exhaustion (`web -> cache/DB`), REST N+1 round-trips on nested resources vs. tightly coupled internal RPCs, unencrypted transit/rest, non-parameterized SQL, missing least privilege or public exposure of internal tiers.

If a finding requires deeper trade-off comparison, consult the sibling reference files in `../system-design-architect/references/`.

### 3. Deliver Prioritized Findings
Structure your review as:
- **Critical (Reliability / Data Loss / Security)** — e.g., SPOF, write-behind data loss, SQL injection, unauthenticated internal endpoint.
- **High (Scaling Bottlenecks)** — e.g., stateful servers blocking autoscaling, inline heavy work, hot uncached DB queries.
- **Medium (Maintainability / Future Scale)** — e.g., missing indexes, sub-optimal data types, missing back pressure or observability.
- **Next Iterative Milestone:** Recommend the *smallest* next scaling step (`Benchmark/Load Test → Profile → Mitigate → Repeat`) rather than premature over-engineering.

## Validation

Ensure every reported finding cites the exact file, symbol, config, or architecture component observed (never invent unverified gaps) and states both the **risk** and the **trade-off** of the proposed fix.
