"""Quantum solver layer: map active-space Hamiltonian to qubits, run VQE.

Runs on a local statevector by default. `qbraid_run.py` in scripts/ shows how
to send the optimised circuit to a qBraid device for sampling.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import minimize
from scipy.sparse.linalg import eigsh

from qiskit.quantum_info import SparsePauliOp, Statevector
from qiskit_nature.second_q.hamiltonians import ElectronicEnergy
from qiskit_nature.second_q.mappers import JordanWignerMapper
from qiskit_nature.second_q.circuit.library import HartreeFock, UCCSD


def qubit_hamiltonian(ham: dict) -> SparsePauliOp:
    """JW-mapped electronic Hamiltonian (without the core constant)."""
    eri = ham["eri"]
    ee = ElectronicEnergy.from_raw_integrals(
        ham["h1a"], eri, h1_b=ham["h1b"], h2_bb=eri, h2_ba=eri)
    return JordanWignerMapper().map(ee.second_q_op()).simplify()


def _sector_indices(norb: int, nelec: tuple[int, int]) -> np.ndarray:
    """Computational-basis indices with the given (n_alpha, n_beta).
    qiskit-nature block ordering: qubits [0, norb) alpha, [norb, 2norb) beta."""
    idx = np.arange(2 ** (2 * norb))
    a = idx & ((1 << norb) - 1)
    b = idx >> norb
    pc = np.vectorize(lambda x: bin(x).count("1"))
    return idx[(pc(a) == nelec[0]) & (pc(b) == nelec[1])]


def exact_energy(op: SparsePauliOp, norb: int, nelec) -> float:
    """Exact ground energy in the correct particle-number sector."""
    H = op.to_matrix(sparse=True).tocsr()
    s = _sector_indices(norb, nelec)
    Hs = H[s][:, s]
    if Hs.shape[0] <= 2000:
        return float(np.linalg.eigvalsh(Hs.toarray()).min().real)
    return float(eigsh(Hs, k=1, which="SA")[0][0].real)


def _excitation_generators(norb, nelec, mapper):
    """Anti-Hermitian generators A_k = T_k - T_k^dagger as sparse matrices,
    in the same order as qiskit-nature's UCCSD excitation list."""
    from qiskit_nature.second_q.operators import FermionicOp
    ansatz = UCCSD(norb, nelec, mapper)
    gens = []
    for occ, vir in ansatz.excitation_list:
        label = " ".join([f"+_{v}" for v in vir] + [f"-_{o}" for o in reversed(occ)])
        T = FermionicOp({label: 1.0}, num_spin_orbitals=2 * norb)
        A = mapper.map(T - T.adjoint()).simplify()
        gens.append(A)
    return ansatz, gens


def uccsd_circuit(norb, nelec, theta):
    """Hardware circuit for prod_k exp(theta_k A_k)|HF>, exactly the state VQE
    optimised. A_k = -i G_k with G_k Hermitian; the Pauli terms of one JW
    excitation generator commute, so each exp(-i theta G_k) is exact."""
    from qiskit import QuantumCircuit
    from qiskit.circuit.library import PauliEvolutionGate
    mapper = JordanWignerMapper()
    _, gens = _excitation_generators(norb, nelec, mapper)
    qc = QuantumCircuit(2 * norb)
    qc.compose(HartreeFock(norb, nelec, mapper), inplace=True)
    for t, A in zip(theta, gens):
        G = (1j * A).simplify()
        qc.append(PauliEvolutionGate(G, time=float(t)), range(2 * norb))
    return qc


def vqe(op: SparsePauliOp, norb: int, nelec, maxiter: int = 500, seed: int = 7):
    """Statevector UCCSD-VQE.

    The disentangled UCCSD state prod_k exp(theta_k A_k)|HF> is evaluated with
    sparse expm_multiply (fast for <= ~14 qubits). `uccsd_circuit` builds the
    identical state as a gate circuit for hardware (scripts/qbraid_run.py).
    """
    from scipy.sparse.linalg import expm_multiply
    mapper = JordanWignerMapper()
    hf = HartreeFock(norb, nelec, mapper)
    psi_hf = Statevector(hf).data
    H = op.to_matrix(sparse=True).tocsr()
    ansatz, gens = _excitation_generators(norb, nelec, mapper)
    gens = [A.to_matrix(sparse=True).tocsc() for A in gens]
    e_hf = float(np.vdot(psi_hf, H @ psi_hf).real)

    def state(theta):
        psi = psi_hf.copy()
        for t, A in zip(theta, gens):
            psi = expm_multiply(t * A, psi)
        return psi

    history = []

    def energy(theta):
        psi = state(theta)
        e = float(np.vdot(psi, H @ psi).real)
        history.append(e)
        return e

    x0 = np.random.default_rng(seed).normal(scale=1e-3, size=len(gens))
    res = minimize(energy, x0, method="L-BFGS-B",
                   options={"maxiter": maxiter, "ftol": 1e-12, "gtol": 1e-7})
    return {"e_hf": e_hf, "e_vqe": float(res.fun), "theta": res.x.tolist(),
            "n_params": len(gens), "n_qubits": op.num_qubits,
            "n_paulis": len(op), "n_evals": len(history), "history": history,
            "circuit": uccsd_circuit(norb, nelec, res.x)}
