# Stage E decision gate — verdict record (2026-12-02, provisional pending operator review)

## Evidence inputs, all computed or sourced this session

| quantity | value | source |
|---|---|---|
| z_pass uncertainty effect on service-frequency verdict | ~factor 1 (does NOT flip verdict at 2e-5 Hz) | zpass_sensitivity_result.json |
| z_pass decisiveness at fast cycling (0.01-0.1 Hz) | flips verdict — but 1-2 orders outside validation | same |
| defect depth uncertainty (+/-10% wall, ILI class) effect on life | **factor 1.97** (456 vs 232 cycles around nominal 344) | defect_depth_sensitivity_result.json |
| corrosion damage-evolution prediction uncertainty | tens of percent MAPE, "large degree of uncertainty" | Coelho 2022 npj review |
| corrosion incident exposure rates | 0.033-0.103 per 1000 mile-years | phmsa_corrosion_rates.json |
| direct corrosion-cell QPE cost | 2,292-38,598 logical qubits — far-term impossible | Nguyen 2026 |
| NV-diamond damage imaging resolution | 0.1 mm perpendicular, 1 mm lateral, contactless, 3 mm standoff (lab) | arXiv 2011.02459 |
| quantum magnetometry field position | senses through coatings/insulation; limited by lift-off, drift, noise | arXiv 2604.03288 review |

## Gate logic per execution-plan

**E1 — quantum computing path: NOT SUPPORTED.**
The original hypothesis (z_pass/passivation barrier controls engineering output)
fails at service frequency: the factor-60 uncertainty does not flip the verdict.
The genuinely binding uncertainty is sub-0.1 Hz crack-growth physics, which is
a measurement gap (literature confirms: rate-limiting step unresolved) — not a
computation gap. Even resolving surface-reaction barriers quantum-computationally
would not close the diffusion/trapping/variable-amplitude parts. Direct corrosion
QPE is far-term impossible (Nguyen). Verdict: decline E1, documented honestly.

**E2 — quantum sensing path: SUPPORTED AS PRIMARY CANDIDATE.**
- The sensitivity chain is direct and large: routine ILI sizing tolerance
  doubles/halves predicted fatigue life. Defect geometry — not chemistry — is
  the dominant operational uncertainty.
- Physical basis demonstrated: NV magnetometry resolves 0.1 mm damage dimensions
  vs millimetre-class ILI sizing — order-of-magnitude headroom in principle.
- Bonus coherence: the same sensing modality covers corrosion-under-insulation
  and embedded-steel corrosion — uniting the mission's two degradation modes
  under one quantum contribution.
- Engineering gaps are large and must be documented, not assumed away:
  deployment geometry (in-pipe pigging vs external), scan speed vs hundreds of
  km pipelines, lift-off through coating/soil, cost vs improved classical MFL.

**E3 check — the honest alternative:** if field-deployable quantum magnetometry
cannot beat next-generation classical MFL/EMAT tools on sizing accuracy per
dollar, the correct verdict is no quantum contribution. This comparison is a
Stage G acceptance gate, declared now before any implementation.

## Provisional verdict: proceed to Stage G (quantum sensing), with E1 declined and documented.

## Declared next actions before Stage G investment
1. Extract quantitative field-performance limits from arXiv 2604.03288
   (lift-off, sensitivity at low frequency, scan rates).
2. Establish classical baseline precisely: current best MFL/EMAT ILI sizing
   tolerances from tool specifications (the +/-10%t figure is ASSUMED — must
   be pinned to a vendor/API 1163 document).
3. Define Stage G acceptance: sizing uncertainty improvement factor and the
   life-prediction impact it unlocks, written before any sensor work.
