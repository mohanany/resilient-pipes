# Experiment Record

- Mission slug: resilient-pipes-qbraid
- Date/time: 2026-11-30 UTC
- Owner/request: user-requested challenge scoping
- Compute permission state: local CPU and read-only public web/platform metadata only; no paid jobs

## Research question

What does the public PHMSA gas transmission/gathering/UNGS incident dataset contain, and is it sufficient by itself to support the hackathon prediction problem?

## Exact input/model/data/circuit

Input: `PHMSA_Pipeline_Safety_Flagged_Incidents.zip`, specifically `gtggungs2010toPresent.xlsx` and its embedded field-dictionary sheet. No quantum circuit was run.

## Success metric

Successful extraction of row/column counts, cause distributions, hydrogen-relevant records, key feature availability, and reproducibility artifacts.

## Baseline/comparator

No predictive baseline was trained. This was a data audit, not a benchmark.

## Environment

- Python: system Python 3 with standard library only for the scan script
- OS/architecture: Linux x86_64 workspace
- Package versions/lock: see `environment.lock.txt`; scan intentionally does not depend on pandas/openpyxl
- Backend/device: local CPU
- Simulator/hardware: none
- Noise model: not applicable
- Shots: not applicable
- Seed: not applicable
- Primitive/interface: XLSX ZIP/XML parsing
- Compilation/transpilation settings: not applicable
- Calibration window if applicable: not applicable

## Cost estimate and approval

- Device/service: local CPU + public download through browser
- Circuit count: 0
- Shots: 0
- Estimated cost: zero marginal cost
- User approval: not required for zero-cost local/public read-only work
- Actual cost if visible: zero marginal cost

## Commands/scripts

- `artifacts/analysis/scan_phmsa.py`
- PHMSA public ZIP downloaded through the official page using browser automation because direct non-browser HTTP returned 403.

## Raw output locations

- `artifacts/data/raw/PHMSA_Pipeline_Safety_Flagged_Incidents.zip`
- `artifacts/data/extracted/gtggungs2010toPresent.xlsx`
- `artifacts/analysis/phmsa_gtggungs_2010_present.csv`
- `artifacts/analysis/phmsa_scan_summary.json`
- `artifacts/analysis/phmsa_scan_summary.md`

## Sanity checks performed

- Workbook ZIP/file entries were listed before extraction.
- Parsed row count was manually cross-checked against header and selected raw rows.
- `REPORT_NUMBER` and `SUPPLEMENTAL_NUMBER` were checked for duplicates; both were unique across 2,070 rows.
- Key hydrogen-related rows were inspected individually.
- Field-dictionary rows were inspected for corrosion, stress cracking, cathodic protection, and integrity-assessment meanings.

## Results

- 2,070 incident rows, 637 columns.
- 410 corrosion-failure rows: 269 internal, 141 external.
- 226 material failure of pipe/weld rows; 49 environmental-cracking-related.
- 5 unique hydrogen-stress-relevant rows under the scan criteria.
- Pipe diameter/wall thickness/seam/coating fields are only about 46% populated across all rows.
- Installation year is about 97.4% populated; manufactured year about 70.9% populated.
- Corrosion incidents have median installation age 46 years among computable rows.

## Uncertainty/statistics

Counts are descriptive, not incidence rates. No confidence intervals were computed because the primary limitation is missing exposure denominators, not sampling error.

## Interpretation limits

This dataset contains incidents only. It does not include non-incident pipeline segments, full inspection histories, operating hydrogen blend percentages, soil/environment exposure, or lab measurements of toughness/corrosion rate. Hydrogen-related report sparsity must not be interpreted as low physical risk.

## Reproduction instructions

Run:

```bash
python3 missions/resilient-pipes-qbraid/artifacts/analysis/scan_phmsa.py
```

## Resources stopped/cleaned up

No compute server or paid cloud resource was started. Browser-held annual-report zip data was explicitly cleared from memory after checking its size.


## Addendum — Materials Project scan (2026-11-30)

- Script: `artifacts/analysis/scan_materials_project.py`
- Client: mp-api 0.47.2, pymatgen 2026.10.24, Python 3.12 venv
- Database version: 2026.09.28
- Query: summary endpoint, chemsys Fe-H plus alpha-Fe reference (legacy mp-13)
- Results: 6 Fe-H entries + 1 Fe reference; raw JSON `artifacts/analysis/mp_feh_scan.json`; markdown table `mp_feh_scan_summary.md`; 7 CIF structures in `artifacts/data/materials_project/structures/`
- Cost: free API tier, no paid compute
- Key never printed or embedded; read from approved secrets file
- Notable anomaly for audit: first query failed because `crystal_system` is not a valid field in mp-api 0.47.2 summary endpoint (moved inside `symmetry`); fixed and rerun. Fe-H count is small (6) because MP contains only bulk crystals, not defect/interstitial configurations.

## Addendum — HELPR verification and first degradation fit (2026-11-30)

- HELPR 2.1.0 installed from GitHub source (ae12d20, 2026-04-01) into workspace venv with openpyxl/xarray/netcdf4.
- Verification: deterministic demo reproduced headlessly — artifacts/helpr_verify/verify_helpr.py + verify_helpr_output.json. Reproduction friction documented: demo imports helpr.utilities.helpers which does not exist in 2.1.0; correct module is unit_conversion.
- Embedded .nc tables are API-579 geometry/FAD tables, NOT fatigue design curves. Design curves are analytic equations in crack_growth.py — callable directly for calibration comparisons.
- Material-state data package created: data/material_state/ with sources.yaml, 4 experimental CSVs, DATA_STUDY.md.
- First fit: degradation_fit_results.json — Mandal-law fit converges but parameters are non-identifiable (bootstrap hits bounds). Documented as a key quantitative finding.

## 2026-12-02 — NV Ramsey sensing protocol simulation

- Backend: qiskit BasicSimulator (built-in, local CPU, free — no cloud/QPU/GPU, no cost)
- qiskit 2.6.2, python venv .venv, linux x86_64
- Script: artifacts/stageG/nv_ramsey_simulation.py; raw output: artifacts/stageG/nv_ramsey_result.json
- 1 qubit, Ramsey pi/2-phase-pi/2, shots=4096 per field point, evolution 4 us
- No qBraid cloud jobs had been submitted as of this local-simulation entry; the later cloud entry is recorded separately below.

## 2026-12-03 — quantum_chain workflow run

- Research question: can the archived qpipe Fe2H chemistry/VQE machinery be rebuilt as a consistently provenanced workflow with explicit spin, geometry, method, active-space, walltime, and finite-shot records?
- Exact input/model: Fe2H, Fe2, and H2 cluster calculations with def2-SVP; UKS/PBE spin and coarse H-height scans; ROHF/RHF, UHF, UCCSD(T), frozen-SOMO active-space exact diagonalization, and UCCSD-VQE verification for Fe2H.
- Command: `PYTHONPATH=src /home/mdeb/Downloads/pipeleakchallenge/.venv/bin/python -m quantum_chain.workflow --output-dir artifacts/quantum_chain`
- Backend/device: local CPU only; no cloud job, QPU, GPU, or paid simulator.
- Environment: Python 3.12.13 at `/home/mdeb/Downloads/pipeleakchallenge/.venv/bin/python`; Linux x86_64; 4 OS CPUs; PySCF 2.15.1, qiskit 2.6.2, qiskit-nature 0.8.0, numpy 2.5.5, scipy 1.18.1.
- Cost estimate and actual cost: zero marginal cost local computation; no paid resource used.
- Walltimes recorded in `artifacts/quantum_chain/workflow_summary.json`: total 1882.001 s; spin scan 1163.954 s, geometry scan 222.396 s, binding methods 397.246 s, VQE verification 98.405 s. Linux `ru_maxrss` at completion: 485856 KiB.
- Raw output locations: `artifacts/quantum_chain/environment.json`, `spin_scan.json`, `geometry_scan.json`, `binding_methods.json`, `vqe_local_result.json`, `workflow_summary.json`, `workflow_run.log`, `vqe_ansatz_fixed.qpy`, and `meanfield_cache/`.
- Results: lowest converged scan assignments Fe2 2S=4, Fe2H 2S=7, H2 2S=0; scan-consistent PBE positive binding affinity 1.854614948 eV; statevector VQE error 0.0004386 mHa vs exact active-space diagonalization; ideal finite-shot grouped measurement error 10.4459 mHa at 4096 shots/group over 56 groups (229376 total shots).
- Interpretation limits: spin assignment means lowest-energy converged stationary point among scanned multiplicities, not proof of a global SCF minimum. Frozen-SOMO active-space binding is not a full-molecule CASCI calculation. UCCSD(T) values use single-reference coupled cluster on spin-contaminated UHF references where applicable.

## 2026-12-03 — qBraid Ramsey cloud simulator job

- Research question: does the locally validated one-qubit Ramsey scan execute correctly through qBraid cloud infrastructure on an explicitly zero-priced simulator, with job-level provenance and cost accounting?
- Exact circuit/input: one-qubit Ramsey H-phase-H circuits reconstructed from `artifacts/stageG/nv_ramsey_result.json`; 10 field scan points; 2000 shots per point; evolution time 4 us; simulator seed 20261203; OpenQASM 3 input.
- Backend/device: `qbraid:qbraid:sim:qir-sv`, direct-access qBraid QIR state-vector simulator. No QPU, GPU, paid simulator, or compute server.
- Environment: Python 3.12.13, Linux x86_64, qbraid 0.13.1, qbraid-core 0.6.63, qiskit 2.6.2; qbraid-qir not installed (`null` in the artifact).
- Cost estimate and approval state: pre-submission estimate 0 qBraid credits; device pricing per task/per shot/per minute all 0; actual total job cost 0 qBraid credits. Free-simulator validation passed before submission.
- Command/script: `artifacts/qbraid/run_ramsey_qbraid.py` (defensive free-simulator validation; API key read only at runtime from the approved local secret file and not recorded).
- Execution window: created 2026-12-03T05:15:17Z; cloud execution completed 2026-12-03T05:17:47Z. Requery at 2026-12-03T05:35:47Z found all 10 jobs completed with cost 0.
- Job IDs:
  - `qbraid:qbraid:sim:qir-sv-c152-qjob-6b10fae8cfa2bca912017afc`
  - `qbraid:qbraid:sim:qir-sv-c152-qjob-6b10faf5cfa2bca912017b13`
  - `qbraid:qbraid:sim:qir-sv-c152-qjob-6b10fb06cfa2bca912017b30`
  - `qbraid:qbraid:sim:qir-sv-c152-qjob-6b10fb0ecfa2bca912017b35`
  - `qbraid:qbraid:sim:qir-sv-c152-qjob-6b10fb20cfa2bca912017b56`
  - `qbraid:qbraid:sim:qir-sv-c152-qjob-6b10fb27cfa2bca912017b6c`
  - `qbraid:qbraid:sim:qir-sv-c152-qjob-6b10fb3acfa2bca912017b77`
  - `qbraid:qbraid:sim:qir-sv-c152-qjob-6b10fb46cfa2bca912017b82`
  - `qbraid:qbraid:sim:qir-sv-c152-qjob-6b10fb58cfa2bca912017b87`
  - `qbraid:qbraid:sim:qir-sv-c152-qjob-6b10fb6acfa2bca912017bb0`
- Raw output locations: `artifacts/qbraid/ramsey_qbraid_job.json` and `artifacts/qbraid/ramsey_job_requery.json`.
- Results: maximum absolute probability deviation cloud-vs-ideal 0.005526038686593182; mean absolute cloud-vs-ideal deviation 0.001715042572494565; maximum cloud-vs-local finite-shot deviation 0.012314453125000013; all 10 points within the declared 0.02 tolerance.
- Interpretation limits: cloud execution used a state-vector simulator. It validates cloud submission, circuit conversion, accounting, and finite-shot agreement; it does not validate sensing hardware or noise performance.

## 2026-12-03 — sensor-to-decision integration demo run

- Research question: can passive magnetic monitoring observations be propagated through crack physics, inversion, detection statistics, and an operator lead-time rule in one executable nominal case?
- Exact input/model: Sandia reference pipe and pressure cycle documented in `src/integration/case_definition.py`; HELPR crack trajectories; passive-SMFL parametric transfer law; idealized Ramsey noise density 164e-12 T/sqrt(Hz); 1 s integration; 10 mm standoff; cubic falloff; 4096 Monte-Carlo trials; random seed 20261203.
- Command: `/home/mdeb/Downloads/toolbox/quantum-researcher/.venv/bin/python src/integration/run_demo.py`
- Backend/device: local CPU only; no cloud or paid resource.
- Environment: toolbox Python 3.12.13 environment; HELPR distribution 2.1.0, numpy 2.5.5, scipy 1.18.1, qiskit 2.6.2; Linux x86_64.
- Cost estimate and actual cost: zero marginal cost local computation.
- Raw output locations: `artifacts/integration/integration_demo_result.json` and `artifacts/integration/demo_run.log`.
- Runtime: whole demo 2.879508 s; single truth trajectory 0.018710 s; candidate population 0.839115 s.
- Results: reference critical life 838.464 cycles, 1.155188 years at 1.9872 cycles/day; detection probability estimate 1.0 over the Monte-Carlo ensemble; median detection time 39.251 days; median lead time 382.447665 days vs the assumed 90-day intervention requirement.
- Interpretation limits: this is a nominal simulation, not field validation. The magnetic transfer exponent, standoff/falloff model, intervention lead time, statistical alpha, integration time, and idealized noise floor are explicit assumptions. Although comments in `src/integration/case_definition.py` mention sensitivity scans, the committed result JSON contains only the nominal case and no sensitivity-scan output. The artifact field named `false_alarm_rate_validated` is not interpreted as a probability here: inspection of `src/integration/run_demo.py` shows that it receives the threshold multiplier returned by the calibration helper, while the calibrated Tesla threshold is separately recorded in `config_snapshot.detection_threshold_tesla`.
