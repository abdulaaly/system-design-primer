# System Design Case Studies (8 Reference Solutions)

Source: `donnemartin/system-design-primer/solutions/system_design/`.

---

## 1. Design Pastebin.com (or Bit.ly)
- **Scope:** Anonymous paste creation (optional timed expiration), view paste by short URL, monthly visit analytics (non-realtime), expired-paste cleanup, high availability. *Out of scope:* user accounts, editing, visibility ACLs, custom URLs. *(Bit.ly variant stores target URL instead of paste text.)*
- **Scale & Math:** 10M users; 10M writes/mo (**~4/s**), 100M reads/mo (**~40/s**, 10:1 read:write); ~1.27 KB/paste (1 KB text + `shortlink` 7B + `expiration_length_in_minutes` 4B + `created_at` 5B + `paste_path` 255B) → **12.7 GB/mo**, **~450 GB** & **360M shortlinks** in 3 years.
- **Core Design:**
  - **SQL `pastes` table** (`shortlink CHAR(7) PK`, `expiration_length_in_minutes INT`, `created_at DATETIME` indexed, `paste_path VARCHAR(255)`) + **Object Store (S3)** for paste body.
  - **Shortlink generation:** `base62(md5(ip_address + timestamp))[:7]` ($62^7$ space; `a-zA-Z0-9` avoids URL-unsafe `+`/`/` of Base64); check SQL PK for collision, retry if needed.
  - **REST API:** `POST /api/v1/paste` → `{"shortlink"}`; `GET /api/v1/paste?shortlink=...`.
  - **Analytics:** Non-realtime **MapReduce** (`MRJob`) over web server logs emitting `(YYYY-MM, url) -> 1`, summed in reducer, stored in analytics warehouse (Redshift/BigQuery).
  - **Expiration:** Scan `created_at` / expiration timestamps and delete/mark expired.
- **Scaling:** Memory cache (Redis/Memcached) in front of SQL read replicas for skewed hot reads; CDN for static assets; SQL scaling (sharding/federation) if write master saturates.

---

## 2. Design Twitter Timeline and Search (or Facebook Feed)
- **Scope:** Post tweet (fanout + push/email notifications), view user timeline, view home timeline, keyword search, high availability. *Out of scope:* Firehose streaming, complex reply/retweet visibility filters, analytics.
- **Scale & Math:** 100M active users; 500M tweets/day (**15B/mo**, **~6,000/s**); avg fanout 10 → 150B fanout deliveries/mo (**~60,000/s**); 250B reads/mo (**~100,000/s**); 10B searches/mo (**~4,000/s**). ~10 KB/tweet (mostly media) → **150 TB/mo**, **5.4 PB in 3 years**.
- **Core Design:**
  - **Write path:** Write API stores tweet in SQL (for user timeline), media in **Object Store**, indexes in **Search Index Service**, pushes notifications via async **Queue**, and calls **Fan Out Service** → looks up followers in **User Graph Service** (cached) and pushes `(tweet_id, user_id, meta)` into each follower's home timeline **Redis list** (`O(n)` writes per tweet).
  - **Home timeline read:** Timeline Service fetches pre-built list from **Memory Cache** (`O(1)`), then `mget`s details from **Tweet Info Service** and **User Info Service** (`O(n)`).
  - **User timeline read:** Read from **SQL Database**.
  - **Search:** Parse/tokenize/normalize query → **scatter-gather** across **Search Cluster** (e.g., Lucene, kept in RAM for low latency) → merge, rank, sort.
- **Scaling & Celebrity Problem:**
  - Users with millions of followers bottleneck fanout (minutes-long lag & `@reply` race conditions) → **skip fanout for high-follower accounts**; instead fetch/search their tweets at read time and merge/re-order with the cached home timeline.
  - Cache only recent N hundred tweets per home timeline, and only for users active in last 30 days (rebuild inactive timelines from SQL on login). Store recent month in Tweet Info cache; shard/federate SQL or move cold/high-write data to NoSQL.

---

## 3. Design a Web Crawler
- **Scope:** Crawl seed/discovered URLs, build reverse index + static titles/snippets, serve search queries (high-level), high availability. *Out of scope:* search analytics, personalization, PageRank.
- **Scale & Math:** 1B links crawled ~weekly → **4B crawls/mo** (**~1,600 writes/s**); 500 KB avg page → **2 PB/mo**, **72 PB in 3 years**; 100B searches/mo (**~40,000/s**).
- **Core Design:**
  - **NoSQL KV / Redis Sorted Set** for priority-ranked `links_to_crawl`, plus `crawled_links` storing `(url, page_signature)`.
  - **Crawler loop:** Pop max-priority URL → compare page signature (Jaccard index / cosine similarity) against `crawled_links` → if duplicate/cycle, **reduce priority**; else enqueue jobs to **Reverse Index Service** and **Document Service**, extract child URLs into `links_to_crawl`, record `(url, signature)` in `crawled_links`.
  - **URL dedup at scale:** MapReduce emitting `(url, 1)` and keeping `total == 1`.
  - **Freshness & Politeness:** Track `timestamp` per crawl (default 1-week refresh, shorter for hot/frequently updated sites via update-interval mining); respect `robots.txt`.
- **Scaling:** Memory cache for hot search queries; shard & federate Reverse Index and Document Services; **local periodic DNS cache** inside Crawler Service (DNS lookup bottleneck); connection pooling (or UDP where applicable); high network bandwidth provisioning.

---

## 4. Design Mint.com
- **Scope:** Connect financial accounts, extract transactions daily (for 30-day active users), categorize transactions (with manual override, no auto re-categorization), monthly category spend analytics, budget recommendations + threshold notifications, high availability.
- **Scale & Math:** 10M users (10 budget categories each = 100M items), 30M accounts, 50K sellers; 5B tx/mo (**~2,000 writes/s**), 500M reads/mo (**~200/s**, **10:1 write-heavy**); ~50 B/tx → **250 GB/mo**, **9 TB in 3 years**.
- **Core Design:**
  - **SQL tables:** `accounts` (indexed on `id`, `user_id`, `created_at`), `transactions` (`amount DECIMAL`, indexed on `id`, `user_id`, `created_at`), `monthly_spending` (`month_year`, `category`, `amount`, `user_id`).
  - **Async extraction pipeline:** `Accounts API` enqueues job to **SQS/RabbitMQ** → `Transaction Extraction Service` scrapes bank API, writes raw logs to **Object Store (S3)** → `Category Service` uses ~12 MB in-memory `seller -> category` dict + min-heap of crowdsourced manual overrides (`O(1)` lookup) → `Budget Service` aggregates monthly spending (via SQL or **MapReduce** `SpendingByCategory` over raw S3 logs) & triggers `Notification Service` via queue.
  - **Budget memory optimization:** Derive defaults from income-tier templates (`40% housing, 20% food, ...`) and store only user overrides in `budget_overrides`.
- **Scaling:** Cache-aside Redis/Memcached for sessions, recent transactions, and category aggregates; offload `monthly_spending` / historical analytics to **Redshift/BigQuery** and keep only 1 month of hot `transactions` in SQL; shard/federate SQL or move high-write data to NoSQL for 2,000+ writes/s.

---

## 5. Design Data Structures for a Social Network (Shortest Path)
- **Scope:** Find shortest unweighted path between two users; high availability. Constraint: graph doesn't fit on one machine; avoid Neo4j/GraphQL to exercise distributed primitives.
- **Scale & Math:** 100M users, avg 50 friends → **5B friend edges**; 1B friend searches/mo (**~400/s**).
- **Core Design:**
  - Single-machine **BFS** (`deque`, `prev_node_keys`, `visited_ids`) cannot fit in one host's RAM.
  - Distributed architecture: **User Graph Service** queries **Lookup Service** (`person_id -> PersonServer`) to resolve sharded **Person Servers** holding `{person_id: Person(id, name, friend_ids)}`.
  - Reconstruct path backwards from `prev_node_keys[dest]` and reverse.
- **Scaling & Optimizations:**
  - Memory cache for hot `Person` objects and complete/partial BFS paths (or offline batch-computed paths in NoSQL).
  - **Batch friend lookups** targeting the same `PersonServer` to cut network hops; **geo/location-shard** `PersonServer`s since friends cluster geographically.
  - **Bidirectional BFS** (meet in the middle from source & destination); prioritize high-degree hubs to reduce hops; enforce hop/time budgets. (In real life without the constraint, consider a graph DB like Neo4j.)

---

## 6. Design a Key-Value Cache for Search Engine Queries
- **Scope:** Cache most recent search query results `(query -> titles/snippets)`, fast lookup, bounded RAM eviction, high availability.
- **Scale & Math:** 10M users; 10B queries/mo (**~4,000/s**); ~270 B/entry (`query` 50B + `title` 20B + `snippet` 200B) → **2.7 TB/mo** if every query were unique and kept.
- **Core Design:**
  - **LRU Cache** combining a **Hash Map** (`query -> Node`) for $O(1)$ lookup + **Doubly-Linked List** (`head` = most recent, `tail` = least recent) for $O(1)$ `move_to_front`, `append_to_front`, and `remove_from_tail` eviction.
  - `QueryApi` parses/normalizes query → checks cache (`cache-aside`) → on miss calls `ReverseIndexService`, caches result with **TTL** (to handle page updates, additions/deletions, rank changes).
- **Scaling Across Machines:**
  - Option 1: Per-machine local cache → low hit rate.
  - Option 2: Replicated full cache on every machine → wastes RAM.
  - **Option 3 (Best):** **Shard cache across cluster** via `hash(query)` using **consistent hashing** so machines hold disjoint hot subsets and survive node additions/removals with minimal key churn.

---

## 7. Design Amazon's Sales Rank by Category
- **Scope:** Compute past week's top-selling products per category (updated hourly; items can belong to multiple categories, no nested subcategories), serve popular-by-category queries, high availability.
- **Scale & Math:** 10M products, 1,000 categories; 1B transactions/mo (**~400 writes/s**), 100B reads/mo (**~40,000/s**, **100:1 read-heavy**); ~40 B/tx → **40 GB/mo**, **1.44 TB in 3 years**.
- **Core Design:**
  - Raw `Sales API` logs stored in **Object Store (S3)** (tab-delimited: `timestamp, product_id, category_id, qty, total_price, seller_id, buyer_id`).
  - **2-step MapReduce (`MRJob`)** (`SalesRanker`):
    1. *Step 1:* Filter past 7 days → emit `(category_id, product_id) -> qty`; reducer sums total sold.
    2. *Step 2:* Re-key to `(category_id, total_sold) -> product_id` so MapReduce shuffle/sort produces sorted per-category rankings; identity reducer outputs results to SQL `sales_rank` table (indexed on `id`, `category_id`, `product_id`).
  - `Read API` serves `GET /api/v1/popular?category_id=...`.
- **Scaling:** Memory cache (Redis/Memcached) absorbs the 40,000 req/s uneven read load; store historical raw sales in S3 / Redshift; shard/federate SQL or move high-throughput tables to NoSQL if writes/misses outgrow master-slave replicas.

---

## 8. Design a System That Scales to Millions on AWS
*(See `system-design-reviewer/references/scaling-evolution-and-audit-checklists.md` for the full 6-stage progression from 1 box to 10M users / 40,000 reads/s / 400 writes/s / 1 TB/mo.)*
