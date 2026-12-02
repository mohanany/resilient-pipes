"""Material-state model for hydrogen-aware pipeline integrity assessment.

Layer chain:
    environment -> uptake (surface entry) -> trapping/diffusion
    -> degradation law -> fracture mechanics input

Every quantitative parameter carries provenance and a charging-regime tag.
No point estimates are produced without uncertainty.
"""

from material_state.parameters import ModelParameter, ChargingRegime
from material_state.uptake import UptakeModel
from material_state.trapping import TrappingModel
from material_state.degradation import DegradationLaw
from material_state.passivation import PassivationModel

__all__ = [
    "ModelParameter",
    "ChargingRegime",
    "UptakeModel",
    "TrappingModel",
    "DegradationLaw",
    "PassivationModel",
]

__version__ = "0.1.0"
