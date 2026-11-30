"""End-to-end demonstration: toughness posterior -> critical flaw -> detection requirement.

Scenario: X65-modern-class pipe, 660 mm OD, 12.7 mm wall, 100 bar service.
Compares hydrogen-free vs hydrogen-degraded toughness posteriors to quantify
how much hydrogen shrinks the detectable-flaw window — the number inspection
technology (classical or quantum) must achieve.
"""
import sys
sys.path.insert(0, "src")

import numpy as np
import pandas as pd

from material_state import DegradationLaw
from material_state.assessment import detection_requirement, hoop_stress_mpa

frame = pd.read_csv("data/material_state/fracture_toughness_X65_modern_N-C1.csv")
conc = pd.to_numeric(frame["C_H_wppm"].astype(str).str.extract(r"^([\d.]+)")[0], errors="coerce").to_numpy(dtype=float)
toughness = frame["K_IHE_MPa_sqrtm"].to_numpy(dtype=float)
valid = ~(np.isnan(conc) | np.isnan(toughness))
conc, toughness = conc[valid], toughness[valid]
k0 = float(toughness[conc == 0.0].mean())

law = DegradationLaw(k0=k0, label="X65_modern")
posterior = law.fit_posterior(conc, toughness / k0, np.full_like(conc, 0.03),
                              num_samples=15000, burn_in=5000, seed=11)

stress = hoop_stress_mpa(100.0, 660.0, 12.7)
print(f"hoop stress at 100 bar: {stress:.0f} MPa (X65 yield ~555 MPa)")

# hydrogen-free toughness posterior: narrow around K0
rng = np.random.default_rng(5)
toughness_h0_free = rng.normal(k0, 2.0, 4000)
free = detection_requirement(toughness_h0_free, stress, wall_thickness_mm=12.7)

# hydrogen case: toughness at ~1 wppm lattice concentration.
# posterior predictive ratio distribution at C=1 wppm
ratio_samples = np.array([
    law.predict_curve(np.array([1.0]), xi, eta, b)[0]
    for xi, eta, b in posterior["samples"][::30]
])
toughness_h2 = k0 * ratio_samples
h2 = detection_requirement(toughness_h2, stress, wall_thickness_mm=12.7)

print(f"\nHydrogen-free: critical flaw median {free['critical_flaw_median_mm']:.1f} mm, "
      f"inspection must catch >= {free['required_detection_mm']:.1f} mm "
      f"({free['required_detection_fraction_of_wall']*100:.0f}% of wall)")
print(f"At 1 wppm H:  critical flaw median {h2['critical_flaw_median_mm']:.1f} mm, "
      f"inspection must catch >= {h2['required_detection_mm']:.2f} mm "
      f"({h2['required_detection_fraction_of_wall']*100:.1f}% of wall)")
shrink = free['critical_flaw_median_mm'] / max(h2['critical_flaw_median_mm'], 1e-9)
print(f"\ncritical flaw shrinks by factor {shrink:.1f}x under hydrogen")
print(f"toughness ratio distribution at 1 wppm: median {np.median(ratio_samples):.2f}, "
      f"90% CI [{np.percentile(ratio_samples,5):.2f}, {np.percentile(ratio_samples,95):.2f}]")
print("\nCAVEAT: 1 wppm lattice concentration comes from electrochemical-charging data;")
print("the gaseous-service equivalent requires the uptake layer (regime-tag rule).")
