"""Layer 4: integrity assessment coupling — material state to inspection requirements.

Core relation (linear-elastic fracture mechanics, through-wall flaw idealization):

    K = Y * sigma * sqrt(pi * a)   =>   a_crit = (1/pi) * (K_IC / (Y sigma))^2

The critical flaw size scales with the SQUARE of toughness. Toughness uncertainty
therefore amplifies into inspection-requirement uncertainty: this module exists to
quantify how much of the detectability requirement is driven by material-state
uncertainty versus geometry/loading uncertainty.

The geometry factor and the reliability level have NO defaults: the caller must
supply them with a documented basis. This module is an analytic screening relation
only; quantitative crack evolution is delegated to HELPR (see acceptance test). Full probabilistic coupling to
HELPR (fatigue evolution, pressure spectra) is the documented next step; this
module deliberately isolates the fracture-resistance channel first.
"""
from __future__ import annotations

import numpy as np

BAR_TO_MPA = 0.1  # SI definition: 1 bar = 0.1 MPa


def hoop_stress_mpa(pressure_bar: float, outer_diameter_mm: float, wall_thickness_mm: float) -> float:
    """Thin-wall hoop stress in MPa. Valid for D/t >~ 20."""
    if wall_thickness_mm <= 0 or outer_diameter_mm <= 0:
        raise ValueError("geometry must be positive")
    diameter_ratio = outer_diameter_mm / wall_thickness_mm
    if diameter_ratio < 10:
        raise ValueError(f"D/t={diameter_ratio:.1f}: thin-wall approximation unreliable")
    pressure_mpa = pressure_bar * BAR_TO_MPA
    mean_diameter = outer_diameter_mm - wall_thickness_mm
    return pressure_mpa * mean_diameter / (2.0 * wall_thickness_mm)


def critical_flaw_depth_mm(
    toughness_mpa_sqrtm: float,
    stress_mpa: float,
    geometry_factor: float,
) -> float:
    """Critical surface-flaw depth in mm (units: MPa, sqrt(m)->mm via x1000 conversion).

    a_crit [mm] = 1000/pi * (K / (Y sigma))^2 with K in MPa.sqrt(m).
    """
    if stress_mpa <= 0:
        raise ValueError("stress must be positive")
    ratio = toughness_mpa_sqrtm / (geometry_factor * stress_mpa)
    return 1000.0 * ratio * ratio / np.pi


def critical_flaw_distribution(
    toughness_samples_mpa_sqrtm: np.ndarray,
    stress_mpa: float,
    geometry_factor: float,
) -> dict:
    """Propagate toughness posterior samples into critical-flaw statistics."""
    flaws = critical_flaw_depth_mm(np.asarray(toughness_samples_mpa_sqrtm), stress_mpa, geometry_factor)
    return {
        "flaw_samples_mm": flaws,
        "median_mm": float(np.median(flaws)),
        "p5_mm": float(np.percentile(flaws, 5)),
        "p95_mm": float(np.percentile(flaws, 95)),
    }


def detection_requirement(
    toughness_samples_mpa_sqrtm: np.ndarray,
    stress_mpa: float,
    wall_thickness_mm: float,
    reliability: float,
    geometry_factor: float,
) -> dict:
    """Smallest flaw depth inspection must reliably detect.

    Logic: to ensure failure is impossible for undetected flaws at the given
    reliability, inspection must detect any flaw larger than the lower
    reliability-quantile of the critical-flaw distribution. Expressed both in
    mm and as a fraction of wall thickness.
    """
    stats = critical_flaw_distribution(toughness_samples_mpa_sqrtm, stress_mpa, geometry_factor)
    required = float(np.percentile(stats["flaw_samples_mm"], 100.0 * (1.0 - reliability)))
    return {
        "required_detection_mm": required,
        "required_detection_fraction_of_wall": required / wall_thickness_mm,
        "critical_flaw_median_mm": stats["median_mm"],
        "critical_flaw_p95_mm": stats["p95_mm"],
        "interpretation": (
            "Inspection must reliably detect flaws above the lower reliability "
            "quantile of the critical-flaw distribution; the spread of that "
            "distribution is the material-state contribution to inspection cost."
        ),
    }
