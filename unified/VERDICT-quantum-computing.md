# Verdict — quantum computing for trap binding energies: REFUTED for pipeline integrity

Date: 2026-12-02. Test: TDS literature test (decisive test 1 of the unified foundation).
Result: the qpipe direction does not survive Gates A and B. Documented honestly.

## The decision-window analysis

Mechanics of the qpipe chain (trapping.py, verified by inspection): Oriani
equilibrium amplifies lattice occupancy by exp(E_b/kT). At 298 K the trap
occupancy θ_T transitions from empty to full across a narrow E_b window of
roughly 0.4-0.55 eV (at the chain's own parameters). Outside the window the
occupancy — and hence the decision — is insensitive to any realistic method
error in E_b. The decision sensitivity dK_IH/dE_b = -700 MPa√m/eV exists ONLY
inside that window. The nominal E_b = 0.47 eV was chosen to sit exactly in it —
the sensitivity claim is therefore circular unless real embrittlement-controlling
traps actually live there.

## What measured pipeline-steel trap energies say (TDS/permeation literature)

| trap | measured E_b | in decision window? |
|---|---|---|
| grain boundary | 8.8-58.9 kJ/mol (0.09-0.61 eV); typical fits 0.17-0.18 eV | mostly BELOW |
| dislocation | 12-34 kJ/mol typical (0.12-0.35 eV) | BELOW |
| Fe3C interface | 8.4-18 kJ/mol (0.09-0.19 eV) | BELOW |
| microvoids | 35-40 kJ/mol (0.36-0.42 eV) | lower edge |
| TiC incoherent | 53-94.5 kJ/mol (0.55-0.98 eV) | ABOVE (always full) |

Sources: Findley et al. critical assessment (Colorado Mines ASPPRC); Nature npj
Mater. Degrad. 2025 Table 2; JMST 2017 trapping model fits; X52 TDS weld-subzone
study (J. Pipeline Sci. Eng. 2025): "most hydrogen resides in shallow traps with
binding energy less than 60 kJ/mol".

## Why this refutes the use case, two independent reasons

1. STRUCTURAL: the embrittlement-relevant traps are the SHALLOW reversible ones.
   The X52 2025 study found HE susceptibility correlates with the ratio of
   reversible-to-irreversible traps (HAZ 4.14:1 cracks more than BM 2.31:1) —
   i.e. damage is controlled by mobile hydrogen supply kinetics, not equilibrium
   deep-trap occupancy. If GB/dislocation energies are 0.2-0.3 eV (below window),
   the qpipe surrogate predicts barely any cohesion loss — yet embrittlement
   demonstrably occurs. The surrogate models the wrong physics for the decision.
   A correct model would need rederivation before ANY quantum accuracy question
   is even posed — the accuracy demand was an artifact of the window placement.
2. CLASSICAL RACE (Gate B): TDS/permeation measurements on ACTUAL X52/X65 pipe
   steels — including weld subzones — are routine published practice (2024-2025
   literature). For existing-pipeline integrity (the GTI challenge frame),
   experiment already delivers the characterization. Quantum computing loses
   the race for existing assets.

## What survives (honest residue)

- The qpipe computational MACHINERY is real and reusable: measured DFT spread
  on Fe-H bonds (0.16-0.95 eV), working UCCSD-VQE workflow, DF-QPE resource
  estimates. These demonstrate quantum-method capability honestly — they are
  just not decision-relevant for THIS problem.
- A quantum-computing niche exists in ALLOY DESIGN (new microstructures before
  fabrication, where no TDS sample exists) — but that is outside the integrity-
  management challenge scope and must not be silently substituted.

## Combined verdict map after all refutations

| candidate | verdict | decisive evidence |
|---|---|---|
| QC for passivation chemistry (z_pass) | REFUTED | uncertainty never flips verdict at any service frequency |
| QC for trap energies in integrity assessment | REFUTED | decision-window circularity + wrong physics + TDS race lost |
| hydrogen amplifies sizing-precision value | REFUTED | factor 1.026, sensitivity is geometry-shared |
| quantum SENSING, passive long-standoff monitoring | CONDITIONALLY SUPPORTED | sole survivor: physical regime where classical cannot operate |
