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

## Addendum 2 — HyBlend CRADA final report authoritative findings (OSTI 2583498, March 2025)

Source: HyBlend final report CRD-21-17525, Sandia materials testing on 12+ pipe steels
(vintage + modern), pages 11-12. These are program-level verified findings, not single-paper claims.

Fatigue crack growth in gaseous H2:
1. Two regimes: pressure-dependent ∝ sqrt(fugacity) at low ΔK; pressure-INDEPENDENT
   between 1 and 200 bar at high ΔK.
2. At low pressure AND low ΔK, rates converge with moist-air measurements — H2 acceleration
   can vanish entirely in part of the loading space.
3. FCG nominally independent of microstructure across X42-X120 grades — justifies the
   single design-curve approach for fatigue, and means microstructure modeling effort
   belongs on FRACTURE and TRAPPING, not base-metal fatigue.
4. Welding does not affect FCG (given no >1mm defects and neglecting residual stress).

Fracture resistance in gaseous H2:
5. Weakly pressure-dependent: testing scatter as large as the mean 1-vs-200 bar difference.
6. Strength-dependent: higher strength → more sensitive. Vintage steels modest reduction
   vs air; modern steels large reduction.
7. Welds/HAZ nominally similar to base metal of same strength (limited data).

Surface uptake — direct evidence against a naive assumption:
8. Engineered defects on the OUTSIDE of pressure-cycled pipe induced hydrogen-assisted
   failure without direct H2 exposure: "native oxides and surface scale do not prevent
   H uptake and hydrogen-assisted fracture". Uptake layer must not assume protective films.

Model/framework findings:
9. Design curves are a nominal UPPER BOUND across all tested conditions — conservative by construction.
10. Fracture-mechanics life predictions are conservative partly because cracks are assumed
    to grow from the first cycle — crack INITIATION is not credited. Quantified opportunity:
    initiation modeling is an accuracy lever independent of materials parameters.
11. K-controlled single-specimen methodology measures FCG + fracture on the same specimen —
    published datasets structured this way should be treated as paired, not independent.

Data access notes:
- Sandia Granta MI database (granta-mi.sandia.gov) UNREACHABLE from this environment (curl 000) — flagged as access gap.
- h-mat.org reachable (200) — membership consortium, public data availability TBD.
- Comprehensive public test-results overview "being prepared for public release" as of March 2025 — recheck availability.
- Detailed numbers live in PVP papers (PVP2022-84757, PVP2024-123477, PVP2023-105622, IPC2024-134173) — mostly paywalled ASME; figure digitization or author contact needed.

## Addendum 3 — H-Mat DataHUB + OSTI access round (2026-11-30, via hydrogen-materials MCP)

Access resolution:
- Sandia Granta MI database: officially UNDER CONSTRUCTION (per Sandia's own page), TCP/443
  unreachable — this access gap is structural, not network-specific. Confirmed via granta_access_probe.
- H-Mat DataHUB (data.h-mat.org) works: catalog holds mostly publication/presentation records,
  limited raw numerical data (matches the catalog's own description).

Key artifact acquired: San Marchi & Ronevich PVP2022-84757 presentation (SAND2022-5704C),
the methodological basis for the K-controlled testing campaign. Verified content:
- Master Design Curves (ref PVP2019-93803) in power-law form with fugacity dependence:
  low-ΔK branch scaled by inverse square-root fugacity; high-ΔK branch da/dN ∝ ΔK^n · f(bar).
  (Exact exponents garbled in PDF extraction; authoritative values must come from PVP2019-93803
  or the ASME code case equations already implemented in HELPR.)
- X80: three heats with diverse microstructure perform SIMILARLY in H2 (consistent with
  microstructure-independence finding); R-ratio effects must not be ignored; H2 partial
  pressure has complicated-but-predictable influence on fatigue and modest effect on fracture.
- Contacts for data requests documented: cwsanma@sandia.gov, jaronev@sandia.gov.

Strategic conclusion for the model architecture (evidence-bounded):
- For FATIGUE: use master design curves as the baseline; improvements available from
  impurity effects (O2/CO2 competitive adsorption — our L360 dataset) and crack initiation credit.
- For FRACTURE: strength/microstructure-dependent degradation is where data-driven modeling
  adds value over current practice; modern-vs-vintage divergence is the key empirical fact.
- For UPTAKE: oxides do not block entry; gas impurities modulate entry by >30x. This layer
  remains the project's differentiating contribution.

## Addendum 4 — Oxygen-inhibition model: what the primary sources actually say (2026-12-01)

Sources read directly (text extracted from the public PDFs, page numbers given):
- [S1] Somerday et al., DOE Annual Merit Review 2013, project PD025
  (hydrogen.energy.gov .../review13/pd025_somerday_2013_o.pdf), pp. 8-10, 12
- [S2] "Understanding the bounds of oxygen mitigated hydrogen embrittlement in ferritic
  steels", Sandia, OSTI 1642713, pp. 3, 8-9, 11, 14, 19-20, 24-25
- [S3] Somerday, "Enhancing Reliability of Hydrogen-Assisted Cracking Properties Measured
  in H2 Gas", OSTI 1315113, pp. 17-18, 37
The Acta Materialia 2013 paper itself (doi 10.1016/j.actamat.2013.07.001) was NOT read;
everything below is from the authors' own slides.

Structure of the published model:
1. Premise: O2 out-competes H2 for sites on freshly exposed crack-tip surface; fresh area
   per cycle is proportional to the inert crack-growth increment [S3 p.17].
2. Key assumption: O2 adsorption is rate-limited by O2 DIFFUSION in the crack channel,
   steady-state profile, zero O2 pressure at the tip [S1 p.9, S3 p.18].
3. Result: a critical inert da/dN (or critical frequency) for onset of hydrogen-accelerated
   growth, depending on O2 fraction, total pressure, frequency, R, delta-K, yield strength,
   modulus, O2 diffusivity, and two surface quantities: the oxygen coverage required to
   passivate (z_crit / z_pass) and the oxygen site density [S1 p.10, S2 p.3].

Consequences for this project:
- The transport part needs no electronic-structure input. The ONLY places electronic
  structure enters are the passivation coverage and the site density.
- That coverage is not settled: [S2 p.14] reports DFT O-H repulsions above 0.2 eV out to
  third neighbours and concludes "Only 1/10 of a monolayer of O adsorption is enough to
  block H adsorption - Much less than 6 monolayers is required". The critical inert growth
  rate is inversely proportional to this coverage in the model equation.
- Documented model failure: "Passivation model does not completely account for pressure
  effects"; at low pressure the critical growth rate "becomes pressure dependent"
  [S2 p.11]. Low hydrogen partial pressure is the blending regime.
- Adatom interactions are stated to be "computed accurately in only a few systems, exact
  nature (e.g. coverage dependence) unknown" [S2 p.24]; coverage dependence "cannot be
  explained using conventional methods" [S2 p.25].
- DFT (Staykov et al., Int. J. Quantum Chem. 2014, cited on [S3 p.37]): preadsorbed O on
  Fe(100) raises the H2 dissociation activation energy. The slide lists transition-state
  values of 0.1 eV and 0.6 eV; the text extraction does not preserve which panel is which,
  so the assignment must be confirmed in the paper before the numbers are used.
- Experimental support: O2 pre-exposure prevents deuterium adsorption on X52 in TDS
  [S2 p.19]; O2 mitigation observed across ferritic steels independent of strength,
  microstructure and composition [S2 p.20].

Status of the earlier concern ("adsorption energy may not be the controlling parameter"):
partially confirmed. Adsorption ENERGY is not a model input. The electronic-structure
quantities that do matter are (a) the O coverage that blocks H2 dissociation, governed by
lateral O-H interactions, and (b) the H2 dissociation barrier versus O coverage.
Whether DFT is insufficiently accurate for these is NOT established by these sources.

## Addendum 5 — L360 permeation table verified against the paper (2026-12-01)

l360_permeation_vs_environment.csv matches Table 3 of Zhou, Zhou & Zhang, Materials
17(9):2157 (2024) cell for cell (Europe PMC full text PMC11085601). Anomaly present in the
published table itself: with 2.5% CO2 the O2 ordering inverts (350 ppm O2 -> 0.5217,
35 ppm O2 -> 0.0289 uA/cm2), opposite to the O2-only rows. Unresolved: either a real
CO2-O2 interaction or swapped rows in the paper. The mixed CO2+O2 rows must not be used
for calibration until this is resolved. The two O2-only rows imply inhibition strengths
of 0.0351 and 0.0850 per ppm under phi = 1/(1+k c), i.e. the single-parameter form is
inconsistent with the data by a factor of 2.4.
