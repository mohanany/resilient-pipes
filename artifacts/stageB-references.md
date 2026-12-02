# Stage B — reference identification (partial, from HyBlend CRADA final report CRD-21-17525)

## The correct validation reference
The Sandia/HyBlend validation of HELPR fatigue life is NOT the slides Kmax=33 example
(that is only the stress-intensity check, already passed at 0.04%). The actual
life-prediction validation is:

1. **San Marchi et al., IPC2024-134173** — HELPR fatigue-life predictions vs measured
   subscale pipe tests (NPS 2 Schedule 40, pressure cycling >300 bar, engineered
   internal/external defects). KEY PUBLISHED FINDING: fracture-mechanics fatigue-life
   predictions are CONSERVATIVE vs measured life, attributed to crack nucleation
   cycles not modeled (predictions assume growth from first cycle).
   => Stage B acceptance must therefore be one-sided: HELPR life <= measured life
      (conservative direction), not two-sided agreement.
2. San Marchi et al., PVP2022-84757 — K-controlled combined fatigue+fracture test methods.
3. San Marchi et al., PVP2024-122529 — fatigue design curves approved in ASME B31.12
   Code Case 220 (upper bound on fatigue for tested conditions; capture H2 partial
   pressure and stress ratio effects).
4. Agnani et al., PVP2024-123477 — pressure dependence: sqrt(fugacity) regime at low
   driving force, pressure-independent at high dK; convergence to moist-air rates at
   low pressure/low dK.

## Open question flagged for next session
HELPR acceptance script uses growth model "code_case_2938"; report says design curves
are in Code Case 220. Relationship between CC 220 and CC 2938 must be pinned before
the life validation (which code case do the published IPC2024 predictions use?).

## Access status
None of the three PVP/IPC papers downloaded yet. All are conference papers — check
OSTI/h-mat for open versions first.

## HELPR source inspection (verified from installed package, 2026-12-01)

HELPR implements FOUR crack-growth models:
1. `code_case_2938` — bilinear Paris law with fugacity correction:
   - lower-K regime: C = 3.5e-14 x fugacity_corr, m = 6.5
   - higher-K regime: C = 1.5e-11 (no fugacity correction), m = 3.66
   - structure matches published physics: pressure-dependent low-K regime and
     pressure-independent high-K regime (Agnani PVP2024-123477)
2. `g202006` — second hydrogen model present in code (roles/coefficients not yet read)
3. air reference curve: C = 6.89e-12, m = 3
4. generic Paris law

CORRECTED (after reading calc_fugacity_correction + environment.py in the HELPR
source and the Sandia papers PVP2024-122529 / SAND2024-13063J):
- The numbers 0.4286 and 2 are NOT fugacity multipliers; they are the R-ratio
  coefficients in the standard bilinear form:
    low-K:  C_eff = fugacity_ratio * 3.5e-14 * (1 + 0.4286*R)/(1 - R)
    high-K: C_eff =               1.5e-11 * (1 + 2*R)/(1 - R)
  where fugacity_ratio = sqrt(f / f_ref) is evaluated with reference_pressure = 106 MPa
  (Abel-Noble EOS, co_volume = 15.84 cm^3/mol).
- The fugacity/pressure dependence therefore acts ONLY on the low-dK branch; the
  high-dK branch is pressure-independent — exactly the regime structure reported in
  Agnani PVP2024-123477.
- Sandia states explicitly that the design curves of ASME B31.12 Code Case 220
  (pipelines) and revised ASME VIII-3 Code Case 2938-1 (pressure vessels) are
  mathematically identical except for the pressure term introduced in CC 220.
  HELPR's implemented `code_case_2938` is thus the correct engineering curve for
  pipeline use; no separate CC220 model exists in the package.

## What is executable NOW without new papers
- Deterministic crack-evolution curves (a/t, Kmax, cycles) for the Sandia example at
  R=0.5/0.7 in air/25%/100% H2 — reproducibility artifacts, not validation.
- True validation requires IPC2024-134173 measured pipe lives — not yet obtained.
