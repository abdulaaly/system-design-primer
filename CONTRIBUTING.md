# Contributing to System Design Primer for AI Agents

Thank you for contributing! This project transforms [`donnemartin/system-design-primer`](https://github.com/donnemartin/system-design-primer) into modular, zero-bloat AI agent skills, deterministic sizing scripts, and architecture audit checklists.

By participating in this project, you agree to abide by our [Code of Conduct](./CODE_OF_CONDUCT.md).

## What Makes a Great Contribution

- **Keep skills concise (`SKILL.md` under ~100 lines):** Put heavy reference material into `references/*.md` to preserve progressive-disclosure token efficiency.
- **Keep math deterministic:** Add new calculators or extend `skills/system-design-architect/scripts/estimate_capacity.py` with unit checks in `benchmarks/run_benchmarks.py`.
- **Cite trade-offs:** Every architectural pattern or fix should include both **benefits** and **disadvantages / failure modes**.
- **Never commit secrets or machine-specific paths.**

## Good First Issues

Looking for a high-impact place to start? Pick one of these scoped starter tasks:

1. **New Calculator Flags or Modules:** Add a deterministic estimator flag (e.g., replication factor overhead, CDN egress cost, or token-bucket rate limiter memory) in `skills/system-design-architect/scripts/estimate_capacity.py` with tests in `benchmarks/run_benchmarks.py`.
2. **Case-Study Expansion:** Distill an additional classic design (such as Dropbox, WhatsApp, Uber, or a distributed ID generator) into `skills/system-design-coach/references/system-design-case-studies.md`, keeping formatting crisp and interview-ready.
3. **Audit Fixture & Rubric Pairs:** Add a small intentional anti-pattern fixture in `benchmarks/fixtures/` and matching deterministic checks in `benchmarks/eval_rubric.py`.
4. **Tokenizer Accuracy:** Add an optional `tiktoken` fallback mode to `benchmarks/run_benchmarks.py` (while keeping zero mandatory third-party dependencies).
5. **Docs & Visuals:** Record a crisp terminal/IDE screencast (`assets/demo.gif`) or improve examples in `README.md`.

## Local Setup & Verification

1. Fork and clone the repository:
   ```bash
   git clone https://github.com/abdulaaly/system-design-primer.git
   cd system-design-primer
   ```
2. Run the full verification & benchmark suite before opening a PR:
   ```bash
   python benchmarks/run_benchmarks.py
   ```
3. Smoke-test the standalone capacity CLI and rubric scorer:
   ```bash
   python skills/system-design-architect/scripts/estimate_capacity.py --dau 10000000 --json
   python benchmarks/eval_rubric.py --help
   ```
4. Verify `skills.sh` discovery:
   ```bash
   npx -y skills add . --list
   ```

## Pull Request Checklist

- [ ] `python benchmarks/run_benchmarks.py` exits `0` with `0` link/spec issues.
- [ ] `npx -y skills add . --list` discovers all skills cleanly.
- [ ] New or modified `SKILL.md` files use valid lowercase hyphenated `name` and third-person `description` frontmatter.
- [ ] All relative `./references/...` and `./scripts/...` links resolve cleanly.
- [ ] Content complies with **CC BY 4.0** attribution — see [LICENSE](./LICENSE).
