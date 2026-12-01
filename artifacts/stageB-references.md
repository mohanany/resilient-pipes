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
