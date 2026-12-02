"""Stage G part 1: detection requirement and magnetic signal falloff.

Model honesty note: a naive point-dipole moment estimate (m = M_s x V) placed at
near-field standoffs gives absurd fields (tens of tesla at 1 mm) because the
far-field dipole formula is invalid when the standoff is smaller than the defect
itself. That wrong approach is recorded in negative-results style here and
replaced by a parametric anchored-falloff model:

  B(z) = B_surface_class x (z_ref / z)^3     for z >= defect lateral scale

where B_surface_class is an ASSUMED range anchored on measurement practice:
MFL gaussmeter calibrations in the lift-off literature use 100 Gauss (10 mT)
full-scale class readings at sensor lift-offs of 2-20 mm (WVU thesis and ANSYS
lift-off studies), so surface-class leakage fields of 1-10 mT at 1-2 mm are the
physically reasonable band for significant defects in actively magnetized pipe.
The cubic falloff applies only outside the near field; inside it, decay is even
faster spatially but the model is not point-like — documented limitation.

Requirement side (from Stage E): halving the life-prediction uncertainty band
requires about +/-2.5% wall depth resolution (ASSUMED interpolation).

Critical classical-baseline update found during this stage: 2025 lift-off
compensation research reports depth prediction errors of only 2.0-2.9% at
3-4 mm lift-off. Best-classical performance is therefore ALREADY at the nominal
requirement level in laboratory conditions — the quantum case must be argued in
regimes where compensation fails: passive un-magnetized monitoring, thick
coatings, low-frequency drift fields, and irregular real corrosion morphologies.
"""
import json
from pathlib import Path

OUTPUT_FILE = Path(__file__).parent / "detection_requirement.json"

wall_thickness_m = 0.0127
required_depth_resolution_mm = 0.025 * wall_thickness_m * 1000.0

reference_standoff_m = 0.002  # near-surface anchor distance, at the defect scale

falloff_rows = []
for standoff_mm in [2, 5, 10, 20, 50]:
    standoff_m = standoff_mm / 1000.0
    ratio = (reference_standoff_m / standoff_m) ** 3
    # band anchored on the 1-10 mT surface-class assumption
    falloff_rows.append({
        "standoff_mm": standoff_mm,
        "field_microT_low_band": round(1000.0 * ratio, 2),
        "field_microT_high_band": round(10000.0 * ratio, 2),
        "field_pT_low_band": round(1e6 * ratio, 0),
        "field_pT_high_band": round(1e7 * ratio, 0),
    })

summary = {
    "required_depth_resolution_mm": round(required_depth_resolution_mm, 3),
    "anchored_surface_band_mT_at_2mm": [1.0, 10.0],
    "anchor_basis": "MFL gaussmeter practice, 100 Gauss full-scale class at 2-20 mm lift-off (WVU ETD; ANSYS lift-off studies)",
    "validity_caveat": "cubic scaling valid only for standoff beyond the defect lateral scale; near field excluded by construction",
    "falloff_table": falloff_rows,
    "classical_passive_baseline": "MMM hardware sensitivity 0.4 A/m = 0.5 microT, GB/T 35090-2018 system in arXiv 2604.03288",
    "classical_active_baseline_sharpened": "2025 lift-off compensation: 2.0-2.9% depth error at 3-4 mm lift-off (lab conditions) — best classical already near the requirement",
    "quantum_reference": "NV diamond imager 0.1 mm resolution at up to 3 mm standoff, arXiv 2011.02459",
    "regimes_where_classical_weakens": [
        "passive un-magnetized monitoring (self-fields microT class and below)",
        "thick coatings/insulation increasing standoff beyond compensation validity",
        "low-frequency drift fields mHz-Hz where coils vanish physically",
        "irregular real corrosion morphology vs machined calibration defects",
    ],
}
OUTPUT_FILE.write_text(json.dumps(summary, indent=2))
print(json.dumps(summary, indent=2))
