"""Layer 1: surface uptake — hydrogen entry flux as a function of gas composition.

Evidence basis (see data/material_state/l360_permeation_vs_environment.csv):
    - L360 steel, 6 MPa H2: entry flux 1.2637 uA/cm2
    - +350 ppm O2: 0.0411 uA/cm2 (31x reduction)
    - +35 ppm O2: 0.5674 uA/cm2 (2.2x reduction)

The reduction is attributed to competitive adsorption of surface-active
impurities occupying dissociation sites. We model it with a Langmuir-type
competitive inhibition factor. Two measured points cannot validate a model;
they calibrate it provisionally. The calibration MUST be revisited when
additional gas-composition permeation data become available.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from material_state.parameters import ChargingRegime, ModelParameter


@dataclass
class UptakeModel:
    """Competitive-adsorption inhibition of hydrogen entry.

    reduction_factor(o2_ppm) = 1 / (1 + inhibition_strength * o2_ppm)

    This single-parameter form reproduces the L360 data qualitatively
    (steep inhibition) but cannot fit both points exactly; the two points
    themselves imply a non-Langmuirian steepness (stronger than linear-site
    competition), consistent with oxide-catalyzed O2 adsorption blocking
    chains of sites. We therefore calibrate to the geometric mean of the
    implied strengths and carry an uncertainty spanning both.
    """

    inhibition_strength: ModelParameter

    @classmethod
    def calibrated_to_l360(cls) -> "UptakeModel":
        # Point-implied strengths from phi = 1/(1 + k*c):
        # 35 ppm -> phi=0.449  => k = 0.0351 per ppm
        # 350 ppm -> phi=0.0325 => k = 0.0850 per ppm
        strength_center = math.sqrt(0.0351 * 0.0850)  # geometric mean ~0.0546
        strength_spread = 0.0300  # spans both implied values at ~1 sigma
        inhibition = ModelParameter(
            name="o2_inhibition_strength",
            value=round(strength_center, 5),
            uncertainty=strength_spread,
            units="1/ppm_O2",
            provenance="Zhang et al. L360 permeation study (6 MPa H2); "
            "two-point calibration, provisional",
            regime=ChargingRegime.GASEOUS,
            distribution="normal",
            bounds=(0.0, 1.0),
            notes="High-uncertainty: two points cannot validate the "
            "functional form. Do not extrapolate beyond 350 ppm O2.",
        )
        return cls(inhibition_strength=inhibition)

    def reduction_factor(self, o2_ppm: float) -> float:
        """Hydrogen entry flux relative to pure-H2 baseline at given O2 level."""
        if o2_ppm < 0:
            raise ValueError("o2_ppm cannot be negative")
        return 1.0 / (1.0 + self.inhibition_strength.value * o2_ppm)

    def entry_flux_uA_cm2(
        self,
        baseline_flux_uA_cm2: float,
        o2_ppm: float,
    ) -> float:
        """Entry flux given a pure-H2 baseline flux and oxygen contamination."""
        return baseline_flux_uA_cm2 * self.reduction_factor(o2_ppm)

    def sieverts_surface_concentration(
        self,
        solubility_wppm_per_sqrt_bar: float,
        h2_partial_pressure_bar: float,
    ) -> float:
        """Sieverts-law lattice surface concentration in gaseous service.

        WARNING: the solubility prefactor must be valid for GASEOUS charging.
        Electrochemical prefactors (e.g., 17 wppm/bar^0.5 from the X70 study)
        must NOT be passed here; see the regime-tag rule in parameters.py.
        """
        if h2_partial_pressure_bar < 0:
            raise ValueError("partial pressure cannot be negative")
        return solubility_wppm_per_sqrt_bar * math.sqrt(h2_partial_pressure_bar)
