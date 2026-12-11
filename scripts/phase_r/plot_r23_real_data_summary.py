#!/usr/bin/env python3
"""Plot descriptive R23 channel-delay and amplitude summaries from block CSV."""

from __future__ import annotations

import argparse
import csv
import statistics
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

CAPTURES = (
    "245kmMMTI20261120222139",
    "245kmMMTI20261120222543",
    "245kmMMTI20261120222938",
    "245kmMMTI20261120223329",
)
METHODS = (("d1", "D1 ordinary LS"), ("d2", "D2 weighted LS"), ("d3", "D3 Huber"))


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def grouped(rows: list[dict[str, str]], field: str) -> dict[tuple[str, int], list[float]]:
    result: dict[tuple[str, int], list[float]] = defaultdict(list)
    for row in rows:
        try:
            value = float(row[field])
            if value == value and abs(value) != float("inf"):
                result[(row["capture"], int(row["cycle_index"]))].append(value)
        except (KeyError, ValueError):
            continue
    return result


def save_figures(rows: list[dict[str, str]], out_dir: Path) -> list[Path]:
    if not rows:
        raise ValueError("block CSV contains no estimate rows")
    found = {row["capture"] for row in rows}
    if found != set(CAPTURES):
        missing = sorted(set(CAPTURES) - found)
        unexpected = sorted(found - set(CAPTURES))
        raise ValueError(f"capture mismatch; missing={missing}, unexpected={unexpected}")
    out_dir.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": 0.25})
    outputs: list[Path] = []

    fig, axes = plt.subplots(2, 2, figsize=(10.5, 7.2), constrained_layout=True)
    for ax, capture in zip(axes.flat, CAPTURES):
        capture_rows = [r for r in rows if r["capture"] == capture]
        cycles = sorted({int(r["cycle_index"]) for r in capture_rows})
        for method, label in METHODS:
            medians = []
            for cycle in cycles:
                values = [float(r[f"12_{method}_delta_tau_ns"])
                          for r in capture_rows if int(r["cycle_index"]) == cycle]
                medians.append(statistics.median(values))
            ax.plot(cycles, medians, marker="o", linewidth=1.4, label=label)
        ax.axhline(0.0, color="black", linewidth=0.7)
        ax.set_title(f"{capture[-6:]} · {len(capture_rows)} blocks")
        ax.set_xticks(cycles)
        ax.set_xlim(min(cycles) - 1, max(cycles) + 1)
        ax.set_xlabel("Selected capture cycle index")
        ax.set_ylabel("Effective delay estimate (ns)")
        ax.legend(fontsize=7, loc="best")
        ax.text(0.02, 0.98, f"{len(capture_rows)} wave blocks",
                transform=ax.transAxes, va="top", fontsize=7)
    fig.suptitle("C1/C2 delay estimates by capture cycle\nDescriptive medians across selected wave positions")
    path = out_dir / "r23_delay_by_capture_cycle.png"
    fig.savefig(path, dpi=180)
    plt.close(fig)
    outputs.append(path)

    fig, axes = plt.subplots(2, 2, figsize=(10.5, 7.2), constrained_layout=True)
    for ax, capture in zip(axes.flat, CAPTURES):
        capture_rows = [r for r in rows if r["capture"] == capture]
        for method_index, (method, label) in enumerate(METHODS):
            xs, ys = [], []
            for row in capture_rows:
                try:
                    x = int(row["cycle_index"])
                    y = float(row[f"12_{method}_r2"])
                except (KeyError, ValueError):
                    continue
                if y == y and abs(y) != float("inf"):
                    xs.append(x + (method_index - 1) * 0.14)
                    ys.append(y)
            ax.scatter(xs, ys, s=13, alpha=0.62, label=label)
        ax.axhline(0.5, color="black", linestyle="--", linewidth=0.8,
                   label="R² = 0.5 descriptive reference")
        ax.set_title(f"{capture[-6:]} · {len(capture_rows)} blocks")
        cycles = sorted({int(r["cycle_index"]) for r in capture_rows})
        ax.set_xticks(cycles)
        ax.set_xlim(min(cycles) - 1, max(cycles) + 1)
        ax.set_xlabel("Selected capture cycle index")
        ax.set_ylabel("Weighted phase-slope fit R²")
        ax.legend(fontsize=6.5, loc="best")
    fig.suptitle("C1/C2 phase-slope fit quality\nR² is a line-fit diagnostic, not delay accuracy")
    path = out_dir / "r23_fit_quality_by_capture.png"
    fig.savefig(path, dpi=180)
    plt.close(fig)
    outputs.append(path)

    amp12 = grouped(rows, "ch2_over_ch1_amplitude")
    amp14 = grouped(rows, "ch4_over_ch1_amplitude")
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 7.2), constrained_layout=True)
    for ax, capture in zip(axes.flat, CAPTURES):
        cycles = sorted({cycle for name, cycle in amp12 if name == capture})
        for values, label in ((amp12, "RMS(C2) / RMS(C1)"),
                              (amp14, "RMS(C4) / RMS(C1)")):
            medians = [statistics.median(values[(capture, cycle)]) for cycle in cycles]
            ax.plot(cycles, medians, marker="o", linewidth=1.4, label=label)
        ax.set_title(f"{capture[-6:]} · {len(cycles)} cycles")
        ax.set_xticks(cycles)
        ax.set_xlim(min(cycles) - 1, max(cycles) + 1)
        ax.set_xlabel("Selected capture cycle index")
        ax.set_ylabel("Observed channel RMS ratio")
        ax.legend(fontsize=7, loc="best")
    fig.suptitle("Observed channel amplitude ratios\nScene and antenna effects are included")
    path = out_dir / "r23_channel_amplitude_by_cycle.png"
    fig.savefig(path, dpi=180)
    plt.close(fig)
    outputs.append(path)
    return outputs


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blocks-csv", required=True, type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    args = parser.parse_args()
    outputs = save_figures(read_rows(args.blocks_csv), args.out_dir)
    for path in outputs:
        print(f"wrote {path} ({path.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
