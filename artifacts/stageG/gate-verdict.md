# Stage G verdict — quantum sensing feasibility, evidence-gated

Date: 2026-12-02. All four predeclared gates from the Stage E decision evaluated.

## What was built

1. `magnetic_forward_model.py` — detection requirement (+/-2.5% wall depth resolution
   to halve the Stage E life-uncertainty band) and anchored field-falloff table.
   Naive point-dipole model rejected in-document after producing nonphysical
   near-field values (tens of tesla at 1 mm); replaced by anchored cubic falloff.
2. `nv_ramsey_simulation.py` — actual qubit-level Ramsey protocol simulation on
   qiskit BasicSimulator (local, free). Verified fringe physics: cosine fringe
   with revival, correct gamma scaling. Measured idealized single-center floor
   164 pT/sqrt(Hz), 37 nT single-shot resolution at 4 us evolution.

## Gate evaluation

### G1 — measurement-chain test (detect what classical cannot at same standoff)

AUDIT CORRECTION (2026-12-02): the table above as originally drafted mixed two
physically different regimes. Corrected and separated below.

**Active MFL-class inspection** (pipe magnetized near saturation, mT fields):
the original numbers (1-10 mT at 2 mm decaying to 0.06-0.64 uT at 50 mm) apply
to this regime only. In this regime classical sensors suffice at short standoff
and the quantum case is weak — as documented in G3.

**Passive self-magnetic flux leakage (SMFL)** — the regime our monitoring
thesis actually claims: no magnetizer, geomagnetic-field-driven stress
magnetization. Literature anchor: stress-induced SMFL variation of at most
~25 uT measured AT THE SURFACE near a stress concentration in a 5 mm steel
plate under cyclic loading in Earth's field (doi 10.3233/JAE-180031). Using
the same anchored cubic falloff model (declared parametric limitation):

| standoff | passive SMFL band (order-of-magnitude) | MMM floor 0.5 uT | ensemble NV floor (pT-fT class) |
|---|---|---|---|
| 2 mm | 1-25 uT | marginal/detectable | trivially detectable |
| 10 mm | 8-200 nT | **below floor — fails** | detectable |
| 20 mm | 1-25 nT | **fails** | detectable |
| 50 mm | 0.06-1.6 nT | **fails** | marginal/detectable |

VERDICT G1: PASSED CONDITIONALLY — in the PASSIVE regime the classical MMM
floor is already exceeded at ~5-10 mm standoff, i.e. the quantum-only regime
begins EARLIER than the originally drafted ~20 mm (which was computed with
active-MFL magnitudes). The correction strengthens the niche: passive fields
are micT-nT class, coating and insulation thicknesses alone place the sensor
in the quantum-only regime. Honest caveat unchanged: below a few mm standoff
with direct surface access, classical suffices and there is no quantum
advantage.

### G2 — engineering-value test (signal converts to life prediction)

The conversion chain exists and is verified end-to-end: depth -> HELPR fatigue
life (validated, 0.991 reproduction) and depth -> Modified B31G burst pressure
(acceptance-tested at 0.012% deviation). Depth resolution +/-2.5% wall halves
the life-uncertainty band per the Stage E sensitivity curves. VERDICT G2: PASSED.

### G3 — classical MMM race

Two-sided result, honestly negative-leaning:
- MMM classical floor 0.4 A/m (0.5 uT) is beaten by ensemble NV by orders of
  magnitude in raw sensitivity — BUT the review's core finding is that field
  performance is procedurally limited (magnetic history, inverse-problem
  ambiguity), not noise-floor limited. Sensitivity alone does not win the race.
- Sharper blow: 2025 classical MFL lift-off compensation already achieves
  2.0-2.9% depth error at 3-4 mm standoff in laboratory conditions — at the
  requirement level. The quantum case must therefore NOT be argued for active
  inspection of clean accessible pipe.
- The defensible quantum niche: passive un-magnetized monitoring at long
  standoff / through insulation / low-frequency drift — where coils physically
  vanish and MMM floors are exceeded. VERDICT G3: PASSED ONLY IN THE PASSIVE
  LONG-STANDOFF NICHE, not as a general replacement.

### G4 — cost versus safety value

Not yet quantified (requires OPM/NV hardware cost data and inspection-cost
baselines — a literature task, not done in this stage). VERDICT G4: OPEN.

## Scientific verdict

Quantum magnetometry for pipeline integrity monitoring is **conditionally
supported**: the measurement chain closes only in the passive long-standoff
niche, and the value claim must be framed as extending coverage where classical
methods physically fail — not as improving routine inspection where classical
compensation methods already meet requirements.

## Honest limitations

- Forward model is parametric (anchored bands, cubic scaling outside near field),
  not a finite-element solution. Orders of magnitude reliable; exact fields not.
- Ramsey simulation is idealized qubit-level (perfect readout). Real contrast
  and photon collection degrade single-center sensitivity to nT/sqrt(Hz) class;
  ensemble scaling is literature-based, not simulated.
- The 0.1 mm perpendicular resolution of the Zhou NV imager is a demonstrated
  lab result on 316 stainless plates, not a pipeline field demonstration.
