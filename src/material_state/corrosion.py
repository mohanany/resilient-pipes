"""Remaining-strength assessment of corroded pipeline steel: ASME B31G and
Modified B31G (0.85 dL method).

Implements the thin-walled burst-pressure models exactly as published in the
review of Zhu, "Burst pressure models and validations for thick-walled
pipelines containing corrosion defects" (OSTI 3017239, equations 9-14), which
restates the original Kiefner & Vieth NG-18/PRCI formulations. All constants
are STANDARD provenance from that source:

  ASME B31G (1984):     flow stress = 1.1 * SMYS,  parabolic area (2/3 factor),
                        M = sqrt(1 + 0.8 q^2), q = L/sqrt(D t)
  Modified B31G (1989): flow stress = SMYS + 69 MPa (SMYS + 10 ksi),
                        arbitrary area (0.85 factor),
                        M = sqrt(1 + 0.6275 q^2 - 0.003375 q^4)  for q^2 <= 50
                        M = 3.3 + 0.032 q^2                       for q^2 > 50
  Burst pressure:       P = 2 sigma_flow t/D * (1 - c(d/t)) / (1 - c(d/t)/M)
  Validity: d/t <= 0.8, thin wall (D/t >= 20), vintage grades up to X65.

Published validation statistics (OSTI 3017239, Tables 1-2, ratio
predicted/measured against full-scale burst tests):
  real corrosion defects: Mod B31G mean 0.826, COV 17.1% (conservative bias)
  machined defects:       Mod B31G mean 0.896, COV 18.2%
These numbers are the classical remaining-strength uncertainty baseline for
the mission's Stage E comparison.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

MODB31G_FLOW_STRESS_OFFSET_MPA = 69.0   # SMYS + 10 ksi, STANDARD
AREA_FACTOR_MODIFIED = 0.85             # arbitrary profile, STANDARD
AREA_FACTOR_ORIGINAL = 2.0 / 3.0        # parabolic profile, STANDARD
MAX_DEPTH_FRACTION = 0.8                # validity limit, STANDARD


def folias_factor_modified(length_m, diameter_m, wall_m):
    """Two-part Folias bulging factor of Modified B31G (STANDARD equations)."""
    folias_length_parameter_squared = (length_m ** 2) / (diameter_m * wall_m)
    if folias_length_parameter_squared <= 50.0:
        return math.sqrt(1.0 + 0.6275 * folias_length_parameter_squared - 0.003375 * folias_length_parameter_squared ** 2)
    return 3.3 + 0.032 * folias_length_parameter_squared


def folias_factor_original(length_m, diameter_m, wall_m):
    """Single-term Folias factor of the original ASME B31G."""
    folias_length_parameter_squared = (length_m ** 2) / (diameter_m * wall_m)
    return math.sqrt(1.0 + 0.8 * folias_length_parameter_squared)


@dataclass
class CorrodedPipeAssessment:
    """Burst pressure of a thin-walled pipe with one axial corrosion defect."""

    outer_diameter_m: float
    wall_thickness_m: float
    smys_mpa: float

    def _check_inputs(self, defect_depth_m, defect_length_m):
        if defect_depth_m < 0 or defect_length_m <= 0:
            raise ValueError("defect dimensions invalid")
        depth_fraction = defect_depth_m / self.wall_thickness_m
        if depth_fraction > MAX_DEPTH_FRACTION:
            raise ValueError(
                f"d/t = {depth_fraction:.3f} exceeds the 0.8 validity limit of the model")
        if self.outer_diameter_m / self.wall_thickness_m < 20.0:
            raise ValueError("D/t < 20: thin-wall models are not valid here")

    def burst_pressure_modified_b31g_mpa(self, defect_depth_m, defect_length_m):
        """Modified B31G (0.85 dL) predicted FAILURE pressure in MPa.

        NOTE: this is the predicted burst (failure) pressure, not a safe
        operating pressure. Operators derate it further by design/class factors.
        """
        self._check_inputs(defect_depth_m, defect_length_m)
        flow_stress = self.smys_mpa + MODB31G_FLOW_STRESS_OFFSET_MPA
        folias = folias_factor_modified(defect_length_m, self.outer_diameter_m, self.wall_thickness_m)
        depth_term = AREA_FACTOR_MODIFIED * defect_depth_m / self.wall_thickness_m
        geometry_factor = (1.0 - depth_term) / (1.0 - depth_term / folias)
        return flow_stress * (2.0 * self.wall_thickness_m / self.outer_diameter_m) * geometry_factor

    def burst_pressure_original_b31g_mpa(self, defect_depth_m, defect_length_m):
        """Original ASME B31G predicted failure pressure in MPa (1984 form).

        Uses the parabolic 2/3 area representation and 1.1*SMYS flow stress.
        The original standard additionally switches to a rectangular long-defect
        simplification for L > sqrt(20 D t); here the continuous NG-18 form is
        kept, as documented in the source review equations 9-11.
        """
        self._check_inputs(defect_depth_m, defect_length_m)
        flow_stress = 1.1 * self.smys_mpa
        folias = folias_factor_original(defect_length_m, self.outer_diameter_m, self.wall_thickness_m)
        depth_term = AREA_FACTOR_ORIGINAL * defect_depth_m / self.wall_thickness_m
        geometry_factor = (1.0 - depth_term) / (1.0 - depth_term / folias)
        return flow_stress * (2.0 * self.wall_thickness_m / self.outer_diameter_m) * geometry_factor
