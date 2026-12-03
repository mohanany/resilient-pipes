"""End-to-end reproducible workflow for the Fe2H quantum-chain audit.

Run from the mission root with::

    PYTHONPATH=src /home/mdeb/Downloads/pipeleakchallenge/.venv/bin/python \
        -m quantum_chain.workflow --output-dir artifacts/quantum_chain

The workflow writes checkpointed JSON after every expensive calculation. A
killed or timed-out run can therefore be restarted with the same command
without discarding completed scan points.
"""
from __future__ import annotations

import argparse
import gc
import json
import os
import platform
import resource
import sys
import time
import tracemalloc
from pathlib import Path
from typing import Any

import numpy as np
from qiskit import qpy
from qiskit.quantum_info import Statevector
from qiskit_nature.second_q.circuit.library import HartreeFock
from qiskit_nature.second_q.mappers import JordanWignerMapper

from .chemistry import (
    active_space_sizes,
    build_molecule,
    frozen_core_count,
    frozen_somo_active_space,
    molecular_constants,
    reorder_rohf_orbitals,
    run_mean_field,
    run_uccsd_t,
    stability_diagnostic,
)
from .constants import (
    FE2H_SPIN_2S_SCAN,
    FE2_SPIN_2S_SCAN,
    HARTREE_TO_EV,
    H_HEIGHT_SCAN_ANGSTROM,
    SHOTS_PER_GROUP,
)
from .quantum import (
    exact_sector_energy,
    qubit_hamiltonian,
    run_grouped_sampler,
    run_statevector_uccsd_vqe,
)

WORKFLOW_VERSION = "1.0.0-audit"
REFERENCE_HEIGHT_INDEX = 1  # DERIVED: index of the midpoint in the three-point operator-requested scan.


def json_safe(value: Any) -> Any:
    """Convert common NumPy and dataclass-adjacent values to JSON-safe data."""
    if isinstance(value, dict):
        return {str(key): json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(item) for item in value]
    if isinstance(value, np.ndarray):
        return json_safe(value.tolist())
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    if isinstance(value, (np.bool_,)):
        return bool(value)
    return value


def atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    """Write JSON atomically so an interrupted run cannot leave a truncated artifact."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    temporary_path.write_text(json.dumps(json_safe(payload), indent=2, sort_keys=True))
    temporary_path.replace(path)


def read_json_if_exists(path: Path) -> dict[str, Any] | None:
    """Read a checkpoint artifact if it exists."""
    if not path.exists():
        return None
    return json.loads(path.read_text())


def memory_snapshot() -> dict[str, Any]:
    """Return process memory diagnostics using Linux getrusage semantics."""
    usage = resource.getrusage(resource.RUSAGE_SELF)
    tracemalloc_current, tracemalloc_peak = tracemalloc.get_traced_memory()
    return {
        # Linux getrusage reports ru_maxrss in KiB; this is an operating-system interface unit.
        "ru_maxrss_kib_linux": int(usage.ru_maxrss),
        "tracemalloc_current_bytes": int(tracemalloc_current),
        "tracemalloc_peak_bytes": int(tracemalloc_peak),
    }


def environment_metadata() -> dict[str, Any]:
    """Capture versions and platform details needed for reproduction."""
    versions: dict[str, str] = {}
    for package_name in ("pyscf", "qiskit", "qiskit_nature", "numpy", "scipy"):
        try:
            module = __import__(package_name)
            versions[package_name] = str(getattr(module, "__version__", "unknown"))
        except Exception as exc:
            versions[package_name] = f"unavailable: {type(exc).__name__}"
    return {
        "captured_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "python_version": sys.version,
        "python_executable": sys.executable,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "cpu_count_os": os.cpu_count(),
        "package_versions": versions,
        "workflow_version": WORKFLOW_VERSION,
        "command": " ".join(sys.argv),
        "memory_at_capture": memory_snapshot(),
    }


def scan_key(species: str, spin_2s: int, height: float) -> str:
    """Stable key for scan checkpoint entries."""
    return f"{species}|spin2S={spin_2s}|h={height:.6f}"


def mean_field_checkpoint_name(method: str, species: str, spin_2s: int, height: float | None) -> str:
    """Filesystem-safe checkpoint name for a mean-field object."""
    height_part = "none" if height is None else f"{height:.6f}"
    return f"meanfield_{method}_{species}_spin{spin_2s}_h{height_part}.npz".replace("+", "p")


def save_mean_field_checkpoint(path: Path, result) -> None:
    """Save converged mean-field orbitals for restartable post-HF calculations."""
    mean_field = result.mean_field
    arrays: dict[str, Any] = {}
    if isinstance(mean_field.mo_coeff, tuple):
        arrays["mo_coeff_alpha"] = mean_field.mo_coeff[0]
        arrays["mo_coeff_beta"] = mean_field.mo_coeff[1]
        arrays["mo_energy_alpha"] = mean_field.mo_energy[0]
        arrays["mo_energy_beta"] = mean_field.mo_energy[1]
        arrays["mo_occ_alpha"] = mean_field.mo_occ[0]
        arrays["mo_occ_beta"] = mean_field.mo_occ[1]
        unrestricted = True
    else:
        arrays["mo_coeff"] = mean_field.mo_coeff
        arrays["mo_energy"] = mean_field.mo_energy
        arrays["mo_occ"] = mean_field.mo_occ
        unrestricted = False
    arrays["metadata_json"] = np.array(json.dumps({
        "method": result.method,
        "species": result.species,
        "spin_2s": result.spin_2s,
        "energy_hartree": result.energy_hartree,
        "converged": result.converged,
        "unrestricted": unrestricted,
    }))
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, **arrays)


def load_mean_field_checkpoint(path: Path, molecule, method: str):
    """Reload a mean-field object saved by :func:`save_mean_field_checkpoint`.

    This is used only for post-SCF restarts. Energies in artifacts are always
    those produced by the original SCF run, not recomputed from the checkpoint.
    """
    if not path.exists():
        return None
    from pyscf import scf, dft

    data = np.load(path, allow_pickle=False)
    metadata = json.loads(str(data["metadata_json"]))
    if metadata["method"] == "UKS-PBE":
        mean_field = dft.UKS(molecule)
    elif metadata["method"] == "UHF":
        mean_field = scf.UHF(molecule)
    elif metadata["method"] == "ROHF":
        mean_field = scf.ROHF(molecule)
    else:
        mean_field = scf.RHF(molecule)
    if metadata["unrestricted"]:
        mean_field.mo_coeff = (data["mo_coeff_alpha"], data["mo_coeff_beta"])
        mean_field.mo_energy = (data["mo_energy_alpha"], data["mo_energy_beta"])
        mean_field.mo_occ = (data["mo_occ_alpha"], data["mo_occ_beta"])
    else:
        mean_field.mo_coeff = data["mo_coeff"]
        mean_field.mo_energy = data["mo_energy"]
        mean_field.mo_occ = data["mo_occ"]
    mean_field.e_tot = float(metadata["energy_hartree"])
    mean_field.converged = bool(metadata["converged"])
    return mean_field


def find_entry(entries: list[dict[str, Any]], species: str, spin_2s: int, height: float) -> dict[str, Any] | None:
    """Find one checkpointed scan entry."""
    key = scan_key(species, spin_2s, height)
    for entry in entries:
        if entry.get("scan_key") == key:
            return entry
    return None


def choose_ground_entry(entries: list[dict[str, Any]], species: str) -> dict[str, Any]:
    """Choose the lowest-energy converged entry for one species."""
    species_entries = [entry for entry in entries if entry["species"] == species]
    converged_entries = [entry for entry in species_entries if entry.get("converged")]
    selection_pool = converged_entries or species_entries
    if not selection_pool:
        raise RuntimeError(f"no spin-scan entries available for {species}")
    selected = min(selection_pool, key=lambda entry: entry["energy_hartree"])
    selected = dict(selected)
    selected["selection_rule"] = (
        "lowest energy among converged scanned stationary points"
        if converged_entries else
        "lowest energy among all scanned points because no point reported converged=True"
    )
    return selected


def run_spin_scan(output_dir: Path, h_height: float, artifact_name: str = "spin_scan.json") -> dict[str, Any]:
    """Run or resume the UKS/PBE spin scan at one Fe2H hydrogen height."""
    artifact_path = output_dir / artifact_name
    artifact = read_json_if_exists(artifact_path) or {
        "artifact": artifact_name,
        "workflow_version": WORKFLOW_VERSION,
        "scan_type": "UKS/PBE single points at fixed geometry",
        "h_height_angstrom": h_height,
        "molecular_constants": molecular_constants(),
        "entries": [],
        "caveats": [
            "Ground spin means the lowest-energy converged stationary UKS solution among the scanned multiplicities; it is not proof of a global minimum over all SCF solutions.",
            "Spin-scan points are not geometry-relaxed and are not followed through SCF instability surfaces unless explicitly stated.",
        ],
    }
    entries = artifact.setdefault("entries", [])
    scan_plan = (
        ("Fe2H", list(FE2H_SPIN_2S_SCAN)),
        ("Fe2", list(FE2_SPIN_2S_SCAN)),
    )
    start_time = time.perf_counter()
    for species, spin_values in scan_plan:
        for spin_2s in spin_values:
            key = scan_key(species, spin_2s, h_height)
            if any(entry.get("scan_key") == key for entry in entries):
                continue
            molecule = build_molecule(species, spin_2s, h_height_angstrom=h_height)
            result = run_mean_field(molecule, "UKS-PBE", species)
            entry = result.public_dict()
            entry.update({
                "scan_key": key,
                "h_height_angstrom": h_height,
                "electronic_structure_method": "UKS/PBE/def2-SVP, conventional incore two-electron integrals",
                "stability": {"status": "not_run_during_scan"},
            })
            entries.append(entry)
            artifact["updated_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            artifact["memory_after_latest_point"] = memory_snapshot()
            atomic_write_json(artifact_path, artifact)
            del result, molecule
            gc.collect()

    ground_states = {}
    for species, _ in scan_plan:
        ground_states[species] = choose_ground_entry(entries, species)
    artifact["ground_states"] = ground_states
    artifact["walltime_seconds_this_invocation"] = time.perf_counter() - start_time
    artifact["memory_at_completion"] = memory_snapshot()
    atomic_write_json(artifact_path, artifact)
    return artifact


def run_geometry_scan(output_dir: Path, spin_scan: dict[str, Any]) -> dict[str, Any]:
    """Run or resume the coarse Fe2H H-height scan at the reference-height ground spin."""
    artifact_path = output_dir / "geometry_scan.json"
    reference_height = H_HEIGHT_SCAN_ANGSTROM[REFERENCE_HEIGHT_INDEX].value
    ground_spin = int(spin_scan["ground_states"]["Fe2H"]["spin_2S"])
    artifact = read_json_if_exists(artifact_path) or {
        "artifact": "geometry_scan.json",
        "workflow_version": WORKFLOW_VERSION,
        "scan_type": "coarse three-point single-point scan, not a geometry relaxation",
        "reference_height_angstrom": reference_height,
        "spin_2s_fixed_from_reference_spin_scan": ground_spin,
        "molecular_constants": molecular_constants(),
        "entries": [],
        "caveats": [
            "Fe-Fe distance is fixed at the bcc nearest-neighbour distance; only the H height above the bridge midpoint is varied.",
            "A boundary minimum means only that the boundary is lowest within the coarse grid, not that the true minimum is at the boundary.",
        ],
    }
    entries = artifact.setdefault("entries", [])
    start_time = time.perf_counter()
    for height_value in H_HEIGHT_SCAN_ANGSTROM:
        height = float(height_value.value)
        key = scan_key("Fe2H", ground_spin, height)
        if any(entry.get("scan_key") == key for entry in entries):
            continue
        reused_entry = find_entry(spin_scan["entries"], "Fe2H", ground_spin, height)
        if reused_entry is not None:
            entry = dict(reused_entry)
            entry["reuse_note"] = "reused from spin_scan.json because it is exactly the same method, geometry, and spin"
        else:
            molecule = build_molecule("Fe2H", ground_spin, h_height_angstrom=height)
            result = run_mean_field(molecule, "UKS-PBE", "Fe2H")
            entry = result.public_dict()
            entry.update({
                "scan_key": key,
                "h_height_angstrom": height,
                "electronic_structure_method": "UKS/PBE/def2-SVP, conventional incore two-electron integrals",
            })
            del result, molecule
            gc.collect()
        entry["height_provenance"] = height_value.provenance
        entries.append(entry)
        artifact["updated_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        artifact["memory_after_latest_point"] = memory_snapshot()
        atomic_write_json(artifact_path, artifact)

    converged_entries = [entry for entry in entries if entry.get("converged")]
    selection_pool = converged_entries or entries
    selected = min(selection_pool, key=lambda entry: entry["energy_hartree"])
    heights = sorted(float(entry["h_height_angstrom"]) for entry in entries)
    artifact["selected"] = dict(selected)
    artifact["selected"]["selection_rule"] = (
        "lowest energy among converged scan points" if converged_entries else
        "lowest energy among all scan points because none reported converged=True"
    )
    artifact["selected_height_is_grid_boundary"] = bool(
        float(selected["h_height_angstrom"]) in (heights[0], heights[-1])
    )
    artifact["walltime_seconds_this_invocation"] = time.perf_counter() - start_time
    artifact["memory_at_completion"] = memory_snapshot()
    atomic_write_json(artifact_path, artifact)
    return artifact


def spin_density_from_rohf(mean_field) -> tuple[np.ndarray, np.ndarray]:
    """Construct alpha/beta density guesses from reordered ROHF orbitals.

    DERIVED from the ROHF occupation pattern: doubly occupied orbitals contribute
    one alpha and one beta electron; each SOMO contributes one alpha electron.
    """
    coefficients = mean_field.mo_coeff
    alpha_electrons, beta_electrons = mean_field.mol.nelec
    doubly_occupied = coefficients[:, :beta_electrons]
    singly_occupied = coefficients[:, beta_electrons:alpha_electrons]
    alpha_density = (
        doubly_occupied @ doubly_occupied.T
        + singly_occupied @ singly_occupied.T
    )
    beta_density = doubly_occupied @ doubly_occupied.T
    return alpha_density, beta_density


def active_space_exact_record(mean_field, species: str) -> dict[str, Any]:
    """Build and exactly diagonalise the frozen-SOMO active space."""
    active_docc, active_virtual = active_space_sizes(mean_field)
    active_space = frozen_somo_active_space(mean_field, active_docc, active_virtual)
    operator = qubit_hamiltonian(active_space)
    exact_operator_energy = exact_sector_energy(
        operator, active_space["norb"], active_space["nelec"]
    )
    mapper = JordanWignerMapper()
    hf_state = Statevector(HartreeFock(
        active_space["norb"], active_space["nelec"], mapper
    ))
    hf_operator_energy = float(hf_state.expectation_value(operator).real)
    hf_closure_error = float(
        (hf_operator_energy + active_space["ecore"]) - mean_field.e_tot
    )
    return {
        "species": species,
        "active_docc": active_docc,
        "active_virtual": active_virtual,
        "number_orbitals": int(active_space["norb"]),
        "number_qubits": int(operator.num_qubits),
        "number_pauli_terms": int(len(operator)),
        "nelec_alpha_beta": [int(active_space["nelec"][0]), int(active_space["nelec"][1])],
        "ecore_hartree": float(active_space["ecore"]),
        "operator_ground_energy_hartree": float(exact_operator_energy),
        "total_active_energy_hartree": float(exact_operator_energy + active_space["ecore"]),
        "operator_hf_energy_hartree": hf_operator_energy,
        "total_hf_energy_hartree": float(hf_operator_energy + active_space["ecore"]),
        "reference_mean_field_energy_hartree": float(mean_field.e_tot),
        "hf_closure_error_hartree": hf_closure_error,
        "active_correlation_energy_hartree": float(exact_operator_energy - hf_operator_energy),
        "active_indices": active_space["active_indices"],
        "number_core_orbitals": len(active_space["core_indices"]),
        "number_frozen_somos": len(active_space["somo_indices"]),
        "construction": active_space["construction"],
        "interpretation": "exact FCI/CASCI-equivalent energy of the frozen-core effective Hamiltonian, not a PySCF mcscf.CASCI object because alpha/beta one-body integrals differ",
        "_active_space": active_space,
        "_operator": operator,
    }


def strip_private_keys(record: dict[str, Any]) -> dict[str, Any]:
    """Remove in-memory objects before JSON serialization."""
    return {key: value for key, value in record.items() if not key.startswith("_")}


def reaction_energy_ev(species_energies: dict[str, float]) -> dict[str, float]:
    """Apply the operator-specified signed reaction-energy convention."""
    reaction_hartree = (
        species_energies["Fe2H"]
        - species_energies["Fe2"]
        - 0.5 * species_energies["H2"]
    )
    return {
        "signed_reaction_energy_hartree": float(reaction_hartree),
        "signed_reaction_energy_ev": float(reaction_hartree * HARTREE_TO_EV.value),
        "positive_binding_affinity_ev": float(-reaction_hartree * HARTREE_TO_EV.value),
        "convention": "E_bind(operator sign) = E(Fe2H) - E(Fe2) - 0.5*E(H2); negative means bound",
    }


def run_binding_methods(output_dir: Path, spin_scan: dict[str, Any],
                        geometry_scan: dict[str, Any], skip_uccsdt: bool = False) -> dict[str, Any]:
    """Run consistent multi-method binding-energy calculations."""
    artifact_path = output_dir / "binding_methods.json"
    selected_height = float(geometry_scan["selected"]["h_height_angstrom"])
    fe2h_spin = int(spin_scan["ground_states"]["Fe2H"]["spin_2S"])
    fe2_spin = int(spin_scan["ground_states"]["Fe2"]["spin_2S"])
    spin_assignments = {"Fe2H": fe2h_spin, "Fe2": fe2_spin, "H2": 0}
    artifact = read_json_if_exists(artifact_path) or {
        "artifact": "binding_methods.json",
        "workflow_version": WORKFLOW_VERSION,
        "selected_h_height_angstrom": selected_height,
        "spin_assignments_2S": spin_assignments,
        "molecular_constants": molecular_constants(),
        "species_results": {},
        "derived_binding": {},
        "caveats": [
            "Frozen-SOMO active-space binding is a ROHF-plus-active-correction estimate, not a full-molecule CASCI calculation.",
            "UCCSD(T) values are single-reference coupled cluster values on spin-contaminated UHF references where applicable; they are not gold-standard multireference references.",
        ],
    }
    species_results = artifact.setdefault("species_results", {})
    derived_binding = artifact.setdefault("derived_binding", {})
    start_time = time.perf_counter()

    def save_checkpoint() -> None:
        artifact["updated_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        artifact["memory_snapshot"] = memory_snapshot()
        atomic_write_json(artifact_path, artifact)

    # PBE energies are already scan artifacts for Fe species; H2 is cheap and run here.
    pbe_energies: dict[str, float] = {}
    fe2h_pbe = dict(geometry_scan["selected"])
    fe2_pbe = dict(spin_scan["ground_states"]["Fe2"])
    pbe_energies["Fe2H"] = float(fe2h_pbe["energy_hartree"])
    pbe_energies["Fe2"] = float(fe2_pbe["energy_hartree"])

    species_results.setdefault("Fe2H", {})["PBE"] = fe2h_pbe
    species_results.setdefault("Fe2", {})["PBE"] = fe2_pbe
    if "PBE" not in species_results.setdefault("H2", {}):
        h2_molecule = build_molecule("H2", 0)
        h2_pbe = run_mean_field(h2_molecule, "UKS-PBE", "H2")
        species_results["H2"]["PBE"] = h2_pbe.public_dict()
        del h2_pbe, h2_molecule
        gc.collect()
        save_checkpoint()
    pbe_energies["H2"] = float(species_results["H2"]["PBE"]["energy_hartree"])
    derived_binding["PBE"] = reaction_energy_ev(pbe_energies)
    derived_binding["PBE"]["method_note"] = "UKS/PBE/def2-SVP energies at scan-identified spin states"
    save_checkpoint()

    restricted_results = {}
    unrestricted_results = {}
    active_records = {}

    # ROHF/RHF references both enter the HF binding row and the frozen-SOMO active spaces.
    for species in ("Fe2H", "Fe2", "H2"):
        spin_2s = spin_assignments[species]
        height = selected_height if species == "Fe2H" else None
        molecule = build_molecule(species, spin_2s, h_height_angstrom=height)
        restricted_method = "RHF" if species == "H2" else "ROHF"
        if "restricted_reference" not in species_results.setdefault(species, {}):
            restricted_result = run_mean_field(molecule, restricted_method, species)
            if restricted_method == "ROHF":
                reorder_rohf_orbitals(restricted_result.mean_field)
            species_results[species]["restricted_reference"] = restricted_result.public_dict()
            restricted_result.public_dict()  # force validation that public serialization works
            checkpoint_name = mean_field_checkpoint_name(
                restricted_method, species, spin_2s, height
            )
            save_mean_field_checkpoint(output_dir / "meanfield_cache" / checkpoint_name, restricted_result)
            restricted_results[species] = restricted_result
            save_checkpoint()
        else:
            # Recomputing a mean field is cheaper than implementing a fully general
            # artifact-only restart for every possible interrupted stage. Checkpoints
            # are primarily for post-HF restarts within the same invocation.
            restricted_result = run_mean_field(molecule, restricted_method, species)
            if restricted_method == "ROHF":
                reorder_rohf_orbitals(restricted_result.mean_field)
            restricted_results[species] = restricted_result

        if "UHF" not in species_results[species]:
            if species == "H2":
                initial_density = None
            else:
                initial_density = spin_density_from_rohf(restricted_results[species].mean_field)
            unrestricted_result = run_mean_field(
                molecule, "UHF", species, initial_density=initial_density
            )
            species_results[species]["UHF"] = unrestricted_result.public_dict()
            checkpoint_name = mean_field_checkpoint_name("UHF", species, spin_2s, height)
            save_mean_field_checkpoint(output_dir / "meanfield_cache" / checkpoint_name, unrestricted_result)
            unrestricted_results[species] = unrestricted_result
            save_checkpoint()
        else:
            unrestricted_result = run_mean_field(
                molecule, "UHF", species,
                initial_density=None if species == "H2" else spin_density_from_rohf(restricted_results[species].mean_field)
            )
            unrestricted_results[species] = unrestricted_result

        if "active_space" not in species_results[species]:
            active_record = active_space_exact_record(restricted_results[species].mean_field, species)
            active_records[species] = active_record
            species_results[species]["active_space"] = strip_private_keys(active_record)
            save_checkpoint()
        else:
            active_record = active_space_exact_record(restricted_results[species].mean_field, species)
            active_records[species] = active_record

        del molecule
        gc.collect()

    uhf_energies = {
        species: float(species_results[species]["UHF"]["energy_hartree"])
        for species in ("Fe2H", "Fe2", "H2")
    }
    derived_binding["UHF"] = reaction_energy_ev(uhf_energies)
    derived_binding["UHF"]["method_note"] = "UHF/def2-SVP; RHF and UHF coincide for closed-shell H2 within numerical precision"

    restricted_energies = {
        species: float(species_results[species]["restricted_reference"]["energy_hartree"])
        for species in ("Fe2H", "Fe2", "H2")
    }
    derived_binding["ROHF/RHF"] = reaction_energy_ev(restricted_energies)
    derived_binding["ROHF/RHF"]["method_note"] = "ROHF/def2-SVP for open-shell Fe species and RHF/def2-SVP for H2"

    correlation_energies = {
        species: float(species_results[species]["active_space"]["active_correlation_energy_hartree"])
        for species in ("Fe2H", "Fe2", "H2")
    }
    rohf_reaction_hartree = derived_binding["ROHF/RHF"]["signed_reaction_energy_hartree"]
    active_reaction_hartree = (
        rohf_reaction_hartree
        + correlation_energies["Fe2H"]
        - correlation_energies["Fe2"]
        - 0.5 * correlation_energies["H2"]
    )
    derived_binding["frozen-SOMO CASCI-corrected"] = {
        "signed_reaction_energy_hartree": float(active_reaction_hartree),
        "signed_reaction_energy_ev": float(active_reaction_hartree * HARTREE_TO_EV.value),
        "positive_binding_affinity_ev": float(-active_reaction_hartree * HARTREE_TO_EV.value),
        "convention": "E_bind(operator sign) = E(Fe2H) - E(Fe2) - 0.5*E(H2); negative means bound",
        "method_note": "ROHF/RHF reaction energy plus differences in exact frozen-SOMO active-space correlation energies",
        "correlation_energies_hartree": correlation_energies,
    }

    if skip_uccsdt:
        for species in ("Fe2H", "Fe2", "H2"):
            species_results[species]["UCCSD(T)"] = {
                "status": "skipped_by_operator_time_budget_option",
                "frozen_spatial_orbitals": frozen_core_count(build_molecule(species, spin_assignments[species], h_height_angstrom=selected_height if species == "Fe2H" else None)),
            }
    else:
        uccsd_energies: dict[str, float] = {}
        for species in ("Fe2H", "Fe2", "H2"):
            if "UCCSD(T)" not in species_results[species]:
                uccsd_record = run_uccsd_t(unrestricted_results[species].mean_field)
                species_results[species]["UCCSD(T)"] = uccsd_record
                save_checkpoint()
            if species_results[species]["UCCSD(T)"].get("status") == "completed":
                uccsd_energies[species] = float(species_results[species]["UCCSD(T)"]["energy_hartree"])
        if len(uccsd_energies) == 3:
            derived_binding["UCCSD(T)"] = reaction_energy_ev(uccsd_energies)
            derived_binding["UCCSD(T)"]["method_note"] = "UCCSD(T)/def2-SVP on UHF references with Fe 1s2s2p3s3p frozen"
        else:
            derived_binding["UCCSD(T)"] = {
                "status": "unavailable",
                "completed_species": sorted(uccsd_energies),
                "reason": "at least one species failed or was skipped",
            }

    # Stability is diagnostic only. It is intentionally not used to mix solutions
    # from different stationary points into the consistent method table.
    for species in ("Fe2H", "Fe2"):
        if "stability_diagnostic" not in species_results[species]:
            species_results[species]["stability_diagnostic"] = stability_diagnostic(
                unrestricted_results[species].mean_field
            )
            save_checkpoint()

    artifact["spin_contamination"] = {
        species: {
            "UKS_PBE": {
                "spin_square": species_results[species]["PBE"].get("spin_square"),
                "spin_square_expected": species_results[species]["PBE"].get("spin_square_expected"),
                "delta": species_results[species]["PBE"].get("spin_contamination_delta"),
            },
            "UHF": {
                "spin_square": species_results[species]["UHF"].get("spin_square"),
                "spin_square_expected": species_results[species]["UHF"].get("spin_square_expected"),
                "delta": species_results[species]["UHF"].get("spin_contamination_delta"),
            },
        }
        for species in ("Fe2H", "Fe2")
    }
    artifact["walltime_seconds_this_invocation"] = time.perf_counter() - start_time
    artifact["memory_at_completion"] = memory_snapshot()
    save_checkpoint()
    return artifact, restricted_results, active_records


def run_vqe_verification(output_dir: Path, active_record: dict[str, Any]) -> dict[str, Any]:
    """Run exact-statevector VQE and finite-shot grouped measurement for Fe2H."""
    artifact_path = output_dir / "vqe_local_result.json"
    active_space = active_record["_active_space"]
    operator = active_record["_operator"]
    exact_operator_energy = exact_sector_energy(
        operator, active_space["norb"], active_space["nelec"]
    )
    vqe_result = run_statevector_uccsd_vqe(
        operator, active_space["norb"], active_space["nelec"]
    )
    exact_vqe_circuit_expectation = float(
        Statevector(vqe_result.circuit).expectation_value(operator).real
    )
    sampler_record = run_grouped_sampler(
        vqe_result.circuit, operator, shots_per_group=SHOTS_PER_GROUP
    )
    transpiled_circuit = sampler_record.pop("transpiled_circuit")

    qpy_path = output_dir / "vqe_ansatz_fixed.qpy"
    with qpy_path.open("wb") as circuit_file:
        qpy.dump(vqe_result.circuit, circuit_file)

    artifact = {
        "artifact": "vqe_local_result.json",
        "workflow_version": WORKFLOW_VERSION,
        "species": "Fe2H",
        "active_space": strip_private_keys(active_record),
        "exact_active_space": {
            "operator_energy_hartree": exact_operator_energy,
            "total_energy_hartree": exact_operator_energy + active_space["ecore"],
            "meaning": "exact FCI/CASCI-equivalent diagonalisation in the fixed particle-number sector",
        },
        "statevector_vqe": {
            "operator_energy_hartree": vqe_result.energy_hartree,
            "total_energy_hartree": vqe_result.energy_hartree + active_space["ecore"],
            "hartree_fock_operator_energy_hartree": vqe_result.hartree_fock_energy_hartree,
            "error_vs_exact_millihartree": (vqe_result.energy_hartree - exact_operator_energy) * 1000.0,
            "correlation_recovered_percent": (
                100.0
                * (vqe_result.energy_hartree - vqe_result.hartree_fock_energy_hartree)
                / (exact_operator_energy - vqe_result.hartree_fock_energy_hartree)
            ),
            "number_parameters": vqe_result.number_parameters,
            "number_qubits": vqe_result.number_qubits,
            "number_pauli_terms": vqe_result.number_pauli_terms,
            "number_energy_evaluations": vqe_result.number_energy_evaluations,
            "walltime_seconds": vqe_result.walltime_seconds,
            "optimizer_result": vqe_result.optimizer_result,
            "optimal_parameters": vqe_result.parameters,
            "convergence_history_hartree": vqe_result.convergence_history_hartree,
            "circuit_statevector_error_hartree": exact_vqe_circuit_expectation - vqe_result.energy_hartree,
        },
        "finite_shot_measurement": sampler_record,
        "finite_shot_measurement_summary": {
            "shot_noise_error_millihartree": sampler_record["shot_noise_error_hartree"] * 1000.0,
            "sampled_total_energy_hartree": sampler_record["sampled_operator_energy_hartree"] + active_space["ecore"],
            "exact_statevector_total_energy_hartree": sampler_record["exact_statevector_operator_energy_hartree"] + active_space["ecore"],
        },
        "serialized_ansatz_path": str(qpy_path),
        "environment": environment_metadata(),
    }
    atomic_write_json(artifact_path, artifact)
    return artifact


def write_workflow_summary(output_dir: Path, stage_times: dict[str, float], skip_uccsdt: bool) -> None:
    """Write machine-readable walltime/memory metadata."""
    summary = {
        "artifact": "workflow_summary.json",
        "workflow_version": WORKFLOW_VERSION,
        "stage_walltimes_seconds": stage_times,
        "total_workflow_walltime_seconds": float(sum(stage_times.values())),
        "skip_uccsdt": bool(skip_uccsdt),
        "memory_at_completion": memory_snapshot(),
        "environment": environment_metadata(),
    }
    atomic_write_json(output_dir / "workflow_summary.json", summary)


def run_workflow(output_dir: Path, skip_uccsdt: bool = False,
                 verify_spin_at_selected_height: bool = False) -> dict[str, Any]:
    """Execute all workflow stages with checkpointed artifacts."""
    output_dir.mkdir(parents=True, exist_ok=True)
    tracemalloc.start()
    atomic_write_json(output_dir / "environment.json", environment_metadata())
    stage_times: dict[str, float] = {}

    stage_start = time.perf_counter()
    reference_height = float(H_HEIGHT_SCAN_ANGSTROM[REFERENCE_HEIGHT_INDEX].value)
    spin_scan = run_spin_scan(output_dir, reference_height, artifact_name="spin_scan.json")
    stage_times["spin_scan_reference_height"] = time.perf_counter() - stage_start

    stage_start = time.perf_counter()
    geometry_scan = run_geometry_scan(output_dir, spin_scan)
    stage_times["geometry_scan"] = time.perf_counter() - stage_start

    selected_height = float(geometry_scan["selected"]["h_height_angstrom"])
    if verify_spin_at_selected_height and abs(selected_height - reference_height) > 1.0e-12:
        stage_start = time.perf_counter()
        selected_spin_scan = run_spin_scan(
            output_dir, selected_height, artifact_name="spin_scan_at_selected_height.json"
        )
        spin_scan["ground_states"]["Fe2H"] = selected_spin_scan["ground_states"]["Fe2H"]
        spin_scan["selected_height_spin_scan_artifact"] = "spin_scan_at_selected_height.json"
        stage_times["spin_scan_selected_height"] = time.perf_counter() - stage_start
    elif abs(selected_height - reference_height) > 1.0e-12:
        geometry_scan["spin_assignment_caveat"] = (
            "The coarse scan selected a non-reference height, but the spin scan at that height "
            "was not run because verify_spin_at_selected_height=False. Spin assignment is therefore "
            "a reference-height assignment."
        )

    stage_start = time.perf_counter()
    binding_artifact, _, active_records = run_binding_methods(
        output_dir, spin_scan, geometry_scan, skip_uccsdt=skip_uccsdt
    )
    stage_times["binding_methods"] = time.perf_counter() - stage_start

    stage_start = time.perf_counter()
    vqe_artifact = run_vqe_verification(output_dir, active_records["Fe2H"])
    stage_times["vqe_verification"] = time.perf_counter() - stage_start

    write_workflow_summary(output_dir, stage_times, skip_uccsdt)
    return {
        "spin_scan": spin_scan,
        "geometry_scan": geometry_scan,
        "binding_methods": binding_artifact,
        "vqe": vqe_artifact,
        "stage_times": stage_times,
    }


def main() -> None:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description=__doc__)
    default_output = Path(__file__).resolve().parents[2] / "artifacts" / "quantum_chain"
    parser.add_argument("--output-dir", type=Path, default=default_output)
    parser.add_argument(
        "--skip-uccsdt",
        action="store_true",
        help="skip UCCSD(T) and record the skip explicitly when the local time budget requires it",
    )
    parser.add_argument(
        "--verify-spin-at-selected-height",
        action="store_true",
        help="run another Fe2H spin scan if the coarse height minimum is not the reference height",
    )
    arguments = parser.parse_args()
    run_workflow(
        output_dir=arguments.output_dir,
        skip_uccsdt=arguments.skip_uccsdt,
        verify_spin_at_selected_height=arguments.verify_spin_at_selected_height,
    )


if __name__ == "__main__":
    main()
