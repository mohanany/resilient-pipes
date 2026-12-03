"""Electronic-structure layer: H at an Fe trap site (cluster proxy).

Model: H bridging two Fe atoms at the bcc nearest-neighbour distance
(a*sqrt(3)/2, a from Materials Project). This is a deliberately small proxy
for an Fe trap site. It is NOT a quantitative trap-energy model; its job is to
(1) expose how much classical methods disagree on Fe-H binding, and
(2) supply active-space Hamiltonians for the quantum solver and for
    fault-tolerant resource estimates.

Binding energy convention (eV, positive = bound):
    E_bind = E(Fe2) + 1/2 E(H2) - E(Fe2H)
"""
from __future__ import annotations

import numpy as np
from pyscf import gto, scf, dft, mcscf, cc, ao2mo, lib

HARTREE_TO_EV = 27.211386245988
BCC_FE_A = 2.866  # Angstrom; overridden by Materials Project value if available

# Ground-state spin (2S) of each species, from a PBE spin scan (see README)
SPIN = {"Fe2H": 7, "Fe2": 6, "H2": 0}

lib.num_threads(None)


def fe_fe_distance(a: float = BCC_FE_A) -> float:
    return a * np.sqrt(3) / 2


def build_mol(species: str, a: float = BCC_FE_A, h_height: float = 1.10,
              basis: str = "def2-svp") -> gto.Mole:
    d = fe_fe_distance(a)
    if species == "Fe2H":
        atom = f"Fe 0 0 0; Fe {d:.6f} 0 0; H {d/2:.6f} {h_height:.6f} 0"
    elif species == "Fe2":
        atom = f"Fe 0 0 0; Fe {d:.6f} 0 0"
    elif species == "H2":
        atom = "H 0 0 0; H 0 0 0.7414"
    else:
        raise ValueError(species)
    return gto.M(atom=atom, basis=basis, spin=SPIN[species], verbose=0)


def _converge(mf, max_cycle=300):
    mf.max_cycle = max_cycle
    mf.conv_tol = 1e-9
    mf.kernel()
    if not mf.converged:  # fall back to second-order solver
        mf = mf.newton()
        mf.kernel()
    if not mf.converged:
        raise RuntimeError(f"SCF did not converge for {mf.mol.atom}")
    return mf


def _stabilize(mf, dm0=None, rounds: int = 6):
    """Converge, then follow internal instabilities until the solution is a
    local minimum. Open-shell Fe clusters have many SCF solutions; without
    this, UHF/UKS frequently land on excited states (UHF above ROHF)."""
    mf.max_cycle, mf.conv_tol = 300, 1e-9
    mf.kernel(dm0)
    if not mf.converged:
        mf = mf.newton(); mf.kernel(dm0)

    def snap():
        return {k: np.copy(getattr(mf, k)) for k in ("mo_coeff", "mo_occ", "mo_energy")} | \
               {"e_tot": float(mf.e_tot), "converged": mf.converged}

    best, stable = snap(), False
    for _ in range(rounds):
        res = mf.stability(return_status=True)
        mo, stable = res[0], res[len(res) // 2]
        if stable:
            break
        mf.kernel(mf.make_rdm1(mo, mf.mo_occ))
        if mf.converged and mf.e_tot < best["e_tot"] - 1e-8:
            best = snap()
        else:   # instability step did not lower the energy: stop there
            break
    for k, v in best.items():       # always return the lowest solution found
        setattr(mf, k, v)
    if not mf.converged:
        raise RuntimeError("SCF did not converge")
    mf.stable_solution = bool(stable)
    return mf


_ROHF_CACHE: dict = {}


def _rohf_guess(mol):
    key = (mol.atom, mol.basis, mol.spin)
    if key not in _ROHF_CACHE:
        _ROHF_CACHE[key] = rohf(mol)
    return _ROHF_CACHE[key].make_rdm1()


def dft_energy(mol: gto.Mole, xc: str) -> float:
    mf = dft.UKS(mol)
    mf.xc = xc
    mf.grids.level = 3
    return float(_stabilize(mf, _rohf_guess(mol)).e_tot)


def rohf(mol: gto.Mole) -> scf.hf.SCF:
    """ROHF with orbitals reordered as [docc | somo | virtual] (energy-sorted
    within each block). PySCF can interleave SOMOs and virtuals by energy,
    which would break index-based active-space selection."""
    mf = _stabilize(scf.ROHF(mol))
    order = np.lexsort((mf.mo_energy, -mf.mo_occ))
    mf.mo_coeff = mf.mo_coeff[:, order]
    mf.mo_occ = mf.mo_occ[order]
    mf.mo_energy = mf.mo_energy[order]
    return mf


def uccsd_t(mol: gto.Mole) -> float:
    mf = _stabilize(scf.UHF(mol), _rohf_guess(mol))
    if mol.nelectron <= 2:
        mycc = cc.UCCSD(mf).run()
        return float(mycc.e_tot)
    mycc = cc.UCCSD(mf, frozen=_n_frozen_core(mol)).run(max_cycle=200)
    return float(mycc.e_tot + mycc.ccsd_t())


def _n_frozen_core(mol) -> int:
    # freeze Fe 1s2s2p3s3p (9 spatial orbitals per Fe)
    return 9 * sum(1 for i in range(mol.natm) if mol.atom_symbol(i) == "Fe")


def binding_energy_ev(e_fe2h: float, e_fe2: float, e_h2: float) -> float:
    return (e_fe2 + 0.5 * e_h2 - e_fe2h) * HARTREE_TO_EV


# ---------------------------------------------------------------------------
# Active spaces
# ---------------------------------------------------------------------------
def orbital_partition(mf):
    na, nb = mf.mol.nelec
    return {"ndocc": nb, "nsomo": na - nb, "nmo": mf.mo_coeff.shape[1]}


def casci_energy(mf, ncas: int) -> tuple[float, int]:
    """CASCI on ROHF orbitals; active = all SOMOs + equal docc/virtual shells.

    Returns (energy, FCI determinant count).
    """
    p = orbital_partition(mf)
    nd = (ncas - p["nsomo"]) // 2
    nact_a, nact_b = nd + p["nsomo"], nd
    mc = mcscf.CASCI(mf, ncas, (nact_a, nact_b))
    mc.fcisolver.max_cycle = 500
    mc.fcisolver.conv_tol = 1e-9
    e = mc.kernel()[0]
    from math import comb
    return float(e), comb(ncas, nact_a) * comb(ncas, nact_b)


def cas_hamiltonian(mf, ncas: int):
    """Spin-restricted CAS Hamiltonian (h1, eri chemist notation, ecore)
    with all SOMOs inside the active space. Used for resource estimates."""
    p = orbital_partition(mf)
    nd = (ncas - p["nsomo"]) // 2
    mc = mcscf.CASCI(mf, ncas, (nd + p["nsomo"], nd))
    h1, ecore = mc.get_h1eff()
    eri = ao2mo.restore(1, mc.get_h2eff(), ncas)
    return h1, eri, ecore


def frozen_somo_hamiltonian(mf, n_docc_act: int, n_virt_act: int):
    """Small active space for near-term quantum solvers.

    Active orbitals = top `n_docc_act` doubly-occupied + lowest `n_virt_act`
    virtual ROHF orbitals (the Fe-H bonding/antibonding manifold).
    Remaining doubly occupied orbitals are a closed-shell core; the high-spin
    SOMOs are frozen as an all-alpha open-shell core. That produces
    spin-dependent effective one-body integrals (h1_alpha != h1_beta).

    Returns dict with h1a, h1b, eri (chemist, spatial), ecore, nelec, norb.
    The Hartree-Fock state of this Hamiltonian reproduces E(ROHF) exactly,
    which `tests` check.
    """
    mol = mf.mol
    C = mf.mo_coeff
    p = orbital_partition(mf)
    nd, ns = p["ndocc"], p["nsomo"]
    core = list(range(0, nd - n_docc_act))
    act = list(range(nd - n_docc_act, nd)) + list(range(nd + ns, nd + ns + n_virt_act))
    somo = list(range(nd, nd + ns))

    hcore = mf.get_hcore()
    Dc = 2.0 * C[:, core] @ C[:, core].T
    Ds = C[:, somo] @ C[:, somo].T
    Jc, Kc = mf.get_jk(mol, Dc)
    Js, Ks = mf.get_jk(mol, Ds)

    vc = Jc - 0.5 * Kc
    h_a = hcore + vc + Js - Ks
    h_b = hcore + vc + Js

    ecore = (mol.energy_nuc()
             + np.einsum("ij,ji", Dc, hcore + 0.5 * vc)
             + np.einsum("ij,ji", Ds, hcore + vc + 0.5 * (Js - Ks)))

    Ca = C[:, act]
    h1a = Ca.T @ h_a @ Ca
    h1b = Ca.T @ h_b @ Ca
    eri = ao2mo.restore(1, ao2mo.kernel(mol, Ca), len(act))
    return {"h1a": h1a, "h1b": h1b, "eri": eri, "ecore": float(ecore),
            "nelec": (n_docc_act, n_docc_act), "norb": len(act)}


def scf_diagnostics(mol) -> dict:
    """<S^2> of the stability-followed UHF solution vs the pure-spin value."""
    mf = _stabilize(scf.UHF(mol), _rohf_guess(mol))
    s = mol.spin / 2
    return {"e_uhf": float(mf.e_tot), "S2": float(mf.spin_square()[0]),
            "S2_exact": s * (s + 1), "stable": mf.stable_solution}
