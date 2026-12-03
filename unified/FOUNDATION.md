# Unified foundation — resilient pipes: evidence-gated quantum assessment

Date: 2026-12-02. This document founds the clean unified work, merging two prior
workspaces after critical review of both. Nothing here is claimed beyond what the
linked evidence supports.

## What the two workspaces actually contain (audited 2026-12-02)

### From qpipe (pipeleakchallenge) — REAL machinery, assumption-loaded chain

VERIFIED REAL artifacts (not hypotheses):
- `results/chemistry.json` + `chem_cache.json`: actual computed DFT energies (Hartree)
  for Fe2H/Fe2/H2 across 6 functionals + ROHF + UCCSD(T). Method spread on the Fe-H
  bond: 0.16-0.95 eV. UHF spin contamination documented (S2 15.94 vs 15.75).
  This is a genuine quantitative demonstration of classical-method failure.
- `results/vqe_ansatz.qpy` + `vqe_hamiltonian.json`: serialized 8-qubit UCCSD circuit,
  361 Pauli terms, 73 qubit-wise commuting measurement groups. Reaches 0.016 mHa
  vs exact in the active space. qBraid-ready run script exists.
- `results/integrity.json`: Monte Carlo decision chain E_b -> K_IH -> blend limit
  with B31.12 Option B (K_IH >= 55 MPa√m). Structure is sound.
- DF-qubitisation QPE resource estimates: 4e7-2.6e10 Toffolis, 358-4269 logical
  qubits for 10-50 active orbitals — early-fault-tolerant scale, honestly stated.

ASSUMPTION-LOADED (the user's "weak, just hypotheses" — accurate):
- E_b nominal 0.47 eV is an ASSUMPTION chosen to sit in the transition region.
  Load-bearing and untested against measured pipeline-steel trap energies.
- The K_IH surrogate (K_air=150, m=0.5) is UNCALIBRATED — the entire decision
  sensitivity dK_IH/dE_b = -700 MPa√m/eV rests on it.
- Fe2H is a bond proxy, not a trap (no vacancy/GB/carbide embedding).
- No live QPU run; data loaders never ran against live data.

### From resilient-pipes-qbraid — validated engineering + decision methodology

VERIFIED REAL:
- HELPR crack-evolution chain validated at reproduction ratio 0.991 vs published.
- Modified B31G validated at 0.012% vs independent worked example.
- PHMSA exposure-normalized corrosion rates (mileage validated within 0.5% for
  2022-2024; larger 2019/2021 deviations documented as snapshot-timing artifacts).
- z_pass decision-relevance test: inversion of the passivation model showing
  chemical uncertainty does NOT flip any engineering verdict. Method not found
  in literature (search-limited claim).
- NV Ramsey quantum sensing analysis; quantum-only niche identified at passive
  long-standoff monitoring.

REFUTED (documented negative results, first-class evidence):
- Quantum computing for passivation chemistry (z_pass inversion).
- Hydrogen amplifies depth-sizing sensitivity (factor 1.026 ≈ 1).
- Naive point-dipole near-field model; Ramsey slope-at-zero analysis error.

## The synthesis — one framework, two quantum candidates, same gates

The unified contribution: a decision-relevance-gated framework that evaluates
EVERY quantum candidate against two gates before any investment:

  GATE A (decision relevance): does the uncertainty in the target quantity
    actually flip an engineering decision at real service conditions?
    Method: invert the engineering model across the uncertainty band.
  GATE B (classical competition): does a classical method already deliver the
    needed accuracy at lower cost/maturity?
    Method: best-classical benchmark, not worst.

Candidate 1 — quantum COMPUTING for trap binding energies E_b (qpipe chain):
  Gate A open questions, in order of decisiveness:
    A1. Do MEASURED pipeline-steel trap energies (TDS literature: dislocations
        0.2-0.35 eV, vacancies 0.4-0.67 eV, GBs 0.17-0.6, carbides 0.6-1.0+)
        sit inside the K_IH-decision-sensitive region? If the real traps are far
        from the transition, refuted exactly like z_pass.
    A2. Is the K_IH surrogate calibratable against measured K_IH-in-H2 data
        (Sandia/GTI exist)? If not calibratable, the chain is decorative.
  Gate B — THE decisive classical competitor: TDS experiments measure trap
    energies of EXISTING steels directly. For existing-pipeline integrity (the
    GTI challenge), experiment may already beat both DFT and quantum. The
    defensible quantum niche, if any: computational design of NEW alloys before
    fabrication, or trap types where experimental deconvolution is ambiguous —
    NOT integrity assessment of existing pipe. This narrows the challenge fit
    and must be stated honestly.

Candidate 2 — quantum SENSING for passive monitoring (resilient-pipes chain):
  Gate A passed conditionally. The corrected passive-SMFL table places the
    quantum-only onset at about 5-10 mm standoff, not the originally drafted
    ~20 mm active-regime estimate; both figures are parametric, not finite-element.
    Open: timescale-compression argument untested.
  Gate B hard: classical incumbents strong (UT arrays 0.025 mm, gPIMS, MFL
    compensation 2-3%). Niche narrow but real: passive, low-frequency,
    through-coating, continuous.

## Immediate decisive tests (ordered by cost/value)

1. TDS LITERATURE TEST (hours, no compute): extract measured trap energies for
   pipeline steels from the literature and overlay them on qpipe's K_IH
   sensitivity curve. Directly tests Gate A1 — possibly refutes or vindicates
   the entire quantum-computing direction before any further simulation.
2. TIMESCALE-COMPRESSION TEST (minutes of HELPR compute): time-to-critical at
   realistic storage cycling vs regulated reassessment intervals, hydrogen vs
   natural gas. Tests the last standing hydrogen-specific monitoring argument.
3. K_IH CALIBRATION CHECK (literature): do measured K_IH values in gaseous H2
   for X52/X65 exist to fit the surrogate? Sandia/GTI literature exists; if the
   surrogate cannot be anchored, document as a dead end honestly.

## What the unified deliverable claims (if tests pass)

A decision-relevance framework demonstrated on BOTH quantum computing and quantum
sensing for the same asset class, with validated engineering chains (HELPR, B31G),
real quantum artifacts (VQE circuit, resource estimates, Ramsey protocol), and
documented negative evidence. The deliverable is the map of where quantum matters
for hydrogen pipelines — proved link by link — not a claim that it matters everywhere.

## Directory plan

  unified/
    FOUNDATION.md          (this file)
    inventory/             verified assets copied from both workspaces with provenance
    tests/                 the three decisive tests with predeclared acceptance
    decision-framework/    the gate machinery generalized from the z_pass test
