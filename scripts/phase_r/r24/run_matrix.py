#!/usr/bin/env python3
"""Run the R24 4x3 Native CUDA matrix with per-condition resume records."""

from __future__ import annotations

import argparse
import csv
import hashlib
import importlib
import json
import math
import os
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np


REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_RAW_ROOT = Path("/run/media/shy/C61C9A341C9A200B/密云跑车1125")
DEFAULT_BLOCKS_CSV = (
    REPO_ROOT / "docs/research/phase_r/R23/evidence/raw_screen/"
    "full_capture_scan/miyun_channel_delay_blocks.csv"
)
DEFAULT_INPUT_MANIFEST = DEFAULT_BLOCKS_CSV.with_name(
    "miyun_channel_delay_input_manifest.json"
)
DEFAULT_BASE_XML = Path(
    "/home/shy/AIR/7kg/configs/data_replay/gmti_type2_miyun_1125.xml"
)
DEFAULT_BINARY = Path("/home/shy/AIR/7kg/build-cuda/GMTI_core")
DEFAULT_SOURCE_ROOT = Path("/home/shy/AIR/7kg")
DEFAULT_OUTPUT_ROOT = Path("/tmp/pgrcc_r24_matrix")

PACKET_BYTES = 131_328
HEADER_BYTES = 256
PULSE_LEN = 8_192
PRTS_PER_BLOCK = 256
RANGE_REFERENCE_LIMIT = 1_024
A2_WINDOW_SAMPLES = 128
A2_CALIBRATION_START = 2_048
A2_CALIBRATION_END = 3_072
REGIONAL_METRICS_SCHEMA = "r24.regional-power-metrics.v1"
RESIDUAL_HISTOGRAM_MIN_DB = -80.0
RESIDUAL_HISTOGRAM_MAX_DB = 40.0
RESIDUAL_HISTOGRAM_STEP_DB = 0.5
A1_FIXED_COEFFICIENT = 0.7665225996689708
D1_FIXED_DELAY_NS = 0.2904516845087627
DEVELOPMENT_CAPTURE = "245kmMMTI20261120222139"

SOURCE_FILES = (
    "src/main.cpp",
    "src/processOnePeriod.cpp",
    "src/pulseCompression.cpp",
    "src/gpu/rangeCompress_device.cu",
    "src/clutter_CSI.cpp",
    "src/csi_metrics_tap.cpp",
    "src/loadXML.cpp",
    "src/runtime_diagnostics.cpp",
    "include/config_structs.hpp",
    "include/GMTIProcessor.hpp",
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
waveblocks = importlib.import_module("extract_miyun_waveblocks")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
                         encoding="utf-8")
    temporary.replace(path)


def condition_parameters(amp_method: str, delay_method: str,
                         values: dict[str, float]) -> dict[str, Any]:
    amp = {
        "A0": (1.0, "ordinary_complex_difference"),
        "A1": (values["a1_coefficient"], "ordinary_complex_difference"),
        "A2": (values["a2_coefficient"], "ordinary_complex_difference"),
        "A3": (1.0, "legacy_min_magnitude"),
    }
    delay = {
        "D0": 0.0,
        "D1": values["d1_delay_ns"],
        "D2": values["d2_delay_ns"],
    }
    if amp_method not in amp or delay_method not in delay:
        raise ValueError(f"unknown R24 condition {amp_method}{delay_method}")
    coefficient, cancellation_mode = amp[amp_method]
    delay_ns = float(delay[delay_method])
    if not math.isfinite(coefficient) or coefficient <= 0.0:
        raise ValueError(f"invalid amplitude coefficient for {amp_method}: {coefficient}")
    if not math.isfinite(delay_ns):
        raise ValueError(f"invalid delay estimate for {delay_method}: {delay_ns}")
    return {
        "amplitude_method": amp_method,
        "delay_method": delay_method,
        "calib_coef": float(coefficient),
        "delay_ns": delay_ns,
        "csi_cancellation_mode": cancellation_mode,
    }


def condition_values_for_block(row: dict[str, str],
                               a2_coefficient: float) -> dict[str, float]:
    return {
        "a1_coefficient": A1_FIXED_COEFFICIENT,
        "a2_coefficient": float(a2_coefficient),
        "d1_delay_ns": D1_FIXED_DELAY_NS,
        "d2_delay_ns": float(row["12_d3_delta_tau_ns"]),
        "d2_r2": float(row["12_d3_r2"]),
    }


def estimate_a2_from_power_profiles(
    channel1_power: np.ndarray,
    channel2_power: np.ndarray,
    window_samples: int = A2_WINDOW_SAMPLES,
    range_limit: int = RANGE_REFERENCE_LIMIT,
) -> dict[str, float | int]:
    """Compare RMS, robust-median and envelope-LS gains in a strong reference window."""
    p1 = np.asarray(channel1_power, dtype=np.float64)
    p2 = np.asarray(channel2_power, dtype=np.float64)
    limit = min(int(range_limit), p1.size, p2.size)
    if (p1.ndim != 1 or p2.ndim != 1 or p1.size != p2.size or
            window_samples <= 0 or limit < window_samples):
        raise ValueError("power profiles must be equal 1-D arrays with a full reference window")
    p1 = p1[:limit]
    p2 = p2[:limit]
    if (not np.all(np.isfinite(p1)) or not np.all(np.isfinite(p2)) or
            np.any(p1 < 0.0) or np.any(p2 < 0.0)):
        raise ValueError("power profiles must contain finite non-negative values")
    window_power = np.convolve(p1, np.ones(window_samples), mode="valid")
    start = int(np.argmax(window_power))
    stop = start + window_samples
    ref1 = p1[start:stop]
    ref2 = p2[start:stop]
    sum1 = float(np.sum(ref1))
    sum2 = float(np.sum(ref2))
    if sum1 <= 0.0 or sum2 <= 0.0:
        raise ValueError("selected reference window has zero channel power")
    amplitude_ratio = np.sqrt(ref1 / np.maximum(ref2, np.finfo(np.float64).tiny))
    keep = ref1 >= float(np.quantile(ref1, 0.25))
    envelope1 = np.sqrt(ref1)
    envelope2 = np.sqrt(ref2)
    ls_denominator = float(np.dot(envelope2, envelope2))
    if ls_denominator <= 0.0 or not np.any(keep):
        raise ValueError("selected reference window cannot support A2 estimators")
    return {
        "window_start": start,
        "window_end_exclusive": stop,
        "rms_ratio": float(np.sqrt(sum1 / sum2)),
        "robust_median_ratio": float(np.median(amplitude_ratio[keep])),
        "least_squares_envelope_ratio": float(
            np.dot(envelope1, envelope2) / ls_denominator
        ),
        "robust_cell_count": int(np.count_nonzero(keep)),
    }


def estimate_a2_from_reference_band(
    channel1_power: np.ndarray, channel2_power: np.ndarray
) -> dict[str, float | int]:
    p1 = np.asarray(channel1_power, dtype=np.float64)
    p2 = np.asarray(channel2_power, dtype=np.float64)
    if p1.ndim != 1 or p2.ndim != 1 or p1.size != p2.size or p1.size < A2_CALIBRATION_END:
        raise ValueError("raw channel profiles must include the frozen A2 calibration band")
    result = estimate_a2_from_power_profiles(
        p1[A2_CALIBRATION_START:A2_CALIBRATION_END],
        p2[A2_CALIBRATION_START:A2_CALIBRATION_END],
        range_limit=A2_CALIBRATION_END - A2_CALIBRATION_START,
    )
    result["calibration_band_start"] = A2_CALIBRATION_START
    result["calibration_band_end_exclusive"] = A2_CALIBRATION_END
    result["window_start"] = int(result["window_start"]) + A2_CALIBRATION_START
    result["window_end_exclusive"] = (
        int(result["window_end_exclusive"]) + A2_CALIBRATION_START
    )
    return result


def amplitude_power_profiles(block_path: Path) -> tuple[np.ndarray, np.ndarray]:
    expected_bytes = PRTS_PER_BLOCK * PACKET_BYTES
    if block_path.stat().st_size != expected_bytes:
        raise ValueError(f"block must be exactly {expected_bytes} bytes: {block_path}")
    channel1 = np.zeros(PULSE_LEN, dtype=np.float64)
    channel2 = np.zeros(PULSE_LEN, dtype=np.float64)
    with block_path.open("rb") as stream:
        for _ in range(PRTS_PER_BLOCK):
            packet = stream.read(PACKET_BYTES)
            if len(packet) != PACKET_BYTES:
                raise OSError("short packet while estimating A2 amplitude")
            iq = np.frombuffer(
                packet, dtype="<i2", count=PULSE_LEN * 8, offset=HEADER_BYTES
            ).astype(np.float64).reshape(PULSE_LEN, 8)
            channel1 += iq[:, 0] * iq[:, 0] + iq[:, 1] * iq[:, 1]
            channel2 += iq[:, 2] * iq[:, 2] + iq[:, 3] * iq[:, 3]
    channel1 /= PRTS_PER_BLOCK
    channel2 /= PRTS_PER_BLOCK
    return channel1, channel2


def write_runtime_xml(base_xml: Path, destination: Path, input_path: Path,
                      output_dir: Path, wave_position: int,
                      params: dict[str, Any]) -> None:
    tree = ET.parse(base_xml)
    root = tree.getroot()

    def set_value(name: str, value: Any) -> None:
        node = root.find(f".//{name}")
        if node is None:
            parent = root.find(".//GMTI_parameter")
            if parent is None:
                raise ValueError("base XML lacks <GMTI_parameter>")
            node = ET.SubElement(parent, name)
        node.text = str(value)

    output_dir = output_dir.resolve()
    set_value("GMTI_data_new", str(input_path.resolve()))
    set_value("result_add", str(output_dir))
    set_value("pipe_root_path", str(output_dir / "pipe"))
    set_value("wavepos_st", wave_position)
    set_value("wavepos_ed", wave_position)
    set_value("new_protocol_file_first_beam", wave_position)
    set_value("new_protocol_file_scan_beam_count", 1)
    set_value("new_protocol_file_period_index", 0)
    set_value("scan_start_azimuth_deg", f"{-25.0 + 2.0 * wave_position:.1f}")
    set_value("scan_step_azimuth_deg", "2.0")
    set_value("calib_coef", f"{float(params['calib_coef']):.15g}")
    set_value("channel1_minus_channel0_group_delay_ns",
              f"{float(params['delay_ns']):.15g}")
    set_value("csi_cancellation_mode", params["csi_cancellation_mode"])
    set_value("runtime_diagnostics_enabled", "true")
    set_value("csi_metrics_enable", "true")
    set_value("csi_metrics_dump_power_maps", "true")
    set_value("csi_metrics_dump_intermediate_maps", "true")
    set_value("csi_debug_enable", "true")
    destination.parent.mkdir(parents=True, exist_ok=True)
    tree.write(destination, encoding="utf-8", xml_declaration=True)


def is_complete_case(case_dir: Path) -> bool:
    manifest_path = case_dir / "case_manifest.json"
    if not manifest_path.is_file():
        return False
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    if manifest.get("status") != "COMPLETED" or manifest.get("exit_code") != 0:
        return False
    latest = manifest.get("latest_attempt", {})
    attempt_dir = case_dir / str(latest.get("attempt_dir", ""))
    required = (
        attempt_dir / "compact_metrics.json",
        attempt_dir / "out/runtime_config_dump.json",
    )
    if not all(path.is_file() for path in required):
        return False
    try:
        compact = json.loads(required[0].read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    if compact.get("regional_metrics_schema") != REGIONAL_METRICS_SCHEMA:
        return False
    tap_summaries = list((attempt_dir / "out/csi_metrics").glob(
        "*/csi_metric_tap_summary.csv"
    ))
    if len(tap_summaries) != 1:
        return False
    runtime_xml = attempt_dir / "runtime.xml"
    return (runtime_xml.is_file() and
            sha256_file(runtime_xml) == manifest.get("runtime_xml_sha256"))


def read_block_rows(blocks_csv: Path) -> list[dict[str, str]]:
    with blocks_csv.open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def select_blocks(rows: list[dict[str, str]], phase: str,
                  block_id: str | None = None) -> list[dict[str, str]]:
    if phase == "pilot":
        selected = [r for r in rows if r["capture"] == DEVELOPMENT_CAPTURE and
                    int(r["cycle_index"]) == 0 and int(r["wave_position"]) == 8]
    else:
        capture_order = list(dict.fromkeys(r["capture"] for r in rows))
        evaluation_captures = set(capture_order[1:])
        selected = [r for r in rows if r["capture"] in evaluation_captures and
                    int(r["cycle_index"]) in {5, 15} and
                    int(r["wave_position"]) in {3, 8, 13}]
    if not selected:
        raise ValueError(f"no R23 block rows found for phase={phase}")
    if block_id:
        selected = [row for row in selected if row_key(row) == block_id]
        if not selected:
            raise ValueError(f"requested block is not selected for phase={phase}: {block_id}")
    return selected


def should_keep_maps(phase: str, discard_pilot_maps: bool,
                     retain_maps: bool) -> bool:
    if discard_pilot_maps and retain_maps:
        raise ValueError("--retain-maps conflicts with --discard-pilot-maps")
    return bool(retain_maps or (phase == "pilot" and not discard_pilot_maps))


def row_key(row: dict[str, str]) -> str:
    return (f"{row['capture']}_c{int(row['cycle_index']):02d}_"
            f"w{int(row['wave_position']):02d}")


def collect_case_result(output_root: Path, row: dict[str, str],
                        amp_method: str, delay_method: str) -> dict[str, Any]:
    block_id = row_key(row)
    case_id = f"{amp_method}{delay_method}"
    manifest_path = output_root / "cases" / block_id / case_id / "case_manifest.json"
    if not manifest_path.is_file():
        return {"block_id": block_id, "case_id": case_id, "status": "NOT_RUN",
                "exit_code": None, "summary": None}
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        return {"block_id": block_id, "case_id": case_id, "status": "INVALID_MANIFEST",
                "exit_code": None, "summary": None, "error": repr(error)}
    latest = manifest.get("latest_attempt", {})
    return {
        "block_id": block_id,
        "case_id": case_id,
        "status": manifest.get("status", "UNKNOWN"),
        "exit_code": manifest.get("exit_code"),
        "summary": latest.get("summary"),
        "error": latest.get("error"),
    }


def read_csi_tap(path: Path) -> dict[str, str]:
    with path.open(newline="", encoding="utf-8") as source:
        rows = list(csv.DictReader(source))
    if not rows:
        raise ValueError(f"CSI tap has no data rows: {path}")
    return next((row for row in rows if row.get("roi_name") == "active_support_unmasked"),
                rows[0])


def _finite_metrics(values: np.ndarray, mask: np.ndarray) -> dict[str, float]:
    selected = np.asarray(values, dtype=np.float64)[mask]
    selected = selected[np.isfinite(selected)]
    if selected.size == 0:
        raise ValueError("no finite CSI cells in common valid support")
    q = np.quantile(selected, [0.5, 0.9, 0.95, 0.99])
    return {
        "mean": float(np.mean(selected)),
        "median": float(q[0]),
        "p90": float(q[1]),
        "p95": float(q[2]),
        "p99": float(q[3]),
        "valid_cells": int(selected.size),
    }


def _top_reference_mask(reference: np.ndarray, region_mask: np.ndarray,
                        fraction: float) -> np.ndarray:
    if not 0.0 < fraction <= 1.0:
        raise ValueError("top-reference fraction must be in (0, 1]")
    flat_mask = np.asarray(region_mask, dtype=bool).ravel()
    flat_reference = np.asarray(reference, dtype=np.float64).ravel()
    indices = np.flatnonzero(flat_mask)
    if indices.size == 0 or not np.all(np.isfinite(flat_reference[indices])):
        raise ValueError("top-reference region must contain finite cells")
    selected_count = max(1, int(math.ceil(indices.size * fraction)))
    ordering = np.argsort(flat_reference[indices], kind="stable")
    selected = indices[ordering[-selected_count:]]
    output = np.zeros(flat_mask.size, dtype=bool)
    output[selected] = True
    return output.reshape(region_mask.shape)


def _summarize_power_region(channel1: np.ndarray, channel2: np.ndarray,
                            output: np.ndarray, mask: np.ndarray,
                            strong_threshold: float) -> dict[str, Any]:
    selected1 = np.asarray(channel1, dtype=np.float64)[mask]
    selected2 = np.asarray(channel2, dtype=np.float64)[mask]
    selected_out = np.asarray(output, dtype=np.float64)[mask]
    if (selected1.size == 0 or not np.all(np.isfinite(selected1)) or
            not np.all(np.isfinite(selected2)) or not np.all(np.isfinite(selected_out))):
        raise ValueError("power region must contain finite common cells")
    mean1 = float(np.mean(selected1))
    mean_out = float(np.mean(selected_out))
    if (np.any(selected1 < 0.0) or np.any(selected2 < 0.0) or np.any(selected_out < 0.0) or
            mean1 <= 0.0 or mean_out <= 0.0):
        raise ValueError("power region has invalid negative values or non-positive mean")
    ratio_db = 10.0 * np.log10(
        np.maximum(selected_out, np.finfo(np.float32).tiny) /
        np.maximum(selected1, np.finfo(np.float32).tiny)
    )
    return {
        "valid_cells": int(selected1.size),
        "channel1_reference_power": _finite_metrics(channel1, mask),
        "channel2_compensated_power": _finite_metrics(channel2, mask),
        "production_output_power": _finite_metrics(output, mask),
        "common_channel1_reference_CA_dB": 10.0 * math.log10(
            mean1 / mean_out
        ),
        "output_to_channel1_cell_ratio_dB": {
            "median": float(np.quantile(ratio_db, 0.50)),
            "p90": float(np.quantile(ratio_db, 0.90)),
            "p95": float(np.quantile(ratio_db, 0.95)),
            "p99": float(np.quantile(ratio_db, 0.99)),
            "min": float(np.min(ratio_db)),
            "max": float(np.max(ratio_db)),
        },
        "output_cells_at_or_above_common_channel1_p99_power": int(
            np.count_nonzero(selected_out >= strong_threshold)
        ),
    }


def summarize_regional_power_maps(channel1: np.ndarray, channel2: np.ndarray,
                                  output: np.ndarray, common_valid_row_count: int,
                                  range_start: int, range_end: int,
                                  band_row_start: int, band_row_end: int,
                                  band_range_start: int, band_range_end: int) -> dict[str, Any]:
    """Summarize common-reference powers without retaining per-cell maps."""
    channel1 = np.asarray(channel1)
    channel2 = np.asarray(channel2)
    output = np.asarray(output)
    if channel1.ndim != 2 or channel1.shape != channel2.shape or channel1.shape != output.shape:
        raise ValueError("regional CSI maps must have the same two-dimensional shape")
    rows, cols = channel1.shape
    if not (0 < common_valid_row_count <= rows and
            0 <= range_start <= range_end < cols and
            0 <= band_row_start <= band_row_end < rows and
            0 <= band_range_start <= band_range_end < cols):
        raise ValueError("runtime region geometry is outside CSI map dimensions")
    valid = np.zeros(channel1.shape, dtype=bool)
    valid[:common_valid_row_count, range_start:range_end + 1] = True
    if not (np.all(np.isfinite(channel1[valid])) and np.all(np.isfinite(channel2[valid])) and
            np.all(np.isfinite(output[valid]))):
        raise ValueError("common valid RD support contains non-finite powers")
    band = np.zeros(channel1.shape, dtype=bool)
    band[band_row_start:band_row_end + 1,
         band_range_start:band_range_end + 1] = True
    band &= valid
    if not band.any():
        raise ValueError("runtime CSI clutter band does not intersect valid RD support")
    outside = valid & ~band
    if not outside.any():
        raise ValueError("no valid output cells outside runtime CSI clutter band")

    channel1_band = np.asarray(channel1, dtype=np.float64)[band]
    p99_threshold = float(np.quantile(channel1_band, 0.99))
    regions: dict[str, np.ndarray] = {
        "full_valid_rd_mixed_production_input": valid,
        "csi_clutter_band": band,
        "outside_csi_band_channel2_path": outside,
    }
    for label, fraction in (("top_10pct", 0.10), ("top_1pct", 0.01),
                            ("top_0p1pct", 0.001)):
        regions[f"csi_band_common_channel1_{label}"] = _top_reference_mask(
            channel1, band, fraction
        )
    region_results = {
        name: _summarize_power_region(channel1, channel2, output, mask, p99_threshold)
        for name, mask in regions.items()
    }
    ratio_db = 10.0 * np.log10(
        np.maximum(np.asarray(output, dtype=np.float64)[band], np.finfo(np.float32).tiny) /
        np.maximum(channel1_band, np.finfo(np.float32).tiny)
    )
    bin_edges = np.arange(RESIDUAL_HISTOGRAM_MIN_DB,
                          RESIDUAL_HISTOGRAM_MAX_DB + RESIDUAL_HISTOGRAM_STEP_DB,
                          RESIDUAL_HISTOGRAM_STEP_DB)
    counts, _ = np.histogram(ratio_db, bins=bin_edges)
    histogram = {
        "quantity": "10log10(production_output_power / channel1_input_power) in CSI clutter band",
        "bin_edges_dB": bin_edges.tolist(),
        "counts": counts.astype(int).tolist(),
        "underflow_count_below_min_dB": int(np.count_nonzero(ratio_db < bin_edges[0])),
        "overflow_count_above_max_dB": int(np.count_nonzero(ratio_db > bin_edges[-1])),
        "zero_output_count": int(np.count_nonzero(np.asarray(output)[band] == 0.0)),
        "cell_unit_warning": "cell counts are spatially correlated and are not independent trials",
    }
    return {
        "schema": REGIONAL_METRICS_SCHEMA,
        "common_valid_row_count": int(common_valid_row_count),
        "valid_range_start": int(range_start), "valid_range_end_inclusive": int(range_end),
        "csi_band_row_start": int(band_row_start), "csi_band_row_end_inclusive": int(band_row_end),
        "csi_band_range_start": int(band_range_start), "csi_band_range_end_inclusive": int(band_range_end),
        "common_channel1_p99_power_threshold": p99_threshold,
        "region_metrics": region_results,
        "csi_band_residual_histogram": histogram,
    }


def count_candidate_detections(output_dir: Path, wave_position: int) -> int:
    candidates = [output_dir / f"detection_results_GMTI{wave_position:02d}.csv",
                  output_dir / "detection_results.csv"]
    for path in candidates:
        if path.is_file():
            with path.open(newline="", encoding="utf-8") as source:
                return sum(1 for _ in csv.DictReader(source))
    raise FileNotFoundError("Native CUDA run did not produce detection_results CSV")


def find_one_csi_map(tap_dir: Path, pattern: str) -> Path:
    matches = list(tap_dir.glob(pattern))
    if len(matches) != 1:
        raise ValueError(f"expected one CSI map matching {pattern}, found {len(matches)}")
    return matches[0]


def recover_completed_attempt(case_dir: Path, manifest: dict[str, Any],
                              condition: dict[str, Any], input_sha256: str,
                              binary_sha256: str, wave_position: int,
                              keep_maps: bool) -> dict[str, Any] | None:
    """Re-evaluate a successful Native run whose prior post-processing failed."""
    attempts = manifest.get("attempts", [])
    if not attempts:
        return None
    attempt = attempts[-1]
    if (attempt.get("status") != "FAILED" or attempt.get("exit_code") != 0 or
            attempt.get("condition") != condition or
            attempt.get("input_sha256") != input_sha256 or
            attempt.get("binary_sha256") != binary_sha256):
        return None

    runtime_xml = Path(attempt.get("runtime_xml", ""))
    output_dir = Path(attempt.get("runtime_output_dir", ""))
    log_path = Path(attempt.get("stdout_stderr_log", ""))
    if (not runtime_xml.is_file() or not output_dir.is_dir() or not log_path.is_file() or
            sha256_file(runtime_xml) != attempt.get("runtime_xml_sha256")):
        return None

    attempt_dir = runtime_xml.parent
    try:
        verify_effective_config(output_dir, condition)
        summary = summarize_native_output(output_dir, wave_position, condition)
        summary["native_cuda_log_evidence"] = require_native_cuda_evidence(log_path)
        if not keep_maps:
            for map_path in (output_dir / "csi_metrics").rglob("*.npy"):
                map_path.unlink()
            summary["npy_maps_retained"] = False
        atomic_write_json(attempt_dir / "compact_metrics.json", summary)
    except Exception as error:
        attempt["recovery_error"] = repr(error)
        manifest.update({"status": "FAILED", "attempts": attempts,
                         "latest_attempt": attempt, "updated_at": utc_now()})
        atomic_write_json(case_dir / "case_manifest.json", manifest)
        return {"status": "FAILED", "exit_code": 0,
                "error": repr(error), "recovery_attempted": True}

    if attempt.get("error"):
        attempt["prior_postprocess_error"] = attempt.pop("error")
    attempt.update({"status": "COMPLETED", "summary": summary,
                    "recovered_without_cuda_rerun": True,
                    "recovered_at": utc_now()})
    manifest.update({"status": "COMPLETED", "exit_code": 0,
                     "attempts": attempts, "latest_attempt": attempt,
                     "recovered_without_cuda_rerun": True,
                     "updated_at": utc_now()})
    atomic_write_json(case_dir / "case_manifest.json", manifest)
    return {"status": "COMPLETED", "exit_code": 0, "summary": summary,
            "recovered_without_cuda_rerun": True}


def summarize_native_output(output_dir: Path, wave_position: int,
                            condition: dict[str, Any]) -> dict[str, Any]:
    tap_paths = list(output_dir.glob("csi_metrics/*/csi_metric_tap_summary.csv"))
    if len(tap_paths) != 1:
        raise ValueError(f"expected one CSI tap summary, found {len(tap_paths)}")
    tap = read_csi_tap(tap_paths[0])
    tap_dir = tap_paths[0].parent

    def load_one(pattern: str) -> np.ndarray:
        return np.load(find_one_csi_map(tap_dir, pattern), mmap_mode="r")

    channel1 = load_one("*channel1_power.npy")
    channel2 = load_one("*channel2_power.npy")
    after = load_one("*after_power.npy")
    coherence = load_one("period*_beam[0-9][0-9][0-9]_coherence_abs.npy")
    if channel1.shape != channel2.shape or channel1.shape != after.shape or channel1.shape != coherence.shape:
        raise ValueError("CSI diagnostic maps have inconsistent dimensions")
    mask = np.isfinite(coherence)
    valid = int(np.count_nonzero(mask))
    if valid <= 0:
        raise ValueError("CSI diagnostic map contains no valid support cells")
    before_stats = _finite_metrics(channel1, mask)
    channel2_stats = _finite_metrics(channel2, mask)
    after_stats = _finite_metrics(after, mask)
    if before_stats["mean"] <= 0.0 or after_stats["mean"] <= 0.0:
        raise ValueError("CSI power means must be positive")
    uniform_ca = 10.0 * math.log10(before_stats["mean"] / after_stats["mean"])
    roi_paths = list(output_dir.glob("csi_metrics/*/csi_roi_manifest.csv"))
    if len(roi_paths) != 1:
        raise ValueError(f"expected one CSI ROI manifest, found {len(roi_paths)}")
    with roi_paths[0].open(newline="", encoding="utf-8") as source:
        roi_rows = list(csv.DictReader(source))
    if len(roi_rows) != 1:
        raise ValueError("CSI ROI manifest must contain exactly one selected period/beam")
    roi = roi_rows[0]
    regional_metrics = summarize_regional_power_maps(
        channel1, channel2, after,
        common_valid_row_count=int(roi["common_valid_row_count"]),
        range_start=int(roi["rg_st"]), range_end=int(roi["rg_ed"]),
        band_row_start=int(roi["debug_roi_az_st"]),
        band_row_end=int(roi["debug_roi_az_ed"]),
        band_range_start=int(roi["debug_roi_rg_st"]),
        band_range_end=int(roi["debug_roi_rg_ed"]),
    )
    clutter_band_metrics = regional_metrics["region_metrics"]["csi_clutter_band"]
    if clutter_band_metrics["valid_cells"] != valid or not math.isclose(
            clutter_band_metrics["common_channel1_reference_CA_dB"], uniform_ca,
            rel_tol=1e-9, abs_tol=1e-8):
        raise ValueError("regional CSI clutter-band metrics do not reconcile with debug ROI")
    detection_count = count_candidate_detections(output_dir, wave_position)
    mask_digest = hashlib.sha256(np.ascontiguousarray(mask).view(np.uint8)).hexdigest()
    return {
        "regional_metrics_schema": REGIONAL_METRICS_SCHEMA,
        "regional_metrics": regional_metrics,
        "status": "EVALUABLE",
        "roi_name": tap.get("roi_name"),
        "valid_cells": valid,
        "map_shape": list(channel1.shape),
        "common_mask_sha256": mask_digest,
        "tap_summary": tap,
        "uniform_channel1_reference_power": before_stats,
        "compensated_channel2_power": channel2_stats,
        "csi_output_power": after_stats,
        "uniform_channel1_reference_CA_dB": uniform_ca,
        "candidate_detection_count": detection_count,
        "candidate_detection_label": "unconfirmed detections; not measured Pfa",
        "csi_cancellation_mode": condition["csi_cancellation_mode"],
        "calib_coef": condition["calib_coef"],
        "delay_ns": condition["delay_ns"],
        "npy_maps_retained": True,
    }


def read_effective_config(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    flattened: dict[str, Any] = {}
    for value in data.values():
        if isinstance(value, dict):
            flattened.update(value)
    return flattened


def verify_effective_config(output_dir: Path, condition: dict[str, Any]) -> None:
    path = output_dir / "runtime_config_dump.json"
    if not path.is_file():
        raise FileNotFoundError("runtime_config_dump.json is missing")
    config = read_effective_config(path)
    expected = {
        "calib_coef": float(condition["calib_coef"]),
        "csi_cancellation_mode": condition["csi_cancellation_mode"],
        "csi_metrics_enable": True,
        "csi_metrics_dump_power_maps": True,
        "csi_metrics_dump_intermediate_maps": True,
        "csi_debug_enable": True,
    }
    for key, value in expected.items():
        actual = config.get(key)
        if isinstance(value, float):
            if actual is None or not math.isclose(float(actual), value, rel_tol=1e-7, abs_tol=1e-9):
                raise ValueError(f"effective runtime {key}={actual!r}, expected {value!r}")
        elif actual != value:
            raise ValueError(f"effective runtime {key}={actual!r}, expected {value!r}")
    runtime_xml = output_dir.parent / "runtime.xml"
    root = ET.parse(runtime_xml).getroot()
    for key, value in (
            ("calib_coef", float(condition["calib_coef"])),
            ("channel1_minus_channel0_group_delay_ns", float(condition["delay_ns"]))):
        node = root.find(f".//{key}")
        if node is None or node.text is None or not math.isclose(
                float(node.text), value, rel_tol=1e-12, abs_tol=1e-12):
            raise ValueError(f"runtime XML {key}={None if node is None else node.text!r}, expected {value!r}")


def gpu_snapshot() -> str:
    try:
        completed = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.total,memory.used,utilization.gpu,pstate,temperature.gpu,power.draw",
             "--format=csv,noheader"],
            text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            check=False, timeout=10,
        )
        return completed.stdout.strip() or f"nvidia-smi exit={completed.returncode}"
    except (OSError, subprocess.TimeoutExpired) as error:
        return f"nvidia-smi unavailable: {error}"


def require_native_cuda_evidence(log_path: Path) -> list[str]:
    if not log_path.is_file():
        raise FileNotFoundError(f"Native CUDA run log is missing: {log_path}")
    evidence = [line.strip() for line in log_path.read_text(
        encoding="utf-8", errors="replace"
    ).splitlines() if "[p38][cuda]" in line.lower()]
    if not evidence:
        raise ValueError("Native CUDA evidence missing: no [p38][cuda] device-stage log marker")
    return evidence


def load_or_extract_block(row: dict[str, str], raw_root: Path, blocks_csv: Path,
                          input_manifest_path: Path, work_root: Path,
                          manifest: dict[str, Any]) -> tuple[Path, dict[str, Any]]:
    block_id = row_key(row)
    input_dir = work_root / "_temporary_inputs"
    block_path = input_dir / f"{block_id}.dat"
    sidecar_path = input_dir / f"{block_id}.manifest.json"
    if block_path.is_file() and sidecar_path.is_file():
        old = json.loads(sidecar_path.read_text(encoding="utf-8"))
        if (block_path.stat().st_size == PRTS_PER_BLOCK * PACKET_BYTES and
                sha256_file(block_path) == old.get("selected_block_sha256")):
            return block_path, old
    input_dir.mkdir(parents=True, exist_ok=True)
    selected_row = waveblocks.read_r23_row(
        blocks_csv, row["capture"], int(row["cycle_index"]), int(row["wave_position"])
    )
    input_manifest = json.loads(input_manifest_path.read_text(encoding="utf-8"))
    result = waveblocks.extract_row(raw_root, row["capture"], selected_row,
                                    block_path, input_manifest)
    atomic_write_json(sidecar_path, result)
    return block_path, result


def run_case(row: dict[str, str], amp_method: str, delay_method: str,
             params: dict[str, Any], condition_values: dict[str, float],
             input_path: Path, input_info: dict[str, Any], base_xml: Path,
             binary: Path, output_root: Path, binary_sha256: str,
             source_identity: dict[str, Any], keep_maps: bool) -> dict[str, Any]:
    block_id = row_key(row)
    case_id = f"{amp_method}{delay_method}"
    case_dir = output_root / "cases" / block_id / case_id
    if is_complete_case(case_dir):
        previous = json.loads((case_dir / "case_manifest.json").read_text(encoding="utf-8"))
        return {"block_id": block_id, "case_id": case_id, "status": "SKIPPED_COMPLETED",
                "summary": previous["latest_attempt"]["summary"]}

    case_manifest_path = case_dir / "case_manifest.json"
    previous: dict[str, Any] = {}
    if case_manifest_path.is_file():
        try:
            previous = json.loads(case_manifest_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            previous = {}
    attempts = list(previous.get("attempts", []))
    condition = condition_parameters(amp_method, delay_method, condition_values)
    recovered = recover_completed_attempt(
        case_dir, previous, condition, input_info["selected_block_sha256"],
        binary_sha256, int(row["wave_position"]), keep_maps,
    )
    if recovered is not None:
        return {"block_id": block_id, "case_id": case_id, **recovered}
    attempt_number = len(attempts) + 1
    attempt_name = f"attempt_{attempt_number:03d}"
    attempt_dir = case_dir / attempt_name
    output_dir = attempt_dir / "out"
    attempt_dir.mkdir(parents=True, exist_ok=True)
    runtime_xml = attempt_dir / "runtime.xml"
    write_runtime_xml(base_xml, runtime_xml, input_path, output_dir,
                      int(row["wave_position"]), condition)
    runtime_xml_sha = sha256_file(runtime_xml)
    command = [str(binary.resolve()), str(runtime_xml.resolve())]
    log_path = attempt_dir / "stdout_stderr.log"
    start = utc_now()
    attempt_record: dict[str, Any] = {
        "attempt": attempt_number,
        "status": "RUNNING",
        "start_time": start,
        "command": command,
        "runtime_xml": str(runtime_xml),
        "runtime_xml_sha256": runtime_xml_sha,
        "runtime_output_dir": str(output_dir),
        "input_path": str(input_path),
        "input_sha256": input_info["selected_block_sha256"],
        "source_block_identity": input_info,
        "condition": condition,
        "binary_path": str(binary.resolve()),
        "binary_sha256": binary_sha256,
        "source_identity": source_identity,
        "gpu_before": gpu_snapshot(),
    }
    attempts.append(attempt_record)
    running_manifest = {
        "schema": "pgrcc.r24.case.v1",
        "block_id": block_id,
        "case_id": case_id,
        "status": "RUNNING",
        "exit_code": None,
        "runtime_xml_sha256": runtime_xml_sha,
        "attempts": attempts,
        "latest_attempt": {"attempt_dir": attempt_name},
    }
    atomic_write_json(case_manifest_path, running_manifest)

    try:
        with log_path.open("wb") as log:
            process = subprocess.run(command, cwd=attempt_dir, stdout=log,
                                     stderr=subprocess.STDOUT, check=False)
    except KeyboardInterrupt:
        attempt_record.update({"status": "INTERRUPTED", "end_time": utc_now(),
                               "error": "KeyboardInterrupt"})
        running_manifest.update({"status": "INTERRUPTED", "end_time": utc_now(),
                                 "attempts": attempts, "latest_attempt": attempt_record})
        atomic_write_json(case_manifest_path, running_manifest)
        raise
    except OSError as error:
        process = None
        attempt_record.update({"status": "FAILED", "end_time": utc_now(),
                               "error": repr(error)})

    exit_code = process.returncode if process is not None else 127
    end_time = utc_now()
    summary: dict[str, Any] | None = None
    status = "FAILED"
    error_text = None
    if exit_code == 0:
        try:
            verify_effective_config(output_dir, condition)
            summary = summarize_native_output(output_dir, int(row["wave_position"]), condition)
            summary["native_cuda_log_evidence"] = require_native_cuda_evidence(log_path)
            if not keep_maps:
                for map_path in (output_dir / "csi_metrics").rglob("*.npy"):
                    map_path.unlink()
                summary["npy_maps_retained"] = False
            atomic_write_json(attempt_dir / "compact_metrics.json", summary)
            status = "COMPLETED"
        except Exception as error:
            error_text = repr(error)
    else:
        error_text = f"Native CUDA executable returned {exit_code}"

    attempt_record.update({
        "status": status,
        "end_time": end_time,
        "exit_code": exit_code,
        "stdout_stderr_log": str(log_path),
        "gpu_after": gpu_snapshot(),
        "summary": summary,
    })
    if error_text:
        attempt_record["error"] = error_text
    final_manifest = {
        "schema": "pgrcc.r24.case.v1",
        "block_id": block_id,
        "case_id": case_id,
        "status": status,
        "exit_code": exit_code,
        "runtime_xml_sha256": runtime_xml_sha,
        "attempts": attempts,
        "latest_attempt": {
            "attempt_dir": attempt_name,
            "summary": summary,
            "error": error_text,
        },
        "updated_at": end_time,
    }
    atomic_write_json(case_manifest_path, final_manifest)
    return {"block_id": block_id, "case_id": case_id, "status": status,
            "exit_code": exit_code, "summary": summary, "error": error_text}


def source_identity(source_root: Path) -> dict[str, Any]:
    hashes = {}
    for relative in SOURCE_FILES:
        path = source_root / relative
        if not path.is_file():
            raise FileNotFoundError(f"required 7kg source file missing: {path}")
        hashes[relative] = sha256_file(path)
    try:
        commit = subprocess.run(["git", "-C", str(source_root), "rev-parse", "HEAD"],
                                text=True, stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, check=True, timeout=5).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        commit = "unknown (source tree has no readable Git commit)"
    return {"git_commit": commit, "sha256_by_source_file": hashes}


def run_matrix(args: argparse.Namespace) -> int:
    for path, label in ((args.binary, "CUDA binary"), (args.base_xml, "base XML"),
                        (args.blocks_csv, "R23 block index"),
                        (args.input_manifest, "R23 input manifest")):
        if not path.is_file():
            raise FileNotFoundError(f"{label} is missing: {path}")
    if not os.access(args.binary, os.X_OK):
        raise PermissionError(f"CUDA binary is not executable: {args.binary}")
    output_root = args.output_root.resolve()
    output_root.mkdir(parents=True, exist_ok=True)
    rows = select_blocks(read_block_rows(args.blocks_csv), args.phase, args.block_id)
    if args.limit_blocks > 0:
        rows = rows[:args.limit_blocks]
    binary_sha = sha256_file(args.binary)
    sources = source_identity(args.source_root)
    matrix_manifest_path = output_root / "matrix_manifest.json"
    matrix_manifest = {
        "schema": "pgrcc.r24.matrix.v1",
        "design_version": "R24-A2-disjoint-range-v2",
        "phase": args.phase,
        "updated_at": utc_now(),
        "status": "IN_PROGRESS",
        "base_xml": str(args.base_xml.resolve()),
        "base_xml_sha256": sha256_file(args.base_xml),
        "binary": str(args.binary.resolve()),
        "binary_sha256": binary_sha,
        "source_identity": sources,
        "blocks_csv": str(args.blocks_csv.resolve()),
        "blocks_csv_sha256": sha256_file(args.blocks_csv),
        "input_manifest": str(args.input_manifest.resolve()),
        "input_manifest_sha256": sha256_file(args.input_manifest),
        "conditions_per_block": [f"A{a}D{d}" for a in range(4) for d in range(3)],
        "a2_calibration": {
            "sample_interval_start_inclusive": A2_CALIBRATION_START,
            "sample_interval_end_exclusive": A2_CALIBRATION_END,
            "window_samples": A2_WINDOW_SAMPLES,
            "window_selection": "maximum_channel1_mean_power",
            "selected_estimator": "least_squares_envelope_ratio",
            "coefficient_definition": "sum(abs(channel1)*abs(channel2))/sum(abs(channel2)^2)",
            "evaluation_range_map_samples": [0, RANGE_REFERENCE_LIMIT],
            "matched_filter_pulse_support_samples": 120,
            "gap_after_evaluation_range_samples": A2_CALIBRATION_START - RANGE_REFERENCE_LIMIT,
            "calibration_evaluation_overlap": False,
        },
        "selected_blocks": [{"block_id": row_key(row), **row} for row in rows],
        "results": [],
    }
    atomic_write_json(matrix_manifest_path, matrix_manifest)
    failures = 0
    for row in rows:
        block_id = row_key(row)
        block_cases = output_root / "cases" / block_id
        all_complete = all(is_complete_case(block_cases / f"A{a}D{d}")
                           for a in range(4) for d in range(3))
        if all_complete:
            print(f"SKIP block={block_id} all 12 conditions already complete", flush=True)
            continue
        input_path, extraction = load_or_extract_block(
            row, args.raw_root, args.blocks_csv, args.input_manifest,
            output_root, matrix_manifest,
        )
        p1, p2 = amplitude_power_profiles(input_path)
        a2 = estimate_a2_from_reference_band(p1, p2)
        values = condition_values_for_block(
            row, float(a2["least_squares_envelope_ratio"])
        )
        block_metadata = {
            "block_id": block_id,
            "r23_row": row,
            "input_sha256": extraction["selected_block_sha256"],
            "extraction_manifest": extraction,
            "a2_estimators": a2,
            "a2_selected_method": "least_squares_envelope_ratio",
            "a2_selected_coefficient": values["a2_coefficient"],
            "d2_method": "R23 12_d3_delta_tau_ns (Huber weighted phase-slope fit)",
            "d2_delay_ns": float(row["12_d3_delta_tau_ns"]),
            "d2_r2": float(row["12_d3_r2"]),
        }
        atomic_write_json(output_root / "blocks" / f"{block_id}.json", block_metadata)
        print(f"BLOCK {block_id} A2={values['a2_coefficient']:.9f} "
              f"D2={values['d2_delay_ns']:+.6f}ns R2={values['d2_r2']:.4f}", flush=True)
        for amp_method in ("A0", "A1", "A2", "A3"):
            for delay_method in ("D0", "D1", "D2"):
                result = run_case(
                    row, amp_method, delay_method, {}, values, input_path,
                    extraction, args.base_xml, args.binary, output_root,
                    binary_sha, sources,
                    keep_maps=should_keep_maps(args.phase, args.discard_pilot_maps,
                                               args.retain_maps),
                )
                matrix_manifest["results"].append(result)
                atomic_write_json(matrix_manifest_path, matrix_manifest)
                print(f"{result['status']} {block_id} {result['case_id']} "
                      f"exit={result.get('exit_code', 0)}", flush=True)
                if result["status"] not in {"COMPLETED", "SKIPPED_COMPLETED"}:
                    failures += 1
        try:
            input_path.unlink()
        except FileNotFoundError:
            pass
        try:
            (output_root / "_temporary_inputs" / f"{block_id}.manifest.json").unlink()
        except FileNotFoundError:
            pass
    matrix_manifest["updated_at"] = utc_now()
    matrix_manifest["results"] = [
        collect_case_result(output_root, row, amp_method, delay_method)
        for row in rows
        for amp_method in ("A0", "A1", "A2", "A3")
        for delay_method in ("D0", "D1", "D2")
    ]
    matrix_manifest["status"] = "COMPLETED" if failures == 0 else "COMPLETED_WITH_CASE_FAILURES"
    matrix_manifest["failed_cases_this_invocation"] = failures
    atomic_write_json(matrix_manifest_path, matrix_manifest)
    return 0 if failures == 0 else 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", choices=("pilot", "evaluation"), default="pilot")
    parser.add_argument("--raw-root", type=Path, default=DEFAULT_RAW_ROOT)
    parser.add_argument("--blocks-csv", type=Path, default=DEFAULT_BLOCKS_CSV)
    parser.add_argument("--input-manifest", type=Path, default=DEFAULT_INPUT_MANIFEST)
    parser.add_argument("--base-xml", type=Path, default=DEFAULT_BASE_XML)
    parser.add_argument("--binary", type=Path, default=DEFAULT_BINARY)
    parser.add_argument("--source-root", type=Path, default=DEFAULT_SOURCE_ROOT)
    parser.add_argument("--output-root", type=Path, default=DEFAULT_OUTPUT_ROOT)
    parser.add_argument("--limit-blocks", type=int, default=0,
                        help="run the first N selected blocks; 0 means all")
    parser.add_argument("--block-id", default="",
                        help="run one selected block by its frozen R23 identity")
    parser.add_argument("--retain-maps", action="store_true",
                        help="retain full CSI/RD maps for an explicitly selected block")
    parser.add_argument("--discard-pilot-maps", action="store_true",
                        help="delete per-cell arrays after pilot metrics are compacted")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.limit_blocks < 0:
        raise SystemExit("--limit-blocks must be zero or positive")
    raise SystemExit(run_matrix(args))


if __name__ == "__main__":
    main()
