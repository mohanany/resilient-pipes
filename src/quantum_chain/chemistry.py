"""PySCF electronic-structure machinery for the Fe2/H2/Fe2H audit chain.

The frozen-SOMO active-space algebra is adapted from the archived qpipe
prototype, with two important audit changes: spin and geometry are explicit
inputs rather than hard-coded facts, and every numerical setting is imported
from :mod:`quantum_chain.constants` with a provenance string.
"""
from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

import numpy as np
from pyscf import ao2mo, cc, dft, gto, lib, scf
from pyscf.scf import addons

from .constants import (
    ACTIVE_DOCC_ORBITALS,
    ACTIVE_VIRTUAL_ORBITALS,
    BASIS_SET,
    BCC_FE_LATTICE_CONSTANT_ANGSTROM,
    CC_MAX_CYCLES,
    DFT_GRID_LEVEL,
    DFT_XC,
    DYNAMIC_LEVEL_SHIFT_FACTOR,
    FALLBACK_DAMPING_FRACTION,
    FALLBACK_LEVEL_SHIFT_HARTREE,
    FE_FROZEN_CORE_ORBITALS_PER_ATOM,
    H2_BOND_LENGTH_ANGSTROM,
    PYSCF_MAX_MEMORY_MB,
    PYSCF_THREADS,
    SCF_CONV_TOL_GRAD,
    SCF_CONV_TOL_HARTREE,
    SCF_MAX_CYCLES,
)

lib.num_threads(PYSCF_THREADS)


@dataclass
class MeanFieldResult:
    """A mean-field object plus serializable provenance and diagnostics."""

    mean_field: Any
    method: str
    species: str
    spin_2s: int
    energy_hartree: float
    converged: bool
    walltime_seconds: float
    spin_square: float | None
    spin_square_expected: float
    diagnostics: dict[str, Any]

    def public_dict(self) -> dict[str, Any]:
        """Return the JSON-safe portion of the result."""
        return {
            "method": self.method,
            "species": self.species,
            "spin_2S": self.spin_2s,
            "multiplicity_2Splus1": self.spin_2s + 1,
            "energy_hartree": self.energy_hartree,
            "converged": self.converged,
            "walltime_seconds": self.walltime_seconds,
            "spin_square": self.spin_square,
            "spin_square_expected": self.spin_square_expected,
            "spin_contamination_delta": (
                None if self.spin_square is None else self.spin_square - self.spin_square_expected
            ),
            "diagnostics": self.diagnostics,
        }


def fe_fe_distance_angstrom() -> float:
    """Return the bcc nearest-neighbour distance derived from the sourced lattice constant."""
    # DERIVED: bcc nearest-neighbour distance is a*sqrt(3)/2 by body-centered-cubic geometry.
    return float(BCC_FE_LATTICE_CONSTANT_ANGSTROM.value * np.sqrt(3.0) / 2.0)


def build_molecule(species: str, spin_2s: int, h_height_angstrom: float | None = None,
                   basis: str = BASIS_SET) -> gto.Mole:
    """Build one of the three neutral cluster species.

    The Fe-Fe distance is fixed at the sourced bcc nearest-neighbour distance.
    The H atom in Fe2H sits above the Fe-Fe midpoint, representing a bridge-site
    proxy rather than a relaxed periodic defect geometry.
    """
    distance = fe_fe_distance_angstrom()
    if species == "Fe2H":
        if h_height_angstrom is None:
            raise ValueError("Fe2H requires an explicit hydrogen height; no default is allowed")
        atom_string = (
            f"Fe 0 0 0; Fe {distance:.10f} 0 0; "
            f"H {distance / 2.0:.10f} {h_height_angstrom:.10f} 0"
        )
    elif species == "Fe2":
        atom_string = f"Fe 0 0 0; Fe {distance:.10f} 0 0"
    elif species == "H2":
        atom_string = f"H 0 0 0; H 0 0 {H2_BOND_LENGTH_ANGSTROM.value:.10f}"
    else:
        raise ValueError(f"unknown species: {species}")

    molecule = gto.M(
        atom=atom_string,
        basis=basis,
        spin=int(spin_2s),
        charge=0,
        verbose=0,
        max_memory=PYSCF_MAX_MEMORY_MB,
    )
    return molecule


def expected_spin_square(spin_2s: int) -> float:
    """Exact <S^2> for a pure state with spin quantum number S=(2S)/2."""
    spin_quantum_number = spin_2s / 2.0
    return float(spin_quantum_number * (spin_quantum_number + 1.0))


def molecular_constants() -> dict[str, Any]:
    """Return geometry and source metadata needed in every artifact."""
    return {
        "basis_set": BASIS_SET,
        "dft_xc": DFT_XC,
        "fe_lattice_constant_angstrom": BCC_FE_LATTICE_CONSTANT_ANGSTROM.value,
        "fe_lattice_constant_provenance": BCC_FE_LATTICE_CONSTANT_ANGSTROM.provenance,
        "fe_fe_distance_angstrom": fe_fe_distance_angstrom(),
        "fe_fe_distance_derivation": "DERIVED: a*sqrt(3)/2 for nearest neighbours in a bcc lattice",
        "h2_bond_length_angstrom": H2_BOND_LENGTH_ANGSTROM.value,
        "h2_bond_length_provenance": H2_BOND_LENGTH_ANGSTROM.provenance,
        "pyscf_threads": PYSCF_THREADS,
        "pyscf_max_memory_mb": PYSCF_MAX_MEMORY_MB,
        "scf_conv_tol_hartree": SCF_CONV_TOL_HARTREE.value,
        "scf_conv_tol_hartree_provenance": SCF_CONV_TOL_HARTREE.provenance,
        "scf_conv_tol_grad": SCF_CONV_TOL_GRAD.value,
        "scf_conv_tol_grad_provenance": SCF_CONV_TOL_GRAD.provenance,
        "dft_grid_level": DFT_GRID_LEVEL,
    }


def _configure_mean_field(mean_field, use_dynamic_level_shift: bool = True):
    """Apply common incore SCF settings.

    Incore integral evaluation is deliberate: for this 67-orbital problem the
    two-electron integrals fit comfortably in memory and avoiding repeated
    direct integral evaluation is necessary on the four-core machine.
    """
    mean_field.max_cycle = SCF_MAX_CYCLES
    mean_field.conv_tol = SCF_CONV_TOL_HARTREE.value
    mean_field.conv_tol_grad = SCF_CONV_TOL_GRAD.value
    mean_field.direct_scf = False
    mean_field.init_guess = "atom"
    mean_field.max_memory = PYSCF_MAX_MEMORY_MB
    if use_dynamic_level_shift:
        mean_field = addons.dynamic_level_shift_(
            mean_field, factor=DYNAMIC_LEVEL_SHIFT_FACTOR
        )
    return mean_field


def _scf_diagnostics(mean_field) -> dict[str, Any]:
    """Extract JSON-safe SCF diagnostics without assuming a uniform PySCF API."""
    summary = getattr(mean_field, "scf_summary", {}) or {}
    diagnostic = {
        "direct_scf": bool(getattr(mean_field, "direct_scf", False)),
        "init_guess": str(getattr(mean_field, "init_guess", "unknown")),
        "max_cycle": int(getattr(mean_field, "max_cycle", SCF_MAX_CYCLES)),
        "conv_tol": float(getattr(mean_field, "conv_tol", SCF_CONV_TOL_HARTREE.value)),
        "conv_tol_grad": float(getattr(mean_field, "conv_tol_grad", SCF_CONV_TOL_GRAD.value)),
    }
    for key in ("e1", "e2", "coul", "exc", "tot_elec_energy"):
        if key in summary:
            try:
                diagnostic[f"final_{key}"] = float(summary[key])
            except (TypeError, ValueError):
                pass
    return diagnostic


def _spin_square_or_none(mean_field) -> float | None:
    """Return <S^2> where the mean-field class supports it."""
    try:
        return float(mean_field.spin_square()[0])
    except (AttributeError, NotImplementedError, TypeError, ValueError):
        return None


def run_mean_field(molecule: gto.Mole, method: str, species: str,
                   initial_density=None) -> MeanFieldResult:
    """Run one mean-field calculation with explicit method and provenance.

    Supported methods are ``UKS-PBE``, ``UHF``, ``ROHF``, and ``RHF``. The
    fallback pass uses fixed damping/level shifting only if the dynamic-shift
    pass does not converge; both attempts are represented in the diagnostics.
    """
    start_time = time.perf_counter()
    method_key = method.upper()
    if method_key == "UKS-PBE":
        mean_field = dft.UKS(molecule)
        mean_field.xc = DFT_XC
        mean_field.grids.level = DFT_GRID_LEVEL
    elif method_key == "UHF":
        mean_field = scf.UHF(molecule)
    elif method_key == "ROHF":
        mean_field = scf.ROHF(molecule)
    elif method_key == "RHF":
        mean_field = scf.RHF(molecule)
    else:
        raise ValueError(f"unsupported mean-field method: {method}")

    mean_field = _configure_mean_field(mean_field)
    attempts: list[dict[str, Any]] = []
    try:
        mean_field.kernel(initial_density)
        attempts.append({
            "strategy": "incore atomic guess with dynamic level shift",
            "converged": bool(mean_field.converged),
            "energy_hartree": float(mean_field.e_tot),
        })
    except Exception as exc:  # preserve negative evidence, then try the fallback
        attempts.append({
            "strategy": "incore atomic guess with dynamic level shift",
            "converged": False,
            "exception": f"{type(exc).__name__}: {exc}",
        })

    if not getattr(mean_field, "converged", False):
        fallback_density = None
        try:
            fallback_density = mean_field.make_rdm1()
        except Exception:
            fallback_density = initial_density

        if method_key == "UKS-PBE":
            fallback = dft.UKS(molecule)
            fallback.xc = DFT_XC
            fallback.grids.level = DFT_GRID_LEVEL
        elif method_key == "UHF":
            fallback = scf.UHF(molecule)
        elif method_key == "ROHF":
            fallback = scf.ROHF(molecule)
        else:
            fallback = scf.RHF(molecule)
        fallback = _configure_mean_field(fallback, use_dynamic_level_shift=False)
        fallback.level_shift = FALLBACK_LEVEL_SHIFT_HARTREE
        fallback.damp = FALLBACK_DAMPING_FRACTION
        try:
            fallback.kernel(fallback_density)
            attempts.append({
                "strategy": "incore fixed level shift plus damping fallback",
                "converged": bool(fallback.converged),
                "energy_hartree": float(fallback.e_tot),
            })
            if fallback.converged or not getattr(mean_field, "converged", False):
                mean_field = fallback
        except Exception as exc:
            attempts.append({
                "strategy": "incore fixed level shift plus damping fallback",
                "converged": False,
                "exception": f"{type(exc).__name__}: {exc}",
            })

    walltime = time.perf_counter() - start_time
    spin_square = _spin_square_or_none(mean_field)
    diagnostics = _scf_diagnostics(mean_field)
    diagnostics["attempts"] = attempts
    diagnostics["final_homo_lumo_note"] = (
        "SCF convergence is a numerical stationary-point criterion; no global minimum theorem is claimed"
    )
    return MeanFieldResult(
        mean_field=mean_field,
        method=method_key,
        species=species,
        spin_2s=int(molecule.spin),
        energy_hartree=float(mean_field.e_tot),
        converged=bool(mean_field.converged),
        walltime_seconds=float(walltime),
        spin_square=spin_square,
        spin_square_expected=expected_spin_square(int(molecule.spin)),
        diagnostics=diagnostics,
    )


def stability_diagnostic(mean_field) -> dict[str, Any]:
    """Run one PySCF stability analysis without following the instability."""
    start_time = time.perf_counter()
    try:
        stability_result = mean_field.stability(return_status=True)
        # PySCF returns (internal_orbitals, external_orbitals, internal_stable, external_stable)
        # when return_status=True for UHF/UKS-like objects.
        if len(stability_result) >= 4:
            internal_stable = bool(stability_result[-2])
            external_stable = bool(stability_result[-1])
        else:
            internal_stable = None
            external_stable = None
        return {
            "status": "completed",
            "internal_stable": internal_stable,
            "external_stable": external_stable,
            "walltime_seconds": time.perf_counter() - start_time,
        }
    except Exception as exc:
        return {
            "status": "failed",
            "exception": f"{type(exc).__name__}: {exc}",
            "walltime_seconds": time.perf_counter() - start_time,
        }


def reorder_rohf_orbitals(mean_field) -> None:
    """Sort ROHF orbitals as doubly occupied, singly occupied, then virtual.

    The sort is required because PySCF otherwise energy-orders SOMOs and
    virtuals together, which would make index-based active-space selection
    depend on accidental orbital-energy ordering. This logic is inherited from
    qpipe and retained because it is a construction rule, not a physical claim.
    """
    order = np.lexsort((mean_field.mo_energy, -mean_field.mo_occ))
    mean_field.mo_coeff = mean_field.mo_coeff[:, order]
    mean_field.mo_occ = mean_field.mo_occ[order]
    mean_field.mo_energy = mean_field.mo_energy[order]


def orbital_partition(mean_field) -> dict[str, int]:
    """Count doubly occupied and singly occupied spatial orbitals."""
    alpha_electrons, beta_electrons = mean_field.mol.nelec
    return {
        "ndocc": int(beta_electrons),
        "nsomo": int(alpha_electrons - beta_electrons),
        "nmo": int(mean_field.mo_coeff.shape[1]),
    }


def active_space_sizes(mean_field) -> tuple[int, int]:
    """Apply the audit's species-independent active-space construction rule.

    Up to two doubly occupied orbitals are activated, and the same number of
    virtual orbitals is activated. H2 has only one doubly occupied orbital, so
    its active space is 1+1 rather than 2+2; this is an explicit consequence of
    electron count, not a hidden numeric choice.
    """
    partition = orbital_partition(mean_field)
    available_virtual = partition["nmo"] - partition["ndocc"] - partition["nsomo"]
    active_docc = min(ACTIVE_DOCC_ORBITALS, partition["ndocc"])
    active_virtual = min(ACTIVE_VIRTUAL_ORBITALS, active_docc, available_virtual)
    return int(active_docc), int(active_virtual)


def frozen_somo_active_space(mean_field, active_docc: int, active_virtual: int) -> dict[str, Any]:
    """Build the spin-dependent frozen-SOMO effective active-space Hamiltonian.

    Active orbitals are the highest ``active_docc`` doubly occupied orbitals
    and the lowest ``active_virtual`` virtual orbitals after reordering. The
    singly occupied orbitals are frozen as an alpha-only open-shell core. This
    is deliberately the audited qpipe construction: it is useful as a small
    quantum-mapping test, but it does **not** correlate the open-shell 3d
    manifold and therefore must not be interpreted as a multireference Fe 3d
    active space.
    """
    molecule = mean_field.mol
    coefficients = mean_field.mo_coeff
    partition = orbital_partition(mean_field)
    number_docc = partition["ndocc"]
    number_somo = partition["nsomo"]
    if active_docc > number_docc:
        raise ValueError("active docc count exceeds available doubly occupied orbitals")
    virtual_start = number_docc + number_somo
    if active_virtual > partition["nmo"] - virtual_start:
        raise ValueError("active virtual count exceeds available virtual orbitals")

    core_indices = list(range(0, number_docc - active_docc))
    active_indices = (
        list(range(number_docc - active_docc, number_docc))
        + list(range(virtual_start, virtual_start + active_virtual))
    )
    somo_indices = list(range(number_docc, number_docc + number_somo))

    hcore = mean_field.get_hcore()
    core_density = 2.0 * coefficients[:, core_indices] @ coefficients[:, core_indices].T
    somo_density = coefficients[:, somo_indices] @ coefficients[:, somo_indices].T
    core_coulomb, core_exchange = mean_field.get_jk(molecule, core_density)
    somo_coulomb, somo_exchange = mean_field.get_jk(molecule, somo_density)

    # Exact restricted open-shell mean-field decomposition: closed-shell core
    # contributes J-K/2; alpha electrons also feel SOMO exchange while beta do not.
    closed_shell_potential = core_coulomb - 0.5 * core_exchange
    alpha_one_body = hcore + closed_shell_potential + somo_coulomb - somo_exchange
    beta_one_body = hcore + closed_shell_potential + somo_coulomb

    inactive_core_energy = (
        molecule.energy_nuc()
        + np.einsum("ij,ji", core_density, hcore + 0.5 * closed_shell_potential)
        + np.einsum(
            "ij,ji",
            somo_density,
            hcore + closed_shell_potential + 0.5 * (somo_coulomb - somo_exchange),
        )
    )

    active_coefficients = coefficients[:, active_indices]
    alpha_integrals = active_coefficients.T @ alpha_one_body @ active_coefficients
    beta_integrals = active_coefficients.T @ beta_one_body @ active_coefficients
    two_electron = ao2mo.restore(
        1, ao2mo.kernel(molecule, active_coefficients), len(active_indices)
    )
    return {
        "h1a": alpha_integrals,
        "h1b": beta_integrals,
        "eri": two_electron,
        "ecore": float(inactive_core_energy),
        "nelec": (int(active_docc), int(active_docc)),
        "norb": int(len(active_indices)),
        "active_indices": [int(index) for index in active_indices],
        "core_indices": [int(index) for index in core_indices],
        "somo_indices": [int(index) for index in somo_indices],
        "construction": (
            "highest doubly occupied plus lowest virtual orbitals; all SOMOs frozen "
            "as an alpha open-shell core (qpipe-compatible, multireference-incomplete)"
        ),
    }


def frozen_core_count(molecule: gto.Mole) -> int:
    """Return the number of frozen spatial core orbitals for UCCSD(T)."""
    # ASSUMED: freeze Fe 1s2s2p3s3p (9 spatial orbitals per Fe), inherited from qpipe.
    return int(
        FE_FROZEN_CORE_ORBITALS_PER_ATOM
        * sum(1 for atom_index in range(molecule.natm)
              if molecule.atom_symbol(atom_index) == "Fe")
    )


def run_uccsd_t(mean_field) -> dict[str, Any]:
    """Run UCCSD(T) on a UHF mean-field object and return serializable results."""
    start_time = time.perf_counter()
    frozen = frozen_core_count(mean_field.mol)
    try:
        if frozen:
            coupled_cluster = cc.UCCSD(mean_field, frozen=frozen)
        else:
            coupled_cluster = cc.UCCSD(mean_field)
        coupled_cluster.run(max_cycle=CC_MAX_CYCLES)
        triples_correction = float(coupled_cluster.ccsd_t())
        return {
            "status": "completed",
            "energy_hartree": float(coupled_cluster.e_tot + triples_correction),
            "ccsd_energy_hartree": float(coupled_cluster.e_tot),
            "perturbative_triples_hartree": triples_correction,
            "frozen_spatial_orbitals": int(frozen),
            "converged": bool(getattr(coupled_cluster, "converged", True)),
            "walltime_seconds": time.perf_counter() - start_time,
        }
    except Exception as exc:
        return {
            "status": "failed",
            "exception": f"{type(exc).__name__}: {exc}",
            "frozen_spatial_orbitals": int(frozen),
            "walltime_seconds": time.perf_counter() - start_time,
        }
