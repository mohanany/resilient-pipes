# Stage G preparation — quantum sensing assessment record (2026-12-02)

## What the review evidence actually supports (arXiv 2604.03288, read this session)

Critical honest finding — WHERE quantum receivers win and where they do not:

1. "Quantum magnetometers matter most when receiver limits dominate the
   measurement chain: low-frequency signals that are hard for inductive pickups."
   Intrinsic floors: fT/sqrt(Hz) shielded SERF class; pT-nT/sqrt(Hz) unshielded
   ensembles. BUT the review stresses field performance is procedural — not the
   advertised sensor noise floor.
2. In MFL inspection, sizing error is dominated by magnetization history, scan
   repeatability, inversion ambiguity — NOT receiver noise. A better sensor does
   NOT directly improve MFL sizing. The naive E2 hypothesis (replace ILI sensing
   element, get better sizing) is NOT supported.
3. The genuine quantum edge: passive low-frequency modes — stress-linked and
   corrosion-linked self-magnetic fields at mHz-Hz, where inductive coils fail
   because dPhi/dt vanishes with frequency. OPMs "most likely to mature first as
   low-frequency, phase-referenced receivers... for fixed-geometry monitoring."
4. NV-diamond demonstrated damage imaging at 0.1 mm perpendicular resolution,
   contactless, 3 mm standoff, no shielding (arXiv 2011.02459, lab, 316 SS).

## Refined application concept implied by the evidence

Not ILI replacement. Instead: fixed-geometry quantum-magnetic MONITORING of
known-critical locations — defects already detected by ILI, at high-consequence
or high-cycling sites (storage service) — tracking stress/corrosion magnetic
signatures at frequencies inaccessible to coils. This matches the review's own
maturation forecast and sidesteps the MFL sizing-error trap.

## Stage G acceptance gate, declared BEFORE any implementation

G1. MEASUREMENT CHAIN TEST: demonstrate that for the passive self-field
    monitoring mode at 0.001-1 Hz, a quantum receiver (OPM or NV) detects
    signals that a state-of-practice inductive or GMR receiver cannot, at
    field-realistic standoff (>3 mm through coating) — quantitatively, not
    by noise-floor datasheet comparison.
G2. ENGINEERING VALUE TEST: the monitored quantity must connect to the life
    prediction — i.e., magnetic signature change must map to crack growth or
    corrosion progression with a stated transfer function. Without this, the
    sensor is a curiosity, not an integrity tool.
G3. CLASSICAL RACE TEST: compare against the best classical alternative
    (next-gen MFL, EMAT, or passive magnetic memory MMM — which is itself
    classical and already used on pipelines per the review). If classical
    passive MMM already answers the monitoring need, the quantum path is
    declined and documented as E3.
G4. COST/DEPLOYMENT: fixed monitoring at N sites must cost less than the
    integrity value of the life-prediction improvement it enables.

## Classical baseline to pin before any comparison (currently ASSUMED)
- ILI sizing tolerance: the +/-10% wall figure needs a vendor/API 1163 citation.
- MMM (metal magnetic memory) is the incumbent classical passive method —
  its demonstrated performance on pipeline fatigue is the real competitor.

## Status
E1 declined (documented in gate-verdict.md). E2 reframed from "ILI replacement"
to "fixed low-frequency monitoring" by the evidence. Stage G analysis continues
with G3 competitor assessment — MMM literature — before any sensor build.
