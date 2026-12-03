"""Numerical constants and settings for the quantum-chemistry chain.

Every value carries an explicit provenance class. Values labelled ASSUMED are
numerical-method choices, not physical measurements; they are exposed here so
that they can be tightened or replaced without editing the implementation.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ProvenanceValue:
    """A numeric value with mandatory provenance metadata."""

    value: float
    units: str
    provenance: str
    basis_class: str


HARTREE_TO_EV = ProvenanceValue(
    27.211386245981,
    "eV/Hartree",
    "STANDARD: 2022 CODATA, NIST Fundamental Physical Constants, "
    "hartree-electron volt relationship; retrieved by web search on 2026-12-03 "
    "from https://pml.nist.gov/cuu/Constants/Table/allascii.txt",
    "STANDARD",
)

BCC_FE_LATTICE_CONSTANT_ANGSTROM = ProvenanceValue(
    2.8664,
    "Angstrom",
    "MEASURED: alpha-Fe lattice constant at 25 C reported by National Bureau "
    "of Standards Circular 539, Volume IV (1955), alpha-iron powder-pattern "
    "entry; independent values clustered around 2.8664 Angstrom; PDF located at "
    "https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular539v4.pdf",
    "MEASURED",
)

H2_BOND_LENGTH_ANGSTROM = ProvenanceValue(
    0.7414,
    "Angstrom",
    "MEASURED: NIST CCCBDB experimental geometry for H2, Cartesian coordinate "
    "separation 0.7414 Angstrom, equilibrium reference rHH=0.741 Angstrom from "
    "Huber and Herzberg (1979), DOI 10.1007/978-1-4757-0961-2; CCCBDB page "
    "https://cccbdb.nist.gov/exp2x.asp?casno=1333740",
    "MEASURED",
)

H_HEIGHT_SCAN_ANGSTROM = (
    ProvenanceValue(0.9, "Angstrom", "OPERATOR: lower endpoint of the coarse scan requested for this mission", "OPERATOR"),
    ProvenanceValue(1.1, "Angstrom", "OPERATOR: midpoint of the coarse scan requested for this mission; also qpipe's previously undocumented value", "OPERATOR"),
    ProvenanceValue(1.3, "Angstrom", "OPERATOR: upper endpoint of the coarse scan requested for this mission", "OPERATOR"),
)

FE2H_SPIN_2S_SCAN = (1, 3, 5, 7, 9)  # OPERATOR: scan multiplicities 2,4,6,8,10 for the odd-electron Fe2H cluster.
FE2_SPIN_2S_SCAN = (0, 2, 4, 6, 8)   # OPERATOR: scan multiplicities 1,3,5,7,9 for the even-electron Fe2 cluster.

BASIS_SET = "def2-svp"
DFT_XC = "pbe"

# Numerical SCF settings. These are method tolerances, not physical constants.
SCF_CONV_TOL_HARTREE = ProvenanceValue(
    1.0e-8,
    "Hartree",
    "ASSUMED: tight enough that residual SCF energy noise is far below the milli-Hartree reporting scale; "
    "used with a looser gradient criterion because Fe clusters show small-amplitude gradient oscillations.",
    "ASSUMED",
)
SCF_CONV_TOL_GRAD = ProvenanceValue(
    1.0e-3,
    "atomic units",
    "ASSUMED: numerical convergence-aid for open-shell Fe clusters; final energy uncertainty is estimated "
    "from the final energy step rather than interpreted as a physical error bar.",
    "ASSUMED",
)
SCF_MAX_CYCLES = 150  # ASSUMED: upper bound selected to fit the local 40-minute compute budget.
DFT_GRID_LEVEL = 3    # ASSUMED: PySCF medium-quality numerical grid; inherited from qpipe for comparability.
DYNAMIC_LEVEL_SHIFT_FACTOR = 1.0  # ASSUMED: PySCF documented dynamic level-shift default scale for difficult SCF.
FALLBACK_LEVEL_SHIFT_HARTREE = 0.2  # ASSUMED: fixed shift used only if dynamic shifting fails; a convergence aid with no physical meaning.
FALLBACK_DAMPING_FRACTION = 0.2  # ASSUMED: fixed SCF damping fraction used only if dynamic shifting fails; no physical meaning.

CC_MAX_CYCLES = 200  # ASSUMED: inherited from qpipe; upper iteration limit rather than a physical parameter.
FE_FROZEN_CORE_ORBITALS_PER_ATOM = 9  # ASSUMED: freeze Fe 1s,2s,2p,3s,3p spatial orbitals as in qpipe.

ACTIVE_DOCC_ORBITALS = 2  # OPERATOR/audit design: reproduce qpipe's frozen-SOMO 4-orbital construction where possible.
ACTIVE_VIRTUAL_ORBITALS = 2  # OPERATOR/audit design: two virtual orbitals paired with the two active docc orbitals.

VQE_MAXITER = 500       # ASSUMED: inherited from qpipe; sufficient for the 8-qubit test in archived results.
VQE_RANDOM_SEED = 1729  # ASSUMED: fixed only for reproducibility; no physical meaning.
SAMPLER_RANDOM_SEED = 1729  # ASSUMED: fixed only for reproducibility; no physical meaning.
SHOTS_PER_GROUP = 4096  # OPERATOR: shot count requested for this mission.
TRANSPILER_OPTIMIZATION_LEVEL = 2  # ASSUMED: inherited from qpipe's qBraid-ready local measurement workflow.
TRANSPILER_BASIS_GATES = ["rz", "sx", "x", "cx"]  # ASSUMED: inherited from qpipe's qBraid-ready gate set.

PYSCF_THREADS = 4  # DERIVED: machine has four physical cores; no cloud or GPU resources are used.
PYSCF_MAX_MEMORY_MB = 3500  # ASSUMED: leaves memory for the desktop and operating system on the 7 GB machine.
