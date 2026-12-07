"""Tests for timestamp-based extraction of complete Type-2 wave blocks."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from extract_miyun_waveblocks import (  # noqa: E402
    ShardedByteReader,
    _packet_rms,
    locate_wave_block,
)


PACKET_BYTES = 272
HEADER_BYTES = 256


def packet(wave: int, counter: int, utc_ms: int) -> bytes:
    out = bytearray(PACKET_BYTES)
    out[:8] = b"\x5a" * 8
    out[9:13] = PACKET_BYTES.to_bytes(4, "little")
    out[14:16] = wave.to_bytes(2, "big")
    out[20:24] = counter.to_bytes(4, "big")
    out[96:100] = utc_ms.to_bytes(4, "little")
    out[248:256] = b"\x5b" * 8
    return bytes(out)


def test_locates_wave_by_header_time_when_scan_cycle_lengths_vary(tmp_path):
    # Capture cycles have different beam counts; fixed cycle arithmetic points
    # to the wrong block. The block begins across the artificial shard split.
    waves = ([1, 2, 3], [1, 2], [1, 2, 3, 4])
    all_waves = [wave for scan in waves for wave in scan for _ in range(256)]
    data = b"".join(
        packet(wave, i + 1, 1_000_000 + i // 2)
        for i, wave in enumerate(all_waves)
    )
    cut = 4 * 256 * PACKET_BYTES + 19 * PACKET_BYTES + 17
    shards = [tmp_path / "a.dat", tmp_path / "b.dat"]
    shards[0].write_bytes(data[:cut])
    shards[1].write_bytes(data[cut:])

    with ShardedByteReader(shards, packet_bytes=PACKET_BYTES) as reader:
        found = locate_wave_block(
            reader,
            approximate_start_prt=5 * 256,
            wave_position=2,
            utc_start_seconds=1000.512,
            prt_count=256,
            header_bytes=HEADER_BYTES,
            search_radius_prts=600,
        )

    assert found == 4 * 256


def test_rejects_a_counter_discontinuity_inside_candidate_block(tmp_path):
    data = bytearray().join(
        packet(wave, i + 1, 2_000_000 + i // 2)
        for i, wave in enumerate([1] * 256 + [2] * 256)
    )
    damaged = 300
    start = damaged * PACKET_BYTES
    data[start + 20:start + 24] = (999_999).to_bytes(4, "big")
    path = tmp_path / "capture.dat"
    path.write_bytes(data)

    with ShardedByteReader([path], packet_bytes=PACKET_BYTES) as reader:
        try:
            locate_wave_block(
                reader,
                approximate_start_prt=256,
                wave_position=2,
                utc_start_seconds=2000.128,
                prt_count=256,
                header_bytes=HEADER_BYTES,
                search_radius_prts=4,
            )
        except ValueError as exc:
            assert "counter" in str(exc).lower() or "valid" in str(exc).lower()
        else:
            raise AssertionError("corrupt PRT counter must not pass extraction")


def test_reads_bytes_across_shards_exactly(tmp_path):
    payload = bytes(range(251)) * 9
    first, second, third = (tmp_path / name for name in ("1", "2", "3"))
    first.write_bytes(payload[:400])
    second.write_bytes(payload[400:777])
    third.write_bytes(payload[777:])

    with ShardedByteReader([first, second, third], packet_bytes=1) as reader:
        assert reader.read_at(333, 511) == payload[333:844]


def test_channel_rms_uses_the_full_interleaved_iq_payload():
    import numpy as np

    from extract_miyun_waveblocks import PACKET_BYTES, PULSE_LEN

    iq = np.zeros((PULSE_LEN, 8), dtype="<i2")
    iq[:, 0], iq[:, 1] = 3, 4
    iq[:, 2], iq[:, 3] = 5, 12
    iq[:, 6], iq[:, 7] = 8, 15
    frame = bytearray(PACKET_BYTES)
    frame[256:] = iq.tobytes()

    result = _packet_rms(bytes(frame), prt_count=1)

    assert result == {
        "ch1_rms_counts": 5.0,
        "ch2_rms_counts": 13.0,
        "ch4_rms_counts": 17.0,
    }
