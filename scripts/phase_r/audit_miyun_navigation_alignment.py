#!/usr/bin/env python3
"""Audit whether candidate SBET exports align with Type-2 radar headers.

This is a metadata-only audit: it reads one header per capture and the small
navigation exports, and never copies or writes to the source data tree.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import struct
from pathlib import Path

import numpy as np

PACKET_BYTES = 131_328
HEADER_BYTES = 256
SBET_RECORD_BYTES = 17 * 8


def read_type2_header(path: Path) -> dict[str, float | int | str]:
    with path.open("rb") as stream:
        header = stream.read(HEADER_BYTES)
    if len(header) != HEADER_BYTES:
        raise ValueError(f"short Type-2 header: {path.name}")
    return {
        "filename": path.name,
        "filename_time_token": re.search(r"MMTI(\d{14})", path.name).group(1),
        "utc_s": struct.unpack_from("<I", header, 96)[0] / 1000.0,
        "lat_deg": struct.unpack_from("<d", header, 104)[0],
        "lon_deg": struct.unpack_from("<d", header, 112)[0],
        "height_m": struct.unpack_from("<d", header, 120)[0],
        "wave_position": struct.unpack_from(">H", header, 14)[0],
        "prt_counter": struct.unpack_from(">I", header, 20)[0],
    }


def interpolate_sbet(
    path: Path, time_s: float, radar_lat_deg: float | None = None,
    radar_lon_deg: float | None = None,
) -> dict[str, float | int | bool]:
    size = path.stat().st_size
    if size % SBET_RECORD_BYTES:
        raise ValueError(f"SBET-sized file has incomplete record: {path.name}")
    rows = np.memmap(path, dtype="<f8", mode="r").reshape(-1, 17)
    times = rows[:, 0]
    monotone = bool(np.all(np.diff(times) > 0))
    result: dict[str, float | int | bool] = {
        "records": int(rows.shape[0]),
        "time_start_s": float(times[0]),
        "time_end_s": float(times[-1]),
        "strictly_increasing_time": monotone,
        "covers_radar_time": bool(times[0] <= time_s <= times[-1]),
    }
    if radar_lat_deg is not None and radar_lon_deg is not None:
        nav_lat = np.rad2deg(rows[:, 1])
        nav_lon = np.rad2deg(rows[:, 2])
        north = (nav_lat - radar_lat_deg) * 111_320.0
        east = (nav_lon - radar_lon_deg) * 111_320.0 * math.cos(math.radians(radar_lat_deg))
        distances = np.hypot(north, east)
        nearest = int(np.argmin(distances))
        result.update({
            "nearest_position_time_s": float(times[nearest]),
            "nearest_position_separation_m": float(distances[nearest]),
        })
    if not result["covers_radar_time"]:
        return result
    if not monotone:
        raise ValueError(f"navigation time is not strictly increasing: {path.name}")
    upper = int(np.searchsorted(times, time_s))
    upper = min(max(upper, 1), len(rows) - 1)
    weight = (time_s - times[upper - 1]) / (times[upper] - times[upper - 1])
    sample = rows[upper - 1] + weight * (rows[upper] - rows[upper - 1])
    result.update({
        "interpolated_time_s": float(sample[0]),
        "lat_deg": math.degrees(float(sample[1])),
        "lon_deg": math.degrees(float(sample[2])),
        "height_m": float(sample[3]),
    })
    return result


def horizontal_distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius_m = 6_371_000.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = phi2 - phi1
    dlambda = math.radians(lon2 - lon1)
    hav = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * radius_m * math.asin(min(1.0, math.sqrt(hav)))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    captures = sorted(args.raw_root.glob("245kmMMTI*_1.dat"))
    navigation = sorted(args.raw_root.rglob("*.out"))
    if not captures or not navigation:
        raise SystemExit("expected Type-2 capture shards and candidate .out navigation exports")

    capture_rows = [read_type2_header(path) for path in captures]
    nav_rows = []
    for path in navigation:
        sample = interpolate_sbet(path, capture_rows[0]["utc_s"])
        nav_rows.append({
            "relative_path": path.relative_to(args.raw_root).as_posix(),
            "size_bytes": path.stat().st_size,
            "record_size_bytes_assumed": SBET_RECORD_BYTES,
            "coordinate_units_assumed": "latitude/longitude radians; height metres",
            **sample,
        })

    candidate_checks = []
    for capture in capture_rows:
        matches = []
        for nav_path in navigation:
            nav = interpolate_sbet(
                nav_path, float(capture["utc_s"]),
                float(capture["lat_deg"]), float(capture["lon_deg"]),
            )
            row: dict[str, object] = {
                "navigation_relative_path": nav_path.relative_to(args.raw_root).as_posix(),
                "covers_radar_header_time": nav["covers_radar_time"],
            }
            if nav["covers_radar_time"]:
                distance = horizontal_distance_m(
                    float(capture["lat_deg"]), float(capture["lon_deg"]),
                    float(nav["lat_deg"]), float(nav["lon_deg"]),
                )
                row.update({
                    "interpolated_nav_time_s": nav["interpolated_time_s"],
                    "horizontal_separation_m": distance,
                    "nearest_position_time_s": nav["nearest_position_time_s"],
                    "nearest_position_separation_m": nav["nearest_position_separation_m"],
                    "height_difference_radar_minus_nav_m": float(capture["height_m"]) - float(nav["height_m"]),
                })
            matches.append(row)
        candidate_checks.append({"radar_first_shard_header": capture, "navigation_candidates": matches})

    log_paths = sorted(args.raw_root.rglob("*.log"))
    log_facts: list[dict[str, str]] = []
    for path in log_paths:
        text = path.read_text(encoding="utf-8", errors="replace")
        facts = {"relative_path": path.relative_to(args.raw_root).as_posix()}
        for label in ("Mission date", "Input file", "Output file", "Start time", "UTC offset", "Lat/Lon units"):
            match = re.search(rf"^{re.escape(label)}\s*:\s*(.+)$", text, re.MULTILINE)
            if match:
                value = match.group(1).strip()
                facts[label.lower().replace("/", "_").replace(" ", "_")] = value.rsplit("\\", 1)[-1]
        log_facts.append(facts)

    output = {
        "schema_version": 1,
        "analysis": "candidate navigation-to-radar time and position alignment audit",
        "source_paths_redacted": True,
        "radar_capture_headers": capture_rows,
        "navigation_exports": nav_rows,
        "time_position_comparison": candidate_checks,
        "navigation_export_logs": log_facts,
        "interpretation": {
            "association_verified": False,
            "reason": "candidate exports overlap the radar header time axis, but file date labels and interpolated positions/heights do not establish a same-run association",
            "coordinate_note": "Type-2 radar header coordinates are decoded as degrees by the 7kg reader; SBET latitude/longitude are radians per the export log",
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {args.output}; captures={len(capture_rows)} navigation_exports={len(nav_rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
