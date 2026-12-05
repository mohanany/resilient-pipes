# Resilient Pipes: Evidence-Gated Quantum Assessment for Hydrogen Pipeline Integrity

This repository contains the evidence record for the qBraid/GTI hackathon project
**“Resilient Pipes”**. The project asks where quantum technology changes a real
hydrogen-pipeline integrity decision, rather than where it merely reproduces a
small calculation. The method is to validate the classical engineering chain first,
invert each candidate quantum contribution through that chain to an operator
decision, and then test only the candidates that survive decision relevance and
classical-competition gates. The resulting verdicts are: quantum computing is
**decision-insensitive** for both oxygen-passivation chemistry and hydrogen-trap binding in
integrity assessment of existing pipelines; passive magnetic quantum sensing is
**conditionally supported** in the narrow low-frequency, long-standoff monitoring
regime where classical receivers lose sensitivity for physical reasons; quantum
optical leak sensing remains **open** pending a deployment-specific noise budget.

## Key results

Every numerical claim below is reproduced from the cited file. Values are rounded
only for display; the cited JSON artifacts contain the full-precision values. The
B31G row cites an executable acceptance artifact because no separate JSON result
file is committed for it.

| Claim | Verified value | Artifact |
|---|---:|---|
| HELPR reproduces the published IPC2024-134173 crack-evolution calculation | reproduction ratio **0.991**; **343.8286** cycles here vs **347** published; measured test life **636** cycles | `artifacts/analysis/acceptance/ipc2024_life_validation_result.json` |
| Sandia initial-Kmax benchmark | **33.013768769 MPa√m** computed vs **33** expected; relative deviation **0.0004** (**0.04%**) | `artifacts/analysis/acceptance/sandia_benchmark_result.json` |
| Modified B31G reproduces the independent worked example | **0.0122808765%** deviation; **10.848387669 MPa** computed vs **10.847055556 MPa** target | `artifacts/stageK/test_corrosion_b31g_acceptance.py` (executable acceptance artifact) |
| Somerday passivation calibration | z_pass calibrated at **5.798**, inside recovery range **[5, 7]**; prefactor deviation **0.006** (**0.6%**) | `artifacts/analysis/acceptance/passivation_table_a1_result.json` |
| Sensor-to-decision integration demo, nominal idealized case | median lead time **382.4477 days** vs required **90.0 days**; detection probability before failure **1.0** over **4096** Monte-Carlo trials; median detection time **39.2512 days** | `artifacts/integration/integration_demo_result.json` |
| Idealized single-center Ramsey noise floor | **164.379 pT/√Hz** (**1.643792e-10 T/√Hz**) at **4 µs** evolution and **4096** shots per field point | `artifacts/stageG/nv_ramsey_result.json` |
| qBraid cloud execution of the Ramsey scan | **10** scan points × **2000** shots on `qbraid:qbraid:sim:qir-sv`; maximum cloud-vs-ideal probability deviation **0.005526**; total cost **0** qBraid credits | `artifacts/qbraid/ramsey_qbraid_job.json`; completion requery: `artifacts/qbraid/ramsey_job_requery.json` |
| Quantum-chain spin scan replaces archived hard-coded spin input | lowest converged Fe2 scan point has **2S = 4**; archived qpipe input used **2S = 6** without a scan artifact | `artifacts/quantum_chain/spin_scan.json`; prior input documented at `inventory/qpipe/qpipe/chem.py` and `inventory/qpipe/PROVENANCE.md` |
| Scan-consistent Fe2H/Fe2/H2 PBE binding affinity | **1.854614948 eV** positive binding affinity under the documented reaction convention | `artifacts/quantum_chain/binding_methods.json` |
| Statevector UCCSD-VQE verification in the frozen-SOMO active space | error vs exact active-space energy **0.0004386 mHa**; **8** qubits and **221** Pauli terms | `artifacts/quantum_chain/vqe_local_result.json` |
| Ideal finite-shot grouped measurement of the same VQE state | shot-noise error **10.4459 mHa** using **4096** shots per group, **56** groups, **229376** total shots | `artifacts/quantum_chain/vqe_local_result.json` |
| Oxygen-passivation uncertainty does not flip the engineering verdict | at the fastest tested ripple case (**0.01 Hz**), critical O2 is **9.902e-4 vppm** at z_pass **6** and **1.650e-5 vppm** at z_pass **0.1**; both remain below the documented plausible-contamination band | `artifacts/stageE/unified_sensitivity_result.json`; interpretation in `artifacts/stageE/gate-verdict.md` |
| Detection breaking point under realistic noise | robust P=1.000 down to **1 nT/rtHz** (lead 261 d), collapses at 10 nT/rtHz (P=0.38) — breaking point located, not assumed | `artifacts/integration/stress_test_noise_scan.json` |
| Hydrogen amplifies the value of depth-sizing precision | amplification factor **1.026168** — approximately unity, so the hypothesis is refuted for the reference case | `artifacts/stageE/h2_vs_air_depth_result.json` |
| Passive-SMFL quantum-only regime | passive signal band falls below the **0.5 µT** MMM floor as standoff enters approximately the **5–10 mm** range in the corrected passive-regime table | `artifacts/stageG/gate-verdict.md` |
| Exposure-normalized PHMSA corrosion rates | **0.0333–0.1034** incidents per **1000** transmission-mile-years for **2018–2024**; numerator includes transmission, gathering, and UNGS rows | `artifacts/analysis/phmsa_corrosion_rates.json` |
| Reference corrosion-value calculation | reducing assumed sizing tolerance from ±10% wall to ±2.5% wall extends reassessment interval by **3.18 years** in the stated reference scenario | `artifacts/stageH/operator_value.json` |

### Interpretation boundaries

- The integration demo is an executable nominal simulation, not a field validation.
  It uses the idealized Ramsey noise floor, a parametric cubic standoff model, and
  an assumed calibrated crack-depth-to-magnetic-transfer law. Its value is that the
  sensor-to-decision chain closes end to end; it does not establish hardware
  performance in soil, coatings, magnetic drift, or procedural field variability.
- The Ramsey and qBraid artifacts are simulator artifacts. They verify circuit
  construction, cloud execution, accounting, and shot-level agreement; they are
  not claims of quantum-hardware sensing performance.
- The Fe2H quantum chain is a deliberately small cluster proxy. The binding-energy
  table is useful for auditing method consistency and quantum measurement cost,
  not as a quantitative pipeline-steel trap-energy prediction.
- The artifact defines signed reaction energy as
  `E(Fe2H) - E(Fe2) - 0.5 E(H2)` and positive binding affinity as its negative.
  The same file records method caveats, including spin contamination and the
  frozen-SOMO active-space limitation.

## Verdict summary

| Candidate | Verdict | One-line justification |
|---|---|---|
| Quantum computing for oxygen-passivation chemistry | **NOT DECISION-RELEVANT** (within the validated passivation model) | Across the factor-60 z_pass uncertainty band, the oxygen-inhibition decision does not change in the tested service regimes, including compressor ripple. Scoped to the tested regimes, not claimed for all service. |
| Quantum computing for trap binding energies in existing-pipeline integrity assessment | **NOT DECISION-RELEVANT under stated assumptions** | Decision sensitivity is concentrated in a model-dependent binding-energy window; measured embrittlement-relevant reversible traps lie mostly below it; and direct TDS/permeation measurements already characterize existing steels. The refutation rests primarily on the classical measurement argument, not on our quantum-chemistry cluster, which does not represent pipeline-steel microstructure. |
| Passive magnetic quantum sensing for chronic damage evolution | **CONDITIONALLY SUPPORTED** | Supported only for continuous passive monitoring at low frequency and longer standoff where inductive receivers and classical MMM lose sensitivity; cost, field repeatability, deployment geometry, and inverse-model validation remain open. |
| Quantum optical sensing for acute hydrogen leaks | **OPEN** | Raman is the correct hydrogen-visible optical channel and photon starvation makes quantum noise reduction structurally relevant, but deployment-specific noise budgets and cost comparisons are not yet established. |

Classical competition is part of the sensing verdict. In active-inspection
laboratory conditions, the 2025 lift-off compensation literature reports depth
error of **2.0–2.9%** at **3–4 mm** standoff, while permanent ultrasonic arrays
trend depth at **0.025 mm** accuracy. Quantum sensing is therefore not supported
as a general active-inspection replacement; its defensible niche is passive,
low-frequency mHz–Hz monitoring where those active or contact-based methods do
not measure the same damage-evolution observable. Deployment cost and
field-repeatability gates remain open (`artifacts/stageG/gate-verdict.md`,
`artifacts/stageH/operator_value.json`).

## Repository map

```text
src/
  material_state/       uptake, trapping, degradation, passivation, and corrosion models
  integration/          executable sensor-to-decision integration demo
  quantum_chain/        audited replacement implementation of the Fe2H chemistry/VQE chain
artifacts/
  analysis/             PHMSA and Materials Project scans, degradation fits, acceptance tests
  analysis/acceptance/  HELPR and passivation acceptance-test artifacts
  data/                 raw/extracted public incident data and Materials Project structures
  helpr_verify/         deterministic HELPR installation/demo reproduction
  integration/          integration-demo JSON and run log
  qbraid/               device inventory plus Ramsey cloud-job records and submission scripts
  quantum_chain/        spin scan, geometry scan, binding methods, VQE, environment, walltimes
  stageA/               primary-source papers and equation sheet
  stageC/               digitized crack-growth reference data
  stageE/               decision-gate and sensitivity artifacts
  stageG/               magnetic forward model, Ramsey simulation, sensing verdicts
  stageH/               operator-value calculation
  stageK/               corrosion-model acceptance test and corrosion literature
data/
  material_state/       source-tagged laboratory calibration data
  phmsa_annual/         PHMSA annual-report exposure data used for normalization
inventory/qpipe/        provenance-preserved parallel-workspace quantum machinery
presentation-assets/    chart-generation scripts, charts, presenter notes
tests/                  unit tests for the material-state package
unified/                foundation, approach, optical landscape, and quantum-computing verdict
```

Top-level mission documents include `SUBMISSION.md` for the judging narrative,
`experiment-record.md` for execution records, `negative-results.md` for preserved
negative evidence, `evidence-ledger.md` for claim binding, and `NUMERIC-PROVENANCE.md`
for the numeric provenance policy.

## Reproduction

### Existing interpreters on this machine

| Environment | Interpreter | Verified role |
|---|---|---|
| System Python | `/usr/bin/python3`, Python 3.11.2 | standard-library PHMSA scanner and lightweight analysis scripts; NumPy 1.26.4, SciPy 1.10.1, pandas 2.3.3, matplotlib 3.6.3, openpyxl 3.1.5; HELPR/qiskit/PySCF are not installed |
| Toolbox analysis environment | `/home/mdeb/Downloads/toolbox/quantum-researcher/.venv/bin/python`, Python 3.12.13 | HELPR 2.1.0 chain, integration demo, qBraid scripts, tests; NumPy 2.5.5, SciPy 1.18.1, qiskit 2.6.2, qbraid 0.13.1 |
| Chemistry environment | `/home/mdeb/Downloads/pipeleakchallenge/.venv/bin/python`, Python 3.12.13 | quantum-chain workflow; PySCF 2.15.1, qiskit 2.6.2, qiskit-nature 0.8.0, NumPy 2.5.5, SciPy 1.18.1 |

`requirements.txt` captures the original HELPR/analysis environment specification
(`helpr` at commit `ae12d20` plus numerical/data packages). It does not include
PySCF, qiskit-nature, qiskit, qbraid, or pytest; use the recorded environments or
install the exact versions tabulated above when recreating those environments.

### Commands

Run from the mission root:

```bash
cd /home/mdeb/Downloads/toolbox/quantum-researcher/missions/resilient-pipes-qbraid
```

Lightweight data/analysis reproduction with system Python:

```bash
python3 artifacts/analysis/scan_phmsa.py
python3 artifacts/analysis/fit_degradation_law.py
```

HELPR, acceptance tests, Ramsey simulation, integration demo, and tests with the
toolbox environment:

```bash
TOOLBOX_PY=/home/mdeb/Downloads/toolbox/quantum-researcher/.venv/bin/python

$TOOLBOX_PY artifacts/helpr_verify/verify_helpr.py
$TOOLBOX_PY artifacts/analysis/acceptance/sandia_benchmark_acceptance.py
$TOOLBOX_PY artifacts/analysis/acceptance/ipc2024_life_validation.py
$TOOLBOX_PY artifacts/analysis/acceptance/passivation_table_a1.py
$TOOLBOX_PY artifacts/stageK/test_corrosion_b31g_acceptance.py
$TOOLBOX_PY artifacts/stageG/nv_ramsey_simulation.py
$TOOLBOX_PY src/integration/run_demo.py
$TOOLBOX_PY -m pytest artifacts/ tests/ -q
```

Quantum-chain reproduction with the chemistry environment. The workflow is
checkpointed; use a separate output directory if the committed artifacts must be
left untouched:

```bash
CHEMISTRY_PY=/home/mdeb/Downloads/pipeleakchallenge/.venv/bin/python
PYTHONPATH=src $CHEMISTRY_PY -m quantum_chain.workflow \
  --output-dir artifacts/quantum_chain
```

The exact environment, package versions, walltimes, and memory high-water mark of
the completed run are in `artifacts/quantum_chain/workflow_summary.json` and
`artifacts/quantum_chain/environment.json`.

qBraid cloud reproduction requires a local qBraid API key at the approved secret
path used by the scripts. Validate device eligibility and cost without submitting
jobs first:

```bash
$TOOLBOX_PY artifacts/qbraid/run_ramsey_qbraid.py --dry-run
```

The non-dry-run submission is the command represented by
`artifacts/qbraid/ramsey_qbraid_job.json`. It used only the zero-priced qir-sv
simulator and recorded zero cost, but any new cloud submission should still be
explicitly approved before execution:

```bash
$TOOLBOX_PY artifacts/qbraid/run_ramsey_qbraid.py
```

## Negative results

Negative evidence is a first-class output of this repository. Retracted lifetime
calculations, failed homemade crack integrators, the nonphysical point-dipole
model, the Ramsey quadrature correction, the active/passive magnetic-regime
mixup, the dynamical-decoupling refutation, and the hydrogen sizing-amplification
refutation are documented in [`negative-results.md`](negative-results.md).

## References

Full citation list with DOIs, standards, data sources, and software versions:
[REFERENCES.md](REFERENCES.md). Experimental anchors include Somerday et al.
2013 (doi:10.1016/j.actamat.2013.07.001), ASME B31.12/CC2938, Modified B31G,
and IPC2024-134173; quantum-computing context includes npj Quantum Information
resource-estimate and embedding literature; sensing physics follows
Rev. Mod. Phys. 92, 015004.

## License and attribution

No repository-wide license file is present in this mission snapshot. Sandia HELPR
is an external dependency installed from its upstream project as specified in
`requirements.txt`; consult that project for its license terms.

`inventory/qpipe/` is a provenance-preserved archive of parallel-workspace
material made available by the operator for audit and reuse here. No `LICENSE`
file was present in its source directory when copied, and it must not be treated
as externally licensed open-source code unless the operator supplies a license.
See [`inventory/qpipe/PROVENANCE.md`](inventory/qpipe/PROVENANCE.md) for the exact
file inventory, hashes, known defects, and attribution boundary.

## Explicit non-claims

- No quantum advantage is claimed for pipeline integrity computing or sensing.
- No quantum-processing-unit result is claimed; the cloud evidence uses the
  zero-cost qBraid QIR state-vector simulator.
- No field-deployable magnetometer, validated inversion transfer function, or
  costed monitoring network is claimed.
- No end-to-end hydrogen-service predictor trained on PHMSA incidents is claimed;
  incident records lack non-incident pipe-condition labels and hydrogen-service
  outcome labels, even though separate annual mileage exposure data are present.
