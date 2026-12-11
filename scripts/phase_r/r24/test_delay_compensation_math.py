"""Known fractional-delay sign/unit checks for the 7kg fast-time operator."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from delay_compensation_math import apply_group_delay_compensation  # noqa: E402


def test_positive_compensation_removes_a_positive_channel2_delay():
    rng = np.random.default_rng(2407)
    sample_count = 8192
    sample_rate_hz = 120_000_000.0
    delay_ns = 0.39
    frequency_hz = np.fft.fftfreq(sample_count, d=1.0 / sample_rate_hz)
    source = (rng.normal(size=sample_count) +
              1j * rng.normal(size=sample_count)).astype(np.complex64)
    delayed_spectrum = np.fft.fft(source) * np.exp(
        -2j * np.pi * frequency_hz * delay_ns * 1.0e-9
    )
    delayed = np.fft.ifft(delayed_spectrum).astype(np.complex64)

    corrected = apply_group_delay_compensation(
        np.fft.fft(delayed), sample_rate_hz, delay_ns
    )
    wrong_sign = apply_group_delay_compensation(
        np.fft.fft(delayed), sample_rate_hz, -delay_ns
    )
    corrected = np.fft.ifft(corrected).astype(np.complex64)
    wrong_sign = np.fft.ifft(wrong_sign).astype(np.complex64)

    rel_error = np.linalg.norm(corrected - source) / np.linalg.norm(source)
    wrong_error = np.linalg.norm(wrong_sign - source) / np.linalg.norm(source)
    assert rel_error < 2.0e-6
    assert wrong_error > 1.0e-2


def test_operator_uses_signed_fft_bins_and_nanosecond_units():
    sample_rate_hz = 120_000_000.0
    spectrum = np.ones(8192, dtype=np.complex64)
    delay_ns = 0.66
    result = apply_group_delay_compensation(
        spectrum, sample_rate_hz, delay_ns
    )
    bins = np.fft.fftfreq(spectrum.size, d=1.0 / sample_rate_hz)
    expected = np.exp(2j * np.pi * bins * delay_ns * 1.0e-9)
    assert np.max(np.abs(result - expected)) < 2.0e-6
