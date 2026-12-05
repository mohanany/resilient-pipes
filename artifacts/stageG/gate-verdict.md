# Stage G verdict — quantum sensing feasibility, evidence-gated

Date: 2026-12-02; substantially revised 2026-12-05 after external review.
All four predeclared gates evaluated. The revision corrects three defects
identified in review: (1) the 164 pT/rtHz figure was an idealized single-qubit
primitive misused as a device noise floor; (2) the classical competition was
scoped too narrowly (MMM only) — fluxgate at ~1 pT/rtHz matches or beats NV
ensembles; (3) detection claims lacked stress testing. Corrections narrow the
niche further but make it precise.

## What was built

1. `magnetic_forward_model.py` — detection requirement (+/-2.5% wall depth
   resolution) and anchored field-falloff table. Naive point-dipole model
   rejected after producing nonphysical near-field values; replaced by anchored
   cubic falloff (declared parametric limitation, not finite-element).
2. `nv_ramsey_simulation.py` — qubit-level Ramsey protocol verification on
   qiskit BasicSimulator. **What this artifact is:** verification that the
   measurement primitive's physics (fringe shape, gamma scaling, quadrature
   inversion) is correct. **What it is NOT:** a sensitivity prediction for any
   real device — the simulation assumes perfect readout contrast, perfect
   pulses, and no optical collection loss. The resulting 164 pT/rtHz figure is
   the idealized quantum limit of the primitive only. Real single-NV devices
   operate in the nT/rtHz class (contrast C~0.2-0.3, percent-class photon
   collection); ensemble devices span pT-nT/rtHz depending on optics and
   readout (Measurement review 2026, doi:10.1016/j.measurement.2026.122735).
3. `src/integration/stress_test.py` — reviewer-driven noise scan locating the
   detection breaking point (`artifacts/integration/stress_test_noise_scan.json`).

## Corrected device landscape (documented values)

| sensor | noise floor | monitoring-relevant weakness | source |
|---|---|---|---|
| MMM (metal magnetic memory) | ~0.5 uT/rtHz | procedural, inverse-problem ambiguity | as previously documented |
| Fluxgate | ~1 pT/rtHz typical; best 35 fT/rtHz | **offset drift ~2.5 nT/K**; no absolute reference | Janosek fluxgate review (PMC7926354); AIP non-cryogenic sensor review (doi:10.1063/5.0167372) |
| TMR/MTJ | ~100 pT/rtHz commercial; 0.94 pT/rtHz best laboratory | 1/f noise at low frequency; drift | NVE low-frequency noise study (Tondra 2005); sub-pT MTJ (doi:10.35848/1882-0786/ac3809) |
| SQUID | 2-5 fT/rtHz | requires cryogenic cooling — impractical for distributed pipeline deployment | AIP review, ibid. |
| OPM (quantum) | pT/rtHz unshielded Earth-field heads; fT/rtHz SERF (shielded) | cost, maturity at prototype class | Measurement review 2026, ibid. |
| NV ensemble (quantum) | pT-nT/rtHz depending on optics | microwave delivery, readout overhead | Measurement review 2026, ibid. |

**The decisive correction:** fluxgate — classical, mature, cheap, room-
temperature — matches the NV ensemble noise floor. There is therefore
**no quantum sensitivity advantage for detection**. The MMM-only comparison
in the original draft was a straw man, caught in review.

## Where a quantum advantage survives: stability, not sensitivity

For *monitoring* (months-years at one location), the limiting factor is not
the noise floor but **drift**: fluxgate offset drift ~2.5 nT/K means a +/-10 K
seasonal/diurnal swing produces ~25 nT of apparent signal — which our stress
test shows is inside the detection failure zone (breaking point between
1 and 10 nT/rtHz). OPMs measure an atomic resonance frequency: the reading is
an absolute frequency measurement with no gain drift and no recalibration.
This is exactly the conclusion of the 2026 infrastructure review: "repeatability
under field variability is more important than the best laboratory noise floor".
The surviving quantum niche is therefore precisely: **maintenance-free,
calibration-free long-term passive monitoring where sensor drift, not noise,
is the classical failure mode** — and even there, engineered thermal
stabilization of fluxgates (+/-0.1 K -> 0.25 nT drift) is a classical
countermeasure that must be beaten on cost/practicality, not physics. G4
(cost) remains OPEN and is now decisive for the niche.

## Gate evaluation

### G1 — measurement-chain test

Passive SMFL regime table unchanged (parametric anchored bands):

| standoff | passive SMFL band (order-of-magnitude) | MMM floor 0.5 uT | pT-class sensors (fluxgate OR quantum) |
|---|---|---|---|
| 10 mm | 8-200 nT | fails | detectable |
| 20 mm | 1-25 nT | fails | detectable |
| 50 mm | 0.06-1.6 nT | fails | marginal |

VERDICT G1: PASSED CONDITIONALLY — but the passing class now includes
classical fluxgate/TMR, not quantum sensors alone. The quantum-only claim
in raw detection is withdrawn. What remains quantum-distinctive is the
drift-free absolute reference (OPM) for multi-year unattended deployment.

### G2 — engineering-value test

Unchanged: conversion chain validated end-to-end (HELPR 0.991 reproduction,
B31G 0.012%). VERDICT G2: PASSED.

### G3 — classical race

Corrected and narrowed: classical competition is fluxgate/TMR/fluxgate-array,
not MMM alone. On noise floor the race is a tie. On stability the quantum
(OPM absolute reference) wins the physics but classical thermal stabilization
is an engineering countermeasure. VERDICT G3: QUANTUM ADVANTAGE SURVIVES ONLY
IN THE LONG-TERM STABILITY DIMENSION, subject to the G4 cost comparison.

### G4 — cost versus safety value

Still not quantified. Now decisive: if fluxgate + thermal control beats OPM
cost by orders of magnitude, the niche may close entirely. VERDICT G4: OPEN —
and elevated to the critical open question of the sensing branch.

## Stress-test result (new, reviewer-driven)

Noise scan at fixed truth case (`artifacts/integration/stress_test_noise_scan.json`):

| noise floor | device class | P(detection before failure) | median lead time |
|---|---|---|---|
| 1-10 pT/rtHz | fluxgate, ensemble NV, OPM | 1.000 | ~420 days |
| 100 pT/rtHz | commercial TMR | 1.000 | ~396 days |
| 1 nT/rtHz | single NV, compact heads | 1.000 | ~261 days |
| 10 nT/rtHz | degraded field sensor | **0.380** | **~31 days — FAILS** |

Detection is robust down to the single-nT class in the fast-growth hostile
scenario, with a sharp breaking point between 1 and 10 nT/rtHz. Honest caveats:
the result depends on the parametric transfer law and the fast-growth scenario;
slower-growth realistic transmission service compresses the signal and will
move the breaking point to lower noise — flagged as the next scan to run.

## Scientific verdict (corrected)

Quantum magnetometry for pipeline integrity monitoring is **conditionally
supported in a narrower, precisely defined niche**: long-term passive
monitoring where the deciding factor is sensor drift stability rather than
sensitivity, and where quantum absolute-reference measurement (OPM class)
outperforms drifting classical sensors without maintenance infrastructure.
The noise-floor-based quantum advantage is withdrawn. The niche's survival
now depends on the G4 cost analysis.

## Honest limitations

- Forward model parametric (anchored bands, cubic falloff), not finite-element.
- Ramsey artifact verifies protocol physics only; it is not a device
  sensitivity prediction, and no document should cite 164 pT/rtHz as one.
- Stress test used the hostile fast-growth scenario; realistic transmission
  service has weaker signal accumulation and needs a dedicated scan.
- Drift analysis uses the fluxgate literature offset coefficient (2.5 nT/K);
  temperature-stabilized fluxgate performance must be costed before the niche
  is claimed defensible.
