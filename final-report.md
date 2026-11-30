# Final Research Report

- Mission slug: resilient-pipes-qbraid
- Date: 2026-11-30
- Mission type: mixed literature / computation / challenge scoping

## Executive answer

The challenge is winnable only if the proposal avoids quantum hype. The strongest route is a hybrid integrity-management system: a classical, exposure-normalized corrosion/cracking risk baseline, augmented by a physics-informed hydrogen/corrosion feature layer, plus one narrowly scoped quantum-chemistry proof-of-concept for an Fe-H adsorption/trapping quantity. Quantum machine learning on PHMSA rows should not be the main “quantum advantage” claim. Quantum sensing is credible as a measurement roadmap but is not a software-only validated prototype unless carefully narrowed.

## What is established

- PHMSA gas transmission/gathering/UNGS incident workbook: 2,070 rows and 637 columns, datafile as-of 2026-10-30.
- Corrosion failure is a major reported cause: 410 rows, 19.8% of incident rows; 269 internal and 141 external.
- Material failure of pipe or weld is 226 rows, including 49 environmental-cracking-related rows.
- Hydrogen-stress relevant rows are extremely sparse in this incident dataset: 5 unique rows under the scan criteria.
- Corrosion incidents are associated with old assets in computable rows: median installation age 46 years.
- Key pipe descriptors are incomplete across all incidents: diameter, wall thickness, seam, and coating are only about 46% populated.
- qBraid currently exposes online simulators. Read-only metadata showed free fixed-price options including `qbraid:qbraid:sim:qir-sv`, `qperfect:qperfect:sim:mimiq-sv`, `qperfect:qperfect:sim:mimiq-mps`, and `ionq:ionq:sim:simulator`; `gpu-sv` is metered per minute and must not be used casually.

## What is partially established

- Quantum chemistry is a scientifically plausible long-term lane because hydrogen uptake, trapping, surface reactions, and corrosion electrochemistry are electronic-structure problems.
- Small active-space/embedding workflows are the right near-term pattern, but demonstrations remain simplified and do not yet solve realistic steel degradation.
- SQD appears more promising than raw VQE for small correlated Fe-containing model Hamiltonians in a 2026 FeO preprint, but transfer to Fe-H pipeline steel is unproven.
- NV/OPM quantum magnetometry has real inspection potential, but deployment depends on geometry control, calibration, inversion, background rejection, and validation against conventional MFL/Hall/coil receivers.

## What is unsupported, uncheckable, or refuted

- Unsupported: end-to-end quantum advantage for predicting real pipeline toughness/corrosion today.
- Unsupported: practical quantum advantage of QML on PHMSA classical tabular incident data.
- Refuted as stated: using incident-only PHMSA data alone for calibrated segment-risk prediction. There are no non-incident exposure rows.
- RESOLVED during follow-up: Materials Project access now works; 6 Fe-H entries + alpha-Fe reference scanned (see addendum). Remaining limit: no direct interstitial-H trapping data in MP.

## Evidence map

See `evidence-ledger.md` and `literature-map.md`. The strongest evidence is:

- Direct PHMSA data scan artifacts.
- Bauer et al. arXiv:2001.03685v2 for quantum-advantage caution.
- Yamamoto et al. arXiv:2109.08401v4 for simplified periodic iron/hydrogen-chain quantum hardware demonstrations.
- Christopoulou et al. arXiv:2310.10478v1 for localized active-space reactions on iron surfaces and explicit lack of proven advantage.
- Staros et al. arXiv:2610.36268v1 for current SQD direction in FeO models.
- Zhou et al. arXiv:2011.02459v1 and Hasan et al. arXiv:2604.03288v1 for quantum sensing.

## Methods and artifacts

- Downloaded official PHMSA flagged incident ZIP through the public page.
- Extracted `gtggungs2010toPresent.xlsx`.
- Built `artifacts/analysis/scan_phmsa.py`, a standard-library XLSX scanner.
- Produced full CSV, JSON summary, and Markdown summary.
- Queried qBraid device metadata read-only; no jobs submitted.

## Mathematical/proof status

No theorem or formal proof was part of this mission.

## Computational/experimental status

The computational work is a data audit only. No predictive model or quantum circuit has been run yet.

## Literature/currency status

Current literature was checked as of 2026-11-30, including 2025 hydrogen-pipeline reviews, 2026 quantum magnetometry review, and 2026 FeO quantum-computation preprint. This is a scoped scan, not a full systematic review.

## Negative results and dead ends

- PHMSA direct HTTP access returned 403 outside the browser; the public browser page worked.
- The annual gas transmission/gathering ZIP is large and was not mirrored in this pass.
- Materials Project detailed access is blocked locally by missing API key.
- Pure QML on incident-only rows is a weak and risky pitch.

## Limitations

- Annual exposure/mileage denominator data not yet integrated.
- No independent parser cross-validation yet.
- No full-text deep read of every materials/hydrogen review.
- No quantum chemistry Hamiltonian has yet been constructed for Fe-H trapping.
- No baseline model has been trained.

## Recommended next steps

1. Decide the solution lane. Recommended: hybrid physics-informed integrity model with a small quantum-chemistry proof-of-concept.
2. Download/audit PHMSA annual reports and define exposure-normalized target rates.
3. Cross-validate the XLSX parser using `openpyxl` or another trusted reader.
4. Build a classical baseline first: interpretable logistic/gradient-boosted model predicting corrosion or environmental-cracking incident rates with leakage controls.
5. Define one quantum micro-observable, for example hydrogen adsorption/trapping energy in a small Fe cluster or Fe surface fragment, with exact classical reference and active-space justification.
6. Use only free simulators for prototype circuits; no GPU/QPU spend without explicit approval.
7. In the slides, present quantum sensing as a validation/deployment roadmap rather than the core software result.

## Artifact index

- `contract.md`
- `literature-map.md`
- `evidence-ledger.md`
- `experiment-record.md`
- `audit-report.md`
- `negative-results.md`
- `artifacts/data/raw/PHMSA_Pipeline_Safety_Flagged_Incidents.zip`
- `artifacts/data/extracted/gtggungs2010toPresent.xlsx`
- `artifacts/analysis/scan_phmsa.py`
- `artifacts/analysis/phmsa_gtggungs_2010_present.csv`
- `artifacts/analysis/phmsa_scan_summary.json`
- `artifacts/analysis/phmsa_scan_summary.md`

## Freshness supplement

A final 2026-11-30 scan found active classical engineering literature on hydrogen-blended pipeline integrity, including 3D-scan-informed nonlinear finite-element assessment of corroded X52 pipelines and current hydrogen-corrosion review articles. This strengthens, rather than weakens, the central recommendation: the quantum work must complement a strong classical engineering baseline, not replace it.


## Addendum — Materials Project scan results (2026-11-30)

Direct API scan succeeded with user-provided key (stored only in approved secrets location; key never printed in artifacts).

- Database version 2026.09.28; client mp-api 0.47.2.
- 6 Fe-H bulk crystal entries + alpha-Fe reference; structures preserved as CIF.
- Scientifically decisive finding: every Fe-H compound in MP is metastable (positive energy above hull, decomposing toward Fe + H2). FeH rocksalt is closest at +0.058 eV/atom. This confirms that steel hydrogen embrittlement is a defect/interstitial problem, not a stable-hydride problem — and therefore the quantum-chemistry lane needs custom cluster/supercell models with H at interstitial sites or traps, using MP data as reference anchors rather than as the answer.
- alpha-Fe entry exposes surface_properties, grain_boundaries, elasticity, and electronic-structure endpoints that can supply classical validation data later.

Artifacts: `artifacts/analysis/mp_feh_scan.json`, `artifacts/analysis/mp_feh_scan_summary.md`, `artifacts/data/materials_project/structures/*.cif`, scanner `artifacts/analysis/scan_materials_project.py`.
