# Concept Drills, Study Guide, and Real-World Architectures

Source: `donnemartin/system-design-primer` (`README.md` & `resources/flash_cards/*.apkg`).

## Interview Prep Study Guide

| Prep Timeline | Focus | Practice Depth |
| :--- | :--- | :--- |
| **Short** | Breadth across core topics, 4-step approach, a few company blogs/real architectures | Solve **some** System Design & OOD exercises |
| **Medium** | Breadth + selective depth | Solve **many** exercises & review additional prompts |
| **Long** | Breadth + deep trade-off mastery | Solve **most** exercises & study real architecture papers |

---

## Rapid-Fire Concept Drills (42 Core Flashcard Topics)

Use these prompts for one-question-at-a-time drills:

1. **Performance vs. Scalability:** How do you distinguish a performance problem from a scalability problem?
2. **Latency vs. Throughput:** Define both and state the optimization target.
3. **CAP Theorem:** Why is `P` non-negotiable in distributed systems, and when do you pick `CP` vs. `AP`?
4. **Consistency Patterns:** Contrast *weak*, *eventual*, and *strong* consistency with real examples.
5. **Fail-over:** Compare *active-passive* (hot vs. cold standby) and *active-active*, plus two risks of failover.
6. **Availability Nines:** How much annual downtime does `99.9%` vs. `99.99%` allow? How do you compute total availability in *sequence* vs. *parallel*?
7. **DNS:** Explain `NS`, `MX`, `A`, `CNAME` records, DNS routing policies, and DNS failure/DDoS risks.
8. **CDN:** Compare *Push* vs. *Pull* CDNs and explain TTL staleness vs. origin load.
9. **Load Balancer:** Contrast *Layer 4* vs. *Layer 7* load balancing, plus SSL termination & session persistence.
10. **Horizontal Scaling:** Why must horizontally scaled servers be stateless, and what downstream bottlenecks appear?
11. **Reverse Proxy vs. Load Balancer:** When is a reverse proxy useful with even a single backend server?
12. **Application Layer & Service Discovery:** Why split web and app layers? How do Consul, etcd, and ZooKeeper enable service discovery?
13. **RDBMS Scaling:** Explain *Master-Slave*, *Master-Master*, *Federation*, *Sharding*, and *Denormalization*—and name one major disadvantage of each.
14. **SQL Tuning:** How do `CHAR` vs. `VARCHAR`, `DECIMAL` vs. `FLOAT`, avoiding `BLOB`s, `NOT NULL`, B-tree indexes, and table partitioning improve performance?
15. **NoSQL & BASE:** Contrast *ACID* vs. *BASE*, and match *Key-Value*, *Document*, *Wide-Column*, and *Graph* DBs to use cases.
16. **SQL vs. NoSQL:** Give 4 reasons to choose SQL and 4 reasons (plus sample workloads) to choose NoSQL.
17. **Caching Layers & Granularity:** Compare caching at Client, CDN, Reverse Proxy, App (Redis vs. Memcached), and DB; contrast query-level vs. object-level caching.
18. **Cache Update Strategies:** Contrast *Cache-aside*, *Write-through*, *Write-behind*, and *Refresh-ahead*—especially data-loss and stale-read risks.
19. **Asynchronism & Back Pressure:** Contrast Message Queues (Redis/RabbitMQ/SQS) vs. Task Queues (Celery); how does back pressure (HTTP 503 + exponential backoff) prevent queue collapse?
20. **HTTP, TCP, UDP:** Which HTTP verbs are safe/idempotent/cacheable? When do you pick UDP over TCP? How does connection pooling help TCP?
21. **RPC vs. REST:** Compare resource-oriented REST vs. behavior-oriented RPC and their trade-offs (coupling, caching, mobile round trips).
22. **Security Basics:** Name the 4 baseline system design security practices (transit/rest encryption, sanitization, parameterized queries, least privilege).
23. **Latency & Powers of Two:** Roughly how much slower is SSD vs. RAM, HDD vs. RAM, and intercontinental RTT vs. datacenter RTT?

---

## Additional Classic Interview Prompts (from Appendix)

- File sync service (Dropbox)
- Search engine (Google) / Scalable web crawler
- Collaborative editor (Google Docs)
- Distributed KV store (Redis) / Cache system (Memcached)
- Recommendation engine (Amazon)
- URL shortener (Bitly / TinyURL)
- Chat app (WhatsApp / Facebook Chat)
- Photo sharing (Instagram)
- News feed / Timeline (Facebook)
- Graph search (Facebook)
- CDN (Cloudflare)
- Trending topics (Twitter)
- Distributed unique ID generator (Twitter Snowflake)
- Top-K requests over a sliding time interval
- Multi-datacenter data serving
- Online multiplayer card game
- API rate limiter
- Stock exchange / matching engine (NASDAQ / Binance)

---

## Real-World Systems Reference Map (from Appendix)

| Category | System | Core Concept / Origin |
| :--- | :--- | :--- |
| **Data Processing** | **MapReduce** | Batch distributed map/shuffle/reduce (Google) |
| | **Spark** | In-memory DAG distributed data processing (Databricks) |
| | **Storm** | Distributed real-time stream processing (Twitter) |
| **Data Store** | **Bigtable / HBase / Cassandra** | Distributed wide-column stores (Google / Apache / Facebook) |
| | **DynamoDB** | Partitioned AP key-value/document store (Amazon) |
| | **MongoDB** | Document-oriented store |
| | **Spanner** | Globally distributed, externally consistent DB (Google) |
| | **Memcached / Redis** | Distributed in-memory cache; Redis adds persistence & data structures |
| **File System** | **GFS / HDFS** | Distributed chunked file storage (Google / Hadoop) |
| **Coordination / Infra** | **Chubby / ZooKeeper** | Distributed lock & coordination service |
| | **Dapper** | Distributed request tracing (Google) |
| | **Kafka** | Partitioned pub/sub commit log / message queue (LinkedIn) |
