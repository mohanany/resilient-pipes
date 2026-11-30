"""Layer 2: lattice diffusion and trap occupancy under Oriani local equilibrium.

Reference relations (Liu et al., J. Mater. Sci. Technol. 2017; verified via
literature search 2026-11-30):

    theta_T / (1 - theta_T) = (C_L / N_L) * exp(E_b / R T)     [Oriani]
    D_eff = D_L / (1 + (N_T / N_L) * exp(E_b / R T))           [low occupancy]

with C_L lattice hydrogen, N_L lattice site density, N_T trap site density,
E_b trap binding energy. Multiple trap types are independent additive terms.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from material_state.parameters import ChargingRegime, ModelParameter

GAS_CONSTANT_J_MOL_K = 8.314


@dataclass
class TrapSpecies:
    """One population of trapping sites."""

    label: str
    binding_energy: ModelParameter  # kJ/mol
    site_density: ModelParameter  # mol/mm3


@dataclass
class TrappingModel:
    """Oriani-equilibrium trapping state for a ferritic steel."""

    lattice_site_density: ModelParameter  # mol/mm3
    lattice_diffusivity: ModelParameter  # mm2/s at reference temperature
    reference_temperature_K: float
    traps: list[TrapSpecies] = field(default_factory=list)
    regime: ChargingRegime = ChargingRegime.UNKNOWN

    def trap_retardation_factor(self, temperature_K: float) -> float:
        """Sum of trap contributions to diffusivity reduction, dimensionless."""
        rt_j = GAS_CONSTANT_J_MOL_K * temperature_K
        factor = 0.0
        for trap in self.traps:
            exponent = trap.binding_energy.value * 1000.0 / rt_j
            factor += (trap.site_density.value / self.lattice_site_density.value) * math.exp(exponent)
        return factor

    def effective_diffusivity(self, temperature_K: float) -> float:
        """Oriani effective diffusivity in mm2/s."""
        if temperature_K <= 0:
            raise ValueError("temperature must be positive")
        return self.lattice_diffusivity.value / (1.0 + self.trap_retardation_factor(temperature_K))

    def trapped_fraction(self, lattice_concentration: float, temperature_K: float) -> float:
        """Fraction of total hydrogen residing in traps at equilibrium.

        Oriani low-occupancy approximation: C_T = C_L * retardation_factor.
        Valid when occupancy is low; documented limitation.
        """
        if lattice_concentration < 0:
            raise ValueError("concentration cannot be negative")
        factor = self.trap_retardation_factor(temperature_K)
        return factor / (1.0 + factor)

    @classmethod
    def x70_baseline(cls) -> "TrappingModel":
        """X70 baseline from the published permeation study.

        Provenance caution: binding energy and trap density were ASSUMED in the
        source, not fitted. They enter as uncertain priors here.
        """
        lattice_sites = ModelParameter(
            name="lattice_site_density", value=0.0002, uncertainty=0.0,
            units="mol/mm3", provenance="X70 bulk-diffusion study (lattice geometry)",
            regime=ChargingRegime.BOTH, bounds=(0.0, 0.01),
        )
        diffusivity = ModelParameter(
            name="lattice_diffusivity", value=0.1, uncertainty=0.05,
            units="mm2/s", provenance="X70 bulk-diffusion study jump frequency",
            regime=ChargingRegime.BOTH, bounds=(0.0, 1.0),
            notes="Treated as effective room-temperature lattice value; "
            "temperature dependence requires separate activation input.",
        )
        vacancy_like_traps = TrapSpecies(
            label="strong_traps_assumed",
            binding_energy=ModelParameter(
                name="binding_energy", value=32.8, uncertainty=10.0,
                units="kJ/mol", provenance="X70 study ASSUMPTION (not fitted)",
                regime=ChargingRegime.BOTH, bounds=(10.0, 80.0),
                notes="Literature range for ferritic traps is 20-80 kJ/mol.",
            ),
            site_density=ModelParameter(
                name="trap_site_density", value=2.53e-8, uncertainty=2.0e-8,
                units="mol/mm3", provenance="X70 study ASSUMPTION (not fitted)",
                regime=ChargingRegime.BOTH, bounds=(0.0, 1e-6),
            ),
        )
        return cls(
            lattice_site_density=lattice_sites,
            lattice_diffusivity=diffusivity,
            reference_temperature_K=298.0,
            traps=[vacancy_like_traps],
            regime=ChargingRegime.ELECTROCHEMICAL,
        )
