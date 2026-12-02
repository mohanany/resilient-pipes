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
- No qBraid cloud jobs submitted; no approval required (local free tier)
