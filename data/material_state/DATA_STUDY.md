# Data Study 1 — material-state calibration data (2026-11-30)

## What we set out to find

Quantitative, machine-readable laboratory data linking hydrogen exposure to
material degradation, sufficient to calibrate the four model layers:
surface uptake, trapping/diffusion, degradation law, uncertainty.

## What was found and extracted

### 1. Fracture toughness vs hydrogen concentration (10+10 specimens)

Source: Metals 15(1):29 (2025), electrochemical charging.

- Vintage X52-equivalent: K_IHE 36.4 (uncharged avg) → 34.3 at 0.6 wppm — only ~6% drop,
  BUT measured crack growth at same load more than doubles (1.63→4.27 mm).
  Interpretation caution: K_IHE here is a single lift-off-load value, not a full J-R curve;
  the toughness degradation may be understated by this metric while ductility/tearing
  degrades strongly. This is a data-modeling lesson: single-number toughness can hide degradation.
- Modern X65-equivalent: 73.9 → 55.5 MPa√m at 1.8 wppm (~25% drop), non-monotonic scatter
  (66.1 at 1.6 wppm). Scatter itself is important: any degradation law needs uncertainty bands,
  not a single curve.

### 2. Hydrogen entry flux vs gas impurities (L360/X52-class)

Source: Materials 17(9):2157 (2024).

Steady-state permeation current (proxy for H entry flux), 6 MPa H2:
- pure H2: 1.264 uA/cm2
- +35 ppm O2: 0.567 (2.2x reduction)
- +350 ppm O2: 0.041 (31x reduction!)
- +2.5% CO2: 1.173 (marginal)
- CO2 + 350 ppm O2 combined: 0.029-0.52 depending on combination

This is direct quantitative evidence for the surface-uptake layer: impurity content
changes hydrogen entry by more than an order of magnitude at fixed pressure.
The design curves in HELPR know nothing about this — confirmed gap, quantified.

### 3. X70 trapping/diffusion parameters

Source: PMC11845510 (2025). Values extracted with provenance flags:
binding energy 32.8 kJ/mol (0.34 eV) and trap density are assumptions, not fits.
Use as Bayesian priors, not ground truth.

### 4. HELPR verification

Deterministic demo reproduced headlessly: X52-class pipe, 36in, pure H2 at 5.79 MPa,
flaw a/t 0.25 grows to 0.80 in ~6500 pressure cycles under code-case-2938 curve.
Script + JSON output in artifacts/helpr_verify/. Note: helpr.utilities.helpers does not
exist in 2.1.0 despite the demo importing from it — correct module is unit_conversion
(demo code is stale; minor reproduction friction documented).

## Key mathematical observations before modeling

1. Degradation law cannot be a single-valued curve: scatter at fixed C_H is 10%+.
2. Charging method matters (electrochemical vs gaseous): calibration must carry a
   method tag, and gaseous-H2 validation data are still missing.
3. The environment enters through flux at the surface (order-of-magnitude effects),
   then trapping controls transport. The pressure-fugacity dependence alone
   (what the code curves use) misses the impurity axis entirely.
4. wppm-scale concentrations suffice for large toughness effects in modern steel:
   1-2 wppm is the physically relevant range for gaseous service at transmission pressures
   (solubility prefactor ~17 wppm/bar^0.5 implies order 10-70 wppm lattice H at 60-100 bar
   pure H2 — CHECK: this seems high; needs unit scrutiny before use. Flagged as unresolved.)

## Open data gaps (ranked)

1. FCG curves in H2 with controlled O2/frequency — figures only, digitization needed.
2. Gaseous K_JQ,H measurements (NIST 4-steel study) — check NIST repositories.
3. H2/O2 competitive adsorption isotherms on Fe/Fe-oxide — input to surface layer.
4. Trap densities measured per microstructure (TDS) for pipeline grades.

## Next mathematical steps

- Dimensional/unit audit of all parameters (the wppm/bar^0.5 flag above first).
- Fit degradation law shape (Mandal exponential form) to X65 data with uncertainty;
  test whether X52 vintage flatness is metric artifact or real microstructure effect.
- Write the surface-flux boundary condition as an impurity-dependent reduction factor
  calibrated to the L360 ratios (350 ppm O2 → factor ~0.03; 35 ppm → ~0.45).

## Addendum — first quantitative fit and identifiability finding (2026-11-30)

Script: `artifacts/analysis/fit_degradation_law.py`; results JSON: `degradation_fit_results.json`.

Mandal-form degradation law fitted to both grades:
- X65 modern: K0=73.8, xi=0.82, eta=4.18, b=1.61, RMSE(K/K0)=0.039
- X52 vintage: K0=36.4, xi=0.88 (mild degradation in this metric), RMSE=0.022

CRITICAL mathematical finding — parameter non-identifiability:
bootstrap distributions hit the imposed parameter bounds (eta p95 = 50 = upper bound,
xi p5 = 0 = lower bound). With ~8 noisy points, many parameter combinations fit equally well.
Consequences:
1. The degradation law cannot be uniquely calibrated from this dataset alone — more data
   (especially gaseous-H2 toughness and multiple independent concentrations) is required,
   OR the model must be Bayesian with physically motivated priors and honest posterior width.
2. Point-estimate parameters must never be fed to HELPR-style assessment as if exact;
   only posterior predictive bands are defensible.
3. This non-identifiability result is itself quantitative evidence for the project narrative:
   material-state uncertainty is currently irreducible from published data alone — which is
   precisely what a better-parameterized uptake/trapping model (and eventually first-principles
   or sensor constraints) is supposed to reduce.

Unit-audit resolution for the X70 solubility prefactor (17 wppm/bar^0.5):
the paper applies it to ELECTROCHEMICAL charging simulation (virtual fugacity regime),
not to gaseous pipeline service. Applying it to 60-100 bar gaseous H2 would overestimate
lattice hydrogen by orders of magnitude. Rule adopted: every uptake parameter must carry
a charging-regime tag (electrochemical / gaseous) and cross-regime use is forbidden
without explicit conversion evidence.
