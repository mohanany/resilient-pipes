"""Stage 1+2: electronic structure, VQE, resource estimates -> results/*.json

Slow part is DFT on Fe2H/Fe2 (~1-3 min per functional per species on 2 cores).
Every calculation is cached in results/chem_cache.json, so re-runs are cheap.

    python scripts/run_chemistry.py [--fast]
"""
from __future__ import annotations

import argparse, json, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from qpipe import chem, quantum, resources  # noqa: E402

RES = ROOT / "results"
RES.mkdir(exist_ok=True)
CACHE = RES / "chem_cache.json"
FUNCTIONALS = ["pbe", "blyp", "tpss", "r2scan", "b3lyp", "pbe0"]


def load_cache():
    return json.loads(CACHE.read_text()) if CACHE.exists() else {}


def cached(cache, key, fn):
    if key not in cache:
        t = time.time()
        cache[key] = fn()
        CACHE.write_text(json.dumps(cache, indent=1))
        print(f"  {key}: {cache[key]:.6f}  ({time.time()-t:.0f}s)", flush=True)
    return cache[key]


def lattice_a():
    mp = RES / "materials_project.json"
    if mp.exists():
        return json.loads(mp.read_text()).get("Fe_bcc_a", chem.BCC_FE_A)
    return chem.BCC_FE_A


def main(fast: bool):
    a = lattice_a()
    cache = load_cache()
    mols = {s: chem.build_mol(s, a=a) for s in ("Fe2H", "Fe2", "H2")}
    out = {"lattice_a": a, "fe_fe": chem.fe_fe_distance(a), "spin_2S": chem.SPIN}

    # --- classical methods: how much do they disagree on Fe-H binding? ----
    funcs = FUNCTIONALS[:2] if fast else FUNCTIONALS
    bind = {}
    for xc in funcs:
        e = {s: cached(cache, f"{s}|{xc}|{a}", lambda m=m, xc=xc: chem.dft_energy(m, xc))
             for s, m in mols.items()}
        bind[xc.upper()] = chem.binding_energy_ev(e["Fe2H"], e["Fe2"], e["H2"])
    e = {s: cached(cache, f"{s}|rohf|{a}", lambda m=m: float(chem.rohf(m).e_tot))
         for s, m in mols.items()}
    bind["ROHF"] = chem.binding_energy_ev(e["Fe2H"], e["Fe2"], e["H2"])
    if not fast:
        e = {s: cached(cache, f"{s}|uccsd(t)|{a}", lambda m=m: chem.uccsd_t(m))
             for s, m in mols.items()}
        bind["UCCSD(T)"] = chem.binding_energy_ev(e["Fe2H"], e["Fe2"], e["H2"])
    out["binding_ev"] = bind
    if not fast:
        out["uhf_diagnostics"] = {s: chem.scf_diagnostics(m) for s, m in mols.items() if s != "H2"}
        print("  UHF diagnostics:", out["uhf_diagnostics"], flush=True)

    # --- active-space convergence (why we need big active spaces) ---------
    mf = chem.rohf(mols["Fe2H"])
    scan = []
    for n in ([8, 10, 12] if fast else [8, 10, 12, 14]):
        t = time.time()
        en, ndet = chem.casci_energy(mf, n)
        scan.append({"ncas": n, "e_corr_mha": (en - mf.e_tot) * 1e3, "n_det": ndet,
                     "seconds": time.time() - t})
        print(f"  CASCI({n}) Ecorr={scan[-1]['e_corr_mha']:.2f} mHa  dets={ndet}", flush=True)
    out["casci_scan"] = scan

    # --- near-term quantum solver: VQE on 8-qubit active space ------------
    ham = chem.frozen_somo_hamiltonian(mf, 2, 2)
    op = quantum.qubit_hamiltonian(ham)
    ex = quantum.exact_energy(op, ham["norb"], ham["nelec"])
    r = quantum.vqe(op, ham["norb"], ham["nelec"])
    out["vqe"] = {k: r[k] for k in ("n_qubits", "n_params", "n_paulis", "n_evals")}
    out["vqe"].update({
        "e_rohf": mf.e_tot, "e_hf_active": r["e_hf"] + ham["ecore"],
        "e_exact_active": ex + ham["ecore"], "e_vqe": r["e_vqe"] + ham["ecore"],
        "vqe_error_mha": (r["e_vqe"] - ex) * 1e3,
        "corr_recovered_pct": 100 * (r["e_vqe"] - r["e_hf"]) / (ex - r["e_hf"]),
        "history_mha_vs_exact": [(h - ex) * 1e3 for h in r["history"][::10]],
        "theta": r["theta"],
    })
    print(f"  VQE err = {out['vqe']['vqe_error_mha']:.4f} mHa on {r['n_qubits']} qubits", flush=True)
    from qiskit import qpy
    with open(RES / "vqe_ansatz.qpy", "wb") as f:
        qpy.dump(r["circuit"], f)
    (RES / "vqe_hamiltonian.json").write_text(json.dumps(
        {"paulis": [[p, [c.real, c.imag]] for p, c in op.to_list()], "ecore": ham["ecore"]}))

    # --- fault-tolerant resource estimates vs active-space size -----------
    est = []
    for n in [10, 20, 30, 40, 50, 60]:
        part = chem.orbital_partition(mf)
        if (n - part["nsomo"]) // 2 > part["ndocc"] or n > part["nmo"]:
            break
        h1, eri, _ = chem.cas_hamiltonian(mf, n)
        est.append(resources.df_cost(h1, eri))
        print(f"  DF n={n}: lambda={est[-1]['lambda']:.1f} Toffoli={est[-1]['toffoli']:.2e}"
              f" qubits={est[-1]['logical_qubits']}", flush=True)
    out["resources"] = est

    (RES / "chemistry.json").write_text(json.dumps(out, indent=1))
    print("wrote results/chemistry.json")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fast", action="store_true", help="2 functionals, no CCSD(T)")
    main(ap.parse_args().fast)
