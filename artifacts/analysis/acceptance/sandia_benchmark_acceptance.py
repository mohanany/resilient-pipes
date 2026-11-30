"""Acceptance test: reproduce Sandia's published transmission-pipe example with HELPR.

Every input carries its provenance class per NUMERIC-PROVENANCE.md:
  MEASURED/STANDARD — Sandia H2IQ Hour slides (energy.gov, March 2022),
    "Design and Operation of Metallic Pipelines for Service in Hydrogen and Blends"
  STANDARD — API 5L X52 SMYS
  ASSUMED — explicitly flagged, not in the slides

Acceptance value: slides state initial Kmax = 33 MPa.sqrt(m) for the 200 bar case
(flaw 3.2 x 40 mm). Tolerance +/-10% is an ASSUMED engineering tolerance, declared.
No result is used quantitatively until this test passes.
"""
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

from helpr.physics.pipe import Pipe
from helpr.physics.crack_initiation import DefectSpecification
from helpr.physics.environment import EnvironmentSpecification
from helpr.physics.material import MaterialSpecification
from helpr.physics.stress_state import InternalAxialHoopStress
from helpr.physics.crack_growth import CrackGrowth
from helpr.physics.life_assessment import LifeAssessment

OUT = Path(__file__).parent / "sandia_benchmark_result.json"

# ---- inputs with provenance ----
BAR_TO_MPA = 0.1  # DERIVED: SI definition, 1 bar = 0.1 MPa exactly
outer_diameter_m = 0.324          # STANDARD: Sandia slides, OD = 324 mm
wall_thickness_m = 0.0127         # STANDARD: Sandia slides, t = 12.7 mm
yield_strength_mpa = 359.0        # STANDARD: API 5L X52 SMYS
fracture_resistance_mpa_sqrtm = 55.0  # STANDARD: Sandia slides, K_material > 55
max_pressure_mpa = 200.0 * BAR_TO_MPA   # STANDARD: Sandia slides, 200 bar
r_ratio = 0.5                     # STANDARD: Sandia slides, R = 0.5
min_pressure_mpa = r_ratio * max_pressure_mpa  # DERIVED from R definition
temperature_k = 293.0             # ASSUMED: lab temperature, not specified in slides
volume_fraction_h2 = 1.0          # STANDARD: Sandia slides, 100% GH2 case
flaw_depth_pct = 25.0             # STANDARD: Sandia slides, a/t = 0.25
flaw_length_m = 0.040             # STANDARD: Sandia slides, 2c = 40 mm
expected_initial_kmax = 33.0      # STANDARD: Sandia slides, "At start: Kmax = 33"
tolerance_fraction = 0.10         # ASSUMED: engineering tolerance, declared

pipe_module = Pipe(outer_diameter=outer_diameter_m, wall_thickness=wall_thickness_m)
material_module = MaterialSpecification(
    yield_strength=yield_strength_mpa, fracture_resistance=fracture_resistance_mpa_sqrtm)
defect_module = DefectSpecification(
    flaw_depth=flaw_depth_pct, flaw_length=flaw_length_m, surface="inside")
environment_module = EnvironmentSpecification(
    max_pressure=max_pressure_mpa, min_pressure=min_pressure_mpa,
    temperature=temperature_k, volume_fraction_h2=volume_fraction_h2)
stress_module = InternalAxialHoopStress(
    pipe=pipe_module, environment=environment_module, material=material_module,
    defect=defect_module, stress_intensity_method="anderson")
crack_growth_module = CrackGrowth(
    environment=environment_module, growth_model_specification={"model_name": "code_case_2938"})
pipe_evaluation = LifeAssessment(
    pipe_specification=pipe_module, stress_state=stress_module,
    crack_growth=crack_growth_module, delta_c_rule="proportional")
result = pipe_evaluation.calc_life_assessment(max_cycles=math.inf, cycle_step=None)

initial_kmax = float(result["Kmax (MPa m^1/2)"][0])
deviation = (initial_kmax - expected_initial_kmax) / expected_initial_kmax
passed = abs(deviation) <= tolerance_fraction

hoop_mpa = max_pressure_mpa * (outer_diameter_m - wall_thickness_m) / (2.0 * wall_thickness_m)
summary = {
    "initial_kmax_helpr": initial_kmax,
    "initial_kmax_expected_sandia": expected_initial_kmax,
    "relative_deviation": round(deviation, 4),
    "tolerance": tolerance_fraction,
    "acceptance_passed": passed,
    "total_cycles_to_a_over_t_0.8": float(result["Total cycles"][-1]),
    "final_a_over_t": float(result["a/t"][-1]),
    "hoop_stress_check_mpa": round(hoop_mpa, 1),
    "hoop_fraction_of_smys": round(hoop_mpa / yield_strength_mpa, 3),
    "stress_intensity_method": "anderson",
}
OUT.write_text(json.dumps(summary, indent=2))
print(json.dumps(summary, indent=2))
