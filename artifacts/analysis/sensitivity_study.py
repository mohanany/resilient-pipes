"""Sensitivity gate v2 — corrected after audit.

Corrections vs v1:
  - air case uses the AIR Paris curve (HELPR paris_law, C=6.89e-12, m=3), not 1% H2.
  - realistic operating scenarios from published pipeline analyses:
    transmission (R=0.9, daily cycles) and storage-like cycling (R=0.57).
  - geometry/stress from the Sandia structural-integrity example:
    X52 pipe, OD 324 mm, t 12.7 mm, 200 bar -> hoop stress ~245 MPa.
"""
import sys
sys.path.insert(0, "src")

import numpy as np
import pandas as pd

from helpr.physics.crack_growth import CrackGrowth
from helpr.physics.environment import EnvironmentSpecification

from material_state import DegradationLaw
from material_state.fatigue import fatigue_life_distribution, make_hydrogen_growth_model

WALL_M = 12.7e-3
INITIAL_M = 3.2e-3  # a/t = 0.25, matching the Sandia example flaw
HOOP_MPA = 245.0
CYCLES_PER_YEAR = 365.0  # one pressurization cycle per day

def make_air_model():
    env = EnvironmentSpecification(max_pressure=20.0, min_pressure=18.0,
                                   temperature=293.0, volume_fraction_h2=0.0)
    return CrackGrowth(env, {"model_name": "paris_law", "c": 6.89e-12, "m": 3})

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

def years(result):
    med = result["median_life_finite"]
    return med / CYCLES_PER_YEAR if np.isfinite(med) else float("nan")

print(f"scenario: X52-class pipe OD324/t12.7, flaw a/t=0.25, hoop {HOOP_MPA} MPa, daily cycles")
print(f"{'R':>5} {'blend':>6} {'toughness':>13} {'imm.fail':>9} {'med.years':>10} {'surv>1e6cyc':>11}")
for r_ratio in (0.9, 0.57):
    for blend in (0.0, 0.25, 1.0):
        model = make_air_model() if blend == 0.0 else make_hydrogen_growth_model(volume_fraction_h2=blend)
        cases = [("air", toughness_h0)] if blend == 0.0 else [("air", toughness_h0), ("H2-degraded", toughness_h2)]
        for case_name, samples in cases:
            result = fatigue_life_distribution(
                samples, model, INITIAL_M, HOOP_MPA, r_ratio, WALL_M, max_cycles=1e6)
            print(f"{r_ratio:>5.2f} {blend:>6.2f} {case_name:>13} "
                  f"{result['immediate_failure_fraction']:>9.2f} {years(result):>10.1f} "
                  f"{result['survival_fraction_at_max_cycles']:>11.2f}")
