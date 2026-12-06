#!/usr/bin/env python3
"""Reproducible benchmark suite for the system-design-primer plugin.

Measures:
1. Context & token footprint (always-loaded frontmatter vs. on-demand references
   vs. raw donnemartin/system-design-primer markdown corpus if provided).
2. Deterministic accuracy & latency of scripts/estimate_capacity.py against
   case-study math and SLA nines.
3. Spec & link integrity across plugin.json, SKILL.md frontmatters, and relative links.
"""

from __future__ import annotations

import argparse
import json
import math
import pathlib
import re
import statistics
import subprocess
import sys
import time
from typing import Any

PLUGIN_ROOT = pathlib.Path(__file__).resolve().parents[1]
ESTIMATOR_PATH = PLUGIN_ROOT / "skills" / "system-design-architect" / "scripts" / "estimate_capacity.py"

sys.path.insert(0, str(ESTIMATOR_PATH.parent))
import estimate_capacity as ec  # noqa: E402


def approx_tokens(text: str) -> int:
    """Estimate LLM token count (~4 chars/token, standard heuristic when tiktoken absent)."""
    return max(1, math.ceil(len(text) / 4)) if text else 0


def parse_frontmatter(md_text: str) -> tuple[dict[str, str], str]:
    """Extract raw YAML frontmatter block and body from a Markdown file."""
    m = re.match(r"^---\s*\r?\n(.*?)\r?\n---\s*(?:\r?\n|$)(.*)$", md_text, re.DOTALL)
    if not m:
        return {}, md_text
    raw_yaml, body = m.group(1), m.group(2)
    meta: dict[str, str] = {}
    lines = raw_yaml.splitlines()
    i = 0
    while i < len(lines):
        km = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", lines[i])
        if not km:
            i += 1
            continue
        k, v = km.group(1).strip(), km.group(2).strip()
        if v in (">-", ">", "|", "|-"):
            parts: list[str] = []
            i += 1
            while i < len(lines) and (lines[i].startswith(("  ", "\t")) or not lines[i].strip()):
                parts.append(lines[i].strip())
                i += 1
            meta[k] = " ".join(p for p in parts if p)
            continue
        meta[k] = v.strip("\"'")
        i += 1
    return meta, body


def bench_context_efficiency(raw_repo: pathlib.Path | None) -> dict[str, Any]:
    """Measure byte/token footprint across progressive disclosure tiers."""
    skills_dir = PLUGIN_ROOT / "skills"
    skill_files = sorted(skills_dir.glob("*/SKILL.md"))

    discovery_chars = 0
    per_skill: list[dict[str, Any]] = []

    for sf in skill_files:
        text = sf.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(text)
        fm_chars = len(meta.get("name", "")) + len(meta.get("description", ""))
        discovery_chars += fm_chars

        refs = sorted((sf.parent / "references").glob("*.md"))
        ref_stats = []
        for rf in refs:
            rtext = rf.read_text(encoding="utf-8")
            ref_stats.append({
                "file": rf.name,
                "lines": len(rtext.splitlines()),
                "bytes": len(rtext.encode("utf-8")),
                "est_tokens": approx_tokens(rtext),
            })

        per_skill.append({
            "skill": sf.parent.name,
            "skill_md_lines": len(text.splitlines()),
            "skill_md_bytes": len(text.encode("utf-8")),
            "skill_md_est_tokens": approx_tokens(text),
            "frontmatter_est_tokens": approx_tokens(meta.get("name", "") + " " + meta.get("description", "")),
            "references_count": len(ref_stats),
            "references_total_est_tokens": sum(r["est_tokens"] for r in ref_stats),
            "references": ref_stats,
        })

    result: dict[str, Any] = {
        "always_loaded_discovery_est_tokens": math.ceil(discovery_chars / 4),
        "skills": per_skill,
        "plugin_total_markdown_est_tokens": sum(
            s["skill_md_est_tokens"] + s["references_total_est_tokens"] for s in per_skill
        ),
    }

    if raw_repo and raw_repo.exists():
        raw_files = [raw_repo / "README.md"]
        raw_files.extend(sorted((raw_repo / "solutions" / "system_design").glob("*/README.md")))
        raw_files.extend(sorted((raw_repo / "solutions" / "object_oriented_design").glob("*/*.py")))
        raw_chars = 0
        raw_bytes = 0
        raw_lines = 0
        counted = 0
        for rf in raw_files:
            if rf.is_file() and rf.name != "__init__.py":
                txt = rf.read_text(encoding="utf-8", errors="replace")
                raw_chars += len(txt)
                raw_bytes += len(txt.encode("utf-8"))
                raw_lines += len(txt.splitlines())
                counted += 1
        raw_tokens = approx_tokens("x" * raw_chars)
        architect_one_ref = next(s for s in per_skill if s["skill"] == "system-design-architect")
        typical_active_tokens = (
            architect_one_ref["skill_md_est_tokens"]
            + (architect_one_ref["references"][0]["est_tokens"] if architect_one_ref["references"] else 0)
        )
        result["raw_repo_english_corpus"] = {
            "files_counted": counted,
            "lines": raw_lines,
            "bytes": raw_bytes,
            "est_tokens": raw_tokens,
        }
        result["reduction_metrics"] = {
            "discovery_vs_raw_percent_saved": round(100.0 * (1 - result["always_loaded_discovery_est_tokens"] / raw_tokens), 2),
            "typical_skill_plus_1_ref_vs_raw_percent_saved": round(100.0 * (1 - typical_active_tokens / raw_tokens), 2),
            "full_distilled_plugin_vs_raw_percent_saved": round(100.0 * (1 - result["plugin_total_markdown_est_tokens"] / raw_tokens), 2),
        }

    return result


def bench_estimator_accuracy_and_latency() -> dict[str, Any]:
    """Verify estimate_capacity.py math and measure in-process & subprocess latency."""
    test_cases = [
        {
            "name": "Pastebin (10M DAU, 10R/1W, 1270B, 3y)",
            "kwargs": dict(dau=10_000_000, reads_per_user=10, writes_per_user=1, payload_bytes=1270, retention_years=3, availability_nines=99.99),
            "checks": {
                "daily_reads": 100_000_000,
                "daily_writes": 10_000_000,
                "per_day_bytes": 12_700_000_000,
                "read_write_ratio": "10.0:1",
            },
        },
        {
            "name": "Mint.com write-heavy (10M DAU, 1.67R/16.67W, 50B, 3y)",
            "kwargs": dict(dau=10_000_000, reads_per_user=1.6666667, writes_per_user=16.666667, payload_bytes=50, retention_years=3, availability_nines=99.9),
            "checks": {
                "read_write_ratio": "0.1:1",
            },
        },
        {
            "name": "Read-only search edge case (0 writes)",
            "kwargs": dict(dau=1_000_000, reads_per_user=5, writes_per_user=0, payload_bytes=512, retention_years=3, availability_nines=99.99),
            "checks": {
                "daily_reads": 5_000_000,
                "daily_writes": 0,
                "per_day_bytes": 0,
                "read_write_ratio": "read-only",
            },
        },
    ]

    passed = 0
    failures: list[str] = []
    for tc in test_cases:
        out = ec.estimate_capacity(**tc["kwargs"])
        ok = True
        for k, expected in tc["checks"].items():
            actual = out["traffic"].get(k, out["storage"].get(k))
            if actual != expected:
                ok = False
                failures.append(f"{tc['name']} field {k}: expected {expected}, got {actual}")
        if ok:
            passed += 1

    # SLA 99.9% and 99.99% validation
    sla_999 = ec.estimate_capacity(dau=1000, reads_per_user=1, writes_per_user=1, payload_bytes=100, availability_nines=99.9)["availability_sla"]
    sla_9999 = ec.estimate_capacity(dau=1000, reads_per_user=1, writes_per_user=1, payload_bytes=100, availability_nines=99.99)["availability_sla"]

    # Negative input error handling check
    error_handled = False
    try:
        ec.estimate_capacity(dau=-1, reads_per_user=1, writes_per_user=1, payload_bytes=100)
    except ValueError:
        error_handled = True

    # In-process latency (100 iterations)
    in_proc_ms: list[float] = []
    for _ in range(100):
        t0 = time.perf_counter()
        ec.estimate_capacity(dau=10_000_000, reads_per_user=10, writes_per_user=1, payload_bytes=1270)
        in_proc_ms.append((time.perf_counter() - t0) * 1000)

    # Subprocess CLI latency (10 invocations)
    cli_ms: list[float] = []
    for _ in range(10):
        t0 = time.perf_counter()
        proc = subprocess.run(
            [sys.executable, str(ESTIMATOR_PATH), "--dau", "10000000", "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        json.loads(proc.stdout)
        cli_ms.append((time.perf_counter() - t0) * 1000)

    return {
        "accuracy_cases_passed": passed,
        "accuracy_cases_total": len(test_cases),
        "error_guard_passed": error_handled,
        "failures": failures,
        "sla_99_9_sample": sla_999,
        "sla_99_99_sample": sla_9999,
        "in_process_latency_ms": {
            "runs": len(in_proc_ms),
            "mean": round(statistics.mean(in_proc_ms), 4),
            "p95": round(sorted(in_proc_ms)[int(0.95 * len(in_proc_ms)) - 1], 4),
        },
        "cli_subprocess_latency_ms": {
            "runs": len(cli_ms),
            "mean": round(statistics.mean(cli_ms), 2),
            "min": round(min(cli_ms), 2),
            "max": round(max(cli_ms), 2),
        },
    }


def bench_spec_and_links() -> dict[str, Any]:
    """Validate plugin.json, SKILL.md frontmatter, and relative markdown links."""
    issues: list[str] = []

    pjson = PLUGIN_ROOT / "plugin.json"
    if not pjson.is_file():
        issues.append("Missing plugin.json")
        manifest: dict[str, Any] = {}
    else:
        manifest = json.loads(pjson.read_text(encoding="utf-8"))
        allowed_keys = {
            "name", "displayName", "version", "description", "logo",
            "suggestedPrompts", "author", "homepage", "repository", "disabled",
        }
        unknown = set(manifest.keys()) - allowed_keys
        if unknown:
            issues.append(f"Unknown top-level keys in plugin.json: {sorted(unknown)}")
        if "logo" in manifest and not (PLUGIN_ROOT / manifest["logo"]).is_file():
            issues.append(f"Missing logo asset: {manifest['logo']}")

    skills_checked = 0
    links_checked = 0
    for sf in sorted((PLUGIN_ROOT / "skills").glob("*/SKILL.md")):
        skills_checked += 1
        text = sf.read_text(encoding="utf-8")
        meta, _ = parse_frontmatter(text)
        if not meta.get("name"):
            issues.append(f"{sf}: missing frontmatter 'name'")
        elif meta["name"] != sf.parent.name:
            issues.append(f"{sf}: frontmatter name '{meta['name']}' != dir '{sf.parent.name}'")
        if not meta.get("description"):
            issues.append(f"{sf}: missing frontmatter 'description'")

        for m in re.finditer(r"\[[^\]]+\]\((\./[^)]+|../[^)]+)\)", text):
            rel = m.group(1)
            links_checked += 1
            if not (sf.parent / rel).exists():
                issues.append(f"{sf}: broken relative link '{rel}'")

    return {
        "skills_validated": skills_checked,
        "relative_links_checked": links_checked,
        "issues_count": len(issues),
        "issues": issues,
        "status": "PASS" if not issues else "FAIL",
    }


def print_summary(report: dict[str, Any]) -> None:
    """Print a concise human-readable benchmark summary."""
    spec = report["spec_and_links"]
    est = report["estimator"]
    ctx = report["context_efficiency"]

    print("=== System Design Primer Benchmark Summary ===")
    print(
        f"Spec & Links : {spec['status']} "
        f"({spec['skills_validated']} skills, {spec['relative_links_checked']} relative links, "
        f"{spec['issues_count']} issues)"
    )
    for issue in spec["issues"]:
        print(f"  - Issue: {issue}")

    print(
        f"Estimator    : {est['accuracy_cases_passed']}/{est['accuracy_cases_total']} accuracy cases | "
        f"error guard: {'PASS' if est['error_guard_passed'] else 'FAIL'}"
    )
    for fail in est["failures"]:
        print(f"  - Failure: {fail}")
    print(
        f"  Latency    : in-proc {est['in_process_latency_ms']['mean']} ms mean "
        f"(p95 {est['in_process_latency_ms']['p95']} ms) | "
        f"CLI {est['cli_subprocess_latency_ms']['mean']} ms mean"
    )

    print(
        f"Context      : {ctx['always_loaded_discovery_est_tokens']} always-loaded discovery tokens | "
        f"{ctx['plugin_total_markdown_est_tokens']} total plugin markdown tokens"
    )
    for skill in ctx["skills"]:
        ref_label = "ref" if skill["references_count"] == 1 else "refs"
        print(
            f"  - {skill['skill']}: {skill['skill_md_est_tokens']} SKILL.md tokens + "
            f"{skill['references_total_est_tokens']} ref tokens ({skill['references_count']} {ref_label})"
        )

    if "reduction_metrics" in ctx:
        rm = ctx["reduction_metrics"]
        raw = ctx["raw_repo_english_corpus"]
        print(
            f"Raw Corpus   : {raw['est_tokens']} est. tokens ({raw['files_counted']} files, {raw['lines']} lines) -> "
            f"discovery saved {rm['discovery_vs_raw_percent_saved']}%, "
            f"active (skill+1 ref) saved {rm['typical_skill_plus_1_ref_vs_raw_percent_saved']}%"
        )


def main() -> int:
    parser = argparse.ArgumentParser(description="Run benchmarks for system-design-primer plugin.")
    parser.add_argument("--raw-repo", type=pathlib.Path, default=None, help="Optional path to cloned donnemartin/system-design-primer repo.")
    parser.add_argument("--json", action="store_true", help="Print JSON output.")
    args = parser.parse_args()

    report = {
        "plugin_root": str(PLUGIN_ROOT),
        "spec_and_links": bench_spec_and_links(),
        "estimator": bench_estimator_accuracy_and_latency(),
        "context_efficiency": bench_context_efficiency(args.raw_repo),
    }

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_summary(report)
    return 0 if report["spec_and_links"]["status"] == "PASS" and not report["estimator"]["failures"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
