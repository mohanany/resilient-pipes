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

import csv
import math
import re
from dataclasses import dataclass, field
from pathlib import Path

from material_state.parameters import ChargingRegime, ModelParameter


L360_PERMEATION_TABLE = (
    Path(__file__).resolve().parents[2] / "data" / "material_state"
    / "l360_permeation_vs_environment.csv"
)
PURE_HYDROGEN_LABEL = "6 MPa H2"
O2_ONLY_PATTERN = re.compile(r"(\d+) ppm O2 \+ 6 MPa H2")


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
    point_implied_strengths: dict = field(default_factory=dict)

    @classmethod
    def calibrated_to_l360(cls, table_path: Path = L360_PERMEATION_TABLE) -> "UptakeModel":
        """Calibrate from the committed L360 permeation table (Zhou, Zhou & Zhang 2024).

        Each O2-only row implies one strength via phi = 1 / (1 + k * c). All numbers
        are DERIVED from the table. Modelling choices (ASSUMED, declared): the central
        value is the geometric mean of the implied strengths, and the uncertainty is
        half their range. The implied strengths disagree by a factor > 2, which is
        direct evidence that this single-parameter form does not describe the data.
        """
        flux_by_o2_ppm = {}
        baseline_flux = None
        with open(table_path, newline="") as table_file:
            for row in csv.DictReader(table_file):
                environment = row["environment"]
                flux = float(row["steady_state_current_uA_cm2"].split("±")[0])
                if environment == PURE_HYDROGEN_LABEL:
                    baseline_flux = flux
                    continue
                oxygen_only = O2_ONLY_PATTERN.fullmatch(environment)
                if oxygen_only:
                    flux_by_o2_ppm[float(oxygen_only.group(1))] = flux
        if baseline_flux is None or len(flux_by_o2_ppm) < 2:
            raise ValueError("permeation table lacks the pure-H2 row or two O2-only rows")

        implied = {
            o2_ppm: (baseline_flux / flux - 1.0) / o2_ppm
            for o2_ppm, flux in flux_by_o2_ppm.items()
        }
        strengths = list(implied.values())
        inhibition = ModelParameter(
            name="o2_inhibition_strength",
            value=math.exp(sum(math.log(strength) for strength in strengths) / len(strengths)),
            uncertainty=(max(strengths) - min(strengths)) / 2.0,
            units="1/ppm_O2",
            provenance="Zhou, Zhou & Zhang, Materials 17(9):2157 (2024), Table 3; "
            "derived from l360_permeation_vs_environment.csv",
            regime=ChargingRegime.GASEOUS,
            distribution="normal",
            bounds=(0.0, max(strengths) * 2.0),
            notes="Provisional. Valid only inside the measured O2 range of the table. "
            "Superseded in principle by the Somerday crack-tip passivation model.",
        )
        return cls(inhibition_strength=inhibition, point_implied_strengths=implied)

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
