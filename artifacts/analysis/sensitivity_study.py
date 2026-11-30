"""Sensitivity gate: which material-state channel dominates fatigue-life outcome?

Compares fatigue-life outcome of a representative pipe flaw under:
  (a) hydrogen-free toughness posterior
  (b) hydrogen-degraded toughness posterior (X65 at ~1 wppm)
across hydrogen blend levels (HELPR CC2938 fugacity scaling).
"""
import sys
sys.path.insert(0, "src")

import numpy as np
import pandas as pd

from material_state import DegradationLaw
from material_state.fatigue import fatigue_life_distribution, make_hydrogen_growth_model

WALL_M = 12.7e-3
INITIAL_M = 2.0e-3  # 2 mm flaw, ~16% of wall
MEAN_STRESS = 250.0
R_RATIO = 0.5

frame = pd.read_csv("data/material_state/fracture_toughness_X65_modern_N-C1.csv")
conc = pd.to_numeric(frame["C_H_wppm"].astype(str).str.extract(r"^([\d.]+)")[0], errors="coerce").to_numpy(dtype=float)
toughness = frame["K_IHE_MPa_sqrtm"].to_numpy(dtype=float)
valid = ~(np.isnan(conc) | np.isnan(toughness))
conc, toughness = conc[valid], toughness[valid]
k0 = float(toughness[conc == 0.0].mean())
law = DegradationLaw(k0=k0)
posterior = law.fit_posterior(conc, toughness / k0, np.full_like(conc, 0.03),
                              num_samples=10000, burn_in=4000, seed=3)
rng = np.random.default_rng(5)
ratio_samples = np.array([
    law.predict_curve(np.array([1.0]), xi, eta, b)[0]
    for xi, eta, b in posterior["samples"][::100]
])
toughness_h2 = k0 * ratio_samples
toughness_h0 = rng.normal(k0, 2.0, len(toughness_h2))

print(f"scenario: 12.7mm wall, 2mm initial flaw, mean stress {MEAN_STRESS} MPa, R={R_RATIO}")
print(f"{'blend':>8} {'case':>14} {'imm.fail':>9} {'med.life':>10} {'p5':>10} {'surv>1e6':>9}")
for blend in [0.0, 0.25, 1.0]:
    model = make_hydrogen_growth_model(volume_fraction_h2=max(blend, 0.01))
    for case, samples in [("air-toughness", toughness_h0), ("H2-degraded", toughness_h2)]:
        if blend == 0.0 and case == "H2-degraded":
            continue  # no degradation without hydrogen
        result = fatigue_life_distribution(
            samples, model, INITIAL_M, MEAN_STRESS, R_RATIO, WALL_M, max_cycles=1e6)
        print(f"{blend:>8.2f} {case:>14} {result['immediate_failure_fraction']:>9.2f} "
              f"{result['median_life_finite']:>10.0f} {result['p5_life_finite']:>10.0f} "
              f"{result['survival_fraction_at_max_cycles']:>9.2f}")
