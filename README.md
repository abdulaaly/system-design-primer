<div align="center">
  <img src="./assets/logo.svg" alt="System Design Primer for AI Agents logo" width="84" height="84" />
  <h1>System Design Primer for AI Agents</h1>
  <p><strong>Turn coding agents into battle-tested distributed systems architects.</strong></p>

  <p>
    <a href="./LICENSE.txt"><img src="https://img.shields.io/badge/License-CC%20BY%204.0-blue.svg" alt="License: CC BY 4.0" /></a>
    <a href="https://github.com/abdulaaly/system-design-primer/stargazers"><img src="https://img.shields.io/github/stars/abdulaaly/system-design-primer?style=flat" alt="GitHub Stars" /></a>
    <a href="https://github.com/abdulaaly/system-design-primer/actions/workflows/ci.yml"><img src="https://github.com/abdulaaly/system-design-primer/actions/workflows/ci.yml/badge.svg" alt="CI Status" /></a>
    <img src="https://img.shields.io/badge/Stack-Agent%20Skills%20%7C%20Python%20%7C%20Markdown-0F172A" alt="Tech Stack" />
    <a href="https://skills.sh/abdulaaly/system-design-primer/system-design-architect"><img src="https://img.shields.io/badge/skills.sh-3%20Skills%20Live-22C55E" alt="skills.sh" /></a>
  </p>
</div>

<!--
  📸 DEMO VISUAL PLACEHOLDER (ABOVE THE FOLD)
  Record a crisp 5-second, 1280x720 GIF or PNG side-by-side and place it right here:
  - Frame 0–2s: User types `/system-design-architect Design a 10M-DAU rate limiter & analytics service`
  - Frame 2–4s: Agent invokes `estimate_capacity.py` (showing exact QPS, 5-yr TB/TiB storage, 99.99% SLA budget)
  - Frame 4–5s: Clean Mermaid architecture diagram + CAP/caching trade-offs table rendered in chat.
  Save as `assets/demo.gif` and replace this comment with:
  <p align="center"><img src="./assets/demo.gif" alt="5-second demo of system-design-architect in action" width="820" /></p>
-->

---

## The Why: Pain vs. Solution

| Pain Without This Plugin | Solution With `system-design-primer` |
| :--- | :--- |
| Dumping the raw [`donnemartin/system-design-primer`](https://github.com/donnemartin/system-design-primer) repo costs **~64,694 tokens** and floods every turn. | **Progressive disclosure** loads only **`269` tokens** at startup (**99.58% saved**) and pulls focused references on demand. |
| LLMs guess mental capacity math, confuse `TB` vs. `TiB`, and skip SLA error budgets unless micromanaged. | Built-in [`estimate_capacity.py`](./skills/system-design-architect/scripts/estimate_capacity.py) computes exact QPS, bandwidth, SI/IEC storage, RAM, and SLA downtime in **`0.024 ms`**. |
| On un-guided prompts, baseline agents routinely omit out-of-scope limits, cache strategies, and component disadvantages (`60%` rubric score). | Guided workflows hit **`100%` (`+40.0 pp` on un-guided design)** while writing **21.7%–49.0% more concise** outputs. |

---

## 30-Second Quickstart

Install all 3 skills into Antigravity, Claude Code, Codex, OpenCode, Gemini CLI, or Cursor via [`skills.sh`](https://skills.sh/abdulaaly/system-design-primer/system-design-architect):

```bash
npx skills add abdulaaly/system-design-primer
```

Or run the deterministic capacity estimator standalone (zero external dependencies):

```bash
python skills/system-design-architect/scripts/estimate_capacity.py --dau 10000000 --reads-per-user 10 --writes-per-user 1 --payload-bytes 1270 --retention-years 3 --availability-nines 99.99
```

---

## Key Features

- 🏗️ **4-Step Architecture Workflow (`system-design-architect`):** Enforces *Scope & Out-of-Scope → Deterministic Capacity Math → High-Level & Component Design → Bottlenecks & Trade-offs* before proposing infra.
- 🧮 **Deterministic Capacity Estimator (`estimate_capacity.py`):** Zero-dependency Python CLI computing average/peak RPS, ingress/egress Mbps, daily/monthly/multi-year SI & IEC storage, 80/20 cache RAM, and nines SLA budgets (`--json` supported).
- 🔍 **Codebase & RFC Scalability Auditor (`system-design-reviewer`):** Audits live code and schemas for SPOFs, `FLOAT` currency bugs, SQL `BLOB`s, missing indexes, write-behind data loss, unbounded queues without HTTP `503` back pressure, and SQL injection.
- 🎯 **Interactive Mock Interview & OOD Coach (`system-design-coach`):** Runs step-by-step mock interviews (without spoiling solutions) across all **8 system design case studies**, **6 OOD problems**, and **23 concept drill groups**.
- 🤖 **Read-Only Subagent (`agents/system-architect.md`):** Drop-in specialist subagent for delegating architecture reviews in multi-agent harnesses.
- ⚡ **Ultra-Low Context Footprint:** Splits 5,266 lines of textbook prose into 9 modular `references/*.md` files loaded only when needed.

---

## How It Works

```mermaid
flowchart LR
    U["User Prompt / Repo"] --> D{"Progressive Discovery\n(269 est. tokens)"}
    D -->|"Design new system"| A["system-design-architect\n(4-Step Workflow)"]
    D -->|"Audit code / RFC"| R["system-design-reviewer\n(SPOF & Anti-Pattern Audit)"]
    D -->|"Practice / Case Study"| C["system-design-coach\n(8 Case Studies + 6 OOD)"]

    A --> E["estimate_capacity.py\n(Exact QPS, Storage, SLA)"]
    A --> RA["5 Trade-Off References\n(CAP, DBs, Cache, Async, Latency)"]
    R --> RR["6-Stage AWS Scaling &\nDisadvantage Checklists"]
    C --> RC["Case Studies, OOD &\nConcept Drills"]

    E --> OUT["Grounded Architecture,\nMermaid Diagram & Trade-Offs"]
    RA --> OUT
    RR --> OUT
    RC --> OUT
```

---

## Real Measured Benchmarks

All benchmarks are reproducible via [`benchmarks/run_benchmarks.py`](./benchmarks/run_benchmarks.py) and [`benchmarks/eval_rubric.py`](./benchmarks/eval_rubric.py).

### 1. Context & Token Efficiency (vs. Raw `donnemartin/system-design-primer` English Corpus)

| Load Tier | Est. Tokens (~4 chars/tok) | Reduction vs. Raw Corpus |
| :--- | ---: | ---: |
| **Always-loaded discovery** (3 `SKILL.md` frontmatters) | `269` | **99.58% saved** |
| **Typical active run** (`system-design-architect` + 1 ref) | `2,323` | **96.41% saved** |
| **Full distilled plugin** (3 `SKILL.md` + 9 `references/*.md`) | `15,196` | **76.51% saved** |
| **Raw `system-design-primer` English corpus** (`15` files, `5,266` lines) | `64,694` | Baseline |

### 2. Controlled A/B Outcome Benchmarks (Baseline vs. With Plugin, Gemini Flash)

| Task | Prompt Style | Baseline | With Plugin | Practical Difference |
| :--- | :--- | :---: | :---: | :--- |
| **T1: Pastebin / URL-paste** | Guided (metrics specified) | `10/10` (100%) | `10/10` (100%) | Plugin used 1 `estimate_capacity.py` call (vs. 3 ad-hoc scripts) & `30.6%` fewer lines (`243` vs `350`). |
| **T2: Payments Service Audit** ([fixture](./benchmarks/fixtures/sample_payments_service.py)) | Guided (8 planted flaws) | `10/10` (100%) | `10/10` (100%) | Caught all 8 flaws in **`49.0%` fewer lines** (`123` vs `241`) with exact line citations. |
| **T3: Twitter Timeline & Search** | Guided (fanout & search) | `8/8` (100%) | `8/8` (100%) | Comparable coverage (`280` vs `288` lines). |
| **T4: Mint.com Aggregation** | **Un-guided** (open-ended) | `6/10` (60.0%) | **`10/10` (100%)** | **`+40.0 pp`** — Baseline skipped out-of-scope bounds, `TiB`/`GiB`, SLA downtime budget, and named cache strategy; plugin was also `21.7%` shorter (`285` vs `364` lines). |
| **Overall (`38` checks)** | **Combined** | `34/38` (89.5%) | **`38/38` (100%)** | **`+10.5 pp` overall** *(trade-off: `15–26` tool steps vs. `6–12` in baseline)* |

### 3. Script Speed & Spec Validation
- **`estimate_capacity.py`:** `3/3` accuracy cases + negative-input guard passed; **`0.0242 ms`** mean in-process (`0.0359 ms` p95), **`168.91 ms`** mean CLI subprocess (`--json`).
- **Spec & Links:** `3/3` skills valid, `11/11` relative markdown links valid (`0` broken paths), `3/3` skills discovered by `npx -y skills add . --list` (`skills` v1.10.1).

---

## Roadmap & Contributing

Contributions are welcome! Check [CONTRIBUTING.md](./CONTRIBUTING.md) and grab an open item:

- [ ] Add live `demo.gif` above the fold showing `estimate_capacity.py` + Mermaid output
- [ ] Add an API Rate Limiter & Token Bucket calculator module (`--rps`, `--burst`, Redis key memory)
- [ ] Add new solved case studies from the primer backlog (Dropbox, WhatsApp, Uber, Snowflake ID generator, Stock Exchange)
- [ ] Add `tiktoken` optional exact tokenizer support in `benchmarks/run_benchmarks.py`
- [ ] Add automated multi-model A/B eval runner (`eval_rubric.py` harness) for CI comparisons

## License

Derived from [`donnemartin/system-design-primer`](https://github.com/donnemartin/system-design-primer) under **CC BY 4.0** — see [LICENSE.txt](./LICENSE.txt).
