# Audit Report — resilient-pipes-qbraid

- Date: 2026-11-30
- Scope: scoping mission artifacts, literature-map claims, PHMSA scan, qBraid platform metadata, and recommendation wording.
- Independence note: audit inspected generated artifacts and source excerpts after production; it did not rely only on the final prose.

## Artifacts inspected

- `contract.md`
- `literature-map.md`
- `evidence-ledger.md`
- `experiment-record.md`
- `negative-results.md`
- `artifacts/analysis/scan_phmsa.py`
- `artifacts/analysis/phmsa_scan_summary.json`
- `artifacts/analysis/phmsa_gtggungs_2010_present.csv` existence/size only, plus selected prior row-level checks
- Downloaded arXiv markdown under `knowledge/arxiv-papers/`
- qBraid CLI read-only device metadata output captured in session

## Citation verdicts

| Claim | Verdict | Audit note |
|---|---|---|
| Bauer et al. justify caution against arbitrary quantum-speedup claims. | supported | arXiv:2001.03685v2 directly contains the caution in the abstract/introduction. |
| Yamamoto et al. demonstrate simplified periodic hydrogen-chain/iron-crystal hardware calculations. | supported | arXiv:2109.08401v4 conclusion confirms 2-qubit/1-parameter simplified systems, SPAM/PMSV, and about 5 kJ/mol agreement for simplified iron models. It does not support realistic steel prediction. |
| Christopoulou et al. show a localized active-space quantum workflow for reactions on iron surfaces but not quantum advantage. | supported | arXiv:2310.10478v1 conclusion explicitly says results do not yet prove advantage and reports accuracy limits. |
| Staros et al. 2026 indicate SQD is a more credible near-term algorithm than raw VQE for small Fe-containing models. | partially supported | Supported for molecular FeO/Fe2O2 low-energy model Hamiltonians only; extrapolation to Fe-H pipeline steel is not established. Preprint status remains. |
| NV-diamond magnetometry can image damage in steel in laboratory conditions. | supported | arXiv:2011.02459v1 supports lab demonstration, resolution, cover-through detection, and lift-off claims. Pipeline field readiness is not supported. |
| Quantum magnetometers are deployment-ready replacements for existing pipeline inspection tools. | refuted | The 2026 review says receivers strengthen established signals but do not remove lift-off, magnetization, inversion, calibration, background, or geometry limits. |
| QML can credibly claim practical advantage on PHMSA classical tabular incident data today. | unsupported | No strong evidence was found; current systematic/QML literature emphasizes weak benchmarking, data-loading overhead, classical simulability, and lack of consistent empirical utility. |
| Materials Project can provide detailed Fe-H features in this workspace now. | uncheckable | Public DOI/metadata confirm FeH entries exist, but detailed API access requires a key and no key is configured locally. |

## Computational/statistical verdicts

| Claim | Verdict | Audit note |
|---|---|---|
| Workbook shape is 2,070 rows × 637 columns. | supported | Re-present in `phmsa_scan_summary.json`; script compiled and ran. |
| Corrosion count is 410 rows, split 269 internal / 141 external. | supported | Counts reproducible from `CAUSE`/`INTERNAL_EXTERNAL`. |
| Hydrogen-stress relevant rows are 5 under the stated scan criteria. | supported | Rows were individually inspected. This is a reporting-count result, not a physical risk frequency. |
| PHMSA incidents alone can support calibrated segment-risk prediction. | refuted | Rows are incidents only. There are no non-incident exposure rows or mileage denominators. Annual reports are required. |
| Feature completeness is high enough for a straightforward tabular model. | partially supported | Core cause/material/pressure fields are complete or nearly complete, but pipe diameter/wall/seam/coating are only ~46% populated. Installation year is high; manufactured year is lower. |
| The scan parser is fully validated. | partially supported | It compiles and manual spot checks agree, but it has not been cross-validated against pandas/openpyxl because those packages are absent. |

## Reproducibility verdicts

- `scan_phmsa.py` compiles successfully and uses only the Python standard library: supported.
- Raw ZIP, extracted workbook, full CSV, JSON summary, and script are present: supported.
- Exact package environment for the scan is simple, but the script was run with system Python rather than the project `.venv`: partially supported. Because it uses only the standard library, risk is low.
- Browser download depends on session behavior; direct HTTP failed with 403. The artifact is nevertheless preserved locally: partially supported.

## Security/cost compliance

- No paid qBraid job, QPU job, GPU job, or compute server was started: supported.
- qBraid API key was not printed or embedded in artifacts: supported by artifact scan for common key-assignment patterns.
- Browser automation was limited to public PHMSA pages/data and did not exfiltrate cookies/tokens: supported.
- The annual-report ZIP browser memory was explicitly cleared after size checking: supported.

## Required fixes before implementation

1. Cross-validate the custom XLSX parser against `openpyxl` or another trusted reader before using the CSV for model training.
2. Download and audit PHMSA annual gas transmission/gathering report data and design the exposure join before any predictive claim.
3. Define the exact prediction target: corrosion-caused incident, significant corrosion incident, environmental cracking, hydrogen stress cracking, or a proxy degradation score.
4. If quantum chemistry is used, specify one narrow physical quantity, active space, classical reference, error tolerance, measurement cost, and end-to-end integration path before running circuits.
5. Do not use the phrase “quantum advantage” in slides unless the exact baseline, input access, readout/compilation costs, and validation protocol are stated.
6. Obtain/configure a Materials Project API key if Fe-H feature extraction becomes part of the implementation.

## Final audit verdict per load-bearing recommendation

| Recommendation/claim | Verdict |
|---|---|
| Hybrid classical risk baseline + physics-informed hydrogen/corrosion features is the most credible hackathon architecture. | partially supported |
| A small Fe-H quantum-chemistry proof-of-concept is a legitimate research lane if framed as validation/roadmap rather than current advantage. | partially supported |
| Quantum sensing is a credible measurement roadmap but not a software-only prototype unless carefully scoped. | partially supported |
| A pure QML classifier trained only on PHMSA incident rows should not be sold as quantum advantage. | supported |
| End-to-end quantum prediction of real pipeline toughness/corrosion is currently feasible. | unsupported |
