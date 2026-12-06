# Databases and Storage

Source: `donnemartin/system-design-primer` (`README.md`).

## Relational Database Management System (RDBMS / SQL)

Tabular storage with **ACID** transactions:
- **Atomicity:** All or nothing.
- **Consistency:** Transitions DB from one valid state to another.
- **Isolation:** Concurrent execution produces the same result as serial execution.
- **Durability:** Committed data persists across failures.

### RDBMS Scaling Techniques

| Technique | How It Works | Key Disadvantages |
| :--- | :--- | :--- |
| **Master-Slave Replication** | Master handles reads + writes and replicates to read-only slaves (tree replication possible). On master failure, reads continue until slave promotion. | Slave promotion logic needed; replication lag; replicas bogged down replaying heavy writes (often single-threaded replay vs. parallel master writes); potential data loss if master dies before replicating; extra hardware/complexity. |
| **Master-Master Replication** | Multiple masters accept reads + writes and sync with each other. Survives loss of a master for both reads and writes. | Requires LB/app routing for writes; either loosely consistent (violating ACID) or higher write latency; conflict resolution complexity grows with nodes/latency; shares general replication disadvantages. |
| **Federation (Functional Partitioning)** | Split DB by domain/function (e.g., `forums`, `users`, `products`) so each DB handles less traffic and fits more hot data/indexes in RAM, enabling parallel writes. | Ineffective for huge single tables/functions; app logic must route queries to the right DB; cross-DB joins require complex server links; extra hardware/complexity. |
| **Sharding (Horizontal Partitioning)** | Distribute rows across separate DB instances (e.g., by user ID hash, last-name initial, or region). Reduces index size, replication load, and write contention. | App logic must route shards; cross-shard joins are complex; uneven data/power-user skew ("hot shards"); rebalancing is complex (mitigate with **consistent hashing**); still need replication per shard for HA. |
| **Denormalization** | Store redundant copies of data across tables (or use materialized views) to avoid expensive cross-table or cross-shard joins on read-heavy workloads (100:1–1000:1). | Data duplication; sync constraints add complexity; degrades performance under heavy write loads. |

### SQL Tuning Checklist

Always **benchmark** (e.g., `ab`) and **profile** (e.g., slow query log) first:
1. **Tighten schema:**
   - Prefer `CHAR` for fixed-length strings (fast random access) vs. `VARCHAR` (must scan to end).
   - Use `TEXT` for large text blocks (stores pointer; supports boolean search).
   - Use `INT` up to $2^{32}$ (~4B); `DECIMAL` for currency (avoids float rounding errors).
   - Store large `BLOB`s in Object Storage (e.g., S3) and store only the path/URL in SQL.
   - `VARCHAR(255)` fits an 8-bit length prefix in many RDBMS engines; mark columns `NOT NULL` where applicable.
2. **Use good indexes:** Index columns in `SELECT`, `WHERE`, `GROUP BY`, `ORDER BY`, `JOIN` (typically B-tree for $O(\log n)$ lookups). Trade-off: extra RAM/disk + slower writes; disable indexes during bulk loads and rebuild afterward.
3. **Avoid expensive joins:** Denormalize where read performance requires it.
4. **Partition tables:** Split hot subsets into separate tables to keep hot data in memory.
5. **Tune query cache:** Beware MySQL query-cache lock contention in older engines.

## NoSQL & BASE

Most NoSQL stores trade strict ACID for **BASE** (**B**asically **A**vailable, **S**oft state, **E**ventual consistency — AP in CAP), denormalized data, and application-side joins.

| Type | Abstraction | Characteristics & Best Fit | Examples |
| :--- | :--- | :--- | :--- |
| **Key-Value Store** | Hash table | $O(1)$ reads/writes (RAM or SSD); optional lexicographic key range scans & metadata. Simple models, caching, rapidly changing state; logic pushed to app layer. | Redis, Memcached, DynamoDB |
| **Document Store** | KV store with structured doc values (JSON/XML/binary) | Query inside document fields; flexible per-document schema across collections/tags. Semi-structured, occasionally changing objects. | MongoDB, CouchDB, DynamoDB, Elasticsearch |
| **Wide-Column Store** | `ColumnFamily<RowKey, Columns<ColKey, Value, Timestamp>>` | Columns grouped in families; timestamped cells for versioning/conflict resolution; lexicographically sorted row keys. Very large datasets, high availability/write throughput. | Bigtable, HBase, Cassandra |
| **Graph Database** | Nodes + relationship arcs | Optimized for complex many-to-many traversals and foreign-key webs (social graphs). Less mature ecosystem; often REST-accessed. | Neo4j, FlockDB |

## SQL vs. NoSQL Decision Guide

- **Choose SQL when:**
  - Data is structured with a strict relational schema.
  - You need complex joins and ACID transactions.
  - Fast indexed lookups and well-established tooling/scaling patterns fit your volume.
- **Choose NoSQL when:**
  - Data is semi-structured or needs a flexible/dynamic schema.
  - No complex joins are required.
  - You must store many TB/PB with massive write/IOPS throughput:
    - Clickstream and log ingestion
    - Leaderboards / scoring data
    - Temporary state (e.g., shopping carts)
    - Very hot lookup/metadata tables
