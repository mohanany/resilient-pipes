"""First degradation-law fit: K_IHE vs lattice hydrogen concentration.

Model (Mandal et al. form, as used in phase-field HE literature):
    K(C) / K(0) = xi + (1 - xi) * exp(-eta * C^b)

Fitted to modern X65 data (Metals 15(1):29, 2025). Vintage X52 shown separately
as a contrast case. Bootstrap resampling gives uncertainty bands.
This is a scoping fit to test data sufficiency, NOT a calibrated product.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import curve_fit

DATA = Path(__file__).resolve().parents[2] / "data" / "material_state"
OUT = Path(__file__).parent / "degradation_fit_results.json"


def mandal(c, xi, eta, b):
    return xi + (1.0 - xi) * np.exp(-eta * np.power(c, b))


def load_grade(file):
    table = pd.read_csv(DATA / file)
    conc, tough = [], []
    for _, row in table.iterrows():
        raw = str(row["C_H_wppm"])
        c = 0.0 if "Uncharged" in raw else float(raw)
        conc.append(c)
        tough.append(float(row["K_IHE_MPa_sqrtm"]))
    return np.array(conc), np.array(tough)


def fit_grade(file):
    conc, tough = load_grade(file)
    k0 = float(np.mean(tough[conc == 0.0]))
    ratio = tough / k0
    mask = conc > 0.0
    x, y = conc[mask], ratio[mask]
    try:
        popt, pcov = curve_fit(mandal, x, y, p0=[0.6, 1.0, 1.0],
                               bounds=([0.0, 0.0, 0.1], [1.0, 50.0, 3.0]), maxfev=20000)
        perr = np.sqrt(np.diag(pcov))
    except Exception as exc:
        return {"file": file, "fit_error": str(exc), "k0": k0}
    # bootstrap
    rng = np.random.default_rng(42)
    boot = []
    for _ in range(2000):
        idx = rng.integers(0, len(x), len(x))
        try:
            pb, _ = curve_fit(mandal, x[idx], y[idx], p0=popt,
                              bounds=([0.0, 0.0, 0.1], [1.0, 50.0, 3.0]), maxfev=20000)
            boot.append(pb)
        except Exception:
            pass
    boot = np.array(boot)
    resid = y - mandal(x, *popt)
    return {
        "file": file, "k0_mean_uncharged": k0,
        "xi": float(popt[0]), "eta": float(popt[1]), "b": float(popt[2]),
        "param_stderr": perr.tolist(),
        "bootstrap_median": np.median(boot, axis=0).tolist() if len(boot) else None,
        "bootstrap_p5_p95": (np.percentile(boot, 5, axis=0).tolist(),
                             np.percentile(boot, 95, axis=0).tolist()) if len(boot) else None,
        "rmse_ratio": float(np.sqrt(np.mean(resid**2))),
        "n_points": int(len(x)),
        "n_bootstrap_success": int(len(boot)),
        "points": {"C_wppm": x.tolist(), "K_ratio": y.tolist()},
    }


results = {
    "X65_modern": fit_grade("fracture_toughness_X65_modern_N-C1.csv"),
    "X52_vintage": fit_grade("fracture_toughness_X52_vintage_AO-C1.csv"),
}
OUT.write_text(json.dumps(results, indent=2))
for grade, res in results.items():
    print(f"== {grade} ==")
    if "fit_error" in res:
        print("fit failed:", res["fit_error"], "| K0 =", res["k0"])
        continue
    print(f"K0={res['k0_mean_uncharged']:.1f}  xi={res['xi']:.3f} eta={res['eta']:.3f} b={res['b']:.3f}  rmse={res['rmse_ratio']:.3f}  boot={res['n_bootstrap_success']}")
    if res["bootstrap_p5_p95"]:
        print("  p5 :", [round(v,3) for v in res["bootstrap_p5_p95"][0]])
        print("  p95:", [round(v,3) for v in res["bootstrap_p5_p95"][1]])
