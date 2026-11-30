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

## Sensitivity gate v2 (corrected — see negative-results.md for v1 retractions)

Scenario: X52-class pipe OD 324 mm, t 12.7 mm, flaw a/t=0.25, hoop 245 MPa, daily cycles.

| R ratio | blend | toughness | median life |
|---|---|---|---|
| 0.9 | any | any | no failure in ~2700 yr |
| 0.57 | air | air | 373 yr |
| 0.57 | 25% H2 | air | 7.8 yr |
| 0.57 | 25% H2 | H2-degraded | 7.2 yr |
| 0.57 | 100% H2 | air | 5.1 yr |
| 0.57 | 100% H2 | H2-degraded | 4.5 yr |

**Finding: the pressure-cycling regime dominates all material variables.** At realistic
transmission operation (R~0.9), fatigue is not the driver at any blend. Under aggressive
cycling, hydrogen acceleration of crack growth costs ~48x life while toughness degradation
adds ~10%. Consistent with Sandia's structural-integrity conclusions. Next correct steps:
replace the uptake layer with the Somerday 2013 crack-tip competitive-adsorption framework
and run the analysis inside HELPR's full probabilistic framework with PHMSA-derived inputs.
