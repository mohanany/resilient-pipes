#!/usr/bin/env python3
"""Submit the optimized 8-qubit UCCSD-VQE measurement circuits to qBraid.

This script is intentionally defensive: it does not submit anything unless the
input artifact ``artifacts/quantum_chain/vqe_local_result.json`` exists and
contains enough information to reconstruct the optimized state and the Pauli
measurement groups. The qBraid API key is read only at runtime from the
approved local secret file and is never printed or written to an artifact.

Canonical input schema (aliases are also accepted where noted)::

    {
      "num_spatial_orbitals": 4,
      "num_particles": [2, 2],
      "optimized_parameters": [theta_0, theta_1, ...],
      "hamiltonian": {
        "ecore": -2521.0,
        "paulis": [["IIIIIIII", [0.0, 0.0]], ...]
      },
      "measurement_groups": [
        {"basis": "ZIIIIIII", "paulis": [["ZIIIIIII", [1.0, 0.0]], ...]}
      ],
      "energies": {
        "vqe_total_hartree": -2524.0,
        "exact_total_hartree": -2524.0
      }
    }

Pauli labels and basis labels use qiskit's ordering: the left-most character
is the highest-index qubit. Accepted aliases include ``theta`` for the
parameters, ``norb`` for spatial orbitals, ``nelec`` for particle numbers,
``grouped_pauli_measurements``/``qwc_groups`` for measurement groups, and
top-level ``paulis``/``ecore`` for the Hamiltonian. If measurement groups are
absent, they are derived from the full Hamiltonian with qiskit's qubit-wise
commuting grouping and the output explicitly marks that fallback.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any, Iterable

from qbraid.runtime import QbraidProvider
from qbraid.transpiler import transpile as qbraid_transpile
from qiskit import QuantumCircuit, qpy
from qiskit import transpile as qiskit_transpile
from qiskit.quantum_info import SparsePauliOp

ARTIFACT_DIRECTORY = Path(__file__).resolve().parent
DEFAULT_INPUT_PATH = ARTIFACT_DIRECTORY.parent / "quantum_chain" / "vqe_local_result.json"
DEFAULT_OUTPUT_PATH = ARTIFACT_DIRECTORY / "vqe_qbraid_job.json"
DEFAULT_CIRCUIT_QPY_PATH = ARTIFACT_DIRECTORY / "vqe_qbraid_measurement_circuits.qpy"
API_KEY_PATH = Path.home() / ".config" / "devin" / "secrets" / "qbraid-api-key.txt"

DEFAULT_DEVICE_QRN = "qbraid:qbraid:sim:qir-sv"
DEFAULT_SHOTS = 2000
JOB_RESULT_TIMEOUT_SECONDS = 600
DEFAULT_JOB_CHUNK_SIZE = 10  # Conservative in-flight limit because qir-sv has no batch-job support.
REQUIRED_NUM_QUBITS = 8  # Mission active space: four spatial orbitals mapped to eight qubits.
SPIN_ORBITALS_PER_SPATIAL_ORBITAL = 2
SIMULATOR_SEED = 20261203  # Fixed seed for reproducible qir-sv sampling.
ZERO_CREDITS = 0.0
PRICING_FIELDS = ("perTask", "perShot", "perMinute")
PAULI_LABEL_CHARACTERS = frozenset("IXYZ")
COMPLEX_COEFFICIENT_IMAG_TOLERANCE = 1.0e-12
COEFFICIENT_MATCH_TOLERANCE = 1.0e-10
TRANSPILATION_BASIS_GATES = ["rz", "sx", "x", "cx"]
TRANSPILATION_OPTIMIZATION_LEVEL = 2  # Meaningful optimization without the cost of level 3.
PARITY_MODULUS = 2  # Measurement parity is binary.
NUMERICAL_VARIANCE_FLOOR = 0.0  # Guards against tiny negative roundoff in variance estimates.
MILLIHARTREE_PER_HARTREE = 1000.0


@dataclass(frozen=True)
class PauliTerm:
    """One Pauli string and its Hamiltonian coefficient."""

    label: str
    coefficient: float


@dataclass(frozen=True)
class MeasurementGroup:
    """One qubit-wise commuting measurement group."""

    group_index: int
    terms: list[PauliTerm]
    basis_label: str
    source_description: str


@dataclass(frozen=True)
class VqeInputData:
    """Normalized VQE input needed for cloud submission."""

    optimized_parameters: list[float]
    num_spatial_orbitals: int
    num_particles: tuple[int, int]
    ecore_hartree: float
    hamiltonian_terms: list[PauliTerm]
    measurement_groups: list[MeasurementGroup]
    measurement_group_source: str
    local_vqe_total_hartree: float | None
    exact_total_hartree: float | None
    input_summary: dict[str, Any]


class InputValidationError(ValueError):
    """Raised when the VQE input artifact is absent or scientifically insufficient."""


def distribution_version(distribution_name: str) -> str | None:
    """Return an installed Python distribution version, or None when absent."""
    try:
        return version(distribution_name)
    except PackageNotFoundError:
        return None


def utc_now_iso() -> str:
    """Return the current UTC time in ISO 8601 format."""
    return datetime.now(timezone.utc).isoformat()


def read_api_key() -> str:
    """Read the qBraid API key without echoing or persisting it elsewhere."""
    try:
        api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    except OSError as exc:
        raise RuntimeError(f"Unable to read qBraid API key file at {API_KEY_PATH}") from exc
    if not api_key:
        raise RuntimeError(f"qBraid API key file at {API_KEY_PATH} is empty")
    return api_key


def json_safe(value: Any) -> Any:
    """Convert SDK, pydantic, datetime, and Decimal values into JSON-safe data."""
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, dict):
        return {str(key): json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [json_safe(item) for item in value]
    if hasattr(value, "model_dump"):
        return json_safe(value.model_dump(mode="json"))
    return str(value)


def redact_secret(text: str, api_key: str) -> str:
    """Remove the API key if it unexpectedly appears in serialized output."""
    return text.replace(api_key, "<redacted-qbraid-api-key>")


def write_json_sanitized(path: Path, payload: dict[str, Any], api_key: str) -> None:
    """Write JSON after applying the secret-redaction guard."""
    serialized = json.dumps(payload, indent=2, sort_keys=True)
    path.write_text(redact_secret(serialized, api_key) + "\n", encoding="utf-8")


def find_nested_value(mapping: dict[str, Any], candidate_keys: Iterable[str]) -> Any:
    """Find the first matching key in a small nested JSON object."""
    key_list = list(candidate_keys)
    for key in key_list:
        if key in mapping:
            return mapping[key]
    for child_value in mapping.values():
        if isinstance(child_value, dict):
            for key in key_list:
                if key in child_value:
                    return child_value[key]
    return None


def parse_coefficient(raw_coefficient: Any, context: str) -> float:
    """Parse a real-valued coefficient serialized as a number or complex pair."""
    if isinstance(raw_coefficient, dict):
        real_part = float(raw_coefficient.get("real", raw_coefficient.get("re", 0.0)))
        imaginary_part = float(raw_coefficient.get("imag", raw_coefficient.get("im", 0.0)))
    elif isinstance(raw_coefficient, (list, tuple)) and len(raw_coefficient) == 2:
        real_part = float(raw_coefficient[0])
        imaginary_part = float(raw_coefficient[1])
    else:
        real_part = float(raw_coefficient)
        imaginary_part = 0.0
    if abs(imaginary_part) > COMPLEX_COEFFICIENT_IMAG_TOLERANCE:
        raise InputValidationError(
            f"{context} has a significant imaginary coefficient ({imaginary_part}); "
            "a Hermitian Pauli Hamiltonian should be real-valued."
        )
    return real_part


def parse_pauli_term(
    raw_term: Any,
    context: str,
    coefficient_by_label: dict[str, float] | None = None,
) -> PauliTerm:
    """Parse one Pauli term from accepted list, dictionary, or label-only serializations."""
    if isinstance(raw_term, str):
        label = raw_term
        raw_coefficient = None
    elif isinstance(raw_term, (list, tuple)) and len(raw_term) == 2:
        label = str(raw_term[0])
        raw_coefficient = raw_term[1]
    elif isinstance(raw_term, dict):
        label_value = None
        for label_key in ("label", "pauli", "pauli_label", "string"):
            if label_key in raw_term:
                label_value = raw_term[label_key]
                break
        if label_value is None:
            raise InputValidationError(f"{context} lacks a Pauli label: {raw_term}")
        label = str(label_value)
        raw_coefficient = raw_term.get("coefficient", raw_term.get("coeff"))
    else:
        raise InputValidationError(f"{context} is not a recognized Pauli term serialization: {raw_term}")

    if not label or any(character not in PAULI_LABEL_CHARACTERS for character in label):
        raise InputValidationError(f"{context} has invalid Pauli label {label!r}")
    if raw_coefficient is None:
        if coefficient_by_label is None or label not in coefficient_by_label:
            raise InputValidationError(
                f"{context} lacks a coefficient for Pauli label {label}, and the full Hamiltonian "
                "does not provide one."
            )
        coefficient = coefficient_by_label[label]
    else:
        coefficient = parse_coefficient(raw_coefficient, context)
    return PauliTerm(label=label, coefficient=coefficient)


def normalize_pauli_terms(raw_terms: Any, context: str) -> list[PauliTerm]:
    """Normalize a list of serialized Pauli terms and validate consistent qubit count."""
    if not isinstance(raw_terms, list) or not raw_terms:
        raise InputValidationError(f"{context} must be a non-empty list of Pauli terms")
    terms = [parse_pauli_term(raw_term, f"{context}[{term_index}]") for term_index, raw_term in enumerate(raw_terms)]
    qubit_counts = {len(term.label) for term in terms}
    if len(qubit_counts) != 1:
        raise InputValidationError(f"{context} mixes Pauli labels with different qubit counts: {sorted(qubit_counts)}")
    num_qubits = next(iter(qubit_counts))
    if num_qubits != REQUIRED_NUM_QUBITS:
        raise InputValidationError(
            f"{context} uses {num_qubits} qubits, but this mission artifact requires exactly "
            f"{REQUIRED_NUM_QUBITS} qubits."
        )
    return terms


def derive_basis_label(terms: list[PauliTerm], context: str) -> str:
    """Derive the single-qubit measurement basis for a qubit-wise commuting group."""
    basis_by_qubit_index = ["I"] * REQUIRED_NUM_QUBITS
    for term in terms:
        for qubit_index, pauli_character in enumerate(reversed(term.label)):
            if pauli_character == "I":
                continue
            existing_character = basis_by_qubit_index[qubit_index]
            if existing_character not in ("I", pauli_character):
                raise InputValidationError(
                    f"{context} is not qubit-wise commuting: qubit {qubit_index} requires both "
                    f"{existing_character} and {pauli_character}."
                )
            basis_by_qubit_index[qubit_index] = pauli_character
    return "".join(reversed(basis_by_qubit_index))


def validate_basis_label(basis_label: Any, terms: list[PauliTerm], context: str) -> str:
    """Validate an explicit basis label or derive it when absent."""
    if basis_label is None:
        return derive_basis_label(terms, context)
    basis_text = str(basis_label)
    if len(basis_text) != REQUIRED_NUM_QUBITS or any(
        character not in PAULI_LABEL_CHARACTERS for character in basis_text
    ):
        raise InputValidationError(f"{context} has invalid measurement basis {basis_text!r}")
    derived_basis = derive_basis_label(terms, context)
    for qubit_index, (explicit_character, derived_character) in enumerate(
        zip(reversed(basis_text), reversed(derived_basis))
    ):
        if derived_character != "I" and explicit_character != derived_character:
            raise InputValidationError(
                f"{context} explicit basis contradicts grouped Pauli terms on qubit {qubit_index}: "
                f"basis {basis_text}, required character {derived_character}."
            )
    return basis_text


def coefficient_lookup_by_label(hamiltonian_terms: list[PauliTerm]) -> dict[str, float]:
    """Build a coefficient lookup, summing duplicate labels exactly as linear algebra requires."""
    coefficient_by_label: dict[str, float] = {}
    for term in hamiltonian_terms:
        coefficient_by_label[term.label] = coefficient_by_label.get(term.label, 0.0) + term.coefficient
    return coefficient_by_label


def validate_measurement_group_coverage(
    hamiltonian_terms: list[PauliTerm],
    measurement_groups: list[MeasurementGroup],
) -> None:
    """Require grouped terms to reconstruct the full Hamiltonian, no more and no less."""
    hamiltonian_coefficients = coefficient_lookup_by_label(hamiltonian_terms)
    grouped_coefficients: dict[str, float] = {}
    for group in measurement_groups:
        for term in group.terms:
            grouped_coefficients[term.label] = grouped_coefficients.get(term.label, 0.0) + term.coefficient

    missing_labels = sorted(set(hamiltonian_coefficients) - set(grouped_coefficients))
    extra_labels = sorted(set(grouped_coefficients) - set(hamiltonian_coefficients))
    mismatched_labels = sorted(
        label
        for label in set(hamiltonian_coefficients) & set(grouped_coefficients)
        if abs(hamiltonian_coefficients[label] - grouped_coefficients[label]) > COEFFICIENT_MATCH_TOLERANCE
    )
    if missing_labels or extra_labels or mismatched_labels:
        detail_parts = []
        if missing_labels:
            detail_parts.append(f"missing labels {missing_labels[:5]}")
        if extra_labels:
            detail_parts.append(f"extra labels {extra_labels[:5]}")
        if mismatched_labels:
            detail_parts.append(f"coefficient-mismatched labels {mismatched_labels[:5]}")
        raise InputValidationError(
            "measurement groups do not cover the full Hamiltonian exactly: " + "; ".join(detail_parts)
        )


def normalize_group_terms(
    raw_terms: Any,
    context: str,
    coefficient_by_label: dict[str, float],
) -> list[PauliTerm]:
    """Normalize group terms, allowing labels to inherit coefficients from the Hamiltonian."""
    if not isinstance(raw_terms, list) or not raw_terms:
        raise InputValidationError(f"{context} must be a non-empty list of Pauli terms")
    terms = [
        parse_pauli_term(raw_term, f"{context}[{term_index}]", coefficient_by_label)
        for term_index, raw_term in enumerate(raw_terms)
    ]
    qubit_counts = {len(term.label) for term in terms}
    if len(qubit_counts) != 1:
        raise InputValidationError(f"{context} mixes Pauli labels with different qubit counts: {sorted(qubit_counts)}")
    num_qubits = next(iter(qubit_counts))
    if num_qubits != REQUIRED_NUM_QUBITS:
        raise InputValidationError(
            f"{context} uses {num_qubits} qubits, but this mission artifact requires exactly "
            f"{REQUIRED_NUM_QUBITS} qubits."
        )
    return terms


def parse_measurement_groups(raw_groups: Any, hamiltonian_terms: list[PauliTerm]) -> list[MeasurementGroup]:
    """Normalize serialized qubit-wise commuting measurement groups."""
    if not isinstance(raw_groups, list) or not raw_groups:
        raise InputValidationError("measurement_groups must be a non-empty list")
    coefficient_by_label = coefficient_lookup_by_label(hamiltonian_terms)
    groups = []
    for group_index, raw_group in enumerate(raw_groups):
        context = f"measurement_groups[{group_index}]"
        if isinstance(raw_group, dict):
            raw_terms = raw_group.get("paulis", raw_group.get("terms"))
            basis_label = raw_group.get("basis", raw_group.get("measurement_basis"))
        else:
            raw_terms = raw_group
            basis_label = None
        terms = normalize_group_terms(raw_terms, f"{context}.paulis", coefficient_by_label)
        validated_basis = validate_basis_label(basis_label, terms, context)
        groups.append(
            MeasurementGroup(
                group_index=group_index,
                terms=terms,
                basis_label=validated_basis,
                source_description="input_artifact",
            )
        )
    return groups


def derive_measurement_groups(hamiltonian_terms: list[PauliTerm]) -> list[MeasurementGroup]:
    """Derive qubit-wise commuting groups with qiskit when input lacks groups."""
    operator = SparsePauliOp.from_list([(term.label, term.coefficient) for term in hamiltonian_terms])
    qiskit_groups = operator.group_commuting(qubit_wise=True)
    groups = []
    for group_index, qiskit_group in enumerate(qiskit_groups):
        terms = [
            PauliTerm(label=label, coefficient=parse_coefficient([coefficient.real, coefficient.imag], "derived group"))
            for label, coefficient in zip(qiskit_group.paulis.to_labels(), qiskit_group.coeffs)
        ]
        groups.append(
            MeasurementGroup(
                group_index=group_index,
                terms=terms,
                basis_label=derive_basis_label(terms, f"derived measurement group {group_index}"),
                source_description="derived_with_qiskit_group_commuting_qubit_wise",
            )
        )
    return groups


def parse_num_particles(raw_particles: Any) -> tuple[int, int]:
    """Parse alpha/beta electron counts from accepted serializations."""
    if isinstance(raw_particles, dict):
        alpha_count = raw_particles.get("alpha", raw_particles.get("num_alpha"))
        beta_count = raw_particles.get("beta", raw_particles.get("num_beta"))
    elif isinstance(raw_particles, (list, tuple)) and len(raw_particles) == 2:
        alpha_count, beta_count = raw_particles
    else:
        raise InputValidationError(
            "num_particles/nelec must be a two-element [alpha, beta] list or an object with alpha/beta keys"
        )
    return int(alpha_count), int(beta_count)


def optional_energy(data: dict[str, Any], candidate_keys: Iterable[str]) -> float | None:
    """Read an optional energy value in Hartree, returning None when absent."""
    value = find_nested_value(data, candidate_keys)
    return None if value is None else float(value)


def load_vqe_input(input_path: Path) -> VqeInputData:
    """Load and validate the optimized VQE input artifact."""
    if not input_path.exists():
        raise InputValidationError(
            f"VQE input artifact does not exist yet: {input_path}. It is expected from the parallel "
            "quantum-chain task; no cloud submission was attempted."
        )
    try:
        data = json.loads(input_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise InputValidationError(f"VQE input artifact is not valid JSON: {input_path}: {exc}") from exc
    if not isinstance(data, dict):
        raise InputValidationError(f"VQE input artifact must contain a JSON object: {input_path}")

    raw_parameters = find_nested_value(data, ("optimized_parameters", "theta", "parameters", "vqe_parameters"))
    if raw_parameters is None:
        raise InputValidationError("missing optimized VQE parameters (optimized_parameters/theta)")
    if not isinstance(raw_parameters, list) or not raw_parameters:
        raise InputValidationError("optimized VQE parameters must be a non-empty JSON list")
    try:
        optimized_parameters = [float(parameter) for parameter in raw_parameters]
    except (TypeError, ValueError) as exc:
        raise InputValidationError("optimized VQE parameters must all be numeric") from exc

    raw_num_spatial = find_nested_value(data, ("num_spatial_orbitals", "norb", "num_orbitals"))
    if raw_num_spatial is None:
        raise InputValidationError("missing num_spatial_orbitals/norb needed to reconstruct UCCSD")
    num_spatial_orbitals = int(raw_num_spatial)
    if num_spatial_orbitals * SPIN_ORBITALS_PER_SPATIAL_ORBITAL != REQUIRED_NUM_QUBITS:
        raise InputValidationError(
            f"num_spatial_orbitals={num_spatial_orbitals} does not map to the required "
            f"{REQUIRED_NUM_QUBITS} qubits."
        )

    raw_particles = find_nested_value(data, ("num_particles", "nelec", "particle_numbers"))
    if raw_particles is None:
        raise InputValidationError("missing num_particles/nelec needed to construct the Hartree-Fock reference")
    num_particles = parse_num_particles(raw_particles)

    raw_paulis = find_nested_value(data, ("paulis", "hamiltonian_paulis", "pauli_terms"))
    if raw_paulis is None:
        raise InputValidationError("missing Hamiltonian Pauli terms (hamiltonian.paulis or top-level paulis)")
    hamiltonian_terms = normalize_pauli_terms(raw_paulis, "hamiltonian.paulis")

    raw_ecore = find_nested_value(data, ("ecore", "core_energy", "constant_energy"))
    if raw_ecore is None:
        raise InputValidationError("missing Hamiltonian constant/core energy (ecore)")
    ecore_hartree = float(raw_ecore)

    raw_groups = find_nested_value(
        data,
        ("measurement_groups", "grouped_pauli_measurements", "qwc_groups", "pauli_measurement_groups"),
    )
    if raw_groups is None:
        measurement_groups = derive_measurement_groups(hamiltonian_terms)
        measurement_group_source = "derived_with_qiskit_group_commuting_qubit_wise"
    else:
        measurement_groups = parse_measurement_groups(raw_groups, hamiltonian_terms)
        measurement_group_source = "input_artifact"
    validate_measurement_group_coverage(hamiltonian_terms, measurement_groups)

    input_summary = {
        "num_spatial_orbitals": num_spatial_orbitals,
        "num_particles": list(num_particles),
        "parameter_count": len(optimized_parameters),
        "hamiltonian_term_count": len(hamiltonian_terms),
        "measurement_group_count": len(measurement_groups),
        "measurement_group_source": measurement_group_source,
    }
    return VqeInputData(
        optimized_parameters=optimized_parameters,
        num_spatial_orbitals=num_spatial_orbitals,
        num_particles=num_particles,
        ecore_hartree=ecore_hartree,
        hamiltonian_terms=hamiltonian_terms,
        measurement_groups=measurement_groups,
        measurement_group_source=measurement_group_source,
        local_vqe_total_hartree=optional_energy(data, ("vqe_total_hartree", "e_vqe_total_hartree", "e_vqe")),
        exact_total_hartree=optional_energy(data, ("exact_total_hartree", "e_exact_total_hartree", "e_exact_active")),
        input_summary=input_summary,
    )


def excitation_generators(num_spatial_orbitals: int, num_particles: tuple[int, int]) -> list[Any]:
    """Construct anti-Hermitian UCCSD excitation generators in qiskit-nature order."""
    from qiskit_nature.second_q.circuit.library import UCCSD
    from qiskit_nature.second_q.mappers import JordanWignerMapper
    from qiskit_nature.second_q.operators import FermionicOp

    mapper = JordanWignerMapper()
    ansatz_template = UCCSD(num_spatial_orbitals, num_particles, mapper)
    generators = []
    num_spin_orbitals = num_spatial_orbitals * SPIN_ORBITALS_PER_SPATIAL_ORBITAL
    for occupied_orbitals, virtual_orbitals in ansatz_template.excitation_list:
        excitation_label = " ".join(
            [f"+_{orbital_index}" for orbital_index in virtual_orbitals]
            + [f"-_{orbital_index}" for orbital_index in reversed(occupied_orbitals)]
        )
        excitation_operator = FermionicOp({excitation_label: 1.0}, num_spin_orbitals=num_spin_orbitals)
        antihermitian_generator = mapper.map(excitation_operator - excitation_operator.adjoint()).simplify()
        generators.append(antihermitian_generator)
    return generators


def build_uccsd_state_circuit(
    num_spatial_orbitals: int,
    num_particles: tuple[int, int],
    optimized_parameters: list[float],
) -> QuantumCircuit:
    """Build the exact disentangled UCCSD state circuit used by the local VQE."""
    from qiskit.circuit.library import PauliEvolutionGate
    from qiskit_nature.second_q.circuit.library import HartreeFock
    from qiskit_nature.second_q.mappers import JordanWignerMapper

    generators = excitation_generators(num_spatial_orbitals, num_particles)
    if len(generators) != len(optimized_parameters):
        raise InputValidationError(
            f"optimized parameter count {len(optimized_parameters)} does not match UCCSD generator "
            f"count {len(generators)} for norb={num_spatial_orbitals}, nelec={num_particles}."
        )
    num_qubits = num_spatial_orbitals * SPIN_ORBITALS_PER_SPATIAL_ORBITAL
    circuit = QuantumCircuit(num_qubits)
    mapper = JordanWignerMapper()
    circuit.compose(HartreeFock(num_spatial_orbitals, num_particles, mapper), inplace=True)
    for parameter, antihermitian_generator in zip(optimized_parameters, generators):
        hermitian_generator = (1j * antihermitian_generator).simplify()
        evolution_gate = PauliEvolutionGate(hermitian_generator, time=float(parameter))
        circuit.append(evolution_gate, range(num_qubits))
    return circuit


def add_measurement_rotation(circuit: QuantumCircuit, basis_label: str) -> None:
    """Rotate each qubit into the measurement basis required by one group."""
    for qubit_index, basis_character in enumerate(reversed(basis_label)):
        if basis_character == "X":
            circuit.h(qubit_index)
        elif basis_character == "Y":
            circuit.sdg(qubit_index)
            circuit.h(qubit_index)
        elif basis_character not in ("I", "Z"):
            raise ValueError(f"unsupported measurement basis character {basis_character!r}")


def build_measurement_circuits(
    input_data: VqeInputData,
) -> tuple[QuantumCircuit, list[QuantumCircuit], list[dict[str, Any]]]:
    """Build the transpiled state circuit and one measurement circuit per group."""
    state_circuit = build_uccsd_state_circuit(
        input_data.num_spatial_orbitals,
        input_data.num_particles,
        input_data.optimized_parameters,
    )
    transpiled_state = qiskit_transpile(
        state_circuit,
        basis_gates=TRANSPILATION_BASIS_GATES,
        optimization_level=TRANSPILATION_OPTIMIZATION_LEVEL,
    )
    measurement_circuits = []
    prepared_groups = []
    for group in input_data.measurement_groups:
        measurement_circuit = transpiled_state.copy()
        add_measurement_rotation(measurement_circuit, group.basis_label)
        measurement_circuit.measure_all()
        qasm3_program = qbraid_transpile(measurement_circuit, "qasm3")
        qasm3_sha256 = hashlib.sha256(qasm3_program.encode("utf-8")).hexdigest()
        measurement_circuits.append(measurement_circuit)
        prepared_groups.append(
            {
                "group": group,
                "circuit": measurement_circuit,
                "qasm3_program": qasm3_program,
                "qasm3_sha256": qasm3_sha256,
                "circuit_depth": measurement_circuit.depth(),
                "circuit_size": measurement_circuit.size(),
                "cx_count": int(measurement_circuit.count_ops().get("cx", 0)),
            }
        )
    return transpiled_state, measurement_circuits, prepared_groups


def pricing_is_zero(pricing: Any) -> bool:
    """Return True only when every explicit qBraid pricing component is zero."""
    if not isinstance(pricing, dict):
        return False
    try:
        return all(float(pricing.get(field)) == ZERO_CREDITS for field in PRICING_FIELDS)
    except (TypeError, ValueError):
        return False


def validate_free_simulator(client: Any, device: Any, device_qrn: str, shots: int) -> dict[str, Any]:
    """Validate free-simulator status, shot limits, and pre-submission cost."""
    device_model = client.get_device(device_qrn)
    device_data = json_safe(device_model)
    errors = []

    if device_data.get("deviceType") != "SIMULATOR":
        errors.append("selected device is not a simulator")
    if device_data.get("directAccess") is not True:
        errors.append("selected device is not direct-access through qBraid")
    if str(device_data.get("status")).upper() != "ONLINE":
        errors.append(f"selected device is not online: {device_data.get('status')}")
    if not pricing_is_zero(device_data.get("pricing")):
        errors.append(f"selected device is not explicitly zero-priced: {device_data.get('pricing')}")

    min_shots = device_data.get("minShots")
    max_shots = device_data.get("maxShots")
    if min_shots is None or max_shots is None:
        errors.append("selected device does not publish explicit min/max shot limits")
    elif not int(min_shots) <= shots <= int(max_shots):
        errors.append(f"requested shots {shots} outside published range [{min_shots}, {max_shots}]")

    if device_data.get("numberQubits") is not None and int(device_data["numberQubits"]) < REQUIRED_NUM_QUBITS:
        errors.append(
            f"selected device supports {device_data['numberQubits']} qubits, fewer than required {REQUIRED_NUM_QUBITS}"
        )

    try:
        estimate = client.estimate_cost(device_qrn, shots=shots)
        estimate_data = json_safe(estimate)
    except Exception as exc:
        estimate_data = {"error_type": type(exc).__name__, "error_message": str(exc)}
        errors.append("cost estimate could not be obtained")
    else:
        if estimate_data.get("pricingAvailable") is not True:
            errors.append(f"pricing is not available for cost verification: {estimate_data}")
        elif float(estimate_data.get("estimatedCost")) != ZERO_CREDITS:
            errors.append(f"estimated cost is nonzero: {estimate_data.get('estimatedCost')} credits")

    validation = {
        "device_data": device_data,
        "cost_estimate_at_requested_shots": estimate_data,
        "errors": errors,
        "eligible_for_free_submission": not errors,
    }
    if errors:
        raise RuntimeError("Free-simulator validation failed: " + "; ".join(errors))
    if str(device.status()).upper() not in {"ONLINE", "DEVICESTATUS.ONLINE"}:
        raise RuntimeError(f"Live device status check failed: {device.status()}")
    return validation


def active_qubit_indices(pauli_label: str) -> list[int]:
    """Return qubit indices on which a Pauli label is non-identity."""
    return [
        qubit_index
        for qubit_index, pauli_character in enumerate(reversed(pauli_label))
        if pauli_character != "I"
    ]


def expectation_for_indices_from_counts(measured_indices: list[int], counts: dict[str, int]) -> float:
    """Estimate a parity-observable expectation value for the given qubit indices."""
    total_count = sum(int(count) for count in counts.values())
    if total_count <= 0:
        raise ValueError("cannot reconstruct an expectation value from empty counts")
    weighted_parity_sum = 0.0
    for raw_bitstring, raw_count in counts.items():
        bitstring = str(raw_bitstring).replace(" ", "")
        if len(bitstring) != REQUIRED_NUM_QUBITS:
            raise ValueError(
                f"measurement bitstring {bitstring!r} does not have {REQUIRED_NUM_QUBITS} bits"
            )
        bits_by_qubit_index = bitstring[::-1]
        parity = sum(int(bits_by_qubit_index[qubit_index]) for qubit_index in measured_indices)
        eigenvalue = 1.0 if parity % PARITY_MODULUS == 0 else -1.0
        weighted_parity_sum += int(raw_count) * eigenvalue
    return weighted_parity_sum / float(total_count)


def expectation_from_counts(term: PauliTerm, counts: dict[str, int]) -> float:
    """Estimate one Pauli expectation value from measurement counts."""
    return expectation_for_indices_from_counts(active_qubit_indices(term.label), counts)


def product_expectation_from_counts(
    first_term: PauliTerm,
    second_term: PauliTerm,
    counts: dict[str, int],
) -> float:
    """Estimate the joint product expectation of two simultaneously measured Pauli terms."""
    union_indices = sorted(
        set(active_qubit_indices(first_term.label)) | set(active_qubit_indices(second_term.label))
    )
    return expectation_for_indices_from_counts(union_indices, counts)


def group_energy_from_counts(group: MeasurementGroup, counts: dict[str, int]) -> dict[str, Any]:
    """Reconstruct one measurement group's energy and within-group shot-noise covariance."""
    total_count = sum(int(count) for count in counts.values())
    term_contributions = []
    expectation_values = []
    group_energy = 0.0
    for term in group.terms:
        expectation_value = expectation_from_counts(term, counts)
        expectation_values.append(expectation_value)
        energy_contribution = term.coefficient * expectation_value
        group_energy += energy_contribution
        term_contributions.append(
            {
                "pauli_label": term.label,
                "coefficient": term.coefficient,
                "expectation_value": expectation_value,
                "energy_contribution_hartree": energy_contribution,
            }
        )

    energy_variance_numerator = 0.0
    for first_index, first_term in enumerate(group.terms):
        for second_index, second_term in enumerate(group.terms):
            product_expectation = product_expectation_from_counts(first_term, second_term, counts)
            covariance = product_expectation - expectation_values[first_index] * expectation_values[second_index]
            energy_variance_numerator += first_term.coefficient * second_term.coefficient * covariance
    energy_variance = energy_variance_numerator / float(total_count)
    standard_error = math.sqrt(max(energy_variance, NUMERICAL_VARIANCE_FLOOR))

    return {
        "energy_hartree": group_energy,
        "energy_variance_hartree_squared": energy_variance,
        "standard_error_hartree": standard_error,
        "standard_error_method": "within-group covariance of jointly measured Pauli observables; groups are treated as statistically independent",
        "term_contributions": term_contributions,
    }


def extract_job_metadata(job: Any) -> dict[str, Any]:
    """Extract selected non-secret metadata fields from a qBraid job."""
    metadata = job.metadata()
    selected_metadata_keys = (
        "jobQrn",
        "deviceQrn",
        "vendor",
        "provider",
        "status",
        "experimentType",
        "queuePosition",
        "timeStamps",
        "cost",
        "estimatedCost",
        "shots",
        "numCircuits",
        "runtimeOptions",
        "tags",
        "metadata",
    )
    return {key: json_safe(metadata.get(key)) for key in selected_metadata_keys if key in metadata}


def submit_and_collect_chunk(
    device: Any,
    chunk_entries: list[dict[str, Any]],
    shots: int,
    timeout_seconds: int,
) -> list[dict[str, Any]]:
    """Submit one bounded chunk of measurement jobs and collect their results."""
    submitted_entries = []
    for prepared_entry in chunk_entries:
        group = prepared_entry["group"]
        submitted_at_utc = utc_now_iso()
        submitted_monotonic = time.monotonic()
        job = device.run(
            prepared_entry["qasm3_program"],
            shots=shots,
            name=f"uccsd-vqe-g{group.group_index:03d}",
            tags={
                "project": "resilient-pipes-qbraid",
                "experiment": "uccsd-vqe-energy",
                "measurement_group": group.group_index,
            },
            runtime_options={"seed": SIMULATOR_SEED},
            metadata={
                "measurement_group": group.group_index,
                "basis_label": group.basis_label,
                "qasm3_sha256": prepared_entry["qasm3_sha256"],
            },
        )
        submitted_entries.append(
            {
                "prepared_entry": prepared_entry,
                "job": job,
                "submitted_at_utc": submitted_at_utc,
                "submitted_monotonic": submitted_monotonic,
            }
        )

    group_results = []
    for submitted_entry in submitted_entries:
        prepared_entry = submitted_entry["prepared_entry"]
        group = prepared_entry["group"]
        job = submitted_entry["job"]
        result = job.result(timeout=timeout_seconds)
        completed_at_utc = utc_now_iso()
        elapsed_seconds = time.monotonic() - submitted_entry["submitted_monotonic"]
        counts = result.data.get_counts()
        total_count = sum(int(count) for count in counts.values())
        if total_count != shots:
            raise RuntimeError(
                f"Job {job.id} returned {total_count} counts, expected {shots}; refusing silent renormalization."
            )
        reconstructed_group = group_energy_from_counts(group, counts)
        group_results.append(
            {
                "group_index": group.group_index,
                "basis_label": group.basis_label,
                "measurement_group_source": group.source_description,
                "job_id": str(job.id),
                "device_id": str(result.device_id),
                "success": bool(result.success),
                "counts": {str(bitstring): int(count) for bitstring, count in counts.items()},
                "shots": shots,
                "seed": SIMULATOR_SEED,
                "qasm3_sha256": prepared_entry["qasm3_sha256"],
                "circuit_depth": prepared_entry["circuit_depth"],
                "circuit_size": prepared_entry["circuit_size"],
                "cx_count": prepared_entry["cx_count"],
                "reconstructed_group": reconstructed_group,
                "submitted_at_utc": submitted_entry["submitted_at_utc"],
                "completed_at_utc": completed_at_utc,
                "submission_to_result_wall_seconds": elapsed_seconds,
                "job_metadata_selected": extract_job_metadata(job),
                "result_details": json_safe(result.details),
            }
        )
    return group_results


def execute_measurement_groups(
    device: Any,
    prepared_groups: list[dict[str, Any]],
    shots: int,
    timeout_seconds: int,
    chunk_size: int,
) -> list[dict[str, Any]]:
    """Execute all measurement groups in bounded chunks."""
    if chunk_size < 1:
        raise ValueError("job chunk size must be positive")
    all_group_results = []
    for chunk_start in range(0, len(prepared_groups), chunk_size):
        chunk_entries = prepared_groups[chunk_start : chunk_start + chunk_size]
        chunk_results = submit_and_collect_chunk(device, chunk_entries, shots, timeout_seconds)
        all_group_results.extend(chunk_results)
    return all_group_results


def summarize_energy(
    input_data: VqeInputData,
    group_results: list[dict[str, Any]],
) -> dict[str, Any]:
    """Reconstruct total energy and compare with available local references."""
    active_energy = sum(float(group["reconstructed_group"]["energy_hartree"]) for group in group_results)
    independent_variance_sum = sum(
        float(group["reconstructed_group"]["energy_variance_hartree_squared"]) for group in group_results
    )
    standard_error = math.sqrt(max(independent_variance_sum, NUMERICAL_VARIANCE_FLOOR))
    total_energy = active_energy + input_data.ecore_hartree
    summary = {
        "active_space_energy_hartree": active_energy,
        "ecore_hartree": input_data.ecore_hartree,
        "total_energy_hartree": total_energy,
        "shot_noise_standard_error_hartree": standard_error,
        "shot_noise_standard_error_millihartree": standard_error * MILLIHARTREE_PER_HARTREE,
        "shot_noise_method": "sum of independent measurement-group variances; within-group covariance is included",
        "measurement_group_count": len(group_results),
    }
    if input_data.local_vqe_total_hartree is not None:
        difference_hartree = total_energy - input_data.local_vqe_total_hartree
        summary["local_vqe_total_hartree"] = input_data.local_vqe_total_hartree
        summary["difference_cloud_minus_local_vqe_hartree"] = difference_hartree
        summary["difference_cloud_minus_local_vqe_millihartree"] = (
            difference_hartree * MILLIHARTREE_PER_HARTREE
        )
    if input_data.exact_total_hartree is not None:
        exact_difference_hartree = total_energy - input_data.exact_total_hartree
        summary["exact_total_hartree"] = input_data.exact_total_hartree
        summary["difference_cloud_minus_exact_hartree"] = exact_difference_hartree
        summary["difference_cloud_minus_exact_millihartree"] = (
            exact_difference_hartree * MILLIHARTREE_PER_HARTREE
        )
    return summary


def save_measurement_circuits(path: Path, measurement_circuits: list[QuantumCircuit]) -> None:
    """Serialize measurement circuits so the exact submitted circuits remain reproducible."""
    with path.open("wb") as circuit_file:
        qpy.dump(measurement_circuits, circuit_file)


def input_schema_text() -> str:
    """Return a concise canonical schema description for CLI users."""
    return __doc__ or ""


def parse_arguments() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT_PATH, help="vqe_local_result.json path")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT_PATH, help="output JSON path")
    parser.add_argument(
        "--circuit-qpy",
        type=Path,
        default=DEFAULT_CIRCUIT_QPY_PATH,
        help="where to serialize measurement circuits when input exists",
    )
    parser.add_argument("--device", default=DEFAULT_DEVICE_QRN, help="qBraid device QRN")
    parser.add_argument("--shots", type=int, default=DEFAULT_SHOTS, help="shots per measurement group")
    parser.add_argument(
        "--timeout-seconds",
        type=int,
        default=JOB_RESULT_TIMEOUT_SECONDS,
        help="per-job result timeout in seconds",
    )
    parser.add_argument(
        "--job-chunk-size",
        type=int,
        default=DEFAULT_JOB_CHUNK_SIZE,
        help="maximum jobs submitted before waiting for that chunk",
    )
    parser.add_argument(
        "--check-input",
        action="store_true",
        help="validate input and build circuits, but do not contact qBraid or submit",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="validate input, build circuits, verify free-device eligibility, but do not submit",
    )
    parser.add_argument(
        "--print-schema",
        action="store_true",
        help="print the accepted input schema and exit",
    )
    return parser.parse_args()


def main() -> int:
    """Validate input, optionally verify device eligibility, and run the cloud energy measurement."""
    arguments = parse_arguments()
    if arguments.print_schema:
        print(input_schema_text())
        return 0

    try:
        input_data = load_vqe_input(arguments.input)
        transpiled_state, measurement_circuits, prepared_groups = build_measurement_circuits(input_data)
    except InputValidationError as exc:
        print(f"INPUT VALIDATION ERROR: {exc}", file=sys.stderr)
        return 2
    except ImportError as exc:
        print(
            f"DEPENDENCY ERROR: {exc}. Use an environment with qiskit, qiskit-nature, and qbraid installed.",
            file=sys.stderr,
        )
        return 3

    input_summary = {
        **input_data.input_summary,
        "transpiled_state_depth": transpiled_state.depth(),
        "transpiled_state_size": transpiled_state.size(),
        "transpiled_state_cx_count": int(transpiled_state.count_ops().get("cx", 0)),
        "measurement_circuit_count": len(measurement_circuits),
        "measurement_circuit_depths": [entry["circuit_depth"] for entry in prepared_groups],
    }

    if arguments.check_input:
        print(json.dumps({"input_valid": True, "summary": input_summary}, indent=2, sort_keys=True))
        return 0

    api_key = read_api_key()
    provider = QbraidProvider(api_key=api_key)
    client = provider.client
    device = provider.get_device(arguments.device)
    validation = validate_free_simulator(client, device, arguments.device, arguments.shots)

    base_payload = {
        "artifact_type": "qbraid_uccsd_vqe_energy_reconstruction",
        "created_at_utc": utc_now_iso(),
        "command_line": " ".join(sys.argv),
        "authentication": {
            "method": "QbraidProvider(api_key=<read at runtime from approved secret file>)",
            "key_file_path": str(API_KEY_PATH),
            "key_material_recorded": False,
        },
        "software": {
            "python_version": sys.version,
            "platform": platform.platform(),
            "qbraid_version": distribution_version("qbraid"),
            "qbraid_core_version": distribution_version("qbraid-core"),
            "qiskit_version": distribution_version("qiskit"),
            "qiskit_nature_version": distribution_version("qiskit-nature"),
            "qbraid_qir_version": distribution_version("qbraid-qir"),
        },
        "input_artifact": str(arguments.input),
        "input_summary": input_summary,
        "device_qrn": arguments.device,
        "shots_per_measurement_group": arguments.shots,
        "simulator_seed": SIMULATOR_SEED,
        "job_chunk_size": arguments.job_chunk_size,
        "free_device_validation": validation,
        "measurement_circuits_qpy": str(arguments.circuit_qpy),
        "dry_run": bool(arguments.dry_run),
    }

    save_measurement_circuits(arguments.circuit_qpy, measurement_circuits)

    if arguments.dry_run:
        write_json_sanitized(arguments.output, base_payload, api_key)
        print(f"dry run passed; wrote {arguments.output}")
        return 0

    execution_started_at = utc_now_iso()
    group_results = execute_measurement_groups(
        device,
        prepared_groups,
        arguments.shots,
        arguments.timeout_seconds,
        arguments.job_chunk_size,
    )
    execution_completed_at = utc_now_iso()
    energy_summary = summarize_energy(input_data, group_results)
    job_costs = []
    for group_result in group_results:
        raw_cost = group_result["job_metadata_selected"].get("cost")
        if raw_cost is None:
            raise RuntimeError(f"Job {group_result['job_id']} did not report a final cost; refusing to assert zero cost.")
        job_costs.append(float(raw_cost))

    payload = {
        **base_payload,
        "execution_started_at_utc": execution_started_at,
        "execution_completed_at_utc": execution_completed_at,
        "group_results": group_results,
        "energy": energy_summary,
        "cost": {
            "total_job_cost_credits": sum(job_costs),
            "all_job_costs_zero": all(cost == ZERO_CREDITS for cost in job_costs),
            "pre_submission_estimate_credits": validation["cost_estimate_at_requested_shots"].get(
                "estimatedCost"
            ),
            "currency_note": "qBraid credits; one credit is one cent USD according to qbraid-core schema documentation.",
        },
    }
    write_json_sanitized(arguments.output, payload, api_key)
    print(json.dumps({"energy": energy_summary, "cost": payload["cost"], "job_count": len(group_results)}, indent=2, sort_keys=True))
    print(f"wrote {arguments.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
