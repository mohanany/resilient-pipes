"""Stage 3: method uncertainty on E_b -> uncertainty in K_IH and allowable blend.

    python scripts/run_integrity.py [--eb 0.47]

Reads results/chemistry.json, writes results/integrity.json and figures/*.png.

The cluster binding energies are NOT trap energies. What carries over is the
*spread* between classical methods on the same Fe-H bond, used as a realistic
error bar on a trap energy computed with those methods. The nominal trap
energy (--eb) is an assumption to be replaced by the embedded calculation in
the roadmap.
"""
from __future__ import annotations

import argparse, json, sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from qpipe import trapping as tr  # noqa: E402

RES, FIG = ROOT / "results", ROOT / "figures"
FIG.mkdir(exist_ok=True)

# reference palette (light mode), fixed order
BLUE, ORANGE, AQUA, YELLOW, VIOLET = "#257de0", "#f47230", "#00b894", "#f2a600", "#6a4ce2"
CRIT, INK, INK2, GRID, AXIS = "#dc3c3d", "#191919", "#666666", "#e7e7e7", "#c2c2c2"
CHEM_ACC_EV = 0.0016 * 27.211386

plt.rcParams.update({
    "font.size": 11, "axes.edgecolor": AXIS, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.6, "axes.spines.top": False,
    "axes.spines.right": False, "axes.titlecolor": INK, "axes.titlesize": 12,
    "axes.titleweight": "bold", "legend.frameon": False, "figure.dpi": 150,
})


def main(eb_nominal: float):
    chem = json.loads((RES / "chemistry.json").read_text())
    sp = tr.SteelParams()
    bind = chem["binding_ev"]
    dft = {k: v for k, v in bind.items() if k not in ("ROHF", "UCCSD(T)")}
    dft_vals = np.array(list(dft.values()))
    sigma_dft = float(dft_vals.std(ddof=1))
    range_dft = float(dft_vals.max() - dft_vals.min())

    blends = np.linspace(0, 1, 201)
    bands = {
        "DFT spread on cluster (upper bound)": sigma_dft,
        "Typical differential DFT error (assumed)": 0.10,
        "Chemical accuracy (quantum target)": CHEM_ACC_EV,
    }
    rng = np.random.default_rng(0)
    out = {"E_b_nominal": eb_nominal, "sigma_dft_ev": sigma_dft,
           "range_dft_ev": range_dft, "chem_acc_ev": CHEM_ACC_EV,
           "params": sp.__dict__, "cases": {}}
    for name, s in bands.items():
        samples = rng.normal(eb_nominal, s, 2000)
        K20, fmax = tr.propagate(samples, 0.20, sp)
        out["cases"][name] = {
            "sigma_ev": s,
            "K_IH_at_20pct_p5_p50_p95": np.percentile(K20, [5, 50, 95]).round(1).tolist(),
            "max_blend_p5_p50_p95": np.percentile(fmax, [5, 50, 95]).round(3).tolist(),
            "P_fail_B3112_at_20pct": float((K20 < sp.K_min_B3112).mean()),
        }
    sig_req, dK = tr.required_accuracy(eb_nominal, 0.20, 5.0, sp)
    out["required_sigma_ev_for_5MPa"] = sig_req
    out["dK_dEb_at_20pct"] = dK
    out["K_IH_nominal_vs_blend"] = {f"{b:.2f}": float(tr.k_ih(eb_nominal, b, sp))
                                    for b in [0.05, 0.1, 0.2, 0.3, 0.5, 1.0]}
    (RES / "integrity.json").write_text(json.dumps(out, indent=1))

    # ---------- Figure 1: classical methods disagree --------------------
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    names = list(bind.keys())
    vals = [bind[n] for n in names]
    cols = [BLUE if n in dft else INK2 for n in names]
    y = np.arange(len(names))
    ax.barh(y, vals, color=cols, height=0.55)
    ax.set_yticks(y, names)
    ax.invert_yaxis()
    ax.axvline(0, color=AXIS, lw=1)
    for yi, v in zip(y, vals):
        ax.text(v + (0.03 if v >= 0 else -0.03), yi, f"{v:.2f}", va="center",
                ha="left" if v >= 0 else "right", color=INK, fontsize=9)
    ax.set_xlabel("Fe–H binding energy on Fe₂H cluster (eV)\n"
                  "blue: DFT    grey: single-reference wavefunction (spin-contaminated)")
    ax.set_title(f"Six DFT functionals span {range_dft:.2f} eV on one Fe–H bond")
    ax.grid(axis="y", visible=False)
    fig.tight_layout(); fig.savefig(FIG / "fig1_method_spread.png"); plt.close(fig)

    # ---------- Figure 2: K_IH vs blend, with uncertainty bands ---------
    fig, ax = plt.subplots(figsize=(7.0, 4.8))
    # nested opaque tints (widest first) so bands do not mix colours
    for (name, s), c in zip(bands.items(), ["#fcd3bd", "#b3ece0", "#fde3a6"]):
        lo = tr.k_ih(eb_nominal + s, blends, sp)  # stronger trap -> lower K
        hi = tr.k_ih(eb_nominal - s, blends, sp)
        ax.fill_between(blends * 100, lo, hi, color=c, lw=0, label=f"{name}: ±{s:.2f} eV")
    ax.plot(blends * 100, tr.k_ih(eb_nominal, blends, sp), color=BLUE, lw=2,
            label=f"Nominal trap, E_b = {eb_nominal:.2f} eV")
    ax.axhline(sp.K_min_B3112, color=CRIT, lw=1.2, ls="--")
    ax.text(99, sp.K_min_B3112 + 2, "ASME B31.12 Option B min. 55 MPa√m",
            ha="right", color=INK, fontsize=9)
    ax.set_xlabel(f"H₂ blend (% of {sp.line_pressure:.0f} MPa line pressure)")
    ax.set_ylabel("Predicted K_IH (MPa√m)")
    ax.set_ylim(0, sp.K_air * 1.05)
    ax.set_title("Same steel, same blend: the answer depends on E_b accuracy")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=2, fontsize=8.5)
    fig.tight_layout(); fig.savefig(FIG / "fig2_kih_vs_blend.png"); plt.close(fig)

    # ---------- Figure 3: sensitivity of K_IH to E_b --------------------
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    E = np.linspace(0.2, 0.7, 400)
    for b, c in zip([0.05, 0.2, 1.0], [BLUE, ORANGE, VIOLET]):
        ax.plot(E, tr.k_ih(E, b, sp), color=c, lw=2, label=f"{int(b*100)}% H₂")
    ax.axhline(sp.K_min_B3112, color=CRIT, lw=1.2, ls="--")
    ax.axvspan(eb_nominal - 0.10, eb_nominal + 0.10, color="#b3ece0", lw=0, zorder=0)
    ax.axvspan(eb_nominal - CHEM_ACC_EV, eb_nominal + CHEM_ACC_EV, color="#fde3a6", lw=0, zorder=0)
    ax.text(eb_nominal - 0.072, 42, "±0.10 eV", ha="center", color=INK2, fontsize=8.5)
    ax.text(eb_nominal, 42, "±0.04 eV", ha="center", color=INK2, fontsize=8.5)
    ax.set_ylim(35, sp.K_air * 1.05)
    ax.set_xlabel("Trap binding energy E_b (eV)")
    ax.set_ylabel("Predicted K_IH (MPa√m)")
    ax.set_title("A 0.1 eV error moves K_IH across the code limit")
    ax.legend(loc="upper right", fontsize=9)
    fig.tight_layout(); fig.savefig(FIG / "fig3_kih_vs_eb.png"); plt.close(fig)

    # ---------- Figure 4: classical wall vs quantum cost ----------------
    scan, res = chem["casci_scan"], chem["resources"]
    fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.6))
    ax = axs[0]
    n = [s["ncas"] for s in scan]
    ax.semilogy(n, [s["n_det"] for s in scan], "o-", color=BLUE, lw=2, ms=7, label="computed")
    nn = np.arange(n[0], 41, 2)
    from math import comb
    ns = chem["spin_2S"]["Fe2H"]
    ext = [comb(k, (k - ns) // 2 + ns) * comb(k, (k - ns) // 2) for k in nn]
    ax.semilogy(nn, ext, ":", color=BLUE, lw=1.5, label="exact (FCI) cost, extrapolated")
    ax.set_xlabel("Active orbitals"); ax.set_ylabel("Determinants (exact CASCI)")
    ax.set_title("Exact classical: combinatorial")
    ax.legend(fontsize=8.5)
    ax = axs[1]
    m = [r["n_orb"] for r in res]
    ax.semilogy(m, [r["toffoli"] for r in res], "o-", color=ORANGE, lw=2, ms=7)
    for r in res:
        ax.annotate(f"{r['logical_qubits']} LQ", (r["n_orb"], r["toffoli"]),
                    textcoords="offset points", xytext=(4, -12), fontsize=8, color=INK2)
    ax.set_xlabel("Active orbitals"); ax.set_ylabel("Toffoli gates (DF-QPE, 1.6 mHa)")
    ax.set_title("Fault-tolerant quantum: polynomial")
    fig.tight_layout(); fig.savefig(FIG / "fig4_scaling.png"); plt.close(fig)

    # ---------- Figure 5: VQE convergence --------------------------------
    v = chem["vqe"]
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    h = np.maximum(np.minimum.accumulate(np.array(v["history_mha_vs_exact"])), 1e-4)
    ax.semilogy(np.arange(len(h)) * 10, h, color=BLUE, lw=2)
    ax.axhline(1.6, color=CRIT, lw=1.2, ls="--")
    ax.text(len(h) * 10, 1.9, "chemical accuracy", ha="right", color=INK, fontsize=9)
    ax.set_xlabel("Energy evaluations"); ax.set_ylabel("Best VQE − exact (mHa)")
    ax.set_title(f"UCCSD-VQE, {v['n_qubits']} qubits: {v['vqe_error_mha']:.3f} mHa from exact")
    fig.tight_layout(); fig.savefig(FIG / "fig5_vqe.png"); plt.close(fig)

    print(json.dumps({k: out[k] for k in ("sigma_dft_ev", "range_dft_ev",
                      "required_sigma_ev_for_5MPa", "cases")}, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--eb", type=float, default=0.47,
                    help="nominal trap binding energy (eV), assumption")
    main(ap.parse_args().eb)
