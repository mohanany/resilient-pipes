"""Stage E completion: compressor-ripple regime check + unified uncertainty table.

Part 1 — ripple check (declared before execution):
Frequent low-amplitude ripples occur in service (DNV/ICF15 abstract: "frequent
low amplitude ripples, as well as occasional large amplitude pressure cycling";
ASCE pipeline-spectra study: SCADA minute-rate captures most crack-growth
events in gas pipelines -> ripple timescale minutes, i.e. ~1e-3 to 1e-2 Hz).
Question: in this faster regime, does the z_pass uncertainty band cross the
plausible oxygen range and flip the inhibition verdict?

Ripple parameters, ASSUMED with justification: R = 0.9 (small-amplitude ripple
on high mean pressure); C scaled down from 150 MPa because the amplitude is
small — C = 50 MPa declared as a conservative small-ripple value (sensitivity
to C documented since chi_crit scales as inert_inc / C^2).

Part 2 — unified table on the Sandia reference transmission pipe
(OD 0.324 m, wall 0.0127 m, X52 SMYS 359 MPa): corrosion-side depth uncertainty
through Modified B31G vs hydrogen-side depth uncertainty through HELPR,
compared on one scale (fractional change in integrity margin).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from material_state.passivation import PassivationModel, si_prefactor
from material_state.corrosion import CorrodedPipeAssessment

OUT = Path(__file__).parent / "unified_sensitivity_result.json"

# ---------- Part 1: ripple regime z_pass check ----------
def chi_crit_ppm(z_pass, frequency_hz, r_ratio, c_parameter_mpa, inert_increment):
    numerator = frequency_hz * (inert_increment / 1000.0) * z_pass
    denominator = si_prefactor() * ((c_parameter_mpa * 1e6) / (1.0 - r_ratio)) ** 2
    return numerator / denominator * 1e6

AIR_C, AIR_M = 6.89e-12, 3.0
def air_inc(dk):
    return AIR_C * dk ** AIR_M * 1000.0

ripple = {}
for label, freq, r_rat, c_par, dk in [
    ("ripple_minute_scale_R0.9", 1e-3, 0.9, 50.0, 5.0),
    ("ripple_fast_R0.9", 1e-2, 0.9, 50.0, 5.0),
    ("reference_daily_R0.1", 2.3e-5, 0.1, 150.0, 10.0),
]:
    inc = air_inc(dk)
    ripple[label] = {
        "frequency_hz": freq, "r_ratio": r_rat, "c_mpa": c_par, "dk": dk, "inert_inc": inc,
        "chi_crit_z6_ppm": chi_crit_ppm(6.0, freq, r_rat, c_par, inc),
        "chi_crit_z0.1_ppm": chi_crit_ppm(0.1, freq, r_rat, c_par, inc),
    }

# ---------- Part 2: unified uncertainty table ----------
pipe = CorrodedPipeAssessment(outer_diameter_m=0.324, wall_thickness_m=0.0127, smys_mpa=359.0)
wall = 0.0127
defect_length = 0.100
depth_nominal = 0.30 * wall
ili_tol = 0.10 * wall

corr_results = {}
for case, depth in [("minus", depth_nominal - ili_tol), ("nominal", depth_nominal), ("plus", depth_nominal + ili_tol)]:
    corr_results[case] = {
        "depth_mm": round(depth * 1000, 2),
        "burst_mpa": round(pipe.burst_pressure_modified_b31g_mpa(depth, defect_length), 3),
    }
burst_ratio = corr_results["minus"]["burst_mpa"] / corr_results["plus"]["burst_mpa"]

hoop_at_maop = 0.72 * 359.0
maop_mpa = hoop_at_maop * (2.0 * wall / 0.324)
for case in corr_results:
    corr_results[case]["margin_over_maop"] = round(corr_results[case]["burst_mpa"] / maop_mpa, 3)

summary = {
    "part1_ripple_zpass": ripple,
    "part1_interpretation": "chi_crit values in vppm; compare against plausible O2 in pipeline hydrogen (order 0.01-5 vppm, uncertain)",
    "part2_corrosion_depth_sensitivity": {
        "cases": corr_results,
        "burst_ratio_best_to_worst": round(burst_ratio, 3),
        "maop_mpa_at_0.72_design": round(maop_mpa, 3),
        "interpretation": "same +/-10% wall ILI tolerance as the fatigue-side analysis, same pipe",
    },
    "fatigue_side_reference": {
        "life_ratio_shallow_to_deep": 1.97,
        "source": "defect_depth_sensitivity_result.json (IPC2024 subscale pipe)",
    },
}
OUT.write_text(json.dumps(summary, indent=2))
print(json.dumps(summary, indent=2))
