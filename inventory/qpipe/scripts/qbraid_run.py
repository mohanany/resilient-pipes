"""Evaluate the optimised VQE state on a qBraid device (or locally).

    python scripts/qbraid_run.py --local                 # exact sampler check
    python scripts/qbraid_run.py --device <qbraid_device_id> --shots 4000

The Hamiltonian is split into qubit-wise commuting groups; each group gets
one measurement circuit (basis rotation + measure). Energy is reassembled
from counts. Uses results/vqe_ansatz.qpy and results/vqe_hamiltonian.json
written by run_chemistry.py.

qBraid: `pip install qbraid` and set QBRAID_API_KEY (or run inside qBraid
Lab). Device IDs are listed by `QbraidProvider().get_devices()`.
The qBraid path has not been run against a live device in this repo yet.
"""
from __future__ import annotations

import argparse, json
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit, qpy, transpile
from qiskit.quantum_info import SparsePauliOp, Statevector

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"


def load():
    with open(RES / "vqe_ansatz.qpy", "rb") as f:
        circ = qpy.load(f)[0]
    h = json.loads((RES / "vqe_hamiltonian.json").read_text())
    op = SparsePauliOp.from_list([(p, complex(*c)) for p, c in h["paulis"]])
    return circ, op, h["ecore"]


def measurement_circuits(state: QuantumCircuit, op: SparsePauliOp):
    groups = op.group_commuting(qubit_wise=True)
    circs = []
    for g in groups:
        basis = ["I"] * op.num_qubits  # basis[q] for qubit q
        for label in g.paulis.to_labels():
            for q, ch in enumerate(reversed(label)):
                if ch != "I":
                    basis[q] = ch
        qc = state.copy()
        for q, b in enumerate(basis):
            if b == "X":
                qc.h(q)
            elif b == "Y":
                qc.sdg(q); qc.h(q)
        qc.measure_all()
        circs.append(qc)
    return groups, circs


def group_energy(group: SparsePauliOp, counts: dict) -> float:
    shots = sum(counts.values())
    e = 0.0
    for label, coeff in zip(group.paulis.to_labels(), group.coeffs):
        mask = [i for i, ch in enumerate(reversed(label)) if ch != "I"]
        val = 0.0
        for bits, c in counts.items():
            bits = bits.replace(" ", "")[::-1]  # bits[q] = qubit q
            val += c * (-1) ** sum(int(bits[q]) for q in mask)
        e += (coeff * val / shots).real
    return float(e)


def run_local(circs, shots):
    from qiskit.primitives import StatevectorSampler
    res = StatevectorSampler().run(circs, shots=shots).result()
    return [r.data.meas.get_counts() for r in res]


def run_qbraid(circs, device_id, shots):
    from qbraid.runtime import QbraidProvider
    device = QbraidProvider().get_device(device_id)
    out = []
    for qc in circs:
        job = device.run(qc, shots=shots)
        out.append(job.result().data.get_counts())
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--device")
    ap.add_argument("--local", action="store_true")
    ap.add_argument("--shots", type=int, default=4000)
    a = ap.parse_args()

    circ, op, ecore = load()
    state = transpile(circ, basis_gates=["rz", "sx", "x", "cx"], optimization_level=2)
    e_exact_state = float(Statevector(state).expectation_value(op).real)
    groups, circs = measurement_circuits(state, op)
    print(f"{op.num_qubits} qubits, {len(op)} Paulis -> {len(groups)} measurement groups; "
          f"circuit depth {state.depth()}, CX count {state.count_ops().get('cx', 0)}")
    counts = run_local(circs, a.shots) if a.local or not a.device else run_qbraid(circs, a.device, a.shots)
    e = sum(group_energy(g, c) for g, c in zip(groups, counts))
    print(f"circuit statevector energy: {e_exact_state + ecore:.6f} Ha")
    print(f"sampled energy ({a.shots} shots/group): {e + ecore:.6f} Ha  "
          f"(diff {1e3 * (e - e_exact_state):+.2f} mHa)")


if __name__ == "__main__":
    main()
