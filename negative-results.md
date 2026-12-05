# Negative Results and Dead Ends

- Direct non-browser HTTP access to PHMSA pages/files returned 403 in this environment. Browser automation on the public page worked for reading links and downloading the flagged-incident ZIP.
- The annual gas transmission/gathering ZIP is large in the browser context (about 109 MB after browser-side retrieval), so it was not mirrored into the workspace during this scoping pass. It remains necessary later for exposure denominators.
- Materials Project API access now works (user-provided key stored in approved secrets location). Remaining limitation: MP contains only ideal bulk crystal entries for Fe-H, all metastable/theoretical. There are no direct entries for interstitial H trapped at defects/grain boundaries in bcc steel, so MP data seed model design but cannot parameterize hydrogen trapping by themselves.
- Pure incident-only PHMSA data is not enough for calibrated prediction of pipeline-segment risk because there are no non-incident exposure rows.
- Claiming near-term quantum advantage for tabular incident prediction is not credible from current evidence; encoding cost, small data size, strong classical baselines, and lack of demonstrated practical QML advantage all oppose it.

## Correction log — 2026-11-30 self-audit (prompted by operator review)

1. RETRACTED: sensitivity v1 "air" row was actually 1% H2 (blend floored via max(blend,0.01)).
   CC2938 at 1% H2 is already ~10x the air Paris rate at high dK. v1's "4.5x life reduction"
   claim was wrong. v2 uses the air Paris curve for the 0% case.
2. RETRACTED: "b hits bounds in 57%/64% of samples" was a bogus metric — threshold 2.9 vs
   actual bound 5.0. Honest metric: 0% (X65) and 7% (X52). Non-identifiability evidence now
   rests on X52's wide xi credible interval [0.26, 0.96], which remains valid.
3. CORRECTED: degradation.py initially used an invented non-standard saturation form;
   replaced with the literature Mandal form xi + (1-xi)exp(-eta*C^b). The apparent xi
   contradiction (0.82 vs 0.18) was a parameterization difference, not a numerical error.
4. RETRACTED: "no published FCG data with controlled impurities" — false. Somerday et al.
   2013 (Acta Mater.) measured X52 FCG in H2 with 10-1000 vppm O2 and published a physics
   model (O2 diffusion in crack channel + competitive adsorption passivation). Our simple
   uptake inhibition model is strictly weaker than published work; replacing it with the
   Somerday framework is the correct next step.
5. NOTED: v1 scenario (167 MPa cyclic range, R=0.5) was unrealistic for transmission
   service. v2 uses R=0.9 (transmission) and R=0.57 (storage-like) per published analyses.

## Sensitivity v2 corrected findings (X52-class, OD324/t12.7, a/t=0.25, 245 MPa hoop)
- R=0.9 transmission cycling: no failure within 1e6 cycles (~2700 yr) at ANY blend or
  toughness state — pressure cycling regime dominates everything.
- R=0.57 storage-like cycling: air 373 yr; 25% blend 7.8 yr (~48x reduction);
  100% H2 5.1 yr. Toughness degradation adds only modest further reduction (~8-12%).
- Consistent with Sandia's published conclusion: blending ratio is secondary;
  pressure cycling management and defect condition dominate risk.

## Correction log 2 — second self-audit of the "corrected" v2 study

6. RETRACTED: all v2 lifetimes (373 / 7.8 / 7.2 / 5.1 / 4.5 yr). The script passed the
   maximum hoop stress (245 MPa) into an argument treated as MEAN stress, so the R=0.57
   case ran at 312 MPa max stress (87% of X52 SMYS) and R=0.9 at 258 MPa.
   With max stress held at 245 MPa the same integrator gives, for R=0.57:
   air 770 yr, 25% H2 35 yr, 100% H2 19 yr. These are NOT adopted either (item 8).
7. RETRACTED: "toughness degradation adds 8-12%". At 245 MPa the X65 critical depth is
   capped at the wall thickness for both air and degraded toughness, so the effect is zero
   in that scenario; the 8-12% was an artifact of the inflated stress. The scenario was
   also labelled X52 while using X65 toughness data.
8. BENCHMARK FAILURE: fatigue.py does not reproduce Sandia's published example for the
   same geometry (starting Kmax 27.5 vs 33 MPa.sqrt(m); spurious blend dependence at
   R~0.5). The constant geometry factor is the likely cause. The homemade integrator must
   not be used for quantitative claims; HELPR's solver replaces it.
9. STILL TRUE across v1, v2 and the recomputation: pressure-cycling regime dominates;
   at R=0.9 no growth to failure within 1e6 cycles at any blend.

## Acceptance test PASSED — HELPR reproduces Sandia benchmark (2026-11-30)

artifacts/analysis/acceptance/sandia_benchmark_acceptance.py reproduces the Sandia
H2IQ transmission-pipe example (OD 324 mm, t 12.7 mm, 200 bar, a/t=0.25, 2c=40 mm,
R=0.5, 100% H2, X52):

- HELPR initial Kmax = 33.01 MPa.sqrt(m) vs Sandia published 33.0 — deviation 0.04%
- Hoop stress self-check: 245.1 MPa = 68.3% SMYS, matching the slides' "~68% SMYS"
- 838.8 cycles to a/t=0.8 under these (aggressive) conditions

Every input carries provenance class per NUMERIC-PROVENANCE.md. Two flagged assumptions:
temperature 293 K (not in slides) and +/-10% tolerance (declared engineering tolerance).
The homemade integrator in fatigue.py is now RETIRED for quantitative use; HELPR's
solver is the quantitative engine. Platform validated — sensitivity analysis may proceed
inside HELPR.

## Cleanup 2026-12-01 — numeric provenance enforced in src/
- Removed: fatigue.py, sensitivity_study.py, end_to_end_demo.py (retired, failed benchmark).
- assessment.py: geometry factor and reliability level have no defaults any more.
- uptake.py: calibration derived from the committed table instead of hardcoded numbers.
- validate_degradation_posterior.py: scatter derived from replicates, not assumed 0.03.
  Result shift: X52 xi 90% CI [0.26, 0.96] -> [0.35, 0.95]; X65 unchanged [0.80, 0.85].
- Scope limit of the acceptance test, stated explicitly: it verifies only the initial
  stress-intensity solution (Kmax). Crack-growth life is NOT benchmarked yet.

## Access gaps 2026-12-01
- phmsa.dot.gov annual-report page: Akamai "Access Denied" from this environment.
  Workaround candidates: Zenodo/PUDL archive, data.transportation.gov portal. OPEN.
- Zenodo API record 7683351: empty response. OPEN.


## Stage B PASSED — HELPR crack-evolution life validated against independent measurement (2026-12-02)

artifacts/analysis/acceptance/ipc2024_life_validation.py reproduces the IPC2024-134173
subscale pipe test (ASTM A53, OD 60.3 x WT 3.91 mm, internal EDM notch a=2 mm / 2c=20 mm,
69-276 bar cycling, pure H2):

- Our HELPR: 343.8 cycles to a/t=0.8 vs the paper's own HELPR number 347 — ratio 0.991
- Measured life: 636 cycles. HELPR is conservative (344 < 636), confirming the paper's
  central published finding one-sidedly as required.
- This upgrades the platform validation from the initial-Kmax-only check to full
  crack-evolution life. Caveat: fracture resistance input (55) is ASSUMED — not stated
  in the paper for this configuration; and hoop stress here is 97% SMYS by test design.


## Stage P milestone — exposure-normalized corrosion rates computed (2026-12-02)

artifacts/analysis/validate_phmsa_mileage.py + phmsa_corrosion_rates.py:
- Annual-report mileage extraction validated against PHMSA's own published table:
  transmission totals within 0.2-0.5% for 2022-2024 (gathering within 0.4%);
  2019/2021 deviate up to 1.8% (snapshot-timing artifact, documented caveat).
- First exposure-normalized rates: corrosion incidents on gas transmission lines
  run 0.033-0.103 per 1000 mile-years (significant-only: 0.03-0.08) over 2018-2024.
- Caveats recorded in artifacts/analysis/phmsa_corrosion_rates.json: numerator
  includes gathering/UNGS incidents (rate slightly biased up); pre-2022 gathering
  exposure under-reported; transmission-only is the consistent baseline.
- Validation-artifact caveat added 2026-12-03: `phmsa_mileage_validation.json`
  is internally inconsistent. Every yearly entry contains a column-detection
  error, yet the top-level `validation_passed` is true because the script applies
  `all()` only to entries containing `within_1pct`; with zero successful entries
  the test passes vacuously. The mileage-agreement statement therefore relies on
  direct comparison of the exposure totals in `phmsa_corrosion_rates.json` with
  the published reference constants embedded in `validate_phmsa_mileage.py`, not
  on the artifact's `validation_passed` flag. Source and artifact were left
  unchanged under the documentation-only constraint.


## Session data acquisitions (2026-12-02)

- H2IQ slides correct file finally obtained: artifacts/stageA/h2iq-march2022.pdf
  (valid PDF from energy.gov — the challenge-file link works, earlier failure was
  a wrong URL).
- Four Sandia conference papers archived: IPC2024-134173, PVP2022-84757,
  PVP2024-122529, PVP2024-123477 (all open OSTI fulltexts).
- Coelho 2022 npj corrosion-ML review archived in artifacts/stageK/.
- PVP2024-122529 confirms HELPR's CC2938 implementation matches the published
  design-curve basis: fugacity pressure correction sqrt(f/f_ref), f_ref = 106 MPa,
  justified via Sieverts' law [H] = S*f^0.5.

## 2026-12-02 — REFUTED: hydrogen amplifies the value of depth-sizing precision

Hypothesis under test (declared before execution in
artifacts/stageE/hydrogen_vs_air_depth_sensitivity.py): fatigue-life sensitivity
to depth-measurement error is larger in hydrogen than in air, which would make
sizing precision worth more in hydrogen service specifically.

Result at the validated IPC2024 reference case (same pipe, same cycling, same
fracture resistance, isolating the growth-law effect):
  hydrogen life ratio shallow/deep: 1.965
  air life ratio shallow/deep:      1.915
  amplification factor:             1.026 — statistically indistinguishable from 1.

Physical interpretation: depth sensitivity enters through the K(a) geometry
integral, which both environments share; the hydrogen acceleration scales all
lives down by ~35x (344 vs 11941 cycles) but does not change the RELATIVE
sensitivity to depth error.

CONSEQUENCE FOR THE MISSION: the candidate novel-value framing "precision is
worth more in hydrogen because sensitivity is amplified" is refuted. Any
hydrogen-specific value argument must NOT use sensitivity amplification. The
remaining candidate framing is timescale compression (absolute life 35x shorter
makes episodic inspection spacing infeasible, pushing toward continuous
monitoring) — a different mechanism, not yet validated, to be tested on its own
evidence rather than assumed.

Caveat documented: single reference case, identical fracture resistance in both
environments (unrealistic for air), small depth band. The refutation is strong
for the reference case; generality unchecked.

## 2026-12-02 — REFUTED: dynamical decoupling for pipeline monitoring frequencies

First DD band-matching implementation produced absurd values (1e-40 T/sqrtHz)
because noise was normalized without modeling signal coupling through the
protocol filter — implementation error documented and corrected in
artifacts/stageG/dd_band_design.py. The CORRECTED physics then exposed a deeper
design-level negative result: NV coherence times (~ms) place all DD passbands
at kHz, while pipeline monitoring signals live at mHz-Hz. No pulse sequence
bridges three-to-six decades. Dynamical decoupling is the wrong tool for this
application; the correct quantum modality is DC continuous magnetometry
(OPM-style), consistent with why the infrastructure literature converges on
OPMs rather than pulsed NV schemes. The earlier submission-draft plan for
"band-matched DD sensor design" is hereby withdrawn as misconceived for this
spectrum — evidence-first revision, exactly as the framework intends.

## Audit corrections of 2026-12-02 (self-audit before submission)

1. **Ad-hoc DD filter approximation wrong by orders of magnitude** — the
   Gaussian bandpass x quadratic DC-zero manual filter in draft 2 of
   `dd_band_design.py` deviated from exact pulsed-sequence coupling by orders
   of magnitude (exact Hahn-echo coupling is LINEAR in f·T at low frequency,
   not quadratic; the CPMG row hit the numerical floor of the implementation).
   Replaced with exact piecewise coupling integrals in a numerically stable
   refactorized form (no catastrophic cancellation at small f·T), verified
   against the Hahn closed form to 1e-9. The qualitative conclusion was
   unaffected and is literature-confirmed: pulsed sequences refocus DC/slow
   fields by design; the correct modality for the mHz-Hz pipeline spectrum is
   continuous DC magnetometry.
2. **Active/passive regime mixup in gate table G1** — the original standoff
   table used active-MFL magnitudes (mT-class magnetization) while arguing a
   passive-monitoring niche. Passive SMFL literature anchors surface signals
   at <= ~25 uT (doi 10.3233/JAE-180031); corrected table places the
   quantum-only passive regime at ~5-10 mm standoff rather than ~20 mm. The
   correction STRENGTHENED the claimed niche.
3. **pytest collection breakage** — `test_corrosion_b31g_acceptance.py` ended
   in module-level `sys.exit()`, crashing pytest collection from the repo root
   with INTERNALERROR. Restructured into pytest test functions with the
   acceptance runner preserved under `__main__`. Root pytest is now green:
   24 passed.

## 2026-12-03 — quantum-chain completion caveats preserved

1. **Archived spin input was not reproducible as written.** The qpipe archive
   hard-coded Fe2 2S=6 without a spin-scan artifact. The fresh scan in
   `artifacts/quantum_chain/spin_scan.json` selects Fe2 2S=4 as the lowest
   **converged** scanned stationary point; several other spin points, including
   the archived Fe2 2S=6 point, did not report SCF convergence. This is evidence
   against silently reusing the archived input, not proof of a global SCF ground
   state.
2. **Finite-shot measurement noise is large relative to chemical accuracy.**
   The Fe2H statevector UCCSD-VQE result is 0.0004386 mHa from the exact
   frozen-SOMO active-space energy, but ideal grouped finite-shot measurement at
   4096 shots/group over 56 groups is 10.4459 mHa from the statevector energy
   (`artifacts/quantum_chain/vqe_local_result.json`). This measurement-cost
   evidence reinforces, but is not the basis of, the decision-level quantum
   computing refutation.
3. **Integration artifact field-name caveat.** In
   `artifacts/integration/integration_demo_result.json`, the field named
   `false_alarm_rate_validated` contains 3.490580546464209 and therefore cannot
   be a probability. Inspection of `src/integration/run_demo.py` shows that it
   receives the threshold multiplier returned by the calibration helper; the
   calibrated Tesla threshold is separately recorded as
   `detection_threshold_tesla`. The integration headline numbers do not depend
   on interpreting the misnamed field as a probability. Separately, comments in
   `src/integration/case_definition.py` describe sensitivity scans, but the
   committed `integration_demo_result.json` contains only the nominal case; no
   sensitivity-scan output artifact was found. The source and artifacts were
   left unchanged under the documentation-only constraint.
4. **Ramsey artifact context fields predate the passive-regime correction.**
   `artifacts/stageG/nv_ramsey_result.json` still contains a
   `requirement_context` field band of 8-80 microT at 10 mm standoff inherited
   before the active/passive regime correction. Those context numbers must not
   be reused; the corrected passive-SMFL interpretation is in
   `artifacts/stageG/gate-verdict.md`. The measured Ramsey sensitivity floor and
   shot protocol in the same JSON are unaffected because they depend only on the
   simulated scan, slope, shots, evolution time, and visibility model.

## Corrections from external review (2026-12-05)

Independent review of the README caught three further defects. Documented per
the negative-evidence rule — these are retractions/narrowings of earlier claims.

### 1. The 164 pT/rtHz figure was misused as a device noise floor
The number is the idealized quantum limit of the single-qubit Ramsey primitive
(perfect readout, perfect pulses). It was used as the measurement noise floor
in the integration demo. Real single-NV devices are nT/rtHz class; ensembles
span pT-nT/rtHz. Corrected: the Ramsey artifact is now documented as protocol
physics verification only. The integration demo noise floor is superseded by
the stress-test scan (below). All documents/figures citing 164 pT/rtHz as a
device floor corrected.

### 2. MMM was a straw-man classical competitor
The original G1/G3 comparison pitted quantum sensors against MMM (0.5 uT floor).
Review established that fluxgate — classical, mature, room-temperature —
reaches ~1 pT/rtHz (best 35 fT/rtHz), matching or beating NV ensembles. TMR
reaches 100 pT/rtHz commercial, 0.94 pT/rtHz laboratory. The noise-floor-based
quantum advantage claim is WITHDRAWN. What survives: fluxgate offset drift
~2.5 nT/K degrades long-term unattended monitoring, while OPM measurement is
an absolute atomic-frequency reference. The niche narrows to drift-limited
long-term passive monitoring and its survival now depends on the open G4 cost
question (thermally-stabilized fluxgate is the classical countermeasure).

### 3. Detection claims were single-point, not stress-tested
P(detection)=1.0 at the nominal noise floor proved chain connectivity, not
performance robustness. Corrected with a measured scan: robust P=1.000 from
the pT class down to 1 nT/rtHz (median lead 261 days at 1 nT), collapse to
P=0.38 at 10 nT/rtHz. Breaking point between 1 and 10 nT/rtHz — in the hostile
fast-growth scenario and under the parametric transfer law. Slower-growth
transmission service compresses the accumulated signal and remains an open
scan (declared next work).

### Verdict-language softening
"REFUTED" for quantum-computing candidates replaced by "not decision-relevant
under stated assumptions". The trap-binding non-relevance rests primarily on
the classical measurement argument (TDS/permeation characterize existing steel
directly), not on the Fe2H cluster calculations, which do not represent
pipeline-steel microstructure. The passivation inversion is scoped to the
tested service regimes within the validated model.
