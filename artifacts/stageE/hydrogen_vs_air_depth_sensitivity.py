"""DECISIVE TEST for the mission's novel-value hypothesis, declared before execution.

Question: is fatigue-life sensitivity to depth-measurement error LARGER in
hydrogen service than in inert/air service? If yes, sizing precision is worth
more in hydrogen pipelines — a hydrogen-specific value proposition for better
sensing. If no, the hypothesis is refuted and documented as negative evidence.

Method (declared):
  Same pipe, same pressure cycling, same flaw length, same fracture resistance
  in both environments — isolating the growth-law effect, which is the point.
  Pipe: validated IPC2024 subscale case (OD 60.3 mm, WT 3.91 mm, 69-276 bar).
  Air baseline: HELPR's own internal air curve, Paris C=6.89e-12 m=3 (STANDARD,
  same curve HELPR uses as the inert floor of CC2938).
  Hydrogen: code_case_2938 as validated at reproduction ratio 0.991.
  Depth scan: nominal 2.0 mm flaw, +/-10% wall band (ILI tolerance).

Metric: life_ratio = life(shallow) / life(deep) in each environment.
Hypothesis supported if hydrogen_ratio / air_ratio is meaningfully above 1.
LIMITATION declared: identical fracture resistance in both environments is
unrealistic for air (real steels are tougher); the comparison isolates curve
shape only. A realistic-variant check is a follow-up, not part of this test.
"""
import json
import math
import sys
from pathlib import Path

from helpr.physics.pipe import Pipe
from helpr.physics.crack_initiation import DefectSpecification
from helpr.physics.environment import EnvironmentSpecification
from helpr.physics.material import MaterialSpecification
from helpr.physics.stress_state import InternalAxialHoopStress
from helpr.physics.crack_growth import CrackGrowth
from helpr.physics.life_assessment import LifeAssessment

OUT = Path(__file__).parent / "h2_vs_air_depth_result.json"
BAR_TO_MPA = 0.1
wall_m = 0.00391
nominal_depth_mm = 2.0

def run_life(depth_mm, environment_model):
    pipe_module = Pipe(outer_diameter=0.0603, wall_thickness=wall_m)
    material_module = MaterialSpecification(yield_strength=205.0, fracture_resistance=55.0)
    defect_module = DefectSpecification(
        flaw_depth=100.0 * depth_mm / (wall_m * 1000.0), flaw_length=0.020, surface="inside")
    environment_module = EnvironmentSpecification(
        max_pressure=276.0 * BAR_TO_MPA, min_pressure=69.0 * BAR_TO_MPA,
        temperature=293.0, volume_fraction_h2=1.0)
    stress_module = InternalAxialHoopStress(
        pipe=pipe_module, environment=environment_module, material=material_module,
        defect=defect_module, stress_intensity_method="anderson")
    if environment_model == "hydrogen":
        growth_spec = {"model_name": "code_case_2938"}
    else:
        growth_spec = {"model_name": "paris_law", "c": 6.89e-12, "m": 3.0}
    crack_growth_module = CrackGrowth(environment=environment_module, growth_model_specification=growth_spec)
    evaluation = LifeAssessment(
        pipe_specification=pipe_module, stress_state=stress_module,
        crack_growth=crack_growth_module, delta_c_rule="proportional")
    result = evaluation.calc_life_assessment(max_cycles=math.inf, cycle_step=None)
    for cycles, ratio in zip(result["Total cycles"], result["a/t"]):
        if ratio >= 0.8:
            return float(cycles)
    return float(result["Total cycles"][-1])

tolerance_mm = 0.10 * wall_m * 1000.0
depths = {
    "shallow": nominal_depth_mm - tolerance_mm,
    "nominal": nominal_depth_mm,
    "deep": nominal_depth_mm + tolerance_mm,
}

output = {}
for env_label, env_model in [("hydrogen", "hydrogen"), ("air", "paris")]:
    lives = {case: run_life(depth_mm, env_model) for case, depth_mm in depths.items()}
    output[env_label] = {
        "lives_cycles": lives,
        "life_ratio_shallow_over_deep": lives["shallow"] / lives["deep"],
    }

output["decisive_comparison"] = {
    "hydrogen_ratio": output["hydrogen"]["life_ratio_shallow_over_deep"],
    "air_ratio": output["air"]["life_ratio_shallow_over_deep"],
    "amplification_factor": output["hydrogen"]["life_ratio_shallow_over_deep"] / output["air"]["life_ratio_shallow_over_deep"],
}
OUT.write_text(json.dumps(output, indent=2))
print(json.dumps(output, indent=2))
