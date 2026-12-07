#!/usr/bin/env python3
"""Summarize the compact CSV output of analyze_miyun_raw_channel_delay.py."""

from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def finite_values(rows: list[dict[str, str]], field: str) -> list[float]:
    values: list[float] = []
    for row in rows:
        try:
            value = float(row[field])
        except (KeyError, ValueError):
            continue
        if math.isfinite(value):
            values.append(value)
    return values


def quantile(values: list[float], probability: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    low = int(position)
    fraction = position - low
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] * (1.0 - fraction) + ordered[high] * fraction


def summarize_rows(rows: list[dict[str, str]], prefix: str = "") -> dict[str, Any]:
    result: dict[str, Any] = {"row_count": len(rows)}
    for field in ("ch2_over_ch1_amplitude", "ch4_over_ch1_amplitude",
                  "xcorr_12_effective_delay_ns", "xcorr_14_effective_delay_ns"):
        values = finite_values(rows, prefix + field)
        result[field] = {
            "n": len(values),
            "median": statistics.median(values) if values else None,
            "p10": quantile(values, 0.10),
            "p90": quantile(values, 0.90),
        }
    result["ch3_nonzero_rows"] = sum(
        int(float(row.get(prefix + "ch3_nonzero_int16_values", "0")) > 0)
        for row in rows
    )
    result["ch3_nonzero_int16_values_total"] = sum(
        int(float(row.get(prefix + "ch3_nonzero_int16_values", "0")))
        for row in rows
    )

    for pair in ("12", "14"):
        for method in ("d1", "d2", "d3"):
            delay = finite_values(rows, prefix + f"{pair}_{method}_delta_tau_ns")
            r2 = finite_values(rows, prefix + f"{pair}_{method}_r2")
            rmse = finite_values(rows, prefix + f"{pair}_{method}_rmse_rad")
            result[f"{pair}_{method}"] = {
                "n": len(delay),
                "delay_median_ns": statistics.median(delay) if delay else None,
                "delay_p10_ns": quantile(delay, 0.10),
                "delay_p90_ns": quantile(delay, 0.90),
                "r2_median": statistics.median(r2) if r2 else None,
                "r2_p10": quantile(r2, 0.10),
                "r2_p90": quantile(r2, 0.90),
                "r2_lt_0_5_count": sum(value < 0.5 for value in r2),
                "rmse_median_rad": statistics.median(rmse) if rmse else None,
            }
    return result


def summarize(
    blocks: list[dict[str, str]], windows: list[dict[str, str]],
    scan_manifest: dict[str, Any] | None = None,
) -> dict[str, Any]:
    by_capture: dict[str, list[dict[str, str]]] = defaultdict(list)
    by_capture_cycle: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in blocks:
        by_capture[row["capture"]].append(row)
        key = f"{row['capture']}/cycle_{int(row['cycle_index']):03d}"
        by_capture_cycle[key].append(row)

    return {
        "status": "descriptive_screen_only",
        "observation_unit": "capture × complete wave block; repeated wave positions within a capture are correlated",
        "analysis_status": (scan_manifest or {}).get("analysis_status", "not_supplied"),
        "sample_scope": (scan_manifest or {}).get("configuration", {}).get(
            "sample_scope", "see analysis manifest; only configured cycles/waves contribute estimates"
        ),
        "blocks": len(blocks),
        "window_rows": len(windows),
        "overall": summarize_rows(blocks),
        "by_capture": {key: summarize_rows(value) for key, value in sorted(by_capture.items())},
        "by_capture_cycle": {
            key: summarize_rows(value) for key, value in sorted(by_capture_cycle.items())
        },
        "top_power_windows_wave8_only": {
            "overall": summarize_rows(windows),
        },
        "limits": [
            "estimates use only configured cycle indices and wave positions, even when the stream scan covers every shard",
            "no hardware delay truth or independently labelled calibrator is available",
            "D1/D2/D3 and cross-correlation are scene-weighted diagnostics, not validated delay accuracy",
            "do not treat wave blocks or cycles within the same capture as independent seeds or inferential replicates",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blocks-csv", required=True, type=Path)
    parser.add_argument("--windows-csv", required=True, type=Path)
    parser.add_argument("--manifest", type=Path,
                        help="optional analysis manifest emitted by the raw scanner")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding="utf-8")) if args.manifest else None
    result = summarize(read_csv(args.blocks_csv), read_csv(args.windows_csv), manifest)
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        args.out.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
