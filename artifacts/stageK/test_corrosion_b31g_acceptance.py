"""Stage K acceptance test for the Modified B31G implementation.

Acceptance criteria written BEFORE execution:
1. ANALYTIC LIMIT: defect-free pipe (d -> 0) must give the Barlow flow-stress
   pressure 2 sigma_flow t / D exactly.
2. PUBLISHED WORKED EXAMPLE: the independent industry calculation documented in
   the public EML-4 worksheet (X52, D=508 mm, t=7.4 mm, SMYS=359 MPa,
   L=140 mm, d=1.97 mm) reports "0.85dL Area Safe Maximum Pressure = 7809.88 kPa"
   with class factor 0.72 applied on top of the failure pressure. Our failure
   pressure must therefore reproduce 7809.88/0.72 = 10847 kPa within 2%
   (rounding tolerance of the worksheet transcription).
3. ORDERING: Modified B31G must be less conservative (higher pressure) than
   original B31G for the same defect — the published purpose of the revision.
4. PUBLISHED MODEL BEHAVIOR: deeper/longer defects must monotonically decrease
   the predicted pressure.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from material_state.corrosion import CorrodedPipeAssessment

def _compute_results():
    results = {}

    pipe = CorrodedPipeAssessment(outer_diameter_m=0.508, wall_thickness_m=0.0074, smys_mpa=359.0)

    # 1. analytic defect-free limit
    eps = 1e-9
    p_free = pipe.burst_pressure_modified_b31g_mpa(eps, 0.14)
    expected_free = (359.0 + 69.0) * 2.0 * 0.0074 / 0.508
    results["analytic_limit"] = {
        "computed": p_free, "expected": expected_free,
        "passed": abs(p_free - expected_free) / expected_free < 1e-6,
    }

    # 2. published worked example (EML-4 worksheet, class factor 0.72)
    p_fail = pipe.burst_pressure_modified_b31g_mpa(0.00197, 0.140)
    target_fail_mpa = 7.80988 / 0.72
    results["worked_example"] = {
        "computed_mpa": p_fail,
        "target_mpa": target_fail_mpa,
        "deviation_pct": 100.0 * (p_fail - target_fail_mpa) / target_fail_mpa,
        "passed": abs(p_fail - target_fail_mpa) / target_fail_mpa <= 0.02,
    }

    # 3. ordering vs original B31G
    p_orig = pipe.burst_pressure_original_b31g_mpa(0.00197, 0.140)
    results["ordering"] = {"modified": p_fail, "original": p_orig, "passed": p_fail > p_orig}

    # 4. monotonicity in depth
    depths = [0.001, 0.002, 0.003, 0.004, 0.005]
    pressures = [pipe.burst_pressure_modified_b31g_mpa(depth, 0.140) for depth in depths]
    results["monotonic_depth"] = {
        "pressures": pressures,
        "passed": all(pressures[i] > pressures[i + 1] for i in range(len(pressures) - 1)),
    }
    return results


def test_analytic_limit():
    assert _compute_results()["analytic_limit"]["passed"]


def test_worked_example():
    assert _compute_results()["worked_example"]["passed"]


def test_ordering_vs_original():
    assert _compute_results()["ordering"]["passed"]


def test_monotonic_in_depth():
    assert _compute_results()["monotonic_depth"]["passed"]


if __name__ == "__main__":
    results = _compute_results()
    for name, result in results.items():
        print(f"{name}: {'PASS' if result['passed'] else 'FAIL'} -> {result}")
    all_passed = all(result["passed"] for result in results.values())
    print("ACCEPTANCE:", "PASSED" if all_passed else "FAILED")
    sys.exit(0 if all_passed else 1)
