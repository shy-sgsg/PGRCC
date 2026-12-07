"""Small reference for the signed fast-time delay phase ramp in 7kg CUDA."""

from __future__ import annotations

import numpy as np


def apply_group_delay_compensation(
    spectrum: np.ndarray, sample_rate_hz: float, delay_ns: float
) -> np.ndarray:
    """Apply ``exp(+j*2*pi*f*tau)`` using the production CUDA bin convention."""
    values = np.asarray(spectrum, dtype=np.complex64)
    if values.ndim != 1 or values.size == 0:
        raise ValueError("spectrum must be a non-empty one-dimensional array")
    if not np.isfinite(sample_rate_hz) or sample_rate_hz <= 0.0:
        raise ValueError("sample_rate_hz must be finite and positive")
    if not np.isfinite(delay_ns):
        raise ValueError("delay_ns must be finite")

    count = values.size
    bin_index = np.arange(count, dtype=np.int64)
    signed_bin = np.where(bin_index <= count // 2 - 1,
                          bin_index, bin_index - count)
    frequency_hz = signed_bin.astype(np.float64) * sample_rate_hz / count
    phase = 2.0 * np.pi * frequency_hz * delay_ns * 1.0e-9
    cosine = np.cos(phase).astype(np.float32)
    sine = np.sin(phase).astype(np.float32)
    return (values.real * cosine - values.imag * sine +
            1j * (values.real * sine + values.imag * cosine)).astype(
                np.complex64
            )
