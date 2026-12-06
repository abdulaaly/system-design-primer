#!/usr/bin/env python3
"""Back-of-the-envelope capacity estimator for system design calculations.

Computes QPS, peak QPS, bandwidth, storage across retention windows, 80/20 cache
memory sizing, and SLA downtime budgets from basic traffic assumptions.
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

SECONDS_PER_DAY = 86_400
DAYS_PER_MONTH = 30
DAYS_PER_YEAR = 365
SECONDS_PER_YEAR = DAYS_PER_YEAR * SECONDS_PER_DAY


def format_bytes_si(num_bytes: float) -> str:
    """Format byte count using base-10 SI units (KB, MB, GB, TB, PB)."""
    units = ["B", "KB", "MB", "GB", "TB", "PB", "EB"]
    val = float(num_bytes)
    for unit in units:
        if abs(val) < 1000.0 or unit == units[-1]:
            return f"{val:.2f} {unit}"
        val /= 1000.0
    return f"{val:.2f} EB"


def format_bytes_iec(num_bytes: float) -> str:
    """Format byte count using powers-of-two IEC units (KiB, MiB, GiB, TiB)."""
    units = ["B", "KiB", "MiB", "GiB", "TiB", "PiB", "EiB"]
    val = float(num_bytes)
    for unit in units:
        if abs(val) < 1024.0 or unit == units[-1]:
            return f"{val:.2f} {unit}"
        val /= 1024.0
    return f"{val:.2f} EiB"


def format_duration(seconds: float) -> str:
    """Format a duration in seconds as human-readable h/m/s."""
    if seconds < 60:
        return f"{seconds:.1f}s"
    minutes, sec = divmod(seconds, 60)
    if minutes < 60:
        return f"{int(minutes)}m {sec:.1f}s"
    hours, minutes = divmod(minutes, 60)
    return f"{int(hours)}h {int(minutes)}m {sec:.0f}s"


def estimate_capacity(
    dau: float,
    reads_per_user: float,
    writes_per_user: float,
    payload_bytes: float,
    read_payload_bytes: float | None = None,
    retention_years: float = 3.0,
    peak_multiplier: float = 3.0,
    cache_ratio: float = 0.20,
    availability_nines: float = 99.99,
) -> dict[str, Any]:
    """Calculate traffic, bandwidth, storage, cache, and availability metrics."""
    if dau < 0 or reads_per_user < 0 or writes_per_user < 0 or payload_bytes < 0:
        raise ValueError("Traffic and payload inputs must be non-negative.")
    if retention_years < 0 or peak_multiplier < 1.0:
        raise ValueError("retention_years must be >= 0 and peak_multiplier >= 1.0.")
    if not (0.0 <= cache_ratio <= 1.0):
        raise ValueError("cache_ratio must be between 0.0 and 1.0.")
    if not (0.0 < availability_nines <= 100.0):
        raise ValueError("availability_nines must be in (0, 100].")

    effective_read_bytes = payload_bytes if read_payload_bytes is None else read_payload_bytes

    daily_reads = dau * reads_per_user
    daily_writes = dau * writes_per_user

    avg_read_rps = daily_reads / SECONDS_PER_DAY
    avg_write_rps = daily_writes / SECONDS_PER_DAY
    avg_total_rps = avg_read_rps + avg_write_rps

    peak_read_rps = avg_read_rps * peak_multiplier
    peak_write_rps = avg_write_rps * peak_multiplier
    peak_total_rps = avg_total_rps * peak_multiplier

    read_bytes_per_sec = avg_read_rps * effective_read_bytes
    write_bytes_per_sec = avg_write_rps * payload_bytes
    peak_read_bytes_per_sec = peak_read_rps * effective_read_bytes
    peak_write_bytes_per_sec = peak_write_rps * payload_bytes

    storage_per_day = daily_writes * payload_bytes
    storage_per_month = storage_per_day * DAYS_PER_MONTH
    storage_per_year = storage_per_day * DAYS_PER_YEAR
    storage_retention = storage_per_year * retention_years

    daily_read_volume = daily_reads * effective_read_bytes
    cache_memory_bytes = max(storage_per_day, daily_read_volume) * cache_ratio

    unavailability_fraction = (100.0 - availability_nines) / 100.0
    downtime_year_s = SECONDS_PER_YEAR * unavailability_fraction
    downtime_month_s = (DAYS_PER_MONTH * SECONDS_PER_DAY) * unavailability_fraction
    downtime_week_s = (7 * SECONDS_PER_DAY) * unavailability_fraction
    downtime_day_s = SECONDS_PER_DAY * unavailability_fraction

    rw_ratio = (
        f"{(daily_reads / daily_writes):.1f}:1"
        if daily_writes > 0
        else ("read-only" if daily_reads > 0 else "0:0")
    )

    return {
        "inputs": {
            "dau": dau,
            "reads_per_user_per_day": reads_per_user,
            "writes_per_user_per_day": writes_per_user,
            "write_payload_bytes": payload_bytes,
            "read_payload_bytes": effective_read_bytes,
            "retention_years": retention_years,
            "peak_multiplier": peak_multiplier,
            "cache_ratio": cache_ratio,
            "availability_nines": availability_nines,
        },
        "traffic": {
            "daily_reads": daily_reads,
            "daily_writes": daily_writes,
            "read_write_ratio": rw_ratio,
            "avg_read_rps": round(avg_read_rps, 2),
            "avg_write_rps": round(avg_write_rps, 2),
            "avg_total_rps": round(avg_total_rps, 2),
            "peak_read_rps": round(peak_read_rps, 2),
            "peak_write_rps": round(peak_write_rps, 2),
            "peak_total_rps": round(peak_total_rps, 2),
        },
        "bandwidth": {
            "avg_read_MBps": round(read_bytes_per_sec / 1_000_000, 4),
            "avg_read_Mbps": round((read_bytes_per_sec * 8) / 1_000_000, 4),
            "avg_write_MBps": round(write_bytes_per_sec / 1_000_000, 4),
            "avg_write_Mbps": round((write_bytes_per_sec * 8) / 1_000_000, 4),
            "peak_read_MBps": round(peak_read_bytes_per_sec / 1_000_000, 4),
            "peak_write_MBps": round(peak_write_bytes_per_sec / 1_000_000, 4),
        },
        "storage": {
            "per_day_bytes": storage_per_day,
            "per_day_si": format_bytes_si(storage_per_day),
            "per_month_30d_si": format_bytes_si(storage_per_month),
            "per_year_si": format_bytes_si(storage_per_year),
            "retention_total_bytes": storage_retention,
            "retention_total_si": format_bytes_si(storage_retention),
            "retention_total_iec": format_bytes_iec(storage_retention),
        },
        "cache": {
            "estimated_ram_bytes": cache_memory_bytes,
            "estimated_ram_si": format_bytes_si(cache_memory_bytes),
            "estimated_ram_iec": format_bytes_iec(cache_memory_bytes),
        },
        "availability_sla": {
            "target_percent": availability_nines,
            "downtime_per_year": format_duration(downtime_year_s),
            "downtime_per_month": format_duration(downtime_month_s),
            "downtime_per_week": format_duration(downtime_week_s),
            "downtime_per_day": format_duration(downtime_day_s),
        },
    }


def print_report(result: dict[str, Any]) -> None:
    """Print a concise human-readable capacity report."""
    t = result["traffic"]
    b = result["bandwidth"]
    s = result["storage"]
    c = result["cache"]
    a = result["availability_sla"]
    inp = result["inputs"]

    print("=== Back-of-the-Envelope Capacity Estimate ===")
    print(
        f"DAU: {inp['dau']:,.0f} | R:W ratio: {t['read_write_ratio']} | "
        f"Write payload: {inp['write_payload_bytes']:,.0f} B | "
        f"Read payload: {inp['read_payload_bytes']:,.0f} B"
    )
    print("\n[Traffic & QPS]")
    print(f"  Reads/day : {t['daily_reads']:,.0f}  (avg {t['avg_read_rps']:,.2f} rps, peak {t['peak_read_rps']:,.2f} rps)")
    print(f"  Writes/day: {t['daily_writes']:,.0f}  (avg {t['avg_write_rps']:,.2f} rps, peak {t['peak_write_rps']:,.2f} rps)")
    print(f"  Total RPS : avg {t['avg_total_rps']:,.2f} rps | peak ({inp['peak_multiplier']}x) {t['peak_total_rps']:,.2f} rps")

    print("\n[Bandwidth]")
    print(f"  Read : avg {b['avg_read_MBps']} MB/s ({b['avg_read_Mbps']} Mbps) | peak {b['peak_read_MBps']} MB/s")
    print(f"  Write: avg {b['avg_write_MBps']} MB/s ({b['avg_write_Mbps']} Mbps) | peak {b['peak_write_MBps']} MB/s")

    print("\n[Storage & Cache]")
    print(f"  Daily write growth  : {s['per_day_si']}")
    print(f"  Monthly (30d) growth: {s['per_month_30d_si']}")
    print(f"  Annual (365d) growth: {s['per_year_si']}")
    print(f"  {inp['retention_years']:g}-yr total storage : {s['retention_total_si']} ({s['retention_total_iec']})")
    print(f"  Hot-set cache ({int(inp['cache_ratio']*100)}%): {c['estimated_ram_si']} ({c['estimated_ram_iec']})")

    print(f"\n[Availability SLA ({a['target_percent']}%)]")
    print(
        f"  Allowed downtime -> Year: {a['downtime_per_year']} | "
        f"Month: {a['downtime_per_month']} | Week: {a['downtime_per_week']} | Day: {a['downtime_per_day']}"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Back-of-the-envelope system design capacity estimator.\n\n"
            "Computes average/peak QPS, read/write bandwidth, multi-year storage (SI & IEC),\n"
            "80/20 hot working-set cache RAM, and SLA downtime budgets with zero external dependencies."
        ),
        epilog=(
            "Examples:\n"
            "  # Pastebin-style workload (10M DAU, 10:1 R:W, 1270 B payload, 3y retention, 99.99% SLA)\n"
            "  python skills/system-design-architect/scripts/estimate_capacity.py \\\n"
            "    --dau 10000000 --reads-per-user 10 --writes-per-user 1 --payload-bytes 1270 \\\n"
            "    --retention-years 3 --availability-nines 99.99\n\n"
            "  # Emit structured JSON for automated pipelines\n"
            "  python skills/system-design-architect/scripts/estimate_capacity.py --dau 10000000 --json"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--dau", type=float, required=True, help="Daily active users.")
    parser.add_argument("--reads-per-user", type=float, default=10.0, help="Average read requests per DAU per day.")
    parser.add_argument("--writes-per-user", type=float, default=1.0, help="Average write requests per DAU per day.")
    parser.add_argument("--payload-bytes", type=float, default=1024.0, help="Average write item size in bytes.")
    parser.add_argument("--read-payload-bytes", type=float, default=None, help="Optional read response size in bytes (defaults to --payload-bytes).")
    parser.add_argument("--retention-years", type=float, default=3.0, help="Storage retention horizon in years (default: 3).")
    parser.add_argument("--peak-multiplier", type=float, default=3.0, help="Peak-to-average traffic multiplier (default: 3).")
    parser.add_argument("--cache-ratio", type=float, default=0.20, help="Hot working-set ratio for cache RAM sizing (default: 0.20).")
    parser.add_argument("--availability-nines", type=float, default=99.99, help="Availability target percentage (default: 99.99).")
    parser.add_argument("--json", action="store_true", help="Output structured JSON instead of formatted text.")

    args = parser.parse_args(argv)
    try:
        res = estimate_capacity(
            dau=args.dau,
            reads_per_user=args.reads_per_user,
            writes_per_user=args.writes_per_user,
            payload_bytes=args.payload_bytes,
            read_payload_bytes=args.read_payload_bytes,
            retention_years=args.retention_years,
            peak_multiplier=args.peak_multiplier,
            cache_ratio=args.cache_ratio,
            availability_nines=args.availability_nines,
        )
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print_report(res)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
