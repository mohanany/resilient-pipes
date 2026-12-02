"""Stage E defect-depth sensitivity: effect of ILI sizing uncertainty on fatigue life.

Method, declared before execution:
- Reuse the validated IPC2024-134173 test I1 configuration (acceptance passed:
  343.8 vs paper 347 cycles, conservative vs measured 636).
- Perturb initial flaw depth by +/-10% of wall thickness (0.39 mm): the typical
  inline-inspection depth-sizing tolerance class declared for magnetic flux
  leakage tools is +/-10% of wall thickness at 80% confidence (industry-typical
  figure, ASSUMED here pending a specific tool specification document).
- Output: ratio of life span across the uncertainty band.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from helpr.physics.pipe import Pipe
from helpr.physics.crack_initiation import DefectSpecification
from helpr.physics.environment import EnvironmentSpecification
from helpr.physics.material import MaterialSpecification
from helpr.physics.stress_state import InternalAxialHoopStress
from helpr.physics.crack_growth import CrackGrowth
from helpr.physics.life_assessment import LifeAssessment

OUT = Path(__file__).parent / "defect_depth_sensitivity_result.json"
BAR_TO_MPA = 0.1

def life_cycles(flaw_depth_pct):
    pipe_module = Pipe(outer_diameter=0.0603, wall_thickness=0.00391)
    material_module = MaterialSpecification(yield_strength=205.0, fracture_resistance=55.0)
    defect_module = DefectSpecification(flaw_depth=flaw_depth_pct, flaw_length=0.020, surface="inside")
    environment_module = EnvironmentSpecification(
        max_pressure=276.0 * BAR_TO_MPA, min_pressure=69.0 * BAR_TO_MPA,
        temperature=293.0, volume_fraction_h2=1.0)
    stress_module = InternalAxialHoopStress(
        pipe=pipe_module, environment=environment_module, material=material_module,
        defect=defect_module, stress_intensity_method="anderson")
    crack_growth_module = CrackGrowth(
        environment=environment_module, growth_model_specification={"model_name": "code_case_2938"})
    evaluation = LifeAssessment(
        pipe_specification=pipe_module, stress_state=stress_module,
        crack_growth=crack_growth_module, delta_c_rule="proportional")
    result = evaluation.calc_life_assessment(max_cycles=math.inf, cycle_step=None)
    for cyc, ratio in zip(result["Total cycles"], result["a/t"]):
        if ratio >= 0.8:
            return float(cyc)
    return float(list(result["Total cycles"])[-1])

nominal_depth_pct = 100.0 * 2.0 / 3.91
perturbation_pct = 10.0

low = life_cycles(nominal_depth_pct - perturbation_pct)
nominal = life_cycles(nominal_depth_pct)
high = life_cycles(nominal_depth_pct + perturbation_pct)

summary = {
    "nominal_depth_pct_of_wall": round(nominal_depth_pct, 2),
    "life_at_nominal": nominal,
    "life_at_depth_minus_10pct_wall": low,
    "life_at_depth_plus_10pct_wall": high,
    "life_ratio_shallow_to_deep": round(low / high, 2) if high else None,
    "ili_tolerance_assumption": "+/-10% of wall thickness, industry-typical MFL sizing tolerance, ASSUMED pending tool specification document",
}
OUT.write_text(json.dumps(summary, indent=2))
print(json.dumps(summary, indent=2))
