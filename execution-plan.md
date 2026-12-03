# Execution plan v2.1 (operator decisions of 2026-12-01 incorporated)

Date: 2026-12-01. Supersedes v1, which was written for a judging-oriented framing and
targeted a quantity (bulk Fe-H trapping energy) that later evidence showed is not the
limiting unknown. Nothing new is built until this plan is approved.

## 1. Goal

Find where the prediction of hydrogen-service degradation of pipeline steel is actually
limited, and determine with evidence whether a quantum computation or a quantum sensor
can reduce that limit. A negative answer is an acceptable outcome.

## 2. What is established (each item has a committed source)

| Fact | Source |
|---|---|
| Field incident data cannot calibrate hydrogen service (5 hydrogen-related records, no exposure denominator) | artifacts/analysis/phmsa_scan_summary.md |
| Pressure-cycling regime matters more than blend ratio or base material | Sandia H2IQ slides; HyBlend report p.11-12 (DATA_STUDY Addendum 2) |
| Fatigue crack growth in H2 is nominally independent of microstructure, X42-X120 | HyBlend report p.11 |
| Design curves depend only on H2 fugacity and load ratio; no impurity term | HELPR source, crack_growth.py |
| ppm-level O2 delays or suppresses hydrogen-accelerated growth | Sandia slides S1-S3 (DATA_STUDY Addendum 4); Zhou 2024 Table 3 |
| Published O2 model is transport-limited; electronic structure enters only through the passivation coverage and the H2 dissociation barrier | S1 p.9-10, S2 p.3, S3 p.18, p.37 |
| That model does not fully account for pressure at low pressure | S2 p.11 |
| HELPR reproduces the published initial Kmax of the Sandia example | artifacts/analysis/acceptance/ |
| X65 toughness loss is constrained by the data; X52 is not | validate_degradation_posterior.py |

## 3. What is not established

The six items below are the open questions as written on 2026-12-01. They are
retained here because this file is the approved plan. Execution status as of
2026-12-03:

1. Passivation-coverage uncertainty and engineering output — RESOLVED as a
   decision-relevance question: the factor-60 z_pass uncertainty does not flip
   the oxygen-inhibition verdict in the tested service regimes
   (`artifacts/stageE/unified_sensitivity_result.json`,
   `artifacts/stageE/gate-verdict.md`).
2. DFT accuracy for passivation coverage or dissociation barrier — NO LONGER
   DECISIVE for this mission: because the decision is invariant, quantum or
   classical electronic-structure accuracy cannot change the integrity output.
3. HELPR crack-growth life against an independent published result — ESTABLISHED:
   reproduction ratio 0.991 against IPC2024-134173
   (`artifacts/analysis/acceptance/ipc2024_life_validation_result.json`).
4. Flaw-size versus material-state uncertainty — ESTABLISHED for the reference
   cases: depth sizing produces the dominant operational sensitivity
   (`artifacts/stageE/defect_depth_sensitivity_result.json`,
   `artifacts/stageE/unified_sensitivity_result.json`).
5. Corrosion scope — EXECUTED at the acceptance-test and operator-value level:
   Modified B31G reproduction, PHMSA exposure rates, and reassessment-interval
   value artifacts exist under `artifacts/stageK/`, `artifacts/analysis/`, and
   `artifacts/stageH/`.
6. Exposure-normalized corrosion rate — COMPUTED:
   `artifacts/analysis/phmsa_corrosion_rates.json` records corrosion incident
   rates of 0.0333-0.1034 per 1000 transmission-mile-years for 2018-2024, with
   the numerator-coverage caveat that the incident file also includes gathering
   and UNGS rows.

Original 2026-12-01 open-question list:

1. Whether the uncertainty in the passivation coverage changes an engineering output.
2. Whether DFT is insufficiently accurate for that coverage or for the dissociation barrier.
3. Whether HELPR crack-growth life (not only Kmax) matches an independent published result.
4. Whether flaw-size uncertainty outweighs material-state uncertainty for realistic pipes.
5. Corrosion (the second half of the challenge statement) has not been studied at all;
   it is now in scope (Stages P and K).
6. No exposure-normalized corrosion rate has been computed from PHMSA data.

## 4. Working rules (apply to every stage)

- R1. Every number is MEASURED, DERIVED, STANDARD or declared ASSUMED (NUMERIC-PROVENANCE.md).
- R2. Acceptance criteria are written before a stage is run. Tolerances are derived from
  the measured scatter or digitization error of the reference, not chosen freely.
- R3. No model output is reported until the model reproduces a published reference.
- R4. A claim is reported only if a committed artifact reproduces it.
- R5. Failures and retractions go to negative-results.md.
- R6. Free and local compute only. Any paid resource needs explicit approval.

## 5. Stages

Each stage lists its output, its gate, and what happens if the gate fails.

### Stage A: primary-source reading (no code)
- Read: Somerday et al. 2013 (Acta Mater.), Staykov et al. 2014 (Int. J. Quantum Chem.),
  San Marchi et al. PVP2019-93803 (design curves), and the three quantum-for-corrosion
  works (npj Quantum Inf. 2023 surface embedding; arXiv 2406.18759; arXiv 2412.07933),
  plus Bauer et al. 2020.
- Output: an equation sheet. Every symbol of the passivation model with value, unit,
  source page, and provenance class; every DFT value with functional and slab model.
- Gate: no symbol without a sourced value or an explicit "unknown" flag.
- If a paper is not accessible: record it as an access gap and use the authors' slides,
  marked as secondary. Access status of the two journal papers is currently unknown.

### Stage B: verify the classical engine beyond Kmax
- Reproduce an independently published crack-evolution curve with HELPR (candidate:
  the a/t versus cycles curves in the Sandia structural-integrity slides).
- Gate: agreement within the digitization error of the published curve.
- If it fails: locate the difference (stress-intensity method, aspect-ratio rule, curve
  version) before any life number is used.

### Stage C: reference data for the oxygen effect
- Digitize the X52 da/dN versus delta-K curves in H2 with controlled O2 from the
  published figures; quantify digitization error by repeating the digitization and by
  recovering the axis calibration points.
- Output: CSV files with per-point uncertainty and figure provenance.
- Gate: calibration points recovered within the stated error.

### Stage D: implement the published passivation model
- Implement the model exactly as written in Stage A, with the authors' parameter values.
- Test 1: predict the onset of accelerated growth for the digitized conditions.
- Test 2: the documented low-pressure case, where the authors report the model fails.
  The implementation is expected to fail there too; if it does not, that is an error.
- Gate: Test 1 within data scatter; Test 2 reproduces the published discrepancy.

### Stage P: PHMSA exposure-normalized baseline (classical corrosion likelihood)
- Download the PHMSA gas transmission and gathering annual-report data (Form F 7100.2-1
  files, published on the PHMSA annual report data page) and join them with the incident
  file already analysed.
- Output: corrosion incidents per mile-year, split by internal/external corrosion and by
  the attributes both files share (for example decade installed, diameter class), with
  count-based intervals. The same tables provide the pipe-population distributions used
  as inputs in Stage E.
- Gate: the mileage totals computed from the raw files reproduce PHMSA's own published
  mileage table for the same years.
- Stated limit: this gives a historical rate for natural-gas service. It cannot by itself
  say anything about hydrogen service; that is what the physics chain is for.

### Stage K: corrosion physics chain
- Classical methods to be improved, named explicitly: remaining-strength assessment of
  metal loss (ASME B31G, Modified B31G, RSTRENG), corrosion growth-rate estimation between
  inspections, and in-line inspection sizing.
- Reading first (as in Stage A): the PRCI review of remaining-strength methods, the DOE
  corrosion-management topic paper, Coelho et al. 2022, Ohaeri et al. 2018, and the
  corrosion parts of Nguyen et al. 2026 and Gujarati et al. 2023.
- Output: the same kind of equation sheet as Stage A, plus the list of inputs whose
  uncertainty is documented in those sources (growth rate, defect sizing, flow stress).
- Coupling to the hydrogen chain, to be stated only with sources: corrosion and cathodic
  protection as hydrogen sources at the surface; metal-loss features as sites where
  cracks start.
- Gate: every method implemented reproduces a worked example from its own standard or
  from a published burst-test comparison before it is used.

### Stage E: decision gate (the central question)
- Propagate the range of the passivation coverage found in Stage A through the model
  into the onset condition, then through HELPR into life, for operating cases taken
  from published pipeline analyses and PHMSA geometry distributions.
- In the same framework, vary initial flaw size over the detection limits reported for
  current inspection tools.
- Add the corrosion inputs from Stage K (growth rate, metal-loss sizing) to the same
  ranking, so hydrogen-side and corrosion-side uncertainties are compared on one scale.
- Output: a ranked table of which uncertainty moves the engineering result, with intervals.
- Branches:
  - E1. Passivation coverage or dissociation barrier dominates: Stage F is justified.
  - E2. Flaw size dominates: Stage G is the relevant quantum contribution.
  - E3. Neither: report that the limit is elsewhere (for example missing test data) and
    state what measurement would remove it.

### Stage F: quantum computation (only if E1)
- F1. Classical reference first: spread of the target quantity across DFT functionals
  and, where feasible, an embedded correlated method. This spread is the classical
  uncertainty that a quantum calculation would have to beat.
- F2. Smallest model of the quantity (cluster or embedded active space on Fe(100) with
  O and H), with exact diagonalization of the same Hamiltonian as reference.
- F3. Circuits on free simulators; report energy error, shots, depth.
- F4. Resource estimate for a model large enough to be physically meaningful, compared
  with published estimates for corrosion chemistry.
- Gate: F1 shows a classical spread that matters according to Stage E. If the classical
  spread is already small, the quantum calculation is not needed and that is reported.
- PySCF approved by the operator on condition of low resource use. Guard: start with the
  smallest model, record wall time and peak memory, and do not enlarge the model until
  the measured cost of the previous size is reported.

### Stage G: quantum sensing (only if E2, or as documented future work)
- Convert the Stage E flaw-size sensitivity into a required detection limit.
- Simulate the sensor response (NV magnetometry; fiber with loss) to check whether the
  requirement is physically reachable, using published sensor parameters only.
- Gate: stated as a requirement-versus-capability comparison, not a performance claim.

### Stage H: integration into integrity management
- Express the result as quantities an operator uses: re-inspection interval, allowable
  pressure-cycling envelope, gas-purity specification, each with its interval.
- State explicitly which classical step is improved and which is unchanged.

## 6. Order and dependencies

A -> (B, C, P, K in parallel) -> D -> E -> F or G -> H. Stage E is the only point where the
direction of the quantum work is decided.

## 7. Operator decisions (2026-12-01)

1. Scope: corrosion is in scope together with hydrogen fatigue and fracture.
2. Journal access: the operator will try to obtain the two closed papers (list in
   literature-map.md); until then the authors' slides are used and marked secondary.
3. PySCF: approved, with the resource guard in Stage F.
4. PHMSA: the provided data is part of the solution path; exposure denominators are in
   scope (Stage P).

## 8. Not in this plan

- Quantum machine learning on PHMSA tables (the classical Stage P baseline comes first;
  any learned model must beat it before it is considered).
- Any claim of quantum advantage; Stage F can at most show a validated small calculation
  and a resource estimate.
- Field-performance claims for any sensor.
