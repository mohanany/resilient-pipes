# Final report — Resilient Pipes qBraid/GTI hackathon mission

Date: 2026-12-02. Status: evidence-gated pipeline complete through Stage H.
Verdict vocabulary per workspace constitution: supported / partially supported / open / refuted.

## The one-paragraph answer

Quantum **computing** for hydrogen-passivation corrosion chemistry is **refuted**
as a contribution for this problem on sensitivity evidence: the candidate molecular
uncertainty (z_pass, factor ~60) does not flip any engineering verdict at any
realistic service frequency including compressor-ripple regimes, because required
inhibiting oxygen stays below the documented plausible-contamination band at
both uncertainty bounds — and the residual low-frequency physics gap is a
measurement gap, not a computation gap. Quantum **sensing** is **conditionally
supported** in a specific niche: passive magnetic monitoring of already-identified
critical locations at long standoff or through coatings, where classical methods
physically fail (coil insensitivity at mHz-Hz, passive signals falling below the MMM floor
at about 5-10 mm standoff in the corrected passive-SMFL table). It is honestly
**not supported** as a general replacement for
active inspection, where classical lift-off compensation already achieves 2-3%
depth error in laboratory conditions and permanent UT arrays trend depth at
0.025 mm accuracy.

## Verified quantitative chain (all acceptance tests passing)

| link | evidence | status |
|---|---|---|
| HELPR crack evolution | reproduces published IPC2024-134173 life prediction at ratio 0.991; measured life 636 vs predicted 343.8 cycles confirms conservatism | supported |
| Modified B31G burst model | reproduces independent industry worked example at 0.012% deviation; analytic limits exact | supported |
| PHMSA exposure normalization | mileage validated within 0.2-0.5% of published national table for 2022-2024; 2019/2021 deviations up to 1.8% documented; corrosion rates 0.033-0.103 per 1000 mile-years | supported |
| z_pass sensitivity inversion | critical O2 for inhibition spans 2.733e-6 to 9.902e-4 vppm across the tested z=0.1-6 endpoints and service-frequency cases — below the documented plausible-contamination band | supported |
| defect-depth sensitivity | +/-10% wall sizing swings fatigue life by factor 1.97 (HELPR); corrosion margin swings ~10% pressure / ~25% life-scale | supported |
| NV Ramsey quantum simulation | qubit-level protocol on local qiskit simulator, fringe physics verified; idealized single-center floor 164 pT/sqrt(Hz) — primitive verification only, withdrawn as device floor after review; realistic floors stress-tested in artifacts/integration/stress_test_noise_scan.json | supported (idealized primitive only) |
| magnetic forward model | parametric anchored cubic falloff; naive dipole model refuted and corrected in-document | partially supported |
| operator value | sizing improvement +/-10%t -> +/-2.5%t extends reassessment interval 3.18 years in reference scenario | partially supported (assumption-dependent) |

## Honest negative evidence (first-class per constitution)

1. Naive point-dipole near-field model produced nonphysical tens-of-tesla fields —
   refuted and replaced.
2. Stage C full digitization of Somerday multi-series curves remains density-limited
   partial (air curve only, verified).
3. Classical competition is stronger than initially assumed: 2025 lift-off
   compensation (2-3% depth error lab), permanent UT arrays (0.025 mm trending),
   gPIMS guided-wave continuous monitoring. The quantum niche narrowed accordingly.
4. MMM floor 0.5 uT is beaten in sensitivity, but field performance is procedurally
   limited — sensitivity alone wins nothing.
5. G4 cost gate: partially closed. ILI costs $4.5k-13k/mile; quantum hardware cost
   data not established — the cost case is argued only where classical coverage
   is physically absent, not on cost parity.

## What the hackathon deliverable claims, precisely

A quantum-magnetic fixed monitoring node for high-consequence pipeline locations
in hydrogen service, sensing passive stress/metal-loss magnetic signatures at
standoffs and frequencies where coils and MMM cannot operate, feeding depth
estimates into a validated remaining-life chain (HELPR + Modified B31G) that
converts directly into reassessment-interval and life-margin decisions. Every
load-bearing number traces to an acceptance test or a primary-source constant.

## Open items (documented, not hidden)

- G4 full cost quantification (quantum hardware cost per node vs value)
- API 1163 vendor-verified ILI sizing tolerance (currently assumed industry-typical)
- Stage C complete curve separation (air curve done; series density-limited)
- Independent research-integrity-auditor pass (recommended next step)
- Real NV readout noise simulation (contrast + photon collection) beyond the
  idealized qubit-level demonstration

## Postscript — 2026-12-03 execution completion

Three artifacts postdate the 2026-12-02 report body and are now part of the
mission evidence base:

1. The sensor-to-decision integration demo executed end to end. Its nominal
   idealized reference case reports median lead time 382.4477 days against an
   assumed 90-day intervention requirement (`artifacts/integration/integration_demo_result.json`).
2. The Ramsey scan executed on the zero-priced qBraid `qir-sv` cloud simulator
   with 10 scan points at 2000 shots each, zero total cost, and maximum
   cloud-vs-ideal probability deviation 0.005526
   (`artifacts/qbraid/ramsey_qbraid_job.json`).
3. The quantum chemistry chain completed with explicit provenance: scan-selected
   Fe2 2S=4, scan-consistent PBE positive binding affinity 1.854614948 eV,
   statevector VQE error 0.0004386 mHa, and ideal finite-shot measurement error
   10.4459 mHa (`artifacts/quantum_chain/`).

These completions strengthen artifact provenance but do not change the verdicts.
The README and SUBMISSION documents are the current front-door summaries.
