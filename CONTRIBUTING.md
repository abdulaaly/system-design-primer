# Contributing to System Design Primer (AI Agent Skills & Plugin)

Thank you for contributing! This project transforms [`donnemartin/system-design-primer`](https://github.com/donnemartin/system-design-primer) into modular, zero-bloat AI agent skills, deterministic sizing scripts, and architecture audit checklists.

## What Makes a Great Contribution

- **Keep skills concise (`SKILL.md` under ~100 lines):** Put heavy reference material into `references/*.md` to preserve progressive-disclosure token efficiency.
- **Keep math deterministic:** Add new calculators or extend `skills/system-design-architect/scripts/estimate_capacity.py` with unit checks in `benchmarks/run_benchmarks.py`.
- **Cite trade-offs:** Every architectural pattern or fix should include both **benefits** and **disadvantages / failure modes**.
- **Never commit secrets or machine-specific paths.**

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
3. Verify `skills.sh` discovery:
   ```bash
   npx -y skills add . --list
   ```

## Pull Request Checklist

- [ ] `python benchmarks/run_benchmarks.py` exits `0` with `0` link/spec issues.
- [ ] New or modified `SKILL.md` files use valid lowercase hyphenated `name` and third-person `description` frontmatter.
- [ ] All relative `./references/...` and `./scripts/...` links resolve cleanly.
- [ ] Content complies with **CC BY 4.0** attribution.
