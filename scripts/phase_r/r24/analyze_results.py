#!/usr/bin/env python3
"""Validate and analyze the corrected R24 Native CUDA evaluation matrix."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


REPO_ROOT = Path(__file__).resolve().parents[3]
EXPECTED_DESIGN = "R24-A2-disjoint-range-v2"
EXPECTED_REGIONAL_METRICS_SCHEMA = "r24.regional-power-metrics.v1"
EXPECTED_BLOCKS = 18
EXPECTED_CASES_PER_BLOCK = 12
CONDITIONS = [f"A{a}D{d}" for a in range(4) for d in range(3)]
COLORS_AMP = ["#355C7D", "#C06C84", "#6C9A8B", "#D99B32"]
COLORS_DELAY = {"D0": "#2C7FB8", "D1": "#41AB5D", "D2": "#D95F0E"}
REGIONAL_NAMES = (
    "full_valid_rd_mixed_production_input",
    "csi_clutter_band",
    "outside_csi_band_channel2_path",
    "csi_band_common_channel1_top_10pct",
    "csi_band_common_channel1_top_1pct",
    "csi_band_common_channel1_top_0p1pct",
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str] | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if fields is None:
        fields = list(dict.fromkeys(key for row in rows for key in row))
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore",
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def db_ratio(numerator: float, denominator: float) -> float:
    if not math.isfinite(numerator) or not math.isfinite(denominator) or numerator <= 0 or denominator <= 0:
        return float("nan")
    return 10.0 * math.log10(numerator / denominator)


def a3_power_decomposition(channel1_power: float, equalized_before_power: float,
                           residual_power: float) -> dict[str, float]:
    """Split common-reference CA into amplitude equalization and cancellation."""
    equalization_power_change = db_ratio(equalized_before_power, channel1_power)
    equalization_ca = db_ratio(channel1_power, equalized_before_power)
    cancellation_ca = db_ratio(equalized_before_power, residual_power)
    total_ca = db_ratio(channel1_power, residual_power)
    return {
        "equalization_power_change_dB": equalization_power_change,
        "equalization_CA_contribution_dB": equalization_ca,
        "post_equalization_cancellation_dB": cancellation_ca,
        "total_common_reference_CA_dB": total_ca,
        "decomposition_error_dB": equalization_ca + cancellation_ca - total_ca,
    }


def condition_fields(condition: str) -> tuple[str, str]:
    if len(condition) != 4 or condition[0] != "A" or condition[2] != "D":
        raise ValueError(f"invalid condition ID: {condition}")
    return condition[:2], condition[2:]


def validate_matrix(evaluation_root: Path) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, dict[str, Any]]]:
    matrix_path = evaluation_root / "matrix_manifest.json"
    matrix = read_json(matrix_path)
    if matrix.get("design_version") != EXPECTED_DESIGN:
        raise ValueError(f"unexpected experiment design: {matrix.get('design_version')!r}")
    if matrix.get("status") != "COMPLETED":
        raise ValueError(f"matrix did not complete: {matrix.get('status')}")
    selected = matrix.get("selected_blocks", [])
    if len(selected) != EXPECTED_BLOCKS:
        raise ValueError(f"expected {EXPECTED_BLOCKS} blocks, found {len(selected)}")

    expected_conditions = set(CONDITIONS)
    cases: list[dict[str, Any]] = []
    block_metadata: dict[str, dict[str, Any]] = {}
    input_hashes_by_block: dict[str, set[str]] = defaultdict(set)
    roi_geometry_by_block: dict[str, set[tuple[int, int, int, int]]] = defaultdict(set)
    valid_geometry_by_block: dict[str, set[tuple[int, ...]]] = defaultdict(set)
    channel1_reference_by_block: dict[str, list[tuple[float, ...]]] = defaultdict(list)
    for selected_block in selected:
        block_id = str(selected_block["block_id"])
        metadata_path = evaluation_root / "blocks" / f"{block_id}.json"
        metadata = read_json(metadata_path)
        block_metadata[block_id] = metadata
        a2 = metadata["a2_estimators"]
        start = int(a2["window_start"])
        stop = int(a2["window_end_exclusive"])
        if not (2048 <= start < stop <= 3072):
            raise ValueError(f"A2 window outside frozen disjoint band for {block_id}: {start}:{stop}")
        if metadata["a2_selected_method"] != "least_squares_envelope_ratio":
            raise ValueError(f"unexpected A2 estimator in {block_id}")

        seen: set[str] = set()
        for condition in CONDITIONS:
            case_dir = evaluation_root / "cases" / block_id / condition
            manifest_path = case_dir / "case_manifest.json"
            case_manifest = read_json(manifest_path)
            if case_manifest.get("status") != "COMPLETED" or case_manifest.get("exit_code") != 0:
                raise ValueError(f"case not complete: {block_id}/{condition}")
            attempts = case_manifest.get("attempts", [])
            if len(attempts) != 1:
                raise ValueError(f"expected one actual CUDA attempt for {block_id}/{condition}")
            attempt = attempts[-1]
            if attempt.get("status") != "COMPLETED" or attempt.get("exit_code") != 0:
                raise ValueError(f"attempt not complete: {block_id}/{condition}")
            runtime_xml = Path(attempt["runtime_xml"])
            if not runtime_xml.is_file() or sha256_file(runtime_xml) != attempt["runtime_xml_sha256"]:
                raise ValueError(f"runtime XML identity mismatch: {block_id}/{condition}")
            summary = attempt.get("summary")
            if not isinstance(summary, dict) or summary.get("status") != "EVALUABLE":
                raise ValueError(f"case lacks compact evaluable metrics: {block_id}/{condition}")
            if summary.get("regional_metrics_schema") != EXPECTED_REGIONAL_METRICS_SCHEMA:
                raise ValueError(f"case lacks metric-complete regional evidence: {block_id}/{condition}")
            if not summary.get("native_cuda_log_evidence"):
                raise ValueError(f"missing Native CUDA log marker: {block_id}/{condition}")
            input_hashes_by_block[block_id].add(str(attempt["input_sha256"]))
            seen.add(condition)

            output_dir = Path(attempt["runtime_output_dir"])
            tap_matches = list(output_dir.glob("csi_metrics/*/csi_metric_tap_summary.csv"))
            roi_matches = list(output_dir.glob("csi_metrics/*/csi_roi_manifest.csv"))
            if len(tap_matches) != 1 or len(roi_matches) != 1:
                raise ValueError(f"missing/duplicate CSI metric files: {block_id}/{condition}")
            tap_rows = read_csv(tap_matches[0])
            debug = next((row for row in tap_rows if row["roi_name"] == "debug_roi"), None)
            if debug is None:
                raise ValueError(f"missing debug ROI row: {block_id}/{condition}")
            roi_manifest = read_csv(roi_matches[0])
            if len(roi_manifest) != 1:
                raise ValueError(f"unexpected CSI ROI manifest rows: {block_id}/{condition}")
            roi_definition = roi_manifest[0]
            roi_start = int(roi_definition["debug_roi_az_st"])
            roi_end = int(roi_definition["debug_roi_az_ed"])
            range_start = int(roi_definition["debug_roi_rg_st"])
            range_end = int(roi_definition["debug_roi_rg_ed"])
            if not (0 <= roi_start <= roi_end < int(roi_definition["rows"])):
                raise ValueError(f"invalid runtime azimuth ROI: {block_id}/{condition}")
            if not (0 <= range_start <= range_end < int(roi_definition["cols"])):
                raise ValueError(f"invalid runtime range ROI: {block_id}/{condition}")
            expected_valid_cells = (roi_end - roi_start + 1) * (range_end - range_start + 1)
            if int(summary.get("valid_cells", 0)) != expected_valid_cells:
                raise ValueError(f"valid-cell count disagrees with runtime ROI: {block_id}/{condition}")
            if int(debug["valid_cells"]) != expected_valid_cells:
                raise ValueError(f"CSI tap cell count disagrees with runtime ROI: {block_id}/{condition}")
            roi_geometry_by_block[block_id].add((roi_start, roi_end, range_start, range_end))

            regional = summary.get("regional_metrics")
            if not isinstance(regional, dict) or regional.get("schema") != EXPECTED_REGIONAL_METRICS_SCHEMA:
                raise ValueError(f"regional metrics are missing or have an unknown schema: {block_id}/{condition}")
            valid_rows = int(roi_definition["common_valid_row_count"])
            full_range_start = int(roi_definition["rg_st"])
            full_range_end = int(roi_definition["rg_ed"])
            geometry = (valid_rows, full_range_start, full_range_end,
                        roi_start, roi_end, range_start, range_end)
            expected_full_cells = valid_rows * (full_range_end - full_range_start + 1)
            if regional.get("common_valid_row_count") != valid_rows:
                raise ValueError(f"common-valid row count mismatch: {block_id}/{condition}")
            if regional.get("valid_range_start") != full_range_start or \
                    regional.get("valid_range_end_inclusive") != full_range_end:
                raise ValueError(f"full valid range mismatch: {block_id}/{condition}")
            valid_geometry_by_block[block_id].add(geometry)
            region_metrics = regional.get("region_metrics", {})
            if set(REGIONAL_NAMES) != set(region_metrics):
                raise ValueError(f"regional metric set is incomplete: {block_id}/{condition}")
            band_metrics = region_metrics["csi_clutter_band"]
            full_metrics = region_metrics["full_valid_rd_mixed_production_input"]
            outside_metrics = region_metrics["outside_csi_band_channel2_path"]
            if band_metrics.get("valid_cells") != expected_valid_cells:
                raise ValueError(f"regional clutter-band cell count mismatch: {block_id}/{condition}")
            if full_metrics.get("valid_cells") != expected_full_cells:
                raise ValueError(f"full RD cell count mismatch: {block_id}/{condition}")
            if full_metrics["valid_cells"] != (
                    band_metrics["valid_cells"] + outside_metrics["valid_cells"]):
                raise ValueError(f"full and band/outside supports do not partition: {block_id}/{condition}")
            if not math.isclose(band_metrics["common_channel1_reference_CA_dB"],
                                float(summary["uniform_channel1_reference_CA_dB"]),
                                rel_tol=1e-9, abs_tol=1e-8):
                raise ValueError(f"regional and original common-reference CA mismatch: {block_id}/{condition}")
            histogram = regional.get("csi_band_residual_histogram", {})
            histogram_total = (sum(histogram.get("counts", [])) +
                               int(histogram.get("underflow_count_below_min_dB", -1)) +
                               int(histogram.get("overflow_count_above_max_dB", -1)))
            if histogram_total != expected_valid_cells:
                raise ValueError(f"residual histogram does not cover all clutter-band cells: {block_id}/{condition}")
            expected_top_counts = {
                "csi_band_common_channel1_top_10pct": math.ceil(expected_valid_cells * 0.10),
                "csi_band_common_channel1_top_1pct": math.ceil(expected_valid_cells * 0.01),
                "csi_band_common_channel1_top_0p1pct": math.ceil(expected_valid_cells * 0.001),
            }
            for name, expected_count in expected_top_counts.items():
                if region_metrics[name].get("valid_cells") != expected_count:
                    raise ValueError(f"common-reference top-mask size mismatch: {block_id}/{condition}/{name}")
            channel1_reference_by_block[block_id].append(tuple(
                float(band_metrics["channel1_reference_power"][key])
                for key in ("mean", "median", "p90", "p95", "p99")
            ))

            expected_ca = db_ratio(
                float(summary["uniform_channel1_reference_power"]["mean"]),
                float(summary["csi_output_power"]["mean"]),
            )
            if not math.isclose(expected_ca, float(summary["uniform_channel1_reference_CA_dB"]),
                                rel_tol=1e-9, abs_tol=1e-8):
                raise ValueError(f"common-reference CA does not reconcile: {block_id}/{condition}")
            cases.append({
                "block_id": block_id,
                "capture": str(selected_block["capture"]),
                "cycle_index": int(selected_block["cycle_index"]),
                "wave_position": int(selected_block["wave_position"]),
                "condition": condition,
                "amplitude_method": condition_fields(condition)[0],
                "delay_method": condition_fields(condition)[1],
                "calib_coef": float(attempt["condition"]["calib_coef"]),
                "delay_ns": float(attempt["condition"]["delay_ns"]),
                "csi_cancellation_mode": attempt["condition"]["csi_cancellation_mode"],
                "valid_cells": int(summary["valid_cells"]),
                "uniform_channel1_reference_CA_dB": float(summary["uniform_channel1_reference_CA_dB"]),
                "channel1_mean_power": float(summary["uniform_channel1_reference_power"]["mean"]),
                "channel1_median_power": float(summary["uniform_channel1_reference_power"]["median"]),
                "channel1_p90_power": float(summary["uniform_channel1_reference_power"]["p90"]),
                "channel1_p95_power": float(summary["uniform_channel1_reference_power"]["p95"]),
                "channel1_p99_power": float(summary["uniform_channel1_reference_power"]["p99"]),
                "channel2_compensated_mean_power": float(summary["compensated_channel2_power"]["mean"]),
                "output_mean_power": float(summary["csi_output_power"]["mean"]),
                "output_median_power": float(summary["csi_output_power"]["median"]),
                "output_p90_power": float(summary["csi_output_power"]["p90"]),
                "output_p95_power": float(summary["csi_output_power"]["p95"]),
                "output_p99_power": float(summary["csi_output_power"]["p99"]),
                "candidate_detection_count": int(summary["candidate_detection_count"]),
                "tap_CA_debug_roi_method_specific_before_dB": float(debug["CA_ROI_dB"]),
                "tap_phase_coherence": float(debug["phase_model_weighted_coherence"]),
                "tap_phase_rmse_rad": float(debug["phase_model_weighted_circular_rmse_rad"]),
                "tap_CA_top1pct_method_specific_mask_dB": next(
                    float(row["CA_ROI_dB"]) for row in tap_rows
                    if row["roi_name"] == "clutter_band_strong_power_top1pct"
                ),
                "input_sha256": attempt["input_sha256"],
                "runtime_xml_sha256": attempt["runtime_xml_sha256"],
                "binary_sha256": attempt["binary_sha256"],
                "source_git_commit": attempt["source_identity"]["git_commit"],
                "run_id": debug["run_id"],
                "roi_row_start": roi_start,
                "roi_row_end_inclusive": roi_end,
                "roi_range_start": range_start,
                "roi_range_end_inclusive": range_end,
                "csi_before_definition": roi_definition["before_definition"],
                "runtime_output_dir": str(output_dir),
                "stdout_stderr_log": attempt["stdout_stderr_log"],
                "regional_metrics": regional,
            })

        if seen != expected_conditions:
            raise ValueError(f"condition matrix incomplete for block {block_id}: {seen}")
        if len(input_hashes_by_block[block_id]) != 1:
            raise ValueError(f"paired conditions do not share one input block: {block_id}")
        if len(roi_geometry_by_block[block_id]) != 1:
            raise ValueError(f"paired conditions use different runtime ROI geometry: {block_id}")
        if len(valid_geometry_by_block[block_id]) != 1:
            raise ValueError(f"paired conditions use different full-valid geometry: {block_id}")
        references = channel1_reference_by_block[block_id]
        if any(not math.isclose(a, b, rel_tol=1e-7, abs_tol=1e-6)
               for first in references for other in references
               for a, b in zip(first, other)):
            raise ValueError(f"channel-1 common reference changes across conditions: {block_id}")

    if len(cases) != EXPECTED_BLOCKS * EXPECTED_CASES_PER_BLOCK:
        raise ValueError(f"expected 216 cases, found {len(cases)}")
    if len({row["block_id"] for row in cases}) != EXPECTED_BLOCKS:
        raise ValueError("block IDs are not unique")
    return matrix, cases, block_metadata


def aggregate_methods(cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
    output = []
    by_condition: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in cases:
        by_condition[row["condition"]].append(row)
    for condition in CONDITIONS:
        rows = by_condition[condition]
        values = [float(row["uniform_channel1_reference_CA_dB"]) for row in rows]
        output.append({
            "condition": condition,
            "n_blocks": len(rows),
            "mean_common_CA_dB": statistics.mean(values),
            "median_common_CA_dB": statistics.median(values),
            "sd_across_blocks_dB": statistics.stdev(values),
            "min_common_CA_dB": min(values),
            "max_common_CA_dB": max(values),
            "mean_candidate_detections_per_case": statistics.mean(
                row["candidate_detection_count"] for row in rows
            ),
            "total_candidate_detections": sum(row["candidate_detection_count"] for row in rows),
            "blocks_with_candidates": sum(row["candidate_detection_count"] > 0 for row in rows),
            "sample_unit_note": "18 paired blocks across 3 captures; descriptive, not 18 independent seeds",
        })
        for region in REGIONAL_NAMES:
            regional_values = [
                float(row["regional_metrics"]["region_metrics"][region][
                    "common_channel1_reference_CA_dB"
                ])
                for row in rows
            ]
            output[-1][f"n_blocks_{region}"] = len(regional_values)
            output[-1][f"mean_CA_{region}_dB"] = statistics.mean(regional_values)
            output[-1][f"median_CA_{region}_dB"] = statistics.median(regional_values)
            output[-1][f"sd_CA_{region}_dB"] = statistics.stdev(regional_values)
            output[-1][f"min_CA_{region}_dB"] = min(regional_values)
            output[-1][f"max_CA_{region}_dB"] = max(regional_values)
    return output


def regional_power_rows(cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    power_statistics = ("mean", "median", "p90", "p95", "p99")
    ratio_statistics = ("median", "p90", "p95", "p99", "min", "max")
    for case in cases:
        metrics = case["regional_metrics"]["region_metrics"]
        for region in REGIONAL_NAMES:
            item = metrics[region]
            row: dict[str, Any] = {
                "block_id": case["block_id"], "capture": case["capture"],
                "cycle_index": case["cycle_index"], "wave_position": case["wave_position"],
                "condition": case["condition"], "amplitude_method": case["amplitude_method"],
                "delay_method": case["delay_method"], "region": region,
                "valid_cells": int(item["valid_cells"]),
                "common_channel1_reference_CA_dB": float(item["common_channel1_reference_CA_dB"]),
                "output_cells_at_or_above_common_channel1_p99_power": int(
                    item["output_cells_at_or_above_common_channel1_p99_power"]
                ),
                "population_definition": (
                    "common channel-1 reference mask per block; repeated across paired conditions"
                ),
            }
            for source, prefix in (
                ("channel1_reference_power", "channel1_reference"),
                ("channel2_compensated_power", "channel2_compensated"),
                ("production_output_power", "production_output"),
            ):
                for statistic in power_statistics:
                    row[f"{prefix}_{statistic}_power"] = float(item[source][statistic])
            for statistic in ratio_statistics:
                row[f"output_to_channel1_ratio_{statistic}_dB"] = float(
                    item["output_to_channel1_cell_ratio_dB"][statistic]
                )
            rows.append(row)
    return rows


def pool_residual_ratio_ccdf(cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_condition: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for case in cases:
        by_condition[case["condition"]].append(case)
    rows: list[dict[str, Any]] = []
    for condition in CONDITIONS:
        members = by_condition[condition]
        if not members:
            continue
        histogram_rows = [
            case["regional_metrics"]["csi_band_residual_histogram"] for case in members
        ]
        edges = list(histogram_rows[0]["bin_edges_dB"])
        counts = [0] * (len(edges) - 1)
        underflow = overflow = zero_outputs = total_cells = 0
        quantity = histogram_rows[0]["quantity"]
        for histogram in histogram_rows:
            if histogram.get("bin_edges_dB") != edges:
                raise ValueError(f"residual histogram bins differ within {condition}")
            if histogram.get("quantity") != quantity:
                raise ValueError(f"residual histogram quantities differ within {condition}")
            local_counts = histogram.get("counts", [])
            if len(local_counts) != len(counts):
                raise ValueError(f"residual histogram count length is invalid in {condition}")
            for index, value in enumerate(local_counts):
                counts[index] += int(value)
            underflow += int(histogram.get("underflow_count_below_min_dB", 0))
            overflow += int(histogram.get("overflow_count_above_max_dB", 0))
            zero_outputs += int(histogram.get("zero_output_count", 0))
        total_cells = sum(counts) + underflow + overflow
        if total_cells <= 0:
            raise ValueError(f"residual histogram has no cells in {condition}")
        n_blocks = len({case["block_id"] for case in members})
        for index, threshold in enumerate(edges[:-1]):
            at_or_above = sum(counts[index:]) + overflow
            if index == 0:
                at_or_above += underflow
            rows.append({
                "condition": condition,
                "threshold_dB": float(threshold),
                "empirical_ccdf": at_or_above / total_cells,
                "cells_at_or_above_threshold": at_or_above,
                "pooled_cells": total_cells,
                "n_paired_blocks": n_blocks,
                "zero_output_cells_subset_of_underflow": zero_outputs,
                "quantity": quantity,
                "ccdf_definition": (
                    "binned approximation at each lower bin edge; overflow included; "
                    "underflow included at minimum edge only"
                ),
                "independent_trial_interpretation": "not applicable; cells are spatially correlated",
            })
    return rows


def portable_case_rows(cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for case in cases:
        block_id, condition = case["block_id"], case["condition"]
        prefix = f"evidence/evaluation03/cases/{block_id}/{condition}/"
        attempt_prefix = prefix + "attempt_001/"
        output_dir = Path(case["runtime_output_dir"])
        tap_dirs = list(output_dir.glob("csi_metrics/*"))
        if len(tap_dirs) != 1:
            raise ValueError(f"expected one CSI evidence directory for {block_id}/{condition}")
        tap_rel = tap_dirs[0].relative_to(output_dir).as_posix()
        wave = int(case["wave_position"])
        detection_name = f"detection_results_GMTI{wave:02d}.csv"
        if not (output_dir / detection_name).is_file():
            detection_name = "detection_results.csv"
        row = {key: value for key, value in case.items()
               if key not in {"runtime_output_dir", "stdout_stderr_log", "regional_metrics"}}
        row.update({
            "case_manifest_member": prefix + "case_manifest.json",
            "runtime_xml_member": attempt_prefix + "runtime.xml",
            "compact_metrics_member": attempt_prefix + "compact_metrics.json",
            "stdout_stderr_log_member": attempt_prefix + "stdout_stderr.log",
            "run_manifest_member": attempt_prefix + "out/run_manifest.json",
            "runtime_config_dump_member": attempt_prefix + "out/runtime_config_dump.json",
            "timing_metrics_member": attempt_prefix + "out/timing_metrics.csv",
            "csi_tap_summary_member": attempt_prefix + f"out/{tap_rel}/csi_metric_tap_summary.csv",
            "csi_roi_manifest_member": attempt_prefix + f"out/{tap_rel}/csi_roi_manifest.csv",
            "csi_coherence_metrics_member": attempt_prefix + f"out/{tap_rel}/csi_coherence_metrics.csv",
            "detection_results_member": attempt_prefix + f"out/{detection_name}",
        })
        rows.append(row)
    return rows


def paired_effects(cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
    values = {(row["block_id"], row["condition"]): row for row in cases}
    blocks = sorted({row["block_id"] for row in cases})
    output = []
    for block in blocks:
        for amp_index in range(4):
            base = values[(block, f"A{amp_index}D0")]
            for delay_index in (1, 2):
                other = values[(block, f"A{amp_index}D{delay_index}")]
                output.append({
                    "block_id": block, "comparison": f"A{amp_index}D{delay_index}-A{amp_index}D0",
                    "metric": "common_channel1_reference_CA_dB",
                    "delta_dB": other["uniform_channel1_reference_CA_dB"] - base["uniform_channel1_reference_CA_dB"],
                })
        for delay_index in range(3):
            for higher, lower in ((1, 0), (2, 0), (2, 1), (3, 0)):
                lhs = values[(block, f"A{higher}D{delay_index}")]
                rhs = values[(block, f"A{lower}D{delay_index}")]
                output.append({
                    "block_id": block,
                    "comparison": f"A{higher}D{delay_index}-A{lower}D{delay_index}",
                    "metric": "common_channel1_reference_CA_dB",
                    "delta_dB": lhs["uniform_channel1_reference_CA_dB"] - rhs["uniform_channel1_reference_CA_dB"],
                })
    return output


def summarize_paired(effects: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[str, list[float]] = defaultdict(list)
    for row in effects:
        grouped[row["comparison"]].append(float(row["delta_dB"]))
    return [{
        "comparison": key,
        "n_paired_blocks": len(values),
        "mean_delta_dB": statistics.mean(values),
        "median_delta_dB": statistics.median(values),
        "positive_block_count": sum(value > 0 for value in values),
        "negative_block_count": sum(value < 0 for value in values),
        "zero_block_count": sum(value == 0 for value in values),
        "sd_across_blocks_dB": statistics.stdev(values),
        "interpretation": "descriptive paired block differences; no inferential significance claim",
    } for key, values in sorted(grouped.items())]


def load_tap_rows(cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows = []
    for case in cases:
        path = Path(case["runtime_output_dir"])
        tap = next(path.glob("csi_metrics/*/csi_metric_tap_summary.csv"))
        for row in read_csv(tap):
            rows.append({
                "block_id": case["block_id"], "condition": case["condition"],
                "amplitude_method": case["amplitude_method"],
                "delay_method": case["delay_method"],
                "roi_name": row["roi_name"], "valid_cells": int(row["valid_cells"]),
                "before_mean_power": float(row["before_mean_power"]),
                "after_mean_power": float(row["after_mean_power"]),
                "CA_ROI_dB": float(row["CA_ROI_dB"]),
                "selection_status": row["status"],
                "cross_method_comparability": "method-specific before_power selection; supplemental only",
            })
    return rows


def build_detection_table(cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
    candidates = []
    for case in cases:
        output_dir = Path(case["runtime_output_dir"])
        path = output_dir / f"detection_results_GMTI{case['wave_position']:02d}.csv"
        if not path.is_file():
            path = output_dir / "detection_results.csv"
        for detection in read_csv(path):
            if not detection.get("det_id"):
                continue
            candidates.append({
                "block_id": case["block_id"], "capture": case["capture"],
                "cycle_index": case["cycle_index"], "wave_position": case["wave_position"],
                "condition": case["condition"], "range_m": detection.get("range_m", ""),
                "theta_cmd_deg": detection.get("theta_cmd_deg", ""),
                "radial_velocity_mps": detection.get("radial_velocity_mps", ""),
                "power": detection.get("power", ""),
                "target_id": detection.get("target_id", ""),
                "target_truth_available": bool(detection.get("target_e_truth") or detection.get("v_radial_truth_mps")),
                "classification": "unconfirmed candidate; not counted as false alarm",
                "det_id": detection.get("det_id", ""),
            })
    return candidates


def load_representative(representative_root: Path, block_id: str) -> tuple[dict[str, Any], dict[str, np.ndarray], dict[str, Any]]:
    block_dir = representative_root / "cases" / block_id
    rep_matrix = read_json(representative_root / "matrix_manifest.json")
    if rep_matrix.get("design_version") != EXPECTED_DESIGN:
        raise ValueError("representative replay does not use corrected R24 design")
    arrays: dict[str, np.ndarray] = {}
    paths: dict[str, dict[str, Path]] = {}
    roi_manifest: dict[str, dict[str, str]] = {}
    summaries: dict[str, dict[str, str]] = {}
    for condition in CONDITIONS:
        case_manifest = read_json(block_dir / condition / "case_manifest.json")
        if case_manifest.get("status") != "COMPLETED":
            raise ValueError(f"representative case incomplete: {condition}")
        attempt = case_manifest["attempts"][-1]
        output_dir = Path(attempt["runtime_output_dir"])
        tap_dir = next(output_dir.glob("csi_metrics/*"))
        roi_manifest[condition] = read_csv(tap_dir / "csi_roi_manifest.csv")[0]
        tap_rows = read_csv(tap_dir / "csi_metric_tap_summary.csv")
        summaries[condition] = next(row for row in tap_rows if row["roi_name"] == "debug_roi")
        maps = {}
        for key, suffix in (("channel1", "channel1_power"), ("channel2", "channel2_power"),
                            ("before", "before_power"), ("after", "after_power"),
                            ("coherence", "coherence_abs"), ("phase_residual", "phase_model_residual_rad")):
            candidates = list(tap_dir.glob(f"period*_beam[0-9][0-9][0-9]_{suffix}.npy"))
            if len(candidates) != 1:
                raise ValueError(f"expected one {suffix} map in representative case {condition}")
            maps[key] = np.load(candidates[0], mmap_mode="r")
        if not np.all(np.isfinite(maps["channel1"])):
            raise ValueError(f"non-finite common channel1 map in {condition}")
        arrays[f"after_{condition}"] = np.asarray(maps["after"], dtype=np.float32)
        arrays[f"coherence_{condition}"] = np.asarray(maps["coherence"], dtype=np.float32)
        if condition.startswith("A3"):
            arrays[f"before_{condition}"] = np.asarray(maps["before"], dtype=np.float32)
        if condition == "A0D0":
            arrays["channel1_power"] = np.asarray(maps["channel1"], dtype=np.float32)
            arrays["channel2_power_raw"] = np.asarray(maps["channel2"], dtype=np.float32)
            arrays["phase_model_residual_rad_A0D0"] = np.asarray(maps["phase_residual"], dtype=np.float32)
            range_map = list(tap_dir.glob("period*_range_axis_m.npy"))
            doppler_map = list(tap_dir.glob("period*_fa_axis_hz.npy"))
            if len(range_map) != 1 or len(doppler_map) != 1:
                raise ValueError("representative range/Doppler axes are missing")
            arrays["range_axis_m"] = np.load(range_map[0])
            arrays["doppler_axis_hz"] = np.load(doppler_map[0])
        paths[condition] = {"tap_dir": tap_dir, "output_dir": output_dir}

    channel1 = arrays["channel1_power"]
    if any(arrays[f"after_{condition}"].shape != channel1.shape for condition in CONDITIONS):
        raise ValueError("representative map dimensions differ across conditions")
    base_manifest = roi_manifest["A0D0"]
    row_start, row_end = int(base_manifest["debug_roi_az_st"]), int(base_manifest["debug_roi_az_ed"])
    col_start, col_end = int(base_manifest["debug_roi_rg_st"]), int(base_manifest["debug_roi_rg_ed"])
    if any((int(item["debug_roi_az_st"]), int(item["debug_roi_az_ed"]),
            int(item["debug_roi_rg_st"]), int(item["debug_roi_rg_ed"])) !=
           (row_start, row_end, col_start, col_end) for item in roi_manifest.values()):
        raise ValueError("representative ROI differs by condition")
    band = np.zeros(channel1.shape, dtype=bool)
    band[row_start:row_end + 1, col_start:col_end + 1] = True
    valid = np.isfinite(arrays["coherence_A0D0"]) & band
    expected_valid = (row_end - row_start + 1) * (col_end - col_start + 1)
    if int(valid.sum()) != expected_valid:
        raise ValueError(f"representative common mask has {int(valid.sum())}, expected {expected_valid}")
    for condition in CONDITIONS:
        if not np.all(np.isfinite(arrays[f"after_{condition}"][band])):
            raise ValueError(f"non-finite CSI output in representative ROI: {condition}")
        if not np.all(np.isfinite(arrays[f"coherence_{condition}"][band])):
            raise ValueError(f"non-finite coherence in representative ROI: {condition}")
    peak_flat = np.argmax(np.where(valid, channel1, -np.inf))
    peak_row, peak_col = np.unravel_index(int(peak_flat), channel1.shape)
    a2_block = read_json(representative_root / "blocks" / f"{block_id}.json")
    calibration_window = [int(a2_block["a2_estimators"]["window_start"]),
                          int(a2_block["a2_estimators"]["window_end_exclusive"])]
    if calibration_window[0] < 2048 or calibration_window[1] > 3072:
        raise ValueError("representative A2 window is not disjoint from the frozen CSI range")

    local_target = np.zeros(channel1.shape, dtype=bool)
    local_target[max(0, peak_row - 2):peak_row + 3,
                 max(0, peak_col - 2):peak_col + 3] = True
    local_target &= valid
    guard = np.zeros(channel1.shape, dtype=bool)
    guard[max(0, peak_row - 4):peak_row + 5,
          max(0, peak_col - 4):peak_col + 5] = True
    background = np.zeros(channel1.shape, dtype=bool)
    background[max(row_start, peak_row - 16):min(row_end + 1, peak_row + 17),
               max(col_start, peak_col - 20):min(col_end + 1, peak_col + 21)] = True
    background &= valid & ~guard
    if not local_target.any() or int(background.sum()) < 20:
        raise ValueError("representative local peak/background masks are not evaluable")
    arrays["common_clutter_band_mask"] = band
    arrays["common_valid_mask"] = valid
    arrays["fixed_local_peak_mask"] = local_target
    arrays["local_background_ring_mask"] = background
    arrays["fixed_top10_mask"] = _top_mask(channel1, valid, 0.90)
    arrays["fixed_top1_mask"] = _top_mask(channel1, valid, 0.99)
    arrays["fixed_top0p1_mask"] = _top_mask(channel1, valid, 0.999)
    details = {
        "block_id": block_id, "peak_row": int(peak_row), "peak_col": int(peak_col),
        "peak_range_m": float(arrays["range_axis_m"][peak_col]),
        "peak_doppler_hz": float(arrays["doppler_axis_hz"][peak_row]),
        "peak_channel1_power": float(channel1[peak_row, peak_col]),
        "clutter_band_row_start": row_start, "clutter_band_row_end_inclusive": row_end,
        "range_col_start": col_start, "range_col_end_inclusive": col_end,
        "calibration_window_samples": calibration_window,
        "evaluation_peak_range_bin_outside_a2_window": not (calibration_window[0] <= peak_col < calibration_window[1]),
        "target_patch_definition": "fixed 5x5 cells centered on A0D0 common channel1-power peak, clipped to valid clutter-band ROI",
        "background_ring_definition": "same ROI, +/-16 Doppler rows and +/-20 range bins, excluding +/-4-bin guard box",
        "background_is_noise_measurement": False,
        "noise_and_CCR_status": "NOT_EVALUABLE: no independently validated noise-only region/calibration",
        "roi_manifest": {
            key: base_manifest[key] for key in (
                "roi_name", "run_id", "period", "beam", "rows", "cols",
                "rg_st", "rg_ed", "common_valid_row_count",
                "debug_roi_az_st", "debug_roi_az_ed",
                "debug_roi_rg_st", "debug_roi_rg_ed", "before_definition",
            ) if key in base_manifest
        },
    }
    return details, arrays, {"paths": paths, "summaries": summaries, "roi_manifests": roi_manifest,
                             "a2_block": a2_block}


def _top_mask(reference: np.ndarray, valid: np.ndarray, quantile: float) -> np.ndarray:
    cells = reference[valid]
    threshold = float(np.quantile(cells, quantile))
    return valid & (reference >= threshold)


def representative_metrics(details: dict[str, Any], arrays: dict[str, np.ndarray],
                           case_summaries: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    channel1 = arrays["channel1_power"]
    masks = {"full_clutter_band": arrays["common_valid_mask"],
             "common_top10pct": arrays["fixed_top10_mask"],
             "common_top1pct": arrays["fixed_top1_mask"],
             "common_top0p1pct": arrays["fixed_top0p1_mask"],
             "fixed_peak_patch": arrays["fixed_local_peak_mask"],
             "local_background_ring": arrays["local_background_ring_mask"]}
    rows = []
    for condition in CONDITIONS:
        c1 = channel1
        coef = float(case_summaries[condition]["calib_coef"])
        c2_comp = arrays["channel2_power_raw"] if condition == "A0D0" else None
        if c2_comp is None:
            c2_comp = case_summaries[condition]["_channel2_map"]
        c2_raw = np.asarray(c2_comp, dtype=np.float64) / (coef * coef)
        after = arrays[f"after_{condition}"]
        for region, mask in masks.items():
            p1 = float(np.mean(c1[mask], dtype=np.float64))
            p2 = float(np.mean(c2_raw[mask], dtype=np.float64))
            po = float(np.mean(after[mask], dtype=np.float64))
            result = {
                "block_id": details["block_id"], "condition": condition,
                "region": region, "cell_count": int(mask.sum()),
                "channel1_input_mean_power": p1, "channel2_raw_mean_power": p2,
                "csi_output_mean_power": po,
                "common_channel1_reference_CA_dB": db_ratio(p1, po),
                "channel1_to_channel2_power_ratio_dB": db_ratio(p1, p2),
                "coherence_mean": float(np.nanmean(arrays[f"coherence_{condition}"][mask])),
                "phase_residual_median_abs_rad": float(np.nanmedian(np.abs(
                    arrays["phase_model_residual_rad_A0D0"][mask]
                ))),
                "background_proxy_status": "local scattering/background mixture; not measured thermal noise",
            }
            if condition.startswith("A3"):
                before = arrays[f"before_{condition}"]
                before_mean = float(np.mean(before[mask], dtype=np.float64))
                result.update({f"A3_{key}": value for key, value in
                               a3_power_decomposition(p1, before_mean, po).items()})
            rows.append(result)
    return rows


def representative_case_summaries(rep_root: Path, block_id: str) -> dict[str, dict[str, Any]]:
    out = {}
    for condition in CONDITIONS:
        manifest = read_json(rep_root / "cases" / block_id / condition / "case_manifest.json")
        attempt = manifest["attempts"][-1]
        out[condition] = {
            "calib_coef": float(attempt["condition"]["calib_coef"]),
            "delay_ns": float(attempt["condition"]["delay_ns"]),
            "output_dir": attempt["runtime_output_dir"],
        }
        tap_dir = next(Path(attempt["runtime_output_dir"]).glob("csi_metrics/*"))
        path = next(tap_dir.glob("period*_beam*_channel2_power.npy"))
        out[condition]["_channel2_map"] = np.load(path, mmap_mode="r")
    return out


def plot_signal_chain(path: Path) -> None:
    fig, ax = plt.subplots(figsize=(13, 3.2))
    ax.set_axis_off()
    boxes = [
        (0.02, "Four-channel\nprotocol IQ"), (0.18, "Pulse compression\n+ fractional delay"),
        (0.37, "Amplitude calibration\nA0–A3"), (0.56, "P38 phase alignment\n+ CSI cancellation"),
        (0.76, "CFAR candidate\ndetections"), (0.91, "R24 metrics\nCA / local ROI"),
    ]
    for x, label in boxes:
        ax.add_patch(plt.Rectangle((x, 0.34), 0.13, 0.34, facecolor="#EEF3F8",
                                   edgecolor="#355C7D", linewidth=1.6, transform=ax.transAxes))
        ax.text(x + 0.065, 0.51, label, ha="center", va="center", fontsize=9,
                transform=ax.transAxes)
    for (x1, _), (x2, _) in zip(boxes[:-1], boxes[1:]):
        ax.annotate("", xy=(x2 - 0.012, 0.51), xytext=(x1 + 0.142, 0.51),
                    xycoords=ax.transAxes, textcoords=ax.transAxes,
                    arrowprops={"arrowstyle": "->", "lw": 1.4, "color": "#52616B"})
    ax.text(0.5, 0.12, "Same raw 256-PRT block, fixed P38/CFAR settings, 4 amplitude × 3 delay conditions",
            ha="center", fontsize=10, color="#333333", transform=ax.transAxes)
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_rd_maps(path: Path, arrays: dict[str, np.ndarray], details: dict[str, Any]) -> None:
    c1 = arrays["channel1_power"].astype(np.float64)
    range_axis = arrays["range_axis_m"]
    doppler_axis = arrays["doppler_axis_hz"]
    eps = max(float(np.nanmax(c1)) * 1e-12, 1e-12)
    fig, axes = plt.subplots(4, 3, figsize=(14, 13), sharex=True, sharey=True)
    image = None
    for ax, condition in zip(axes.flat, CONDITIONS):
        after = arrays[f"after_{condition}"].astype(np.float64)
        ca = 10 * np.log10(np.maximum(c1, eps) / np.maximum(after, eps))
        image = ax.imshow(ca, origin="lower", aspect="auto",
                          extent=(range_axis[0], range_axis[-1], doppler_axis[0], doppler_axis[-1]),
                          cmap="viridis", vmin=-10, vmax=30)
        ax.set_title(condition, fontsize=10)
        ax.axhline(float(doppler_axis[details["peak_row"]]), color="white", alpha=0.55,
                   linestyle=":", linewidth=0.6)
    fig.supxlabel("Range (m)")
    fig.supylabel("Doppler frequency (Hz)")
    fig.suptitle("Representative block: output power reduction vs common channel-1 reference (dB)")
    fig.colorbar(image, ax=axes, label="10 log10(Pch1 / Poutput), dB", shrink=0.84)
    fig.tight_layout(rect=(0.02, 0.02, 0.94, 0.95))
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_local_peak(path: Path, arrays: dict[str, np.ndarray], details: dict[str, Any]) -> None:
    row, col = details["peak_row"], details["peak_col"]
    r0, r1 = max(0, row - 8), min(arrays["channel1_power"].shape[0], row + 9)
    c0, c1 = max(0, col - 18), min(arrays["channel1_power"].shape[1], col + 19)
    common_peak = float(arrays["channel1_power"][row, col])
    fig, axes = plt.subplots(4, 3, figsize=(14, 12), sharex=True, sharey=True)
    image = None
    for ax, condition in zip(axes.flat, CONDITIONS):
        value = arrays[f"after_{condition}"][r0:r1, c0:c1].astype(np.float64)
        image = ax.imshow(10 * np.log10(np.maximum(value, 1e-12) / common_peak),
                          origin="lower", aspect="auto", cmap="magma", vmin=-50, vmax=0)
        ax.set_title(condition, fontsize=10)
        ax.axhline(row - r0, color="white", alpha=0.5, linewidth=0.6)
        ax.axvline(col - c0, color="white", alpha=0.5, linewidth=0.6)
    fig.supxlabel("Range bin (fixed coordinates)")
    fig.supylabel("Doppler row (fixed coordinates)")
    fig.suptitle("Same 5×5 peak patch in every condition; output power relative to common input peak")
    fig.colorbar(image, ax=axes, label="10 log10(Poutput / Pch1 peak), dB", shrink=0.84)
    fig.tight_layout(rect=(0.02, 0.02, 0.94, 0.95))
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_peak_slices(path: Path, arrays: dict[str, np.ndarray], details: dict[str, Any]) -> None:
    row, col = details["peak_row"], details["peak_col"]
    c1 = arrays["channel1_power"].astype(np.float64)
    ref = float(c1[row, col])
    cols = np.arange(max(0, col - 30), min(c1.shape[1], col + 31))
    rows = np.arange(max(0, row - 12), min(c1.shape[0], row + 13))
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    axes[0].plot(cols, 10 * np.log10(np.maximum(c1[row, cols], 1e-12) / ref),
                 color="black", linewidth=2.2, label="Channel 1 input")
    axes[1].plot(rows, 10 * np.log10(np.maximum(c1[rows, col], 1e-12) / ref),
                 color="black", linewidth=2.2, label="Channel 1 input")
    for ai in range(4):
        for di in range(3):
            condition = f"A{ai}D{di}"
            after = arrays[f"after_{condition}"].astype(np.float64)
            style = {"D0": "-", "D1": "--", "D2": ":"}[f"D{di}"]
            label = condition
            axes[0].plot(cols, 10 * np.log10(np.maximum(after[row, cols], 1e-12) / ref),
                         color=COLORS_AMP[ai], linestyle=style, linewidth=1.1, label=label)
            axes[1].plot(rows, 10 * np.log10(np.maximum(after[rows, col], 1e-12) / ref),
                         color=COLORS_AMP[ai], linestyle=style, linewidth=1.1, label=label)
    axes[0].set_xlabel("Range bin"); axes[0].set_ylabel("Power relative to channel-1 peak (dB)")
    axes[1].set_xlabel("Doppler row"); axes[1].set_ylabel("Power relative to channel-1 peak (dB)")
    axes[0].set_title("Range cut at selected peak Doppler")
    axes[1].set_title("Doppler cut at selected peak range")
    axes[0].grid(alpha=0.2); axes[1].grid(alpha=0.2)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=7, bbox_to_anchor=(0.5, -0.04), fontsize=8)
    fig.suptitle("Fixed coordinates and shared reference scale")
    fig.tight_layout(rect=(0, 0.09, 1, 0.92))
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_ca_heatmap(path: Path, summary: list[dict[str, Any]]) -> None:
    lookup = {row["condition"]: row["mean_common_CA_dB"] for row in summary}
    data = np.array([[lookup[f"A{a}D{d}"] for d in range(3)] for a in range(4)])
    fig, ax = plt.subplots(figsize=(7.4, 5.2))
    image = ax.imshow(data, cmap="viridis", aspect="auto", vmin=0, vmax=16)
    ax.set_xticks(range(3), ["D0", "D1", "D2"])
    ax.set_yticks(range(4), ["A0", "A1", "A2", "A3"])
    ax.set_xlabel("Delay compensation")
    ax.set_ylabel("Amplitude compensation")
    ax.set_title("Mean common-reference CA across 18 paired blocks")
    for a in range(4):
        for d in range(3):
            ax.text(d, a, f"{data[a,d]:.2f} dB", ha="center", va="center",
                    color="white" if data[a, d] < 12 else "black", fontsize=10)
    fig.colorbar(image, ax=ax, label="Mean 10 log10(Pch1 / Poutput), dB")
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_ca_distributions(path: Path, cases: list[dict[str, Any]]) -> None:
    values = [[row["uniform_channel1_reference_CA_dB"] for row in cases
               if row["condition"] == condition] for condition in CONDITIONS]
    fig, ax = plt.subplots(figsize=(13, 5.4))
    bp = ax.boxplot(values, patch_artist=True, showmeans=True,
                    meanprops={"marker": "D", "markerfacecolor": "white", "markeredgecolor": "black"})
    for index, patch in enumerate(bp["boxes"]):
        patch.set_facecolor(COLORS_AMP[index // 3])
        patch.set_alpha(0.75)
    ax.set_xticks(range(1, 13), CONDITIONS)
    ax.set_ylabel("Common-reference CA in selected clutter-band ROI (dB)")
    ax.set_title("Block-level CA distributions (18 paired blocks; descriptive spread)")
    ax.grid(axis="y", alpha=0.2)
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_ccdf(path: Path, pooled_rows: list[dict[str, Any]]) -> None:
    by_condition: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in pooled_rows:
        by_condition[row["condition"]].append(row)
    fig, ax = plt.subplots(figsize=(9, 6))
    for ai in range(4):
        for di in range(3):
            condition = f"A{ai}D{di}"
            rows = by_condition[condition]
            x = [float(row["threshold_dB"]) for row in rows]
            y = [float(row["empirical_ccdf"]) for row in rows]
            floor = 1.0 / int(rows[0]["pooled_cells"])
            ax.step(x, np.maximum(y, floor), where="post",
                    color=COLORS_AMP[ai], linestyle={0: "-", 1: "--", 2: ":"}[di],
                    linewidth=1.25, label=condition)
    ax.set_yscale("log")
    ax.set_xlabel("Output / common channel-1 cell power (dB; 0.5 dB binned)")
    ax.set_ylabel("Pooled cell-level empirical CCDF")
    ax.set_title("CSI-band residual ratio pooled across 18 paired blocks")
    ax.text(0.01, 0.02,
            "Cells are spatially correlated; curve floor is 1/N for log display only.",
            transform=ax.transAxes, fontsize=8, va="bottom")
    ax.grid(alpha=0.2, which="both")
    ax.legend(ncol=4, fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_candidates(path: Path, candidates: list[dict[str, Any]]) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(11, 8), sharex=True, sharey=True)
    for ai, ax in enumerate(axes.flat):
        for di in range(3):
            condition = f"A{ai}D{di}"
            rows = [row for row in candidates if row["condition"] == condition]
            if not rows:
                continue
            ax.scatter([float(row["range_m"]) for row in rows],
                       [float(row["theta_cmd_deg"]) for row in rows],
                       s=12, alpha=0.5, color=COLORS_DELAY[f"D{di}"],
                       label=f"D{di}: {len(rows)}")
        ax.set_title(f"A{ai}: unconfirmed candidates")
        ax.grid(alpha=0.15)
        ax.legend(fontsize=8)
    for ax in axes[-1]:
        ax.set_xlabel("Reported range (m)")
    for ax in axes[:, 0]:
        ax.set_ylabel("Commanded azimuth (deg)")
    fig.suptitle("CFAR candidate locations; not a false-alarm map (no verified truth labels)")
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_candidate_counts(path: Path, summary: list[dict[str, Any]]) -> None:
    fig, ax = plt.subplots(figsize=(11, 5))
    vals = [row["total_candidate_detections"] for row in summary]
    bars = ax.bar(range(len(CONDITIONS)), vals,
                  color=[COLORS_AMP[i // 3] for i in range(12)])
    ax.set_xticks(range(12), CONDITIONS)
    ax.set_ylabel("Candidate detection rows across 18 blocks")
    ax.set_title("Unconfirmed CFAR candidates by condition; counts are not Pfa")
    ax.grid(axis="y", alpha=0.2)
    for bar, value in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
                str(value), ha="center", va="bottom", fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evaluation-root", type=Path, required=True)
    parser.add_argument("--representative-root", type=Path, required=True)
    parser.add_argument("--development-csv", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path,
                        default=REPO_ROOT / "docs/research/phase_r/R24/evidence/analysis")
    args = parser.parse_args()

    output_dir = args.output_dir.resolve()
    figures_dir = output_dir / "figures"
    figures_dir.mkdir(parents=True, exist_ok=True)
    matrix, cases, blocks = validate_matrix(args.evaluation_root.resolve())
    summary = aggregate_methods(cases)
    regional_rows = regional_power_rows(cases)
    ccdf_rows = pool_residual_ratio_ccdf(cases)
    portable_cases = portable_case_rows(cases)
    effects = paired_effects(cases)
    effect_summary = summarize_paired(effects)
    tap_rows = load_tap_rows(cases)
    candidates = build_detection_table(cases)

    rep_matrix = read_json(args.representative_root / "matrix_manifest.json")
    rep_selected = rep_matrix.get("selected_blocks", [])
    if len(rep_selected) != 1:
        raise ValueError("representative run must identify exactly one selected block")
    representative_block = str(rep_selected[0]["block_id"])
    if representative_block not in blocks:
        raise ValueError(f"representative block is absent from the evaluation matrix: {representative_block}")
    rep_details, arrays, rep_info = load_representative(args.representative_root, representative_block)
    rep_case_summary = representative_case_summaries(args.representative_root, representative_block)
    rep_metrics = representative_metrics(rep_details, arrays, rep_case_summary)

    # Retain only high-value representative arrays in a compact, portable archive.
    output_dir.mkdir(parents=True, exist_ok=True)
    representative_arrays_path = output_dir / "representative_maps.npz"
    np.savez_compressed(representative_arrays_path, **arrays)

    write_csv(output_dir / "case_metrics.csv", portable_cases)
    write_csv(output_dir / "method_summary.csv", summary)
    write_csv(output_dir / "regional_power_metrics.csv", regional_rows)
    write_csv(output_dir / "residual_ratio_ccdf.csv", ccdf_rows)
    write_csv(output_dir / "paired_effects_by_block.csv", effects)
    write_csv(output_dir / "paired_effect_summary.csv", effect_summary)
    write_csv(output_dir / "native_roi_metrics.csv", tap_rows)
    write_csv(output_dir / "detection_candidates.csv", candidates)
    write_csv(output_dir / "representative_scatterer_metrics.csv", rep_metrics)

    block_rows = []
    for block_id, metadata in sorted(blocks.items()):
        row = metadata["r23_row"]
        estimates = metadata["a2_estimators"]
        block_rows.append({
            "block_id": block_id, "capture": row["capture"],
            "cycle_index": int(row["cycle_index"]), "wave_position": int(row["wave_position"]),
            "input_sha256": metadata["input_sha256"],
            "a2_reference_start": estimates["calibration_band_start"],
            "a2_reference_end_exclusive": estimates["calibration_band_end_exclusive"],
            "a2_window_start": estimates["window_start"],
            "a2_window_end_exclusive": estimates["window_end_exclusive"],
            "a2_rms_ratio": estimates["rms_ratio"],
            "a2_robust_median_ratio": estimates["robust_median_ratio"],
            "a2_least_squares_envelope_ratio": estimates["least_squares_envelope_ratio"],
            "a2_selected_coefficient": metadata["a2_selected_coefficient"],
            "a2_selected_method": metadata["a2_selected_method"],
            "d1_fixed_delay_ns": 0.2904516845087627,
            "d2_delay_ns": metadata["d2_delay_ns"], "d2_r2": metadata["d2_r2"],
        })
    write_csv(output_dir / "block_parameters.csv", block_rows)

    dev_rows = read_csv(args.development_csv)
    dev_summary = {}
    for key in ("rms_ratio", "robust_median_ratio", "least_squares_envelope_ratio"):
        values = [float(row[key]) for row in dev_rows]
        mean = statistics.mean(values)
        sd = statistics.stdev(values)
        dev_summary[key] = {"n": len(values), "mean": mean, "sd": sd,
                            "cv_percent": 100.0 * sd / mean,
                            "min": min(values), "max": max(values)}
    write_csv(output_dir / "a2_development_estimates.csv", dev_rows)

    figures = {
        "01_processing_flow.png": plot_signal_chain,
        "02_representative_rd_suppression.png": lambda p: plot_rd_maps(p, arrays, rep_details),
        "03_fixed_strong_scatter_patch.png": lambda p: plot_local_peak(p, arrays, rep_details),
        "04_strong_scatter_slices.png": lambda p: plot_peak_slices(p, arrays, rep_details),
        "05_common_reference_ca_heatmap.png": lambda p: plot_ca_heatmap(p, summary),
        "06_block_ca_distributions.png": lambda p: plot_ca_distributions(p, cases),
        "07_residual_power_ccdf.png": lambda p: plot_ccdf(p, ccdf_rows),
        "08_candidate_locations.png": lambda p: plot_candidates(p, candidates),
        "09_candidate_counts.png": lambda p: plot_candidate_counts(p, summary),
    }
    for name, plot in figures.items():
        plot(figures_dir / name)

    a3_rows = [row for row in rep_metrics if row["condition"].startswith("A3") and row["region"] == "full_clutter_band"]
    a3_total_error = max(abs(float(row["A3_decomposition_error_dB"])) for row in a3_rows)
    target_truth_count = sum(bool(row["target_truth_available"]) for row in candidates)
    candidate_total = sum(int(row["candidate_detection_count"]) for row in cases)
    geometry_counts = Counter(
        (row["roi_row_start"], row["roi_row_end_inclusive"],
         row["roi_range_start"], row["roi_range_end_inclusive"])
        for row in cases if row["condition"] == "A0D0"
    )
    geometry_description = "; ".join(
        f"rows {start}-{end}, range bins {rg_start}-{rg_end}: {n} blocks"
        for (start, end, rg_start, rg_end), n in sorted(geometry_counts.items())
    )
    valid_count_range = [min(row["valid_cells"] for row in cases),
                         max(row["valid_cells"] for row in cases)]
    summary_payload = {
        "schema": "pgrcc.r24.analysis.v1",
        "design_version": matrix["design_version"],
        "evaluation_matrix_status": matrix["status"],
        "evaluation_blocks": len(blocks), "evaluation_cases": len(cases),
        "completed_cases": len(cases),
        "candidate_detection_rows": candidate_total,
        "candidate_rows_with_truth_fields": target_truth_count,
        "candidate_interpretation": "unconfirmed candidate detections; no false-alarm rate is inferred",
        "noise_estimation_status": "NOT_EVALUABLE",
        "noise_estimation_reason": "No independently verified noise-only cells or receiver noise calibration were provided; local background rings are descriptive proxies only.",
        "CCR_status": "NOT_EVALUABLE",
        "CCR_reason": "Noise-subtracted numerator and denominator cannot be established from the saved real-data product without a validated noise estimate.",
        "common_CA_population": "Per-block Native CUDA runtime CSI clutter-band ROI, held identical across its 12 paired conditions; " + geometry_description,
        "regional_metric_populations": list(REGIONAL_NAMES),
        "regional_power_metrics_csv": "regional_power_metrics.csv",
        "residual_ratio_ccdf_csv": "residual_ratio_ccdf.csv",
        "residual_ratio_ccdf_method": (
            "Pooled across blocks using 0.5 dB histograms emitted from Native CUDA maps; "
            "cell counts are descriptive and spatially correlated, not independent trials."
        ),
        "valid_cell_count_range": valid_count_range,
        "runtime_roi_geometry_by_block": [
            {"rows_start": start, "rows_end_inclusive": end,
             "range_start": rg_start, "range_end_inclusive": rg_end,
             "block_count": n,
             "cells_per_condition": (end - start + 1) * (rg_end - rg_start + 1)}
            for (start, end, rg_start, rg_end), n in sorted(geometry_counts.items())
        ],
        "sample_unit": "18 paired wave/cycle blocks from 3 captures; not 18 independent seeds",
        "representative_block": rep_details,
        "a2_development_estimator_summary": dev_summary,
        "a3_decomposition_identity_max_abs_error_dB": a3_total_error,
        "evaluation_matrix_sha256": sha256_file(args.evaluation_root / "matrix_manifest.json"),
        "development_csv_sha256": sha256_file(args.development_csv),
        "representative_matrix_sha256": sha256_file(args.representative_root / "matrix_manifest.json"),
        "analysis_script_sha256": sha256_file(Path(__file__).resolve()),
        "representative_maps_sha256": sha256_file(representative_arrays_path),
        "noise_and_CCR_notes": "The local-background ring around the bright peak is not called receiver noise. CCR remains NOT_EVALUABLE.",
        "tap_roi_warning": "Native tap top-quantile rows select cells using method-specific before_power. They are retained as supplementary diagnostics and are not used for cross-method ranking.",
        "outputs": sorted([p.name for p in output_dir.iterdir() if p.is_file()]),
        "figures": sorted([p.name for p in figures_dir.glob("*.png")]),
    }
    (output_dir / "analysis_summary.json").write_text(
        json.dumps(summary_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "status": "COMPLETED", "blocks": len(blocks), "cases": len(cases),
        "candidates": candidate_total, "representative_block": representative_block,
        "noise_status": "NOT_EVALUABLE", "CCR_status": "NOT_EVALUABLE",
        "output_dir": str(output_dir),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
