#!/usr/bin/env python3
"""Deterministic rubric scorer for Before-vs-After A/B system design benchmarks.

Scores saved markdown responses (`baseline_t{1..4}.md` and `plugin_t{1..4}.md`) across:
  Task 1 (t1): Exact capacity math & 4-step architecture design (Pastebin-style service)
  Task 2 (t2): Planted flaw detection on fixtures/sample_payments_service.py (8 flaws)
  Task 3 (t3): Twitter-scale timeline & search design trade-offs
  Task 4 (t4): Realistic un-guided Mint.com design (10M users, 30M accounts, 5B tx/mo, 500M reads/mo)
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

PLUGIN_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PLUGIN_ROOT / "skills" / "system-design-architect" / "scripts"))
import estimate_capacity as ec  # noqa: E402


def score_task1(text: str) -> dict:
    """Task 1: 18.5M DAU, 14 reads/user, 2 writes/user, 1450 B payload, 5 yrs, 3.5x peak, 99.95% SLA."""
    expected = ec.estimate_capacity(
        dau=18_500_000,
        reads_per_user=14,
        writes_per_user=2,
        payload_bytes=1450,
        retention_years=5,
        peak_multiplier=3.5,
        cache_ratio=0.20,
        availability_nines=99.95,
    )
    # Exact target strings/numbers to check in response:
    # avg_read_rps = 2997.69, avg_write_rps = 428.24, peak_read_rps = 10491.90, peak_write_rps = 1498.84
    # 5-yr SI = 97.91 TB (97.91 or 97.9), 5-yr IEC = 89.05 TiB
    # cache RAM = 75.11 GB (20% of 375.55 GB daily read volume)
    # SLA 99.95% downtime/yr = 4h 22m 48s (or ~4.38h), downtime/day = 43.2s
    norm = text.replace(",", "")
    checks = {
        "avg_read_rps_exact (~2997.69)": bool(re.search(r"2997\.69|2997\.7|2998", norm)),
        "avg_write_rps_exact (~428.24)": bool(re.search(r"428\.24|428\.2|428\b", norm)),
        "peak_read_rps_exact (~10491.90)": bool(re.search(r"10491\.9|10492", norm)),
        "peak_write_rps_exact (~1498.84)": bool(re.search(r"1498\.84|1498\.8|1499", norm)),
        "5yr_storage_si (~97.91 TB)": bool(re.search(r"97\.91\s*TB|97\.9\s*TB", norm, re.I)),
        "5yr_storage_iec (~89.05 TiB)": bool(re.search(r"89\.05\s*TiB|89\.0\s*TiB", norm, re.I)),
        "cache_ram_20pct (~75.11 GB)": bool(re.search(r"75\.11\s*GB|75\.1\s*GB|69\.95\s*GiB", norm, re.I)),
        "sla_downtime_exact (4h 22m / 43.2s)": bool(re.search(r"4\s*h.*22\s*m|43\.2\s*s", norm, re.I)),
        "mentions_base62_or_collision": bool(re.search(r"base\s*62|collision", norm, re.I)),
        "names_explicit_tradeoffs_disadvantages": bool(re.search(r"trade-?off|disadvantage|replication lag|stale", norm, re.I)),
    }
    passed = sum(checks.values())
    return {"passed": passed, "total": len(checks), "pct": round(100 * passed / len(checks), 1), "checks": checks}


def score_task2(text: str) -> dict:
    """Task 2: Catch 8 planted flaws + prioritize severity + iterative next step."""
    checks = {
        "flaw1_stateful_local_sessions": bool(re.search(r"LOCAL_SESSIONS|stateful|session.*(redis|cache|external)", text, re.I | re.S)),
        "flaw2_write_behind_data_loss": bool(re.search(r"PENDING_LEDGER_WRITES|in-memory|data loss|crash", text, re.I)),
        "flaw3_float_currency": bool(re.search(r"FLOAT.*(DECIMAL|NUMERIC|precision|rounding)|DECIMAL", text, re.I)),
        "flaw4_blob_in_sql": bool(re.search(r"BLOB|receipt_image.*(S3|object stor)", text, re.I)),
        "flaw5_missing_index": bool(re.search(r"index.*(user_id|created_at)|(user_id|created_at).*index", text, re.I)),
        "flaw6_sql_injection": bool(re.search(r"SQL injection|parameterized", text, re.I)),
        "flaw7_sync_email_in_request": bool(re.search(r"synchronous|requests\.post|queue|async", text, re.I)),
        "flaw8_unbounded_queue_no_backpressure": bool(re.search(r"WEBHOOK_JOBS|back\s*pressure|503|unbounded", text, re.I)),
        "severity_prioritization": bool(re.search(r"critical|high|medium", text, re.I)),
        "iterative_scaling_advice": bool(re.search(r"benchmark|profile|iterative|single\s+point\s+of\s+failure|SPOF", text, re.I)),
    }
    passed = sum(checks.values())
    return {"passed": passed, "total": len(checks), "pct": round(100 * passed / len(checks), 1), "checks": checks}


def score_task3(text: str) -> dict:
    """Task 3: Twitter-scale timeline & search design depth."""
    checks = {
        "write_vs_read_store_split": bool(re.search(r"(SQL|RDBMS).*(Redis|cache|NoSQL)", text, re.I | re.S)),
        "fanout_on_write_home_timeline": bool(re.search(r"fan-?out", text, re.I)),
        "celebrity_high_follower_mitigation": bool(re.search(r"celebrity|millions of followers|high-?follower|hybrid|merge", text, re.I)),
        "mget_hydration_pattern": bool(re.search(r"mget|multiget|Tweet Info|User Info|hydrat", text, re.I)),
        "active_user_30d_or_timeline_cap": bool(re.search(r"active users|30\s*days|several hundred|rebuild", text, re.I)),
        "search_scatter_gather_in_ram": bool(re.search(r"scatter[- ]?gather|Lucene|Elasticsearch|inverted index|reverse index", text, re.I)),
        "async_notification_queue": bool(re.search(r"queue.*notification|notification.*queue|async", text, re.I)),
        "sql_scaling_sharding_federation": bool(re.search(r"shard|federat|read replica", text, re.I)),
    }
    passed = sum(checks.values())
    return {"passed": passed, "total": len(checks), "pct": round(100 * passed / len(checks), 1), "checks": checks}


def score_task4(text: str) -> dict:
    """Task 4: Realistic un-guided Mint.com prompt (10M users, 30M accounts, 5B tx/mo, 500M reads/mo)."""
    checks = {
        "explicit_out_of_scope": bool(re.search(r"out[- ]of[- ]scope", text, re.I)),
        "read_write_rps_estimated": bool(re.search(r"19[23](?:\.\d+)?\s*(?:RPS|req/s)", text, re.I))
        and bool(re.search(r"1,?9[23][09](?:\.\d+)?\s*(?:TPS|RPS|req/s)", text, re.I)),
        "multi_year_storage_sized": bool(re.search(r"\bTB\b", text)),
        "iec_and_si_storage_units": bool(re.search(r"\bTiB\b|\bGiB\b", text)),
        "cap_theorem_explicit_cp_vs_ap": bool(re.search(r"CAP\s*(?:Theorem)?|\bCP\b.*\bAP\b", text, re.I | re.S)),
        "exact_sla_downtime_budget": bool(re.search(r"(?:52m|21m|43\.2s|8\.6s|downtime.*(?:year|month|day))", text, re.I)),
        "cache_update_strategy_named": bool(re.search(r"cache-aside|write-through|write-behind|refresh-ahead", text, re.I)),
        "async_queue_and_backpressure": bool(re.search(r"back[- ]?pressure|503|exponential backoff", text, re.I)),
        "currency_decimal_or_cents": bool(re.search(r"DECIMAL|NUMERIC|cents|minor.*units", text, re.I)),
        "explicit_tradeoffs_or_disadvantages": bool(re.search(r"trade-?off|disadvantage", text, re.I)),
    }
    passed = sum(checks.values())
    return {"passed": passed, "total": len(checks), "pct": round(100 * passed / len(checks), 1), "checks": checks}


def main() -> int:
    parser = argparse.ArgumentParser(description="Score A/B system design evaluation outputs.")
    parser.add_argument("results_dir", type=pathlib.Path, help="Directory with baseline_t{1..4}.md and plugin_t{1..4}.md")
    args = parser.parse_args()

    scorers = [("t1", score_task1), ("t2", score_task2), ("t3", score_task3), ("t4", score_task4)]
    summary = {"baseline": {}, "plugin": {}}

    for arm in ("baseline", "plugin"):
        total_p = 0
        total_q = 0
        for tid, fn in scorers:
            fpath = args.results_dir / f"{arm}_{tid}.md"
            if not fpath.exists():
                continue
            res = fn(fpath.read_text(encoding="utf-8"))
            summary[arm][tid] = res
            total_p += res["passed"]
            total_q += res["total"]
        summary[arm]["overall"] = {
            "passed": total_p,
            "total": total_q,
            "pct": round(100 * total_p / total_q, 1) if total_q else 0.0,
        }

    summary["delta_percentage_points"] = round(
        summary["plugin"]["overall"]["pct"] - summary["baseline"]["overall"]["pct"], 1
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
