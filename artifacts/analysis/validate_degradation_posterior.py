"""Validate the Bayesian degradation pipeline on the real extracted toughness data.

Inputs: data/material_state/fracture_toughness_*.csv (hydrogen concentration in wppm,
K_IHE in MPa*sqrt(m)). Output: posterior summaries + non-identifiability assessment.
"""
import sys
sys.path.insert(0, "src")

import numpy as np
import pandas as pd

from material_state import DegradationLaw

RESULTS = {}

for label, path in [
    ("X65_modern", "data/material_state/fracture_toughness_X65_modern_N-C1.csv"),
    ("X52_vintage", "data/material_state/fracture_toughness_X52_vintage_AO-C1.csv"),
]:
    frame = pd.read_csv(path)
    conc = pd.to_numeric(frame["C_H_wppm"].astype(str).str.extract(r"^([\d.]+)")[0], errors="coerce").to_numpy(dtype=float)
    toughness = frame["K_IHE_MPa_sqrtm"].to_numpy(dtype=float)
    valid = ~(np.isnan(conc) | np.isnan(toughness))
    conc, toughness = conc[valid], toughness[valid]
    k0 = float(toughness[conc == 0.0].mean())
    ratio = toughness / k0
    # measurement scatter estimate from replicate spread at low concentration
    uncharged = toughness[conc == 0.0]
    # DERIVED: sample standard deviation of the uncharged replicates (only two per steel,
    # so this scatter estimate is itself poorly constrained)
    replicate_scatter = float(np.std(uncharged, ddof=1) / k0)
    uncertainty = np.full_like(ratio, replicate_scatter)
    law = DegradationLaw(k0=k0, label=label)
    posterior = law.fit_posterior(conc, ratio, uncertainty, num_samples=15000, burn_in=5000, seed=7)
    xi_samples, eta_samples, b_samples = posterior["samples"].T
    band = law.posterior_predictive_band(
        posterior["samples"][::20], np.linspace(0, conc.max(), 100)
    )
    xi_p5, xi_p95 = np.percentile(xi_samples, [5, 95])
    # honest metric: fraction of posterior within 5% of the declared bound edges
    b_lo, b_hi = law.b_bounds
    edge_lo = b_lo + 0.05 * (b_hi - b_lo)
    edge_hi = b_hi - 0.05 * (b_hi - b_lo)
    at_bound = float(np.mean((b_samples > edge_hi) | (b_samples < edge_lo)))
    RESULTS[label] = {
        "k0_mpa_sqrtm": round(k0, 1),
        "replicate_scatter": round(replicate_scatter, 4),
        "acceptance": round(posterior["acceptance_rate"], 3),
        "xi_90ci": [round(float(xi_p5), 2), round(float(xi_p95), 2)],
        "xi_median": round(float(np.median(xi_samples)), 2),
        "b_fraction_near_bounds": round(at_bound, 2),
        "band_width_at_1wppm": round(float(band["upper"][66] - band["lower"][66]), 3),
    }

print("== Bayesian degradation-law validation on real data ==")
for label, summary in RESULTS.items():
    print(f"\n{label}: K0={summary['k0_mpa_sqrtm']} MPa.sqrt(m), acceptance={summary['acceptance']}, scatter={summary['replicate_scatter']}")
    print(f"  residual toughness fraction xi: median {summary['xi_median']}, 90% CI {summary['xi_90ci']}")
    print(f"  shape param b near bounds in {summary['b_fraction_near_bounds']*100:.0f}% of samples")
    print(f"  posterior band width at ~1 wppm: {summary['band_width_at_1wppm']} (toughness ratio)")
