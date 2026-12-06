# Changelog

All notable changes to **System Design Primer for AI Agents** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- **Packaging & Metadata:** `pyproject.toml` with Python `>=3.10` packaging metadata, repository links, and CC-BY-4.0 license classification.
- **Visual Showcase & Viral README:** `assets/hero-showcase.svg` above-the-fold banner, A/B benchmark comparison matrix, Mermaid architecture diagram, collapsible advanced examples, and public roadmap checklist.
- **Community & Security Health:** `SECURITY.md`, `CODE_OF_CONDUCT.md`, canonical `LICENSE` (CC BY 4.0 legal text for GitHub SPDX detection), and updated `CONTRIBUTING.md`.
- **GitHub Automation & Templates:**
  - `.github/workflows/release.yml` to automatically create GitHub Releases with generated release notes on `v*` tag pushes.
  - `.github/dependabot.yml` for weekly GitHub Actions dependency updates.
  - `.github/FUNDING.yml` template for sponsor links.
  - `.github/ISSUE_TEMPLATE/config.yml` and Markdown issue templates (`bug_report.md`, `feature_request.md`) plus uppercase `.github/PULL_REQUEST_TEMPLATE.md`.

### Changed
- **CI Workflow (`.github/workflows/ci.yml`):** Expanded to test Python `3.11` and `3.12` on `ubuntu-latest`, validate `benchmarks/eval_rubric.py --help`, smoke-test `estimate_capacity.py --json`, and verify `npx -y skills add . --list` compatibility.
- **CLI & Benchmark Polish:** Enhanced `estimate_capacity.py --help` description and epilog, added concise human-readable default summary output to `benchmarks/run_benchmarks.py` (preserving `--json`), documented all 4 evaluation tasks (`t1..t4`) in `benchmarks/eval_rubric.py`, and aligned `plugin.json` metadata.
- **Git Ignore Rules (`.gitignore`):** Expanded exclusions for `build/`, `dist/`, `*.egg-info/`, `.env*`, secret/key patterns, and OS/editor junk.

### Removed
- Duplicate YAML issue templates (`.github/ISSUE_TEMPLATE/bug_report.yml`, `.github/ISSUE_TEMPLATE/feature_request.yml`), lowercase `.github/pull_request_template.md`, and `LICENSE.txt` (superseded by canonical `LICENSE`).

## [1.0.0] - 2026-12-06

### Added
- **Plugin Manifest & Subagent:** `plugin.json` (`v1.0.0`) and read-only `agents/system-architect.md` specialist subagent.
- **Progressive-Disclosure Skills (`269` discovery tokens vs. `64,694` in raw corpus):**
  - `system-design-architect`: 4-step architecture workflow with 5 modular reference files (`fundamentals-and-tradeoffs.md`, `databases-and-storage.md`, `caching-async-communication.md`, `infrastructure-building-blocks.md`, `latency-and-powers-of-two.md`).
  - `system-design-reviewer`: Codebase/RFC audit skill with `scaling-evolution-and-audit-checklists.md`.
  - `system-design-coach`: Interactive mock interview and OOD coach with 3 reference modules (`system-design-case-studies.md`, `ood-problems.md`, `concept-drills.md`).
- **Capacity Estimator CLI:** Zero-dependency `skills/system-design-architect/scripts/estimate_capacity.py` calculating avg/peak RPS, ingress/egress bandwidth, SI/IEC storage, 80/20 cache RAM, and SLA downtime budgets (`--json` supported).
- **Benchmarks & Evaluation Rubric:** `benchmarks/run_benchmarks.py`, `benchmarks/eval_rubric.py`, and `benchmarks/fixtures/sample_payments_service.py`.
