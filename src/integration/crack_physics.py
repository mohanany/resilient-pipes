"""HELPR crack-evolution adapter for the validated Sandia reference case.

This module deliberately delegates quantitative fatigue evolution to HELPR's
Code Case 2938 implementation.  The same configuration reproduces the Sandia
initial stress intensity within 0.04% and the IPC2024-134173 published life at
ratio 0.991 in the repository acceptance artifacts.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterable, List

import numpy as np

from helpr.physics.crack_growth import CrackGrowth
from helpr.physics.crack_initiation import DefectSpecification
from helpr.physics.environment import EnvironmentSpecification
from helpr.physics.life_assessment import LifeAssessment
from helpr.physics.material import MaterialSpecification
from helpr.physics.pipe import Pipe
from helpr.physics.stress_state import InternalAxialHoopStress

from .case_definition import EngineeringCase


@dataclass(frozen=True)
class CrackTrajectory:
    """One deterministic HELPR crack-growth trajectory."""

    initial_depth_fraction: float
    cycles: np.ndarray
    depth_fractions: np.ndarray
    critical_cycles: float
    cycles_per_day: float

    @property
    def critical_time_days(self) -> float:
        """Time at the end-of-assessment depth a/t = 0.8."""
        return self.critical_cycles / self.cycles_per_day

    def depth_at_cycles(self, query_cycles: np.ndarray) -> np.ndarray:
        """Interpolate depth fraction at cycle counts, returning NaN after critical."""
        return np.interp(
            query_cycles,
            self.cycles,
            self.depth_fractions,
            left=np.nan,
            right=np.nan,
        )

    def time_days_at_cycles(self, query_cycles: np.ndarray) -> np.ndarray:
        """Convert cycle counts to elapsed days at the documented cycling cadence."""
        return np.asarray(query_cycles) / self.cycles_per_day


def interpolate_cycles_at_depth(cycles: np.ndarray, depth_fractions: np.ndarray, target_depth_fraction: float) -> float:
    """Return the first cycle count at which a monotonic depth trajectory reaches a target."""
    if depth_fractions[0] >= target_depth_fraction:
        return float(cycles[0])
    if depth_fractions[-1] < target_depth_fraction:
        return float("nan")
    return float(np.interp(target_depth_fraction, depth_fractions, cycles))


def run_helpr_trajectory(engineering: EngineeringCase, initial_depth_fraction: float) -> CrackTrajectory:
    """Run HELPR for one initial depth fraction of the Sandia reference flaw."""
    pipe_module = Pipe(
        outer_diameter=engineering.outer_diameter_m,
        wall_thickness=engineering.wall_thickness_m,
    )
    material_module = MaterialSpecification(
        yield_strength=engineering.yield_strength_mpa,
        fracture_resistance=engineering.fracture_resistance_mpa_sqrtm,
    )
    defect_module = DefectSpecification(
        flaw_depth=100.0 * initial_depth_fraction,  # DERIVED: HELPR expects percent, not fraction.
        flaw_length=engineering.initial_flaw_length_m,
        surface="inside",
    )
    environment_module = EnvironmentSpecification(
        max_pressure=engineering.max_pressure_mpa,
        min_pressure=engineering.min_pressure_mpa,
        temperature=engineering.temperature_k,
        volume_fraction_h2=engineering.hydrogen_volume_fraction,
    )
    stress_module = InternalAxialHoopStress(
        pipe=pipe_module,
        environment=environment_module,
        material=material_module,
        defect=defect_module,
        stress_intensity_method="anderson",
    )
    crack_growth_module = CrackGrowth(
        environment=environment_module,
        growth_model_specification={"model_name": "code_case_2938"},
    )
    evaluation = LifeAssessment(
        pipe_specification=pipe_module,
        stress_state=stress_module,
        crack_growth=crack_growth_module,
        delta_c_rule="proportional",
    )
    result = evaluation.calc_life_assessment(max_cycles=math.inf, cycle_step=None)

    cycles = np.asarray(result["Total cycles"], dtype=float)
    depth_fractions = np.asarray(result["a/t"], dtype=float)
    critical_cycles = interpolate_cycles_at_depth(
        cycles,
        depth_fractions,
        engineering.critical_depth_fraction,
    )
    if not np.isfinite(critical_cycles):
        raise RuntimeError(
            f"HELPR trajectory starting at a/t={initial_depth_fraction:.3f} "
            f"did not reach a/t={engineering.critical_depth_fraction:.2f}"
        )
    return CrackTrajectory(
        initial_depth_fraction=initial_depth_fraction,
        cycles=cycles,
        depth_fractions=depth_fractions,
        critical_cycles=critical_cycles,
        cycles_per_day=engineering.cycles_per_day,
    )


def run_population_trajectories(
    engineering: EngineeringCase,
    initial_depth_fractions: Iterable[float],
) -> List[CrackTrajectory]:
    """Run HELPR for every member of the initial-defect population."""
    return [run_helpr_trajectory(engineering, depth_fraction)
            for depth_fraction in initial_depth_fractions]


def integer_measurement_cycles(trajectory: CrackTrajectory) -> np.ndarray:
    """Return integer pressure-cycle indices from installation through critical depth.

    One magnetic snapshot per pressure cycle is a DERIVED cadence: the NIST-grounded
    service frequency is documented in cycles/day, so the pressure cycle is the
    natural load-synchronous sampling unit.
    """
    final_integer_cycle = int(np.floor(trajectory.critical_cycles))
    return np.arange(final_integer_cycle + 1, dtype=float)
