"""Stage H: operator-facing value translation — what better sensing buys.

End-to-end chain, all links already validated in earlier stages:
  sensing precision -> defect depth uncertainty -> HELPR fatigue life /
  Modified B31G burst margin -> operator decision variables:
  (a) corrosion: time available before margin-over-MAOP reaches the critical
      threshold, i.e. the reassessment interval, under a declared growth rate
  (b) fatigue: predicted life margin under storage cycling

Cost anchors (literature, declared): ILI MFL $4,500-13,000 per mile typical in
the US (NDT Connect 2026), up to $25k-35k/mile for difficult runs; permanent
UT monitoring arrays already achieve 0.001 inch depth trending accuracy — the
classical incumbent in the fixed-monitoring niche, honestly documented.

Corrosion growth rate: ASSUMED 0.3 mm/yr (order 10-20 mpy class typical of
active corrosion; sensitivity to this assumption documented parametrically).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from material_state.corrosion import CorrodedPipeAssessment

OUTPUT_FILE = Path(__file__).parent / "operator_value.json"

pipe = CorrodedPipeAssessment(outer_diameter_m=0.324, wall_thickness_m=0.0127, smys_mpa=359.0)
wall_m = 0.0127
defect_length_m = 0.100
growth_rate_m_per_yr = 0.0003

# MAOP at 0.72 design factor, derived earlier: 20.264 MPa. Critical depth is
# where burst margin over MAOP falls to 1.25 (industry-style reassessment
# threshold, ASSUMED and declared).
maop_mpa = 20.264
margin_threshold = 1.25

def margin_at_depth(depth_m):
    return pipe.burst_pressure_modified_b31g_mpa(depth_m, defect_length_m) / maop_mpa

# locate critical depth by bisection (model is monotonic)
low, high = 0.3 * wall_m, 0.8 * wall_m
for _ in range(60):
    mid = 0.5 * (low + high)
    if margin_at_depth(mid) > margin_threshold:
        low = mid
    else:
        high = mid
critical_depth_m = 0.5 * (low + high)

def years_to_critical(start_depth_m):
    return max(0.0, (critical_depth_m - start_depth_m) / growth_rate_m_per_yr)

nominal_depth_m = 0.30 * wall_m
scenarios = {}
for label, tol_fraction in [("ili_standard_pm10pct", 0.10), ("quantum_enhanced_pm2.5pct", 0.025)]:
    tolerance_m = tol_fraction * wall_m
    conservative_start = nominal_depth_m + tolerance_m  # operators must size conservatively
    scenarios[label] = {
        "sizing_tolerance_mm": round(tolerance_m * 1000, 2),
        "conservative_assumed_depth_mm": round(conservative_start * 1000, 2),
        "years_to_critical": round(years_to_critical(conservative_start), 2),
    }

reinspection_gain_years = scenarios["quantum_enhanced_pm2.5pct"]["years_to_critical"] - scenarios["ili_standard_pm10pct"]["years_to_critical"]

result = {
    "critical_depth_mm_at_margin_1.25": round(critical_depth_m * 1000, 2),
    "maop_mpa": maop_mpa,
    "growth_rate_assumed_mm_per_yr": growth_rate_m_per_yr * 1000,
    "scenarios": scenarios,
    "reassessment_interval_extension_years": round(reinspection_gain_years, 2),
    "fatigue_side_reference": "life factor 1.97 across +/-10% wall (HELPR validated chain)",
    "cost_context": {
        "ili_mfl_usd_per_mile_typical": [4500, 13000],
        "classical_incumbent": "permanent UT arrays trend depth at 0.001 inch (0.025 mm) accuracy — the honest competitor in this niche",
    },
    "interpretation": "depth uncertainty reduction converts directly into reassessment interval: each mm of sizing uncertainty costs 1/growth_rate years of mandated conservatism",
}
OUTPUT_FILE.write_text(json.dumps(result, indent=2))
print(json.dumps(result, indent=2))
