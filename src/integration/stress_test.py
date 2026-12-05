"""Noise-floor stress test for the sensor-to-decision integration demo.

Reviewer-driven addition (2026-12-05): the nominal demo used the idealized
164 pT/sqrtHz single-qubit figure. Real devices span pT-nT/sqrtHz and the
classical competition (fluxgate ~1 pT/sqrtHz) cannot be ignored. This scan
finds where detection performance breaks as the noise floor degrades, so the
viability claim is a measured curve rather than one favorable point.

Noise floor anchors (documented literature):
  1.64e-10 T/rtHz  idealized single-qubit primitive (nv_ramsey_result.json, perfect readout)
  1e-12            best laboratory ensemble/OPM class
  1e-11            typical ensemble NV / fluxgate class (fluxgate ~1 pT/rtHz, Janosek 2021)
  1e-10            commercial TMR class / compact NV heads
  1e-9             single-NV class / TMR 1/f at low frequency
  1e-8             degraded/field-deployed compact sensor
"""
import json
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from integration.case_definition import reference_configuration
from integration.crack_physics import (
    run_helpr_trajectory,
    run_population_trajectories,
    integer_measurement_cycles,
)
from integration.magnetic_inversion import (
    build_candidate_signal_bank,
    calibrate_false_alarm_threshold,
    detection_monte_carlo,
    magnetic_change_tesla,
    measurement_noise_sigma_tesla,
)

OUTPUT_DIR = Path(__file__).resolve().parents[2] / "artifacts" / "integration"
NOISE_FLOORS = [1.64e-10, 1e-12, 1e-11, 1e-10, 1e-9, 1e-8]


def run_at_noise(cfg, noise_density, trajectories, truth, measurement_cycles,
                 depth_at_measurements, true_signal, cycles_per_day):
    measurement = replace(cfg.measurement, noise_density_tesla_per_sqrt_hz=noise_density)
    rng = np.random.default_rng(cfg.random_seed)
    sigma = measurement_noise_sigma_tesla(measurement)
    threshold, far_validated, _ = calibrate_false_alarm_threshold(
        len(measurement_cycles) - 1, cfg.decision.statistical_alpha,
        sigma, cfg.decision.false_alarm_validation_trials, rng,
    )
    mc = detection_monte_carlo(
        true_signal, depth_at_measurements, measurement_cycles, cycles_per_day,
        threshold, far_validated, sigma, measurement.monte_carlo_trials, rng,
        depth_thresholds=[0.30, 0.40, 0.50, 0.60],
    )
    return {
        "noise_density_tesla_per_sqrt_hz": noise_density,
        "noise_sigma_per_snapshot_tesla": sigma,
        "detection_threshold_tesla": threshold,
        "probability_detection_before_failure": mc.detection_probability_before_failure,
        "median_lead_time_days": mc.median_lead_time_days,
        "median_depth_at_detection": mc.median_depth_at_detection,
        "lead_meets_90d_requirement": bool(
            mc.median_lead_time_days is not None and mc.median_lead_time_days >= 90.0
        ),
    }


def main():
    cfg = reference_configuration()
    truth = run_helpr_trajectory(cfg.engineering, cfg.engineering.nominal_initial_depth_fraction)
    spacing = cfg.population.spacing_fraction_of_wall
    depths = np.arange(cfg.population.lower_depth_fraction,
                       cfg.population.upper_depth_fraction + spacing / 2, spacing)
    trajectories = run_population_trajectories(cfg.engineering, depths)
    measurement_cycles = integer_measurement_cycles(truth)
    depth_at_measurements = np.interp(measurement_cycles, truth.cycles, truth.depth_fractions)
    true_signal = magnetic_change_tesla(
        depth_at_measurements, truth.initial_depth_fraction,
        cfg.truth_transfer, cfg.magnetic_geometry,
    )
    results = [
        run_at_noise(cfg, noise, trajectories, truth, measurement_cycles,
                     depth_at_measurements, true_signal, truth.cycles_per_day)
        for noise in NOISE_FLOORS
    ]
    out = OUTPUT_DIR / "stress_test_noise_scan.json"
    out.write_text(json.dumps({
        "artifact_type": "integration_noise_stress_test",
        "purpose": "locate detection breaking point under realistic noise floors",
        "noise_floor_anchors": {
            "1.64e-10": "idealized single-qubit Ramsey primitive (perfect readout) - NOT a device prediction",
            "1e-12": "best laboratory ensemble NV / shielded OPM class",
            "1e-11": "typical ensemble NV and mature fluxgate class (fluxgate ~1 pT/rtHz)",
            "1e-10": "commercial TMR / compact NV heads",
            "1e-9": "single-NV class / low-frequency TMR 1/f regime",
            "1e-8": "degraded field-deployed compact sensor",
        },
        "scan": results,
    }, indent=2))
    for row in results:
        print(f"noise {row['noise_density_tesla_per_sqrt_hz']:.2e}: "
              f"P(det)={row['probability_detection_before_failure']:.3f} "
              f"lead={row['median_lead_time_days']}d "
              f"meets90={row['lead_meets_90d_requirement']}")
    print("WROTE", out)


if __name__ == "__main__":
    main()
