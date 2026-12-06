# System Design Fundamentals and Trade-Offs

Source: `donnemartin/system-design-primer` (`README.md`). **Everything is a trade-off.**

## Performance vs. Scalability

- A service is **scalable** if adding resources produces proportional increases in **performance** (serving more units of work, or handling larger datasets).
- **Performance problem:** Slow for a *single* user.
- **Scalability problem:** Fast for a single user, slow under *heavy load*.

## Latency vs. Throughput

- **Latency:** Time required to perform an action or produce a result.
- **Throughput:** Number of such actions or results per unit of time.
- **Goal:** Maximize throughput while keeping latency within acceptable bounds.

## Availability vs. Consistency (CAP Theorem)

In a distributed system, you can guarantee at most two of:
- **Consistency:** Every read receives the most recent write or an error.
- **Availability:** Every request receives a non-error response, without guarantee that it contains the most recent write.
- **Partition Tolerance:** The system continues operating despite arbitrary message loss or network partitions.

Because networks are unreliable, **partition tolerance is mandatory**, forcing a choice between **CP** and **AP**:

| Mode | Behavior Under Partition | Best Fit |
| :--- | :--- | :--- |
| **CP (Consistency + Partition Tolerance)** | Waits for partitioned nodes or returns timeout/error rather than stale data. | Atomic reads/writes, financial balances, inventory locks. |
| **AP (Availability + Partition Tolerance)** | Serves the most recent available version on any reachable node; writes reconcile asynchronously after partition heals. | Eventual-consistency workloads, social feeds, DNS, high-uptime read/write paths. |

## Consistency Patterns

| Pattern | Behavior | Typical Systems & Use Cases |
| :--- | :--- | :--- |
| **Weak consistency** | After a write, reads may or may not see it (best effort). | Memcached; VoIP, video chat, real-time multiplayer games. |
| **Eventual consistency** | After a write, reads will eventually see it (typically within milliseconds); asynchronous replication. | DNS, email, highly available AP stores. |
| **Strong consistency** | After a write, subsequent reads always see it; synchronous replication. | File systems, RDBMS, transactional workloads. |

## Availability Patterns

Two complementary primitives: **fail-over** and **replication**.

### Fail-Over Modes
- **Active-Passive (Master-Slave failover):** Heartbeats monitor the active node; on heartbeat loss, the passive standby takes over the IP and resumes traffic. Downtime depends on *hot* vs. *cold* standby. Only the active node handles traffic.
- **Active-Active (Master-Master failover):** Both nodes serve traffic and spread load. Public-facing setups use DNS with multiple public IPs; internal setups expose both endpoints to application logic.
- **Disadvantages of fail-over:**
  - Adds hardware and operational complexity.
  - Potential data loss if the active node fails before newly written data replicates to the passive node.

### Availability in Numbers (Nines)

| Target Availability | Downtime / Year | Downtime / Month | Downtime / Week | Downtime / Day |
| :--- | :--- | :--- | :--- | :--- |
| **99.9% (Three 9s)** | 8h 45m 57s | 43m 49.7s | 10m 4.8s | 1m 26.4s |
| **99.99% (Four 9s)** | 52m 35.7s | 4m 23s | 1m 5s | 8.6s |

### Composite Availability: Sequence vs. Parallel

- **In Sequence** (both `Foo` and `Bar` required):
  $$\text{Availability}_{\text{total}} = A_{\text{Foo}} \times A_{\text{Bar}}$$
  Example: `99.9% × 99.9% = 99.8%` (overall availability decreases).
- **In Parallel** (redundant `Foo` and `Bar`):
  $$\text{Availability}_{\text{total}} = 1 - (1 - A_{\text{Foo}}) \times (1 - A_{\text{Bar}})$$
  Example: `1 - (0.001 × 0.001) = 99.9999%` (overall availability increases).
