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
   X65/X52 toughness data. X65 residual fraction xi is constrained (90% CI [0.80, 0.85]);
   X52 is not (90% CI [0.35, 0.95]). Measurement scatter is derived from the two uncharged
   replicates per steel (0.032 and 0.016), so it is itself weakly constrained.
4. **assessment.py** — critical-flaw propagation: toughness posterior -> critical flaw
   distribution -> detection requirement. Quadratic toughness-to-flaw scaling amplifies
   material uncertainty into inspection cost.

Cross-cutting rules (enforced in parameters.py):
- Every parameter carries units, uncertainty, provenance, and a charging-regime tag.
- Electrochemical-regime parameters cannot be silently applied to gaseous service.

## Status and honest limitations
- 16/16 unit tests pass (pytest). No end-to-end chain exists: uptake and trapping are
  not connected to any analysis.
- Validated layers: degradation (real data), assessment (analytic). Uptake is a provisional
  two-point calibration. Trapping uses assumed literature parameters, unfitted.
- NOT yet coupled to HELPR fatigue evolution; the fracture-resistance channel is isolated first.
- The uptake layer cannot yet translate gas composition into lattice concentration for
  gaseous service (missing gaseous Sieverts solubility calibration — documented gap).

## Sensitivity gate: NO VALID QUANTITATIVE RESULT YET

Both v1 and v2 of sensitivity_study.py are retracted (see negative-results.md).
The simplified integrator in fatigue.py fails the published Sandia benchmark for the
same pipe and flaw (OD 324 mm, t 12.7 mm, a/t = 0.25, 200 bar):

- Sandia starting Kmax = 33 MPa.sqrt(m); fatigue.py gives 27.5 (constant factor 1.12).
- Sandia: blending ratio has no effect on fatigue at R = 0.5; fatigue.py gives a
  factor ~1.9 between 25% and 100% H2.

Only the qualitative ordering survived all three runs and agrees with Sandia's published
conclusion: the pressure-cycling regime matters more than blend ratio or base material.
Required before any new number: run HELPR's own crack-evolution solver and reproduce the
Sandia example as an acceptance test.
