"""End-to-end sensor-to-decision integration demo driver.

Chains the validated engineering model (HELPR crack growth), the passive
magnetic sensing channel, and the operator decision policy into one executable
artifact. All physical inputs come from case_definition.reference_configuration,
whose provenance is documented in case_definition.provenance_notes().
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from integration.case_definition import reference_configuration, provenance_notes
from integration.crack_physics import (
    run_helpr_trajectory,
    run_population_trajectories,
    integer_measurement_cycles,
)
from integration.magnetic_inversion import (
    build_candidate_signal_bank,
    calibrate_false_alarm_threshold,
    detection_monte_carlo,
    evaluate_inversion_series,
    magnetic_change_tesla,
    measurement_noise_sigma_tesla,
    posterior_series,
    simulate_noisy_magnetic_change,
)

OUTPUT_DIR = Path(__file__).resolve().parents[2] / "artifacts" / "integration"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    cfg = reference_configuration()
    rng = np.random.default_rng(cfg.random_seed)
    started = time.perf_counter()

    # 1. Truth trajectory at the nominal initial defect depth.
    truth_start = time.perf_counter()
    truth = run_helpr_trajectory(cfg.engineering, cfg.engineering.nominal_initial_depth_fraction)
    truth_seconds = time.perf_counter() - truth_start

    # 2. Candidate population. Coarsen if a single trajectory is slow, and
    # record the coarsening honestly in the output artifact.
    spacing = cfg.population.spacing_fraction_of_wall
    depths = np.arange(cfg.population.lower_depth_fraction,
                       cfg.population.upper_depth_fraction + spacing / 2, spacing)
    max_population = 15 if truth_seconds > 20.0 else len(depths)
    if len(depths) > max_population:
        depths = np.linspace(depths[0], depths[-1], max_population)
        coarsened = True
    else:
        coarsened = False
    population_start = time.perf_counter()
    trajectories = run_population_trajectories(cfg.engineering, depths)
    population_seconds = time.perf_counter() - population_start

    # 3. Magnetic channel: truth signal at integer measurement cycles.
    measurement_cycles = integer_measurement_cycles(truth)
    depth_at_measurements = np.interp(measurement_cycles, truth.cycles, truth.depth_fractions)
    true_signal = magnetic_change_tesla(
        depth_at_measurements, truth.initial_depth_fraction,
        cfg.truth_transfer, cfg.magnetic_geometry,
    )
    noise_sigma = measurement_noise_sigma_tesla(cfg.measurement)

    # 4. Detection threshold calibrated to the false-alarm budget.
    threshold, far_validated, _ = calibrate_false_alarm_threshold(
        len(measurement_cycles) - 1, cfg.decision.statistical_alpha,
        noise_sigma, cfg.decision.false_alarm_validation_trials, rng,
    )

    # 5. Monte-Carlo detection performance on the truth case.
    cycles_per_day = truth.cycles_per_day
    mc = detection_monte_carlo(
        true_signal, depth_at_measurements, measurement_cycles, cycles_per_day,
        threshold, far_validated, noise_sigma,
        cfg.measurement.monte_carlo_trials, rng,
        depth_thresholds=[0.30, 0.40, 0.50, 0.60],
    )

    # 6. Single-realization inversion demo: noisy series -> posterior -> depth estimate.
    noisy_signal, noise_realization = simulate_noisy_magnetic_change(true_signal, noise_sigma, rng)
    bank = build_candidate_signal_bank(trajectories, cfg.inversion_transfer, cfg.magnetic_geometry)
    posterior = posterior_series(noisy_signal, bank, noise_sigma)
    inversion = evaluate_inversion_series(posterior, bank, cycles_per_day, cfg.decision.statistical_alpha)

    result = {
        "artifact_type": "sensor_to_decision_integration_demo",
        "provenance": provenance_notes(),
        "config_snapshot": {
            "truth_initial_depth_fraction": truth.initial_depth_fraction,
            "critical_depth_fraction": cfg.engineering.critical_depth_fraction,
            "noise_sigma_tesla": noise_sigma,
            "detection_threshold_tesla": threshold,
            "false_alarm_rate_validated": far_validated,
            "population_depths": [float(d) for d in depths],
            "population_coarsened_for_compute": coarsened,
            "monte_carlo_trials": cfg.measurement.monte_carlo_trials,
        },
        "truth_case": {
            "critical_cycles": float(truth.critical_cycles),
            "cycles_per_day": float(cycles_per_day),
            "lifetime_years": float(truth.critical_cycles / cycles_per_day / 365.25),
            "measurement_snapshot_count": int(len(measurement_cycles)),
        },
        "detection_performance": {
            "probability_detection_before_failure": mc.detection_probability_before_failure,
            "median_detection_time_days": mc.median_detection_time_days,
            "median_depth_at_detection": mc.median_depth_at_detection,
            "median_lead_time_days": mc.median_lead_time_days,
            "probability_before_depth_thresholds": mc.probability_before_depth_thresholds,
        },
        "decision_relevance": {
            "intervention_lead_time_days_required": cfg.decision.intervention_lead_time_days,
            "median_lead_time_exceeds_requirement": bool(
                mc.median_lead_time_days is not None
                and mc.median_lead_time_days >= cfg.decision.intervention_lead_time_days
            ),
        },
        "inversion_demo": {
            "snapshot_count": int(len(noisy_signal)),
            "series_type": type(inversion).__name__,
        },
        "timing_seconds": {
            "single_trajectory": truth_seconds,
            "population_total": population_seconds,
            "whole_demo": time.perf_counter() - started,
        },
        "series_data": {
            "measurement_cycles": [float(c) for c in measurement_cycles],
            "true_depth_fractions": [float(d) for d in depth_at_measurements],
            "true_signal_tesla": [float(s) for s in true_signal],
            "noisy_signal_tesla": [float(s) for s in noisy_signal],
        },
    }
    out = OUTPUT_DIR / "integration_demo_result.json"
    out.write_text(json.dumps(result, indent=2))
    print(json.dumps({
        "lifetime_years": result["truth_case"]["lifetime_years"],
        "p_detection": mc.detection_probability_before_failure,
        "median_lead_days": mc.median_lead_time_days,
        "median_depth_at_detection": mc.median_depth_at_detection,
        "lead_meets_requirement": result["decision_relevance"]["median_lead_time_exceeds_requirement"],
        "truth_seconds": truth_seconds,
        "population_seconds": population_seconds,
        "population_size": len(depths),
    }, indent=1))
    print("WROTE", out)


if __name__ == "__main__":
    main()
