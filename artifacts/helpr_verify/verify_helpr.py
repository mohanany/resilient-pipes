"""Verify HELPR 2.1.0 deterministic crack-growth example headlessly.

Reproduces the documented demo_deterministic setup and records key outputs
to JSON for audit. Source demo: sandialabs/helpr examples/demo_deterministic.ipynb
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
from helpr.utilities.unit_conversion import convert_in_to_m, convert_psi_to_mpa

OUT = Path(__file__).parent / "verify_helpr_output.json"

pipe_outer_diameter = convert_in_to_m(36)
wall_thickness = convert_in_to_m(0.406)
yield_strength = convert_psi_to_mpa(52_000)
fracture_resistance = 55
max_pressure = convert_psi_to_mpa(840)
min_pressure = convert_psi_to_mpa(638)
temperature = 293
volume_fraction_h2 = 1
flaw_depth = 25
flaw_length = convert_in_to_m(1.575)

pipe_module = Pipe(outer_diameter=pipe_outer_diameter, wall_thickness=wall_thickness)
material_module = MaterialSpecification(yield_strength=yield_strength, fracture_resistance=fracture_resistance)
defect_module = DefectSpecification(flaw_depth=flaw_depth, flaw_length=flaw_length, surface="inside")
environment_module = EnvironmentSpecification(
    max_pressure=max_pressure, min_pressure=min_pressure,
    temperature=temperature, volume_fraction_h2=volume_fraction_h2,
)
stress_module = InternalAxialHoopStress(
    pipe=pipe_module, environment=environment_module, material=material_module,
    defect=defect_module, stress_intensity_method="anderson",
)
crack_growth_module = CrackGrowth(
    environment=environment_module,
    growth_model_specification={"model_name": "code_case_2938"},
)
pipe_evaluation = LifeAssessment(
    pipe_specification=pipe_module, stress_state=stress_module,
    crack_growth=crack_growth_module, delta_c_rule="proportional",
)
load_cycling = pipe_evaluation.calc_life_assessment(max_cycles=math.inf, cycle_step=None)

summary = {"inputs": {
    "outer_diameter_in": 36, "wall_thickness_in": 0.406, "yield_strength_psi": 52000,
    "fracture_resistance_mpa_sqrtm": fracture_resistance, "max_pressure_psi": 840,
    "min_pressure_psi": 638, "temperature_K": temperature, "volume_fraction_h2": volume_fraction_h2,
    "flaw_depth_pct": flaw_depth, "flaw_length_in": 1.575, "growth_model": "code_case_2938",
}}

keys = list(load_cycling.keys()) if isinstance(load_cycling, dict) else []
summary["load_cycling_type"] = type(load_cycling).__name__
summary["load_cycling_keys"] = keys[:30]
if isinstance(load_cycling, dict):
    for key, value in load_cycling.items():
        try:
            if hasattr(value, "__len__") and not isinstance(value, str):
                summary[f"len_{key}"] = len(value)
                try:
                    summary[f"final_{key}"] = float(value[-1])
                except Exception:
                    pass
        except Exception:
            pass

OUT.write_text(json.dumps(summary, indent=2, default=str))
print(json.dumps(summary, indent=2, default=str)[:1500])
