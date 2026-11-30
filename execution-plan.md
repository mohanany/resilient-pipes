# Execution Plan — qBraid "Resilient Pipes" Challenge

- Date: 2026-11-30
- Status: proposed, awaiting user approval
- Judging criteria addressed: plausible quantum advantage / real impact / realistic roadmap
- Deliverable constraints: 5-8 slides + private GitHub repo shared with judges; benchmarks welcome but not required

## Strategy in one sentence

Build a hybrid integrity-management prototype in which a rigorous classical risk baseline is augmented by a validated quantum-chemistry micro-experiment computing hydrogen trapping energetics in iron — the exact microscopic quantity that engineering models currently borrow from empirical correlations — plus a quantum-sensing validation roadmap.

## Why this framing wins the judging criteria

1. Plausible quantum advantage: we do not claim current advantage; we demonstrate a validated pipeline for the quantity where advantage is physically motivated (strongly correlated Fe-H electronic structure), with exact classical reference, cost accounting, and honest scaling analysis.
2. Real impact: hydrogen trapping energy directly controls permeation/embrittlement models used in integrity management; PHMSA data show corrosion/cracking is a top failure cause in aging infrastructure.
3. Realistic roadmap: every stage has acceptance gates, classical baselines, and fallback positions.

## Literature-grounded target quantities (validation anchors)

From DFT/experimental literature (verified 2026-11-30):

- H solution energy, tetrahedral interstitial in bcc Fe: ~0.22-0.29 eV (most stable bulk site)
- Octahedral site: ~0.37 eV; substitutional: ~2.54 eV
- Vacancy trapping binding energy: ~0.57-0.63 eV for first H (strongest point-defect trap); monovacancy holds up to ~6 H with decreasing binding (0.60 -> 0.08 eV)
- H binding to interstitial C: ~0.09 eV; most substitutional solutes: 0-0.25 eV
- ZPE of H2 reference: 0.14 eV/H — must be handled consistently

These give exact quantitative acceptance targets for the quantum micro-experiment: the trapping energy (vacancy binding minus tetrahedral solution) is order 0.3-0.4 eV = 11-15 mHa, which is within reach of error-mitigated small active-space calculations if error cancellation is exploited.

## Phase 0 — Scaffolding and decisions (gate: targets frozen)

- Freeze prediction targets:
  - T1: significant corrosion incident per mile-year (exposure-normalized)
  - T2: environmental-cracking/cracking-material-failure risk
  - T3: hydrogen-adjusted degradation multiplier (physics-informed scenario quantity, not a supervised target)
- Repo skeleton: data/ models/ quantum/ workflow/ slides/ tests/ environment lock
- Cross-validate the custom XLSX scanner against openpyxl/pandas (install into venv)

Acceptance: parser cross-check passes on 100% of rows for key fields; target definitions written down.

## Phase 1 — Classical exposure-normalized baseline (gate: beats naive baselines)

Data work:

- Acquire PHMSA annual gas transmission/gathering reports (mileage/segment exposure denominators) via browser download behavior or manual user download — NOT one-shot base64
- Build incident + exposure panel; document join keys and reporting-criteria changes over time
- Feature set: installation/manufacture year, diameter, wall thickness, seam, coating, CP, inhibitors, pressure/MAOP, inspection history fields (Part J), system type

Modeling:

- Baselines: age-only heuristic, logistic regression, gradient-boosted trees
- Validation: temporal split (train <= year Y, test after), no leakage from post-incident fields, calibration (Brier/ECE), AUROC/AUPRC
- Deliverable: reproducible notebook/script + metrics table + failure analysis (missingness ~54% on pipe descriptors is a first-class finding, not an inconvenience)

Acceptance: model beats age-only heuristic with calibrated probabilities, or we document why data do not support it — either outcome is reported honestly.

## Phase 2 — Physics feature layer (gate: cited, parameterized, uncertainty-tagged)

- Hydrogen degradation parameters from literature: grade-dependent fracture toughness/fatigue response (NIST X70 study, SRNL review, 2026 vintage-steel FCG preprint as lead-only)
- MP anchors already pulled: FeH/FeH3 formation energies, alpha-Fe structure/magnetism
- Scenario multipliers for hydrogen blend percentages (0/15/50/100%) explicitly tagged as assumption-laden
- Output: `physics_features.yaml` with every parameter carrying source + uncertainty + applicability range

Acceptance: no uncited number in the layer; every extrapolation labeled.

## Phase 3 — Quantum micro-experiment (the core quantum artifact)

System design:

- Model: small Fe cluster or embedded Fe fragment with one H at (a) tetrahedral-like interstitial position and (b) vacancy-adjacent trapped position
- Active space: Fe 3d + H 1s dominated orbitals around the H site, following the Christopoulou et al. localization pattern; document decoupling justification
- Classical exact reference: CASCI/exact diagonalization of the same active-space Hamiltonian (PySCF or equivalent — install locally)

Quantum execution:

- Algorithms: VQE (LUCJ/ADAPT-style ansatz) and SQD-style sampling + classical subspace diagonalization, mirroring the 2026 FeO preprint pattern
- Backends: free qBraid simulators only — qir-sv (30q, fixed-free), mimiq-sv/mps, ionq simulator; NO GPU/QPU without fresh approval
- Metrics: absolute energy error vs exact (mHa), trapping-energy error, shots-to-convergence, circuit depth/gate counts, classical post-processing cost
- Validation logic: energy DIFFERENCES benefit from error cancellation — test this explicitly rather than assuming it

Acceptance: reproduce the sign and approximate magnitude of the trapping-energy ordering within a pre-registered error budget on the exact same Hamiltonian; document all failures. A negative result here is still a valid hackathon artifact if honestly analyzed — that is what "realistic roadmap" means.

Scaling analysis (the "plausible advantage" evidence):

- Resource estimate for realistic trap models (defect supercell, multiple H) using Bauer et al. framework: qubit count, T-count/runtime class, what classical methods cost at the same accuracy
- Written as a roadmap table: what is feasible now / at 100 good qubits / at fault tolerance

## Phase 4 — Integrity workflow integration (gate: end-to-end demo)

- Risk engine: classical score x hydrogen scenario multiplier, with uncertainty propagation
- Decision outputs mapped to real integrity practice: ECDA/ICDA/SCCDA prioritization, ILI tool selection note, reassessment interval scenario
- Demo artifact: CLI or notebook walking one hypothetical pipeline segment through scenario analysis 0% -> 100% hydrogen
- Quantum-sensing slide: NV/OPM magnetometry as validation lane, benchmarked honestly against conventional MFL/Hall sensors per the 2026 review's criteria (geometry control, lift-off, inversion, calibration)

## Phase 5 — Deliverables

Slides (5-8) mapped one-to-one to judging criteria:

1. Problem + impact numbers (PHMSA audited stats)
2. Classical baseline and its failure under novel hydrogen service
3. The missing microscopic quantity: hydrogen trapping energetics
4. Quantum experiment: design, validation vs exact reference, cost accounting
5. Advantage plausibility analysis (honest scaling table)
6. Integrity-workflow integration + sensing validation roadmap
7. Roadmap + risks + what we would measure next

Repo: reproducible env, README with exact commands, artifacts index, negative results included.

## Risk register and fallbacks

- Annual-report exposure join proves messy -> fallback: use system-type/year stratified incidence rates, clearly labeled as partial denominators
- Cluster model too correlated for exact reference -> shrink active space; validation must stay exact-same-Hamiltonian, never against a different calculation
- VQE noise floor too high -> SQD-first design is already the fallback; document VQE as negative control
- No quantum experiment converges in time -> deliver scaling analysis + validated Hamiltonian construction as the quantum artifact; honesty beats vaporware
- MP data misused -> never present bulk hydride energies as trapping energies; they are reference anchors only

## Explicit non-goals

- No claim of demonstrated quantum advantage
- No QML-on-tabular as the core pitch
- No paid QPU/GPU use without fresh explicit approval
- No end-to-end production integrity software — this is a validated prototype + roadmap
