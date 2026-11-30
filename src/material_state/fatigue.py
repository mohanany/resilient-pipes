"""Fatigue crack-growth coupling: HELPR's ASME Code Case 2938 equations integrated
from an initial flaw to the critical flaw size set by the toughness posterior.

Units follow the ASME master-curve convention verified in the PVP2022 presentation:
crack sizes in meters, stress intensity in MPa*sqrt(m), rates in m/cycle. Environment temperature in Kelvin (HELPR bounds 230-330 K).

This is a simplified integration layer: constant-amplitude cycling, thin-wall hoop
stress, single geometry factor. It isolates the question "how does toughness
uncertainty propagate into fatigue life uncertainty" before full HELPR coupling.
"""
from __future__ import annotations

import numpy as np

from helpr.physics.crack_growth import CrackGrowth


def make_hydrogen_growth_model(volume_fraction_h2: float, max_pressure_mpa: float = 10.0,
                               min_pressure_mpa: float = 6.0, temperature_k: float = 293.0):
    """Build HELPR CrackGrowth with CC2938 equations for a hydrogen blend."""
    from helpr.physics.environment import EnvironmentSpecification
    environment = EnvironmentSpecification(
        max_pressure=max_pressure_mpa,
        min_pressure=min_pressure_mpa,
        temperature=temperature_k,
        volume_fraction_h2=volume_fraction_h2,
    )
    return CrackGrowth(environment, {"model_name": "code_case_2938"})


def stress_intensity_range_mpa_sqrtm(delta_stress_mpa: float, crack_depth_m: float,
                                     geometry_factor: float = 1.12) -> float:
    """Delta-K for a surface flaw under membrane stress cycling, MPa*sqrt(m)."""
    return geometry_factor * delta_stress_mpa * float(np.sqrt(np.pi * crack_depth_m))


def cycles_to_failure(
    growth_model: CrackGrowth,
    initial_depth_m: float,
    critical_depth_m: float,
    delta_stress_mpa: float,
    r_ratio: float = 0.5,
    geometry_factor: float = 1.12,
    max_cycles: float = 1e7,
) -> float:
    """Euler integration of crack growth with HELPR's own rate equations.

    Steps the crack in small depth increments; each step's cycle count comes
    from the Code Case 2938 (or configured) model via calc_delta_n. Returns
    total cycles to reach critical depth, or max_cycles if not reached.
    """
    if initial_depth_m <= 0 or critical_depth_m <= initial_depth_m:
        raise ValueError("require 0 < initial depth < critical depth")
    depth = initial_depth_m
    span = critical_depth_m - initial_depth_m
    step = max(span / 200.0, 1e-5)
    total_cycles = 0.0
    while depth < critical_depth_m and total_cycles < max_cycles:
        delta_k = stress_intensity_range_mpa_sqrtm(delta_stress_mpa, depth, geometry_factor)
        increment_cycles = growth_model.calc_delta_n(step, delta_k, r_ratio)
        total_cycles += float(increment_cycles)
        depth += step
    return total_cycles


def fatigue_life_distribution(
    toughness_samples_mpa_sqrtm: np.ndarray,
    growth_model: CrackGrowth,
    initial_depth_m: float,
    mean_stress_mpa: float,
    stress_ratio_r: float,
    wall_thickness_m: float,
    geometry_factor: float = 1.12,
    max_cycles: float = 1e7,
) -> dict:
    """Propagate toughness posterior samples into fatigue-life statistics.

    Critical flaw depth derives from each toughness sample at the MAXIMUM stress
    (fracture governs the endpoint); growth is driven by the cyclic range.
    Toughness samples implying critical depth at or below the initial flaw are
    immediate-failure cases (zero life) and are counted, not discarded.
    """
    max_stress = mean_stress_mpa / (1.0 + stress_ratio_r) * 2.0
    delta_stress = max_stress * (1.0 - stress_ratio_r)
    lives = []
    immediate_failures = 0
    for toughness in np.asarray(toughness_samples_mpa_sqrtm):
        ratio = toughness / (geometry_factor * max_stress)
        critical_m = ratio * ratio / np.pi  # meters (K in MPa.sqrt(m))
        critical_m = min(critical_m, wall_thickness_m)  # leak-before-break cap
        if critical_m <= initial_depth_m:
            immediate_failures += 1
            lives.append(0.0)
            continue
        lives.append(cycles_to_failure(
            growth_model, initial_depth_m, critical_m, delta_stress,
            r_ratio=stress_ratio_r, geometry_factor=geometry_factor,
            max_cycles=max_cycles,
        ))
    lives_array = np.array(lives)
    survived = lives_array[lives_array >= max_cycles]
    finite = lives_array[(lives_array > 0) & (lives_array < max_cycles)]
    return {
        "life_samples_cycles": lives_array,
        "immediate_failure_fraction": immediate_failures / len(lives_array),
        "survival_fraction_at_max_cycles": len(survived) / len(lives_array),
        "median_life_finite": float(np.median(finite)) if len(finite) else float("nan"),
        "p5_life_finite": float(np.percentile(finite, 5)) if len(finite) else float("nan"),
        "p95_life_finite": float(np.percentile(finite, 95)) if len(finite) else float("nan"),
    }
