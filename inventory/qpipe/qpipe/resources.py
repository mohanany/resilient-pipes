"""Fault-tolerant resource estimates (double-factorised qubitisation).

Uses OpenFermion's implementation of the von Burg et al. (2021) DF cost model
to estimate logical qubits and Toffoli gates for phase estimation of the
active-space Hamiltonian to chemical accuracy (1.6 mHa), as a function of
active-space size. These are the numbers behind the "route to advantage"
argument: the classical exact cost grows combinatorially, the quantum cost
polynomially.
"""
from __future__ import annotations

import numpy as np
from openfermion.resource_estimates import df

CHEM_ACC = 0.0016  # Hartree


def df_lambda(h1: np.ndarray, eri: np.ndarray, df_factors: np.ndarray) -> float:
    # identical to openfermion.resource_estimates.df.compute_lambda, but takes
    # active-space integrals directly instead of a full mean-field object
    T = h1 - 0.5 * np.einsum("illj->ij", eri) + np.einsum("llij->ij", eri)
    lam_T = np.sum(np.abs(np.linalg.eigvalsh(T)))
    lam_F = sum(0.25 * np.sum(np.abs(np.linalg.eigvalsh(df_factors[:, :, k]))) ** 2
                for k in range(df_factors.shape[2]))
    return float(lam_T + lam_F)


def df_cost(h1, eri, thresh: float = 1e-3, dE: float = CHEM_ACC,
            chi: int = 10, beta: int = 20) -> dict:
    n = h1.shape[0]
    _, factors, L, Lxi = df.factorize(eri, thresh=thresh)
    lam = df_lambda(h1, eri, factors)
    stps = df.compute_cost(2 * n, lam, dE, L=L, Lxi=Lxi, chi=chi, beta=beta, stps=20000)[0]
    _, toffoli, qubits = df.compute_cost(2 * n, lam, dE, L=L, Lxi=Lxi, chi=chi,
                                         beta=beta, stps=stps)
    return {"n_orb": n, "lambda": lam, "L": int(L), "Lxi": int(Lxi),
            "toffoli": int(toffoli), "logical_qubits": int(qubits)}


def fit_power_law(x, y):
    """y = c * x**p  ->  (c, p)"""
    p, logc = np.polyfit(np.log(x), np.log(y), 1)
    return float(np.exp(logc)), float(p)
