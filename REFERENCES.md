# References

Sources cited across SUBMISSION.md, JOURNEY.md, and the analysis artifacts.
Grouped by role in the project. Titles verified via Crossref on 2026-12-03
(`artifacts/analysis/reference_titles.json`) unless marked otherwise.

## Hydrogen degradation of pipeline steels — experimental and review

- Somerday, Sofronis, Nibur, San Marchi, Kirchheim. *Elucidating the variables
  affecting accelerated fatigue crack growth of steels in hydrogen gas with low
  oxygen concentrations*. Acta Materialia 61(16), 6153–6170 (2013).
  doi:10.1016/j.actamat.2013.07.001 — source of the passivation/inhibition model
  and its reference table validated in `artifacts/analysis/acceptance/`.
- Ohaeri, Eduok, Szpunar. *Hydrogen related degradation in pipeline steel: A
  review*. Int. J. Hydrogen Energy 43(31), 14584–14617 (2018).
  doi:10.1016/j.ijhydene.2018.06.064
- *Integrity assessment of hydrogen-blended natural gas pipelines…*.
  Journal of Pipeline Science and Engineering (2026). doi:10.1016/j.jpse.2026.100635
- Review on hydrogen pipeline integrity (2026). doi:10.1016/j.rser.2026.117489
  (title not re-verified; cited in mission literature scan)

## Industry methods, codes, and validation anchors

- ASME B31.12, Hydrogen Piping and Pipelines, including Code Case 2938
  (fatigue crack growth design curves in hydrogen).
- Modified B31G / RSTRENG remaining-strength method for corroded pipelines —
  validated implementation in `src/material_state/corrosion.py` against an
  independent worked example (0.012% deviation).
- IPC2024-134173 — published crack-evolution life prediction used as the HELPR
  acceptance anchor (reproduction ratio 0.991).
- IPC2018-78423 — probabilistic value-of-information for inline inspection.
- IPC2022-86674, PVP2019-93803, PVP2022-84757, PVP2023-105622, PVP2024-122529 —
  ASME/IPC hydrogen-integrity literature used in the frontier scan.
- Sandia National Laboratories HyBlend / H2IQ program materials and the H-Mat
  DataHUB (data.h-mat.org) — fatigue/fracture data provenance.
- PHMSA annual-report and incident datasets, US DOT — exposure-normalized
  corrosion rates in `artifacts/analysis/`.
- doi:10.3233/JAE-180031 — measured surface magnetic-flux-leakage magnitudes
  anchoring the passive SMFL signal table (title not re-verified).

## Surface chemistry and hydrogen–iron interaction

- Staykov, Yamabe, Somerday. *Effect of hydrogen gas impurities on the hydrogen
  dissociation on iron surface*. Int. J. Quantum Chemistry 114(10), 626–635 (2014).
  doi:10.1002/qua.24633
- Jiang, Carter. Hydrogen effects on fracture (HEDE cohesive-law fit), Acta
  Materialia (2004) — functional form used in trap-window sensitivity analysis.
- doi:10.1021/acs.chemrev.9b00829 — review-level source cited in the mission
  literature scan (title not re-verified).

## Quantum computing for corrosion/materials chemistry

- Nguyen et al. Resource estimates for corrosion simulation on fault-tolerant
  quantum computers. npj Quantum Information (2025/2026).
  doi:10.1038/s41534-025-01171-1 — basis for the honest near-term cost ceiling.
- Gujarati et al. Embedding-based workflow for surface reactions on quantum
  computers. npj Quantum Information (2023). doi:10.1038/s41534-023-00753-1
- *Quantum hardware calculations of the activation and dissociation of
  nitrogen…* (Fe-cluster chemistry on quantum hardware). Phys. Chem. Chem.
  Phys. (2024). doi:10.1039/D3CP05167F
- npj Materials Degradation (2022), doi:10.1038/s41529-022-00218-4 — corrosion
  simulation literature cited in the frontier scan (title not re-verified).

## Quantum sensing

- *Sensitivity optimization for NV-diamond magnetometry*. Reviews of Modern
  Physics 92, 015004 (2020). doi:10.1103/RevModPhys.92.015004 — basis for the
  Ramsey-vs-pulsed modality verdict.
- Ensemble NV / OPM sensitivity literature as summarized in
  `unified/optical-quantum-landscape.md` and Stage G artifacts.

## Data and software

- HELPR — Sandia's Hydrogen-Assisted Fracture / crack-evolution research code
  (validation target; acceptance tests in `artifacts/analysis/acceptance/`).
- PySCF 2.15.1, Qiskit 2.6.2, qiskit-nature 0.8.0 — quantum-chain environment
  (exact versions in `artifacts/quantum_chain/workflow_summary.json`).
- qBraid cloud platform — `qbraid:qbraid:sim:qir-sv` zero-priced QIR
  state-vector simulator used for the cloud execution evidence.
- OpenFermion / von Burg et al. double-factorized qubitisation cost model —
  referenced in the archived qpipe resource estimates (`inventory/qpipe/`).
