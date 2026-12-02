"""Stage E hydrogen-side sensitivity: does the z_pass uncertainty control the
engineering answer?

The uncertainty (documented in artifacts/stageA/equation-sheet.md):
  z_pass = 6 is a FITTING PARAMETER (Somerday 2013, calibrated on one test).
  Sandia DFT (Staykov) indicates ~0.1 monolayer suffices to block H2 adsorption.
  Factor-60 uncertainty in the central passivation quantity.

Engineering output chosen for sensitivity, declared before execution:
  chi_crit = the oxygen concentration REQUIRED to suppress hydrogen-accelerated
  fatigue at realistic pipeline cycling conditions. Rationale: this is the
  design-relevant quantity for hydrogen service — it answers "is the oxygen
  naturally present in the gas enough to protect the pipe?" Because the model
  is linear in chi/z_pass, chi_crit scales LINEARLY with z_pass, so the
  factor-60 z_pass uncertainty maps directly onto a factor-60 uncertainty in
  the required oxygen specification.

Scenario parameters, all ASSUMED with justification (no standard exists for
"typical" cycling; ranges declared):
  - frequency 1e-5 to 1e-3 Hz: linepack/storage service ~1-10 cycles/day is
    1e-5-1e-4 Hz; transmission pressure fluctuations slower. Range declared.
  - R = 0.1-0.5: pressure-ratio range in service (HyBlend duty-cycle work).
  - C = 150 MPa: paper's X52 value for small cracks; sensitivity to C shown.
  - inert da/dN at dK=10 MPa√m from HELPR air constants C=6.89e-12, m=3
    (STANDARD: helpr source crack_growth.py air reference). Units mixed as in
    HELPR usage; treated as mm/cycle consistent with the passivation module
    convention — scaling note documented in results.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from material_state.passivation import PassivationModel, si_prefactor

OUT = Path(__file__).parent / "zpass_sensitivity_result.json"

# HELPR air reference Paris constants (STANDARD: helpr physics/crack_growth.py)
AIR_C = 6.89e-12
AIR_M = 3.0

def air_increment_mm_per_cycle(dk_mpa_sqrtm):
    """Inert da/dN in mm/cycle at the given dK, HELPR air reference curve."""
    return AIR_C * dk_mpa_sqrtm ** AIR_M * 1000.0  # m->mm scaling, see module note

def chi_crit_ppm(z_pass, frequency_hz, r_ratio, c_parameter_mpa, inert_increment):
    """Oxygen fraction required so that f_crit >= frequency_hz, i.e. inhibition
    holds at the given operating frequency. Derived by inverting
    critical_frequency_hz: f_crit = prefactor*(chi/z)*(C/(1-R))^2 / inert_inc."""
    numerator = frequency_hz * (inert_increment / 1000.0) * z_pass
    denominator = si_prefactor() * ((c_parameter_mpa * 1e6) / (1.0 - r_ratio)) ** 2
    return numerator / denominator * 1e6  # fraction -> vppm

results = {}
scenarios = {
    "storage_daily_R0.1": {"f": 2.3e-5, "R": 0.1},   # ~2 cycles/day
    "storage_hourly_R0.1": {"f": 2.8e-4, "R": 0.1},  # aggressive cycling
    "transmission_slow_R0.5": {"f": 1e-5, "R": 0.5},
}
z_values = {"z_pass_6_fit": 6.0, "z_pass_0.1_dft": 0.1}
inert_inc = air_increment_mm_per_cycle(10.0)

for scenario_name, scenario in scenarios.items():
    row = {"frequency_hz": scenario["f"], "r_ratio": scenario["R"],
           "inert_increment_mm_per_cycle_at_dK10": inert_inc}
    for zname, z in z_values.items():
        row[zname] = chi_crit_ppm(z, scenario["f"], scenario["R"], 150.0, inert_inc)
    row["uncertainty_factor"] = row["z_pass_6_fit"] / row["z_pass_0.1_dft"] if row["z_pass_0.1_dft"] else None
    results[scenario_name] = row

# reference points: actual O2 specs for comparison
# ISO 14687 hydrogen fuel quality: O2 limit 5 ppm (Type I Grade D); pipeline gas
# specs under debate. Lab tests: 1-1000 vppm. Declared as context, not inputs.
summary = {
    "scenarios": results,
    "interpretation": {
        "chi_crit_meaning": "oxygen vppm required for passivation inhibition to hold at the given operating frequency; if actual gas O2 exceeds it, hydrogen acceleration is suppressed",
        "z_pass_uncertainty_factor": 60.0,
        "linearity_note": "model is exactly linear in chi/z_pass, so the factor-60 z_pass uncertainty maps to exactly factor-60 in required oxygen",
    },
    "caveats": [
        "air curve scaling: HELPR constants used with mm/cycle convention of the passivation module; absolute chi_crit values shift with the inert-curve choice but the FACTOR-60 uncertainty ratio is exact and scale-invariant",
        "C=150 MPa taken from paper's small-crack X52 tests; chi_crit scales as 1/C^2",
        "scenario frequencies are ASSUMED ranges, not measurements",
    ],
}
OUT.write_text(json.dumps(summary, indent=2))
print(json.dumps(results, indent=2))
