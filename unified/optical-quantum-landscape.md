# Optical quantum sensing landscape for pipeline leak detection — reconnaissance

Date: 2026-12-02. Different problem from damage monitoring: leaks are ACUTE hazards,
fatigue/corrosion are CHRONIC. Both belong to pipeline integrity.

## Established facts from the literature search (all primary sources)

1. H2 is homonuclear: NO electric-dipole IR absorption. Squeezed-comb IR spectroscopy
   (the quantum-enhanced gas sensing flagship) is PHYSICALLY BLIND to hydrogen.
   It detects CH4, H2S, CO2 — natural gas, not hydrogen. (DLR state-of-art review 2025;
   Photonics review 2026; CSA standards assessment.)
2. Raman spectroscopy DOES see H2 (polarizability coupling) but has inherently weak
   transition probability — a SIGNAL-STRENGTH problem. (Fraunhofer IPM.)
3. Quantum squeezing in absorption spectroscopy is real but modest: 2-3 dB noise
   reduction, ~2x measurement speedup (Science 2024 squeezed dual-comb, H2S demo;
   Nature LSA 2025 twin-comb, 2.6x speedup, methane 3um fingerprint region).
   PRL 2023 theory: exponential scaling with squeezing, order-of-magnitude possible
   at state-of-art squeezing levels — not yet demonstrated in gas sensing.
4. Classical Raman lidar already detects H2 leaks at 100 m distance (JINST 2025,
   deep-UV, 50 s integration at 100 m; real-time at 20 m).
5. CSA 2024: independent verification of H2 sensor performance is an industry
   KNOWLEDGE GAP; electrochemical/thermal-conductivity point sensors are the
   practical incumbents but contact-based and cross-sensitive. "No single method
   is preferable for all leakage scenarios."

## Gate evaluation (our framework applied, pre-registered reasoning)

GATE B — classical competition analysis first this time:
- Classical Raman lidar reaches 100 m already. The quantum question is ONLY whether
  the limiting noise is shot noise. In daylight/open-path operation, background light
  dominates — squeezing does not help against background. In dark enclosed spaces
  (compressor stations, valve pits, casings) shot-noise-limited operation is plausible.
- The weak-signal physics of Raman-H2 means photon starvation IS the core problem —
  structurally this is the best-matched quantum optics use case in the pipeline domain:
  noise reduction matters exactly where the signal is photon-limited.

GATE A — decision relevance: leak detection decisions are binary-fast (alarm/shut-in).
A 2x speedup in concentration determination is operationally meaningful in fast
evolving plumes (10 vs 20 minutes matters — Diddams quote) but is not transformative
for fixed monitoring with long integration available.

VERDICT (preliminary, literature-level only): quantum-enhanced Raman for H2 is a
LEGITIMATE candidate — better structural match than squeezed-comb IR (which is blind
to H2) — but the advantage magnitude demonstrated so far (2-3 dB / 2x speedup) is
modest, applies only in shot-noise-limited environments, and must beat cheap
electrochemical point sensors on cost per covered volume. NOT yet validated as
decision-critical; requires noise-budget analysis of real deployment geometry.

## Prior art check on quantum-enhanced Raman specifically
Squeezed-light Raman microscopy/spectroscopy demonstrations exist in biophotonics
literature — need dedicated search before any novelty claim in the H2-leak geometry.
NOT yet verified either way. Marked OPEN.

## Relationship to the magnetic-sensing branch
Independent threat, independent quantum candidate. The unified framework now has
three evaluated candidates:
  1. quantum computing — REFUTED (twice, documented)
  2. magnetic quantum sensing for chronic damage — conditionally supported, narrow niche
  3. optical quantum sensing for acute leaks — open, structurally promising but modest
