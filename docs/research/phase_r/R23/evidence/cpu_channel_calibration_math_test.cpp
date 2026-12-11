#include "channel_calibration.hpp"
#include <cmath>
#include <complex>
#include <iostream>
#include <vector>

int main() {
    using namespace gmti;
    constexpr int rows = 2, cols = 320;
    Config cfg;
    cfg.INFO_Type = 2;
    cfg.process_pulse_num = rows;
    cfg.rg_len = cols;
    cfg.fc = 16.5;
    cfg.lambda = C / (cfg.fc * 1.0e9);
    cfg.d_channel = 0.17;
    cfg.R_min = 900.0;
    cfg.R_bin = 1.0;
    cfg.MT_nowz = 0.0;
    cfg.Rg.resize(cols);
    for (int c = 0; c < cols; ++c) cfg.Rg[c] = cfg.R_min + c * cfg.R_bin;
    cfg.channel_calibration_enable = true;
    cfg.channel_calibration_range_stride = 1;
    cfg.channel_calibration_min_sample_count = 256;
    cfg.channel_calibration_min_coherence = 0.30;
    cfg.channel_calibration_outlier_threshold_rad = 0.50;
    cfg.channel_calibration_max_rmse_rad = 0.35;
    cfg.channel_calibration_reference_valid = true;
    cfg.channel_calibration_reference_phase_rad = 0.12;
    cfg.channel_calibration_apply_to_localization = true;

    GMTIOutput::Plane plane{};
    plane.E = 0.0; plane.N = 0.0; plane.H = 6000.0;
    plane.V = 60.0; plane.V_angle = 0.0;
    std::vector<double> af{20.0, 40.0};
    std::vector<std::complex<float>> f1(rows * cols), f2(rows * cols, {1.0f, 0.0f});
    std::vector<float> range_phase(cols, 0.0f);
    constexpr double bias = 0.37;
    int injected_outliers = 0;
    for (int r = 0; r < rows; ++r) for (int c = 0; c < cols; ++c) {
        const double predicted = ctdrStaticPhaseFromAfGeo(cfg, plane, cfg.lambda, cfg.Rg[c], af[r]);
        const bool outlier = ((r * cols + c) % 10 == 0);
        const double phase = predicted + bias + (outlier ? 1.20 : 0.0);
        if (outlier) ++injected_outliers;
        f1[r * cols + c] = std::polar(1.25f, static_cast<float>(phase));
    }
    const std::vector<int> no_detections;
    cfg.channel_calibration_reference_valid = false;
    const auto diagnostic = calibration::estimateStaticCtdrResidual(
        cfg, plane, af, f1, f2, range_phase, 0, rows - 1, 0, cols - 1,
        no_detections, no_detections);
    const bool diagnostic_only = diagnostic.valid && !diagnostic.reference_valid &&
        !diagnostic.applied &&
        diagnostic.status == "diagnostic_only_reference_required";

    cfg.channel_calibration_reference_valid = true;
    const auto result = calibration::estimateStaticCtdrResidual(
        cfg, plane, af, f1, f2, range_phase, 0, rows - 1, 0, cols - 1,
        no_detections, no_detections);
    const double expected_applied = 0.25;
    const bool ok = diagnostic_only && result.valid && result.applied &&
        result.inlier_count == rows * cols - injected_outliers &&
        std::abs(result.phase_bias_rad - bias) < 1.0e-3 &&
        std::abs(result.relative_gain_abs - 1.25) < 1.0e-3 &&
        std::abs(result.applied_phase_bias_rad - expected_applied) < 1.0e-3 &&
        result.residual_rmse_rad < 1.0e-3;
    std::cout << "status=" << result.status << " valid=" << result.valid
              << " applied=" << result.applied << " phase=" << result.phase_bias_rad
              << " gain=" << result.relative_gain_abs << " inliers=" << result.inlier_count
              << " rmse=" << result.residual_rmse_rad
              << " diagnostic_gate=" << (diagnostic_only ? "PASS" : "FAIL")
              << " check=" << (ok ? "PASS" : "FAIL") << '\n';
    return ok ? 0 : 1;
}
