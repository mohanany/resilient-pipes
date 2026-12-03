"""Audited Fe2H quantum-chemistry chain with explicit numeric provenance."""

from .constants import HARTREE_TO_EV
from .chemistry import build_molecule, fe_fe_distance_angstrom

__all__ = ["HARTREE_TO_EV", "build_molecule", "fe_fe_distance_angstrom"]
