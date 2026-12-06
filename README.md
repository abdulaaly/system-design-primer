# System Design Primer — AI Agent Skills & Plugin

An AI-agent-ready conversion of [`donnemartin/system-design-primer`](https://github.com/donnemartin/system-design-primer) (CC BY 4.0) packaged for **`skills.sh` (`npx skills`)**, **Antigravity**, **Claude Code**, **Codex**, **OpenCode**, **Gemini CLI**, and **Cursor**.

Instead of dumping 64K+ tokens of raw textbook markdown into an agent's context window, this repository structures the primer into **3 progressive-disclosure skills**, a **read-only architect subagent**, **9 targeted reference modules**, and a **deterministic capacity estimation CLI**.

---

## Install

### Via `skills.sh` CLI (all supported coding agents)
```bash
npx skills add abdulaaly/system-design-primer
```

Install a single skill for a specific harness:
```bash
npx skills add abdulaaly/system-design-primer --skill system-design-architect
```

### As an Antigravity Plugin
Clone or junction into `~/.gemini/config/plugins/system-design-primer/`.

---

## What's Included

### Skills (`skills/`)
1. **`system-design-architect`** — 4-step system design workflow (*Scope & Constraints → Capacity Math → High-Level & Component Design → Bottlenecks & Scaling*) with `scripts/estimate_capacity.py` and 5 focused trade-off references.
2. **`system-design-reviewer`** — Audits codebases, schemas, APIs, and RFCs against single points of failure, caching hazards, replication lag, async/back-pressure gaps, and the 6-stage iterative scaling progression.
3. **`system-design-coach`** — Runs interactive mock interviews (without spoiling solutions), walkthroughs of all 8 System Design case studies + 6 OOD problems, and 1-question-at-a-time concept drills.

### Subagent (`agents/`)
- **`system-architect`** — Read-only architecture specialist for delegated design & scalability reviews.

### Helper Tooling
- **`skills/system-design-architect/scripts/estimate_capacity.py`** — Deterministic CLI (`--dau`, `--reads-per-user`, `--writes-per-user`, `--payload-bytes`, `--retention-years`, `--peak-multiplier`, `--cache-ratio`, `--availability-nines`, `--json`).
- **`benchmarks/run_benchmarks.py`** — Reproducible benchmark suite verifying spec compliance, link integrity, estimator accuracy/latency, and token efficiency.

---

## Measured Benchmarks

All figures below were measured directly by [`benchmarks/run_benchmarks.py`](./benchmarks/run_benchmarks.py) against the 15 English source files of `donnemartin/system-design-primer` (`5,266` lines, `258,924` bytes, `~64,694` estimated tokens at ~4 chars/token).

### 1. Context & Token Efficiency (Progressive Disclosure)

| Load Tier | Est. Tokens | Reduction vs. Raw Corpus |
| :--- | ---: | ---: |
| **Always-loaded discovery** (3 `SKILL.md` frontmatters) | `269` | **99.58% saved** |
| **Typical active run** (`system-design-architect` + 1 reference) | `~2,323` | **96.41% saved** |
| **Full distilled plugin** (all 3 skills + all 9 references) | `15,196` | **76.51% saved** |
| **Raw `donnemartin/system-design-primer` English corpus** | `64,694` | Baseline |

### 2. Deterministic Capacity Estimator (`estimate_capacity.py`)

| Benchmark | Measured Result |
| :--- | :--- |
| **Accuracy & edge-case checks** (Pastebin, Mint write-heavy, 0-write read-only, negative-input guard) | **3/3 passed**, error guard passed (`0` failures) |
| **In-process latency** (100 runs) | **0.0234 ms** mean, **0.0351 ms** p95 |
| **CLI subprocess latency** (`--json`, 10 runs) | **165.84 ms** mean (`149.03 ms` min – `180.18 ms` max) |

### 3. Specification & Portability Verification

| Check | Measured Result |
| :--- | :--- |
| **`plugin.json` & `SKILL.md` frontmatter validation** | **3/3 skills PASS**, `0` unknown manifest fields |
| **Internal relative link integrity** | **11/11 links valid**, `0` broken paths |
| **`npx -y skills add . --list` (`skills` v1.10.1)** | **3/3 skills discovered** (`system-design-architect`, `system-design-coach`, `system-design-reviewer`) |

Reproduce static & script benchmarks anytime:
```bash
python benchmarks/run_benchmarks.py
# Optional comparison against a local clone of donnemartin/system-design-primer:
python benchmarks/run_benchmarks.py --raw-repo /path/to/system-design-primer
```

### 4. Controlled A/B Outcome Benchmarks (Baseline vs. With Plugin)

To test whether the plugin actually changes system-design quality in practice (beyond token savings), we ran **4 controlled A/B tasks (38 objective rubric checks)** on the same **Gemini Flash** subagent runtime:
- **Baseline (`baseline-control`):** Same model and tools, no access to this plugin.
- **With Plugin (`plugin-treatment`):** Same model and tools, instructed to follow `SKILL.md`, `references/`, and `estimate_capacity.py`.

| Task | Prompt Style | Baseline | With Plugin | Delta & Practical Difference |
| :--- | :--- | :---: | :---: | :--- |
| **T1: Pastebin / URL-paste** | **Guided** (all metrics explicitly requested) | `10/10` (100%) | `10/10` (100%) | `0.0 pp` — Baseline used 3 ad-hoc shell runs; plugin used 1 `estimate_capacity.py` call & 30.6% fewer lines (`243` vs `350`). |
| **T2: Payments Service Audit** ([fixture](./benchmarks/fixtures/sample_payments_service.py)) | **Guided** (8 planted flaws + severity + scaling) | `10/10` (100%) | `10/10` (100%) | `0.0 pp` — Plugin caught all 8 flaws in **49.0% fewer lines** (`123` vs `241`) with exact file/line citations. |
| **T3: Twitter Timeline & Search** | **Guided** (celebrity fanout, hydration, search) | `8/8` (100%) | `8/8` (100%) | `0.0 pp` — Both covered hybrid celebrity fanout, Redis `mget` hydration, and scatter-gather search (`280` vs `288` lines). |
| **T4: Mint.com Aggregation** | **Un-guided** (realistic open-ended prompt) | `6/10` (60.0%) | `10/10` (100%) | **+40.0 pp** — Baseline omitted out-of-scope boundaries, IEC units (`TiB`/`GiB`), exact SLA downtime budget, and named cache update strategy; plugin was also **21.7% shorter** (`285` vs `364` lines). |
| **Overall (38 checks)** | **Combined** | **`34/38` (89.5%)** | **`38/38` (100%)** | **+10.5 pp overall** |

#### Honest Takeaways & Trade-Offs
- **Biggest real-world win is on normal, un-guided prompts (T4):** When users don't spoon-feed a checklist, the plugin enforces `Scope/Out-of-Scope → Deterministic Capacity Math → CAP & Cache Strategy → SLA Budget → Trade-offs` (+40.0 pp on T4) while keeping outputs tighter.
- **No magic on already-guided prompts (T1–T3):** A strong base model already hits 100% when every requirement is explicitly named in the prompt.
- **Latency / step-count cost:** Reading `SKILL.md` + `references/*.md` + running `estimate_capacity.py` took `15–26` agent steps per task vs. `6–12` steps in baseline.

Score your own A/B outputs using the deterministic rubric:
```bash
python benchmarks/eval_rubric.py /path/to/ab_results
```

---

## License & Attribution

Licensed under **CC BY 4.0** ([LICENSE.txt](./LICENSE.txt)), derived from [`donnemartin/system-design-primer`](https://github.com/donnemartin/system-design-primer).
