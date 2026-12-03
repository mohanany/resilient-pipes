"""Passive magnetic measurement, detection, and Bayesian damage inversion.

The forward magnetic law is deliberately labeled phenomenological.  It is a
calibrated-trending model, consistent with the project review's warning that
magnetic fatigue monitoring is protocol-dependent and not a universal one-shot
diagnostic.  The law is

    Delta B(a) = B_ref(z) * [(a/a_ref)^q - (a0/a_ref)^q]

where ``B_ref(z)`` is the standoff-reduced passive-SMFL amplitude at the
end-of-assessment depth and ``q`` is the scanned inverse-model exponent.  The
 Bayesian inversion compares the full load-synchronous magnetic trend against
 HELPR trajectories for the characterized initial-defect population.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, Optional, Tuple

import numpy as np

from .case_definition import MagneticGeometry, MagneticTransfer, MeasurementSpec
from .crack_physics import CrackTrajectory


@dataclass(frozen=True)
class CandidateSignalBank:
    """Depth and magnetic-change matrices for the candidate defect population."""

    cycles: np.ndarray
    depth_matrix: np.ndarray
    signal_matrix: np.ndarray
    critical_cycles: np.ndarray
    initial_depth_fractions: np.ndarray


@dataclass(frozen=True)
class InversionSeries:
    """Time-resolved posterior outputs used by the operator decision rule."""

    posterior: np.ndarray
    posterior_mean_initial_depth: np.ndarray
    posterior_map_initial_depth: np.ndarray
    posterior_mean_current_depth: np.ndarray
    conservative_remaining_life_days: np.ndarray
    posterior_current_depth_p05: np.ndarray
    posterior_current_depth_p95: np.ndarray


@dataclass(frozen=True)
class DetectionMonteCarloResult:
    """Monte Carlo detection performance for one magnetic/physics scenario."""

    threshold_tesla: float
    false_alarm_rate_validation: float
    detection_probability_before_failure: float
    median_detection_time_days: Optional[float]
    median_depth_at_detection: Optional[float]
    median_lead_time_days: Optional[float]
    probability_before_depth_thresholds: Dict[str, Optional[float]]


def field_scale_tesla(
    surface_amplitude_tesla: float,
    geometry: MagneticGeometry,
) -> float:
    """Passive-anomaly amplitude at the sensor for the reference crack depth."""
    standoff_ratio = geometry.surface_reference_standoff_m / geometry.sensor_standoff_m
    return surface_amplitude_tesla * standoff_ratio ** geometry.falloff_exponent


def magnetic_change_tesla(
    depth_fraction: np.ndarray,
    initial_depth_fraction: float,
    transfer: MagneticTransfer,
    geometry: MagneticGeometry,
) -> np.ndarray:
    """Baseline-corrected magnetic anomaly change since the first measurement."""
    scale_tesla = field_scale_tesla(transfer.surface_amplitude_tesla, geometry)
    reference = geometry.reference_depth_fraction
    current_term = np.power(depth_fraction / reference, transfer.shape_exponent)
    initial_term = (initial_depth_fraction / reference) ** transfer.shape_exponent
    return scale_tesla * (current_term - initial_term)


def measurement_noise_sigma_tesla(measurement: MeasurementSpec) -> float:
    """White Gaussian measurement-noise standard deviation for one snapshot."""
    return measurement.noise_density_tesla_per_sqrt_hz / np.sqrt(measurement.integration_time_s)


def build_candidate_signal_bank(
    trajectories: Iterable[CrackTrajectory],
    transfer: MagneticTransfer,
    geometry: MagneticGeometry,
) -> CandidateSignalBank:
    """Evaluate depth and magnetic-change trajectories on a shared integer-cycle grid."""
    trajectory_list = list(trajectories)
    if not trajectory_list:
        raise ValueError("at least one crack trajectory is required")
    maximum_cycle = int(max(np.floor(item.critical_cycles) for item in trajectory_list))
    cycles = np.arange(maximum_cycle + 1, dtype=float)
    depth_matrix = np.full((len(trajectory_list), len(cycles)), np.nan)
    signal_matrix = np.full_like(depth_matrix, np.nan)
    initial_depths = []
    critical_cycles = []

    for row, trajectory in enumerate(trajectory_list):
        depths = trajectory.depth_at_cycles(cycles)
        depth_matrix[row, :] = depths
        signal_matrix[row, :] = magnetic_change_tesla(
            depths,
            trajectory.initial_depth_fraction,
            transfer,
            geometry,
        )
        initial_depths.append(trajectory.initial_depth_fraction)
        critical_cycles.append(trajectory.critical_cycles)

    return CandidateSignalBank(
        cycles=cycles,
        depth_matrix=depth_matrix,
        signal_matrix=signal_matrix,
        critical_cycles=np.asarray(critical_cycles, dtype=float),
        initial_depth_fractions=np.asarray(initial_depths, dtype=float),
    )


def simulate_noisy_magnetic_change(
    true_signal_change_tesla: np.ndarray,
    noise_sigma_tesla: float,
    rng: np.random.Generator,
) -> Tuple[np.ndarray, np.ndarray]:
    """Simulate raw noisy snapshots and return the baseline-corrected change series."""
    noise = rng.normal(0.0, noise_sigma_tesla, size=len(true_signal_change_tesla))
    raw_measurement = true_signal_change_tesla + noise
    baseline_corrected = raw_measurement - raw_measurement[0]
    return baseline_corrected, noise


def posterior_series(
    measured_change_tesla: np.ndarray,
    candidate_bank: CandidateSignalBank,
    noise_sigma_tesla: float,
) -> np.ndarray:
    """Bayesian posterior over initial-depth candidates at every snapshot.

    Baseline subtraction induces correlated noise: for ``d_i = eps_i - eps_0``
    the covariance is ``sigma^2 (I + 11^T)``.  Its inverse has the closed form
    ``sigma^-2 (I - 11^T/(N+1))``.  The implementation uses cumulative sums so
    every prefix likelihood is evaluated without an O(N^3) matrix inversion.
    Candidates whose predicted critical point lies before the current cycle are
    impossible under the survival-conditioned monitoring problem and receive
    zero posterior probability.
    """
    number_of_snapshots = len(measured_change_tesla) - 1
    number_of_candidates = candidate_bank.signal_matrix.shape[0]
    if number_of_snapshots < 1:
        return np.full((1, number_of_candidates), 1.0 / number_of_candidates)

    observations = np.asarray(measured_change_tesla[1:], dtype=float)
    model_matrix = candidate_bank.signal_matrix[:, 1:number_of_snapshots + 1].T
    residuals = observations[:, None] - model_matrix
    cumulative_squares = np.vstack([
        np.zeros((1, number_of_candidates)),
        np.cumsum(residuals * residuals, axis=0),
    ])
    cumulative_sums = np.vstack([
        np.zeros((1, number_of_candidates)),
        np.cumsum(residuals, axis=0),
    ])

    log_likelihoods = np.full((number_of_snapshots + 1, number_of_candidates), -np.inf)
    log_likelihoods[0, :] = 0.0
    for snapshot_count in range(1, number_of_snapshots + 1):
        quadratic_form = (cumulative_squares[snapshot_count]
                          - cumulative_sums[snapshot_count] ** 2 / (snapshot_count + 1.0))
        quadratic_form = np.maximum(quadratic_form, 0.0)
        log_likelihoods[snapshot_count, :] = -0.5 * quadratic_form / noise_sigma_tesla ** 2

    time_index = np.arange(number_of_snapshots + 1, dtype=float)[:, None]
    invalid = candidate_bank.critical_cycles[None, :] < time_index
    invalid |= ~np.isfinite(log_likelihoods)
    log_likelihoods[invalid] = -np.inf

    posterior = np.zeros_like(log_likelihoods)
    for row_index in range(log_likelihoods.shape[0]):
        row = log_likelihoods[row_index]
        finite = np.isfinite(row)
        if not np.any(finite):
            posterior[row_index, :] = 1.0 / number_of_candidates
            continue
        shifted = row[finite] - np.max(row[finite])
        weights = np.exp(shifted)
        weights /= np.sum(weights)
        posterior[row_index, finite] = weights
    return posterior


def weighted_quantile(values: np.ndarray, weights: np.ndarray, quantile: float) -> float:
    """Weighted quantile with linear interpolation for posterior decision statistics."""
    values = np.asarray(values, dtype=float)
    weights = np.asarray(weights, dtype=float)
    finite = np.isfinite(values) & np.isfinite(weights) & (weights > 0.0)
    if not np.any(finite):
        return float("nan")
    values = values[finite]
    weights = weights[finite]
    order = np.argsort(values)
    sorted_values = values[order]
    sorted_weights = weights[order]
    cumulative = np.cumsum(sorted_weights)
    cumulative /= cumulative[-1]
    return float(np.interp(quantile, cumulative, sorted_values))


def evaluate_inversion_series(
    posterior: np.ndarray,
    candidate_bank: CandidateSignalBank,
    cycles_per_day: float,
    statistical_alpha: float,
) -> InversionSeries:
    """Convert posterior probabilities into depth and remaining-life decision series."""
    number_of_times = posterior.shape[0]
    cycles = np.arange(number_of_times, dtype=float)
    depth_at_times = candidate_bank.depth_matrix[:, :number_of_times].T
    remaining_life_days = ((candidate_bank.critical_cycles[None, :] - cycles[:, None])
                           / cycles_per_day)

    posterior_mean_initial = posterior @ candidate_bank.initial_depth_fractions
    posterior_map_initial = candidate_bank.initial_depth_fractions[np.argmax(posterior, axis=1)]
    posterior_mean_current = np.full(number_of_times, np.nan)
    conservative_remaining = np.full(number_of_times, np.nan)
    current_depth_p05 = np.full(number_of_times, np.nan)
    current_depth_p95 = np.full(number_of_times, np.nan)

    for time_index in range(number_of_times):
        weights = posterior[time_index]
        depths = depth_at_times[time_index]
        finite_depth = np.isfinite(depths) & (weights > 0.0)
        if np.any(finite_depth):
            posterior_mean_current[time_index] = float(np.sum(weights[finite_depth] * depths[finite_depth])
                                                        / np.sum(weights[finite_depth]))
            current_depth_p05[time_index] = weighted_quantile(depths, weights, statistical_alpha)
            current_depth_p95[time_index] = weighted_quantile(depths, weights, 1.0 - statistical_alpha)
        conservative_remaining[time_index] = weighted_quantile(
            remaining_life_days[time_index],
            weights,
            statistical_alpha,
        )

    return InversionSeries(
        posterior=posterior,
        posterior_mean_initial_depth=posterior_mean_initial,
        posterior_map_initial_depth=posterior_map_initial,
        posterior_mean_current_depth=posterior_mean_current,
        conservative_remaining_life_days=conservative_remaining,
        posterior_current_depth_p05=current_depth_p05,
        posterior_current_depth_p95=current_depth_p95,
    )


def calibrate_false_alarm_threshold(
    number_of_post_baseline_snapshots: int,
    statistical_alpha: float,
    noise_sigma_tesla: float,
    number_of_trials: int,
    rng: np.random.Generator,
) -> Tuple[float, float, float]:
    """Calibrate the positive trend threshold by noise-only Monte Carlo.

    Returns ``(threshold_tesla, dimensionless_multiplier, validation_false_alarm_rate)``.
    The calibration controls the familywise probability of any positive crossing
    in a damage-free series under independent Gaussian receiver noise.  It is an
    idealized receiver-noise false-alarm calculation; magnetic drift and procedural
    repeatability are outside the model.
    """
    if number_of_post_baseline_snapshots < 1:
        raise ValueError("at least one post-baseline snapshot is required")
    noise = rng.standard_normal((number_of_trials, number_of_post_baseline_snapshots + 1))
    differences = noise - noise[:, [0]]
    normalized_maxima = np.max(differences[:, 1:], axis=1) / np.sqrt(2.0)
    threshold_multiplier = float(np.quantile(normalized_maxima, 1.0 - statistical_alpha))

    validation_noise = rng.standard_normal((number_of_trials, number_of_post_baseline_snapshots + 1))
    validation_differences = validation_noise - validation_noise[:, [0]]
    validation_maxima = np.max(validation_differences[:, 1:], axis=1) / np.sqrt(2.0)
    validation_false_alarm_rate = float(np.mean(validation_maxima >= threshold_multiplier))

    threshold_tesla = threshold_multiplier * np.sqrt(2.0) * noise_sigma_tesla
    return threshold_tesla, threshold_multiplier, validation_false_alarm_rate


def first_detection_index(measured_change_tesla: np.ndarray, threshold_tesla: float) -> Optional[int]:
    """First post-baseline snapshot whose positive magnetic trend crosses threshold."""
    crossings = np.flatnonzero(measured_change_tesla[1:] >= threshold_tesla)
    if len(crossings) == 0:
        return None
    return int(crossings[0] + 1)


def detection_monte_carlo(
    true_signal_change_tesla: np.ndarray,
    true_depth_fractions: np.ndarray,
    measurement_cycles: np.ndarray,
    cycles_per_day: float,
    threshold_tesla: float,
    false_alarm_rate_validation: float,
    noise_sigma_tesla: float,
    number_of_trials: int,
    rng: np.random.Generator,
    depth_thresholds: Iterable[float],
) -> DetectionMonteCarloResult:
    """Estimate detection probability and lead time over receiver-noise realizations."""
    noise = rng.normal(
        0.0,
        noise_sigma_tesla,
        size=(number_of_trials, len(true_signal_change_tesla)),
    )
    raw_measurements = true_signal_change_tesla[None, :] + noise
    measured_changes = raw_measurements - raw_measurements[:, [0]]
    crossing_mask = measured_changes[:, 1:] >= threshold_tesla
    detected = np.any(crossing_mask, axis=1)
    first_positions = np.argmax(crossing_mask, axis=1) + 1

    detection_times_days = np.full(number_of_trials, np.nan)
    detection_depths = np.full(number_of_trials, np.nan)
    detection_times_days[detected] = measurement_cycles[first_positions[detected]] / cycles_per_day
    detection_depths[detected] = true_depth_fractions[first_positions[detected]]

    critical_time_days = measurement_cycles[-1] / cycles_per_day
    lead_times_days = critical_time_days - detection_times_days
    probability_before_failure = float(np.mean(detected))

    probabilities_by_depth = {}
    initial_depth = float(true_depth_fractions[0])
    for depth_threshold in depth_thresholds:
        label = f"{depth_threshold:.2f}"
        if initial_depth >= depth_threshold:
            probabilities_by_depth[label] = None
            continue
        before_threshold = detected & (detection_depths < depth_threshold)
        probabilities_by_depth[label] = float(np.mean(before_threshold))

    if np.any(detected):
        median_detection_time = float(np.nanmedian(detection_times_days))
        median_detection_depth = float(np.nanmedian(detection_depths))
        median_lead_time = float(np.nanmedian(lead_times_days))
    else:
        median_detection_time = None
        median_detection_depth = None
        median_lead_time = None

    return DetectionMonteCarloResult(
        threshold_tesla=threshold_tesla,
        false_alarm_rate_validation=false_alarm_rate_validation,
        detection_probability_before_failure=probability_before_failure,
        median_detection_time_days=median_detection_time,
        median_depth_at_detection=median_detection_depth,
        median_lead_time_days=median_lead_time,
        probability_before_depth_thresholds=probabilities_by_depth,
    )
