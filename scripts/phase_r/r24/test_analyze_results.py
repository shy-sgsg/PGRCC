import importlib.util
import csv
from pathlib import Path

import pytest


ANALYZER_PATH = Path(__file__).with_name("analyze_results.py")


@pytest.fixture
def analyzer():
    spec = importlib.util.spec_from_file_location("r24_analyze_results", ANALYZER_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_a3_decomposition_uses_common_reference_power_identity(analyzer):
    channel1_power = 100.0
    equalized_before_power = 80.0
    residual_power = 0.5

    result = analyzer.a3_power_decomposition(
        channel1_power, equalized_before_power, residual_power
    )

    assert result["equalization_power_change_dB"] < 0.0
    assert result["equalization_CA_contribution_dB"] == pytest.approx(
        -result["equalization_power_change_dB"]
    )
    assert result["post_equalization_cancellation_dB"] == pytest.approx(
        analyzer.db_ratio(equalized_before_power, residual_power)
    )
    assert result["total_common_reference_CA_dB"] == pytest.approx(
        analyzer.db_ratio(channel1_power, residual_power)
    )
    assert result["decomposition_error_dB"] == pytest.approx(0.0, abs=1e-12)


def test_csv_writer_preserves_fields_introduced_after_first_row(analyzer, tmp_path):
    output = tmp_path / "rows.csv"
    analyzer.write_csv(output, [{"condition": "A0D0"},
                                {"condition": "A3D0", "A3_component_dB": 4.0}])

    assert b"\r\n" not in output.read_bytes()
    with output.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))

    assert rows[0]["A3_component_dB"] == ""
    assert rows[1]["A3_component_dB"] == "4.0"


def _regional_case(analyzer, condition, block_id, ca=1.0, histogram_counts=(1, 2, 1),
                   underflow=1, overflow=1):
    region_metrics = {}
    for name in analyzer.REGIONAL_NAMES:
        region_metrics[name] = {
            "valid_cells": 4,
            "channel1_reference_power": {"mean": 10.0, "median": 9.0,
                                          "p90": 20.0, "p95": 30.0,
                                          "p99": 40.0, "valid_cells": 4},
            "channel2_compensated_power": {"mean": 8.0, "median": 7.0,
                                           "p90": 18.0, "p95": 28.0,
                                           "p99": 38.0, "valid_cells": 4},
            "production_output_power": {"mean": 1.0, "median": 0.9,
                                         "p90": 2.0, "p95": 3.0,
                                         "p99": 4.0, "valid_cells": 4},
            "common_channel1_reference_CA_dB": ca,
            "output_to_channel1_cell_ratio_dB": {
                "median": -5.0, "p90": 2.0, "p95": 3.0,
                "p99": 4.0, "min": -10.0, "max": 6.0,
            },
            "output_cells_at_or_above_common_channel1_p99_power": 1,
        }
    return {
        "condition": condition,
        "block_id": block_id,
        "capture": "capture-a",
        "cycle_index": 1,
        "wave_position": 13,
        "amplitude_method": condition[:2],
        "delay_method": condition[2:],
        "uniform_channel1_reference_CA_dB": ca,
        "candidate_detection_count": 0,
        "regional_metrics": {
            "region_metrics": region_metrics,
            "csi_band_residual_histogram": {
                "quantity": "ratio",
                "bin_edges_dB": [-1.0, 0.0, 1.0, 2.0],
                "counts": list(histogram_counts),
                "underflow_count_below_min_dB": underflow,
                "overflow_count_above_max_dB": overflow,
                "zero_output_count": 0,
            },
        },
    }


def test_method_summary_includes_all_common_reference_regions(analyzer):
    cases = []
    for condition in analyzer.CONDITIONS:
        cases.extend([
            _regional_case(analyzer, condition, "b1", 1.0),
            _regional_case(analyzer, condition, "b2", 3.0),
        ])

    summary = analyzer.aggregate_methods(cases)
    row = next(item for item in summary if item["condition"] == "A0D0")

    assert row["mean_CA_csi_clutter_band_dB"] == pytest.approx(2.0)
    assert row["median_CA_full_valid_rd_mixed_production_input_dB"] == pytest.approx(2.0)
    assert row["sd_CA_outside_csi_band_channel2_path_dB"] == pytest.approx(2**0.5)
    assert row["mean_CA_csi_band_common_channel1_top_0p1pct_dB"] == pytest.approx(2.0)


def test_regional_power_rows_flatten_all_regions_and_keep_population_identity(analyzer):
    case = _regional_case(analyzer, "A0D0", "b1", 5.0)

    rows = analyzer.regional_power_rows([case])

    assert len(rows) == 6
    band = next(row for row in rows if row["region"] == "csi_clutter_band")
    assert band["common_channel1_reference_CA_dB"] == pytest.approx(5.0)
    assert band["channel1_reference_mean_power"] == pytest.approx(10.0)
    assert band["output_to_channel1_ratio_p99_dB"] == pytest.approx(4.0)
    assert band["population_definition"] == (
        "common channel-1 reference mask per block; repeated across paired conditions"
    )


def test_residual_ccdf_pools_histograms_by_condition_without_counting_cells_as_trials(analyzer):
    cases = [
        _regional_case(analyzer, "A0D0", "b1"),
        _regional_case(analyzer, "A0D0", "b2"),
    ]

    rows = analyzer.pool_residual_ratio_ccdf(cases)

    at_minimum = next(row for row in rows
                      if row["condition"] == "A0D0" and row["threshold_dB"] == -1.0)
    at_zero = next(row for row in rows
                   if row["condition"] == "A0D0" and row["threshold_dB"] == 0.0)
    at_one = next(row for row in rows
                  if row["condition"] == "A0D0" and row["threshold_dB"] == 1.0)
    assert at_minimum["pooled_cells"] == 12
    assert at_minimum["empirical_ccdf"] == pytest.approx(1.0)
    assert at_zero["empirical_ccdf"] == pytest.approx(8 / 12)
    assert at_one["empirical_ccdf"] == pytest.approx(4 / 12)
    assert at_zero["independent_trial_interpretation"] == "not applicable; cells are spatially correlated"


def test_portable_case_rows_do_not_publish_machine_local_paths(analyzer, tmp_path):
    case = _regional_case(analyzer, "A0D0", "block-x", 5.0)
    output_dir = tmp_path / "out"
    (output_dir / "csi_metrics" / "run-1").mkdir(parents=True, exist_ok=True)
    case.update({"runtime_output_dir": "/tmp/private/run/out",
                 "stdout_stderr_log": "/tmp/private/run/log",
                 "runtime_xml_sha256": "abc", "regional_metrics": case["regional_metrics"]})
    case["runtime_output_dir"] = str(output_dir)

    [row] = analyzer.portable_case_rows([case])

    assert "runtime_output_dir" not in row
    assert "stdout_stderr_log" not in row
    assert "regional_metrics" not in row
    assert row["case_manifest_member"] == (
        "evidence/evaluation03/cases/block-x/A0D0/case_manifest.json"
    )
    assert not any("/tmp/" in str(value) for value in row.values())
