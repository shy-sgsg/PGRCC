#!/usr/bin/env python3
"""Stream Type-2 Miyun recordings and screen relative channel delay.

No raw data is copied. The reader joins packet bytes across the capture's
fixed-size file shards, validates the protocol framing, and records SHA-256
for each shard while it is read. Delay estimates are exploratory effective
slopes: this script does not claim they are hardware group-delay truth.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import struct
import sys
import tempfile
import time
from pathlib import Path
from typing import Iterable, Iterator

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts"))
from estimate_channel_delay import estimate_from_raw_time_arrays  # noqa: E402

HEADER_BYTES = 256
PULSE_LEN = 8192
CHANNEL_COUNT = 4
PACKET_BYTES = HEADER_BYTES + PULSE_LEN * CHANNEL_COUNT * 2 * 2
PRTS_PER_BEAM = 256
SAMPLE_RATE_HZ = 120_000_000.0
CAPTURE_RE = re.compile(r"^(245kmMMTI\d{14})_(\d+)\.dat$")
SELECTED_WAVES = tuple(range(2, 16))
WINDOW_WAVES = (8,)
WINDOW_LEN = 128
TOP_WINDOWS = 3


def packet_wave(packet: memoryview) -> int:
    return struct.unpack_from(">H", packet, 14)[0]


def packet_counter(packet: memoryview) -> int:
    return struct.unpack_from(">I", packet, 20)[0]


def packet_utc(packet: memoryview) -> float:
    return struct.unpack_from("<I", packet, 96)[0] / 1000.0


def packet_navigation(packet: memoryview) -> dict[str, float]:
    return {
        "lat_deg": struct.unpack_from("<d", packet, 104)[0],
        "lon_deg": struct.unpack_from("<d", packet, 112)[0],
        "height_m": struct.unpack_from("<d", packet, 120)[0],
        "vn_mps": struct.unpack_from("<f", packet, 128)[0],
        "ve_mps": struct.unpack_from("<f", packet, 132)[0],
        "vd_mps": struct.unpack_from("<f", packet, 136)[0],
        "heading_deg": struct.unpack_from("<d", packet, 160)[0],
    }


def validate_packet(packet: memoryview, packet_bytes: int = PACKET_BYTES) -> None:
    if len(packet) != packet_bytes:
        raise ValueError(f"bad packet length {len(packet)} != {packet_bytes}")
    if packet[9:13] != packet_bytes.to_bytes(4, "little"):
        raise ValueError("protocol packet-length field mismatch")
    if bytes(packet[:8]) != b"\x5a" * 8 or bytes(packet[248:256]) != b"\x5b" * 8:
        raise ValueError("protocol frame magic mismatch")


def iter_packet_frames(
    paths: list[Path], file_records: list[dict[str, object]],
    chunk_bytes: int = 16 << 20, allow_trailing_partial: bool = False,
) -> Iterator[tuple[memoryview, str]]:
    """Yield fixed-size PRT views while carrying partial PRTs across shards."""
    carry = bytearray()
    for path in paths:
        digest = hashlib.sha256()
        size = 0
        with path.open("rb") as source:
            while True:
                chunk = source.read(chunk_bytes)
                if not chunk:
                    break
                digest.update(chunk)
                size += len(chunk)
                combined = carry + chunk
                complete_bytes = (len(combined) // PACKET_BYTES) * PACKET_BYTES
                for offset in range(0, complete_bytes, PACKET_BYTES):
                    frame = memoryview(combined)[offset : offset + PACKET_BYTES]
                    validate_packet(frame)
                    yield frame, path.name
                carry = bytearray(combined[complete_bytes:])
        file_records.append(
            {"name": path.name, "bytes": size, "sha256": digest.hexdigest()}
        )
    if carry:
        if not allow_trailing_partial:
            raise ValueError(f"capture ends with {len(carry)} non-packet bytes")
        if file_records:
            file_records[-1]["trailing_partial_bytes"] = len(carry)


def complex_channel(packet_matrix: np.ndarray, channel_zero_based: int) -> np.ndarray:
    samples = packet_matrix[:, HEADER_BYTES:].view("<i2").reshape(
        PRTS_PER_BEAM, PULSE_LEN, CHANNEL_COUNT * 2
    )
    i = samples[:, :, 2 * channel_zero_based].astype(np.float32)
    q = samples[:, :, 2 * channel_zero_based + 1].astype(np.float32)
    return i + 1j * q


def estimate_bundle(x1: np.ndarray, x2: np.ndarray) -> dict[str, float | int | None]:
    result = estimate_from_raw_time_arrays(x1, x2, SAMPLE_RATE_HZ, 80.0)
    out: dict[str, float | int | None] = {}
    for name, value in result["aggregate"].items():
        key = {"D1_ordinary_LS": "d1", "D2_weighted_LS": "d2",
               "D3_Huber_weighted_LS": "d3"}[name]
        for field in ("delta_tau_ns", "r2", "rmse_rad", "frequency_bin_count"):
            out[f"{key}_{field}"] = value.get(field)
    return out


def time_domain_fractional_lag_ns(x1: np.ndarray, x2: np.ndarray) -> float | None:
    """Oversampled inverse-DFT cross-correlation peak.

    Positive lag means channel 2 is delayed relative to channel 1. The local
    cross-correlation peak is a screening estimate, not a calibrated delay.
    """
    n = x1.shape[1]
    oversample = 16
    spectrum1 = np.fft.fft(x1, axis=1)
    spectrum2 = np.fft.fft(x2, axis=1)
    cross = np.sum(spectrum2 * np.conj(spectrum1), axis=0)
    cross_shifted = np.fft.fftshift(cross)
    padded = np.zeros(n * oversample, dtype=np.complex128)
    start = (padded.size - n) // 2
    padded[start:start + n] = cross_shifted
    correlation = np.fft.ifft(np.fft.ifftshift(padded))
    index = np.arange(padded.size)
    lag_samples = np.where(index <= padded.size // 2,
                           index / oversample,
                           (index - padded.size) / oversample)
    valid = np.abs(lag_samples) <= 2.0
    score = np.abs(correlation[valid])
    lag = lag_samples[valid]
    if score.size == 0 or not np.all(np.isfinite(score)):
        return None
    return float(lag[int(np.argmax(score))] / SAMPLE_RATE_HZ * 1.0e9)


def strongest_windows(power: np.ndarray) -> list[tuple[int, float]]:
    if power.size < WINDOW_LEN:
        return []
    smooth = np.convolve(power, np.ones(WINDOW_LEN, dtype=np.float64) / WINDOW_LEN,
                         mode="valid")
    candidates = np.flatnonzero(
        (smooth >= np.r_[smooth[0], smooth[:-1]]) &
        (smooth >= np.r_[smooth[1:], smooth[-1]])
    )
    order = sorted(candidates.tolist(), key=lambda i: smooth[i], reverse=True)
    chosen: list[tuple[int, float]] = []
    for start in order:
        if all(abs(start - old_start) >= WINDOW_LEN for old_start, _ in chosen):
            chosen.append((start, float(smooth[start])))
        if len(chosen) == TOP_WINDOWS:
            break
    return chosen


def _phase_slope_self_test() -> dict[str, object]:
    rng = np.random.default_rng(2307)
    sample_count = 2048
    pulse_count = 12
    delay_samples = 0.20
    x1 = (rng.normal(size=(pulse_count, sample_count)) +
          1j * rng.normal(size=(pulse_count, sample_count))).astype(np.complex128)
    frequency = np.fft.fftfreq(sample_count, d=1.0 / SAMPLE_RATE_HZ)
    x2 = np.fft.ifft(
        np.fft.fft(x1, axis=1) *
        np.exp(-2j * np.pi * frequency[None, :] * delay_samples / SAMPLE_RATE_HZ),
        axis=1,
    )
    expected_ns = delay_samples / SAMPLE_RATE_HZ * 1e9
    estimates = estimate_bundle(x1, x2)
    for key in ("d1_delta_tau_ns", "d2_delta_tau_ns", "d3_delta_tau_ns"):
        value = estimates[key]
        if value is None or abs(float(value) - expected_ns) > 0.05:
            raise AssertionError(f"{key} sign/unit check failed: {value}, expected {expected_ns}")
    xcorr_ns = time_domain_fractional_lag_ns(x1, x2)
    if xcorr_ns is None or abs(xcorr_ns - expected_ns) > 0.6:
        raise AssertionError(f"cross-correlation sign check failed: {xcorr_ns}")

    frame_bytes = 272
    packets = []
    for wave in (1, 2, 3):
        p = bytearray(frame_bytes)
        p[:8] = b"\x5a" * 8
        p[9:13] = frame_bytes.to_bytes(4, "little")
        p[14:16] = wave.to_bytes(2, "big")
        p[248:256] = b"\x5b" * 8
        packets.append(bytes(p))
    stream = b"".join(packets)
    fragments = [stream[:100], stream[100:frame_bytes + 31],
                 stream[frame_bytes + 31:2 * frame_bytes + 9],
                 stream[2 * frame_bytes + 9:]]
    joined = b"".join(fragments)
    decoded = []
    carry = bytearray()
    for chunk in fragments:
        combined = carry + chunk
        complete = len(combined) // frame_bytes * frame_bytes
        for offset in range(0, complete, frame_bytes):
            frame = memoryview(combined)[offset:offset + frame_bytes]
            validate_packet(frame, frame_bytes)
            decoded.append(packet_wave(frame))
        carry = bytearray(combined[complete:])
    if carry or decoded != [1, 2, 3] or len(joined) != 3 * frame_bytes:
        raise AssertionError("packet-shard carry check failed")

    # A complete capture can still end with bytes from an incomplete final
    # PRT. Full-stream scanning must report that tail instead of rejecting the
    # entire capture; a first-shard screen must be labelled partial.
    global PRTS_PER_BEAM, SELECTED_WAVES, WINDOW_WAVES
    saved = (PRTS_PER_BEAM, SELECTED_WAVES, WINDOW_WAVES)
    try:
        PRTS_PER_BEAM = 1
        SELECTED_WAVES = ()
        WINDOW_WAVES = ()

        def small_frame(counter: int) -> bytes:
            p = bytearray(PACKET_BYTES)
            p[:8] = b"\x5a" * 8
            p[9:13] = PACKET_BYTES.to_bytes(4, "little")
            p[14:16] = (1).to_bytes(2, "big")
            p[20:24] = counter.to_bytes(4, "big")
            p[248:256] = b"\x5b" * 8
            return bytes(p)

        with tempfile.TemporaryDirectory(prefix="r23_stream_selftest_") as tmp:
            root = Path(tmp) / "raw"
            root.mkdir()
            capture_names = (
                "245kmMMTI20261120222139",
                "245kmMMTI20261120222543",
                "245kmMMTI20261120222938",
                "245kmMMTI20261120223329",
            )
            for capture in capture_names:
                (root / f"{capture}_1.dat").write_bytes(small_frame(1))
                (root / f"{capture}_2.dat").write_bytes(small_frame(2) + b"tail!")

            full = run_analysis(root, Path(tmp) / "full", (0,), 0)
            if full["analysis_status"] != "full_capture_stream_scan":
                raise AssertionError("full capture scan was not labelled full")
            if any(value["trailing_partial_bytes"] != 5
                   for value in full["capture_counts"].values()):
                raise AssertionError("final partial PRT bytes were not recorded")

            partial = run_analysis(root, Path(tmp) / "partial", (0,), 1)
            if partial["analysis_status"] != "partial_capture_stream_screen":
                raise AssertionError("first-shard screen was not labelled partial")
    finally:
        PRTS_PER_BEAM, SELECTED_WAVES, WINDOW_WAVES = saved
    return {
        "status": "passed",
        "expected_delay_ns": expected_ns,
        "d1_d2_d3": estimates,
        "time_domain_cross_correlation_ns": xcorr_ns,
        "packet_split_join": "passed across non-PRT-aligned chunk boundaries",
        "full_capture_tail_and_scope": "passed",
    }


def capture_shards(root: Path) -> dict[str, list[Path]]:
    captures: dict[str, list[tuple[int, Path]]] = {}
    for path in root.iterdir():
        match = CAPTURE_RE.match(path.name)
        if match and path.is_file():
            captures.setdefault(match.group(1), []).append((int(match.group(2)), path))
    return {
        name: [path for _, path in sorted(entries)]
        for name, entries in sorted(captures.items())
    }


def process_block(
    capture: str, cycle: int, wave: int, block: bytearray,
    first_header: memoryview, last_header: memoryview,
) -> tuple[dict[str, object], list[dict[str, object]]]:
    packet_matrix = np.frombuffer(block, dtype=np.uint8).reshape(PRTS_PER_BEAM, PACKET_BYTES)
    channels = [complex_channel(packet_matrix, c) for c in (0, 1, 3)]
    x1, x2, x4 = channels
    power_by_channel = [
        np.mean(x.real * x.real + x.imag * x.imag, dtype=np.float64)
        for x in channels
    ]
    rms = [math.sqrt(float(value)) for value in power_by_channel]
    d12 = estimate_bundle(x1, x2)
    d14 = estimate_bundle(x1, x4)
    ch3 = packet_matrix[:, HEADER_BYTES:].view("<i2").reshape(
        PRTS_PER_BEAM, PULSE_LEN, CHANNEL_COUNT * 2
    )[:, :, 4:6]
    ch3_nonzero = int(np.count_nonzero(ch3))
    xcorr12 = time_domain_fractional_lag_ns(x1, x2)
    xcorr14 = time_domain_fractional_lag_ns(x1, x4)
    nav0 = packet_navigation(first_header)
    nav1 = packet_navigation(last_header)
    row: dict[str, object] = {
        "capture": capture,
        "cycle_index": cycle,
        "wave_position": wave,
        "prt_count": PRTS_PER_BEAM,
        "utc_start_s": packet_utc(first_header),
        "utc_end_s": packet_utc(last_header),
        "lat_start_deg": nav0["lat_deg"],
        "lon_start_deg": nav0["lon_deg"],
        "height_start_m": nav0["height_m"],
        "speed_start_mps": math.sqrt(sum(nav0[k] ** 2 for k in ("vn_mps", "ve_mps", "vd_mps"))),
        "heading_start_deg": nav0["heading_deg"],
        "speed_end_mps": math.sqrt(sum(nav1[k] ** 2 for k in ("vn_mps", "ve_mps", "vd_mps"))),
        "ch1_rms_counts": rms[0],
        "ch2_rms_counts": rms[1],
        "ch4_rms_counts": rms[2],
        "ch2_over_ch1_amplitude": rms[1] / rms[0] if rms[0] else None,
        "ch4_over_ch1_amplitude": rms[2] / rms[0] if rms[0] else None,
        "ch3_nonzero_int16_values": ch3_nonzero,
        "ch3_total_int16_values": int(ch3.size),
        "xcorr_12_effective_delay_ns": xcorr12,
        "xcorr_14_effective_delay_ns": xcorr14,
    }
    for prefix, values in (("12", d12), ("14", d14)):
        for name, value in values.items():
            row[f"{prefix}_{name}"] = value

    windows: list[dict[str, object]] = []
    if wave in WINDOW_WAVES:
        p1 = np.mean(x1.real * x1.real + x1.imag * x1.imag, axis=0, dtype=np.float64)
        for rank, (start, mean_power) in enumerate(strongest_windows(p1), start=1):
            stop = start + WINDOW_LEN
            window12 = estimate_bundle(x1[:, start:stop], x2[:, start:stop])
            window14 = estimate_bundle(x1[:, start:stop], x4[:, start:stop])
            record: dict[str, object] = {
                "capture": capture, "cycle_index": cycle, "wave_position": wave,
                "rank_by_ch1_power": rank, "sample_start": start,
                "sample_end_exclusive": stop,
                "mean_ch1_power_counts2": mean_power,
            }
            for prefix, values in (("12", window12), ("14", window14)):
                for name, value in values.items():
                    record[f"{prefix}_{name}"] = value
            windows.append(record)
    return row, windows


def run_analysis(
    raw_root: Path, out_dir: Path, selected_cycles: tuple[int, ...],
    max_shards_per_capture: int,
) -> dict[str, object]:
    captures = capture_shards(raw_root)
    if len(captures) != 4:
        raise ValueError(f"expected 4 numbered recordings, found {len(captures)}")
    out_dir.mkdir(parents=True, exist_ok=True)
    block_path = out_dir / "miyun_channel_delay_blocks.csv"
    window_path = out_dir / "miyun_channel_delay_top_windows.csv"
    input_records: list[dict[str, object]] = []
    capture_inventory: list[dict[str, object]] = []
    counts: dict[str, dict[str, int]] = {}
    total_bytes = total_packets = selected_count = 0
    started = time.monotonic()
    block_fields: list[str] | None = None
    window_fields: list[str] | None = None

    with block_path.open("w", newline="", encoding="utf-8") as block_file, \
         window_path.open("w", newline="", encoding="utf-8") as window_file:
        block_writer = None
        window_writer = None
        for capture, all_paths in captures.items():
            paths = all_paths[:max_shards_per_capture] if max_shards_per_capture else all_paths
            for source_path in all_paths:
                capture_inventory.append({
                    "capture": capture,
                    "name": source_path.name,
                    "bytes": source_path.stat().st_size,
                    "scanned": source_path in paths,
                })
            count = {"valid_packets": 0, "complete_wave_blocks": 0,
                     "partial_wave_blocks": 0, "selected_complete_blocks": 0,
                     "prt_counter_discontinuities": 0,
                     "source_file_count": len(all_paths),
                     "scanned_file_count": len(paths)}
            counts[capture] = count
            input_record_start = len(input_records)
            current_wave: int | None = None
            current_cycle = 0
            last_counter: int | None = None
            block = bytearray()
            first_header: memoryview | None = None
            last_header: memoryview | None = None
            current_block_count = 0

            def finish_block() -> None:
                nonlocal block_writer, window_writer, block_fields, window_fields
                nonlocal selected_count
                if current_wave is None or current_block_count == 0:
                    return
                if current_block_count == PRTS_PER_BEAM:
                    count["complete_wave_blocks"] += 1
                    if (current_wave in SELECTED_WAVES and
                            current_cycle in selected_cycles):
                        assert first_header is not None and last_header is not None
                        row, window_rows = process_block(
                            capture, current_cycle, current_wave, block,
                            first_header, last_header,
                        )
                        if block_fields is None:
                            block_fields = list(row)
                            block_writer = csv.DictWriter(block_file, fieldnames=block_fields)
                            block_writer.writeheader()
                        block_writer.writerow(row)
                        if window_rows and window_fields is None:
                            window_fields = list(window_rows[0])
                            window_writer = csv.DictWriter(window_file, fieldnames=window_fields)
                            window_writer.writeheader()
                        if window_writer:
                            window_writer.writerows(window_rows)
                        count["selected_complete_blocks"] += 1
                        selected_count += 1
                else:
                    count["partial_wave_blocks"] += 1

            for packet, _filename in iter_packet_frames(
                    paths, input_records,
                    allow_trailing_partial=True):
                wave = packet_wave(packet)
                counter = packet_counter(packet)
                if last_counter is not None and counter != ((last_counter + 1) & 0xFFFFFFFF):
                    count["prt_counter_discontinuities"] += 1
                last_counter = counter
                count["valid_packets"] += 1
                total_packets += 1

                if current_wave is None:
                    current_wave = wave
                elif wave != current_wave:
                    finish_block()
                    if wave < current_wave:
                        current_cycle += 1
                    current_wave = wave
                    block = bytearray()
                    first_header = None
                    last_header = None
                    current_block_count = 0
                if first_header is None:
                    first_header = memoryview(bytes(packet[:HEADER_BYTES]))
                last_header = memoryview(bytes(packet[:HEADER_BYTES]))
                if wave in SELECTED_WAVES and current_cycle in selected_cycles:
                    block.extend(packet)
                current_block_count += 1
            finish_block()
            count["trailing_partial_bytes"] = sum(
                int(record.get("trailing_partial_bytes", 0))
                for record in input_records[input_record_start:]
            )
            counts[capture]["scan_cycles_observed"] = current_cycle + 1
            count["source_bytes"] = sum(path.stat().st_size for path in all_paths)
            count["scanned_bytes"] = sum(path.stat().st_size for path in paths)
            total_bytes += count["scanned_bytes"]
            print(
                f"[CAPTURE] {capture} packets={count['valid_packets']} "
                f"complete_waves={count['complete_wave_blocks']} "
                f"selected={count['selected_complete_blocks']} "
                f"partial_waves={count['partial_wave_blocks']} "
                f"counter_discontinuities={count['prt_counter_discontinuities']}",
                flush=True,
            )

    elapsed = time.monotonic() - started
    all_capture_shards_scanned = all(
        value["scanned_file_count"] == value["source_file_count"]
        for value in counts.values()
    )
    sample_scope = (
        "all numbered capture shards read, protocol-validated, and SHA-256 hashed; "
        "signal estimates computed only for configured cycles and wave positions"
        if all_capture_shards_scanned else
        "selected leading shards read and hashed; remaining shards inventoried only"
    )
    summary = {
        "analysis": "real-data screening, effective channel delay and amplitude ratios",
        "raw_root_local_only": "omitted from public manifest; identify sampled inputs by filename, size, and SHA-256",
        "raw_data_copied": False,
        "capture_count": len(captures),
        "source_file_count": len(capture_inventory),
        "scanned_file_count": len(input_records),
        "source_bytes": sum(int(item["bytes"]) for item in capture_inventory),
        "scanned_bytes": total_bytes,
        "valid_packet_count": total_packets,
        "packet_bytes": PACKET_BYTES,
        "protocol": {"header_bytes": HEADER_BYTES, "iq_format": "little-endian int16 I/Q",
                     "pulse_len": PULSE_LEN, "interleaved_channels": CHANNEL_COUNT},
        "analysis_config_assumptions": {
            "sample_rate_hz_from_replay_xml": SAMPLE_RATE_HZ,
            "selected_wave_positions": list(SELECTED_WAVES),
            "selected_cycle_indices": list(selected_cycles),
            "selected_cycle_basis": "small stratified diagnostic sample; cycle indices are zero-based within each capture",
            "window_wave_positions": list(WINDOW_WAVES),
            "max_shards_per_capture": max_shards_per_capture,
            "sample_scope": sample_scope,
            "selected_wave_basis": "interior wave positions 2..15; endpoints 1 and 16 excluded",
            "selected_blocks_per_wave": PRTS_PER_BEAM,
            "frequency_support_percentile": 80.0,
            "window_len_samples": WINDOW_LEN,
            "windows_per_selected_block": TOP_WINDOWS,
            "delay_sign": "positive means channel 2 is delayed relative to channel 1",
        },
        "capture_counts": counts,
        "capture_file_inventory": capture_inventory,
        "scanned_input_files_with_sha256": input_records,
        "outputs": {"blocks_csv": block_path.name, "top_windows_csv": window_path.name},
        "elapsed_seconds": elapsed,
        "analysis_status": ("full_capture_stream_scan" if all_capture_shards_scanned
                             else "partial_capture_stream_screen"),
        "interpretation_limit": (
            "No independent hardware delay truth or verified static-reflector labels; "
            "D1/D2/D3 and cross-correlation outputs are effective scene-weighted observables."
        ),
    }
    manifest_path = out_dir / "miyun_channel_delay_input_manifest.json"
    manifest_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
                             encoding="utf-8")
    print(f"[DONE] packets={total_packets} selected_blocks={selected_count} "
          f"bytes={total_bytes} elapsed_s={elapsed:.1f}", flush=True)
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-root", type=Path,
                        help="local directory holding the numbered Type-2 recording shards")
    parser.add_argument("--out-dir", type=Path)
    parser.add_argument("--selected-cycles", default="0",
                        help="comma-separated zero-based scan cycle indices per capture")
    parser.add_argument("--max-shards-per-capture", type=int, default=1,
                        help="read/hash only the first N shards of each capture; 0 scans all shards")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        print(json.dumps(_phase_slope_self_test(), ensure_ascii=False, indent=2))
        return 0
    if args.raw_root is None:
        parser.error("--raw-root is required unless --self-test is used")
    if args.out_dir is None:
        parser.error("--out-dir is required unless --self-test is used")
    try:
        selected_cycles = tuple(sorted({int(value.strip())
                                        for value in args.selected_cycles.split(",")
                                        if value.strip()}))
    except ValueError as exc:
        parser.error(f"invalid --selected-cycles value: {exc}")
    if not selected_cycles or selected_cycles[0] < 0:
        parser.error("--selected-cycles must contain non-negative integers")
    if args.max_shards_per_capture < 0:
        parser.error("--max-shards-per-capture must be non-negative")
    run_analysis(args.raw_root, args.out_dir, selected_cycles,
                 args.max_shards_per_capture)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
