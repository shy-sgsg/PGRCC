import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest


RUNNER_PATH = Path(__file__).with_name("run_matrix.py")


@pytest.fixture
def runner():
    if not RUNNER_PATH.is_file():
        pytest.skip("R24 resumable matrix runner is missing")
    spec = importlib.util.spec_from_file_location("r24_run_matrix", RUNNER_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_resumable_matrix_runner_exists():
    assert RUNNER_PATH.is_file(), "R24 resumable matrix runner is missing"


def test_condition_parameters_keep_four_by_three_matrix_frozen(runner):
    values = {
        "a1_coefficient": 0.7665225996689708,
        "a2_coefficient": 0.75,
        "d1_delay_ns": 0.2904516845087627,
        "d2_delay_ns": -0.6472497148687887,
    }
    a0d0 = runner.condition_parameters("A0", "D0", values)
    a1d1 = runner.condition_parameters("A1", "D1", values)
    a2d2 = runner.condition_parameters("A2", "D2", values)
    a3d0 = runner.condition_parameters("A3", "D0", values)

    assert (a0d0["csi_cancellation_mode"], a0d0["calib_coef"], a0d0["delay_ns"]) == (
        "ordinary_complex_difference", 1.0, 0.0
    )
    assert a1d1["calib_coef"] == pytest.approx(values["a1_coefficient"])
    assert a1d1["delay_ns"] == pytest.approx(values["d1_delay_ns"])
    assert a2d2["calib_coef"] == pytest.approx(values["a2_coefficient"])
    assert a2d2["delay_ns"] == pytest.approx(values["d2_delay_ns"])
    assert (a3d0["csi_cancellation_mode"], a3d0["calib_coef"]) == (
        "legacy_min_magnitude", 1.0
    )


def test_evaluation_block_selection_can_target_one_frozen_identity(runner):
    rows = [
        {"capture": "development", "cycle_index": "0", "wave_position": "8"},
        {"capture": "evaluation", "cycle_index": "5", "wave_position": "8"},
        {"capture": "evaluation", "cycle_index": "15", "wave_position": "13"},
    ]

    selected = runner.select_blocks(rows, "evaluation", "evaluation_c05_w08")

    assert len(selected) == 1
    assert runner.row_key(selected[0]) == "evaluation_c05_w08"


def test_map_retention_is_explicit_for_evaluation_blocks(runner):
    assert runner.should_keep_maps("evaluation", False, False) is False
    assert runner.should_keep_maps("evaluation", False, True) is True
    assert runner.should_keep_maps("pilot", False, False) is True
    assert runner.should_keep_maps("pilot", True, False) is False
    with pytest.raises(ValueError, match="conflicts"):
        runner.should_keep_maps("pilot", True, True)


def test_block_condition_values_include_data_driven_delay_from_r23_row(runner):
    values = runner.condition_values_for_block(
        {"12_d3_delta_tau_ns": "-0.6472497148687887",
         "12_d3_r2": "0.10029"},
        a2_coefficient=0.75,
    )

    assert values["a1_coefficient"] == pytest.approx(0.7665225996689708)
    assert values["a2_coefficient"] == pytest.approx(0.75)
    assert values["d1_delay_ns"] == pytest.approx(0.2904516845087627)
    assert values["d2_delay_ns"] == pytest.approx(-0.6472497148687887)
    assert values["d2_r2"] == pytest.approx(0.10029)


def test_a2_estimator_uses_the_strongest_disjoint_reference_window(runner):
    ch1_power = np.ones(1024, dtype=np.float64)
    ch2_power = np.ones(1024, dtype=np.float64)
    ch1_power[320:448] = 4.0
    ch2_power[320:448] = 1.0

    result = runner.estimate_a2_from_power_profiles(
        ch1_power, ch2_power, window_samples=128, range_limit=1024
    )

    assert result["window_start"] == 320
    assert result["rms_ratio"] == pytest.approx(2.0)
    assert result["robust_median_ratio"] == pytest.approx(2.0)
    assert result["least_squares_envelope_ratio"] == pytest.approx(2.0)


def test_a2_block_estimator_uses_samples_outside_evaluated_range(runner):
    p1 = np.ones(4096, dtype=np.float64)
    p2 = np.ones(4096, dtype=np.float64)
    band_start = runner.A2_CALIBRATION_START
    p1[band_start + 320:band_start + 448] = 4.0
    result = runner.estimate_a2_from_reference_band(p1, p2)

    assert result["calibration_band_start"] == runner.A2_CALIBRATION_START
    assert result["calibration_band_end_exclusive"] == runner.A2_CALIBRATION_END
    assert result["window_start"] == band_start + 320
    assert result["window_end_exclusive"] == band_start + 448
    assert result["least_squares_envelope_ratio"] == pytest.approx(2.0)


def test_resume_skips_only_completed_cases_with_compact_evidence(runner, tmp_path):
    case_dir = tmp_path / "A0D0"
    attempt_dir = case_dir / "attempt_001"
    output_dir = attempt_dir / "out"
    tap_dir = output_dir / "csi_metrics" / "run_001"
    tap_dir.mkdir(parents=True)
    (attempt_dir / "runtime.xml").write_text("<GMTI/>\n")
    (attempt_dir / "compact_metrics.json").write_text(json.dumps({
        "regional_metrics_schema": runner.REGIONAL_METRICS_SCHEMA
    }) + "\n")
    (output_dir / "runtime_config_dump.json").write_text("{}\n")
    tap = tap_dir / "csi_metric_tap_summary.csv"
    tap.write_text("valid_cells\n1\n")
    (case_dir / "case_manifest.json").write_text(json.dumps({
        "status": "COMPLETED", "exit_code": 0,
        "runtime_xml_sha256": runner.sha256_file(attempt_dir / "runtime.xml"),
        "latest_attempt": {"attempt_dir": "attempt_001"},
    }))

    assert runner.is_complete_case(case_dir)

    tap.unlink()
    assert not runner.is_complete_case(case_dir)


def test_completed_case_requires_full_regional_metrics_schema(runner, tmp_path):
    case_dir = tmp_path / "A0D0"
    attempt_dir = case_dir / "attempt_001"
    output_dir = attempt_dir / "out"
    tap_dir = output_dir / "csi_metrics" / "run_001"
    tap_dir.mkdir(parents=True)
    runtime_xml = attempt_dir / "runtime.xml"
    runtime_xml.write_text("<GMTI/>\n")
    (attempt_dir / "compact_metrics.json").write_text("{}\n")
    (output_dir / "runtime_config_dump.json").write_text("{}\n")
    (tap_dir / "csi_metric_tap_summary.csv").write_text("roi_name\nactive_support_unmasked\n")
    (case_dir / "case_manifest.json").write_text(json.dumps({
        "status": "COMPLETED", "exit_code": 0,
        "runtime_xml_sha256": runner.sha256_file(runtime_xml),
        "latest_attempt": {"attempt_dir": "attempt_001"},
    }))

    assert not runner.is_complete_case(case_dir)


def test_regional_metrics_use_common_channel1_masks_and_production_geometry(runner):
    channel1 = np.arange(1, 13, dtype=np.float32).reshape(4, 3)
    channel2 = channel1 * 0.5
    output = channel1 * 0.1

    result = runner.summarize_regional_power_maps(
        channel1, channel2, output,
        common_valid_row_count=4,
        range_start=0, range_end=2,
        band_row_start=1, band_row_end=2,
        band_range_start=0, band_range_end=2,
    )

    assert result["region_metrics"]["full_valid_rd_mixed_production_input"]["valid_cells"] == 12
    assert result["region_metrics"]["csi_clutter_band"]["valid_cells"] == 6
    assert result["region_metrics"]["outside_csi_band_channel2_path"]["valid_cells"] == 6
    assert result["region_metrics"]["csi_band_common_channel1_top_10pct"]["valid_cells"] == 1
    assert result["region_metrics"]["csi_clutter_band"]["common_channel1_reference_CA_dB"] == pytest.approx(10.0)
    histogram = result["csi_band_residual_histogram"]
    assert sum(histogram["counts"]) + histogram["underflow_count_below_min_dB"] + histogram["overflow_count_above_max_dB"] == 6


def test_runtime_xml_delay_is_checked_against_requested_condition(runner, tmp_path):
    output_dir = tmp_path / "attempt_001" / "out"
    output_dir.mkdir(parents=True)
    (output_dir / "runtime_config_dump.json").write_text(json.dumps({"settings": {
        "calib_coef": 0.8,
        "csi_cancellation_mode": "ordinary_complex_difference",
        "csi_metrics_enable": True,
        "csi_metrics_dump_power_maps": True,
        "csi_metrics_dump_intermediate_maps": True,
        "csi_debug_enable": True,
    }}))
    (output_dir.parent / "runtime.xml").write_text(
        "<GMTI><calib_coef>0.8</calib_coef>"
        "<channel1_minus_channel0_group_delay_ns>0.290451684508763</channel1_minus_channel0_group_delay_ns>"
        "</GMTI>"
    )
    condition = {"calib_coef": 0.8, "delay_ns": 0.2904516845087627,
                 "csi_cancellation_mode": "ordinary_complex_difference"}

    runner.verify_effective_config(output_dir, condition)
    with pytest.raises(ValueError, match="channel1_minus_channel0_group_delay_ns"):
        runner.verify_effective_config(output_dir, {**condition, "delay_ns": 1.0})


def test_cuda_completion_requires_a_device_path_log_marker(runner, tmp_path):
    log = tmp_path / "run.log"
    log.write_text("[p38][cuda] support=13 p38_valid=1\n")
    evidence = runner.require_native_cuda_evidence(log)
    assert evidence == ["[p38][cuda] support=13 p38_valid=1"]

    log.write_text("[CPU] pulse compression fallback\n")
    with pytest.raises(ValueError, match="Native CUDA evidence"):
        runner.require_native_cuda_evidence(log)


def test_csi_map_selection_ignores_p38_specific_coherence_map(runner, tmp_path):
    tap_dir = tmp_path / "csi_metrics" / "run_001"
    tap_dir.mkdir(parents=True)
    csi_map = tap_dir / "period000_beam008_coherence_abs.npy"
    p38_map = tap_dir / "period000_beam008_p38_coherence_abs.npy"
    csi_map.write_bytes(b"csi")
    p38_map.write_bytes(b"p38")

    selected = runner.find_one_csi_map(
        tap_dir, "period*_beam[0-9][0-9][0-9]_coherence_abs.npy"
    )

    assert selected == csi_map


def test_resume_reconciles_successful_native_run_without_reexecuting(
    runner, tmp_path, monkeypatch
):
    case_dir = tmp_path / "A0D0"
    attempt_dir = case_dir / "attempt_001"
    output_dir = attempt_dir / "out"
    output_dir.mkdir(parents=True)
    runtime_xml = attempt_dir / "runtime.xml"
    runtime_xml.write_text("<GMTI/>\n")
    log = attempt_dir / "stdout_stderr.log"
    log.write_text("[p38][cuda] support=13 p38_valid=1\n")
    condition = {
        "amplitude_method": "A0", "delay_method": "D0",
        "calib_coef": 1.0, "delay_ns": 0.0,
        "csi_cancellation_mode": "ordinary_complex_difference",
    }
    attempt = {
        "attempt": 1, "status": "FAILED", "exit_code": 0,
        "condition": condition, "input_sha256": "input-sha",
        "binary_sha256": "binary-sha", "runtime_xml": str(runtime_xml),
        "runtime_xml_sha256": runner.sha256_file(runtime_xml),
        "runtime_output_dir": str(output_dir),
        "stdout_stderr_log": str(log), "error": "old postprocess error",
    }
    manifest = {
        "schema": "pgrcc.r24.case.v1", "block_id": "block",
        "case_id": "A0D0", "status": "FAILED", "attempts": [attempt],
    }
    runner.atomic_write_json(case_dir / "case_manifest.json", manifest)
    monkeypatch.setattr(runner, "verify_effective_config", lambda *_: None)
    monkeypatch.setattr(
        runner, "summarize_native_output",
        lambda *_: {"status": "EVALUABLE", "valid_cells": 123},
    )

    recovered = runner.recover_completed_attempt(
        case_dir, manifest, condition, "input-sha", "binary-sha", 8, keep_maps=False
    )

    assert recovered["status"] == "COMPLETED"
    assert recovered["recovered_without_cuda_rerun"] is True
    saved = json.loads((case_dir / "case_manifest.json").read_text())
    assert saved["attempts"][0]["status"] == "COMPLETED"
    assert saved["attempts"][0]["recovered_without_cuda_rerun"] is True
    assert json.loads((attempt_dir / "compact_metrics.json").read_text())["valid_cells"] == 123


def test_matrix_result_snapshot_includes_completed_and_unrun_cases(runner, tmp_path):
    row = {"capture": "capture_1", "cycle_index": "5", "wave_position": "8"}
    case_dir = tmp_path / "cases" / "capture_1_c05_w08" / "A0D0"
    case_dir.mkdir(parents=True)
    (case_dir / "case_manifest.json").write_text(json.dumps({
        "status": "COMPLETED", "exit_code": 0,
        "latest_attempt": {"summary": {"valid_cells": 123}},
    }))

    completed = runner.collect_case_result(tmp_path, row, "A0", "D0")
    missing = runner.collect_case_result(tmp_path, row, "A0", "D1")

    assert completed["status"] == "COMPLETED"
    assert completed["summary"]["valid_cells"] == 123
    assert missing["status"] == "NOT_RUN"


def test_runtime_xml_changes_only_condition_and_single_wave_inputs(runner, tmp_path):
    base = tmp_path / "base.xml"
    base.write_text(
        "<GMTI><GMTI_parameter>"
        "<GMTI_data_new>old.dat</GMTI_data_new>"
        "<result_add>old-out</result_add><pipe_root_path>old-pipe</pipe_root_path>"
        "<wavepos_st>0</wavepos_st><wavepos_ed>25</wavepos_ed>"
        "<new_protocol_file_first_beam>0</new_protocol_file_first_beam>"
        "<new_protocol_file_scan_beam_count>26</new_protocol_file_scan_beam_count>"
        "<new_protocol_file_period_index>0</new_protocol_file_period_index>"
        "<scan_start_azimuth_deg>-25</scan_start_azimuth_deg>"
        "<scan_step_azimuth_deg>2</scan_step_azimuth_deg>"
        "<calib_coef>1.0</calib_coef>"
        "<runtime_diagnostics_enabled>false</runtime_diagnostics_enabled>"
        "<cfar_type>GO</cfar_type><pulse_num>256</pulse_num>"
        "</GMTI_parameter></GMTI>"
    )
    destination = tmp_path / "runtime.xml"
    runner.write_runtime_xml(
        base, destination, input_path=tmp_path / "wave.dat",
        output_dir=tmp_path / "out", wave_position=8,
        params={"calib_coef": 0.75, "delay_ns": 0.3,
                "csi_cancellation_mode": "ordinary_complex_difference"},
    )

    import xml.etree.ElementTree as ET
    root = ET.parse(destination).getroot()
    get = lambda name: root.findtext(f".//{name}")
    assert get("GMTI_data_new") == str(tmp_path / "wave.dat")
    assert get("result_add") == str(tmp_path / "out")
    assert get("pipe_root_path") == str(tmp_path / "out" / "pipe")
    assert get("wavepos_st") == get("wavepos_ed") == "8"
    assert get("new_protocol_file_first_beam") == "8"
    assert get("new_protocol_file_scan_beam_count") == "1"
    assert float(get("scan_start_azimuth_deg")) == pytest.approx(-9.0)
    assert float(get("calib_coef")) == pytest.approx(0.75)
    assert float(get("channel1_minus_channel0_group_delay_ns")) == pytest.approx(0.3)
    assert get("csi_cancellation_mode") == "ordinary_complex_difference"
    assert get("runtime_diagnostics_enabled") == "true"
    assert get("csi_metrics_enable") == "true"
    assert get("csi_metrics_dump_power_maps") == "true"
    assert get("csi_metrics_dump_intermediate_maps") == "true"
    assert get("csi_debug_enable") == "true"
    assert get("cfar_type") == "GO"
    assert get("pulse_num") == "256"
