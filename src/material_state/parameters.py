"""Parameter infrastructure: provenance, units, uncertainty, and regime tagging.

The charging-regime tag exists because a unit audit (see DATA_STUDY.md) showed
that applying electrochemical-regime solubility parameters to gaseous service
overestimates lattice hydrogen by orders of magnitude.
"""
from __future__ import annotations

import enum
from dataclasses import dataclass, field


class ChargingRegime(enum.Enum):
    """Hydrogen-charging regime a parameter is valid in."""

    GASEOUS = "gaseous"
    ELECTROCHEMICAL = "electrochemical"
    BOTH = "both"
    UNKNOWN = "unknown"


@dataclass
class ModelParameter:
    """A quantitative model input with mandatory provenance.

    Attributes
    ----------
    name : str
        Parameter name.
    value : float
        Central estimate.
    uncertainty : float
        One-standard-deviation scale. Zero means exact (rarely justified).
    units : str
        Physical units, explicit and non-empty.
    provenance : str
        Citation or measurement description.
    regime : ChargingRegime
        Charging regime this value is valid in.
    distribution : str
        Uncertainty model: "normal", "lognormal", or "uniform".
    bounds : tuple
        Hard physical bounds (lower, upper).
    """

    name: str
    value: float
    uncertainty: float
    units: str
    provenance: str
    regime: ChargingRegime = ChargingRegime.UNKNOWN
    distribution: str = "normal"
    bounds: tuple = (float("-inf"), float("inf"))
    notes: str = field(default="")

    def __post_init__(self):
        if not self.units:
            raise ValueError(f"{self.name}: units must be explicit")
        if self.uncertainty < 0:
            raise ValueError(f"{self.name}: uncertainty cannot be negative")
        if not (self.bounds[0] <= self.value <= self.bounds[1]):
            raise ValueError(f"{self.name}: value outside declared bounds")

    def check_regime(self, regime: ChargingRegime) -> None:
        """Raise if the parameter is used outside its valid charging regime."""
        if self.regime in (ChargingRegime.BOTH, regime):
            return
        if self.regime is ChargingRegime.UNKNOWN or regime is ChargingRegime.UNKNOWN:
            raise ValueError(
                f"{self.name}: regime unverified (parameter={self.regime.value}, "
                f"use={regime.value}); cross-regime use requires conversion evidence"
            )
        raise ValueError(
            f"{self.name}: valid in {self.regime.value} charging, "
            f"cannot be applied to {regime.value} service without conversion evidence"
        )
