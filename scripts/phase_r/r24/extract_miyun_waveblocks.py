#!/usr/bin/env python3
"""Locate and temporarily extract exact 256-PRT blocks from R23's raw scan."""

from __future__ import annotations

import argparse
import bisect
import csv
import hashlib
import json
import math
import re
import struct
from pathlib import Path
from typing import BinaryIO, Iterable

import numpy as np


HEADER_BYTES = 256
PACKET_BYTES = 131_328
PRTS_PER_BEAM = 256
PULSE_LEN = 8192
CHANNEL_COUNT = 4
PRF_HZ = 2000.0
CAPTURE_RE = re.compile(r"^(245kmMMTI\d{14})_(\d+)\.dat$")


class ShardedByteReader:
    """Read the bytewise concatenation of numbered capture shards."""

    def __init__(self, paths: Iterable[Path], packet_bytes: int = PACKET_BYTES):
        self.paths = [Path(path) for path in paths]
        if not self.paths:
            raise ValueError("no source shards provided")
        self.packet_bytes = int(packet_bytes)
        self.sizes = [path.stat().st_size for path in self.paths]
        self.ends: list[int] = []
        total = 0
        for size in self.sizes:
            total += size
            self.ends.append(total)
        self.total_bytes = total
        self._handles: dict[int, BinaryIO] = {}

    def __enter__(self) -> "ShardedByteReader":
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        self.close()

    def close(self) -> None:
        for handle in self._handles.values():
            handle.close()
        self._handles.clear()

    def segments(self, offset: int, count: int) -> list[dict[str, int | str]]:
        if offset < 0 or count < 0 or offset + count > self.total_bytes:
            raise ValueError("requested byte range is outside source shards")
        result = []
        remaining = count
        while remaining:
            index = bisect.bisect_right(self.ends, offset)
            prior_end = self.ends[index - 1] if index else 0
            local = offset - prior_end
            take = min(remaining, self.sizes[index] - local)
            result.append({"name": self.paths[index].name,
                           "offset": local, "bytes": take})
            offset += take
            remaining -= take
        return result

    def read_at(self, offset: int, count: int) -> bytes:
        if offset < 0 or count < 0 or offset + count > self.total_bytes:
            raise ValueError("requested byte range is outside source shards")
        out = bytearray()
        remaining = count
        while remaining:
            index = bisect.bisect_right(self.ends, offset)
            prior_end = self.ends[index - 1] if index else 0
            local = offset - prior_end
            take = min(remaining, self.sizes[index] - local)
            handle = self._handles.get(index)
            if handle is None:
                handle = self.paths[index].open("rb")
                self._handles[index] = handle
            handle.seek(local)
            chunk = handle.read(take)
            if len(chunk) != take:
                raise OSError(f"short read from {self.paths[index]}")
            out.extend(chunk)
            offset += take
            remaining -= take
        return bytes(out)


def _decode_header(header: bytes, packet_bytes: int) -> dict[str, int | float] | None:
    if len(header) != HEADER_BYTES:
        return None
    if header[:8] != b"\x5a" * 8 or header[248:256] != b"\x5b" * 8:
        return None
    if struct.unpack_from("<I", header, 9)[0] != packet_bytes:
        return None
    return {
        "wave_position": struct.unpack_from(">H", header, 14)[0],
        "counter": struct.unpack_from(">I", header, 20)[0],
        "utc_ms": struct.unpack_from("<I", header, 96)[0],
    }


def locate_wave_block(
    reader: ShardedByteReader,
    approximate_start_prt: int,
    wave_position: int,
    utc_start_seconds: float,
    prt_count: int = PRTS_PER_BEAM,
    header_bytes: int = HEADER_BYTES,
    search_radius_prts: int = 4096,
) -> int:
    """Return the first PRT index of an exact wave run matching R23 identity."""
    if header_bytes != HEADER_BYTES:
        raise ValueError(f"unsupported protocol header size {header_bytes}")
    if prt_count <= 0 or search_radius_prts < 0:
        raise ValueError("invalid block length or search radius")
    if not math.isfinite(utc_start_seconds):
        raise ValueError("target block time must be finite")

    expected_utc_ms = int(round(utc_start_seconds * 1000.0))
    total_prts = reader.total_bytes // reader.packet_bytes
    center = max(0, int(approximate_start_prt))
    first = max(0, center - search_radius_prts)
    last = min(total_prts - prt_count, center + search_radius_prts)
    matches: list[int] = []
    rejected: list[str] = []

    def header_at(prt_index: int) -> dict[str, int | float] | None:
        raw = reader.read_at(prt_index * reader.packet_bytes, header_bytes)
        return _decode_header(raw, reader.packet_bytes)

    for start in range(first, last + 1):
        current = header_at(start)
        if (current is None or current["wave_position"] != wave_position or
                current["utc_ms"] != expected_utc_ms):
            continue
        previous = header_at(start - 1) if start > 0 else None
        if previous is not None and previous["wave_position"] == wave_position:
            continue

        prior_counter = int(current["counter"])
        valid = True
        for index in range(1, prt_count):
            item = header_at(start + index)
            if item is None:
                rejected.append("invalid header inside candidate")
                valid = False
                break
            if item["wave_position"] != wave_position:
                rejected.append("candidate has fewer than the required PRTs")
                valid = False
                break
            expected_counter = (prior_counter + 1) & 0xFFFFFFFF
            if item["counter"] != expected_counter:
                rejected.append("counter discontinuity inside candidate")
                valid = False
                break
            prior_counter = int(item["counter"])
        if not valid:
            continue

        after_index = start + prt_count
        if after_index < total_prts:
            after = header_at(after_index)
            if after is None:
                rejected.append("invalid header immediately after candidate")
                continue
            if after["wave_position"] == wave_position:
                rejected.append("candidate has more than the required PRTs")
                continue
        matches.append(start)

    if len(matches) != 1:
        detail = "; ".join(dict.fromkeys(rejected)) or "no matching full block"
        if len(matches) > 1:
            detail = f"ambiguous matching blocks at PRT indices {matches}"
        raise ValueError(
            f"could not uniquely locate capture block wave={wave_position} "
            f"utc={utc_start_seconds:.3f}s near PRT {center}: {detail}"
        )
    return matches[0]


def _packet_rms(block: bytes, prt_count: int) -> dict[str, float]:
    if len(block) != prt_count * PACKET_BYTES:
        raise ValueError("extracted block length does not match packet count")
    raw = np.empty((prt_count, PULSE_LEN, CHANNEL_COUNT * 2), dtype="<i2")
    view = memoryview(block)
    payload_bytes = (
        PULSE_LEN * CHANNEL_COUNT * 2 * np.dtype("<i2").itemsize
    )
    for index in range(prt_count):
        start = index * PACKET_BYTES + HEADER_BYTES
        stop = start + payload_bytes
        raw[index] = np.frombuffer(view[start:stop], dtype="<i2").reshape(
            PULSE_LEN, CHANNEL_COUNT * 2
        )
    result: dict[str, float] = {}
    for name, channel in (("ch1_rms_counts", 0), ("ch2_rms_counts", 1),
                          ("ch4_rms_counts", 3)):
        i = raw[:, :, channel * 2].astype(np.float64)
        q = raw[:, :, channel * 2 + 1].astype(np.float64)
        result[name] = float(np.sqrt(np.mean(i * i + q * q)))
    return result


def _header_navigation(header: bytes) -> dict[str, float]:
    vn = struct.unpack_from("<f", header, 128)[0]
    ve = struct.unpack_from("<f", header, 132)[0]
    vd = struct.unpack_from("<f", header, 136)[0]
    return {
        "utc_start_s": struct.unpack_from("<I", header, 96)[0] / 1000.0,
        "lat_start_deg": struct.unpack_from("<d", header, 104)[0],
        "lon_start_deg": struct.unpack_from("<d", header, 112)[0],
        "height_start_m": struct.unpack_from("<d", header, 120)[0],
        "speed_start_mps": math.sqrt(vn * vn + ve * ve + vd * vd),
        "heading_start_deg": struct.unpack_from("<d", header, 160)[0],
    }


def _validate_against_r23(block: bytes, row: dict[str, str]) -> dict[str, object]:
    if len(block) != PRTS_PER_BEAM * PACKET_BYTES:
        raise ValueError("selected block is not 256 complete PRTs")
    first_header = block[:HEADER_BYTES]
    last_header = block[(PRTS_PER_BEAM - 1) * PACKET_BYTES:
                        (PRTS_PER_BEAM - 1) * PACKET_BYTES + HEADER_BYTES]
    wave = int(row["wave_position"])
    previous_counter: int | None = None
    for index in range(PRTS_PER_BEAM):
        header = block[index * PACKET_BYTES:index * PACKET_BYTES + HEADER_BYTES]
        decoded = _decode_header(header, PACKET_BYTES)
        if decoded is None or decoded["wave_position"] != wave:
            raise ValueError(f"selected PRT {index} has invalid header or wrong wave")
        counter = int(decoded["counter"])
        if previous_counter is not None and counter != ((previous_counter + 1) & 0xFFFFFFFF):
            raise ValueError(f"selected block counter discontinuity at PRT {index}")
        previous_counter = counter

    navigation = _header_navigation(first_header)
    for key, value in navigation.items():
        expected = float(row[key])
        tolerance = 5.1e-4 if key == "utc_start_s" else 1.0e-8
        if abs(value - expected) > tolerance:
            raise ValueError(f"R23 {key} mismatch: extracted={value}, row={expected}")

    rms = _packet_rms(block, PRTS_PER_BEAM)
    rms_relative_error = {}
    for key, value in rms.items():
        expected = float(row[key])
        relative = abs(value - expected) / max(abs(expected), 1e-12)
        rms_relative_error[key] = relative
        if relative > 2e-6:
            raise ValueError(f"R23 {key} mismatch: relative error {relative}")

    return {
        "first_header": _header_navigation(first_header),
        "last_utc_s": _header_navigation(last_header)["utc_start_s"],
        "first_counter": struct.unpack_from(">I", first_header, 20)[0],
        "last_counter": struct.unpack_from(">I", last_header, 20)[0],
        "channel_rms_counts": rms,
        "channel_rms_relative_error": rms_relative_error,
    }


def load_capture_shards(raw_root: Path, capture: str) -> list[Path]:
    found = []
    for path in raw_root.iterdir():
        match = CAPTURE_RE.match(path.name)
        if match and match.group(1) == capture:
            found.append((int(match.group(2)), path))
    found.sort(key=lambda item: item[0])
    if not found:
        raise FileNotFoundError(f"no source shards found for {capture}")
    expected = list(range(1, len(found) + 1))
    actual = [index for index, _ in found]
    if actual != expected:
        raise ValueError(f"capture shard numbering has gaps: {actual}")
    return [path for _, path in found]


def extract_row(
    raw_root: Path,
    capture: str,
    row: dict[str, str],
    output_path: Path,
    input_manifest: dict[str, object],
    search_radius_prts: int = 4096,
) -> dict[str, object]:
    shards = load_capture_shards(raw_root, capture)
    expected_files = {
        str(item["name"]): item for item in input_manifest["scanned_input_files_with_sha256"]
    }
    for path in shards:
        expected = expected_files.get(path.name)
        if expected is None or int(expected["bytes"]) != path.stat().st_size:
            raise ValueError(f"current source shard disagrees with R23 inventory: {path.name}")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    target_utc = float(row["utc_start_s"])
    with ShardedByteReader(shards) as reader:
        first_header = reader.read_at(0, HEADER_BYTES)
        first = _decode_header(first_header, PACKET_BYTES)
        if first is None:
            raise ValueError("first capture PRT header is invalid")
        approximate = round((target_utc - float(first["utc_ms"]) / 1000.0) * PRF_HZ)
        start_prt = locate_wave_block(
            reader,
            approximate_start_prt=approximate,
            wave_position=int(row["wave_position"]),
            utc_start_seconds=target_utc,
            search_radius_prts=search_radius_prts,
        )
        byte_offset = start_prt * PACKET_BYTES
        byte_count = PRTS_PER_BEAM * PACKET_BYTES
        block = reader.read_at(byte_offset, byte_count)
        parity = _validate_against_r23(block, row)
        source_segments = reader.segments(byte_offset, byte_count)

    output_path.write_bytes(block)
    return {
        "capture": capture,
        "cycle_index": int(row["cycle_index"]),
        "wave_position": int(row["wave_position"]),
        "prt_count": PRTS_PER_BEAM,
        "packet_bytes": PACKET_BYTES,
        "source_global_prt_start": start_prt,
        "source_global_byte_offset": byte_offset,
        "source_byte_count": byte_count,
        "source_segments": source_segments,
        "source_shards": [
            {"name": name, "bytes": int(expected_files[name]["bytes"]),
             "sha256_full_scan": str(expected_files[name]["sha256"])}
            for name in dict.fromkeys(str(segment["name"]) for segment in source_segments)
        ],
        "selected_block_sha256": hashlib.sha256(block).hexdigest(),
        "r23_identity_parity": parity,
        "raw_data_copied_to_repository": False,
    }


def read_r23_row(blocks_csv: Path, capture: str, cycle: int, wave: int) -> dict[str, str]:
    found = []
    with blocks_csv.open(newline="", encoding="utf-8") as source:
        for row in csv.DictReader(source):
            if (row["capture"] == capture and int(row["cycle_index"]) == cycle and
                    int(row["wave_position"]) == wave):
                found.append(row)
    if len(found) != 1:
        raise ValueError(f"expected one R23 block row, found {len(found)}")
    return found[0]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-root", type=Path, required=True)
    parser.add_argument("--input-manifest", type=Path, required=True)
    parser.add_argument("--blocks-csv", type=Path, required=True)
    parser.add_argument("--capture", required=True)
    parser.add_argument("--cycle", type=int, required=True)
    parser.add_argument("--wave-position", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--search-radius-prts", type=int, default=4096)
    args = parser.parse_args()

    manifest = json.loads(args.input_manifest.read_text(encoding="utf-8"))
    row = read_r23_row(args.blocks_csv, args.capture, args.cycle, args.wave_position)
    result = extract_row(
        args.raw_root, args.capture, row, args.output, manifest,
        search_radius_prts=args.search_radius_prts,
    )
    sidecar = args.output.with_suffix(args.output.suffix + ".manifest.json")
    sidecar.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(args.output), **result}, indent=2))


if __name__ == "__main__":
    main()
