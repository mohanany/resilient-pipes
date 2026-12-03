"""Qubit mapping, exact active-space diagonalisation, VQE, and grouped sampling.

The numerical implementation is adapted from the archived qpipe prototype, but
variable names, artifact output, and validation metadata have been rewritten for
this audit. No hardware or paid simulator is used here.
"""
from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

import numpy as np
from scipy.optimize import minimize
from scipy.sparse.linalg import eigsh, expm_multiply

from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import PauliEvolutionGate
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import SparsePauliOp, Statevector
from qiskit_nature.second_q.circuit.library import HartreeFock, UCCSD
from qiskit_nature.second_q.hamiltonians import ElectronicEnergy
from qiskit_nature.second_q.mappers import JordanWignerMapper
from qiskit_nature.second_q.operators import FermionicOp

from .constants import (
    SAMPLER_RANDOM_SEED,
    SHOTS_PER_GROUP,
    TRANSPILER_BASIS_GATES,
    TRANSPILER_OPTIMIZATION_LEVEL,
    VQE_MAXITER,
    VQE_RANDOM_SEED,
)


@dataclass
class VqeResult:
    """Container for the statevector VQE result and its circuit."""

    energy_hartree: float
    hartree_fock_energy_hartree: float
    parameters: list[float]
    number_parameters: int
    number_qubits: int
    number_pauli_terms: int
    number_energy_evaluations: int
    convergence_history_hartree: list[float]
    walltime_seconds: float
    optimizer_result: dict[str, Any]
    circuit: QuantumCircuit


def qubit_hamiltonian(active_space: dict[str, Any]) -> SparsePauliOp:
    """Map the spin-dependent electronic active-space Hamiltonian with Jordan-Wigner.

    PySCF supplies chemist-ordered spatial two-electron integrals. Qiskit
    Nature's ``from_raw_integrals`` detects and converts that ordering. The
    alpha/beta one-body blocks differ because the frozen SOMO core exerts
    exchange only on alpha electrons.
    """
    electronic_energy = ElectronicEnergy.from_raw_integrals(
        active_space["h1a"],
        active_space["eri"],
        h1_b=active_space["h1b"],
        h2_bb=active_space["eri"],
        h2_ba=active_space["eri"],
    )
    return JordanWignerMapper().map(electronic_energy.second_q_op()).simplify()


def _bit_count(indices: np.ndarray) -> np.ndarray:
    """Vectorized population count for computational-basis integer labels."""
    return np.vectorize(lambda value: bin(int(value)).count("1"))(indices)


def particle_sector_indices(number_orbitals: int, number_electrons: tuple[int, int]) -> np.ndarray:
    """Return basis indices with the requested alpha and beta electron counts.

    Qiskit Nature's Jordan-Wigner occupation ordering places alpha spin orbitals
    in the first block and beta spin orbitals in the second block. Integer basis
    labels are little-endian in Qiskit, so bit operations use the same ordering.
    """
    maximum_alpha = (1 << number_orbitals) - 1
    all_indices = np.arange(2 ** (2 * number_orbitals))
    alpha_bits = all_indices & maximum_alpha
    beta_bits = all_indices >> number_orbitals
    alpha_counts = _bit_count(alpha_bits)
    beta_counts = _bit_count(beta_bits)
    return all_indices[
        (alpha_counts == number_electrons[0]) & (beta_counts == number_electrons[1])
    ]


def exact_sector_energy(operator: SparsePauliOp, number_orbitals: int,
                        number_electrons: tuple[int, int]) -> float:
    """Exact ground-state energy in the fixed particle-number sector.

    For the four-orbital active spaces used here the sector is tiny. The sparse
    fallback is retained for slightly larger verification cases without changing
    the method.
    """
    full_matrix = operator.to_matrix(sparse=True).tocsr()
    sector = particle_sector_indices(number_orbitals, number_electrons)
    sector_matrix = full_matrix[sector][:, sector]
    small_dense_limit = 2000  # ASSUMED: dense diagonalisation is faster and more reliable below this dimension.
    if sector_matrix.shape[0] <= small_dense_limit:
        return float(np.linalg.eigvalsh(sector_matrix.toarray()).min().real)
    return float(eigsh(sector_matrix, k=1, which="SA")[0][0].real)


def excitation_generators(number_orbitals: int, number_electrons: tuple[int, int],
                          mapper: JordanWignerMapper):
    """Return qiskit-nature UCCSD anti-Hermitian generators as qubit operators."""
    ansatz = UCCSD(number_orbitals, number_electrons, mapper)
    generators = []
    for occupied, virtual in ansatz.excitation_list:
        excitation_label = " ".join(
            [f"+_{virtual_index}" for virtual_index in virtual]
            + [f"-_{occupied_index}" for occupied_index in reversed(occupied)]
        )
        excitation_operator = FermionicOp(
            {excitation_label: 1.0}, num_spin_orbitals=2 * number_orbitals
        )
        antihermitian = mapper.map(
            excitation_operator - excitation_operator.adjoint()
        ).simplify()
        generators.append(antihermitian)
    return ansatz, generators


def uccsd_hardware_circuit(number_orbitals: int, number_electrons: tuple[int, int],
                           parameters: np.ndarray) -> QuantumCircuit:
    """Build the gate circuit for the same disentangled UCCSD state as the VQE.

    For one JW-mapped excitation generator the Pauli terms commute, so exact
    exponentiation with ``PauliEvolutionGate`` reproduces the sparse-matrix
    exponential used in the statevector optimization.
    """
    mapper = JordanWignerMapper()
    _, generators = excitation_generators(number_orbitals, number_electrons, mapper)
    circuit = QuantumCircuit(2 * number_orbitals)
    circuit.compose(HartreeFock(number_orbitals, number_electrons, mapper), inplace=True)
    for parameter, antihermitian in zip(parameters, generators):
        hermitian_generator = (1j * antihermitian).simplify()
        circuit.append(
            PauliEvolutionGate(hermitian_generator, time=float(parameter)),
            range(2 * number_orbitals),
        )
    return circuit


def run_statevector_uccsd_vqe(operator: SparsePauliOp, number_orbitals: int,
                              number_electrons: tuple[int, int],
                              maxiter: int = VQE_MAXITER,
                              seed: int = VQE_RANDOM_SEED) -> VqeResult:
    """Optimize disentangled UCCSD with exact sparse statevector evolution."""
    start_time = time.perf_counter()
    mapper = JordanWignerMapper()
    hartree_fock_circuit = HartreeFock(number_orbitals, number_electrons, mapper)
    hartree_fock_state = Statevector(hartree_fock_circuit).data
    sparse_hamiltonian = operator.to_matrix(sparse=True).tocsr()
    _, generators = excitation_generators(number_orbitals, number_electrons, mapper)
    sparse_generators = [
        generator.to_matrix(sparse=True).tocsc() for generator in generators
    ]
    hartree_fock_energy = float(
        np.vdot(hartree_fock_state, sparse_hamiltonian @ hartree_fock_state).real
    )

    def build_state(parameters: np.ndarray) -> np.ndarray:
        state = hartree_fock_state.copy()
        for parameter, sparse_generator in zip(parameters, sparse_generators):
            state = expm_multiply(parameter * sparse_generator, state)
        return state

    convergence_history: list[float] = []

    def evaluate_energy(parameters: np.ndarray) -> float:
        state = build_state(parameters)
        energy = float(np.vdot(state, sparse_hamiltonian @ state).real)
        convergence_history.append(energy)
        return energy

    generator_count = len(sparse_generators)
    initial_scale = 1.0e-3  # ASSUMED: small noise breaks exact-zero parameter symmetry without biasing the result.
    initial_parameters = np.random.default_rng(seed).normal(
        scale=initial_scale, size=generator_count
    )
    optimizer_result = minimize(
        evaluate_energy,
        initial_parameters,
        method="L-BFGS-B",
        options={
            "maxiter": maxiter,
            "ftol": 1.0e-12,  # ASSUMED: tight numerical target, far below milli-Hartree reporting precision.
            "gtol": 1.0e-7,   # ASSUMED: tight numerical target inherited from qpipe's verified implementation.
        },
    )
    circuit = uccsd_hardware_circuit(number_orbitals, number_electrons, optimizer_result.x)
    return VqeResult(
        energy_hartree=float(optimizer_result.fun),
        hartree_fock_energy_hartree=hartree_fock_energy,
        parameters=[float(value) for value in optimizer_result.x],
        number_parameters=generator_count,
        number_qubits=int(operator.num_qubits),
        number_pauli_terms=int(len(operator)),
        number_energy_evaluations=len(convergence_history),
        convergence_history_hartree=[float(value) for value in convergence_history],
        walltime_seconds=time.perf_counter() - start_time,
        optimizer_result={
            "success": bool(optimizer_result.success),
            "status": int(optimizer_result.status),
            "message": str(optimizer_result.message),
            "nit": int(optimizer_result.nit),
            "nfev": int(optimizer_result.nfev),
        },
        circuit=circuit,
    )


def measurement_circuits(state_circuit: QuantumCircuit, operator: SparsePauliOp):
    """Construct qubit-wise-commuting measurement groups and rotated circuits."""
    groups = operator.group_commuting(qubit_wise=True)
    circuits = []
    group_bases = []
    for group in groups:
        basis = ["I"] * operator.num_qubits
        for pauli_label in group.paulis.to_labels():
            for qubit_index, pauli_character in enumerate(reversed(pauli_label)):
                if pauli_character != "I":
                    basis[qubit_index] = pauli_character
        measurement_circuit = state_circuit.copy()
        for qubit_index, basis_character in enumerate(basis):
            if basis_character == "X":
                measurement_circuit.h(qubit_index)
            elif basis_character == "Y":
                measurement_circuit.sdg(qubit_index)
                measurement_circuit.h(qubit_index)
        measurement_circuit.measure_all()
        circuits.append(measurement_circuit)
        group_bases.append("".join(reversed(basis)))
    return groups, circuits, group_bases


def sampled_group_energy(group: SparsePauliOp, counts: dict[str, int]) -> float:
    """Reassemble one qubit-wise-commuting group energy from computational counts."""
    total_shots = sum(counts.values())
    group_energy = 0.0
    for pauli_label, coefficient in zip(group.paulis.to_labels(), group.coeffs):
        measured_qubits = [
            qubit_index
            for qubit_index, pauli_character in enumerate(reversed(pauli_label))
            if pauli_character != "I"
        ]
        expectation = 0.0
        for bitstring, count in counts.items():
            compact_bitstring = bitstring.replace(" ", "")[::-1]
            parity = sum(int(compact_bitstring[index]) for index in measured_qubits)
            expectation += count * ((-1) ** parity)
        group_energy += float((coefficient * expectation / total_shots).real)
    return float(group_energy)


def run_grouped_sampler(state_circuit: QuantumCircuit, operator: SparsePauliOp,
                        shots_per_group: int = SHOTS_PER_GROUP,
                        seed: int = SAMPLER_RANDOM_SEED) -> dict[str, Any]:
    """Measure the optimized state with qubit-wise commuting groups.

    The sampler is Qiskit's ideal StatevectorSampler with finite shots. It has
    no device noise; the difference from the exact statevector expectation is
    therefore finite-shot sampling error only.
    """
    start_time = time.perf_counter()
    transpiled_state = transpile(
        state_circuit,
        basis_gates=TRANSPILER_BASIS_GATES,
        optimization_level=TRANSPILER_OPTIMIZATION_LEVEL,
    )
    exact_transpiled_expectation = float(
        Statevector(transpiled_state).expectation_value(operator).real
    )
    groups, circuits, group_bases = measurement_circuits(transpiled_state, operator)
    sampler = StatevectorSampler(seed=seed)
    sampler_result = sampler.run(circuits, shots=shots_per_group).result()
    grouped_results = []
    sampled_total = 0.0
    for group_index, (group, pub_result, basis_label) in enumerate(zip(groups, sampler_result, group_bases)):
        counts = pub_result.data.meas.get_counts()
        energy = sampled_group_energy(group, counts)
        sampled_total += energy
        grouped_results.append({
            "group_index": group_index,
            "basis_label": basis_label,
            "number_terms": int(len(group)),
            "shots": int(sum(counts.values())),
            "sampled_energy_hartree": energy,
        })
    operation_counts = {str(key): int(value) for key, value in transpiled_state.count_ops().items()}
    return {
        "sampler": "qiskit.primitives.StatevectorSampler (ideal finite-shot sampling, no device noise)",
        "shots_per_group": int(shots_per_group),
        "seed": int(seed),
        "number_groups": int(len(groups)),
        "total_group_shots": int(shots_per_group * len(groups)),
        "sampled_operator_energy_hartree": float(sampled_total),
        "exact_statevector_operator_energy_hartree": exact_transpiled_expectation,
        "shot_noise_error_hartree": float(sampled_total - exact_transpiled_expectation),
        "groups": grouped_results,
        "transpiled_depth": int(transpiled_state.depth()),
        "transpiled_operation_counts": operation_counts,
        "transpiled_cx_count": int(operation_counts.get("cx", 0)),
        "walltime_seconds": time.perf_counter() - start_time,
        "transpiled_circuit": transpiled_state,
    }
