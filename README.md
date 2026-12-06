<div align="center">
  <img src="./assets/logo.svg" alt="System Design Primer for AI Agents logo" width="84" height="84" />
  <h1>System Design Primer for AI Agents</h1>
  <p><strong>Turn AI coding agents into distributed systems architects.</strong></p>

  <p>
    <a href="./LICENSE"><img src="https://img.shields.io/badge/License-CC%20BY%204.0-blue.svg" alt="License: CC BY 4.0" /></a>
    <a href="https://github.com/abdulaaly/system-design-primer/stargazers"><img src="https://img.shields.io/github/stars/abdulaaly/system-design-primer?style=flat" alt="GitHub Stars" /></a>
    <a href="https://github.com/abdulaaly/system-design-primer/actions/workflows/ci.yml"><img src="https://github.com/abdulaaly/system-design-primer/actions/workflows/ci.yml/badge.svg" alt="CI Build Status" /></a>
    <a href="https://github.com/abdulaaly/system-design-primer/releases"><img src="https://img.shields.io/badge/Version-v1.0.0-38BDF8" alt="Version v1.0.0" /></a>
    <img src="https://img.shields.io/badge/Stack-Agent%20Skills%20%7C%20Python%20%7C%20Markdown-0F172A" alt="Tech Stack" />
    <a href="https://skills.sh/abdulaaly/system-design-primer/system-design-architect"><img src="https://img.shields.io/badge/skills.sh-3%20Skills%20Live-22C55E" alt="skills.sh" /></a>
  </p>
</div>

<p align="center">
  <img src="./assets/hero-showcase.svg" alt="System Design Primer for AI Agents — skills.sh install, deterministic capacity output, 99.58% token savings, and +40.0 pp un-guided design gain" width="900" />
</p>

```text
=== Back-of-the-Envelope Capacity Estimate ===
DAU: 10,000,000 | R:W ratio: 10.0:1 | Write payload: 1,270 B | Read payload: 1,270 B
[Traffic & QPS]   avg 1,273.15 rps | peak (3.0x) 3,819.44 rps
[Storage & Cache] 3-yr total: 13.91 TB (12.65 TiB) | Hot-set cache (20%): 25.40 GB (23.66 GiB)
[SLA (99.99%)]    Allowed downtime -> Year: 52m 33.6s | Month: 4m 19.2s | Day: 8.6s
```

---

## Why This Beats Raw Docs & Un-Equipped LLMs

Dumping [`donnemartin/system-design-primer`](https://github.com/donnemartin/system-design-primer) straight into context burns **~64,694 tokens** every session. Asking a naked LLM to design at scale skips out-of-scope limits, mixes up `TB` vs. `TiB`, and guesses SLA error budgets.

This plugin distills the primer into **progressive-disclosure Agent Skills**, **disadvantage checklists**, and a **zero-dependency deterministic Python calculator**:

| Dimension | Raw `donnemartin/system-design-primer` | Baseline LLM (Un-equipped) | `abdulaaly/system-design-primer` |
| :--- | :--- | :--- | :--- |
| **Context Footprint** | `64,694` est. tokens (`15` files, `5,266` lines) | No structured ref routing | **`269` discovery tokens (`99.58%` saved)**; `2,323` active (`96.41%` saved) |
| **Capacity Math** | Static hand-worked examples | Mental math / `3` ad-hoc scripts (T1) | **`estimate_capacity.py`** (`0` deps, `0.0277 ms` mean in-proc) |
| **Un-guided Design (T4 Mint)** | Reference prose only | `6/10` (`60.0%`, `364` lines) | **`10/10` (`100%`, `+40.0 pp`, `21.7%` shorter at `285` lines)** |
| **Combined A/B (`38` checks)** | N/A | `34/38` (`89.5%`) | **`38/38` (`100%`, `+10.5 pp`; `30.6%`–`49.0%` fewer lines on T1–T2)** |
| **Workflow & Audit Depth** | Monolithic README + solutions | Ad-hoc (`6–12` tool steps) | **3 skills + `agents/system-architect.md`** (`15–26` tool steps trade-off) |

---

## 30-Second Quickstart

Install all 3 skills across **Antigravity, Claude Code, Codex, OpenCode, Gemini CLI, or Cursor** via [`skills.sh`](https://skills.sh/abdulaaly/system-design-primer/system-design-architect):

```bash
npx skills add abdulaaly/system-design-primer
```

Or run the standalone deterministic capacity estimator (Python `>= 3.10`, zero external dependencies):

```bash
python skills/system-design-architect/scripts/estimate_capacity.py --dau 10000000 --reads-per-user 10 --writes-per-user 1 --payload-bytes 1270 --retention-years 3 --availability-nines 99.99
```

---

## Key Features

- 🏗️ **4-Step Architecture Workflow (`system-design-architect`):** Enforces *Scope & Out-of-Scope → Deterministic Capacity Math → High-Level & Component Design → Bottlenecks & Trade-offs* before proposing infrastructure.
- 🧮 **Deterministic Capacity Estimator (`estimate_capacity.py`):** Zero-dependency Python CLI computing average/peak RPS, ingress/egress Mbps, daily/monthly/multi-year SI (`TB`) & IEC (`TiB`) storage, 80/20 cache RAM, and nines SLA budgets (`--json` ready).
- 🔍 **Codebase & RFC Scalability Auditor (`system-design-reviewer`):** Audits live code and schemas for SPOFs, `FLOAT` currency bugs, SQL `BLOB`s, missing indexes, write-behind data loss, unbounded queues without HTTP `503` back pressure, and SQL injection.
- 🎯 **Interactive Mock Interview & OOD Coach (`system-design-coach`):** Runs step-by-step mock interviews (without spoiling solutions) across **8 system design case studies**, **6 OOD problems**, and **concept drills**.
- 🤖 **Read-Only Subagent (`agents/system-architect.md`):** Drop-in specialist subagent for delegating architecture reviews in multi-agent harnesses.
- ⚡ **Ultra-Low Context Footprint:** Splits `5,266` lines of upstream reference material into `9` modular `references/*.md` files loaded only when needed.

---

## Architecture & Skill Routing

```mermaid
flowchart LR
    U["User Prompt / Target Repo"] --> D{"Progressive Discovery (269 est. tokens)"}
    D -->|"Design new system"| A["system-design-architect (4-Step Workflow)"]
    D -->|"Audit code or RFC"| R["system-design-reviewer (SPOF & Anti-Pattern Audit)"]
    D -->|"Practice or Case Study"| C["system-design-coach (8 Case Studies + 6 OOD)"]

    A --> E["estimate_capacity.py (QPS, Storage, SLA)"]
    A --> RA["5 Trade-Off References (CAP, DBs, Cache, Async, Latency)"]
    R --> RR["Scaling Evolution & Disadvantage Checklists"]
    C --> RC["Case Studies, OOD & Concept Drills"]

    E --> OUT["Grounded Architecture, Mermaid Diagram & Trade-Offs"]
    RA --> OUT
    RR --> OUT
    RC --> OUT
```

---

## Real Measured Benchmarks

All repo checks and script timings are reproducible via [`benchmarks/run_benchmarks.py`](./benchmarks/run_benchmarks.py) and [`benchmarks/eval_rubric.py`](./benchmarks/eval_rubric.py).

### 1. Context & Token Efficiency (vs. Raw `donnemartin/system-design-primer` English Corpus)

| Load Tier | Est. Tokens (~4 chars/tok) | Reduction vs. Raw Corpus |
| :--- | ---: | ---: |
| **Always-loaded discovery** (`3` `SKILL.md` frontmatters) | `269` | **99.58% saved** |
| **Typical active run** (`system-design-architect` + `1` ref) | `2,323` | **96.41% saved** |
| **Full distilled plugin** (`3` `SKILL.md` + `9` `references/*.md`) | `15,196` | **76.51% saved** |
| **Raw `system-design-primer` English corpus** (`15` files, `5,266` lines) | `64,694` | Baseline |

### 2. Controlled A/B Outcome Benchmarks (Baseline vs. With Plugin, Gemini Flash)

| Task | Prompt Style | Baseline | With Plugin | Practical Difference |
| :--- | :--- | :---: | :---: | :--- |
| **T1: Pastebin / URL-paste** | Guided (metrics specified) | `10/10` (100%) | `10/10` (100%) | Plugin used 1 `estimate_capacity.py` call (vs. 3 ad-hoc scripts) & `30.6%` fewer lines (`243` vs `350`). |
| **T2: Payments Service Audit** ([fixture](./benchmarks/fixtures/sample_payments_service.py)) | Guided (8 planted flaws) | `10/10` (100%) | `10/10` (100%) | Caught all 8 flaws in **`49.0%` fewer lines** (`123` vs `241`) with exact line citations. |
| **T3: Twitter Timeline & Search** | Guided (fanout & search) | `8/8` (100%) | `8/8` (100%) | Comparable coverage (`280` vs `288` lines). |
| **T4: Mint.com Aggregation** | **Un-guided** (open-ended) | `6/10` (60.0%) | **`10/10` (100%)** | **`+40.0 pp`** — Baseline skipped out-of-scope bounds, `TiB`/`GiB`, SLA downtime budget, and named cache strategy; plugin was also `21.7%` shorter (`285` vs `364` lines). |
| **Overall (`38` checks)** | **Combined** | `34/38` (89.5%) | **`38/38` (100%)** | **`+10.5 pp` overall** |

> **Honest Methodology Caveat:** A/B outcome scores above were measured on Gemini Flash runs scored with [`benchmarks/eval_rubric.py`](./benchmarks/eval_rubric.py); the raw markdown transcript files (`baseline_t{1..4}.md` / `plugin_t{1..4}.md`) are not committed in `benchmarks/`. Using the structured workflow also introduces an execution trade-off of **`15–26` tool steps** vs. **`6–12` tool steps** in the un-equipped baseline.

### 3. Script Speed & Spec Validation (`python benchmarks/run_benchmarks.py`)

- **`estimate_capacity.py`:** `3/3` accuracy cases + negative-input guard passed; **`0.0277 ms`** mean in-process (`0.0281 ms` p95 across 100 runs), **`166.05 ms`** mean CLI subprocess (`--json`, 10 runs).
- **Spec & Links:** `3/3` skills valid, `11/11` relative markdown links valid (`0` issues), `3/3` skills discovered by `npx -y skills add . --list`.

---

## Advanced Examples

<details>
<summary><strong>1. Real <code>--json</code> output from <code>estimate_capacity.py</code></strong></summary>

```bash
python skills/system-design-architect/scripts/estimate_capacity.py --dau 10000000 --reads-per-user 10 --writes-per-user 1 --payload-bytes 1270 --retention-years 3 --availability-nines 99.99 --json
```

```json
{
  "inputs": {
    "dau": 10000000.0,
    "reads_per_user_per_day": 10.0,
    "writes_per_user_per_day": 1.0,
    "write_payload_bytes": 1270.0,
    "read_payload_bytes": 1270.0,
    "retention_years": 3.0,
    "peak_multiplier": 3.0,
    "cache_ratio": 0.2,
    "availability_nines": 99.99
  },
  "traffic": {
    "daily_reads": 100000000.0,
    "daily_writes": 10000000.0,
    "read_write_ratio": "10.0:1",
    "avg_read_rps": 1157.41,
    "avg_write_rps": 115.74,
    "avg_total_rps": 1273.15,
    "peak_read_rps": 3472.22,
    "peak_write_rps": 347.22,
    "peak_total_rps": 3819.44
  },
  "bandwidth": {
    "avg_read_MBps": 1.4699,
    "avg_read_Mbps": 11.7593,
    "avg_write_MBps": 0.147,
    "avg_write_Mbps": 1.1759,
    "peak_read_MBps": 4.4097,
    "peak_write_MBps": 0.441
  },
  "storage": {
    "per_day_bytes": 12700000000.0,
    "per_day_si": "12.70 GB",
    "per_month_30d_si": "381.00 GB",
    "per_year_si": "4.64 TB",
    "retention_total_bytes": 13906500000000.0,
    "retention_total_si": "13.91 TB",
    "retention_total_iec": "12.65 TiB"
  },
  "cache": {
    "estimated_ram_bytes": 25400000000.0,
    "estimated_ram_si": "25.40 GB",
    "estimated_ram_iec": "23.66 GiB"
  },
  "availability_sla": {
    "target_percent": 99.99,
    "downtime_per_year": "52m 33.6s",
    "downtime_per_month": "4m 19.2s",
    "downtime_per_week": "1m 0.5s",
    "downtime_per_day": "8.6s"
  }
}
```

</details>

<details>
<summary><strong>2. Sample <code>system-design-reviewer</code> audit on <code>benchmarks/fixtures/sample_payments_service.py</code></strong></summary>

- **Critical (Reliability / Data Loss / Security):**
  - **SQL Injection (`get_user_transactions`, line 31):** Interpolates `user_id_input` into raw SQL string. *Fix:* Parameterized `?` query. *Trade-off:* Minimal refactor; eliminates injection without ORM overhead.
  - **Write-Behind Data Loss (`PENDING_LEDGER_WRITES`, lines 9 & 37):** Buffers payments in process RAM instead of durable storage. *Fix:* Synchronous DB transaction / durable WAL queue before returning `200`. *Trade-off:* Higher write latency vs. zero crash loss.
  - **Floating-Point Currency (`amount FLOAT`, line 21):** Binary float rounding corrupts financial sums. *Fix:* `DECIMAL(19, 4)` or integer minor units (cents). *Trade-off:* Slightly stricter serialization/migration.
- **High (Scaling Bottlenecks):**
  - **Stateful Local Sessions (`LOCAL_SESSIONS`, line 7):** Blocks horizontal autoscaling behind a load balancer. *Fix:* Externalize sessions to Redis/Memcached. *Trade-off:* Adds network hop + cache SPOF mitigation need.
  - **Synchronous Email HTTP Call (`requests.post`, line 40):** 30s timeout blocks request workers inline. *Fix:* Offload to durable async task queue. *Trade-off:* Eventual email delivery + idempotency key required.
  - **Unbounded In-Memory Queue (`WEBHOOK_JOBS`, lines 45 & 49):** No max capacity or HTTP `503` back pressure risks OOM. *Fix:* Bounded broker queue + `503` with exponential backoff.
- **Medium (Storage & Query Efficiency):**
  - **SQL `BLOB` Storage (`receipt_image BLOB`, line 22):** Bloats DB pages and backups. *Fix:* Store binaries in S3/Object Store and keep URI in SQL. *Trade-off:* Cross-store orphan cleanup needed.
  - **Missing Composite Index (`transactions`, lines 20–23):** `WHERE user_id = ? ORDER BY created_at DESC` triggers full scans. *Fix:* Add index on `(user_id, created_at DESC)`. *Trade-off:* Slightly slower writes and extra index disk footprint.
- **Next Iterative Milestone:** Parameterize queries, make ledger writes durable, externalize `LOCAL_SESSIONS` to Redis, then load-test before sharding.

</details>

<details>
<summary><strong>3. Sample <code>system-design-coach</code> mock interview flow (Twitter Timeline &amp; Search)</strong></summary>

1. **Prompt (No Solution Spoiled):** *"Design Twitter's home timeline and tweet search for 100M+ DAU. Start with Step 1: clarify scope, out-of-scope, read/write assumptions, and run capacity math."*
2. **Step 1 Gate:** Coach verifies your read:write ratio, tweet payload size, and peak RPS via `estimate_capacity.py` before unlocking architecture.
3. **Step 2–3 Trade-Off Probes:**
   - *"Why split tweet persistence (sharded SQL) from timeline delivery (Redis)?"*
   - *"Fanout-on-write works for normal users—what breaks when a celebrity with 10M followers tweets, and how does hybrid fanout + `mget` hydration solve it?"*
   - *"How does inverted-index scatter-gather search stay low-latency in RAM?"*
4. **End-of-Session Debrief:** Scores coverage against `skills/system-design-coach/references/system-design-case-studies.md`, highlighting missed bottlenecks (e.g., 30-day active-user cache cap, async notification queues) and exact capacity numbers.

</details>

---

## Public Roadmap

Contributions are welcome! Check [CONTRIBUTING.md](./CONTRIBUTING.md) and grab an open item:

- [ ] Add live `demo.gif` / screencast recording showing interactive agent sessions in Claude Code & Antigravity
- [ ] Add an API Rate Limiter & Token Bucket calculator module (`--rps`, `--burst`, Redis key memory)
- [ ] Add new solved case studies from the primer backlog (Dropbox, WhatsApp, Uber, Snowflake ID generator, Stock Exchange)
- [ ] Add `tiktoken` optional exact tokenizer support in `benchmarks/run_benchmarks.py`
- [ ] Add automated multi-model A/B eval runner (`eval_rubric.py` harness) and commit anonymized sample transcripts

## Community & Governance

- [Contributing Guide](./CONTRIBUTING.md) — Local setup, Good First Issues, and PR checklist
- [Security Policy](./SECURITY.md) — Vulnerability disclosure and scope
- [Code of Conduct](./CODE_OF_CONDUCT.md) — Community standards

## License

Derived from [`donnemartin/system-design-primer`](https://github.com/donnemartin/system-design-primer) under **Creative Commons Attribution 4.0 International (CC BY 4.0)** — see [LICENSE](./LICENSE).
