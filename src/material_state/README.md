# material_state — hydrogen-aware material-state model

Layer chain, each independently testable:

    environment -> uptake -> trapping/diffusion -> degradation -> assessment

1. **uptake.py** — impurity-dependent hydrogen entry. Calibrated provisionally to L360
   permeation data (O2 inhibition up to 31x). Two-point calibration: high uncertainty,
   no extrapolation beyond 350 ppm O2.
2. **trapping.py** — Oriani local equilibrium: effective diffusivity and trapped fraction.
   X70 baseline parameters carry ASSUMPTION provenance tags from the source study.
3. **degradation.py** — Mandal-form toughness degradation with Metropolis-MCMC posterior.
   No point estimates: predictions are posterior-predictive bands. Validated on real
   X65/X52 toughness data; confirms non-identifiability (b hits bounds in >55% of samples;
   X52 xi 90% CI spans [0.03, 0.87]).
4. **assessment.py** — critical-flaw propagation: toughness posterior -> critical flaw
   distribution -> detection requirement. Quadratic toughness-to-flaw scaling amplifies
   material uncertainty into inspection cost.

Cross-cutting rules (enforced in parameters.py):
- Every parameter carries units, uncertainty, provenance, and a charging-regime tag.
- Electrochemical-regime parameters cannot be silently applied to gaseous service.

## Status and honest limitations
- 16/16 unit tests pass (pytest).
- End-to-end demo reproduces the chain on real data (artifacts/analysis/end_to_end_demo.py).
- Validated layers: degradation (real data), assessment (analytic). Uptake is a provisional
  two-point calibration. Trapping uses assumed literature parameters, unfitted.
- NOT yet coupled to HELPR fatigue evolution; the fracture-resistance channel is isolated first.
- The uptake layer cannot yet translate gas composition into lattice concentration for
  gaseous service (missing gaseous Sieverts solubility calibration — documented gap).

## Sensitivity gate result (sensitivity_study.py, 2026-11-30)

Scenario: 12.7 mm wall, 2 mm initial flaw, 250 MPa mean stress, R=0.5, X65-class.

| blend | toughness case | median life (cycles) |
|---|---|---|
| air | air | 11,667 |
| 25% H2 | air | 2,605 |
| 25% H2 | H2-degraded | 2,422 |
| 100% H2 | air | 1,768 |
| 100% H2 | H2-degraded | 1,596 |

**Finding: hydrogen acceleration of fatigue crack GROWTH dominates over fracture
toughness degradation by roughly an order of magnitude in this scenario** (4.5x life
reduction from growth-rate acceleration vs ~7-10% additional from the toughness channel).
Consequence: the high-value modeling target is impurity/uptake modulation of the GROWTH
rate — exactly where master curves are silent — rather than further refinement of
fracture toughness alone. Caveat: scenario-dependent; higher stress or larger flaws
shift weight toward the fracture channel. This is ONE scenario, not a universal claim.
