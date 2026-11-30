# Stage A equation sheet (IN PROGRESS — not complete)

Rule: every entry carries value, units, source page, provenance class. Anything unread is UNKNOWN.

## 1. Quantum-for-corrosion literature resource facts (VERIFIED from full text)

### Nguyen et al. 2026, npj Quantum Inf. 12:27 (open access, read 2026-12-01)
Logical resources for ONE shot of qubitized QPE, first-quantization plane-wave,
NOT including initial state preparation (their Table 1, p.2):

| Model | logical qubits | T-gates |
|---|---|---|
| Mg dimer [12.7,12.7,19.9] Å | 2292 | 1.04e13 |
| Mg monolayer [19.8,19.8,32.3] Å | 10358 | 68.2e13 |
| Mg cluster | 26746 | 68.7e13 |
| overall range across their models | 2292–38598 | (1.04–1962)e13 |

Direct quote basis (p.1-2): "Representative computational models for magnesium and niobium
alloys show that 2292 to 38598 logical qubits and (1.04 to 1962)×10^13 T-gates are required
for simulating the ground-state energy of these systems under the first quantization
encoding using plane waves basis."

Implication for our roadmap: fault-tolerant QPE on corrosion-relevant cells is thousands
of logical qubits and >1e13 T-gates — far beyond any near-term hardware. Any near-term
quantum contribution must come from SMALL embedded active spaces (Gujarati workflow),
not brute-force QPE of realistic cells.

### Gujarati et al. 2023, npj Quantum Inf. 9:88 (open access, read 2026-12-01)
- Workflow: automated physics-based local embedding for molecule-surface reactions;
  two methods compared (valence active space; density-difference natural orbitals).
- Water dissociation on Mg surface as demo; active spaces as small as (2e,2o) for
  cluster CCSD reference comparisons; VQE + exact automated circuit simplification.
- KEY structural finding (p.2): compact active spaces are constructible for surface
  reactions — supports feasibility of a small Fe/H/O active-space experiment.
- DETAILED NUMBERS: not yet extracted (paper read in part). UNKNOWN entries remain.

## 2. Passivation model equation sheet — PENDING Stage A completion
## 3. DFT parameter sheet — PENDING Staykov/Somerday papers
