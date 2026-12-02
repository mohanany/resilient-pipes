# Stage E decision gate — sensitivity analysis record (2026-12-02)

## What was computed

z_pass sensitivity of the engineering output "required O2 concentration for
passivation inhibition to hold" (chi_crit), inverting the implemented Somerday
passivation model. Model linearity makes the factor-60 z_pass uncertainty
(DFT ~0.1 layer vs fitted 6 layers) map exactly to factor-60 in chi_crit.
Results in zpass_sensitivity_result.json:

| scenario | frequency | chi_crit (z=6) | chi_crit (z=0.1) |
|---|---|---|---|
| storage daily, R=0.1 | 2.3e-5 Hz | 1.6e-4 vppm | 2.7e-6 vppm |
| storage hourly, R=0.1 | 2.8e-4 Hz | 2.0e-3 vppm | 3.3e-5 vppm |
| transmission slow, R=0.5 | 1e-5 Hz | 2.2e-5 vppm | 3.7e-7 vppm |

## Service-frequency grounding (STANDARD, retrieved 2026-12-02)

- NIST: "Two to three pressurization cycles are expected per day" for pipelines
  (J. Res. NIST 124, jres.124.008) — confirms ~2-3.5e-5 Hz service frequency.
- NIST lab validation domain: 1-0.01 Hz. Frequency dependence in hydrogen
  fatigue "observed specifically at frequencies below 0.1 Hz" and the
  rate-limiting step at low frequency is unresolved in the literature
  (J. Res. NIST 115 review, section 3.4).
- HyBlend/IPC2022-86674: linepack operation increases fluctuation frequency
  and amplitude; defects grow ~10x faster than in natural gas service.

## Findings — stated with their confidence levels

1. WITHIN-MODEL at service frequencies (2e-5 Hz): required O2 for inhibition
   is 1e-4 vppm even at z_pass=6 — orders below any plausible contamination
   level. The z_pass uncertainty does NOT flip the verdict: inhibition holds
   at both bounds. CONFIDENCE: the arithmetic is exact; its applicability is
   the question (item 3).
2. At fast-cycling regimes (0.01-0.1 Hz, rapid storage/fueling): chi_crit
   rises to 0.16-1.6 vppm (z=6) vs 0.003-0.03 vppm (z=0.1). Plausible actual
   O2 levels (~0.01-5 vppm, uncertain) fall INSIDE this band — here the
   z_pass uncertainty DOES flip the engineering verdict.
3. CRITICAL HONESTY ITEM: service frequencies are 3-5 orders of magnitude
   below the lab validation domain (0.01-10 Hz). The model's linear frequency
   scaling is unverified there, and the literature itself flags the <0.1 Hz
   rate-limiting step (surface reaction science vs diffusion) as unresolved.
   The extrapolation risk dominates the z_pass uncertainty.

## Verdict for the gate (provisional, pending corrosion-side quantification)

- E1 (quantum computing of O-H surface chemistry / passivation coverage):
  NOT supported by within-model sensitivity at service frequency. The
  uncertainty that matters is the low-frequency rate-limiting physics —
  of which surface reaction barriers are ONE ingredient, alongside hydrogen
  diffusion/trapping which quantum chemistry does not address.
  HOWEVER: the NIST review explicitly names "the surface reaction science"
  as a needed ingredient for resolving the <0.1 Hz regime. A quantum-computed
  O/H/Fe surface-reaction barrier set could contribute to closing THAT gap —
  a different and weaker justification than the original z_pass hypothesis.
- The analysis surfaces the honest missing measurement regardless of quantum
  relevance: hydrogen fatigue crack growth data below 0.1 Hz with controlled
  vppm-level oxygen — a measurement gap, not a computation gap.
- Corrosion-side comparison still pending: tens-of-percent MAPE on damage
  evolution is the documented classical baseline; same-scale comparison of
  life-impact uncertainty is the remaining gate input.

## Not yet done for the gate
1. Corrosion-side sensitivity quantification on the same output scale
   (remaining-life/reliability impact).
2. Assessment of whether defect-size uncertainty (E2 path) dominates both —
   requires inspection-data error characteristics (ILI sizing tolerance).
