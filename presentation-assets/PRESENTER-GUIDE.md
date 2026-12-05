# Presenter guide — Resilient Pipes (qBraid/GTI hackathon)
# Every chart: what it shows, what to say, the one number to remember.

## Slide order & narrative arc (11 slides including the opening frame, ~6 minutes)

### 0. chart0_problem.png — opening slide: the problem itself
SHOW: pipeline cross-section with pre-existing defect + the threat chain to operator decisions.
SAY: "Hydrogen accelerates fatigue crack growth an order of magnitude; corrosion defects
already populate these lines; and every decision — blend, reassessment, inspection — is made
with sparse indirect evidence about what is happening inside the steel."
NUMBER: ~10x fatigue acceleration (ASME CC2938 design curves).

### 1. chart12_pipeline.png — "We asked a different question"
SHOW: the full evidence-gated pipeline.
SAY: "Everyone asks 'what can quantum compute?' We inverted it: propagate every
candidate quantum improvement through the validated engineering chain and ask —
does any operator decision change? This pipeline is the project."
NUMBER: two quantum verdicts — computing REFUTED, sensing CONDITIONALLY SUPPORTED.

### 2. chart6_helpr_validation.png — "The chain is not ours, it is the industry's, verified"
SHOW: HELPR reproduction of the Sandia published reference case.
SAY: "Before believing any of our numbers, we reproduced Sandia's own structural
example with their own solver. Everything downstream stands on this."
NUMBER: 0.991 reproduction ratio / initial-K match within tolerance.

### 3. chart7_b31g_validated.png — corrosion side validated
SHOW: B31G burst-pressure validation.
SAY: "The corrosion half of the challenge is anchored the same way — the standard
industry method, validated, deviations quantified."
NUMBER: 0.012% deviation.

### 4. chart1_o2_refutation.png — first quantum-computing refutation
SHOW: why passivation/surface chemistry uncertainty does not flip decisions.
SAY: "Candidate one: quantum chemistry for oxygen-passivation kinetics. Elegant —
and irrelevant. Even perfect energies move no integrity decision at service conditions."
NUMBER: the decision margin is insensitive across the full plausible parameter range.

### 5. chart5_trap_window.png — second refutation, with the window shown honestly
SHOW: the trap-binding-energy sensitivity window.
SAY: "Candidate two: hydrogen trap energies. Sensitivity exists ONLY inside a narrow
0.4-0.55 eV occupancy window — and measured embrittlement-relevant traps sit below it.
We show the window instead of hiding it: that is what evidence discipline means."
NUMBER: window 0.4-0.55 eV; measured traps mostly below.

### 6. chart3_dd_verdict.png — sensing physics corrected and settled
SHOW: the dynamical-decoupling verdict.
SAY: "For sensing we did the physics honestly: AC sensing bands miss the damage
signal — quasi-static stray fields are where the information lives. Passive, not pulsed."

### 7. chart8_integration_demo.png — THE HEADLINE (spend most time here)
SHOW: crack depth vs days, detection point, lead-time arrow.
SAY: "The complete chain, executable: crack grows under a hostile hydrogen storage
cycle; a passive magnetic monitor at the idealized simulated noise floor detects growth and
the operator gets more than a year of warning in the nominal case. This is the sensor-to-decision demo, run end-to-end."
NUMBER: median lead time 382 days vs 90-day intervention requirement — 4.2x margin.

### 8. chart9_detection_stats.png — "and it is statistics, not a single lucky run"
SHOW: detection probability bars + Monte-Carlo summary.
SAY: "4096 Monte-Carlo trials with documented noise and a 5% false-alarm budget.
Detection performance is a distribution, and we report it as one."
NUMBER: noise floor 164 pT/rtHz, false-alarm alpha 5%.

### 9. chart10_qbraid_cloud.png — "the quantum stack is real, not a diagram"
SHOW: cloud-vs-local Ramsey agreement on qBraid.
SAY: "We did not just simulate locally: the sensing qubit experiment ran on qBraid
cloud infrastructure — job IDs recorded, zero cost, agreement within shot noise.
The same stack hosts the VQE chemistry chain."
NUMBER: max cloud-vs-ideal deviation 0.0055, cost 0.0 credits.

### 10. chart4_passive_niche.png — close with the honest niche
SHOW: where passive quantum magnetic sensing wins.
SAY: "We end where the evidence ends: continuous passive monitoring of damage at
critical locations — a narrow niche where classical sensors fail for physical reasons.
That honesty is the deliverable: a map of where quantum helps, where it does not, and why."

## Backup slides
- chart2_timescale_compression.png — why continuous monitoring beats periodic ILI.
- chart11_spin_scan.png (when chemistry completes) — quantum-chemistry provenance:
  ground spin states computed, not hard-coded; regenerate via make_new_charts.py.

## If judges ask "so does quantum computing help at all?"
Answer: "For alloy DESIGN rather than asset management, trap-energy accuracy inside
the window may matter — we scoped that honestly in the report. For operating pipelines:
no, and we prove it rather than assert it. That is what a decision-relevant assessment looks like."

## Addendum 2026-12-05 — post-review corrections (USE THESE ANSWERS)

### chart14_stress_test.png — the honest robustness chart
Shows WHERE monitoring breaks: robust to 1 nT/rtHz, collapse at 10 nT.
USE when asked "how real is the 100% detection?" — answer: detection is robust
across every realistic sensor class including single-NV; the breaking point is
measured, not assumed; slower-growth service is the declared next scan.

### If judges ask about classical competition (IMPORTANT — corrected)
"Fluxgate matches NV noise floors at ~1 pT/rtHz — we verified this in review
and corrected the submission. There is NO quantum sensitivity advantage.
The surviving niche is drift stability: fluxgate offset drifts 2.5 nT/K, an
absolute atomic reference does not. That narrower claim is what we defend."

### Language correction
Say "not decision-relevant under stated assumptions" — not "refuted" — for the
quantum-computing candidates. The trap-binding argument rests primarily on the
classical TDS measurement advantage, documented honestly in the submission.
